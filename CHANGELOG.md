# Changes

## 1.4.0, 24 December 2026

The open sources that the README listed as known and not used yet are now in the files. 25 sources were added. The tables of version 1.3.0 keep their rows and keys; three of them got rows of new sources.

Added
- Table road_segments: 1,676,590 segments of the Netherlands (speed limit, class, width, lanes, built-up area, narrowings, medians, guard rails, limits of mass, axle load, height and length; WKD of Rijkswaterstaat) and 562,481 of Belgium (speed limits of all roads of Flanders as derived by AWV, regional roads of Wallonia, segments of Brussels).
- Table transport_routes: 111,043 segments of the networks for exceptional transport, cranes and long goods vehicles in Flanders and Wallonia.
- Tables cycle_paths (60,229 sections) and cycle_path_condition (136,062 sections with an evenness class or a layout score) along the regional roads of Flanders.
- Table road_features: safety barriers, medians, section speed control, junctions, interchanges, pedestrian crossings, hard shoulders, emergency bays and overtaking bans.
- Table structures: structures from the lists of Rijkswaterstaat (in and over the national roads), Zuid-Holland, Utrecht and the tunnels of Brussels, with the nearest bridge cluster.
- Table reference_points: kilometre posts of Flanders and Wallonia.
- counts and count_sites: 2,430 permanent counters of BASt on German motorways and federal roads (2003 to 2025), and the provincial roads of Utrecht, Flevoland, Overijssel and Zeeland. New field note with the remarks of the source.
- pavement_surface: provincial roads of Zuid-Holland and Utrecht. New field road_part.
- limit_signs: signs C21 to C29 of Brussels. dangerous_points: crash concentration zones of Brussels.
- Road clusters: main speed limit, median width (Netherlands), length and width of cycle paths, length of safety barriers and length in the 120 t network (Flanders).
- regions.csv and region_groups.csv: numbers of road segments, transport routes, cycle paths, road features and structures.
- MCP server 1.1.0: tool road_attributes.
- skill/open-road-safety-data: a skill for agents, with a script that fetches the files a question needs, checks them and names the sources.
- .zenodo.json: the archive is described as a dataset.
- SOURCE_FILES.md: the exact address of each file of this version.

Changed
- Bridge clusters: the identifiers are the same. The nearest count changes for 5,518 German and 325 Dutch structures; 10,994 German structures have a count within 1 km (6,104 before). The surface at a structure is taken from the carriageway only.

- Bridge clusters: the field sources names the source of each linked record. Before, one source was named for all signs, zones or surfaces of a country (13 clusters of Belgium and 149 of the Netherlands).
- MCP server 1.1.1: find_bridges finds names and municipalities without their accents.
- README: how to use the dataset with different assistants, by address, as a skill or as an MCP server. The branch claude-plugin holds the skill as a plugin without program files.

Left out, with the reason in the README: the restrictions of RDW, the sections of Noord-Brabant, the page of Gelderland, the works and live counts of Brussels, the speed limits of AWV of 2018, and layers of the Weggegevens that repeat other tables.

## After 1.3.0, 24 December 2026

No data file changed.

Added
- mcp/: a server for the Model Context Protocol with 11 read-only tools over the tables and clusters, the script that makes its SQLite file from the Parquet files, a bundle for the Claude desktop app and 59 checks.
- DATA_DICTIONARY.md and datapackage.json: the meaning, type and share of filled cells of every field of the cluster files (bridges, bridge_members, works_sites, roads).

Corrected
- DATA_DICTIONARY.md: the field road of the Belgian crashes is the regional road or motorway within 30 m, added in this dataset, and not a number of the source. The classes of location_level are named.

## Code corrections after 1.3.0, 23 December 2026

The steps from clusters_bridges.py to checks.py were run on the published files of version 1.3.0. They give the published files back. Two statements in the code were corrected. No data file changed.

- code/clusters_bridges.py: the step for Germany stopped with pandas 3, because pd.factorize was given a list. It now gets an array.
- code/clusters_roads.py: the statement that fills the field label of the German roads stood inside a comment, so the step left the field empty. The published file has the field filled, and the step now fills it.
- Note on code/works_sites.py: the step runs before clean_positions.py. Run on the published works table, it leaves out the eight sites whose place was removed afterwards and numbers the sites anew, so the published file of sites should be used as it is.

