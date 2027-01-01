# AGENTS.md

Guidance for AI agents that read or use this repository.

## What this repository is

A dataset, not a model. Open records of bridges, road works, crashes, traffic counts, road links, speed limits and other attributes of road segments, limit signs, networks for exceptional transport, cycle paths, pavement surface, detours and dangerous points for Belgium (BE), the Netherlands (NL) and Germany (DE), from 61 public sources, with the same fields in each country. The files are Parquet. Data as of 22 December 2026, 24 December 2026 for the sources added with version 1.4.0, 25 December 2026 for those added with version 1.7.0, and 26 December 2026 for the roads of 24 municipalities of Flanders. Version 2.0.2.

## Where things are

| Need | Read |
|---|---|
| Overview and numbers | README.md, guide/tables.md, compiled/tables_overview.csv |
| Which table for which question, limits in short | guide/which-table.md, guide/before-you-use.md |
| How tables, clusters, regions and road numbers work | STRUCTURE.md |
| Values of every class with their meaning | code_lists.csv |
| Bridges as Excel and GeoPackage files | ready/ |
| Test of the tables against the schema | tests/test_schema.py |
| Tested quality of the data | DATA_QUALITY.md |
| Methods of cleaning, joining and classification, with their tests | METHODS.md, methods/ |
| All tables as one database, rules and questions in SQL | sql/README.md |
| A study made with the tables: crashes and traffic volume | analysis/volume_and_crashes/README.md |
| Limits, by subject | LIMITS.md |
| List of all Parquet files with address, size, rows and SHA-256 | files.json |
| Fields of every table, with types, units, keys and relations | datapackage.json (machine) and DATA_DICTIONARY.md (text) |
| Sources, holders, licences, what each is used for | CATALOGUE.csv and DATA_LICENCES.md |
| Checks that were run | CHECKS.md |
| Records per region, names and bounding boxes of the regions | data/regions.csv (NUTS level 3) and data/region_groups.csv (countries, NUTS levels 1 and 2, search words) |
| How to add a source or report an error | CONTRIBUTING.md |
| What changed in each version | CHANGELOG.md |
| Origin and reliability of the fields | FIELD_QUALITY.csv |
| Research questions, comparison of the countries, what to settle before a model | RESEARCH_USE.md |
| Rebuild, versions, checksums of the source files | REPRODUCE.md, source_checksums.csv |
| Worked examples with output | examples/ |
| Code that made the files | code/ (start with refresh.py, common.py) |
| Look-up tools for an assistant (MCP server, read only, runs locally) | mcp/README.md |
| Skill with a script that fetches and queries single files | skill/open-road-safety-data/SKILL.md |
| Another form of the skill as a small plugin, text only; listed in the plugin directory of Claude | branch claude-plugin |
| Set-up for Claude, Codex, Gemini CLI, Cursor, GitHub Copilot and others | AGENT_SETUP.md |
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

Tables: bridges, works, crashes, count_sites, counts, counts_hourly, links, limit_signs, pavement_surface, detours, dangerous_points, safety_measures, bridge_closures, pavement_works, road_segments, transport_routes, cycle_paths, cycle_path_condition, road_features, structures, reference_points, section_volumes, bridge_condition, street_counts, traffic_per_year, traffic_loads, road_sections, road_section_years, road_section_segments, road_junctions, crash_segments, count_site_segments, road_stretches, traffic_signs, bridge_outlines, section_volume_segments. Clusters: bridges_<country>, bridge_members_<country>, roads_<country>, bridge_segments_BE and works_sites_BE. Not every table exists for every country: check files.json.

The folder noncommercial/ holds two files with volumes on the roads of Wallonia. Their source permits only a use that is neither commercial nor advertising (field terms in files.json, noncommercial/README.md). Tell the user this before you use them, and do not use them for commercial work.

If you are connected to the server in mcp/, use its tools (about first). For the data of one place use `python code/extract.py` (region, circle, rectangle, bridge or road number). It needs the files on disk.

## Keys and joins

