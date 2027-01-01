# Changes

## After 2.0.2, 1 January 2027

Documents only. No table and no field changes, so the version stays 2.0.2. The points were found when the files were compared with their documents once more.

- DATA_DICTIONARY.md, datapackage.json, FIELD_QUALITY.csv and code/meanings.tsv: structure_code and owner of the Belgian bridges are filled for 66 records of two lists, not for 93 of three.
- LIMITS.md: 25 rows at 10 places of Belgium lie below a tenth of the median year of their place, not 16 rows. New points: the hours of the AWV loops of 2014 to 2016; the separator in three fields of pavement_works; a value that stands twice in four cells of safety_measures; the field parts of one German section.
- README.md: the row of clusters/bridges is named bridges and other structures, because its numbers for the Netherlands and Germany hold tunnels, underpasses, wildlife crossings and other structures too. code/overview.py writes this name.
- docs/index.html: the text About gives the bridges of version 2.0.2 (53,626) and the counting places (about 30,000; count_sites has 34,871 rows, and some places have more than one row), and says which crashes count as having a location.
- Three documents that describe the skill and the plugin branch: the size and the content of the plugin branch as they are (0.5 MB, 24 tables, no network). The skill folder of the branch main is another form of the skill.
- analysis/volume_and_crashes/README.md: the years per country; 592 rows are 530 roads, and 231 rows with an own exponent are 222 roads; seven variants of the Belgian value on the same road hold zero, not four; 2.15% in place of 2.1%; pyproj in the list of packages; the rule behind the intervals of the figure. Two sentences say less than before. No number of the study changes.
- FIELD_QUALITY.csv, code/add_condition.py and code/clusters_bridges.py: the words for how lists were read.

## After 2.0.2, 30 December 2026

Documents only. No table and no field changes, so the version stays 2.0.2.

- The start page begins with a table of the files: what is in them and from where they come.
- The start page also shows how complete and how right each kind of data is, in three levels. [guide/data-level.md](guide/data-level.md) gives the rule, the test behind each level and what was not tested.
- New: code/data_level.py, which calculates the levels from the published files, and compiled/data_level.csv with one row per measure. Some of its rows rest on results that were already in the repository. Some tests are new, for example the yearly traffic volumes of two countries at their border.
- LIMITS.md names the new test at the borders.

## 2.0.2, 28 December 2026

This version corrects traffic volumes of the Flemish motorways that do not fit the stretch beside them for a year or more and were marked as plausible, and errors that were found when all tables were compared with the files of the sources once more. It adds no source, and no table or field is removed. Some codes of Dutch bridges are new.

Corrected values
- counts, Belgium: 304 monthly values (148 months of seven stretches, all vehicles and long vehicles) are now doubtful in value_plausible, and note says why. The clearest case is BE-V2238002272 on the E17 in Lokeren: from July 2019 to November 2022 its volume is about half of that on the next stretch, and lower than the volume before the entry in 39 of the 41 months. The values of the source are unchanged. The rule, its limits and the seven stretches are in METHODS.md, section 3.
- traffic_per_year, Belgium: the marked months are left out of the mean of the year, which changes 18 yearly volumes. 15 years with fewer than nine other months are doubtful. In Lokeren these are 2019 to 2022. attention has a new value for these years. The volume of both directions is empty in 28 rows, because the two directions of these years no longer rest on the same months.
- jump_ratio, jump_check, jump_years and jump_nearby follow. They compare each volume with those of the other places, so jump_check changes in 35 rows of Belgium, 112 of the Netherlands and 5 of Germany, and jump_ratio in 1,467 rows of Belgium.
- road_sections, Belgium: where two sections hold the same road segment, no_overlap now keeps the stretch that covers more of it. In Lokeren the stretch from the interchange to the parking Kalken stands for the 7.4 km with 104 injury crashes, and no longer the short stretch between the two entries. The choice also changes at Zwijndrecht and at Groenendaal.
- road_section_years: in Belgium 27 rows change, 16 of them in the volume and the vehicle kilometres, the others in the marks only. jump_check also changes in 14 rows of the Netherlands and 2 of Germany.
- clusters/bridges_BE and ready/: the volume of the nearest counting place follows for two bridges on the E17 at Kruibeke, and the volume of both directions is empty for seven, because the two directions of 2026 no longer rest on the same months.
- docs/data: the map shows the corrected volume of two bridges and two counting places.
- analysis/volume_and_crashes: calculated again. The exponent of the Belgian motorways on the same road is -0.70 (0.31) and no longer -0.33 (0.25). The volumes at Lokeren and on the R2 had pulled it towards zero. The value still differs from the exponent between roads and from that of Germany. Its size and its sign are not certain: the study now shows it for the years up to 2021 and from 2022 apart, and with the doubtful volumes put back. The exponents between roads of the regional roads of Flanders and of the Dutch roads that are no motorway change by at most 0.06, because of the corrections below. On the same road the Dutch values of these classes move more, inside their wide intervals.

