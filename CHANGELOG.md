# Changes

## 1.1.0, 22 December 2026

After a second audit of all files.

Regions
- New file data/region_groups.csv: countries, regions, states and provinces (NUTS levels 0, 1 and 2) with the totals of their level 3 regions and with search words.
- data/regions.csv has four new columns: nuts2, nuts2_name, nuts1, nuts1_name. The other columns are unchanged.
- code/extract.py takes a region of any level by code or by name (--region BE22, --region Hasselt) and lists regions by a word (--find limburg).
- Map: the search box finds regions of every level. The region card shows provinces, states and countries, with a download for provinces and smaller regions. Before, only level 3 regions could be chosen, under names such as "Arr. Hasselt".
- All 484 names of level 3 were compared with the table of Eurostat (GISCO, NUTS 2024): equal.

Corrections of values
- Bridges of Germany, field width_m: the file of BASt gives the width without its decimal sign. Version 1.0.0 held these numbers as metres (median 188). The width is now restored with area and length (median 14.4 m). 848 parts have no width.
- Bridges of Germany, field last_inspection: three years after 2026 are removed.
- Crashes of Belgium, field hour: the value 99 of the source (unknown) is now an empty cell, in three records.
- Changed files: data/bridges/DE.parquet, clusters/bridges_DE.parquet, data/crashes/BE.parquet, and the 38 German files of the map. No record was added or removed.

Documentation and checks
- README: the values of the field relation of the clusters, where the files are stored, and four new limits (widths, dates of works far in the future, works with coordinates outside Belgium, municipality and region of a crash).
- CHECKS.md: 99 checks (87 before). New: members of the clusters exist in their tables, hours, widths, years of inspection, works without a region, far end dates, totals of region_groups.csv.
- New: CONTRIBUTING.md, forms for issues and pull requests, CITATION.cff.

## 1.0.0, 22 December 2026

First public version: 35 Parquet files from 30 sources, clusters per bridge and per road, map, extraction script.
