"""KRX-market daily prices via the existing read-only Kiwoom client.
Raw closes are kept separate from adjusted prices; no historical cap estimates.
"""
import json,math,os
from datetime import datetime
from collect import atomic,now

def numeric(v,positive=False):
    if v is None or str(v).strip()=='':raise ValueError('missing numeric price field')
    n=abs(float(str(v).replace(',','')))
    if not math.isfinite(n) or (positive and n<=0):raise ValueError('invalid numeric price field')
    return n

def daily(client,api,body,key,start,end):
    headers={'api-id':api,'authorization':'Bearer '+client.token};out={};seen=set()
    for _ in range(20):
        p,h=client.post('/api/dostk/chart',body,headers)
        rows=p.get(key)
        if not isinstance(rows,list) or not rows:raise ValueError(api+' empty daily response')
        dates=[]
        for r in rows:
            d=datetime.strptime(r['dt'],'%Y%m%d').date().isoformat();dates.append(d)
            if d>end or d in out:raise ValueError(api+' invalid/duplicate date')
            out[d]=r
        if min(dates)<=start or h.get('cont-yn')!='Y':return out
        k=h.get('next-key')
        if not k or k in seen:raise ValueError(api+' invalid continuation')
        seen.add(k);headers.update({'cont-yn':'Y','next-key':k})
    raise ValueError(api+' pagination limit')

def refresh(root,client,target):
    data=root/'dist/data';history=json.loads((data/'index-price-history.json').read_text(encoding='utf-8'))
    # Collect only the covered stocks, preserving other KRX histories unchanged.
    from flow_storage import read_flow
    datasets=[read_flow(data/f) for f in ('index-market.json','market.json')]
    codes=sorted({r['code'] for ds in datasets for r in ds['rows']})
    missing=[r['date'] for ds in datasets for r in ds['rows'] if r.get('close') is None]
    start=min([history['meta']['as_of'],*missing]);end=target.replace('-','')
    if os.environ.get('FLOW_BACKFILL_1Y')=='1':
        end_date=datetime.fromisoformat(target)
        try:boundary=end_date.replace(year=end_date.year-1).date().isoformat()
        except ValueError:boundary=end_date.replace(year=end_date.year-1,day=28).date().isoformat()
        baseline=max((d for d,v in history['benchmarks'] if d<=boundary),default=boundary)
        if any(min(r['date'] for r in ds['rows'])>baseline for ds in datasets):start=min(start,baseline)
    raw=daily(client,'ka20006',{'inds_cd':'001','base_dt':end},'inds_dt_pole_qry',start,target)
    bench=dict(history['benchmarks'])
    for d,r in raw.items():
        value=numeric(r.get('cur_prc'),True)/100
        if d in bench and abs(value-bench[d])>max(.05,bench[d]*.001):raise ValueError('KOSPI overlap/scale mismatch '+d)
        if d>=start:bench[d]=value
    if target not in raw:raise ValueError('KOSPI target date unavailable '+target)
    snapshots={};saved=history['stocks'];quote_map={}
    for i,code in enumerate(codes):
        rows=daily(client,'ka10081',{'stk_cd':code,'base_dt':end,'upd_stkpc_tp':'0'},'stk_dt_pole_chart_qry',start,target)
        if target not in rows:raise ValueError('stock target date unavailable '+code)
        existing={q[0]:q[1:] for q in saved.get(code,[])};quotes={}
        for d,r in rows.items():
            if d<start:continue
            close=numeric(r.get('cur_prc'),True);volume=numeric(r.get('trde_qty'));turn=numeric(r.get('trde_prica'))*1e6
            existing[d]=[close,volume]
            quotes[d]={'close':close,'volume':volume,'turnover':turn,'marketcap':None,'date':d,'code':code,'source':'Kiwoom REST ka10081'}
        saved[code]=[[d,*q] for d,q in sorted(existing.items())][-330:]
        quote_map[code]=quotes;snapshots[code]=quotes[target]
        if (i+1)%25==0:print('Validated Kiwoom prices:',i+1,flush=True)
    history['benchmarks']=[[d,v] for d,v in sorted(bench.items())][-330:]
    history['meta'].update(as_of=target,fetched_at=now().isoformat(),source='Kiwoom REST ka10081 + ka20006 (KRX) · 기존 KRX 이력 보존',price_basis='raw',dividend_adjusted=False,web_login=False,kiwoom_covered_codes=codes,sessions=len(history['benchmarks']))
    # Commit files only after every covered stock and benchmark has passed validation.
    atomic(data/'index-price-history.json',history)
    atomic(data/'kiwoom-price-quotes.json',{'meta':{'as_of':target,'source':'Kiwoom REST ka10081','unit':'KRW','web_login':False},'stocks':quote_map})
    atomic(data/'price-status.json',{'status':'success','as_of':target,'requested_as_of':target,'freshness':'current','updated_at':now().isoformat(),'stock_count':len(codes),'sessions':len(history['benchmarks']),'source':'Kiwoom REST ka10081 + ka20006','web_login':False,'message':'커버리지 주가·거래대금 갱신 · 과거 시총 미확보 시 N/A'})
    return quote_map
