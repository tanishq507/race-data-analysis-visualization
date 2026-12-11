"""Command-line report generator."""

import argparse
import json
from pathlib import Path

from .core import load_laps, load_pits, strategy_time, summarize


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze race telemetry CSV files")
    parser.add_argument("--laps", required=True)
    parser.add_argument("--pits", required=True)
    parser.add_argument("--output", default="reports")
    args = parser.parse_args()
    laps, pits = load_laps(args.laps), load_pits(args.pits)
    report = {"drivers": summarize(laps, pits), "scenario_example": {
        "no_stop_s": strategy_time(12, [], 91, 30, 1.5, 22, 0.15, 0.035),
        "one_stop_lap_6_s": strategy_time(12, [6], 91, 30, 1.5, 22, 0.15, 0.035),
    }}
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    (output / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    try:
        from .plots import save_plots
    except ModuleNotFoundError as exc:
        if exc.name not in {"matplotlib", "seaborn"}:
            raise
        from .svg_plots import save_plots
        print("Matplotlib/Seaborn unavailable; wrote SVG charts instead.")
    save_plots(laps, pits, output)
    print(f"Wrote report to {output.resolve()}")


if __name__ == "__main__":
    main()
