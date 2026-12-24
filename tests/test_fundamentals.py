import unittest,sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from kiwoom_fundamentals import parse_basic,foreign_record
class Fundamentals(unittest.TestCase):
    def test_cap_is_capture_date_and_exhaustion_is_not_ownership(self):
        x=parse_basic({'stk_cd':'005930','mac':'123,456','for_exh_rt':'99.9'},'005930','2026-12-24T14:00:00+09:00')
        self.assertEqual(x['marketcap'],123456);self.assertEqual(x['marketcap_date'],'2026-12-24');self.assertIsNone(x['foreign_ownership'])
        p={'stk_frgnr':[{'dt':'20261223','wght':'51.25','poss_stkcnt':'12345','limit_exh_rt':'90'},{'dt':'20261224','wght':'52','poss_stkcnt':'12400'}]}
        self.assertEqual(foreign_record(p,'2026-12-23')['foreign_ownership'],51.25)
        with self.assertRaises(ValueError):parse_basic({'stk_cd':'000001','mac':'123'},'005930','2026-12-24')
        with self.assertRaises(ValueError):foreign_record({'stk_frgnr':[{'dt':'20261223','limit_exh_rt':'90'}]},'2026-12-23')
    def test_dictionary_storage_roundtrip(self):
        from flow_storage import pack,unpack
        rows=[{'code':'005930','name':'삼성전자','foreign':None if i%2 else -1.123456,'sector':'반도체','flow_source':'Kiwoom REST ka10059'} for i in range(20)]
        x={'schema_version':2,'rows':rows};packed=pack(x)
        self.assertIn('code',packed['dictionaries']);self.assertEqual(unpack(packed),x)
        packed['rows'][0][packed['columns'].index('code')]=999
        with self.assertRaises(ValueError):unpack(packed)
