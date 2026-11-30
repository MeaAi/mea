import datetime as dt, unittest
from research.exp071_spot_perp_basis import make_ranks, spot_day_from_timestamp
class BasisRankTests(unittest.TestCase):
    def test_spot_microsecond_timestamp(self):
        ts=1790899200000000
        self.assertEqual(spot_day_from_timestamp(ts),dt.date(2026,10,2))
    def test_spot_millisecond_timestamp_compatibility(self):
        ts=1601510400000
        self.assertEqual(spot_day_from_timestamp(ts),dt.date(2020,10,1))
    def test_high_basis_long_low_basis_short(self):
        day=dt.date(2026,8,3); prev=day-dt.timedelta(days=1)
        daily={}; spot={}
        for i in range(13):
            s=f"S{i}USDT"; daily[s]={prev:(1,1,1,100,1)}; spot[s]={prev:(1,1,1,100+i,1)}
        a,b,d=make_ranks(daily,spot,day)
        self.assertEqual(len(a),6); self.assertEqual(sum(v>0 for v in a.values()),3)
        self.assertEqual(sum(v<0 for v in a.values()),3)
        self.assertEqual(a["S12USDT"],1/6); self.assertEqual(a["S0USDT"],-1/6)
        self.assertAlmostEqual(sum(abs(v) for v in a.values()),1.0)
    def test_control_is_deterministic_and_balanced(self):
        day=dt.date(2026,8,3); prev=day-dt.timedelta(days=1)
        daily={}; spot={}
        for i in range(13):
            s=f"S{i}USDT"; daily[s]={prev:(1,1,1,100,1)}; spot[s]={prev:(1,1,1,100+i,1)}
        a,b,_=make_ranks(daily,spot,day); _,b2,_=make_ranks(daily,spot,day)
        self.assertEqual(b,b2); self.assertEqual(sum(v>0 for v in b.values()),3)
        self.assertEqual(sum(v<0 for v in b.values()),3)
    def test_requires_six_aligned_pairs(self):
        day=dt.date(2026,8,3); prev=day-dt.timedelta(days=1)
        daily={"AUSDT":{prev:(1,1,1,1,1)}}; spot={"AUSDT":{prev:(1,1,1,1,1)}}
        a,b,d=make_ranks(daily,spot,day); self.assertFalse(a); self.assertFalse(b)
if __name__=="__main__": unittest.main()
