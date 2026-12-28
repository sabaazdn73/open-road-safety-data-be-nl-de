# Quality of the data

What was measured on the files of version 2.0.2. The order is that of the elements of quality of ISO 19157, the standard for the quality of geographic data. This is a report of the maintainer and not a certificate of a third party. The results are written by code/quality_report.py; one row per measure, table and country is in [compiled/data_quality.csv](compiled/data_quality.csv). What a user has to know before a figure is used is in [LIMITS.md](LIMITS.md), and the same per field in [FIELD_QUALITY.csv](FIELD_QUALITY.csv).

## Result in short

| Element | Measure | Result |
|---|---|---|
| Completeness, commission | rows whose key occurs more than once in its file | 0 of 18,163,161 |
| Completeness, omission | injury crashes against the official totals | Belgium 100.0% (2017 to 2025), Germany 88.5% to 92.4% (2020 to 2025) |
| Logical consistency, concept | tables with the same fields in the same order in each country | 25 of 25 |
| Logical consistency, domain | filled cells outside their list of values, limits or form, in the fields that have such a rule | 0 of 265,168,581 |
| Logical consistency, format | blank text, spaces at the ends, control characters, letters that the source lost | 85 of 364,006,018 |
| Logical consistency, relations | references between tables without a target, over all 217 relations | 41,672 of 34,909,733, all in the 9 relations of the table below |
| Logical consistency, topology | places outside the rectangle around the country | 0 of 14,716,700 |
| Positional accuracy | distances between two files | see the table below |
| Thematic accuracy | the same quantity in two files | see the table below |
| Temporal quality | works with a period that cannot be right or used | 3,752 of 762,107, marked |

The rules behind the domain and the relations are those of [datapackage.json](datapackage.json), which describes each file after the Data Package standard, version 2. The limits and forms are logical ones and were set apart from the data. The lists of values were taken from the files, so this test shows that each value is known and has a meaning in [code_lists.csv](code_lists.csv), and not that it is right for its record. `python tests/test_schema.py` repeats the tests of types, rules, keys and relations on your copy. datapackage.json names a relation as a foreign key where every filled cell has its row, and the others in relationsNotComplete with the number of rows that have none.

### Relations with gaps

Each of these rows is usable without the relation.

| Table | Country | Field | Refers to | Rows without a target | Of |
|---|---|---|---|---|---|
| bridge_closures | BE | bridge_record | bridges_be | 1 | 15 |
| bridge_closures | BE | bridge_cluster | clusters_bridges_be | 1 | 15 |
| street_counts | BE | site_id | count_sites_be | 41 | 1,598 |
| street_counts | NL | site_id | count_sites_nl | 5 | 214 |
| street_counts | DE | site_id | count_sites_de | 6 | 288 |
| crash_segments | BE | junction_group | road_junctions_be | 147 | 74,183 |
| crash_segments | NL | junction_group | road_junctions_nl | 30,948 | 268,986 |
| transport_routes | BE | segment_id | road_segments_be | 8,214 | 67,974 |
| clusters/bridge_segments | BE | segment_id | road_segments_be | 2,309 | 11,728 |

- transport_routes: the source names segments of another state of the road register. The records keep their line, network and limits.
- clusters/bridge_segments: paths, unpaved roads and tramways that meet a bridge. road_segments holds roads for motor vehicles only (field in_road_segments).
- street_counts: sensors that did not count on 13 October 2026, the day of the table counts.
- bridge_closures: one closure names two bridges in one cell, separated by a semicolon; both exist.

## Completeness

### Against the official totals

Official totals were compared for crashes only. The figures were read on 26 December 2026 on the pages that [compiled/official_totals.csv](compiled/official_totals.csv) names.
The Belgian total comes from Statbel, as the table does. 100% therefore shows that the copy is complete. It does not show how many crashes were never reported to the police.

