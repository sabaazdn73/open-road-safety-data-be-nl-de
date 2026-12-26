# Ready files

The bridges of the dataset for Excel and QGIS, without a program. One row per bridge or other structure.

| File | What it is |
|---|---|
| bridges_BE.xlsx, bridges_NL.xlsx, bridges_DE.xlsx | The bridges of one country. Sheets: bridges, fields (meaning, unit, origin and known errors of each column), values (meaning of the words in the columns), sources and limits (read this one first) |
| bridges.gpkg | The same rows of the three countries as points, for QGIS (WGS 84) |
| bridge_outlines.gpkg | The outlines of the bridges of Flanders and of the state roads of the Netherlands, with the same fields |

A column that is empty for a country is left out of its Excel file. The files hold a part of the fields of clusters/bridges_<country>.parquet. They are made by code/ready_files.py.
For one road, region or municipality, and for the other tables: `python code/extract.py --road A13 --region BE22 --format xlsx --out a13`.
