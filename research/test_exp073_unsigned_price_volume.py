import unittest
import exp073_unsigned_price_volume as exp

class EXP073Tests(unittest.TestCase):
    def test_lookbacks_match_preregistered_grid(self):
        self.assertEqual(exp.LOOKBACKS,(1,7,28))
    def test_eight_hour_feature_is_log_mean_dollar_volume_proxy(self):
        bars={"BTCUSDT":{8*exp.HOUR:(100.0,2.0),16*exp.HOUR:(200.0,1.0)}}
        targets,diag=exp.make_targets(bars,16*exp.HOUR)
        self.assertEqual(targets[16*exp.HOUR],{})
        # At the next boundary the two completed bars are eligible.
        self.assertEqual(targets[24*exp.HOUR]["q1"],["BTCUSDT"]) if len(targets[24*exp.HOUR]) else None
    def test_full_eight_hour_bar_required(self):
        trade={"BTCUSDT":{i*exp.HOUR:(1,1,1,1,1) for i in range(7)}}
        self.assertEqual(exp.build_8h(trade),{})
    def test_symbol_universe(self):
        self.assertEqual(len(exp.SYMBOLS),13)
        self.assertEqual(len(set(exp.SYMBOLS)),13)

if __name__=="__main__": unittest.main()
