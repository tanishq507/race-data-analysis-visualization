# Race Data Analysis and Visualization

A reproducible portfolio reconstruction of the race analytics project described in my résumé. It reads lap telemetry and pit-stop CSV files, summarizes pace and fuel use, tests pit strategies, and generates charts. The bundled data is **synthetic**; it is not real race data and does not substantiate any measured percentage improvement.

## Run

```bash
python -m venv .venv
python -m race_analysis.cli --laps data/sample_laps.csv --pits data/sample_pits.csv --output reports
python -m unittest discover -s tests -v
```

The CLI works with the Python standard library and writes `summary.json` plus three SVG charts. For Matplotlib and Seaborn PNG charts, run `python -m pip install -r requirements.txt` first. Use your own CSVs with the same columns to analyze real sessions.

## Input format

`laps`: `driver,lap,lap_time_s,fuel_kg,sector_1_s,sector_2_s,sector_3_s`

`pits`: `driver,lap,stationary_s,pit_lane_s`

All times are seconds. Every numeric value must be finite and nonnegative; lap numbers start at 1. Missing or malformed rows fail with a useful error. A pit stop's total time is stationary plus lane time.

## Methods and limits

- Clean pace excludes the in-lap and out-lap for each pit stop, then uses the median lap time. This avoids a slow pit lap dominating the estimate.
- Fuel burn is the median positive fuel drop between adjacent laps, ignoring refuels and missing laps.
- The strategy comparison uses a deliberately simple model: `base_pace + fuel_slope * fuel_remaining + degradation_slope * stint_lap`, plus pit lane and stationary costs. It is a scenario tool, not a race simulator or causal estimate.
- The synthetic example is deterministic and small. Replace it with timestamped telemetry and actual race conditions before drawing performance conclusions.

Built using the [ECC](https://github.com/affaan-m/ECC) plan, test, implement, and review workflow.