Corrected after a second review of all tables against the files of the sources
- section_volumes, Belgium: 61 more sections (44.9 km) hold the volume of one direction and were marked as both. They are now marked one, with a note. The whole E19 from Machelen to Kontich is among them. In road_sections the field volume_2019 is empty for five sections whose volume is that of one direction and whose length and crashes are those of the whole road.
- road_sections, Netherlands: the length of 71 sections of state roads with both directions was 10% to 91% too long, and that of 23 more up to 10%, because the two lines of a road with two carriageways were both counted. Each such line now counts half. The vehicle kilometres and the rates of these sections follow.
- crashes, Netherlands: on_bridge, in_tunnel, road_works and temporary_closure are empty and no longer 0 for the 421,796 crashes with a short registration (7,689 with injury), which hold no circumstances. The four marks that the source gives for such crashes stay.
- road_segments, Flanders: built_up_area is partly where the source gives a built-up area for a part of the segment or for one direction only (26,070 segments, 5,028 km). They were yes or no by the row that was kept. built_up_area of road_junctions follows (12,634 rows). built_up_share of road_sections now counts a segment with partly for half of its length, in the Netherlands too.
- counts and traffic_per_year, Netherlands: 226 of the 380 volumes of all days of Utrecht equal the volume of the working days and are doubtful. In Zeeland the volumes of 2023 that lie more than 15% below 2024 are doubtful, and the two places on the A256 at kilometre 2.60 hold one direction each. The nearest count of 84 Dutch bridges (18 have none any more) and the median volume of Dutch roads in clusters/roads_NL follow.
- traffic_per_year, Belgium: heavy_plausible follows the mark of the volume in 34 years of the Verkeerscentrum, and attention names the 202 yearly means of the loops of AWV that rest on fewer than 100 days. counts: the 62 places of Telraam with 0 vehicles on 13 October 2026 are doubtful.
- bridge_condition: two links were wrong and are removed (structures 7252 and 2547). clusters/bridges_NL: the Muntingbrug and the Julianabrug in Groningen, and the Mienscheerbrug and the Lettelberterdiepbrug, are bridges of their own, and so are five small bridges that were joined because all are named "Brug Vast". Seven codes are new (BR-NL-008108 to BR-NL-008114). No code changes its bridge.
- compiled/coverage.csv: the share of the crashes with a place leaves out the crashes that stand on a point for a whole municipality.

New script
- code/add_balance.py, between add_ramps.py and add_inweva.py.

Documents
- LIMITS.md: a closure in the register of works is a reservation and no proof that the road was closed, with a test against counted volumes; how the place of the Belgian crashes changed per kind of road; 22 stretches of the Verkeerscentrum without a place; keys that can change between versions.
- METHODS.md: a table of the choices that no test or paper supports.
- DATA_LICENCES.md: the holder of Telraam gives two statements on the licence; the rows outside Flanders should be treated as CC BY-NC.
- METHODS.md: the test of the balance, and how a section is chosen where two hold the same segment.
- LIMITS.md, DATA_DICTIONARY.md, REPRODUCE.md and STRUCTURE.md follow.

## 2.0.1, 27 December 2026

This version corrects errors that were found when the tables, the methods and the study were checked again with other code. It adds no source, and no table, field or key is removed. All tables were built again from the files of the sources.

Corrected values
- traffic_per_year, Belgium: 16 yearly volumes that were made from months are now doubtful in value_plausible, because they lie below a tenth of the median year of their place. An example is BE-V6059006060 on the N186, with 5 to 25 vehicles per day from 2023 on. The volumes themselves are unchanged. Fields made from the plausible volumes follow, jump_check also in 122 rows of the Netherlands and 9 of Germany (jump_ratio, jump_check, jump_years, jump_nearby, and value_plausible, jump_check and jump_nearby of road_section_years).
- road_section_years, Belgium: million_vehicle_km is empty in the 134 rows whose volume rests on fewer than twelve months. In some of them it was too high.

New field
- works, Belgium: closed_part says which part of the road is closed over its whole width: the main carriageway, only a ramp or another side road, or both. closed_direction can be the direction of a ramp, and carriageway_part names every part in the record. In 233 of the 7,682 records with a main carriageway in carriageway_part and a full closure, only a side road is closed in full.

