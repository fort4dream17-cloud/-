"""Kiwoom REST read-only flow collection. No web login or order endpoints."""
import json,os,pathlib,time,subprocess,sys,tempfile,re,math
from datetime import datetime
from collect import atomic,now,collection_end
from flow_storage import read_flow,write_flow
from krx_openapi import Client as KRXClient, APIError as KRXAPIError, code as krx_code
ROOT=pathlib.Path(__file__).resolve().parents[1]
FIELDS=dict(personal='ind_invsr',foreign='frgnr_invsr',institution='orgn',financial='fnnc_invt',insurance='insrnc',trust='invtrt',other_institution='etc_fnnc',bank='bank',pension='penfnd_etc',private='samo_fund',government='natn',corporation='etc_corp',other_foreign='natfor')
def number(x):
    if x is None or str(x).strip()=='':return None
    return float(str(x).replace(',',''))
class APIError(Exception):pass
def http_failure(status,raw,headers,secrets=()):
    # Publish diagnostics only; never persist a response body or credential echo.
    text=raw.decode('utf-8',errors='replace')
    def clean(value):
        value=str(value)
        for secret in secrets:
            if secret:value=value.replace(secret,'[redacted]')
        return value[:250]
    detail={'http_status':status,'content_type':str(headers.get('Content-Type','')).split(';')[0],'body_bytes':len(raw)}
    try:
        obj=json.loads(text)
        if isinstance(obj,dict):
            for k in ['return_code','return_msg','error','error_description','message','error_code','rsp_cd','rsp_msg']:
                if k in obj and isinstance(obj[k],(str,int,float)):detail[k]=clean(obj[k])
            detail['response_keys']=[clean(k) for k in obj if not any(x in k.lower() for x in ['token','key','secret','account'])][:15]
    except ValueError:
        title=re.search(r'<title[^>]*>([^<]{1,160})</title>',text,re.I)
        if title:detail['html_title']=clean(title.group(1))
        markers=['Request Rejected','Access Denied','Bad Request','Forbidden','not allowed','IP address']
        detail['markers']=[m for m in markers if m.lower() in text.lower()]
    return 'HTTP response '+json.dumps(detail,ensure_ascii=False)

