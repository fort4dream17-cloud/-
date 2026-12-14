import sys,pathlib,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from kiwoom_flow import Client,APIError
class Headers(dict):pass
class TestKiwoom(unittest.TestCase):
    def client(self,rows):
        c=Client();c.token='test';c.post=lambda *a:({'stk_invsr_orgn':rows},Headers());return c
    def test_units_and_missing(self):
        f=self.client([{'dt':'20261106','frgnr_invsr':'-1234','penfnd_etc':'0'}]).flows('005930','20261106','20261106')['2026-11-06']
        self.assertEqual(f['foreign'],-12.34);self.assertEqual(f['pension'],0);self.assertIsNone(f['trust'])
    def test_future_rejected(self):
        with self.assertRaises(APIError):self.client([{'dt':'20261109'}]).flows('005930','20261106','20261106')
    def test_duplicates_rejected(self):
        with self.assertRaises(APIError):self.client([{'dt':'20261106'},{'dt':'20261106'}]).flows('005930','20261106','20261106')
if __name__=='__main__':unittest.main()

class TestPublication(unittest.TestCase):
    def test_partial_collection_never_replaces_market(self):
        import tempfile,json
        from unittest.mock import patch
        import kiwoom_flow as m
        with tempfile.TemporaryDirectory() as tmp:
            root=pathlib.Path(tmp);data=root/'dist/data';data.mkdir(parents=True)
            old={'schema_version':2,'meta':{'as_of':'2026-11-05'},'rows':[{'date':'2026-11-05','code':'005930','close':100,'foreign':100,'pension':1}]}
            (data/'index-market.json').write_text(json.dumps(old));before=(data/'index-market.json').read_bytes()
            (data/'index-price-history.json').write_text(json.dumps({'meta':{'as_of':'2026-11-06'},'benchmarks':[],'stocks':{}}))
            client=self.client if hasattr(self,'client') else Client()
            client.authenticate=lambda:None
            client.flows=lambda *a:{'2026-11-06':{'foreign':1},'2026-11-05':{'foreign':1}}
            with patch.object(m,'Client',return_value=client),patch.object(m,'validate'),patch.dict(m.os.environ,{'KIWOOM_TARGET_DATE':'20261106'}):self.assertEqual(m.run(root),1)
            self.assertEqual((data/'index-market.json').read_bytes(),before)
            state=json.loads((data/'kiwoom-status.json').read_text());self.assertEqual(state['status'],'failed');self.assertIn('overlap mismatch',state['message'])

class TestDiagnostics(unittest.TestCase):
    def test_oauth_error_and_redaction(self):
        from kiwoom_flow import http_failure
        raw=b'{"error":"invalid_request","error_description":"bad secret123","token":"private"}'
        value=http_failure(400,raw,{'Content-Type':'application/json'},['secret123'])
        self.assertIn('invalid_request',value);self.assertNotIn('secret123',value);self.assertNotIn('private',value)
    def test_html_body_is_not_published(self):
        from kiwoom_flow import http_failure
        value=http_failure(400,b'<title>Request Rejected</title>hidden secret',{'Content-Type':'text/html'})
        self.assertIn('Request Rejected',value);self.assertNotIn('hidden secret',value)

class TestCurlTransport(unittest.TestCase):
    def test_token_only_in_stdin_and_no_redirect(self):
        from unittest.mock import patch
        import subprocess,json
        c=Client();c.key='test-app-key';c.secret='test-secret'
        def fake(args,**kw):
            self.assertNotIn(c.key,' '.join(args));self.assertNotIn(c.secret,' '.join(args));self.assertNotIn('--location',args)
            self.assertIn(c.key,kw['input'].decode());self.assertIn(c.secret,kw['input'].decode())
            pathlib.Path(args[args.index('--dump-header')+1]).write_text('HTTP/1.1 200 OK\nContent-Type: application/json\n')
            return subprocess.CompletedProcess(args,0,b'{"return_code":0,"token":"sample-token"}|KIWOOM_HTTP_STATUS|200',b'')
        with patch('kiwoom_flow.subprocess.run',side_effect=fake):c.authenticate()
        self.assertEqual(c.token,'sample-token');self.assertEqual(c.calls,1)
    def test_ip_rejection_does_not_retry(self):
        from unittest.mock import patch
        import subprocess
        c=Client();c.key='key';c.secret='secret'
        def fake(args,**kw):
            pathlib.Path(args[args.index('--dump-header')+1]).write_text('HTTP/1.1 200 OK\nContent-Type: application/json\n')
            return subprocess.CompletedProcess(args,0,b'{"return_code":3,"return_msg":"8050: IP not registered"}|KIWOOM_HTTP_STATUS|200',b'')
        with patch('kiwoom_flow.subprocess.run',side_effect=fake) as call:
            with self.assertRaisesRegex(APIError,'8050'):c.authenticate()
            self.assertEqual(call.call_count,1)

class TestCache(unittest.TestCase):
    def test_same_end_reuses_cache_and_older_start_refetches(self):
        import tempfile,os
        from unittest.mock import patch,Mock
        with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{'KIWOOM_FLOW_CACHE':tmp}):
            c=Client();c._flows=Mock(return_value={'2026-11-06':{'foreign':1}})
            c.flows('005930','20261106','2026-10-01')
            c.flows('005930','20261106','2026-10-20')
            self.assertEqual(c._flows.call_count,1);self.assertEqual(c.cache_hits,1)
            c.flows('005930','20261106','2026-09-01')
            self.assertEqual(c._flows.call_count,2)