New files
- compiled/attribute_dates.csv: the date to which each field of road_segments, road_sections, road_section_years and road_junctions holds.
- compiled/coverage.csv: how full the main variables of crashes, traffic and roads are, per region and year.
- methods/result_error_years.csv: how well errors that last several years are found.
- methods/result_sections_equal_distance.csv: pairs of counting places in one section and in two sections, compared at the same distances.
- analysis/volume_and_crashes/later_checks.py and results/later_checks.csv: the pairs of years with whole roads drawn again, the results with a counting error of 2.15%, and the simulation with the intervals of the main table.

Corrected documents
- README.md: a table of public data that are not in the files, because their terms do not allow a copy or do not state it, with address, content and use. Text that stood in two places was removed.
- compiled/series_breaks.csv: a row on the recorded place of Belgian crashes from April 2022.
- guide/which-table.md and guide/before-you-use.md: changes between years inside a country can come from the registration, so compiled/series_breaks.csv comes first. Five questions are new.
- RESEARCH_USE.md: a study of works should not filter the volumes by value_plausible first, because a closed road gets such a mark.
- DATA_DICTIONARY.md: road_count_vehicles_per_day of clusters/bridges can be the traffic of a road under the bridge (212 of the 1,180 values in Belgium; not known for 774). road_count_position tells which.
- REPRODUCE.md: all tables were built again from the source files in an empty folder. Two steps needed fields that a later step made; the order is corrected.
- METHODS.md: the conditions of each test stand beside its result. Errors in the traffic volumes that last two years or more are nearly all missed.
- METHODS.md, conclusions that went further than the test: the Dutch test of the joins shows the right complex in 133 of 134 records and the right structure in 123 of 129. The sections of Dutch provincial roads hardly help when pairs at equal distances are compared (18% against 20%, not 27%). The precision of the rules of value_plausible cannot be judged from the test. The number of flags says nothing about errors that last two years or more. The error of one yearly volume is 2.1% (Germany) and 5.1% (Dutch provinces), not 2.0% and 4.8%.
- analysis/volume_and_crashes: the way with pairs of years gives no valid value for Belgian motorways, and its interval for German motorways is wider than its standard error showed. The simulation is given for the intervals of the main table too.
- The map: the card of a bridge writes counting place, not counted, because a part of the Dutch volumes comes from a model.
- analysis/volume_and_crashes: calculated again with the corrected volumes. The published values are 17 estimates and not 17 studies. The size of the Belgian value is not known, the German difference is not clear, and one exponent does not fit small and large changes alike.
- DATA_QUALITY.md: 136,062 of the 177,734 references without a target were none, because section_id of cycle_path_condition is the key of that table. The comparison of the Dutch speed limits stands there for 2018 as well as for 2025.
- LIMITS.md: the change of the recorded place of Belgian crashes in April 2022, and the lines beside a part of 263 German motorway sections.
- guide/tables.md: the dates of the Dutch road features.

## 2.0.0, 26 December 2026

This version adds no source and changes no value of a source. It joins the traffic, the crashes and the features of the main roads per section and year, adds a table of junctions, describes and tests the methods for cleaning, joining and classification, adds a database in SQL, and gives the documents a short start page. No table, field or key of version 1.8.0 is removed.

New tables
- road_sections, road_section_years and road_section_segments: 14,610 sections of main roads in the three countries with length, speed limit, lanes and width (where the source gives them), and for every year the volume and the crashes by severity and type, years without a crash included.
- road_junctions: 713,963 junctions of Flanders, Brussels and the Netherlands with legs, roads, speed limits, roundabout and crashes, junctions without a crash included.
- crash_segments, Belgium: junction_group is filled, the key of road_junctions.

Documents
- README.md is a start page. Its parts are pages of their own in guide/: get-the-data.md, tables.md, which-table.md, before-you-use.md and about.md.

New documents and tools
- METHODS.md and methods/: for four tasks (wrong traffic volumes, records of the same bridge, road segment of a crash, class of road works) several methods from the literature are tested on the data with a known answer. The scripts, the results and the samples are there. The tests use the data of Belgium for all four tasks. The rules for sections and junctions are tested as well.
- sql/: views on all tables, 4,015 rules made from datapackage.json, 16 rules on the meaning of the values, and ten questions with their answers, for DuckDB.
- analysis/volume_and_crashes: a study made with the tables. It asks whether the injury crashes of a road change with its own traffic volume as the comparison between roads suggests. Data rules, code, results, checks and limits are given.

