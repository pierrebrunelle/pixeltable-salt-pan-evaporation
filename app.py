"""Salt Pan Brine Density API: declarative tables, computed chemistry UDFs, queries, and FastAPIRouter.
"""

import pixeltable as pxt
import pixeltable.functions as pxtf
from pixeltable.serving import FastAPIRouter

from udfs import (
    baume_from_sg,
    crystallization_stage,
    evap_rate_mm_day,
    harvest_readiness_score,
)

TableModel = pxt.model_base()


class SaltPans(TableModel, name="salt_pans"):
    pan_id = pxt.Column(type=pxt.String, primary_key=True)
    basin: pxt.String
    area_m2: pxt.Float
    target_baume: pxt.Float
    surface_type: pxt.String
    nominal_depth_cm: pxt.Float
    capacity_m3 = area_m2 * (nominal_depth_cm / 100.0)


class BrineReadings(TableModel, name="brine_readings"):
    reading_id = pxt.Column(type=pxt.String, primary_key=True)
    pan_id: pxt.String
    recorded_at: pxt.Timestamp
    specific_gravity: pxt.Float
    temp_c: pxt.Float
    wind_kph: pxt.Float
    humidity_pct: pxt.Float
    depth_cm: pxt.Float
    baume = baume_from_sg(specific_gravity)
    stage = crystallization_stage(baume, temp_c)
    evap_mm_day = evap_rate_mm_day(wind_kph, temp_c, humidity_pct, baume)
    readiness_score = harvest_readiness_score(baume, depth_cm, evap_mm_day)
    is_harvest_ready = (baume >= 25.0) & (baume < 29.5)


@pxt.query
def readings_for_pan(pan_id: str, limit: int = 20):
    return (
        BrineReadings.where(BrineReadings.pan_id == pan_id)
        .select(
            BrineReadings.reading_id,
            BrineReadings.pan_id,
            BrineReadings.recorded_at,
            BrineReadings.specific_gravity,
            BrineReadings.baume,
            BrineReadings.stage,
            BrineReadings.evap_mm_day,
            BrineReadings.readiness_score,
        )
        .order_by(BrineReadings.recorded_at, asc=False)
        .limit(limit)
    )


@pxt.query
def harvest_ready_readings(min_baume: float = 25.0, limit: int = 50):
    return (
        BrineReadings.where(
            (BrineReadings.baume >= min_baume) & (BrineReadings.baume < 29.5)
        )
        .select(
            BrineReadings.reading_id,
            BrineReadings.pan_id,
            BrineReadings.baume,
            BrineReadings.stage,
            BrineReadings.depth_cm,
            BrineReadings.readiness_score,
        )
        .order_by(BrineReadings.readiness_score, asc=False)
        .limit(limit)
    )


@pxt.query
def pan_summary():
    return BrineReadings.group_by(BrineReadings.pan_id).select(
        BrineReadings.pan_id,
        reading_count=pxtf.count(BrineReadings.reading_id),
        avg_baume=pxtf.mean(BrineReadings.baume),
        max_baume=pxtf.max(BrineReadings.baume),
        avg_evap_mm=pxtf.mean(BrineReadings.evap_mm_day),
    )


brine_api = FastAPIRouter(name="brine_api", prefix="/api")

brine_api.add_insert_route(
    SaltPans,
    path="/pans",
    inputs=["pan_id", "basin", "area_m2", "target_baume", "surface_type", "nominal_depth_cm"],
    outputs=["pan_id", "basin", "capacity_m3"],
)
brine_api.add_update_route(
    SaltPans,
    path="/pans/update",
    inputs=["target_baume", "nominal_depth_cm"],
    outputs=["pan_id", "target_baume", "capacity_m3"],
)
brine_api.add_insert_route(
    BrineReadings,
    path="/readings",
    inputs=[
        "reading_id",
        "pan_id",
        "recorded_at",
        "specific_gravity",
        "temp_c",
        "wind_kph",
        "humidity_pct",
        "depth_cm",
    ],
    outputs=["reading_id", "pan_id", "baume", "stage", "evap_mm_day", "readiness_score", "is_harvest_ready"],
)
brine_api.add_delete_route(BrineReadings, path="/readings/delete")
brine_api.add_compute_route(
    BrineReadings,
    path="/readings/preview",
    inputs=["specific_gravity", "temp_c", "wind_kph", "humidity_pct", "depth_cm"],
    outputs=["baume", "stage", "evap_mm_day", "readiness_score", "is_harvest_ready"],
)
brine_api.add_query_route(query=readings_for_pan, path="/pans/readings")
brine_api.add_query_route(query=harvest_ready_readings, path="/harvest/ready")
brine_api.add_query_route(query=pan_summary, path="/pans/summary")
