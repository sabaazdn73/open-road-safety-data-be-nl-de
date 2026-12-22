# AGENTS.md

Guidance for AI agents that read or use this repository.

## What this repository is

A dataset, not a model. Open records of bridges, road works, crashes, traffic counts, road links, limit signs, pavement surface, detours and dangerous points for Belgium (BE), the Netherlands (NL) and Germany (DE), from 30 public sources, with the same fields in each country. The files are Parquet. Data as of 22 December 2026, version 1.0.0.

## Where things are

| Need | Read |
|---|---|
| Overview, numbers, limits | README.md |
| List of all files with address, size, rows and SHA-256 | files.json |
| Fields of every table, with types | datapackage.json (machine) and DATA_DICTIONARY.md (text) |
| Sources, holders, licences, what each is used for | CATALOGUE.csv and DATA_LICENCES.md |
| Checks that were run | CHECKS.md |
| Records per region, names and bounding boxes of the regions | data/regions.csv |
| Code that made the files | code/ (start with refresh.py, common.py) |
| Map | docs/index.html, served at https://sabaazdn73.github.io/open-road-safety-data-be-nl-de/ |

## Reading the data

The files are not in the git tree. They are assets of release v1.0.0. Read one by address, or fetch them with `python code/download.py` (options in its first lines).

```python
import pandas as pd
base = "https://github.com/sabaazdn73/open-road-safety-data-be-nl-de/releases/download/v1.0.0/"
pd.read_parquet(base + "cluster_bridges_BE.parquet")       # one row per bridge
pd.read_parquet(base + "cluster_bridge_members_BE.parquet")  # every record that belongs to a bridge
pd.read_parquet(base + "crashes_BE.parquet")                # table <name>_<country>.parquet
```

File names: tables are `<table>_<BE|NL|DE>.parquet` (bridges, works, crashes, count_sites, counts, links, limit_signs, pavement_surface, detours, dangerous_points, safety_measures). Clusters are `cluster_bridges_`, `cluster_bridge_members_`, `cluster_roads_<country>.parquet` and `cluster_works_sites_BE.parquet`. Not every table exists for every country: check files.json.

For the data of one place use `python code/extract.py` (region, circle, rectangle, bridge or road number). It needs the files on disk.

## Keys and joins

- Every record: country, nuts3 (region, NUTS 2024 level 3), lon, lat (WGS 84), source_id (key of CATALOGUE.csv), source_key (identifier in the source).
- Table keys: bridge_id, work_id, crash_id, site_id, link_id, sign_id, surface_id, detour_id, point_id, measure_id.
- Bridge cluster: cluster_id (BR-<country>-<number>). bridge_members links a cluster to records of any table: fields table, record_id, relation, distance_m, theme.
- crashes.link_id points to links.link_id. counts.site_id points to count_sites.site_id. works.site_key groups the periods of one works site; cluster_works_sites_BE has one row per site_key.
- Road numbers of Belgium have five characters: N2 is N0020, N80 is N0800, A13 is A0130.

## Rules when you answer with these data

1. A relation between a crash and a bridge, a road or a work is a relation in space. Do not present it as a cause or as an effect of the works.
2. crashes_injury_100m counts crashes around a structure. For crashes on the bridge itself use crashes_injury_on_bridge_links.
3. Do not compare condition marks between countries. The scales differ, and most bridges have no open mark.
4. Do not compare numbers of bridges between countries. The lists differ in coverage (README, Limits).
5. The Dutch crash table holds all registered crashes, also with damage only, and has no month or day. Filter on severity before comparing with Belgium or Germany.
6. Traffic on links is modelled. Counts are in counts, with the quantity, the period and the method in each row.
7. Name the holders of the sources you used (DATA_LICENCES.md). Keep the field source_id in any table you pass on.
8. State the date of the data: 22 December 2026. Works of the Netherlands are a snapshot of that day.
9. If a value is missing, say that the source gives none. Do not fill it in.

## Changing this repository

- Do not add records of a source without a licence that permits redistribution. Five sources are known to the code and left out of the files for this reason (column in_release of CATALOGUE.csv).
- Do not add personal data. The crash tables hold no names, no plates and no exact dates.
- A new source needs a row in CATALOGUE.csv, its fields in code/describe.py and a check in code/checks.py.
- Text in this repository: plain English, short sentences, no claims beyond what the files show.
- Run `python code/checks.py` after a rebuild. All checks must have the expected value.