New fields
- traffic_per_year: jump_ratio, jump_check, jump_years and jump_nearby. 3,334 of 185,850 volumes differ by a factor of 1.25 or more from the years beside them, and 1,035 of these are flagged by a second method. For 907 a counting place nearby has the same change. value_plausible is unchanged.
- works: kind_from_text_method.

Changed
- works, Belgium: kind_from_text has the class road equipment and roadside for 989 more records of AWV of kind other, found by a text model. The classes that the word lists gave before are unchanged.

## 1.8.0, 26 December 2026

This version adds no new source and leaves one out. The files of the sources were read again with other code, to find errors and facts that the sources hold and the tables did not show. All records and keys of version 1.7.0 are kept, apart from the 27 records of the list that is left out, and the codes of the bridges are the same. The corrected fields are named below.

Small changes that follow from the corrections: design of BE-M4478, year_built and record_note of BE-M418; the region of 27 rows of bridge_condition; road_manager_kind of 46,959 crashes in Wallonia; count_sites, volume_median and volume_last_year of 29 roads in Belgium and 36 in the Netherlands (clusters/roads); nearest_count_m of 282 bridges; the comparison of modelled and counted traffic (compiled/) and the totals per region.

The files were then used as a first-time user would use them, with typical tasks of road safety statistics and of bridge and road management. The points that misled or cost time in these tests are changed:

- README.md is a third of its former length and begins with use, terms, units and the way to the data. The structure of the tables, the sources and the set-up for assistants have files of their own: STRUCTURE.md, SOURCES.md and AGENT_SETUP.md.
- DATA_QUALITY.md: the measured quality by the elements of ISO 19157, with the crashes beside the totals of the statistical offices (compiled/official_totals.csv).
- datapackage.json follows the Data Package standard, version 2: type, unit, constraints, keys and relations of each table. tests/test_schema.py compares the files with it.
- code_lists.csv: every value of the fields with a fixed list of values, with its meaning and the number of rows per country.
- ready/: the bridges of each country as an Excel file, and two GeoPackages, for use without a program.
- compiled/tables_overview.csv: rows, first and last year of each table and country.

Other new documents:
- FIELD_QUALITY.csv: origin, reliability, test, known error and coverage of the fields.
- RESEARCH_USE.md: kinds of scientific questions that the tables can support, comparison of the three countries, what to settle before a model is fitted, and what the data cannot show.
- REPRODUCE.md, with source_checksums.csv, requirements-lock.txt, tests/ and examples/: how to use the same files again and how to build them from the sources.

One source leaves the files: the list of July 2021 with the condition class of 41 structures (vr_2021_condition), because the document states no licence. With it go 27 records of the table bridges and the mark of 27 bridges. All codes of bridges stay. The classes of 2020, 2022 and 2026 in bridge_condition cover the subject.

### Bridges and condition of bridges

No key was changed or removed. The codes of the bridges (BR-...) are the same.

Corrected
- bridge_condition: 33 names, 7 municipalities, 13 road numbers and 20 managers that were read wrongly from the PDF files.
- bridges, Netherlands: municipality held a place name. It is the municipality now (9,320 of 9,553 records), and the place stands in the new field place. owner held the code of the manager. It holds the code of the owner now (224 differ), and the manager has a field of its own. The descriptions of 255 structures moved from crosses to description.
- bridges, Belgium: all street names at a bridge and not only the first three (40 bridges); two rivers that were called canals (4 records); the municipality of 613 records of the waterway register; the number of the administration for 93 records.
- bridges, Germany: region for 534 parts without coordinates; 13 bascule and swing bridges are marked as movable.
- Bridge clusters, links of the traffic model: long bridges such as the Haringvlietbrug, the Zeeburgerbrug and the viaduct of the ring road at Vilvoorde had no link. Bridges with more links than before: 90 in Belgium, 173 in the Netherlands and 785 in Germany, of which 32, 79 and 521 had none. For 20, 43 and 158 other bridges the link with most traffic is another one now.
- Bridge clusters, Netherlands: 168 bridges show the kind of traffic (road bridge) in place of "bridge over a waterway".
- Bridge clusters, Germany: strengthening gives the least advanced state of the parts (79 bridges).
- Bridge clusters, changed because other tables changed: nearest count in Belgium (another place for 155 bridges, because loops of AWV were moved); value of the nearest count in the Netherlands (141 bridges, mean of all days in Utrecht and Overijssel); works in the Netherlands (802 bridges, because the works have lines now) and detour lines (193 bridges).

