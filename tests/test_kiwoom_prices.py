import unittest,tempfile,pathlib,json,sys
from unittest.mock import Mock
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from kiwoom_prices import daily,refresh,numeric
class Prices(unittest.TestCase):
    def test_units_atomic_failure_and_krx_market(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=pathlib.Path(tmp);data=root/'dist/data';data.mkdir(parents=True)
            a,b='2026-12-11','2026-12-14'
            history={'meta':{'as_of':a},'benchmarks':[[a,2500]],'stocks':{'005930':[[a,100,10]]}}
            (data/'index-price-history.json').write_text(json.dumps(history))
            for f in ('index-market.json','market.json'):(data/f).write_text(json.dumps({'meta':{},'rows':[{'code':'005930','date':b,'close':None}]}))
            c=Mock(token='fixture')
            def post(path,body,headers):
                self.assertEqual(path,'/api/dostk/chart')
                if headers['api-id']=='ka20006':return {'inds_dt_pole_qry':[{'dt':'20261214','cur_prc':'251000'},{'dt':'20261211','cur_prc':'250000'}]},{}
                self.assertEqual(body['stk_cd'],'005930');self.assertEqual(body['upd_stkpc_tp'],'0')
                return {'stk_dt_pole_chart_qry':[{'dt':'20261214','cur_prc':'-110','trde_qty':'20','trde_prica':'1234'},{'dt':'20261211','cur_prc':'100','trde_qty':'10','trde_prica':'10'}]},{}
            c.post.side_effect=post
            q=refresh(root,c,b)
            self.assertEqual(q['005930'][b]['turnover'],1234000000)
            self.assertEqual(q['005930'][b]['close'],110)
            self.assertIsNone(q['005930'][b]['marketcap'])
            saved=json.loads((data/'index-price-history.json').read_text());self.assertEqual(saved['benchmarks'][-1],[b,2510])
            before=(data/'index-price-history.json').read_bytes()
            c.post.side_effect=lambda *a:({'inds_dt_pole_qry':[{'dt':'20261211','cur_prc':'250000'}]}, {})
            with self.assertRaises(ValueError):refresh(root,c,b)
            self.assertEqual((data/'index-price-history.json').read_bytes(),before)
    def test_duplicate_nonfinite_and_empty_rejected(self):
        c=Mock(token='fixture');c.post.return_value=({'r':[{'dt':'20261214'},{'dt':'20261214'}]}, {})
        with self.assertRaises(ValueError):daily(c,'api',{},'r','2026-12-11','2026-12-14')
        for v in ('nan','inf',''):
            with self.assertRaises(ValueError):numeric(v)
