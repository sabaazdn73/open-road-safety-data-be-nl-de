[Back to the start page](../README.md)

# Get the data

**Without a program.** [ready/](../ready) holds the bridges of each country as an Excel file, and two GeoPackages for QGIS: the points of all bridges, and the outlines of the bridges of Flanders and of the state roads of the Netherlands. On the [map](https://sabaazdn73.github.io/open-road-safety-data-be-nl-de/), "Data of a region" and "Data around a point" save the records of a place as CSV files.

**One command for a road, a town or a region.** It writes an Excel file, CSV files or a GeoPackage for QGIS, with the sources, the text for the attribution and the meaning of each field. pandas and pyarrow are enough for CSV; Excel needs openpyxl and GeoPackage needs geopandas.

```
git clone --depth 1 https://github.com/sabaazdn73/open-road-safety-data-be-nl-de
cd open-road-safety-data-be-nl-de
pip install pandas pyarrow openpyxl geopandas

python code/extract.py --region Hasselt --format xlsx --out hasselt       # a region, by name or by code
python code/extract.py --road E313 --region BE22 --format xlsx --out e313 # a road in a region
python code/extract.py --municipality Genk --year 2024 2025 --out genk    # a municipality, two years
python code/extract.py --near 4.4025 51.2194 --km 2 --out point           # all within 2 km of a point
python code/extract.py --bridge BR-BE-000181 --out bridge                 # all records of one bridge
python code/extract.py --region BE22 --format gpkg --out limburg          # layers for QGIS
```

**One file by its address**, in Python, R or SQL. [files.json](../files.json) lists all Parquet files with size, rows and SHA-256.

```python
import pandas as pd
base = "https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/main/"
crashes = pd.read_parquet(base + "data/crashes/BE.parquet", columns=["crash_id", "year", "severity", "lon", "lat", "nuts3"])
```

```r
library(arrow)
base <- "https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/main/"
bridges <- read_parquet(paste0(base, "clusters/bridges_BE.parquet"))
```

```sql
-- DuckDB
INSTALL httpfs; LOAD httpfs;
SELECT year, count(*) FROM 'https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/main/data/crashes/NL.parquet'
WHERE injury_crash = 1 GROUP BY year ORDER BY year;
```

**With SQL.** [sql/](../sql) makes one database of all tables, with rules on keys, relations, allowed values and limits, and questions with their answers. It needs DuckDB only, a free program without a server.

For work that others must be able to repeat, put the tag of the version (v2.0.0) in the place of main. Six short scripts with their output, and one for R, are in [examples/](../examples).

**With an assistant.** The data can be used from Claude, Codex, ChatGPT, Gemini, Cursor, GitHub Copilot and others by address, as a skill or as a local server: [AGENT_SETUP.md](../AGENT_SETUP.md).
