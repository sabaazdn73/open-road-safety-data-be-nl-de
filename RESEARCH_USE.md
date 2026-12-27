# Use in research

Which kinds of scientific questions the tables can support, what has to be settled first, and what the data cannot show. The dataset holds records and joins. The data files hold no crash model, no ranking of places and no result, so every question below is open. One of them, on crashes and traffic volume, has a first study in [analysis/volume_and_crashes](analysis/volume_and_crashes).

Contents: [Questions](#questions-the-tables-can-support), [Comparison of the countries](#what-can-be-compared-between-the-countries), [Before a model is fitted](#before-a-model-is-fitted), [Not possible](#not-possible-with-these-data), [Reliability of a field](#reliability-of-a-field)

## Questions the tables can support

| Subject | Example of a question | Tables and join | Area and years | Settle first |
|---|---|---|---|---|
| Crash frequency and exposure | How does the number of injury crashes on a road section change with traffic volume, speed limit, lanes and width? | road_section_years and road_sections, which join the volume and the crashes per section and year; for other cuts crashes, crash_segments, road_segments, count_site_segments, traffic_per_year, section_volume_segments | NL state and provincial roads 2016 to 2025; DE motorways and federal roads with a permanent counter 2017 to 2025; BE motorways 2017 to 2025 by year; Flemish regional roads practically without a volume of the same year (0.3% of the crashes on N roads), but with one level of 2019 through section_volume_segments for 74% of the crashes that lie on a numbered segment. Width: NL and the main roads of Flanders. Class: NL (road_class) and Flanders (road_type, functional_class). Lanes: NL, Brussels and the main roads of Flanders | Same period for crashes and volumes, both directions or one, share of crashes without a place |
| Junctions | How many crashes do junctions have by number of legs, roundabout, speed limit and manager of the roads? | road_junctions; crash_segments by junction_group for single crashes | Flanders and Brussels 2017 to 2025, NL 2016 to 2025; junctions without a crash included | No volumes of the legs and no traffic lights; the Belgian junctions are made by a rule |
| Severity | Which recorded conditions go together with fatal instead of other injury crashes? | crashes | BE and DE with three classes (fatal, serious, slight), NL fatal or injury only | Classes below fatal are not the same in the countries |
| Vulnerable road users | Where and under which speed limits do crashes with cyclists occur, and which layout do the cycle paths have there? | crashes, road_segments, cycle_paths, cycle_path_condition, street_counts | Flanders; cycle paths along regional roads | No volume of cyclists along most roads |
| Speed | How far is the measured V85 from the speed limit, and in streets of different width and class? | street_counts, road_segments | BE and NL, April to September 2026; width at 199 places in NL and 197 in BE (main roads), class at 206 in NL and 1,098 in BE | Speeds are estimates of a sensor behind a window, places chosen by volunteers |
| Heavy vehicles | How are heavy vehicles, axle passages and mass limits distributed over bridges and roads? | traffic_loads, traffic_per_year, limit_signs, transport_routes, clusters/bridges | axle passages DE 2003 to 2025 | Heavy vehicle is defined in a different way by each source |
| Bridge stock | How do condition marks change with age, material, number of spans and traffic in a stock of bridges? | clusters/bridges, bridges, traffic_loads | DE federal roads; classes of Flanders 2020, 2022 (West Flanders) and 2026 | One state per bridge and no series; scales differ |
| Pavement | How old are the surface layers, by type of layer, traffic and structure? | pavement_surface, count_site_segments, traffic_per_year | NL state roads with date of laying; provincial roads of Zuid-Holland and Utrecht | The date is that of the layer and not of the construction below |
| Works on the network | How are periods of works spread over numbered roads (letter of road_label), seasons, days and hours? | works, works_sites, pavement_works | Flanders 2009 to 2026 (AWV), 2021 to 2026 (GIPOD) | the use of the registers grew, so more periods are no proof of more works |
| Transfer between countries | Does a relation that was found in one country hold in another one? | the same fields in the three countries | see the next table | Differences of definition, coverage and years |
| Quality of open data | How well do registers of different holders agree on the same bridge, road or count? | clusters, bridge_members, traffic_per_year (opposite sites), compiled/ | all | The joins are made by rules, see [STRUCTURE.md](STRUCTURE.md#clusters) |

## What can be compared between the countries

| Quantity | BE | NL | DE | Same meaning in the three |
|---|---|---|---|---|
| Injury crashes per year (field injury_crash) | 2017 to 2025 | 2016 to 2025 | 12 states from 2017, all 16 from 2020 | same class (a registered crash with an injured or killed person), not the same degree of registration. Do not compare levels between countries. A change inside a country can also come from the registration: compiled/series_breaks.csv |
| Fatal crashes | yes | yes | yes | yes as a class. The files do not state the number of days after the crash that counts |
| Serious and slight injury | yes | not published | yes | no |
| Pedestrian, bicycle, motorcycle or moped, car | first two users of a crash | yes; cyclists too low in 2016 | yes | yes, over the crashes whose users are known (road_users_known) |
| Goods vehicle | lorries and vans | lorries and vans | lorries only | no. Use the field lorry |
| Light condition | yes | yes | yes | yes |
| Weather | yes | yes; rain too low in 2021 and 2022 | not in the source | no. Use surface_state |
| Traffic volume | loops 2007 to 2016, main roads 2013 to 2026 | 2010 to 2025 | 2003 to 2025, census 2021 in one state | after the choice of directions and kind of day, see traffic_per_year |
| Heavy vehicles | defined by the source, see heavy_definition | defined by the source, see heavy_definition | defined by the type of the counter, see heavy_definition | no |
| Speed limit | Flanders derived from signs, Brussels by its register, none for Wallonia | road register | only on the links of the traffic model, from OpenStreetMap, 62% filled | meaning yes, method no |
| Condition of a bridge | classes of 2020, 2022 and 2026 | not published per bridge | mark 1.0 to 4.0 | no |
| Number of bridges | all outlines of the reference map in Flanders | structures of state roads and over waterways | federal roads | no |
| Works | registers of 2009 to 2026 | state of one day | not in this dataset | no |

The breaks inside a series are listed with their size in compiled/series_breaks.csv, the totals per year are in compiled/crashes_per_year.csv, and the share of the official totals that the tables hold in compiled/official_totals.csv.

## Before a model is fitted

These points follow from the way the files are made.

1. Unit of observation. Choose one table that defines the units (road_sections, road_junctions, road_segments, clusters/bridges, works_sites) and join the others to it. With road_segments of Flanders, leave out the rows with replaced_by after the joins by segment_id and before you count segments or add lengths. A crash can lie near more than one bridge or work, so the sum over units can be larger than the number of crashes.
2. Units without crashes. The crash table holds only crashes. Take the list of units from the network or the bridge table, so that units with zero crashes stay in the data. road_section_years and road_junctions hold them already.
3. Years. Use only the years in which each table covers the area: crashes of 2016 to 2025, loops of regional roads in Flanders of 2007 to 2016, works of GIPOD from 2021. The coverage of each table is in CATALOGUE.csv.
4. Location. The share of crashes with a place of their own changes with the year in Belgium. In the Netherlands a certain road segment is known for 45% of the injury crashes of 2016 that are not placed on a junction, for 76% of those of 2024 and for 58% of those of 2025 (crash_segments), because more crashes of 2025 are placed only on a street. In Belgium one segment is certain for a part of the located crashes only, and that part is not random ([LIMITS.md](LIMITS.md#crashes)). A series of located crashes is not a series of crashes. Read coverage before a trend is computed. Use certain = yes for crashes away from junctions (junction = no), count junction crashes per junction_id, and report the share that is left per speed limit and road class.
   Dutch crashes at junctions are missing in counts per road and per segment ([LIMITS.md](LIMITS.md#crashes)). Use junction_id for them.
5. Directions. A volume belongs to one direction or to both (field directions). Mixing them is an error of a factor of two.
6. Kind of volume. Counted, derived and modelled volumes stand in different tables or have the field method. Do not use modelled traffic (links) to test another model of traffic.
7. Speed limit. Where the limit of a segment differs by direction or changes along the segment, max_speed_lowest and max_speed_highest give both ends.
8. Dates. The register gives the network of 2026. A limit, a width or a barrier of 2026 is not proof of the state in the year of a crash.
9. Periods of works are reserved time. Look at the field phase, the status and the length of the period before days are counted.
10. Dependence. Records of one road, one bridge or one contract are not independent of each other. The keys road_label, cluster_id (bridges) and site_key (works) show which records belong together.
11. Marks of doubt. For normal traffic leave out the values marked no or doubtful (value_plausible, speed_plausible, position_doubtful) and report how many leave the set. For a study of works do not filter the volumes first: a closed road has a very low volume and gets such a mark. Compare each marked volume with the works, and report the result with and without them.

## Not possible with these data

- The number of all crashes that happened. The tables hold the crashes that were registered.
- A cause of a crash. The files hold no reconstruction, no driver data and no exposure at the moment of the crash.
- A trend of the condition of bridges. One state per bridge is open; the lists of Flanders of 2020, 2022 and 2026 have different scales or hold only a part of the structures.
- The condition of pavement per section. The open sources give the type and, in the Netherlands, the date of the surface, not cracking, rutting, friction or bearing capacity.
- The load capacity of a bridge. Load index and limit signs exist for a part of the bridges. They do not replace a calculation.
- The day or month of a crash in the three countries together. The Netherlands gives only the year; Belgium and Germany the month and the day of the week, but no date.
- Traffic by day during works. Volumes are yearly means, and monthly means on the motorways of Flanders and, for 2025, on roads of Wallonia only.
- Exposure of cyclists and pedestrians on a whole network. Counts exist at the places of street_counts and on 42 road sections of Zeeland only.
- Works in Germany, and speed limits of Germany from a road register. They are not in this dataset.

## Reliability of a field

FIELD_QUALITY.csv has one row for each table, field and group of countries, apart from the key, country, nuts3, source_id, lon and lat: where the value comes from, how far it was tested, the result of the test, the known error and the part of the records that is filled. The four levels are:

| Level | Meaning |
|---|---|
| confirmed | compared with an independent second source or with another holder of the same quantity; the result is given |
| registered | recorded, measured or calculated by the holder of the source and equal to its file; no independent comparison was made |
| derived | follows from other data by a rule that is in the code |
| indicative | a model, a sensor of a volunteer, an estimate, or a value whose error for one record is large or unknown |

A level describes the evidence that was found. It is not a judgement on the holder of the source.