New in the tables
- bridge_condition: 168 more structures (2,825), the class and the dates of West Flanders of 2022 (692 classes), the list of priority structures of 31 December 2025 (39 structures with action, target date, date on the list and cost), restrictions, remarks and descriptions of the list of 2026. 574 structures are linked to a bridge, before 201; 332 of the links rest on a weaker rule and are marked (field link in bridge_condition, condition_link in the bridge clusters). One link of version 1.7.0 was wrong and is taken away: BE-C8443 is a retaining wall and not the viaduct BR-BE-004136.
- bridges, Germany: structural type in 43 classes, material of the superstructure in 45, number of spans and mean span (24,488 parts), year of the substructure, position and kind of the federal road, class of the road on and under the bridge, water or railway below as read from the name (10,442 parts), priority network, list of BASt, section and station of the federal road network, district and maintenance depot.
- bridges, Belgium: types of the roads at the bridge. 723 outlines meet only foot or cycle paths.
- structures, Netherlands: what runs on the other level, for 5,977 structures of the state roads.
- limit_signs, Netherlands: street, road segment (13,488 signs) and direction of travel.

New in the bridge clusters
- clusters/bridge_segments_BE.parquet: 11,728 pairs of a bridge outline and a road segment, the way from a bridge in Flanders to speed limits, lanes and routes for heavy transport.
- 77 new fields, among them over_waterway, movable, area, the new German fields, manager and class of the road, road and kilometre, the source of each value, the condition classes of 2020, 2022 and 2026 with the date of inspection and the planned works, dated closures, state road on and under the bridge (Netherlands), and year, owner and rule for exceptional transport from the list of Zuid-Holland.
- The structures of the condition lists and the dated closures are members of their bridge.

Last round of this version
- One name per owner. Belgium: Agentschap Wegen en Verkeer and De Vlaamse Waterweg. Netherlands: Rijkswaterstaat, municipality, province or water authority. The codes of the sources are in owner_code and manager_code. Germany: the office that keeps the file is in file_office, because it is not the owner.
- Short values without an explanation inside: restriction and condition_scale (Germany, Flanders), record_note, notes in bridge_closures.
- Municipalities of Flanders in one spelling, that of 2025, in bridges, bridge_condition and the bridge clusters. Another name in the source is in place (14 bridges, 206 structures of the condition lists).
- Condition lists: condition_known says for each bridge in Flanders what the lists tell. last_inspection gives the year for Germany and Flanders alike, last_inspection_date the full date in Flanders. road_above and road_below come from the linked structure (564 and 570 bridges).
- Works: the newest works on a structure leave out inspections, measurements and cleaning. These have a field and a number of their own, and the status of the newest works is given.
- Traffic: the volume at the nearest place comes from traffic_per_year, with its road, the heavy vehicles and the volume of both directions. New: a counting place on a road of the bridge itself, at most 2 km away (1,180 bridges in Belgium, 2,166 in the Netherlands, 12,717 in Germany).
- Signs near a bridge: distance, road and manager of the sign that gives the lowest mass or height limit. limit_signs has the road segment for 9,065 signs of Flanders.
- speed_limits_at_bridge: the speed limits of the roads that meet a bridge in Flanders (4,273 bridges).
- crash_years: the number of years that the crash fields add up.
- closure_records and next_closure in place of dated_closures.
- A bridge whose name says that it was demolished has this in service_state. Outlines under 10 m2 have a mark in doubt (248 in the Netherlands).
- New table bridge_outlines: 11,107 outlines of bridges in Flanders and on the state roads of the Netherlands.

### Works, detours and pavement

Corrected
- works, Netherlands: 64 works of Rijkswaterstaat had the closure lanes, although the feed counts no closed lane. They have the class no carriageway lane now.
- works: the free text was cleaned again. Parts that were taken out read [removed]. Please use this version and not an earlier one.
- works, Belgium: 34 records on the roads R1a, R1t and F203h had the direction in the road number (R1A1, R1A2) and could not be joined with the kilometre posts. One works site as well.

New in works
- Where on the road: road code, direction, closed direction, main or side carriageway, kilometre from and to, and the exact sections, for 46,645 records of AWV; direction and kilometres for the 1,428 projects of Wallonia. km_matches_posts tells for 38,613 records whether the kilometres agree with the posts of today.
- Local time for all records (start_local, end_local).
- Municipality for 701,592 records of GIPOD, 49,409 of AWV and 8,713 of the Netherlands; street for 683,205 of GIPOD and 8,713 of the Netherlands; road number at the place for 78,759 and 1,431; the key of the road segment.
- The relation of 4,998 records of GIPOD to the periods of AWV, with the key of the period for 4,427.
- Day of the last change of the record, phase, number of source records and standard detour (AWV).
- Netherlands: lines and lengths of 5,385 works, moving works, class and category of hindrance, expected delay, object of the works and hours inside the periods.

