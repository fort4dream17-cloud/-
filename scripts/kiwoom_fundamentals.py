"""Dated basic-info cap and foreign holdings; exhaustion ratio is never ownership."""
import json,math
from datetime import datetime
from collect import atomic,now
from flow_storage import read_flow

def n(v):
    try:r=float(str(v).replace(',',''));return r if math.isfinite(r) else None
    except (ValueError,TypeError):return None

def parse_basic(payload,code,stamp):
    if payload.get('stk_cd')!=code:raise ValueError('basic code mismatch')
    cap=n(payload.get('mac'))
    if cap is None or cap<=0:raise ValueError('missing market capitalization')
    return {'code':code,'marketcap':cap,'marketcap_date':stamp[:10],'marketcap_fetched_at':stamp,'marketcap_source':'Kiwoom REST ka10001 mac · 억원','marketcap_status':'provisional','foreign_ownership':None,'foreign_ownership_date':None}

def foreign_record(payload,ceiling):
    rows=payload.get('stk_frgnr')
    if not isinstance(rows,list):raise ValueError('missing foreign holdings list')
    valid=[]
    for r in rows:
        d=datetime.strptime(r['dt'],'%Y%m%d').date().isoformat()
        weight=n(r.get('wght'));qty=n(r.get('poss_stkcnt'))
        if d<=ceiling and weight is not None and 0<=weight<=100 and qty is not None and qty>=0:
            valid.append({'foreign_ownership':weight,'foreign_ownership_date':d,'foreign_holding_shares':qty,'foreign_ownership_source':'Kiwoom REST ka10008 wght (보유 비중) · limit_exh_rt 사용 안 함'})
    if not valid:raise ValueError('no dated foreign ownership observation')
    return max(valid,key=lambda r:r['foreign_ownership_date'])

def refresh(root,client):
    data=root/'dist/data';path=data/'kiwoom-fundamentals.json';stamp=now().isoformat()
    try:old=json.loads(path.read_text(encoding='utf-8'))
    except (OSError,ValueError):old={'stocks':{}}
    records=dict(old.get('stocks',{}));failures=[];successful=0
    codes=sorted({r['code'] for f in ['market.json','index-market.json'] for r in read_flow(data/f)['rows']})
    for i,code in enumerate(codes):
        headers={'authorization':'Bearer '+client.token}
        record=dict(records.get(code,{'code':code}))
        try:
            p,_=client.post('/api/dostk/stkinfo',{'stk_cd':code},{**headers,'api-id':'ka10001'})
            basic=parse_basic(p,code,stamp)
            record.update({k:v for k,v in basic.items() if k.startswith('marketcap') or k=='code'})
        except Exception as exc:failures.append({'code':code,'component':'cap','message':str(exc)[:200]})
        try:
            p,_=client.post('/api/dostk/frgnistt',{'stk_cd':code},{**headers,'api-id':'ka10008'})
            record.update(foreign_record(p,stamp[:10]));successful+=1
        except Exception as exc:failures.append({'code':code,'component':'foreign_ownership','message':str(exc)[:200]})
        records[code]=record
        if (i+1)%25==0:print('Fundamental snapshots:',i+1,flush=True)
    result={'meta':{'as_of':stamp[:10],'fetched_at':stamp,'unit':'KRW_100M','web_login':False,'source':'Kiwoom REST ka10001 + ka10008','status':'partial' if failures else 'success','requested_count':len(codes),'ownership_success_count':successful,'failure_count':len(failures),'failures':failures[:30],'notes':['시총은 조회 시점의 잠정 스냅샷. 과거 날짜 시총으로 소급하지 않음.','외국인 비중 wght 사용. 외인 한도소진률은 지분율이 아님.']},'stocks':records}
    atomic(path,result);return result
