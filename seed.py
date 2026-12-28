"""Seed salt pans and initial brine density readings."""

from __future__ import annotations

import datetime as dt
import sys

import pixeltable as pxt


PANS = [
    {"pan_id": "gue-01", "basin": "Guerande", "area_m2": 420.0, "target_baume": 25.5, "surface_type": "clay", "nominal_depth_cm": 6.5},
    {"pan_id": "gue-02", "basin": "Guerande", "area_m2": 380.0, "target_baume": 26.0, "surface_type": "clay", "nominal_depth_cm": 5.0},
    {"pan_id": "cam-01", "basin": "Camargue", "area_m2": 1200.0, "target_baume": 25.8, "surface_type": "silt", "nominal_depth_cm": 9.0},
    {"pan_id": "cam-02", "basin": "Camargue", "area_m2": 950.0, "target_baume": 26.5, "surface_type": "silt", "nominal_depth_cm": 8.0},
    {"pan_id": "mar-01", "basin": "Maras", "area_m2": 45.0, "target_baume": 27.0, "surface_type": "terrace-stone", "nominal_depth_cm": 11.0},
    {"pan_id": "mar-02", "basin": "Maras", "area_m2": 52.0, "target_baume": 26.2, "surface_type": "terrace-stone", "nominal_depth_cm": 10.5},
]


def seed(target_dir: str = "saltpans") -> None:
    pans = pxt.get_table(f"{target_dir}/salt_pans")
    readings = pxt.get_table(f"{target_dir}/brine_readings")

    existing_pans = {r["pan_id"] for r in pans.select(pans.pan_id).collect()}
    to_add = [p for p in PANS if p["pan_id"] not in existing_pans]
    if to_add:
        pans.insert(to_add)

    base_ts = dt.datetime(2026, 12, 28, 8, 0, tzinfo=dt.timezone.utc)
    sample_readings = [
        {"reading_id": "r-0001", "pan_id": "gue-01", "recorded_at": base_ts, "specific_gravity": 1.045, "temp_c": 19.5, "wind_kph": 16.0, "humidity_pct": 62.0, "depth_cm": 14.0},
        {"reading_id": "r-0002", "pan_id": "gue-01", "recorded_at": base_ts + dt.timedelta(hours=2), "specific_gravity": 1.125, "temp_c": 22.0, "wind_kph": 19.0, "humidity_pct": 54.0, "depth_cm": 10.5},
        {"reading_id": "r-0003", "pan_id": "gue-02", "recorded_at": base_ts + dt.timedelta(hours=3), "specific_gravity": 1.215, "temp_c": 24.5, "wind_kph": 21.0, "humidity_pct": 48.0, "depth_cm": 5.8},
        {"reading_id": "r-0004", "pan_id": "cam-01", "recorded_at": base_ts + dt.timedelta(hours=4), "specific_gravity": 1.222, "temp_c": 28.0, "wind_kph": 26.0, "humidity_pct": 41.0, "depth_cm": 7.2},
        {"reading_id": "r-0005", "pan_id": "cam-02", "recorded_at": base_ts + dt.timedelta(hours=5), "specific_gravity": 1.262, "temp_c": 29.0, "wind_kph": 24.0, "humidity_pct": 38.0, "depth_cm": 4.0},
        {"reading_id": "r-0006", "pan_id": "mar-01", "recorded_at": base_ts + dt.timedelta(hours=6), "specific_gravity": 1.228, "temp_c": 21.0, "wind_kph": 14.0, "humidity_pct": 45.0, "depth_cm": 8.5},
    ]
    existing_r = {r["reading_id"] for r in readings.select(readings.reading_id).collect()}
    new_r = [r for r in sample_readings if r["reading_id"] not in existing_r]
    if new_r:
        readings.insert(new_r)

    print(f"Seeded {target_dir}: pans={pans.count()}, readings={readings.count()}")


if __name__ == "__main__":
    seed(sys.argv[1] if len(sys.argv) > 1 else "saltpans")
