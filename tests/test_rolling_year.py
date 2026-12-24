import unittest,tempfile,pathlib,sys,json,os
from unittest.mock import Mock,patch
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
import kiwoom_flow as m
class RollingYear(unittest.TestCase):
    def test_backfill_adds_prior_year_baseline_and_preserves_existing_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=pathlib.Path(tmp);data=root/'dist/data';data.mkdir(parents=True)
            (root/'scripts').symlink_to(m.ROOT/'scripts',target_is_directory=True)
            ds=['2025-11-06','2025-12-30','2026-01-02','2026-11-06'];code='005930'
            rows=[dict(date=d,code=code,name='삼성전자',sector='반도체',close=100,volume=50,benchmark=100,marketcap=10,turnover=3,foreign=7,pension=4) for d in ds[1:]]
            meta=dict(as_of=ds[-1],trading_dates=ds[1:],unit='KRW_100M',price_basis='raw',dividend_adjusted=False,source='fixture',benchmark_name='KOSPI',data_kind='real',status='unknown',fetched_at=ds[-1]+'T00:00:00Z')
            for f in ['index-market.json','market.json']:(data/f).write_text(json.dumps(dict(schema_version=2,meta=meta,rows=rows)))
            (data/'index-price-history.json').write_text(json.dumps(dict(meta=dict(as_of=ds[-1]),benchmarks=[[d,100] for d in ds],stocks={code:[[d,100,50] for d in ds]})))
            c=Mock(calls=0,cache_hits=0);c.flows.return_value={d:dict(foreign=7,pension=4) for d in ds}
            k=Mock();k.get.side_effect=lambda market,date:[dict(ISU_CD=code,MKTCAP=1e9,ACC_TRDVAL=3e8)] if market=='stocks' else []
            with patch.object(m,'Client',return_value=c),patch.object(m,'KRXClient',return_value=k),patch.dict(os.environ,{'KIWOOM_TARGET_DATE':'20261106','FLOW_BACKFILL_1Y':'1'}):
                self.assertEqual(m.run(root),0)
            actual=m.read(data/'index-market.json');self.assertEqual([r['date'] for r in actual['rows']],ds);self.assertEqual(actual['rows'][1]['foreign'],7)
