# Changes

## 1.7.0, 25 December 2026

New data for Belgium from four sources and one that is extended. The records and codes of version 1.6.0 are the same; in count_sites the number of values changes for eight places whose series got longer.

Traffic
- count_sites and counts BE: 431 places on interchanges and 980 on ramps of the Flemish motorways, with the vehicles per day and the long vehicles per month from 2013 to November 2026 (Verkeerscentrum). Eight main carriageways get 774 earlier or missing months.
- count_sites and counts BE: 57 posts of AWV on regional roads with counts from 2013 to 2018, among them the N80 and the N722 at Sint-Truiden (source awv_telposten).
- count_sites has a new field road_part: main carriageway, interchange, ramp, or a part of the lanes. The bridge clusters, the road clusters and the map use only places on a main carriageway and places without this field, as before; the totals per region count all places.
- New table section_volumes: 9,164 sections of the main roads of Flanders with one yearly volume, reference year 2021. LIMITS.md says how it compares with the counts.
- New folder noncommercial: the volumes on about 12,000 road sections of Wallonia, per year for 2024 and 2025 and per month for 2025. The source permits a use that is neither commercial nor advertising, so these two files are kept apart from all others.

Bridges
- New table bridge_condition: 2,657 structures of the Flemish administration, 2,561 of them with a condition class, from two lists given to the Flemish Parliament in 2020 and 2026. 201 structures are linked to a bridge.

Clusters
- Three bridge clusters have another nearest counting place, and five road clusters more counting places, from the posts of AWV.

Tools
- extract.py, download.py and the MCP server know the new files. The server puts ramps and interchanges behind the main carriageways and shows the condition class of a linked bridge.
- New scripts: add_ramps.py, add_volumes.py, add_condition.py. 15 new checks.

## 1.6.0, 25 December 2026

New data, and corrections after every table was compared with its source files again, by subject. The keys of the records and the codes of bridges and works sites are kept.

Traffic
- counts and count_sites NL: the volumes of the national roads (INWEVA of Rijkswaterstaat) are given for each year from 2012 to 2025 instead of 2025 only: 107,863 new values, and 3,212 counting places that are not in the network of 2025. 2,474 of the 3,840 sections of 2025 have all 14 years. The years are joined by the links that the source gives between its networks and by the lines of the sections. LIMITS.md names the breaks in the series.
- counts NL: the method of a volume follows the codes of the source, apart for all and for heavy vehicles. Three volumes of 0 heavy vehicles that version 1.5.0 left out are back, with a note.
- The volumes of 2025 are the same. The place of a section is now the middle of its line; half of the 3,840 points move by less than 6 m and 1% by more than 250 m.
- New script code/add_inweva.py. The road clusters, the bridge clusters and the map use the sections of 2025, as before.

Crashes
- crashes NL: the field lighting holds the state of the street lights (802,588 crashes), and road_manager_kind is other instead of empty for 1,907 crashes.

Bridges and structures
- bridges NL: the two records of the Zeelandbrug were missing, because their points stand in the water outside the regions. They are added.
- bridges DE: four parts whose place lies 31 to 39 km from the map sheet of their number are marked in position_doubtful.
- bridges BE: the municipality is read from the exact outline (77 rows change, 18 of them were empty).
- clusters: distance_m of Dutch outlines joined by a code or as a deck is that to the nearest other outline. The works fields of the German road clusters are empty instead of 0, because the files hold no works of Germany.
- structures: the position of 56 tunnel sections of Brussels is given, and the length of three Dutch structures follows the line.

Works
- works NL: 637 works of Rijkswaterstaat had no place, because the feed gives a line and no point for them. They have one now. Nine closures are read from the warning text.
- works BE: 1,289 records of AWV had no place, because the source gives a point as a line of length zero. They have one now. works_sites has 366 more sites, with new codes, and 179 older sites have more periods.
- works BE: the point of 554 records of GIPOD with an outline that crosses itself is moved into the outline.
- works BE and pavement_works: names of persons were left in descriptions of AWV, and a telephone number in one. They are taken out (133 rows change).
- detours: four routes read "nan" for an unknown end. pavement_works: one site is a renewal and not a local repair.

