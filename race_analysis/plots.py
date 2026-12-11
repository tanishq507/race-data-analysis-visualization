"""Static charts for sharing in a repository or report."""

from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns


def save_plots(laps, pits, output):
    sns.set_theme(style="whitegrid", palette="colorblind")
    grouped = defaultdict(list)
    for lap in laps:
        grouped[lap.driver].append(lap)

    for filename, y_attr, y_label in (
        ("lap_times.png", "lap_time_s", "Lap time (s)"),
        ("fuel_trend.png", "fuel_kg", "Fuel remaining (kg)"),
    ):
        fig, ax = plt.subplots(figsize=(9, 4.5))
        for driver, driver_laps in grouped.items():
            ax.plot([lap.lap for lap in driver_laps], [getattr(lap, y_attr) for lap in driver_laps], marker="o", label=driver)
        ax.set(xlabel="Lap", ylabel=y_label)
        ax.legend(title="Driver")
        fig.tight_layout()
        fig.savefig(output / filename, dpi=150)
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4))
    if pits:
        labels = [f"{p.driver} L{p.lap}" for p in pits]
        ax.bar(labels, [p.pit_lane_s for p in pits], label="Pit lane")
        ax.bar(labels, [p.stationary_s for p in pits], bottom=[p.pit_lane_s for p in pits], label="Stationary")
        ax.legend()
    else:
        ax.text(.5, .5, "No pit stops", transform=ax.transAxes, ha="center", va="center")
    ax.set(ylabel="Time (s)", title="Pit stop duration")
    fig.tight_layout()
    fig.savefig(output / "pit_stops.png", dpi=150)
    plt.close(fig)
