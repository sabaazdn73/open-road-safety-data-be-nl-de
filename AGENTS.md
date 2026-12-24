# AGENTS.md

Guidance for AI agents that read or use this repository.

## What this repository is

A dataset, not a model. Open records of bridges, road works, crashes, traffic counts, road links, speed limits and other attributes of road segments, limit signs, networks for exceptional transport, cycle paths, pavement surface, detours and dangerous points for Belgium (BE), the Netherlands (NL) and Germany (DE), from 58 public sources, with the same fields in each country. The files are Parquet. Data as of 22 December 2026, and 24 December 2026 for the sources added with version 1.4.0. Version 1.4.0.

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
| Skill with a script that fetches and queries single files | skill/open-road-safety-data/SKILL.md |
| The same skill as a small plugin, text only; listed in the plugin directory of Claude | branch claude-plugin |
| Set-up for Claude, Codex, Gemini CLI, Cursor, GitHub Copilot and others | README.md, section With your own assistant or agent |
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

Tables: bridges, works, crashes, count_sites, counts, links, limit_signs, pavement_surface, detours, dangerous_points, safety_measures, bridge_closures, pavement_works, road_segments, transport_routes, cycle_paths, cycle_path_condition, road_features, structures, reference_points. Clusters: bridges_<country>, bridge_members_<country>, roads_<country> and works_sites_BE. Not every table exists for every country: check files.json.

If you are connected to the server in mcp/, use its tools (about first). For the data of one place use `python code/extract.py` (region, circle, rectangle, bridge or road number). It needs the files on disk.

## Keys and joins

- Records of data/: country, nuts3 (region, NUTS 2024 level 3), lon, lat (WGS 84) and source_id (key of CATALOGUE.csv). crashes and links have no source_id, because each country has one source: statbel_crashes (BE), bron (NL) and unfallatlas (DE) for crashes, nilu_adt for links. counts and counts_hourly take their place from count_sites. bridges also has source_key, the identifier in the source.
- Larger areas are prefixes of nuts3: BE22 is the province of Limburg in Belgium (BE223, BE224 and BE225), NL42 is the province of Limburg in the Netherlands, BE2 is Flanders. Resolve a name with `python code/extract.py --find <word>` or with data/region_groups.csv, and ask the user when a name fits several regions. A municipality is not a region: use --near or --bbox.
- Table keys: bridge_id, work_id, crash_id, site_id, link_id, sign_id, surface_id, detour_id, point_id, measure_id, segment_id, route_id, path_id, section_id, feature_id, structure_id.
- transport_routes.segment_id points to road_segments.segment_id (Flanders). structures.nearest_bridge_cluster points to the bridge clusters. link_id (traffic model) and segment_id (road register) are different networks and do not join by number, only by place.
- Bridge cluster: cluster_id (BR-<country>-<number>). bridge_members links a cluster to records of any table: fields table, record_id, relation, distance_m, theme.
- crashes.link_id points to links.link_id. counts.site_id points to count_sites.site_id. works.site_key groups the periods of one works site; clusters/works_sites_BE.parquet has one row per site_key.
- Road numbers of Belgium have five characters: N2 is N0020, N80 is N0800, A13 is A0130. In road_segments, cycle_paths, road_features and reference_points they have three more (N0800001, N0800002 for the two directions): compare the first five. In road_segments the Dutch state roads have three digits (002 is A2).

## Rules when you answer with these data

1. A relation between a crash and a bridge, a road or a work is a relation in space. Do not present it as a cause or as an effect of the works.
2. crashes_injury_100m counts crashes around a structure. For crashes on the bridge itself use crashes_injury_on_bridge_links.
3. Do not compare condition marks between countries. The scales differ, and most bridges have no open mark.
4. Do not compare numbers of bridges between countries. The lists differ in coverage (README, Limits).
5. The Dutch crash table holds all registered crashes, also with damage only, and has no month or day. Filter on severity before comparing with Belgium or Germany.
6. Traffic on links is modelled. Counts are in counts, with the quantity, the period and the method in each row.
7. Name the holders of the sources you used (DATA_LICENCES.md). Keep the field source_id in any table you pass on.
8. State the date of the data: 22 December 2026, or 24 December 2026 for road_segments, transport_routes, cycle_paths, road_features, structures and reference_points. Works of the Netherlands are a snapshot of that day.
9. If a value is missing, say that the source gives none. Do not fill it in.
10. width_m of German bridges is restored from a file without decimal signs (README, Limits). Say so when you use it.
11. Do not add the rows of structures to those of bridges: one structure can be in both.
12. In cycle_path_condition class 1 is the best.

## Changing this repository

- Do not add records of a source without a licence that permits redistribution. Three sources are known to the code and left out of the files for this reason (column in_release of CATALOGUE.csv).
- Do not add personal data. The crash tables hold no names, no plates and no exact dates.
- A new source needs a row in CATALOGUE.csv, its fields in code/describe.py and a check in code/checks.py. CONTRIBUTING.md gives the steps and the conditions for a source.
- Note every change of the files in CHANGELOG.md and raise the version in datapackage.json, README.md and CITATION.cff.
- Text in this repository: plain English, short sentences, no claims beyond what the files show.
- Run `python code/checks.py` after a rebuild. All checks must have the expected value.
