"""Self-hosted FastAPI app mounting Pixeltable's FastAPIRouter + ResultCursor NDJSON streaming.

Run without `pxt service`:
    pxt schema update app.py saltpans
    uvicorn self_hosted:app --port 8010
"""

from __future__ import annotations

import json
import os
from typing import Iterator

import fastapi
from fastapi.responses import StreamingResponse
import pixeltable.functions as pxtf

from app import BrineReadings, SaltPans, brine_api

TARGET_DIR = os.environ.get("PXT_TARGET_DIR", "saltpans")
brine_api.bind(TARGET_DIR)

app = fastapi.FastAPI(
    title="Salt Pan Brine Density (Self-Hosted FastAPI)",
    version="1.0.0",
)
app.include_router(brine_api)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "target": TARGET_DIR}


@app.get("/api/stats")
def stats() -> dict[str, object]:
    """Summarize pans and reading stages using a grouped query + ResultCursor."""
    stages: dict[str, int] = {}
    q = BrineReadings.group_by(BrineReadings.stage).select(
        BrineReadings.stage,
        n=pxtf.count(BrineReadings.reading_id),
    )
    with q.cursor() as cur:
        for row in cur:
            stages[row["stage"]] = row["n"]
    return {
        "pans": SaltPans.count(),
        "readings": BrineReadings.count(),
        "stages": stages,
    }


@app.get("/api/stream/readings")
def stream_readings(
    pan_id: str | None = None,
    min_baume: float | None = None,
    max_rows: int = 500,
) -> StreamingResponse:
    """Stream brine readings as NDJSON directly from Pixeltable's ResultCursor."""
    q = BrineReadings.select(
        BrineReadings.reading_id,
        BrineReadings.pan_id,
        BrineReadings.recorded_at,
        BrineReadings.specific_gravity,
        BrineReadings.baume,
        BrineReadings.stage,
        BrineReadings.evap_mm_day,
        BrineReadings.readiness_score,
    )
    if pan_id is not None:
        q = q.where(BrineReadings.pan_id == pan_id)
    if min_baume is not None:
        q = q.where(BrineReadings.baume >= min_baume)
    q = q.order_by(BrineReadings.recorded_at, asc=False).limit(max_rows)

    def _iter_ndjson() -> Iterator[str]:
        with q.cursor() as cur:
            for row in cur:
                rec = dict(row)
                if rec.get("recorded_at") is not None:
                    rec["recorded_at"] = rec["recorded_at"].isoformat()
                yield json.dumps(rec) + "\n"

    return StreamingResponse(_iter_ndjson(), media_type="application/x-ndjson")
