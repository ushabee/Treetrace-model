# TreeTrace GIS

TreeTrace GIS is a small Python project for generating, enriching, mapping, and exploring synthetic urban tree data around Kathmandu. It uses SQLite for storage, GeoPandas/Shapely for spatial analysis, Folium for map export, and Streamlit for an interactive dashboard.

## What the project does

The project models a simple urban tree monitoring workflow:

1. `data_gen.py` creates a SQLite database and inserts sample tree records.
2. `analysis.py` calculates tree age, assigns each tree to a city zone from `zones.geojson`, and writes the enriched records back to the database.
3. `main.py` creates a standalone Folium HTML map at `outputs/map.html`.
4. `app.py` runs an interactive Streamlit dashboard with filters, map markers, charts, and an exportable attribute table.
5. `check_db.py` prints the database columns and first rows for debugging.

## Project structure

```text
.
|-- app.py                  # Streamlit dashboard
|-- data_gen.py             # Synthetic tree database generator
|-- analysis.py             # Age calculation and zone assignment
|-- main.py                 # Standalone Folium map exporter
|-- check_db.py             # Database inspection helper
|-- zones.geojson           # Zone polygons used for spatial joins
|-- requirements.txt        # Python package dependencies
|-- database/
|   `-- treetrace.db        # SQLite database
`-- outputs/
    `-- map.html            # Generated standalone map
```

The files `import sqlite3.py`, `importy.py`, and `tempCodeRunnerFile.python` are scratch/test files. They only import `sqlite3` and print `done`; they are not part of the main workflow.

## Data model

The main table is `trees` inside `database/treetrace.db`.

Initial columns created by `data_gen.py`:

| Column | Type | Meaning |
| --- | --- | --- |
| `tree_id` | text | Tree identifier such as `T0`, `T1`, etc. |
| `species` | text | Random species from Sal, Pine, Neem, or Oak. |
| `latitude` | real | Tree latitude near Kathmandu. |
| `longitude` | real | Tree longitude near Kathmandu. |
| `planting_year` | integer | Random planting year from 1980 to 2022. |
| `health_status` | text | `Healthy`, `Moderate`, or `Damaged`. |
| `co2` | real | Estimated yearly CO2 absorption value. |
| `priority` | text | Maintenance priority: `Low`, `Medium`, or `High`. |

Additional columns added by `analysis.py`:

| Column | Type | Meaning |
| --- | --- | --- |
| `age` | integer | Calculated as `2026 - planting_year`. |
| `zone` | text | Zone name assigned from `zones.geojson`. |

Depending on the GeoPandas spatial join output, the saved table may also include join helper columns such as `index_right`.

## How the workflow works

### 1. Generate sample tree records

`data_gen.py` creates the `trees` table if it does not exist, then inserts 50 random records.

```powershell
python data_gen.py
```

Each record is placed near base coordinates `27.7, 85.33`, with a small random latitude/longitude offset. The script calculates:

- `age` internally from planting year
- `co2` from species, age, and health factors
- `priority` from age and health status

Important: running this script repeatedly appends another 50 rows. It does not clear existing data first.

### 2. Enrich the data with GIS analysis

`analysis.py` reads the database, calculates the final `age` column, converts each row into a point geometry, spatially joins the points against `zones.geojson`, and replaces the `trees` table with the enriched result.

```powershell
python analysis.py
```

This step is required before running `app.py`, because the Streamlit dashboard expects `age` and `zone` columns to exist.

### 3. Export a standalone map

`main.py` reads the enriched database and writes an HTML map to `outputs/map.html`.

```powershell
python main.py
```

The exported map includes:

- satellite tiles
- clustered tree markers
- marker popups
- tree ID search
- fullscreen control
- fixed dashboard summary
- health legend

Open `outputs/map.html` in a browser to view it.

### 4. Run the interactive dashboard

`app.py` runs the Streamlit version of TreeTrace GIS.

```powershell
streamlit run app.py
```

The dashboard includes:

- health, priority, species, and zone filters
- tree ID search
- Folium map with clustered circle markers
- selected tree details
- summary metrics
- species and zone bar charts
- health donut chart with click-to-filter behavior
- age vs CO2 scatter plot
- searchable/sortable attribute table
- CSV export

## Setup

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Then run the project in this order:

```powershell
python data_gen.py
python analysis.py
python main.py
streamlit run app.py
```

If your Windows installation uses the Python launcher instead of `python`, use `py` in the commands:

```powershell
py data_gen.py
py analysis.py
py main.py
py -m streamlit run app.py
```

## Zones

`zones.geojson` contains four polygon zones:

- `Residential`
- `Commercial`
- `Heritage`
- `River Buffer`

`analysis.py` uses these polygons to assign a `zone` to each tree based on whether the tree point falls within a polygon.

## Maintenance priority logic

Priority is assigned in `data_gen.py`:

| Rule | Priority |
| --- | --- |
| Age is greater than 30, or health is `Damaged` | `High` |
| Age is greater than 15, or health is `Moderate` | `Medium` |
| Otherwise | `Low` |

## CO2 estimate

The current CO2 value is estimated from the tree species, age, and health status:

```text
co2 = species_factor[species] * (1 + age / 50) * health_factor[health]
```

The result is rounded to two decimal places.

Species factors:

| Species | Factor |
| --- | --- |
| `Neem` | 20 |
| `Sal` | 18 |
| `Oak` | 25 |
| `Pine` | 15 |

Health factors:

| Health | Factor |
| --- | --- |
| `Healthy` | 1.0 |
| `Moderate` | 0.8 |
| `Damaged` | 0.6 |

This is useful for demo and visualization purposes, but it is still a simplified estimate rather than a scientific biomass or carbon sequestration model.

## Troubleshooting

If `app.py` fails with a missing `zone` or `age` column, run:

```powershell
python analysis.py
```

If `database/treetrace.db` does not exist, run:

```powershell
python data_gen.py
python analysis.py
```

If `outputs/map.html` does not exist, run:

```powershell
python main.py
```

If Streamlit or Plotly imports fail, reinstall dependencies:

```powershell
pip install -r requirements.txt
```

## Notes

- SQLite is built into Python, so it is not listed in `requirements.txt`.
- `geopandas` can require native geospatial dependencies. If normal `pip install` fails on Windows, installing through Conda is often easier.
- Some labels in the current UI source appear with mojibake characters, which usually means emoji text was saved or displayed with the wrong encoding. The dashboard logic still works, but the display text can be cleaned up later by saving the files as UTF-8.