class Client:
    def __init__(self):
        self.key=os.environ.get('KIWOOM_APP_KEY','').strip();self.secret=os.environ.get('KIWOOM_SECRET_KEY','').strip();self.token=None;self.calls=0;self.cache_hits=0
    def post(self,path,body,headers=None):
        for attempt in range(3):
            try:return self._post(path,body,headers)
            except APIError as e:
                transient='1631' in str(e) or any(('"http_status": '+str(code)) in str(e) for code in (500,502,503,504))
                if path not in ('/api/dostk/stkinfo','/api/dostk/chart','/api/dostk/frgnistt') or not transient or attempt==2:raise
                time.sleep(2*(attempt+1))
    def _post(self,path,body,headers=None):
        if path not in ('/oauth2/token','/api/dostk/stkinfo','/api/dostk/chart','/api/dostk/frgnistt'):raise APIError('endpoint not allowed')
        if self.calls>=2500:raise APIError('request budget exceeded')
        self.calls+=1;time.sleep(.4)
        # curl works with the provider gateway; urllib was rejected with HTML 400.
        # Credentials and bearer headers travel over stdin, never process arguments/logs.
        config='url = '+json.dumps('https://api.kiwoom.com'+path)+'\nrequest = "POST"\n'
        for k,v in {'Content-Type':'application/json;charset=UTF-8',**(headers or {})}.items():
            config+='header = '+json.dumps(k+': '+v)+'\n'
        config+='data = '+json.dumps(json.dumps(body,ensure_ascii=True))+'\n'
        marker=b'|KIWOOM_HTTP_STATUS|'
        with tempfile.TemporaryDirectory() as tmp:
            headerfile=pathlib.Path(tmp)/'headers'
            try:
                result=subprocess.run(['curl','--config','-','--silent','--show-error','--max-time','30','--max-filesize','10485760','--proto','=https','--dump-header',str(headerfile),'--write-out',marker.decode()+'%{http_code}'],input=config.encode(),capture_output=True,timeout=35)
            except (OSError,subprocess.TimeoutExpired):raise APIError('curl unavailable or request timed out') from None
            if result.returncode:raise APIError('curl network failure '+str(result.returncode))
            try:raw,status=result.stdout.rsplit(marker,1);status=int(status)
            except ValueError:raise APIError('invalid transport status') from None
            h={}
            for line in headerfile.read_text(errors='replace').splitlines():
                if line.startswith('HTTP/'):h={}
                elif ':' in line:
                    key,value=line.split(':',1);h[key.lower()]=value.strip()
        if status>=300:
            raise APIError(http_failure(status,raw,{'Content-Type':h.get('content-type','')},[self.key,self.secret,self.token]))
        try:payload=json.loads(raw)
        except ValueError:raise APIError('non-JSON provider response') from None
        if not isinstance(payload,dict):raise APIError('invalid provider response shape')
        if str(payload.get('return_code',0))!='0':
            raise APIError(http_failure(status,raw,{'Content-Type':h.get('content-type','')},[self.key,self.secret,self.token]))
        return payload,h
    def authenticate(self):
        if not self.key or not self.secret:raise APIError('KIWOOM_APP_KEY / KIWOOM_SECRET_KEY missing')
        p,_=self.post('/oauth2/token',{'grant_type':'client_credentials','appkey':self.key,'secretkey':self.secret})
        self.token=p.get('token')
        if not self.token:raise APIError('access token missing')
    def flows(self,code,end,start):
        folder=os.environ.get('KIWOOM_FLOW_CACHE')
        path=pathlib.Path(folder)/(code+'-'+end+'.json') if folder else None
        if path and path.exists():
            try:
                cached=read(path)
                age=(now()-datetime.fromisoformat(cached['fetched_at'])).total_seconds()
                if cached.get('version')==1 and 0<=age<1800 and cached.get('start','9999')<=start:
                    self.cache_hits+=1;return cached['flows']
            except (ValueError,KeyError,OSError):pass
        result=self._flows(code,end,start)
        if path:atomic(path,{'version':1,'fetched_at':now().isoformat(),'start':start,'flows':result})
        return result
    def _flows(self,code,end,start):
        headers={'api-id':'ka10059','authorization':'Bearer '+self.token};out={};seen=set()
        for page in range(20):
            p,h=self.post('/api/dostk/stkinfo',{'dt':end,'stk_cd':code,'amt_qty_tp':'1','trde_tp':'0','unit_tp':'1'},headers)
            rows=p.get('stk_invsr_orgn')
            if not isinstance(rows,list) or not rows:break
            dates=[]
            for r in rows:
                d=datetime.strptime(r['dt'],'%Y%m%d').date().isoformat();dates.append(d)
                if d>datetime.strptime(end,'%Y%m%d').date().isoformat():raise APIError('future observation')
                if d in out:raise APIError('duplicate observation')
                out[d]={k:(number(r.get(v))/100 if number(r.get(v)) is not None else None) for k,v in FIELDS.items()}
            if min(dates)<=start or h.get('cont-yn')!='Y':return out
            key=h.get('next-key')
            if not key or key in seen:raise APIError('invalid pagination')
            seen.add(key);headers.update({'cont-yn':'Y','next-key':key})
        if out and min(out)>start and h.get('cont-yn')=='Y':raise APIError('history pagination incomplete')
        return out

def read(p):return read_flow(p)
def validate(root,result,filename):
    with tempfile.TemporaryDirectory() as tmp:
        candidate=pathlib.Path(tmp)/'dataset.json';candidate.write_text(json.dumps(result),encoding='utf-8')
        check=subprocess.run(['node',str(root/'scripts/validate.mjs'),str(candidate)],capture_output=True,text=True,encoding='utf-8',errors='replace')
    if check.returncode:
        lines=check.stderr.splitlines()
        detail=next((l for l in lines if l.startswith(('Error:','TypeError:','RangeError:'))),'Node validator exited '+str(check.returncode))
        raise APIError(filename+': '+detail[:300])