Roads, pavement and signs
- road_segments BE: the speed limit of 279 Flemish segments is that of the longest part, as the dictionary says. Parts were counted more than once. The place and the fields that belong to the limit change with it.
- road_segments NL: 106 night limits that hold for a small part of the segment are removed, and speed_basis is corrected in 15 rows.
- reference_points BE: the kilometre posts of Wallonia have the road number of the other tables (N550 instead of N550000; 9,081 rows).
- transport_routes BE: 127 street names moved from road to street.
- pavement_surface NL: 3,242 binder and base courses of Zuid-Holland that lie under a listed surface layer are left out. road_part is corrected or filled for 3,091 areas of Utrecht.
- limit_signs BE: three heights of Brussels are empty, because the code and the text of the sign contradict each other. The texts of the signs of Brussels have no padding any more.
- road_features: eight states of section speed control, three materials and six lengths. safety_measures: 11 points.

All tables
- nuts3: the region is read from the exact outline and not from a simplified one. It changes for records within about 40 m of a border, for example for 200 of 3.8 million crashes.
- LIMITS.md and DATA_DICTIONARY.md say more on German crashes by state, crashes on default points, advance signs, wrong kilometre posts and the second arcs of the modelled traffic.
- counts NL: 92 values are marked as doubtful in the field value_plausible, 85 of INWEVA and 7 of Zuid-Holland (7 in version 1.5.0).

The checks are 218. New file compiled/bridge_codes_1.5.0.parquet, with which bridges that were new in version 1.5.0 keep their code. Map: a region comes into view at the right scale after a search for a town.

MCP server 1.2.1: the tool traffic_counts gives sections of national roads that ended after the present ones.

## 1.5.0, 24 December 2026

A corrected version. All tables were compared with their source files again, by subject: bridges and structures, works and pavement, crashes and traffic. The keys of the records are the same, and most rows are the same; the changes are listed here. Users of version 1.4.0 should read the points on closures of works, places of Dutch crashes, modelled traffic, dates of laying and bridge codes.