| Year | Belgium, injury crashes | here | Germany, injury crashes | here | Netherlands, persons killed (CBS) | registered in BRON |
|---|---|---|---|---|---|---|
| 2017 | 38,025 | 100.0% | 302,656 | 64.5% | not read |  |
| 2018 | 38,453 | 100.0% | 308,721 | 68.6% | not read |  |
| 2019 | 37,719 | 100.0% | 300,143 | 89.4% | 661 | 88.7% |
| 2020 | 30,251 | 100.0% | 264,499 | 90.0% | 610 | 84.4% |
| 2021 | 34,660 | 100.0% | 258,987 | 92.2% | 582 | 87.5% |
| 2022 | 37,650 | 100.0% | 289,672 | 88.5% | 745 | 87.9% |
| 2023 | 36,858 | 100.0% | 291,890 | 92.2% | 684 | 88.9% |
| 2024 | 35,932 | 100.0% | 290,701 | 92.4% | 675 | 83.9% |
| 2025 | 36,968 | 100.0% | 297,364 | 91.8% | 759 | 80.6% |

Germany: the source, the Unfallatlas, holds only crashes with a place, and some states are missing before 2020. Netherlands: the police do not register every crash, least of all those without a motor vehicle, so the number of registered injury crashes is lower than the number that happened; no official total of injury crashes is published. The difference is a property of the sources and not of this dataset.

### Tables by country

Place: records with coordinates. Key: rows with a key that is not unique or is empty. Rules: cells that break a rule of the schema or of the text form. Relations: references without a target, over all relations of the table.

