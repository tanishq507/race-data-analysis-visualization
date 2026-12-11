"""Dependency-free fallback charts when Matplotlib is unavailable."""

from collections import defaultdict
from html import escape


COLORS = ("#167d7f", "#dc6b32", "#694ab7", "#bd345f")


def _line_chart(grouped, attr, title, output):
    values = [getattr(lap, attr) for laps in grouped.values() for lap in laps]
    lap_numbers = [lap.lap for laps in grouped.values() for lap in laps]
    low, high = min(values), max(values)
    high = high if high > low else low + 1
    max_lap = max(lap_numbers)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="480" viewBox="0 0 900 480">',
             '<rect width="900" height="480" fill="white"/>',
             f'<text x="70" y="40" font-size="24" font-family="sans-serif">{escape(title)}</text>',
             '<path d="M70 70 V400 H840" fill="none" stroke="#333" stroke-width="2"/>']
    for index, (driver, laps) in enumerate(grouped.items()):
        color = COLORS[index % len(COLORS)]
        points = [(70 + 770 * (lap.lap - 1) / max(1, max_lap - 1),
                   400 - 300 * (getattr(lap, attr) - low) / (high - low)) for lap in laps]
        path = ' '.join(f'{x:.1f},{y:.1f}' for x, y in points)
        parts.append(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="3"/>')
        parts.append(f'<text x="{70 + 180 * index}" y="450" font-size="15" fill="{color}" font-family="sans-serif">{escape(driver)}</text>')
    parts.append('</svg>')
    output.write_text('\n'.join(parts), encoding='utf-8')


def save_plots(laps, pits, output):
    grouped = defaultdict(list)
    for lap in laps:
        grouped[lap.driver].append(lap)
    _line_chart(grouped, "lap_time_s", "Lap times (seconds)", output / "lap_times.svg")
    _line_chart(grouped, "fuel_kg", "Fuel remaining (kg)", output / "fuel_trend.svg")
    max_total = max((pit.total_s for pit in pits), default=1)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="480" viewBox="0 0 900 480">',
             '<rect width="900" height="480" fill="white"/>',
             '<text x="70" y="40" font-size="24" font-family="sans-serif">Pit stop durations (seconds)</text>']
    for index, pit in enumerate(pits):
        x = 70 + index * 130
        lane = 300 * pit.pit_lane_s / max_total
        stationary = 300 * pit.stationary_s / max_total
        parts.append(f'<rect x="{x}" y="{400 - lane}" width="60" height="{lane}" fill="#167d7f"/>')
        parts.append(f'<rect x="{x}" y="{400 - lane - stationary}" width="60" height="{stationary}" fill="#dc6b32"/>')
        parts.append(f'<text x="{x}" y="425" font-size="13" font-family="sans-serif">{escape(pit.driver)} L{pit.lap}</text>')
    if not pits:
        parts.append('<text x="350" y="230" font-size="18" font-family="sans-serif">No pit stops</text>')
    parts.append('</svg>')
    (output / "pit_stops.svg").write_text('\n'.join(parts), encoding='utf-8')
