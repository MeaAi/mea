import datetime as dt, unittest
from research.exp070_liquid_winner_confirmation import pnl, make_ranks, months

class Exp070Tests(unittest.TestCase):
    def test_long_pnl(self):
        self.assertAlmostEqual(pnl(1,100,10,10,11),10)
    def test_long_loss(self):
        self.assertAlmostEqual(pnl(1,100,10,10,9),-10)
    def test_rank_confirmation_and_liquidity(self):
        d=dt.date(2026,8,3); rows={}
        for s,mult in [("AUSDT",1.2),("BUSDT",1.1),("CUSDT",1.0),("DUSDT",.9)]:
            x={}
            for k in range(1,32):
                day=d-dt.timedelta(days=k)
                close=100*(mult if k==1 else 1)
                # A and B have positive 7d continuation; C and D do not.
                if s=="AUSDT": close=100*(1.02**(31-k))
                elif s=="BUSDT": close=100*(1.01**(31-k))
                elif s=="CUSDT": close=100*(.99**(31-k))
                else: close=100*(.98**(31-k))
                x[day]=(close,close,close,close,1000+k)
            rows[s]=x
        a,b,diag=make_ranks(rows,d)
        self.assertEqual(diag["positive_liquidity_symbols"],4)
        self.assertEqual(diag["liquid_quartile_symbols"],1)
        self.assertTrue(set(a).issubset(set(b)))
    def test_months_include_liquidity_lookback_month(self):
        loaded = list(months())
        self.assertEqual(loaded[0], "2026-07")
        self.assertEqual(loaded[-1], "2026-10")

    def test_deterministic_empty(self):
        a,b,diag=make_ranks({},dt.date(2026,8,3))
        self.assertEqual((a,b),([],[]))
        self.assertEqual(diag["reason"],"fewer_than_4_eligible")
if __name__=="__main__":unittest.main()