| Table | Country | Rows | With a place | Key | Rules | Relations |
|---|---|---|---|---|---|---|
| bridges | BE | 6,361 | 100.0% | 0 | 0 | 0 in 2 |
| bridges | NL | 9,553 | 100.0% | 0 | 0 | 0 in 2 |
| bridges | DE | 54,549 | 98.5% | 0 | 3 | 0 in 2 |
| works | BE | 752,876 | 100.0% | 0 | 64 | 0 in 4 |
| works | NL | 9,231 | 99.9% | 0 | 0 | 0 in 3 |
| crashes | BE | 326,515 | 88.8% | 0 | 0 | 0 in 2 |
| crashes | NL | 1,237,603 | 100.0% | 0 | 0 | 0 in 2 |
| crashes | DE | 2,219,353 | 100.0% | 0 | 0 | 0 in 2 |
| count_sites | BE | 5,502 | 100.0% | 0 | 0 | 0 in 4 |
| count_sites | NL | 16,029 | 100.0% | 0 | 0 | 0 in 4 |
| count_sites | DE | 13,340 | 100.0% | 0 | 0 | 0 in 3 |
| counts | BE | 777,441 | by join | 0 | 0 | 0 in 3 |
| counts | NL | 252,736 | by join | 0 | 0 | 0 in 3 |
| counts | DE | 86,646 | by join | 0 | 0 | 0 in 3 |
| counts_hourly | BE | 35,084 | by join | 0 | 0 | 0 in 2 |
| counts_hourly | NL | 17,354 | by join | 0 | 0 | 0 in 2 |
| limit_signs | BE | 14,579 | 100.0% | 0 | 0 | 0 in 3 |
| limit_signs | NL | 15,934 | 100.0% | 0 | 4 | 0 in 3 |
| dangerous_points | BE | 2,853 | 100.0% | 0 | 0 | 0 in 3 |
| safety_measures | BE | 888 | 100.0% | 0 | 0 | 0 in 3 |
| pavement_surface | BE | 23,236 | 100.0% | 0 | 0 | 0 in 4 |
| pavement_surface | NL | 189,210 | 100.0% | 0 | 0 | 0 in 4 |
| detours | BE | 22,860 | 100.0% | 0 | 0 | 0 in 3 |
| detours | NL | 9,150 | 100.0% | 0 | 0 | 0 in 3 |
| bridge_closures | BE | 15 | 100.0% | 0 | 0 | 2 in 4 |
| pavement_works | BE | 839 | 100.0% | 0 | 0 | 0 in 4 |
| links | BE | 390,889 | 100.0% | 0 | 0 | 0 in 1 |
| links | NL | 675,706 | 100.0% | 0 | 0 | 0 in 1 |
| links | DE | 3,290,486 | 100.0% | 0 | 0 | 0 in 1 |
| section_volumes | BE | 9,164 | 100.0% | 0 | 0 | 0 in 2 |
| bridge_condition | BE | 2,825 | 20.2% | 0 | 0 | 0 in 3 |
| street_counts | BE | 1,598 | 100.0% | 0 | 0 | 41 in 4 |
| street_counts | NL | 214 | 100.0% | 0 | 0 | 5 in 4 |
| street_counts | DE | 288 | 100.0% | 0 | 0 | 6 in 3 |
| traffic_per_year | BE | 39,204 | 100.0% | 0 | 0 | 0 in 5 |
| traffic_per_year | NL | 128,223 | 100.0% | 0 | 0 | 0 in 5 |
| traffic_per_year | DE | 43,490 | 100.0% | 0 | 0 | 0 in 4 |
| traffic_loads | DE | 32,908 | by join | 0 | 0 | 0 in 3 |
| crash_segments | BE | 247,727 | by join | 0 | 0 | 147 in 4 |
| crash_segments | NL | 944,152 | by join | 0 | 0 | 30,948 in 4 |
| count_site_segments | BE | 3,906 | by join | 0 | 0 | 0 in 3 |
| count_site_segments | NL | 21,671 | by join | 0 | 0 | 0 in 3 |
| road_stretches | NL | 28,442 | 100.0% | 0 | 0 | 0 in 3 |
| traffic_signs | NL | 1,002,674 | 100.0% | 0 | 0 | 0 in 3 |
| road_segments | BE | 645,288 | 100.0% | 0 | 0 | 0 in 2 |
| road_segments | NL | 1,676,590 | 100.0% | 0 | 0 | 0 in 2 |
| transport_routes | BE | 111,043 | 100.0% | 0 | 0 | 8,214 in 3 |
| cycle_paths | BE | 60,229 | 100.0% | 0 | 0 | 0 in 2 |
| cycle_path_condition | BE | 136,062 | 100.0% | 0 | 0 | 0 in 2 |
| road_features | BE | 45,100 | 100.0% | 0 | 0 | 0 in 2 |
| road_features | NL | 18,913 | 100.0% | 0 | 0 | 0 in 2 |
| structures | BE | 191 | 100.0% | 0 | 0 | 0 in 2 |
| structures | NL | 8,522 | 100.0% | 0 | 12 | 0 in 3 |
| reference_points | BE | 93,644 | 100.0% | 0 | 0 | 0 in 2 |
| bridge_outlines | BE | 5,495 | 100.0% | 0 | 0 | 0 in 4 |
| bridge_outlines | NL | 5,612 | 100.0% | 0 | 0 | 0 in 4 |
| road_junctions | BE | 239,517 | 100.0% | 0 | 0 | 0 in 2 |
| road_junctions | NL | 474,446 | 100.0% | 0 | 0 | 0 in 2 |
| road_section_segments | BE | 39,078 | by join | 0 | 0 | 0 in 3 |
| road_section_segments | NL | 13,104 | by join | 0 | 0 | 0 in 3 |
| road_section_segments | DE | 16,287 | by join | 0 | 0 | 0 in 3 |
| road_section_years | BE | 68,049 | by join | 0 | 0 | 0 in 2 |
| road_section_years | NL | 47,200 | by join | 0 | 0 | 0 in 2 |
| road_section_years | DE | 20,961 | by join | 0 | 0 | 0 in 2 |
| road_sections | BE | 7,561 | 100.0% | 0 | 0 | 0 in 3 |
| road_sections | NL | 4,720 | 100.0% | 0 | 0 | 0 in 4 |
| road_sections | DE | 2,329 | 100.0% | 0 | 0 | 0 in 3 |
| section_volume_segments | BE | 49,266 | by join | 0 | 0 | 0 in 3 |
| clusters/bridges | BE | 5,738 | 100.0% | 0 | 0 | 0 in 4 |
| clusters/bridges | NL | 7,151 | 100.0% | 0 | 0 | 0 in 4 |
| clusters/bridges | DE | 41,509 | 100.0% | 0 | 2 | 0 in 4 |
| clusters/bridge_members | BE | 124,736 | by join | 0 | 0 | 0 in 1 |
| clusters/bridge_members | NL | 203,039 | by join | 0 | 0 | 0 in 1 |
| clusters/bridge_members | DE | 243,330 | by join | 0 | 0 | 0 in 1 |
| clusters/works_sites | BE | 603,498 | 100.0% | 0 | 0 | 0 in 1 |
| clusters/roads | BE | 822 | by join | 0 | 0 | none |
| clusters/roads | NL | 584 | by join | 0 | 0 | none |
| clusters/roads | DE | 510 | by join | 0 | 0 | none |
| clusters/bridge_segments | BE | 11,728 | by join | 0 | 0 | 2,309 in 3 |
| noncommercial/wallonia_section_volumes | BE | 23,945 | 81.9% | 0 | 0 | 0 in 2 |
| noncommercial/wallonia_section_volumes_month_2025 | BE | 144,060 | by join | 0 | 0 | 0 in 1 |