Other tables
- detours: 9,150 detour lines of 4,062 Dutch works. The road users follow from the vehicles that the feed names; for 99 works detour_for was corrected with them. The standard detours of Flanders have route code, letter on the signs, places on the way, remark, map, and a mark for the 133 routes without signs.
- pavement_surface, Flanders: road code, direction, kilometres and day of the survey for the 23,236 sections (three have no day; 6,191 rows looked the same without the direction), asphalt mixture for 2,015, and the last works on the pavement for 7,170.
- pavement_surface, Netherlands: road number and segment for 147,328 areas, kilometres for 150,436, side of the road (Utrecht), width (Zuid-Holland), treatment and its date and level (state roads). Areas that the source gives twice are marked.
- pavement_works: key of the row in works for all 839 rows.
- dangerous_points: one key per place over the years (862 places) and the mark of the lists for cyclists. safety_measures: the measures in English, and the place for 320 of them.
- works_sites: days on which at least one period runs, and road and direction where all periods agree.

Last round of this version
- works and works_sites: period_doubtful names the reason why a period cannot be used as it stands (3,728 Belgian and 24 Dutch works, 289 sites): end before start, a placeholder of the source such as the year 2099, or a period of more than ten years. The dates are not changed.
- works, Netherlands: the field action is in plain English (maintenance in place of maintenanceWork).

### Road segments of Flanders

Corrected
- The copy of the road register (Wegenregister) lacked 24 municipalities, among them Beringen, Lier, Ronse and Herent. Their roads were read from the API of the register, 25,289 segments with a speed limit and 10,695 for which AWV gives none. separate_carriageways is filled in 23,634 more rows and speed_plausible in 25,286; 335 more limits are marked as not plausible (1,745 in all).
- bridges of these municipalities: 192 of 235 outlines have the streets at the bridge and 209 the class of the road, before 2. These are now a bridge at a road, before "bridge (kind not given)".
- clusters/roads_BE: the main speed limit of the N275 is 50 km/h, before 120. The limit of the motorway had run into it.

New
- 82,807 roads for motor vehicles for which AWV gives no limit under their number (source_id wegenregister), 49,566 of them with a private manager; 1,739 have the limit of their older number. A total of the length or number of segments of Flanders is therefore higher than in version 1.7.0; take source_id awv_speed for the same network as before.
- length_m: the length of the register for 4,462 segments whose line in the register differs by more than 1 m from the layer of AWV.
- replaced_by: for 3,414 segments of the speed layer that have ended in the register, the segment that holds the road today.
- Lanes (81,447 segments) and width (79,439) of the main roads of Flanders, from the Wegenregister. One lane often means a carriageway without marked lanes, see LIMITS.md.
- street (471,715 segments), manager (607,765), road_type (608,750), functional_class (589,008), access (608,777) and nodes (608,517); one-way traffic in the 24 municipalities (30,097).

### Crashes and traffic

Corrected
- count_sites, Belgium: 304 permanent loops of AWV did not stand at the kilometre in their name, 208 of them by more than 100 m. They have the place of the reference point of their kilometre now.
- counts, Germany: 1,141 yearly values of heavy vehicles of 370 counters of BASt hold cars with a trailer, because the counter cannot tell them apart. The field quantity names this now.
- counts, Netherlands: 65 yearly volumes on 18 main carriageways of INWEVA were not observed and are more than 1.7 times below the other direction. They are marked as doubtful now, with their heavy vehicles (130 values).
- counts, Netherlands: nine values of INWEVA with more heavy vehicles than vehicles are marked as doubtful.
- counts, Belgium: the loop BE-A47030 is no longer marked as wrong for 2008, because the year 2007 shows the same volume.

New tables
- traffic_per_year: one row per counting place and year (210,917 rows, 32,410 places in the three countries), with the volume per day, the heavy vehicles and their definition, the directions, the method, the volume of both directions where it is known (92,323 rows) and what to look at before use.
- traffic_loads, Germany: 32,908 years of the permanent counters of BASt with lanes, volume per direction, buses, lorries, lorry combinations, axle passages, equivalent axles and the design hour.
- compiled/crashes_per_year.csv: injury crashes per country and year, with the states that are missing and totals for the same area in all years.
- compiled/series_breaks.csv: 29 known breaks in the series, with their size and how to compare.

