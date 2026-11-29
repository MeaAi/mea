import importlib.util
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "exp067_audited_hourly",
    Path(__file__).with_name("exp067_audited_hourly.py"),
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class LinearPnlTests(unittest.TestCase):
    def test_long_profit_and_loss(self):
        self.assertAlmostEqual(MODULE.linear_pnl(1, 100, 100, 100, 110), 10.0)
        self.assertAlmostEqual(MODULE.linear_pnl(1, 100, 100, 100, 90), -10.0)

    def test_short_profit_and_loss(self):
        self.assertAlmostEqual(MODULE.linear_pnl(-1, 100, 100, 100, 90), 10.0)
        self.assertAlmostEqual(MODULE.linear_pnl(-1, 100, 100, 100, 110), -10.0)

    def test_split_path_reconciles(self):
        # Long: 100 -> 110 (profit 10), then 110 -> 105 (loss 5).
        pnl = MODULE.linear_pnl(1, 100, 100, 100, 110)
        pnl += MODULE.linear_pnl(1, 100, 100, 110, 105)
        self.assertAlmostEqual(pnl, 5.0)
        final_equity = 100 + pnl + 2 - 1 - 0.5 - 0.5
        self.assertAlmostEqual(final_equity, 100.0)

    def test_invalid_entry_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.linear_pnl(1, 100, 0, 100, 110)


if __name__ == "__main__":
    unittest.main()