By join: the table takes its place from another table (count_sites, crashes or the bridge). How full each field is stands in [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## Accuracy of the place

No survey was made. The table shows how far places lie from the objects of another file that they should lie on. It holds the error of both files and the width of the road.

| Records | Distance measured | Records measured | Median, m | 90%, m | 95%, m | Join up to |
|---|---|---|---|---|---|---|
| crashes, Belgium | place given by the source, often calculated from an address or a kilometre, to the nearest road of the traffic model | 269,541 | 0.4 | 2.5 | 4.3 | no limit |
| crashes, Germany | place given by the source to the nearest road of the traffic model | 2,109,137 | 0.8 | 2.8 | 4.1 | no limit |
| counting places, Belgium | place of the counter to its segment of the road register, nearest one; without the places whose segment the source itself names | 2,723 | 1.4 | 9.8 | 11.0 | 25 m |
| counting places, Netherlands | place of the counter to its segment of the road register, nearest one; without the places whose segment the source itself names | 6,084 | 0.5 | 5.6 | 10.9 | 25 m |
| volumes of main roads, Belgium | line of the section to the segment of the road register, rule on the line | 29,951 | 0.5 | 1.8 | 3.3 | 5 m |
| bridges, Belgium | record of another list of bridges to the bridge that it was joined to | 623 | 0.0 | 12.6 | 32.2 | 75 m |
| bridges, Netherlands | record of another list of bridges to the bridge that it was joined to | 230 | 0.0 | 0.5 | 2.1 | 75 m |

Netherlands, crashes: the source places a crash on an object of the road network and not on a coordinate. Its manual gives an accuracy of 200 m for roads with hectometre posts. The field location_level says what each point stands for.

## Accuracy of the values

| Quantity | Comparison | Pairs | Agreement | Note |
|---|---|---|---|---|
| speed limit, Netherlands | limit noted with a crash of 2025 and limit of its segment in the road register, equal | 62,207 | 87.4% | the limits of the register are of 1 December 2026, so a limit that was changed after the crash counts as different |
| speed limit, Netherlands | limit noted with a crash of 2018 and limit of its segment in the road register, equal | 43,299 | 50.8% | the limits of the register are of 1 December 2026, so a limit that was changed after the crash counts as different |
| traffic volume, Belgium | the same counter and year in two files of the road agency, within 5% | 38 | 97.4% |  |
| traffic volume, Belgium | volume of a place against its own year before, within 25% | 35,301 | 93.2% | a real change counts as a difference as well |
| traffic volume, Netherlands | volume of a place against its own year before, within 25% | 112,450 | 90.9% | a real change counts as a difference as well |
| traffic volume, Germany | volume of a place against its own year before, within 25% | 29,309 | 98.0% | a real change counts as a difference as well |

[FIELD_QUALITY.csv](FIELD_QUALITY.csv) gives the evidence per field. Its 1,295 rows have these levels: registered 675, derived 463, indicative 92, confirmed 65. The levels are explained in [RESEARCH_USE.md](RESEARCH_USE.md#reliability-of-a-field).

Values that look wrong are marked and not changed. Filter on these fields first:

| Table | Country | Field | Rows marked | Of |
|---|---|---|---|---|
| bridges | DE | position_doubtful | yes 39 | 54,549 |
| counts | BE | value_plausible | doubtful 2,111, no 49 | 777,441 |
| counts | NL | value_plausible | doubtful 1,685 | 252,736 |
| counts | DE | value_plausible | doubtful 32 | 86,646 |
| counts_hourly | BE | value_plausible | no 286, doubtful 264 | 35,084 |
| limit_signs | BE | value_plausible | no 36 | 14,579 |
| limit_signs | NL | value_plausible | no 49 | 15,934 |
| detours | NL | line_plausible | no 188 | 9,150 |
| street_counts | BE | value_plausible | doubtful 96 | 1,598 |
| street_counts | BE | speed_plausible | doubtful 68 | 1,598 |
| street_counts | NL | value_plausible | doubtful 18 | 214 |
| street_counts | NL | speed_plausible | doubtful 11 | 214 |
| street_counts | DE | value_plausible | doubtful 24 | 288 |
| street_counts | DE | speed_plausible | doubtful 15 | 288 |
| traffic_per_year | BE | value_plausible | doubtful 109, no 49 | 39,204 |
| traffic_per_year | BE | heavy_plausible | doubtful 63 | 39,204 |
| traffic_per_year | NL | value_plausible | doubtful 670 | 128,223 |
| traffic_per_year | NL | heavy_plausible | doubtful 1,001 | 128,223 |
| traffic_per_year | DE | value_plausible | doubtful 6 | 43,490 |
| traffic_per_year | DE | heavy_plausible | doubtful 6 | 43,490 |
| road_segments | BE | speed_plausible | no 1,745 | 645,288 |
| road_segments | BE | width_plausible | no 134 | 645,288 |
| road_segments | NL | speed_plausible | no 8 | 1,676,590 |
| road_segments | NL | width_plausible | no 1,547 | 1,676,590 |
| road_segments | NL | limits_plausible | no 18 | 1,676,590 |
| road_section_years | BE | value_plausible | doubtful 18 | 68,049 |
| road_section_years | BE | heavy_plausible | doubtful 18 | 68,049 |
| road_section_years | NL | value_plausible | doubtful 308 | 47,200 |
| road_section_years | NL | heavy_plausible | doubtful 317 | 47,200 |
| road_section_years | DE | value_plausible | doubtful 5 | 20,961 |
| road_section_years | DE | heavy_plausible | doubtful 5 | 20,961 |
| clusters/bridges | DE | position_doubtful | yes 35 | 41,509 |

## Time

- works, Belgium: 3,728 of 752,876 periods are marked in period_doubtful (end is a placeholder 3,347, longer than ten years 360, end before start 9, end after 2060 7, start outside 2000 to 2035 5)
- works, Netherlands: 24 of 9,231 periods are marked in period_doubtful (longer than ten years 17, end is a placeholder 4, end after 2060 2, start outside 2000 to 2035 1)
- First and last year of each table: [compiled/tables_overview.csv](compiled/tables_overview.csv). Breaks inside a series, with their size: [compiled/series_breaks.csv](compiled/series_breaks.csv).
- The registers of roads, bridges, signs and pavement are the state of the years 2025 and 2026, most of them of December 2026. They do not prove the state in the year of a crash.
- The fields of one road come from files of different dates: the width of the Dutch roads is of 1 December 2025, their lanes, guard rails and medians of 31 January 2026 and their nodes and direction of 26 August 2026. [compiled/attribute_dates.csv](compiled/attribute_dates.csv) gives the date of each field of road_segments, road_sections, road_section_years and road_junctions.
- How full the main variables are per region and year stands in [compiled/coverage.csv](compiled/coverage.csv).

## What was not measured

- The place of a crash, a sign or a bridge against a measurement in the field.
- The class of severity against hospital records. The holders do this in their own reports.
- Fields whose reliability is registered or derived without a second source; FIELD_QUALITY.csv says so in the column evidence.
- Regions that a source does not cover, see [LIMITS.md](LIMITS.md).
