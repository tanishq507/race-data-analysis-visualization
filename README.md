# Race Data Analysis and Visualization

A Python project for analyzing race telemetry, comparing driver pace, and exploring pit-stop strategy. It reads lap and pit-stop CSV files and generates a JSON summary with charts.

## Features

- **Race performance analysis**
  - Compare lap times, clean pace, and best laps for each driver
  - Track fuel use across consecutive laps
  - Exclude pit and out laps from the clean-pace calculation
- **Pit-stop analysis**
  - Break down stationary and pit-lane time
  - Compare total stop duration by driver
- **Strategy scenarios**
  - Estimate race time for different pit laps using fuel, tyre-degradation, and pit-cost inputs
- **Visualizations**
  - Generate lap-time, fuel-trend, and pit-stop charts
  - Use SVG charts by default, or PNG charts with Matplotlib and Seaborn installed

## Tech Stack

Python, CSV, JSON, Matplotlib, and Seaborn. The core analysis and SVG charts also run with the Python standard library alone.

## Setup Instructions

1. Clone the repository:

   ```bash
   git clone https://github.com/tanishq507/race-data-analysis-visualization.git
   cd race-data-analysis-visualization
   ```

2. Run the sample analysis:

   ```bash
   python -m race_analysis.cli --laps data/sample_laps.csv --pits data/sample_pits.csv --output reports
   ```

3. For Matplotlib and Seaborn PNG charts, install the optional dependencies first:

   ```bash
   python -m pip install -r requirements.txt
   ```

The report is written to `reports/`. Without the optional dependencies, it contains `summary.json` and three SVG charts. With them, it contains `summary.json` and three PNG charts.

## Input Data

The lap CSV needs these columns:

```text
driver,lap,lap_time_s,fuel_kg,sector_1_s,sector_2_s,sector_3_s
```

The pit-stop CSV needs these columns:

```text
driver,lap,stationary_s,pit_lane_s
```

All times are in seconds. Lap numbers start at 1. Invalid or missing values produce an error instead of a misleading report.

## Testing

Run the unit tests:

```bash
python -m unittest discover -s tests -v
```

The tests cover clean-pace filtering, fuel burn, pit-stop totals, and strategy input validation.

## Code Organization

- `race_analysis/core.py`: CSV validation and analysis functions
- `race_analysis/cli.py`: command-line report generation
- `race_analysis/plots.py`: Matplotlib and Seaborn charts
- `race_analysis/svg_plots.py`: dependency-free SVG charts
- `data/`: sample input files
- `tests/`: analysis tests

## Notes

This is a new version built without the original project files. The included race data is synthetic, and the strategy model is a simplified scenario estimate. It does not verify the 10% improvement mentioned in my résumé.
