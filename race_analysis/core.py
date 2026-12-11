"""Pure analysis functions, independent of the charting stack."""

import csv
import math
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import median


@dataclass(frozen=True)
class Lap:
    driver: str
    lap: int
    lap_time_s: float
    fuel_kg: float
    sector_1_s: float
    sector_2_s: float
    sector_3_s: float


@dataclass(frozen=True)
class Pit:
    driver: str
    lap: int
    stationary_s: float
    pit_lane_s: float

    @property
    def total_s(self) -> float:
        return self.stationary_s + self.pit_lane_s


def _number(value: str, field: str, row: int, *, integer: bool = False) -> float | int:
    try:
        result = int(value) if integer else float(value)
    except (ValueError, TypeError) as exc:
        raise ValueError(f"row {row}: invalid {field}: {value!r}") from exc
    if not math.isfinite(result) or result < (1 if integer and field == "lap" else 0):
        raise ValueError(f"row {row}: {field} must be finite and nonnegative")
    return result


def _rows(path: str | Path, columns: set[str]):
    with Path(path).open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        missing = columns - set(reader.fieldnames or ())
        if missing:
            raise ValueError(f"{path}: missing columns: {', '.join(sorted(missing))}")
        for row_number, row in enumerate(reader, 2):
            yield row_number, row


def load_laps(path: str | Path) -> list[Lap]:
    columns = {"driver", "lap", "lap_time_s", "fuel_kg", "sector_1_s", "sector_2_s", "sector_3_s"}
    result = []
    seen = set()
    for row_number, row in _rows(path, columns):
        driver = (row["driver"] or "").strip()
        if not driver:
            raise ValueError(f"row {row_number}: driver is required")
        values = {key: _number(row[key], key, row_number, integer=key == "lap") for key in columns - {"driver"}}
        key = driver, values["lap"]
        if key in seen:
            raise ValueError(f"row {row_number}: duplicate driver/lap {key}")
        seen.add(key)
        if abs(sum(values[f"sector_{i}_s"] for i in (1, 2, 3)) - values["lap_time_s"]) > 0.05:
            raise ValueError(f"row {row_number}: sector times do not sum to lap time")
        result.append(Lap(driver=driver, **values))
    if not result:
        raise ValueError(f"{path}: no laps")
    return sorted(result, key=lambda lap: (lap.driver, lap.lap))


def load_pits(path: str | Path) -> list[Pit]:
    result = []
    for row_number, row in _rows(path, {"driver", "lap", "stationary_s", "pit_lane_s"}):
        driver = (row["driver"] or "").strip()
        if not driver:
            raise ValueError(f"row {row_number}: driver is required")
        result.append(Pit(driver, _number(row["lap"], "lap", row_number, integer=True),
                          _number(row["stationary_s"], "stationary_s", row_number),
                          _number(row["pit_lane_s"], "pit_lane_s", row_number)))
    return result


def summarize(laps: list[Lap], pits: list[Pit]) -> dict:
    by_driver = defaultdict(list)
    pit_by_driver = defaultdict(list)
    for lap in laps:
        by_driver[lap.driver].append(lap)
    for pit in pits:
        pit_by_driver[pit.driver].append(pit)
    if set(pit_by_driver) - set(by_driver):
        raise ValueError("pit data contains an unknown driver")
    output = {}
    for driver, driver_laps in by_driver.items():
        pit_laps = {pit.lap for pit in pit_by_driver[driver]}
        clean = [lap.lap_time_s for lap in driver_laps if lap.lap not in pit_laps and lap.lap - 1 not in pit_laps]
        drops = [previous.fuel_kg - current.fuel_kg for previous, current in zip(driver_laps, driver_laps[1:])
                 if current.lap == previous.lap + 1 and previous.fuel_kg > current.fuel_kg]
        output[driver] = {
            "laps": len(driver_laps),
            "median_clean_pace_s": median(clean) if clean else None,
            "best_lap_s": min(lap.lap_time_s for lap in driver_laps),
            "median_fuel_burn_kg_per_lap": median(drops) if drops else None,
            "pit_stops": len(pit_by_driver[driver]),
            "median_pit_total_s": median(p.total_s for p in pit_by_driver[driver]) if pit_by_driver[driver] else None,
        }
    return output


def strategy_time(laps: int, pit_laps: list[int], base_pace_s: float, fuel_kg: float,
                  fuel_burn_kg: float, pit_cost_s: float, degradation_s_per_lap: float,
                  fuel_penalty_s_per_kg: float) -> float:
    """Estimate elapsed time for one simple, no-refuelling race scenario."""
    if laps < 1 or any(x <= 0 or not math.isfinite(x) for x in
                       (base_pace_s, fuel_kg, fuel_burn_kg, pit_cost_s, degradation_s_per_lap,
                        fuel_penalty_s_per_kg)):
        raise ValueError("scenario inputs must be finite and positive")
    if fuel_kg < laps * fuel_burn_kg:
        raise ValueError("insufficient starting fuel")
    if pit_laps != sorted(set(pit_laps)) or any(lap < 1 or lap >= laps for lap in pit_laps):
        raise ValueError("pit laps must be unique, sorted, and before the final lap")
    elapsed = 0.0
    stint_lap = 0
    pit_set = set(pit_laps)
    for lap in range(1, laps + 1):
        stint_lap += 1
        remaining_fuel = fuel_kg - (lap - 1) * fuel_burn_kg
        elapsed += base_pace_s + fuel_penalty_s_per_kg * remaining_fuel + degradation_s_per_lap * stint_lap
        if lap in pit_set:
            elapsed += pit_cost_s
            stint_lap = 0
    return round(elapsed, 3)
