# Changes

## 1.2.2, 23 December 2026

Changed
- CITATION.cff: the field license holds one value (CC-BY-4.0, the licence of the joins, cluster identifiers and added fields), so that the archive of the release accepts the file. The code stays under MIT (LICENSE), and every source keeps its own terms (DATA_LICENCES.md). No change to the data.

## 1.2.1, 23 December 2026

Corrected
- Works of Belgium: for 92 records (84 of GIPOD, 8 of AWV) the source gives a point outside Belgium or off the coast, for example at latitude 0 or 60. These records are kept; their fields lon, lat and wkt are now empty. The same holds for the 40 works sites built from them. The codes of the works sites did not change.

Added
- code/clean_positions.py, the step of the build that applies this rule.
- README: the readers the dataset is meant for and keywords; the address of every source that is not in the files; data behind a sign-in or a request, with the address and what it needs; open sources that are known and not used yet; where the specifications of a road section or a structure can be looked up, per country.
- CHECKS.md: six new checks (works and works sites without coordinates, points outside the box of their country in four tables).

## 1.2.0, 22 December 2026

Two sources were added after their terms were read again.

New records
- Counts of the permanent loops of Agentschap Wegen en Verkeer on regional roads and motorways, 2008 to 2016 (source awv_loops): 1,025 counting places, 5,327 yearly values, and the new table counts_hourly with 29,244 rows of hourly means per day type. Terms: Gebruiksrecht Open Data Agentschap Wegen en Verkeer.
- Condition class of July 2021 of 27 structures of Flanders (source vr_2021_condition, annex to a note to the Flemish Government). Bridges of Flanders with a condition mark: 44 (17 before).
- Changed files: data/bridges/BE.parquet, data/count_sites/BE.parquet, data/counts/BE.parquet, clusters/bridges_BE.parquet, clusters/bridge_members_BE.parquet, clusters/roads_BE.parquet, data/regions.csv, data/region_groups.csv and the map files of Belgium. The identifiers of the bridge clusters are unchanged. The centre of 25 clusters moved by the added record, so a few works and crashes near them changed.

Map
- Three new layers: pavement works with a closure, dangerous points of the official lists of Flanders, and small safety measures of AWV. Their records were in the files of the map before, without a layer.

Documentation and checks
- README: a list of the pavement and road safety records and where they are. Three sources remain outside the files: the bridge file of Wallonia, Straatvinken and the Autobahn API.
- CHECKS.md: 103 checks (99 before).
- The default of the variable EXCLUDE in code/common.py no longer names the two added sources.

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