- Records of data/: country, nuts3 (region, NUTS 2024 level 3), lon, lat (WGS 84) and source_id (key of CATALOGUE.csv). crashes and links have no source_id, because each country has one source, and crash_segments, count_site_segments, section_volume_segments, road_section_segments and road_section_years have none because they join the records of other tables: statbel_crashes (BE), bron (NL) and unfallatlas (DE) for crashes, nilu_adt for links. counts, counts_hourly and traffic_loads take their place from count_sites. bridges also has source_key, the identifier in the source.
- Larger areas are prefixes of nuts3: BE22 is the province of Limburg in Belgium (BE223, BE224 and BE225), NL42 is the province of Limburg in the Netherlands, BE2 is Flanders. Resolve a name with `python code/extract.py --find <word>` or with data/region_groups.csv, and ask the user when a name fits several regions. A municipality is not a region: use extract.py --municipality, or --near and --bbox.
- The keys and relations of all tables are in datapackage.json (primaryKey, uniqueKeys, foreignKeys, and relationsNotComplete for relations with gaps).
- Table keys: bridge_id, work_id, crash_id, site_id, link_id, sign_id, surface_id, detour_id, point_id, measure_id, segment_id, route_id, path_id, section_id, feature_id, structure_id, closure_id, pavement_work_id, volume_id, condition_id, stretch_id, junction_id, and section_id in road_sections. The key of traffic_per_year and traffic_loads is site_id and year, that of road_section_years section_id and year.
- bridge_condition.cluster_id points to the bridge clusters, for 572 of its 2,825 rows; link says how. 330 links rest on a weaker rule. The other structures have no place.
- From a bridge in Flanders to speed limits, lanes and routes for heavy transport: clusters/bridge_segments_BE, then segment_id in road_segments and transport_routes.
- crash_segments joins crash_id to segment_id, count_site_segments joins site_id to segment_id, street_counts has segment_id. Read rule and certain first. A counting place can have several segments: do not divide or add its volume. A segment can have several places: reduce to one row per segment_id and year before a join (rule in DATA_DICTIONARY.md, count_site_segments).
- road_section_years joins volume and crashes of a section of a main road per year, years without a crash included. Take no_overlap = yes in road_sections before sections are added up, and read basis (how the extent of the section is known) and method (how the volume was obtained). Flemish regional roads have one volume, volume_2019 in road_sections, and none per year. junction_group of crash_segments = junction_id of road_junctions.
- crash_segments.segment_id = section_volume_segments.segment_id with main_section = yes, then volume_id to section_volumes, gives a crash on a main road of Flanders the volume of its road (level of 2019).
- road_segments, Flanders: leave out the rows with replaced_by before you count segments or add lengths. Their road stands in the table under its newer number as well. Keep them for a join by segment_id, because 564 rows of transport_routes name such a segment.
- transport_routes.segment_id points to road_segments.segment_id (Flanders). structures.nearest_bridge_cluster points to the bridge clusters. link_id (traffic model) and segment_id (road register) are different networks and do not join by number, only by place.
- Bridge cluster: cluster_id (BR-<country>-<number>). bridge_members links a cluster to records of any table: fields table, record_id, relation, distance_m, theme. complex_id in clusters/bridges_<country> joins neighbouring decks. clusters/bridge_codes_1.4_to_1.5.csv translates codes of version 1.4.0 (rows with still_used = no).
- crashes.link_id points to links.link_id. counts.site_id points to count_sites.site_id. works.site_key groups the periods of one works site; clusters/works_sites_BE.parquet has one row per site_key.
- Roads: use the field road_label, which is the same in every table that has it (N80 and A13 in Belgium, 2 for the A2 and 207 for the N207 in the Netherlands, A45 in Germany). One number can be a road in each country, so filter on country too. The field road keeps the text of the source. detours, road_junctions, clusters/works_sites, clusters/bridge_segments and bridge_condition have no road_label; bridge_condition writes N080 in road_above and road_below. For works of GIPOD and of the Netherlands use road_by_place. Three roads of AWV have the codes R1a, R1t and F203h.

## Rules when you answer with these data