New in crashes
- injury_crash, one filter for the three countries. lorry, van and other_road_user in place of the joined class goods_vehicle, which holds vans in two countries only. lorry is given for 3,262,223 crashes.
- surface_state (dry, wet, ice or snow) with one meaning in the three countries, for 3,290,346 crashes.
- road_layout for 805,174 Dutch crashes: straight, bend, roundabout, junction with three or four arms, slip road.
- Road number for 46,959 crashes in Wallonia, and the kilometre on the road for 130,121 Belgian and 366,434 Dutch crashes.

New in the counts
- Ramps, link roads, roundabouts and other parts of the Dutch national roads, 2012 to 2025: 7,268 sections with 60,528 yearly volumes. The field road_part names the part for all 14,320 sections.
- Volume per hour of the day for 8,677 sections of the Dutch national roads in 2025, all days and working days.
- Permanent loops of AWV: the year 2007 (946 yearly means) and 98 more loops with a place.
- opposite_site_id: the counting place of the other direction for 4,130 places.
- Bicycles and mopeds on 42 sections in Zeeland, 2020 to 2022 (256 values), and heavy vehicles at 80 points in Zeeland for the same years (234 values).
- Overijssel: all vehicles on working days (1,186 values). Utrecht: mean of all days (760 values).
- value_plausible for BASt, Flevoland, Overijssel and Zeeland: 23 yearly volumes are marked as doubtful.
- section_volumes: level_year names the year whose counts the volumes agree with. noncommercial, Wallonia: comparable_with tells which values can be compared.

Not changed
- All keys and rows of version 1.7.0 in crashes, count_sites, counts, counts_hourly, section_volumes and the files of Wallonia are kept; the crashes also keep their order. The 1,141 German values above have another name in the field quantity, which is a part of the key. Apart from the points above, only the region of two moved loops with their counts, and first_year and values of places with more counts, differ. New rows stand beside the old ones.

### Streets

- New table street_counts (BE 1,598, NL 214, DE 288 places): cars, heavy vehicles, two-wheelers and pedestrians from 7:00 to 19:00 on a working day, a day of the weekend and the mean day, and the V85 of the cars at 1,950 places. Source: Telraam LDES (CC0), 19 days from April to September 2026. The table joins to road_segments in Flanders, Brussels and the Netherlands.

### Roads and signs

Corrected
- road_features, Flanders: from_km and to_km of the safety barriers now hold the distance from the kilometre post. Up to version 1.7.0 they held the post alone and were wrong in 23,477 of 23,579 barriers (21,783 by 10 m or more) and in 7 section controls. The medians have both fields now (9,572 rows, empty before).
- clusters/roads_NL, label: the number on the signs (A2, N35, A7, N7) in place of the code national 002. 583 of 584 rows change.

New tables
- crash_segments (Belgium 247,727 rows, Netherlands 944,152): the road segment and the junction of a crash, with the rule and a field certain.
- count_site_segments: the road segments of a counting place. 8,551 sections of INWEVA 2025 have their segments from the list of the source, 901 of the Verkeerscentrum from the band that it draws.
- road_stretches (Netherlands, 28,442 rows): lanes, speed limit by day and night and surface of the state roads per stretch.
- traffic_signs (Netherlands, 1,002,674 rows): priority, speed, crossing, warning, cycle path, built-up area and roundabout.

New fields
- road_segments, Netherlands: carriageway_kind (all rows), one_way and travel_direction (1,611,560), node_from and node_to (1,636,685), max_speed_record_date (1,295,560, the date of the record and not of the limit), from_km, to_km and km_direction (57,726), road_on_signs (63,177), ramp_letter (18,589).
- road_segments, Wallonia: from_km, to_km and km_direction (6,525). Brussels: node_from and node_to (25,304), speed_code_source (21,949).
- road_features, Flanders: surveyed (33,150).
- regions.csv and region_groups.csv: rows of nine more tables.

Left out, and why
- The text on plates under the signs: it holds telephone numbers.
- Speed limits of Brussels from code 1: OpenStreetMap agrees with 30 km/h, but the source files do not explain the code.
- Counting places on interchanges and ramps of the Verkeerscentrum: the drawn shapes do not tell which ramp is meant.

Last round of this version
- transport_routes: road number for 54,088 Flemish rows (the source gives none; joined through the segment), the line of each route (all but 9 rows without length), the rule on mass, and the limits of a segment read from the remark of the source: width (743 rows), height (18), mass (12) and axle load (72). segment_condition tells in English how to drive (36 rows). The placeholder BE-F0 (408 rows) is an empty cell now.
- New table section_volume_segments (Belgium, 49,266 rows): the road segments along the 8,910 sections of section_volumes that have one. 78% of the crashes on a numbered segment of Flanders get the volume of their road.
- road_segments, Netherlands: the date of the record with the speed limit is called max_speed_record_date, because it is not the day on which the limit began.
- links: crash_years, the number of years that the crash fields add up (6 to 9 in Germany, by state).