def refresh_needed(data, end, manual=False):
    if manual:return True
    target=datetime.strptime(end,'%Y%m%d').date().isoformat()
    if os.environ.get('KIWOOM_FUNDAMENTALS_ENABLED')=='1':
        snapshot=data/'kiwoom-fundamentals.json'
        if not snapshot.exists():return True
        meta=read(snapshot).get('meta',{})
        if meta.get('as_of','')<now().date().isoformat() or (now().hour>=18 and datetime.fromisoformat(meta['fetched_at']).hour<18):return True
    price=read(data/'index-price-history.json')['meta']['as_of']
    for filename in ('index-market.json','market.json'):
        # Only metadata is needed for deciding whether to call the API.
        meta=json.loads((data/filename).read_text(encoding='utf-8'))['meta']
        if os.environ.get('FLOW_BACKFILL_1Y')=='1':
            end_date=datetime.fromisoformat(target)
            try:boundary=end_date.replace(year=end_date.year-1).date().isoformat()
            except ValueError:boundary=end_date.replace(year=end_date.year-1,day=28).date().isoformat()
            if meta.get('trading_dates') and meta['trading_dates'][0]>boundary:return True
        if (os.environ.get('KIWOOM_PRICE_ENABLED')=='1' and (read(data/'price-status.json').get('as_of','')<target or not read(data/'price-status.json').get('source','').startswith('Kiwoom'))) or meta.get('as_of','')<target or (meta.get('price_pending_from') and meta['price_pending_from']<=price):
            return True
    return False

