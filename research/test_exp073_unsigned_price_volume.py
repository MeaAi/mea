import unittest
import exp073_unsigned_price_volume as exp

class EXP073Tests(unittest.TestCase):
    def test_lookbacks_match_preregistered_grid(self):
        self.assertEqual(exp.LOOKBACKS,(1,7,28))
    def test_signal_uses_only_completed_eight_hour_bars(self):
        t=int(exp.START.timestamp()*1000)
        bars={}
        for i in range(10):
            s=f"S{i:02d}"
            bars[s]={t-16*exp.HOUR:(100+i,10),t-8*exp.HOUR:(110+i,10)}
        targets,diag=exp.make_targets(bars,16*exp.HOUR)
        self.assertEqual(diag[0]["eligible"],10)
        self.assertEqual(diag[0]["status"],"ok")
        self.assertEqual(len(targets[t]["q1"]),2)
        self.assertEqual(len(targets[t]["q5"]),2)
    def test_full_eight_hour_bar_required(self):
        trade={"BTCUSDT":{i*exp.HOUR:(1,1,1,1,1) for i in range(7)}}
        self.assertEqual(exp.build_8h(trade),{})
    def test_symbol_universe(self):
        self.assertEqual(len(exp.SYMBOLS),13)
        self.assertEqual(len(set(exp.SYMBOLS)),13)

if __name__=="__main__": unittest.main()