### Finding and taking out data

- New field road_label in every table with a road (not in clusters/works_sites), in bridges and in the clusters of bridges and roads: one spelling of the road number. The sources write the A2 of the Netherlands as 002, A2, state road 2 and national 002, and the N80 of Belgium as N0800, N0800001 and N080. A search in one spelling found only a part of the tables.
- New field municipality for the records of Flanders in 17 tables that did not name it, for example 612,782 road segments, 14,067 limit signs, 60,091 sections of cycle paths and 5,011 counting places. It is joined by place with the outlines of the GRB. In a test on crashes the place gave the municipality of the police record for 98.7% of 181,980 crashes.
- extract.py: --road accepts every spelling and searches all tables with a road number, also bridges. Signs and routes are found through the segments of the road. New options: --municipality, --name (code of a bridge by a word of its name), --year, and --country together with every place. A number that is a road in several countries is answered with a question, where the roads were mixed before. Each table without a result is named with the reason. The search by road needs 0.6 GB of memory in place of 2.3 GB.
- extract.py writes about.txt with the version, the request and the rows per table. sources.csv no longer lists the borders of Eurostat, which are not in an extract. New in an extract: bridge_clusters, one row per bridge with the best value of every source, and for one bridge the rows of structures that name it.
- download.py stops at a wrong table name, lists the tables (--list), fetches one version (--tag), and fetches the small files that extract.py needs.
- The skill has the same search by road and the options --municipality and --year, and a command name.

Last round of this version
- datapackage.json follows the Data Package standard, version 2. Each field has its type, meaning, unit, the share of filled cells, the type in the Parquet file and its constraints: required, unique, the list of values of a class (up to 60 values), logical limits, and the form of dates. Each file has its key, and the relations between the tables are given where every value has its row. Relations with gaps stand apart (relationsNotComplete) with the number of rows. The CSV files regions, region_groups, CATALOGUE, code_lists and FIELD_QUALITY are described too.
- New file code_lists.csv: the values of all fields with a fixed list of values, with their meaning and the number of rows per country.
- DATA_DICTIONARY.md: a column with the unit, and the key of each table.
- New test tests/test_schema.py: compares each table with datapackage.json.
- New folder ready/: the bridges of each country as an Excel file, and two GeoPackages (points and outlines), for people without a program.
- extract.py: --road together with a region, municipality, circle or rectangle; European road numbers of Belgium (E313); Excel files (--format xlsx); CSV with a mark for UTF-8; GeoPackage with a layer per kind of geometry, outlines of bridges and repaired areas; bridge_members and bridge_segments; empty columns left out and named; a fixed order of the columns in lists of bridges; fields.csv with meaning, unit, origin, reliability and known errors; attribution.txt with the text to name the sources; a sentence on the structures of the condition lists without a link to a bridge.
- The CSV files of extract.py start with a mark for UTF-8, and columns that are empty in the result are left out. A script that reads them by fixed columns needs the option --all-columns.
- examples/: the scripts read the files of the clone when they are there and take a region, road or year. New: 6_crash_segment_limit_volume.py and read_in_R.R.
- compiled/README.md describes each file and its columns.
- Map page: the shares of crashes on the links of a bridge are 6.8%, 6.9% and 12.2% (5%, 6% and 10% were those of an older version).

### Rebuild

- New: REPRODUCE.md, requirements-lock.txt, source_checksums.csv (every source file with size, SHA-256 value, source and address), tests/test_rebuild.py, tests/compare_build.py and examples/ with six short scripts and their output, and one for R.
- Version 1.8.0 was built from the source files in an empty folder, and every value of every table is equal to the published one. Version 1.7.0 was built again in a new environment: all 52 files have the same rows; 50 have equal values, two of them in another order of rows, and two differ in a last digit.
- Two errors of the build are corrected. They did not touch the published files. The kilometre posts have a step of their own before the counts that need them (add_reference_points.py), and add_ramps.py no longer loses the fields note and same_counter_as when the table does not have them yet.
- The build no longer writes into the folder of the source files. Files between two steps go into build/, which is not published.
- The outlines of the regions (geo/regions_nuts3.geojson) are taken out of the repository, because Eurostat does not permit their passing on. REPRODUCE.md says where to fetch them.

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
