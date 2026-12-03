import csv
import importlib.util
import tempfile
import unittest
import zipfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("binance_public_pipeline.py")
spec = importlib.util.spec_from_file_location("binance_public_pipeline", MODULE_PATH)
pipeline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pipeline)


def make_archive(path, days, omit_indices=(), buyer_maker_values=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        with zf.open("trades.csv", "w") as raw:
            import io
            text = io.TextIOWrapper(raw, encoding="utf-8", newline="")
            writer = csv.writer(text)
            for i, day in enumerate(days):
                if i in omit_indices:
                    continue
                ts = int(datetime(day.year, day.month, day.day, 12, tzinfo=timezone.utc).timestamp() * 1000)
                # Binance aggTrades seven-column schema:
                # aggTradeId, price, qty, firstTradeId, lastTradeId, time, isBuyerMaker
                maker = buyer_maker_values[i] if buyer_maker_values is not None else False
                writer.writerow([i, "100", "10", i, i, ts, str(maker).lower()])
            text.flush()
            # ZipFile owns the underlying stream; do not close the wrapper here.


class SizeTailHistoryTests(unittest.TestCase):
    def test_missing_utc_day_is_inserted_as_zero_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            days = [date(2024, 1, 1) + timedelta(days=i) for i in range(32)]
            archive = Path(tmp) / "synthetic.zip"
            make_archive(archive, days, omit_indices={5})
            state = {"days": pipeline.deque(), "first_day": None, "last_day": None}
            _, meta = pipeline.load_aggtrades(archive, 100000, state)
            thresholds = meta["size_tail"]["daily_thresholds"]
            feb_1 = thresholds["2024-02-01"]
            self.assertTrue(feb_1["ready"])
            self.assertEqual(feb_1["prior_days"], 30)
            self.assertEqual(len(state["days"]), 30)
            self.assertEqual(state["last_day"], date(2024, 2, 1))

    def test_month_file_boundary_preserves_rolling_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            days = [date(2024, 1, 1) + timedelta(days=i) for i in range(35)]
            first = Path(tmp) / "jan.zip"
            second = Path(tmp) / "feb.zip"
            make_archive(first, days[:20])
            make_archive(second, days[20:])
            state = {"days": pipeline.deque(), "first_day": None, "last_day": None}
            pipeline.load_aggtrades(first, 100000, state)
            _, meta = pipeline.load_aggtrades(second, 100000, state)
            thresholds = meta["size_tail"]["daily_thresholds"]
            self.assertTrue(thresholds["2024-02-01"]["ready"])
            self.assertEqual(thresholds["2024-02-01"]["prior_days"], 30)

    def test_flow_vector_keeps_18_fields_and_side_mapping(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "sides.zip"
            make_archive(archive, [date(2024, 1, 1), date(2024, 1, 1)], buyer_maker_values=[False, True])
            flow, meta = pipeline.load_aggtrades(archive, 100000)
            minute = next(iter(flow))
            self.assertEqual(len(flow[minute]), 18)
            self.assertEqual(meta["rows"], 2)
            self.assertEqual(flow[minute][0], 10.0)  # buyer_is_maker=false: aggressive buy
            self.assertEqual(flow[minute][1], 10.0)  # buyer_is_maker=true: aggressive sell
            self.assertEqual(flow[minute][4], 1.0)
            self.assertEqual(flow[minute][5], 1.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
