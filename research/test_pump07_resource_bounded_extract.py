import importlib.util
import unittest
from pathlib import Path
from datetime import datetime, timezone

MODULE_PATH=Path(__file__).with_name("pump07_resource_bounded_extract.py")
spec=importlib.util.spec_from_file_location("pump07_extract",MODULE_PATH)
extract=importlib.util.module_from_spec(spec); spec.loader.exec_module(extract)

class ResourceBoundedExtractionTests(unittest.TestCase):
    def test_targets_are_exactly_48_hours_and_anchor_exclusive(self):
        rec={"symbol":"TESTUSDT","events":[{"event_utc":"2026-01-03T12:00:00Z","control_utc":"2026-01-04T00:00:00Z"}]}
        targets=extract.build_targets(rec,78)
        self.assertEqual(len(targets),2)
        for t in targets:
            self.assertEqual(t["anchor_ms"]-t["start_ms"],2880*60000)
            self.assertEqual(t["anchor_ms"]-t["history_start_ms"],78*86400000)
            self.assertEqual(t["role"],"event" if "12:00" in t["anchor_utc"] else "control")

    def test_month_range_is_chronological_and_inclusive(self):
        self.assertEqual(list(extract.P.months_between("2025-11", "2026-02")),
                         ["2025-11", "2025-12", "2026-01", "2026-02"])

    def test_feature_row_has_stable_schema_and_side_mapping(self):
        bar={"open":1.,"high":2.,"low":.5,"close":1.5,"volume":10.,
             "quote_volume":15.,"trades":2,"taker_buy_base":4.,"taker_buy_quote":6.}
        flow={100:[3.,1.,4.,2.,1.,1.,0.,0.,.8,1.9,2.,20.,12.,8.,1.,10.,6.,4.]}
        row=extract.feature_row(100,bar,flow,True)
        self.assertEqual(len(row),len(extract.HEADER))
        self.assertEqual(row[-1],1)
        self.assertAlmostEqual(row[18],.5)

if __name__=="__main__": unittest.main(verbosity=2)
