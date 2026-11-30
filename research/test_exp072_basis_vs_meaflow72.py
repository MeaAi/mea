import datetime as dt
import unittest
import exp072_basis_vs_meaflow72 as exp

class Exp072Tests(unittest.TestCase):
    def test_fixed_window_is_90_calendar_days(self):
        self.assertEqual((exp.END-exp.START).days+1,90)
    def test_same_universe_as_basis(self):
        self.assertEqual(len(exp.SYMBOLS),13)
        self.assertIn("BTCUSDT",exp.SYMBOLS)
    def test_meaflow72_regime_policy_is_frozen(self):
        self.assertEqual(exp.POLICY,{"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"})
    def test_common_costs_and_leverage(self):
        self.assertEqual(exp.FEE_BP,5)
        self.assertEqual(exp.SLIP_BP,2)

if __name__=="__main__":
    unittest.main()
