<!-- pixeltable-example-app: 20261228-salt-pan-evaporation -->
# Salt Pan Brine Density API built with Pixeltable

![Salt Pan Brine Density API built with Pixeltable](.github/social-preview.png)

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/pierrebrunelle/pixeltable-salt-pan-evaporation?quickstart=1)
[![Built with Pixeltable](https://img.shields.io/badge/built%20with-Pixeltable-5b4bff)](https://pixeltable.com)
[![PyPI - pixeltable](https://img.shields.io/pypi/v/pixeltable?label=pixeltable)](https://pypi.org/project/pixeltable/)
[![GitHub stars](https://img.shields.io/github/stars/pixeltable/pixeltable?style=social)](https://github.com/pixeltable/pixeltable)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)

Declarative Pixeltable application for solar salt pan operations (Guerande, Camargue, Maras). Defines SaltPans and BrineReadings tables with pure-Python brine chemistry UDFs (degrees Baume from specific gravity, crystallization stage classification, salinity-adjusted evaporation rate, and harvest readiness score), exposes CRUD and aggregate routes via FastAPIRouter (`pxt service update`), and also mounts the same router in a self-hosted FastAPI app (`self_hosted.py`) with a live `ResultCursor` NDJSON streaming endpoint.

[Pixeltable](https://pixeltable.com) is open-source, Python-native **multimodal AI data infrastructure**: tables, incremental computed columns, UDFs, indexes and serving in one library, running locally or on Pixeltable Cloud.

> ⭐ **Like this example?** Star [pixeltable/pixeltable](https://github.com/pixeltable/pixeltable) on GitHub. It helps other developers find it.

## What this example shows

- **Incremental computed columns** powered by plain Python UDFs (`@pxt.udf`)
- **FastAPI serving**: one `FastAPIRouter` turns tables and `@pxt.query` functions into typed REST routes (insert, update, delete, compute and query) with OpenAPI docs
- **Importable UDF module**: UDFs live in `udfs.py`; tables, queries and routes live together in `app.py` (Pixeltable resolves UDFs by module path)
- **`pixeltable.toml`** declares a local database and a **Pixeltable Cloud** database, so the same code deploys with `pxt db update`



## What's inside

| File | What it is |
|------|------------|
| `.devcontainer/devcontainer.json` | GitHub Codespaces / Dev Container config: Python 3.12, installs `requirements.txt`, forwards port 8000 |
| `.github/social-preview.png` | Social preview image (1280x640) |
| `CITATION.cff` | Citation metadata (authors, license, release date, keywords) |
| `app.py` | The app: tables declared as Python classes, `@pxt.query` functions, and the `FastAPIRouter` routes |
| `pixeltable.toml` | Project config: the local database plus a Pixeltable Cloud database (sizing, deploy excludes) |
| `seed.py` | Seed salt pans and initial brine density readings |
| `self_hosted.py` | Self-hosted FastAPI app mounting Pixeltable's FastAPIRouter + ResultCursor NDJSON streaming |
| `udfs.py` | Pixeltable UDFs (`@pxt.udf`) in their own importable module, imported by `app.py` |
| `requirements.txt` / `pyproject.toml` | Dependencies (`pixeltable[serve]>=0.7.27`) |

**Tables**

| Table | Stored columns | Computed columns |
|-------|---------|------------------|
| `salt_pans` | `pan_id`, `basin`, `area_m2`, `target_baume`, `surface_type`, `nominal_depth_cm` | - |
| `brine_readings` | `reading_id`, `pan_id`, `recorded_at`, `specific_gravity`, `temp_c`, `wind_kph`, `humidity_pct`, `depth_cm` | `baume`, `stage`, `evap_mm_day`, `readiness_score` |

**API routes** (service `brine_api`)

| Method | Path | Kind | Backed by | Notes |
|--------|------|------|-----------|-------|
| `POST` | `/pans` | insert | `SaltPans` |  |
| `POST` | `/pans/update` | update | `SaltPans` |  |
| `POST` | `/readings` | insert | `BrineReadings` |  |
| `POST` | `/readings/delete` | delete | `BrineReadings` |  |
| `POST` | `/readings/preview` | compute | `BrineReadings` |  |
| `POST` | `/pans/readings` | query | `readings_for_pan` |  |
| `POST` | `/harvest/ready` | query | `harvest_ready_readings` |  |
| `POST` | `/pans/summary` | query | `pan_summary` |  |

## Run in your browser (GitHub Codespaces)

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/pierrebrunelle/pixeltable-salt-pan-evaporation?quickstart=1)

1. Click **Open in GitHub Codespaces** above (or [this link](https://codespaces.new/pierrebrunelle/pixeltable-salt-pan-evaporation?quickstart=1)). The dev container installs Python 3.12 and `pixeltable[serve]>=0.7.27` from `requirements.txt`.
2. In the codespace terminal, create the tables, seed them and start the API:

   ```bash
   pxt schema update app.py salt
   python seed.py salt
   pxt service run app.py salt --port 8000
   # Or run the self-hosted FastAPI app with ResultCursor NDJSON streaming:
   PXT_TARGET_DIR=salt uvicorn self_hosted:app --port 8010
   ```

3. Codespaces forwards port 8000: open it from the **Ports** tab (or the pop-up) and add `/docs` to the URL for the interactive OpenAPI docs.

## Quickstart

Requires Python 3.11+ and `pixeltable[serve]>=0.7.27`.

```bash
git clone https://github.com/pierrebrunelle/pixeltable-salt-pan-evaporation.git
cd pixeltable-salt-pan-evaporation
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Create the tables in a local catalog directory named `salt`
pxt schema update app.py salt

python seed.py salt
pxt service run app.py salt --port 8000
# Or run the self-hosted FastAPI app with ResultCursor NDJSON streaming:
PXT_TARGET_DIR=salt uvicorn self_hosted:app --port 8010
```

Try it:

```bash
# Preview brine chemistry without writing a row
curl -s -X POST http://localhost:8000/api/readings/preview -H 'Content-Type: application/json' -d '{"specific_gravity": 1.22, "temp_c": 26.0, "wind_kph": 20.0, "humidity_pct": 40.0, "depth_cm": 6.5}'

# Insert a new brine reading
curl -s -X POST http://localhost:8000/api/readings -H 'Content-Type: application/json' -d '{"reading_id": "r-1001", "pan_id": "cam-01", "recorded_at": "2026-12-28T16:30:00Z", "specific_gravity": 1.23, "temp_c": 28.5, "wind_kph": 25.0, "humidity_pct": 36.0, "depth_cm": 5.5}'

# Aggregate readings per salt pan
curl -s -X POST http://localhost:8000/api/pans/summary -H 'Content-Type: application/json' -d '{}'

# Stream harvest-ready readings as NDJSON (self-hosted FastAPI on port 8010)
curl -s 'http://localhost:8010/api/stream/readings?min_baume=25.0&max_rows=50'
```

## Deploy to Pixeltable Cloud

The same `app.py` runs on [Pixeltable Cloud](https://pixeltable.com). Sign in (or get a free trial database with `pxt new`), point the second database entry in `pixeltable.toml` at your own database, then deploy:

```bash
pxt login                       # or: export PIXELTABLE_API_KEY=<your-api-key>
# edit pixeltable.toml: name = 'pxt://<your-org>:<your-db>'
pxt db update pxt://<your-org>:<your-db>                 # build the image and upload the project
pxt schema update app.py pxt://<your-org>:<your-db>       # create the tables at the database root (no per-app folder)
pxt service update app.py pxt://<your-org>:<your-db>      # start the API there
pxt service list pxt://<your-org>:<your-db>              # list hosted services
```

Hosted routes require an API key: send it in the `X-api-key` header (for example `-H "X-api-key: $PIXELTABLE_API_KEY"`). Keep keys in environment variables or `pxt secret set`, never in code.

## Code walkthrough

**1. Business logic is plain Python, in `udfs.py`.** A `@pxt.udf` function can be used as a column expression. Pixeltable records UDFs by module path (`udfs.baume_from_sg`), so they live in their own importable module rather than inline in the app: the daemon, serving workers and Pixeltable Cloud import it again by that path.

```python
# udfs.py
@pxt.udf
def baume_from_sg(specific_gravity: float) -> float:
    """Convert specific gravity (>1.0) to degrees Baume for heavy liquids."""
    if specific_gravity <= 1.0:
        return 0.0
    return round(145.0 * (1.0 - 1.0 / specific_gravity), 2)
```

**2. Tables are Python classes (`app.py`).** Annotated attributes are stored columns; attributes assigned an expression are **computed columns** (`baume`, `stage`, `evap_mm_day`, `readiness_score`), evaluated incrementally on every insert or update and recomputed when their inputs change.

```python
# app.py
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
```

**3. Queries are functions (`app.py`).** `@pxt.query` wraps a Pixeltable query so it can be called from Python or exposed as a route:

```python
# app.py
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
```

**4. One router, a full REST API.** `FastAPIRouter` generates request/response models from the column types, validates input, and publishes OpenAPI docs at `/docs`:

```python
# app.py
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
# ... more routes in app.py
```

## Learn more

- 🌐 Website: https://pixeltable.com
- 📚 Docs: https://docs.pixeltable.com
- 💻 Source: https://github.com/pixeltable/pixeltable (⭐ star it if Pixeltable is useful to you)
- 📦 PyPI: https://pypi.org/project/pixeltable/
- 🧩 More example apps: https://pierrebrunelle.github.io/awesome-pixeltable-apps/

**[More Pixeltable example apps →](https://pierrebrunelle.github.io/awesome-pixeltable-apps/)**

---

<sub>Built as part of a daily series of Pixeltable example apps · Pixeltable 0.7.27 · Python, FastAPI, incremental computed columns · Licensed under Apache-2.0.</sub>