def run(root=ROOT):
    data=root/'dist/data';state={'checked_at':now().isoformat(),'source':'Kiwoom REST ka10059','web_login':False,'market':'KRX','configured':bool(os.environ.get('KIWOOM_APP_KEY') and os.environ.get('KIWOOM_SECRET_KEY'))};client=Client()
    try:
        gate=data/'kiwoom-connection.json'
        if gate.exists() and read(gate).get('status')=='failed':
            raise APIError('Connection verification failed; automatic token retries paused. Run Verify Kiwoom REST connection after correcting the configuration.')
        client.authenticate();state['authentication']='success'
        fundamentals={}
        if os.environ.get('KIWOOM_FUNDAMENTALS_ENABLED')=='1':
            from kiwoom_fundamentals import refresh as refresh_fundamentals
            fundamentals=refresh_fundamentals(root,client)['stocks']
        history=read(data/'index-price-history.json');price_as_of=history['meta']['as_of']
        backfill=os.environ.get('FLOW_BACKFILL_YTD')=='1'
        end=price_as_of.replace('-','') if backfill else collection_end(now(),os.environ.get('KIWOOM_TARGET_DATE'))
        target=datetime.strptime(end,'%Y%m%d').date().isoformat()
        state.update(requested_as_of=target,price_as_of=price_as_of)
        kiwoom_quotes={}
        if os.environ.get('KIWOOM_PRICE_ENABLED')=='1':
            try:
                from kiwoom_prices import refresh as refresh_kiwoom_prices
                kiwoom_quotes=refresh_kiwoom_prices(root,client,target)
                history=read(data/'index-price-history.json');price_as_of=history['meta']['as_of']
                state['price_status']='success';state['price_as_of']=price_as_of
            except Exception as exc:
                state['price_status']='failed';state['price_message']=str(exc)[:300]
                if (data/'kiwoom-price-quotes.json').exists():kiwoom_quotes=read(data/'kiwoom-price-quotes.json').get('stocks',{})
        benchmark=dict(history['benchmarks']);krx=KRXClient();quotes={}
        cap_quotes=read(data/'openapi-quotes.json').get('stocks',{}) if (data/'openapi-quotes.json').exists() else {}
        def fetch_quote_fields(code,d,prices):
            if d in kiwoom_quotes.get(code,{}) and d in benchmark:
                q=kiwoom_quotes[code][d]
                cap_quote=cap_quotes.get(code,{})
                cap=number(cap_quote.get('marketcap')) if cap_quote.get('date')==d else None
                return dict(close=q['close'],volume=q['volume'],benchmark=benchmark[d],turnover=q['turnover']/1e8,marketcap=cap/1e8 if cap is not None and cap>0 else None,price_source='Kiwoom REST ka10081',quote_pending=False)

            if d>price_as_of:
                return dict(close=None,volume=None,benchmark=None,turnover=None,marketcap=None)
            q=prices.get(d)
            if not q or q[0] is None or d not in benchmark:raise APIError('missing price '+code+' '+d)
            if d not in quotes:
                rows=krx.get('stocks',d.replace('-',''))+krx.get('kosdaq',d.replace('-',''))
                quotes[d]={krx_code(r['ISU_CD']):r for r in rows}
            qr=quotes[d].get(code,{});cap=number(qr.get('MKTCAP'));turnover=number(qr.get('ACC_TRDVAL'))
            if cap is None or cap<=0 or turnover is None or turnover<0:raise APIError('missing market cap/turnover '+code+' '+d)
            return dict(close=q[0],volume=q[1],benchmark=benchmark[d],turnover=turnover/1e8,marketcap=cap/1e8,quote_pending=False)
        failed_quote_dates={}
        def quote_fields(code,d,prices):
            try:
                if d in failed_quote_dates:raise KRXAPIError(failed_quote_dates[d])
                return fetch_quote_fields(code,d,prices)
            except (KRXAPIError,APIError) as exc:
                if isinstance(exc,KRXAPIError):failed_quote_dates[d]=str(exc)
                state['price_enrichment_status']='partial'
                warnings=state.setdefault('price_errors',[])
                item={'code':code,'date':d,'message':str(exc)[:300]}
                if len(warnings)<20 and item not in warnings:warnings.append(item)
                return dict(close=None,volume=None,benchmark=None,turnover=None,marketcap=None,quote_pending=True)
        boundary=target[:4]+'-01-01'
        baseline=max((d for d in benchmark if d<boundary),default=boundary)
        if backfill and baseline==boundary:raise APIError('YTD baseline price history missing')
        if os.environ.get('FLOW_BACKFILL_1Y')=='1':
            end_date=datetime.fromisoformat(target)
            try:boundary=end_date.replace(year=end_date.year-1).date().isoformat()
            except ValueError:boundary=end_date.replace(year=end_date.year-1,day=28).date().isoformat()
            baseline=max((d for d in benchmark if d<=boundary),default=boundary)
            backfill=any(min(r['date'] for r in read(data/f)['rows'])>baseline for f in ['index-market.json','market.json'])
        prepared=[];count=0;overlap=0
        for filename in ['index-market.json','market.json']:
            old=read(data/filename);bycode={}
            if old['meta']['as_of']>target:raise APIError('requested flow date older than published date')
            expected_dates=None
            state['scope']=filename
            state['input_meta']={k:old['meta'].get(k) for k in ['unit','price_basis','data_kind','as_of']}
            validate(root,old,filename+' (existing)')

            for r in old['rows']:bycode.setdefault(r['code'],[]).append(r)
            merged=[]
            for code,rows in sorted(bycode.items()):
                rows.sort(key=lambda r:r['date']);last=rows[-1]['date'];start=rows[max(0,len(rows)-25)]['date']
                if backfill:start=min(start,baseline)
                state['current_code']=code
                flows=client.flows(code,end,start)
                if target not in flows or not any(flows[target].get(k) is not None for k in ('foreign','pension','institution')):raise APIError('latest flow missing for '+code)
                prices={q[0]:q[1:] for q in history['stocks'].get(code,[])}
                dates={d for d in benchmark if last<d<=target}|{d for d in flows if last<d<=target and d>price_as_of}
                if expected_dates is None:expected_dates=dates
                if dates!=expected_dates:raise APIError('inconsistent flow dates for '+code)
                for r in rows:
                    if (r.get('close') is None or (r.get('marketcap') is None and cap_quotes.get(code,{}).get('date')==r['date'])) and r['date']<=price_as_of:
                        r={**r,**quote_fields(code,r['date'],prices)}
                    if r['date'] in flows:
                        # Explicit unit consistency check against prior KRX values, allowing rounded million-KRW observations.
                        mismatches=[]
                        for k in ['foreign','pension']:
                            a=r.get(k);b=flows[r['date']].get(k)
                            if a is not None and b is not None:
                                overlap+=1
                                if abs(a-b)>max(.05,abs(a)*.05):
                                    mismatches.append({'actor':k,'stored':a,'received':b})
                        if mismatches:
                            if old['meta'].get('unit')!='KRW_100M':raise APIError('overlap mismatch with unverified stored unit '+code)
                            state['overlap_warning_count']=state.get('overlap_warning_count',0)+1
                            warnings=state.setdefault('overlap_warnings',[])
                            if len(warnings)<30:warnings.append({'scope':filename,'code':code,'date':r['date'],'differences':mismatches,'action':'preserved_stored_observation'})
                            r={**r,'flow_revision_pending':True}
                        else:
                            r={**r,**flows[r['date']],'flow_source':'Kiwoom REST ka10059','flow_revision_pending':False}
                    merged.append(r)
                if backfill:dates=dates|{d for d in benchmark if baseline<=d<rows[0]['date']}
                for d in sorted(dates):
                    f=flows.get(d)
                    if backfill and d<rows[0]['date'] and (d not in prices or prices[d][0] is None):continue
                    if f is None or not any(f.get(k) is not None for k in ('foreign','pension','institution')):
                        raise APIError('missing investor observation '+code+' '+d)
                    merged.append({'date':d,'code':code,'name':rows[0]['name'],'sector':rows[0]['sector'],'foreign_ownership':None,'flow_source':'Kiwoom REST ka10059',**quote_fields(code,d,prices),**f})
                count+=1
                if count%25==0:print('Validated collection progress:',count,'stocks; cache hits:',client.cache_hits,flush=True)
            for r in merged:
                snap=fundamentals.get(r['code'],{})
                if snap.get('marketcap_date')==r['date'] and snap.get('marketcap',0)>0:r.update(marketcap=snap['marketcap'],marketcap_source=snap.get('marketcap_source'))
                if snap.get('foreign_ownership_date')==r['date']:r.update(foreign_ownership=snap['foreign_ownership'],foreign_ownership_date=r['date'])
            meta={**old['meta'],'as_of':target,'fetched_at':now().isoformat(),'source':('Kiwoom REST prices + investor flows (KRX market) · 기존 KRX 이력 보존' if kiwoom_quotes else 'KRX OpenAPI prices + Kiwoom REST investor flows (KRX market)'),'status':'unknown','price_basis':'raw','dividend_adjusted':False,'trading_dates':sorted(set(old['meta']['trading_dates'])|{d for d in benchmark if (baseline if backfill else old['meta']['trading_dates'][0])<=d<=target}),'notes':['수급: 키움 REST ka10059, KRX 시장 기준. 백만원을 억원으로 변환; 화면은 십억원.','최근 수급은 확정 여부 미확인. 연기금등은 국민연금 단독이 아님.','외국인 보유율은 별도 ka10008 보유 비중과 공급자 기준일로 표시. 미확보는 빈값 유지.']}
            meta['trading_dates']=sorted(set(meta['trading_dates'])|{r['date'] for r in merged})
            revision_count=sum(bool(r.get('flow_revision_pending')) for r in merged)
            meta['flow_revision_pending_rows']=revision_count
            if revision_count:meta['notes'].append('과거 수급 재조회 값 불일치 '+str(revision_count)+'행: 기존 값 유지, 정정 여부 검토 필요.')
            meta['price_as_of']=min(target,price_as_of)
            pending=min((r['date'] for r in merged if r.get('close') is None),default=None)
            if pending:meta['price_pending_from']=pending
            else:meta.pop('price_pending_from',None)
            if backfill:meta['ytd_backfill_baseline']=baseline
            merged.sort(key=lambda r:(r['code'],r['date']))
            observed_dates=sorted({r['date'] for r in merged if r['date']<=target})
            meta['window_dates']={str(n):{'from':observed_dates[-n:][0],'to':observed_dates[-1],'sessions':min(n,len(observed_dates))} for n in [5,10,20,60]} if observed_dates else {}
            meta.pop('reported_windows',None)
            # close is the stored original close; never label new raw quotes as adjusted.
            for row in merged:row['adjusted_close']=None
            result={'schema_version':2,'meta':meta,'rows':merged}
            validate(root,result,filename)
            prepared.append((filename,result))
            state['validated_scopes']=[name for name,_ in prepared]
        for filename,result in prepared:
            write_flow(data/filename,result)
            atomic(data/('index-status.json' if filename.startswith('index-') else 'status.json'),{'status':'success','as_of':target,'last_success_at':now().isoformat(),'price_as_of':min(target,price_as_of),'message':'키움 수급 갱신 · 주가 기준일 별도','web_login':False,'openapi_mode':False})
        state.update(status='success',as_of=target,processed_count=count,overlap_checks=overlap)
    except Exception as e:
        state.update(status='failed',message=str(e)[:400] if isinstance(e,(APIError,KRXAPIError)) else 'validation/processing failure: '+type(e).__name__)
    state['request_count']=client.calls;state['cache_hits']=client.cache_hits;atomic(data/'kiwoom-status.json',state);print(json.dumps(state,ensure_ascii=False));return 0 if state['status']=='success' else 1
if __name__=='__main__':
    if sys.argv[1:]==['--check']:
        end=collection_end(now())
        needed=refresh_needed(ROOT/'dist/data',end,os.environ.get('GITHUB_EVENT_NAME')=='workflow_dispatch')
        with open(os.environ['GITHUB_OUTPUT'],'a',encoding='utf-8') as output:
            output.write(f'needed={str(needed).lower()}\ntarget={end}\n')
        print(f'Kiwoom target: {end}; collection needed: {needed}')
    else:sys.exit(run())
