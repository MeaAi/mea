import unittest
from pump_live_signal_scanner_target import evaluate_klines

class ScannerTests(unittest.TestCase):
    def make_rows(self, r12=0.02, r3=0.002, recovery=0.04):
        # 1081 synthetic contiguous candles; all are closed.
        base_ms = 1_600_000_000_000
        rows=[]
        for i in range(1081):
            price=100.0
            if i == 0: price=100.0
            if i == 360: price=100.0
            if i == 900: price=100.0*(1+r12)/(1+r3)
            if i == 1080: price=100.0*(1+r12)
            low=price/(1+recovery) if i==500 else price*0.999
            t=base_ms+i*60_000
            rows.append([t,str(price),str(price),str(low),str(price),"1",t+59_999,"0","0","0","0","0"])
        return rows
    def test_detects_candidate_and_threshold_price(self):
        # Directly create a valid synthetic path: start=100, 12h ref=100,
        # 3h ref sufficiently lower than latest, 18h low below current.
        rows=self.make_rows()
        result,status=evaluate_klines("TESTUSDT",rows)
        self.assertEqual(status,"signal")
        self.assertAlmostEqual(result["target_price_20pct"],result["current_price"]*1.2)
        self.assertEqual(result["target_kind"],"event_threshold_not_forecast")
    def test_rejects_short_history(self):
        result,status=evaluate_klines("TESTUSDT",self.make_rows()[:100])
        self.assertIsNone(result)
        self.assertEqual(status,"insufficient_klines")

if __name__ == "__main__":
    unittest.main()