class TestTransientProviderFailure(unittest.TestCase):
    def test_business_error_retries_bounded_but_auth_does_not(self):
        from unittest.mock import Mock,patch
        c=Client();c._post=Mock(side_effect=[APIError('1631'),({'ok':True},{})])
        with patch('kiwoom_flow.time.sleep'):self.assertEqual(c.post('/api/dostk/stkinfo',{})[0],{'ok':True})
        self.assertEqual(c._post.call_count,2)
        c._post=Mock(side_effect=APIError('8050'))
        with self.assertRaises(APIError):c.post('/oauth2/token',{})
        self.assertEqual(c._post.call_count,1)

class TestIndependentPublication(unittest.TestCase):
    def test_publish_flow_while_price_lags_then_fill_prices_without_duplicate(self):
        import json,tempfile
        from unittest.mock import Mock,patch
        import kiwoom_flow as m
        with tempfile.TemporaryDirectory() as tmp:
            root=pathlib.Path(tmp);data=root/'dist/data';data.mkdir(parents=True)
            (root/'scripts').symlink_to(m.ROOT/'scripts',target_is_directory=True)
            a,b='2026-11-05','2026-11-06'
            row=dict(date=a,code='005930',name='삼성전자',sector='반도체',close=100,volume=50,benchmark=100,marketcap=10,turnover=3,foreign=7,pension=4)
            meta=dict(as_of=a,trading_dates=[a],unit='KRW_100M',price_basis='raw',dividend_adjusted=False,source='fixture',benchmark_name='KOSPI',data_kind='real',status='unknown',fetched_at=a+'T00:00:00Z')
            for filename in ('index-market.json','market.json'):
                (data/filename).write_text(json.dumps(dict(schema_version=2,meta=meta,rows=[row])))
            history=data/'index-price-history.json'
            def prices(as_of):
                dates=[a] if as_of==a else [a,b]
                history.write_text(json.dumps(dict(meta=dict(as_of=as_of),benchmarks=[[d,100] for d in dates],stocks={'005930':[[d,100,50] for d in dates]})))
            c=Mock(calls=0,cache_hits=0)
            c.flows.return_value={a:dict(foreign=7,pension=4),b:dict(foreign=8,pension=5)}
            krx=Mock()
            krx.get.side_effect=lambda market,date: [dict(ISU_CD='005930',MKTCAP=1000000000,ACC_TRDVAL=300000000)] if market=='stocks' else []
            with patch.object(m,'Client',return_value=c),patch.object(m,'KRXClient',return_value=krx),patch.dict(m.os.environ,{'KIWOOM_TARGET_DATE':'20261106'}):
                prices(a)
                self.assertTrue(m.refresh_needed(data,'20261106'))
                self.assertEqual(m.run(root),0)
                result=m.read(data/'index-market.json')
                self.assertEqual(result['meta']['as_of'],b)
                self.assertEqual(result['meta']['price_as_of'],a)
                self.assertEqual(result['meta']['price_pending_from'],b)
                self.assertEqual(result['rows'][-1]['foreign'],8)
                self.assertIsNone(result['rows'][-1]['close'])
                krx.get.assert_not_called()
                self.assertFalse(m.refresh_needed(data,'20261106'))
                prices(b)
                krx.get.side_effect=m.KRXAPIError('sto/stk_bydd_trd 응답 미확인 (TimeoutError)')
                self.assertEqual(m.run(root),0)
                failed_price=m.read(data/'index-market.json')
                self.assertEqual(failed_price['meta']['as_of'],b)
                self.assertEqual(failed_price['rows'][-1]['foreign'],8)
                self.assertTrue(failed_price['rows'][-1]['quote_pending'])
                status=json.loads((data/'kiwoom-status.json').read_text())
                self.assertEqual(status['price_enrichment_status'],'partial')
                self.assertIn('TimeoutError',status['price_errors'][0]['message'])
                krx.get.side_effect=lambda market,date: [dict(ISU_CD='005930',MKTCAP=1000000000,ACC_TRDVAL=300000000)] if market=='stocks' else []
                self.assertTrue(m.refresh_needed(data,'20261106'))
                self.assertEqual(m.run(root),0)
                result=m.read(data/'index-market.json')
                self.assertEqual(result['meta']['price_as_of'],b)
                self.assertNotIn('price_pending_from',result['meta'])
                self.assertEqual([r['date'] for r in result['rows']],[a,b])
                self.assertEqual(result['rows'][-1]['close'],100)
                self.assertFalse(m.refresh_needed(data,'20261106'))
                c.flows.return_value={a:dict(foreign=70,pension=4),b:dict(foreign=8,pension=5)}
                self.assertEqual(m.run(root),0)
                revised=m.read(data/'index-market.json')
                self.assertEqual(revised['rows'][0]['foreign'],7)
                self.assertTrue(revised['rows'][0]['flow_revision_pending'])
                self.assertEqual(revised['rows'][-1]['foreign'],8)
                self.assertEqual(revised['meta']['flow_revision_pending_rows'],1)
                self.assertGreater(json.loads((data/'kiwoom-status.json').read_text())['overlap_warning_count'],0)
                before=(data/'index-market.json').read_bytes()
                c.flows.return_value={a:dict(foreign=7,pension=4)}
                self.assertEqual(m.run(root),1)
                self.assertEqual((data/'index-market.json').read_bytes(),before)
