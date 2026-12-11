import unittest
from pathlib import Path

from race_analysis.core import load_laps, load_pits, strategy_time, summarize


ROOT = Path(__file__).resolve().parents[1]


class AnalysisTests(unittest.TestCase):
    def test_sample_summary_excludes_pit_and_out_lap(self):
        report = summarize(load_laps(ROOT / "data/sample_laps.csv"), load_pits(ROOT / "data/sample_pits.csv"))
        self.assertEqual(report["Driver A"]["median_clean_pace_s"], 93.25)
        self.assertEqual(report["Driver A"]["median_fuel_burn_kg_per_lap"], 1.5)
        self.assertEqual(report["Driver A"]["median_pit_total_s"], 23.3)

    def test_strategy_adds_pit_cost_but_resets_degradation(self):
        base = strategy_time(10, [], 90, 25, 1, 20, .3, .02)
        stopped = strategy_time(10, [5], 90, 25, 1, 20, .3, .02)
        self.assertLess(stopped - base, 20)
        self.assertGreater(stopped, base)

    def test_invalid_strategy_rejected(self):
        with self.assertRaises(ValueError):
            strategy_time(10, [11], 90, 25, 1, 20, .3, .02)


if __name__ == "__main__":
    unittest.main()