1. A relation between a crash and a bridge, a road or a work is a relation in space. Do not present it as a cause or as an effect of the works.
2. crashes_injury_100m counts crashes around a structure. For crashes on the bridge itself use crashes_injury_on_bridge_links. Do not add it over bridges: one long link can belong to several.
3. Do not compare condition marks between countries. The scales differ, and most bridges have no open mark.
4. Do not compare numbers of bridges between countries. The lists differ in coverage and in what one row is (LIMITS.md). To count crossings instead of decks, count the values of complex_id.
5. The Dutch crash table holds all registered crashes, also with damage only, and has no month or day. Filter on severity before comparing with Belgium or Germany. injury_crash = 1 is one filter for the three countries. For shares of road users leave out the crashes with road_users_known = none. goods_vehicle holds vans in Belgium and the Netherlands and not in Germany: compare countries with lorry. A Belgian crash with location_level = municipality stands on a stand-in point; a Dutch crash on the middle of a road segment can lie up to half of place_segment_length_m away.
6. Traffic on links is modelled and holds one direction, also on roads with two directions on one line. The modelled heavy traffic is two to four times the counts on main roads. For one volume per place and year use traffic_per_year, and read directions and attention in each row. All counts are in counts, with the quantity, the period and the method in each row; for normal traffic leave out rows whose value_plausible is no or doubtful, and for a study of works keep them, because a closed road gets such a mark. The method says whether a volume of the Dutch national roads was counted. Counting places of these roads whose note starts with "not in the network of 2025" lie on newer sections: leave them out when you count places or add volumes. In Belgium the field road_part of count_sites tells whether a place lies on a main carriageway, an interchange, a ramp or a part of the lanes: for the traffic on a road keep main carriageway and empty. A place with same_counter_as is another reading of the same counter. jump_check in traffic_per_year flags a volume that differs from the years beside it: tell the user when a volume that you use has a flag, and do not call it an error.
   section_volumes gives one yearly volume at the level of 2019, on main carriageways for both directions together, and the source does not say whether it was counted.
7. Name the holders of the sources you used (DATA_LICENCES.md). Keep the field source_id in any table you pass on.
8. State the date of the data: 22 December 2026, or 16, 25 and 26 December 2026 for street, manager, type, class and nodes of the roads of Flanders, or 24 December 2026 for road_segments, transport_routes, cycle_paths, road_features, structures, reference_points and the sources that version 1.4.0 added to counts, limit_signs, dangerous_points and pavement_surface, or 25 December 2026 for section_volumes, bridge_condition, noncommercial/, the interchanges, ramps and posts of awv_telposten in counts, and street_counts (its hours are of April to September 2026). Works of the Netherlands are a snapshot of that day.
9. If a value is missing, say that the source gives none. Do not fill it in.
10. width_m of German bridges comes from the csv file of BASt. 820 widths do not agree with area divided by length (LIMITS.md).
11. Do not add the rows of structures to those of bridges: one structure can be in both.
12. In cycle_path_condition class 1 is the best.
13. In works, the closure narrowed lanes means that no lane was closed. It is the class of more than half of the GIPOD records; leave it out when you count closures. The status of an AWV record is that of the whole site; compare end with the date of use. For a closed main carriageway of AWV take closed_part = main, or main and side: the closure full carriageway can also be a ramp. The periods are reserved time.
14. The field laid of pavement_surface is empty for nearly all sections of Flanders. record_date is the date of the record, not of the pavement.

## Changing this repository

- Do not add records of a source without a licence that permits redistribution. Four sources are known to the code and left out of the files for this reason (column in_release of CATALOGUE.csv).
- A source that forbids commercial use goes into noncommercial/ and into no table or cluster. The rows of Telraam outside Flanders are an open case: the holder gives two statements ([DATA_LICENCES.md](DATA_LICENCES.md)). Tell the user this before a commercial use.
- Do not add personal data. code/persons.py takes names and numbers out of the descriptions of works. The crash tables hold no names, no plates and no exact dates.
- A new source needs a row in CATALOGUE.csv, its fields in code/meanings.tsv or code/describe.py and a check in code/checks.py. CONTRIBUTING.md gives the steps and the conditions for a source.
- A new value of a class needs a line in code/code_meanings.tsv; describe.py names the values and fields without a meaning. A new key or relation goes into code/schema.py.
- Note every change of the files in CHANGELOG.md and raise the version in code/describe.py, README.md (two places), guide/about.md, guide/get-the-data.md, CITATION.cff, .zenodo.json, AGENTS.md, llms.txt, REPRODUCE.md, code/download.py and examples/. Run mcp/pack.py after a change in mcp/.
- Text in this repository: plain English, short sentences, no claims beyond what the files show.
- Run `python code/checks.py` after a rebuild. All checks must have the expected value.
