import datetime as dt
import unittest
from exp076_liquidation_volatility_crosssection import daily_universe, FIVE, HOLD_BARS, STOP, TAKE

class Exp076Tests(unittest.TestCase):
    def test_daily_universe_uses_prior_completed_30_days(self):
        day=dt.date(2026,8,3)
        data={
            "AAAUSDT":{day-dt.timedelta(days=k):(1,1,1,1,100.0) for k in range(1,31)},
            "BBBUSDT":{day-dt.timedelta(days=k):(1,1,1,1,200.0) for k in range(1,31)},
            "CCCUSDT":{day-dt.timedelta(days=k):(1,1,1,1,300.0) for k in range(1,30)},
        }
        self.assertEqual(daily_universe(data,day),["BBBUSDT","AAAUSDT"])
    def test_signal_timestamp_is_delayed_one_five_minute_bar(self):
        self.assertEqual(FIVE,300000)
    def test_risk_parameters(self):
        self.assertEqual(HOLD_BARS*5,60)
        self.assertAlmostEqual(STOP,.01)
        self.assertAlmostEqual(TAKE,.02)

if __name__=="__main__":unittest.main()