Crashes, traffic and road segments
- crashes NL: names of Súdwest-Fryslân and Noardeast-Fryslân were stored with broken letters (6,397 rows).
- crashes BE and NL: the fields for road users are empty instead of 0 where the source gives no type (31,856 and 294,163 rows). A crash that the source calls one with a pedestrian now has pedestrian = 1 (133 and 5,081 rows). New field road_users_known.
- crashes BE: road_works is empty instead of 0 where the obstacle is not recorded or unknown (31,524 rows).
- crashes BE: 1,315 crashes of 2022 and 2025 on points that stand for a whole municipality have the level municipality; 633 lost their link and 65 their road number. New field location_note, new file compiled/default_points_statbel.csv.
- crashes NL: the level exact is split into junction (268,986), hectometre post (356,764) and middle of road segment (328,484). The old levels junction and hectometre, where the source chose one of several, are now called junction, one of several (64,355) and hectometre post, one of several (728). New field place_segment_length_m. 112,720 crashes on the middle of a segment longer than 200 m no longer have a link.
- crashes: new fields obstacle and lighting (Belgium), weather filled for the Netherlands (788,406 rows), accident_type (Germany), place_outside_municipality (Flanders, 435 rows with yes).
- links: crash numbers follow the crashes (145 links in Belgium, 33,440 in the Netherlands). Injury crashes on links: Belgium 270,174 to 269,541, Netherlands 159,607 to 136,065. Germany is unchanged.
- counts: 27 volumes of heavy vehicles that were 0 on roads with more than 1,000 vehicles per day are left out (24 in Germany, 3 in the Netherlands). New field value_plausible in counts (43 rows with no and 353 doubtful) and counts_hourly (249 and 216).
- counts NL: 30 points of Zuid-Holland with 386 yearly values were missing, because their number stands in another column of the source. They are added.
- count_sites: new fields moved_m (163), note (46) and same_counter_as (482 places). The road number 9999 of three places in Zeeland is empty.
- road_segments BE: the length of 27,439 Flemish segments was too long, mostly by a factor of two; the sum falls from 73,205 to 66,840 km. For 24 segments the longest part is another one, so the limit, its basis and the place change with it. The length of the Walloon rows is that of the line.
- road_segments BE: separate_carriageways follows the Wegenregister (77,082 rows; all motorways of Flanders now have yes, and 47,530 cells are empty because the Wegenregister gives no type of road for them).
- road_segments NL: 198 night limits that belonged to another part of the segment than max_speed are removed.
- road_segments: new fields speed_plausible, width_plausible and limits_plausible. Limits and lanes are whole numbers, and so are the scores of cycle_path_condition, the limits of transport_routes, year_built of structures and days_counted of counts_hourly.
- cycle_paths: 23 cells with the fill values 99.99 and 9.99 are empty.
- roads BE: length_km leaves out ramps and link roads (R1: 16.66 instead of 30.32 km), new field length_with_ramps_km, crash rates follow (320 roads), speed_limit_main of 29 roads and volume_median of 18 roads change. roads DE: no rows for A 0 and B 0.
- code: counts.py stopped with an error, because a comment hid the join with the counting places. network.py, harmonise.py and common.py keep whole numbers with empty cells as whole numbers.
- Modelled traffic: the values are unchanged, but the documents now say that they hold one direction and overstate heavy vehicles. New file compiled/modelled_traffic_against_counts.csv.

Bridges and structures
- bridges NL: 96 outlines of KernGIS that shared an empty or repeated identifier were missing, among them the Maasdeltatunnel and the viaducts of the A24. They are added. Two exact second copies stay out.
- bridges NL: 150 outlines of parts moved to the table structures: piers, abutments, foundations, pile caps, walls, kerbs, stairs, lift towers and noise barriers.
- bridges DE: the csv file of BASt of March 2026 is a second source. The mark changes for 4,644 parts, the load index for 268, the state of service for 160, year of construction for 33, material for 83, length for 32, area for 80 and width for 898 (846 were empty). 232 parts that stand only in this file are added without a place.
- bridges: structure_kind follows the source more closely: 175 records of Belgium, 716 of the Netherlands and 3,929 of Germany change (rail bridge, foot or cycle bridge, pipe culvert, noise barrier, wildlife crossing).
- bridges DE: 1,414 roads that run beside the structure moved from carries to the new field runs_beside. 31 texts in crosses lost a prefix. design is filled for 3,503 more parts and follows the csv file for 352 others.
- bridges NL: restriction (5), increased_inspection (8), deferred_works (11) and planned_works (36) are read from all maps of the state of the infrastructure. 22 placeholder names are empty.
- bridges: new fields structure_code, load_index_source, runs_beside, movable, position_doubtful, source_status and record_note.
- limit_signs: new field last_seen (Netherlands, 15,934 rows).
- structures NL: 58 lengths corrected, among them 30,392 m for a viaduct of 95 m. nearest_bridge_cluster follows the new clusters (811 rows, 147 of them now empty).
- bridge_closures: two ends filled from the works table, with a note. dates_complete of two bridges is now yes.
- Bridge clusters NL: 7,142 instead of 7,797. Records are joined by the structure code of Rijkswaterstaat and by the distance to the outline. Decks of one complex are one bridge. 760 codes are not used any more, 105 are new.
- Bridge clusters BE and DE: rail, foot and cycle bridges are not joined with the road bridge beside them, and records are attached by the outline. Belgium 5,738 clusters (8 codes not used any more, 7 new), Germany 41,509 (10 new).
- Bridge clusters DE: load_index is that of the worst part (635 clusters change). 37 parts without a place are attached by their structure number. Length, width, year of construction, type, material and state of service are those of the longest part and not of the first one.
- Bridge clusters: new field complex_id. structure_number is filled for the Netherlands (3,365 clusters). New file clusters/bridge_codes_1.4_to_1.5.csv; its field still_used tells whether the old code is still in use.