## 1.3.0, 23 December 2026

Every pair of related tables of version 1.2.1 was checked row by row. This version corrects what the check found and adds two tables.

Added
- Table bridge_closures: 15 bridges of Flanders with dated closures or restrictions, compiled from the pages of the owners, each linked to its bridge record and cluster. The list is compiled/bridge_closures_flanders.csv.
- Table pavement_works: 839 periods of pavement works of AWV in the province of Limburg with a class (renewal, local repair, combined works, small works, asphalt works of unknown kind). The list is compiled/pavement_works_limburg.csv.
- Map: both tables as layers, and counting places coloured by vehicles per day.
- regions.csv and region_groups.csv: field safety_measures.
- code/compiled_tables.py, code/files_list.py; 22 more checks (131 in all).

Corrected
- Works of Belgium, GIPOD: the point of an outline that crosses itself was not the centre of the outline. The point is now the centre of the largest part of the outline after it is made valid: the place of 101,276 records changed, of 16,302 by more than 100 m and of 3,335 by more than 1 km. 909 records changed region. 74 of the 92 records left without coordinates in version 1.2.1 have their place and outline again; 18 remain without. In this version the points were computed from the published outlines (field wkt). Works sites: place of 73,827 sites, region of 451.
- Works: status period over for 1,300 Dutch records and 45 records of GIPOD whose period had ended. gipod_id: the placeholder -1 removed from 280 records of AWV. Empty texts and placeholders are empty cells (action, source_type, description, structure_key: 65 cells).
- Limit signs of Belgium: 142 values read from texts such as 3t5, 3m80 or C29,2,10 were wrong (3.0 for 3.5, 29.2 for 2.10). One date of placing in 2050 removed. The limits of signs in the bridge clusters use the same ranges as value_plausible: 24 height limits and 1 mass limit changed in Belgium, 1 mass limit in the Netherlands.
- Road clusters of the Netherlands: counting places of provincial roads were never attached, because the road number was written in another way; 66 provincial roads now have their 297 places and a volume. National roads are keyed by three digits: RD-NL-national N18 is part of RD-NL-national 018, and RD-NL-national N209 is now RD-NL-national 209.
- Road clusters of Belgium: crashes_per_km_year is 0 and not empty for 42 roads without a crash. Germany: a census section given in several parts counts once (count_sites of 87 roads, volume_median of 74), and volume_last_year is filled.
- regions.csv and region_groups.csv: bridges_restricted_or_closed missed 30 bridges whose state begins with not in service or is ruined (2,924 before, 2,954 now). The field works follows the corrected regions.
- Bridge clusters of Germany: structure_number filled for 3 clusters; last_inspection is the newest among the parts (146 clusters); 6 values of strengthening translated (469 parts, 297 clusters).
- Bridges of the Netherlands: the fairway file gave the village Vriescheloo to 19 bridges elsewhere in the country; that municipality is removed (17 clusters). Sizes of zero are empty cells (32 Dutch and 3 Belgian bridges).
- Counts: days_counted is empty where the source gives 0 days for a mean (1 site and year). Texts of no characters are empty cells in count_sites (name, road), limit_signs NL (text), pavement_surface NL (source_code) and bridges NL (source_key).
- CATALOGUE.csv: period of the loops of AWV is 2008 to 2016.
- Map: switching a layer on no longer changes the zoom; a line under the list of layers names the layers that need a closer view. Opening the data of a region no longer zooms out. The data around a point move the view only when the circle is not in view. A click selects the mark nearest to the pointer.
- README and DATA_DICTIONARY.md: statements that the files did not bear out (common fields of the tables, relations of the bridge members, 13 sources of one bridge, 849 widths, origin of the misplaced works, periods of GIPOD, coverage of the works sites, duplicates among the detours, parts of the German census sections, municipalities of the dangerous points).

Changed
- All text fields are stored with the Arrow type string in every file. code/works_sites.py leaves out two periods that end after the year 2262, so that every version of pandas gives the same sites and codes.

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
