import importlib.util
import unittest
from pathlib import Path
SPEC=importlib.util.spec_from_file_location("exp069",Path(__file__).with_name("exp069_extreme_reversal.py"))
M=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(M)
class ExtremeReversalTests(unittest.TestCase):
 def test_single_highest_gainer_short_and_lowest_loser_long(self):
  longs,shorts=M.pick_extreme_reversal([("AAA",.40),("BBB",-.35),("CCC",.10),("DDD",-.20)])
  self.assertEqual(longs,["BBB"]);self.assertEqual(shorts,["AAA"])
 def test_tie_breaking_is_deterministic(self):
  longs,shorts=M.pick_extreme_reversal([("ZZZ",.2),("AAA",.2),("MMM",-.2),("BBB",-.2)])
  self.assertEqual(shorts,["AAA"]);self.assertEqual(longs,["BBB"])
 def test_requires_two_distinct_symbols(self):
  self.assertEqual(M.pick_extreme_reversal([("AAA",.2)]),([],[]))
 def test_no_stop_loss_and_tp_move(self):
  self.assertIsNone(M.SL_ROE);self.assertEqual(M.TP_ROE,.30);self.assertAlmostEqual(M.TP_MOVE,.20)
if __name__=="__main__":unittest.main()
