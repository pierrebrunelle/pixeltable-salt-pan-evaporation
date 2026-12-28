"""Pure-Python brine chemistry and evaporation UDFs for salt pan telemetry."""

import pixeltable as pxt


@pxt.udf
def baume_from_sg(specific_gravity: float) -> float:
    """Convert specific gravity (>1.0) to degrees Baume for heavy liquids."""
    if specific_gravity <= 1.0:
        return 0.0
    return round(145.0 * (1.0 - 1.0 / specific_gravity), 2)


@pxt.udf
def crystallization_stage(baume: float, temp_c: float) -> str:
    """Classify brine evaporation stage from degrees Baume and temperature."""
    if baume < 10.0:
        return "seawater"
    if baume < 15.0:
        return "concentrating"
    if baume < 25.0:
        return "gypsum_precip"
    if baume < 29.5:
        return "halite_harvest" if temp_c >= 18.0 else "halite_slow"
    return "bittern_drain"


@pxt.udf
def evap_rate_mm_day(
    wind_kph: float, temp_c: float, humidity_pct: float, baume: float
) -> float:
    """Estimate daily evaporation rate (mm/day) with salinity depression."""
    humidity_factor = max(0.05, 1.0 - humidity_pct / 100.0)
    salinity_factor = max(0.45, 1.0 - 0.014 * baume)
    raw = (0.18 * max(temp_c, 0.0) + 0.12 * max(wind_kph, 0.0)) * humidity_factor
    return round(raw * salinity_factor, 2)


@pxt.udf
def harvest_readiness_score(baume: float, depth_cm: float, evap_mm: float) -> float:
    """Compute a 0-100 salt harvest readiness score."""
    if baume >= 29.5:
        return 15.0
    baume_pts = min(60.0, max(0.0, (baume - 15.0) * 6.0))
    depth_pts = 25.0 if 3.0 <= depth_cm <= 12.0 else max(0.0, 25.0 - abs(depth_cm - 7.5) * 2.5)
    evap_pts = min(15.0, max(0.0, evap_mm * 2.0))
    return round(min(100.0, baume_pts + depth_pts + evap_pts), 1)