Works, detours and pavement
- works, GIPOD: closure is narrowed lanes, not lanes, for 379,904 records whose only effect is narrower lanes. AWV: 1,118 records changed to narrowed lanes (510 from no carriageway lane, 608 from unknown), 331 from full carriageway to closed except local traffic, and 144 with alternating traffic to lanes.
- works, Netherlands: closure reads the vehicles and the carriageway of the feed, and the warning text where the feed names no measure. 2,345 of 9,231 records changed: 482 to cycle path closed, 35 to closed to goods vehicles, 245 to slip road closed, 596 to one direction closed, 362 from unknown to full carriageway, 625 from unknown to lanes. New field closure_basis.
- works, AWV: length_m counted lines that lie on each other twice after they were simplified. 3,567 lengths changed, 2,126 of them by more than 5% and 10 m; 1,702 km less in all. The lines in wkt changed for 7,122 records.
- works, GIPOD: 299 records without dates have the status no dates (planned before), and 135 records whose start lies before the year 2000 in the source have the status under way (planned before). The owner is given for all 701,824 records.
- works, Wallonia: August written without its accent was read as an unknown month (four starts and two ends), and En cours (going on) as an end on 31 December 2018 (six ends, now empty). The four works with another start moved in the order of the rows.
- works: new fields lanes_open, detour_for, status_source, kind_from_text and periods.
- works, GIPOD: 89 points moved by about 1 m.
- works_sites: new fields closure_strongest, spread_m and same_as_site. closures names narrowed lanes (343,294 sites). The owner is given for all sites. The old sites and their codes are the same; 48 sites are new.
- detours: new fields work_id and works_cancelled. The text None became an empty cell in road_users (50 lines).
- pavement_surface, Belgium: laid is empty for 13,007 of 13,054 sections, because it was the date of the record or of a survey. New fields record_date and laid_precision.
- pavement_surface, Netherlands: surface filled for 12,340 areas of the state roads and 136 areas of Zuid-Holland, and corrected for 157 areas of Zuid-Holland (asphalt with gravel, printed concrete, printed asphalt, porous and open asphalt).
- pavement_works: 32 rows changed class (31 of 14 sites from local repair to renewal, one from renewal to local repair). A rule on the words gives the class, and the list in compiled/ has the same classes.

Personal data
- works BE: the descriptions of AWV held names of contact persons, telephone numbers, e-mail addresses and logins. They are taken out by rule and read [removed] (344 rows, and 2 rows of the table pavement_works). Please use this version and not an earlier one.

Empty instead of 0
- links and bridge clusters of Belgium and Germany: the fields for crashes with damage only are empty, because the sources hold no such crashes. roads DE: works_current and works_structure are empty, because the list of current works is not in the files.
- counts DE: days_counted is empty instead of 0 for 1,197 values of BASt.
- Download of the map: the fields for road users are empty where the source gives no type.

Documents and code
- New file LIMITS.md with all limits by subject; the README holds the ten most important ones.
- 213 checks instead of 184.
- The map shows Dutch works with one direction closed, and no longer shows closures for cyclists only, for heavy vehicles only or on slip roads as a closed carriageway.
- Map: road numbers of Flanders on the cards are written as on the signs (A0020 is A2), and the zones of Brussels name their own source.
- MCP server 1.2.0: answers with the new code when an old bridge code is asked, gives value_plausible, and keeps narrowed lanes apart from closed lanes. The skill has the same rules.
- New scripts outlines.py, persons.py and modelled_against_counts.py; the meanings of new and changed fields are in code/meanings.tsv.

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
