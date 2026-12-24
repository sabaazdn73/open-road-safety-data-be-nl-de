# AGENTS.md

Guidance for AI agents that read or use this repository.

## What this repository is

A dataset, not a model. Open records of bridges, road works, crashes, traffic counts, road links, limit signs, pavement surface, detours and dangerous points for Belgium (BE), the Netherlands (NL) and Germany (DE), from 33 public sources, with the same fields in each country. The files are Parquet. Data as of 22 December 2026, version 1.3.0.

## Where things are

| Need | Read |
|---|---|
| Overview, numbers, limits | README.md |
| List of all files with address, size, rows and SHA-256 | files.json |
| Fields of every table, with types | datapackage.json (machine) and DATA_DICTIONARY.md (text) |
| Sources, holders, licences, what each is used for | CATALOGUE.csv and DATA_LICENCES.md |
| Checks that were run | CHECKS.md |
| Records per region, names and bounding boxes of the regions | data/regions.csv (NUTS level 3) and data/region_groups.csv (countries, NUTS levels 1 and 2, search words) |
| How to add a source or report an error | CONTRIBUTING.md |
| What changed in each version | CHANGELOG.md |
| Code that made the files | code/ (start with refresh.py, common.py) |
| Look-up tools for an assistant (MCP server, read only, runs locally) | mcp/README.md |
| Map | docs/index.html, served at https://sabaazdn73.github.io/open-road-safety-data-be-nl-de/ |

## Reading the data

The files are in data/<table>/<BE|NL|DE>.parquet and in clusters/. Read one by address, clone the repository, or fetch single tables with `python code/download.py` (options in its first lines).

```python
import pandas as pd
base = "https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/main/"
pd.read_parquet(base + "clusters/bridges_BE.parquet")          # one row per bridge
pd.read_parquet(base + "clusters/bridge_members_BE.parquet")   # every record that belongs to a bridge
pd.read_parquet(base + "data/crashes/BE.parquet")              # data/<table>/<country>.parquet
```

Tables: bridges, works, crashes, count_sites, counts, links, limit_signs, pavement_surface, detours, dangerous_points, safety_measures. Clusters: bridges_<country>, bridge_members_<country>, roads_<country> and works_sites_BE. Not every table exists for every country: check files.json.

If you are connected to the server in mcp/, use its tools (about first). For the data of one place use `python code/extract.py` (region, circle, rectangle, bridge or road number). It needs the files on disk.

## Keys and joins

- Every record: country, nuts3 (region, NUTS 2024 level 3), lon, lat (WGS 84), source_id (key of CATALOGUE.csv), source_key (identifier in the source).
- Larger areas are prefixes of nuts3: BE22 is the province of Limburg in Belgium (BE223, BE224 and BE225), NL42 is the province of Limburg in the Netherlands, BE2 is Flanders. Resolve a name with `python code/extract.py --find <word>` or with data/region_groups.csv, and ask the user when a name fits several regions. A municipality is not a region: use --near or --bbox.
- Table keys: bridge_id, work_id, crash_id, site_id, link_id, sign_id, surface_id, detour_id, point_id, measure_id.
- Bridge cluster: cluster_id (BR-<country>-<number>). bridge_members links a cluster to records of any table: fields table, record_id, relation, distance_m, theme.
- crashes.link_id points to links.link_id. counts.site_id points to count_sites.site_id. works.site_key groups the periods of one works site; clusters/works_sites_BE.parquet has one row per site_key.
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
10. width_m of German bridges is restored from a file without decimal signs (README, Limits). Say so when you use it.

## Changing this repository

- Do not add records of a source without a licence that permits redistribution. Five sources are known to the code and left out of the files for this reason (column in_release of CATALOGUE.csv).
- Do not add personal data. The crash tables hold no names, no plates and no exact dates.
- A new source needs a row in CATALOGUE.csv, its fields in code/describe.py and a check in code/checks.py. CONTRIBUTING.md gives the steps and the conditions for a source.
- Note every change of the files in CHANGELOG.md and raise the version in datapackage.json, README.md and CITATION.cff.
- Text in this repository: plain English, short sentences, no claims beyond what the files show.
- Run `python code/checks.py` after a rebuild. All checks must have the expected value.
