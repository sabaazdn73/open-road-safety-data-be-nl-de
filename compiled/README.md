# Compiled files

Small files that were read from documents one by one, or that sum up the large tables. Text files are CSV (comma, decimal point, UTF-8). An empty cell means that there is no value.

| File | What it is | Made by | Use it for |
|---|---|---|---|
| [tables_overview.csv](tables_overview.csv) | All tables per country with rows, first and last year | code/overview.py | To see what there is and for which years |
| [crashes_per_year.csv](crashes_per_year.csv) | Crashes per country, year and severity, with what is missing | code/crash_totals.py | Series over the years, and totals over the same area in all years |
| [official_totals.csv](official_totals.csv) | The crashes beside the totals that the statistical offices publish. For the Netherlands: the persons killed that the police registered, as the holder of the source publishes them, because this dataset holds crashes and not persons killed | code/official_totals.py | To judge how complete the crash tables are |
| [data_quality.csv](data_quality.csv) | The measured quality per element, table and country, behind DATA_QUALITY.md | code/quality_report.py | To judge a table before it is used |
| [data_level.csv](data_level.csv) | How complete and how right each kind of data is, with the level that follows, behind [guide/data-level.md](../guide/data-level.md) | code/data_level.py | To see at a glance what a kind of data can be used for |
| [attribute_dates.csv](attribute_dates.csv) | The date to which each field of road_segments, road_sections, road_section_years and road_junctions holds, per country | code/dates_coverage.py | To see whether two fields of a road are of the same time |
| [coverage.csv](coverage.csv) | How full the main variables of crashes, traffic and roads are, per region and year | code/dates_coverage.py | To choose regions and years before an analysis |
| [series_breaks.csv](series_breaks.csv) | Places where a source, a method or a class changes inside a series | written one by one, each size counted from the tables | To read before a comparison of years |
| [modelled_traffic_against_counts.csv](modelled_traffic_against_counts.csv) | Modelled traffic of the table links against the counts, per class of road | code/modelled_against_counts.py | To judge the modelled volumes |
| [default_points_statbel.csv](default_points_statbel.csv) | Points in the Belgian crash file that stand for a whole municipality | code/crashes.py | To leave out crashes without a true place |
| [bridge_condition_flanders.csv](bridge_condition_flanders.csv) | Condition of the structures of the Flemish road administration, from annexes to answers in the Flemish Parliament | code/read_condition_lists.py, compared with the PDF pages | Source of the table bridge_condition. Use that table: it is in English and linked to the bridges |
| [bridge_closures_flanders.csv](bridge_closures_flanders.csv) | Dated closures and restrictions of 15 bridges, read from the pages of the owners | one by one | Source of the table bridge_closures |
| [pavement_works_limburg.csv](pavement_works_limburg.csv) | Pavement works in the province of Limburg (Belgium), with a class read from the description | by rules, the rest read one by one | Source of the table pavement_works. Use that table: it has the fields of the other tables too |
| [bridge_codes_1.4.0.parquet](bridge_codes_1.4.0.parquet), [bridge_codes_1.5.0.parquet](bridge_codes_1.5.0.parquet) | The bridge code of each record in version 1.4.0, and the codes that were new in version 1.5.0 | versions 1.4.0 and 1.5.0 | The build reads them, so that a bridge keeps its code. For the translation of old codes use clusters/bridge_codes_1.4_to_1.5.csv |

## Columns

**tables_overview.csv**: theme; table; country; rows; first_year and last_year of the records; time (what the year means); one_row_is; file.

**data_quality.csv**: element (of ISO 19157); measure; table; country; count (rows or cells with this result); of (rows or cells tested); percent; note.

**data_level.csv**: data (kind of data); side (complete or right); area; agree (records that are there, or that agree); of (records tested); percent; interval_low and interval_high (95% interval, Wilson); highest_year_percent (where the row holds the lowest year of a series); level (high from 95%, medium from 80%, low below); level_certain (no where the interval reaches into another level); measure; calculated_from.

**attribute_dates.csv**: table; country; area (part of the country, empty for the whole of it); field; from_date and to_date (the day or the period to which the values hold); kind_of_date (reference date given by the source, day on which the service was read, year of the row, sum over the years, date in the field itself, made from other fields, or not stated by the source); source.

**coverage.csv**: table; variable; country; nuts3 (region, empty where the record has none); year (empty for the table of roads, which holds one state); unit (what is counted); known (how many of them have the variable); of (how many there are); percent.

**crashes_per_year.csv**, one row per country and year

| Column | Meaning |
|---|---|
| injury_crashes | Crashes with an injured or killed person |
| fatal, serious, slight | Crashes by the most severe injury. The Netherlands does not split the injuries |
| damage_only | Netherlands: crashes without an injury |
| injury_crashes_with_place | Injury crashes with a place of their own, without those that are placed on a municipality |
| injury_crashes_users_unknown | Injury crashes for which the source gives the type of no road user |
| states_missing | Germany: states that are not in the source for this year |
| injury_crashes_same_area, fatal_same_area | The same numbers for the area that is there in all years: in Germany the 12 states that are in the source from 2017 on. Use these for a series |

**official_totals.csv**, one row per country, year and quantity: official_value; holder and address of the official figure; value_compared (the figure that stands against it); what_is_compared; percent (value_compared as a percentage of official_value); note.

**series_breaks.csv**, one row per break

| Column | Meaning |
|---|---|
| table, country, field | Where the break is. (rows) stands for the number of rows |
| value_or_part | The value, source or area that changes |
| years | Years with the other state |
| what_changes, size | What happens and how large it is |
| how_to_compare | How to compare the years all the same |

**modelled_traffic_against_counts.csv**, one row per country and class of road (road_class, the class of OpenStreetMap). The ratio is the modelled volume of the link divided by the counted volume of one direction.

| Column | Meaning |
|---|---|
| places, places_with_heavy | Counting places in the comparison, and those with a count of heavy vehicles |
| median_ratio, lower_quartile, upper_quartile | Ratio for all vehicles. 1 means that the model agrees with the count |
| share_outside_factor_2 | Share of the places (0 to 1) where the model is more than twice or less than half of the count |
| median_ratio_heavy | Ratio for heavy vehicles |
| heavy_share_model, heavy_share_counts | Median share of the heavy vehicles (0 to 1) in the model and in the counts |
| count_sources | Sources of the counts, keys of CATALOGUE.csv |

**default_points_statbel.csv**, one row per point

| Column | Meaning |
|---|---|
| municipality_code, municipality | Municipality (NIS code). The code is text |
| x_lambert72, y_lambert72, lon, lat | The point in Lambert 72 (EPSG:31370) and in WGS 84 |
| crashes, crashes_2022, crashes_2025, crashes_other_years | Crashes on the point |
| recorded_road_classes | Number of road classes among these crashes. More than one class on one point shows that it is no true place |
| share_at_junction | Share of these crashes at a junction (0 to 1) |
| distance_to_road_link_m | Distance to the nearest road link in metres |
| rule | Years in which the source uses the point: 2022, 2025 or both |

**bridge_condition_flanders.csv**, one row per structure, in the words of the lists (Dutch)

| Column | Meaning |
|---|---|
| vnr | Row number in the list of 2020, the key |
| province, municipality, name, managers | As in the list |
| structure_number, old_number | Number of the structure, and the old number |
| road_above, road_below | Road over and road under the structure, as in the list (N080, A010) |
| class_2020, previous_inspection, latest_inspection | Class of the last main inspection in the list of April 2020 (1 good, 2 acceptable, 3 moderate, 4 very poor), and the dates of the last two inspections |
| priority_2020 | Priority in the list of 2020 |
| class_2022, inspection_2022, next_inspection_2022 | West Flanders, list of 2022: class (1 good to 5 very poor), date, and date of the next inspection |
| action_2025, target_date_2025, on_list_since_2025, cost_2025_eur | List of priority structures of 31 December 2025: action, target date, day on which the structure came on the list, cost in euro |
| class_2026, action_2026, timing_2026, description_2026, info_2026, measures_2026 | List of April 2026: class (4 poor, 5 very poor), planned works, time (ntb: to be decided), description, remarks, and measures for the traffic |

**bridge_closures_flanders.csv**, one row per bridge and closure: id (key); name; place; crosses; owner; type (closure, restriction, announced or unknown); start and end; date_note; dates_complete; reason; condition; detour_route; grb_oidn (number of the outline in the reference map GRB); lon and lat; note; sources (the pages); next_closure (a closure that is announced).

**pavement_works_limburg.csv**, one row per period of works on a road: the columns are those of the table pavement_works, see DATA_DICTIONARY.md. gipod_id can hold several numbers, separated by a semicolon.

**bridge_codes_1.4.0.parquet, bridge_codes_1.5.0.parquet**: record_id (bridge_id of the table bridges); cluster_id (code of the bridge in that version).

The terms of the sources are in DATA_LICENCES.md. The lists that are made here are under CC BY 4.0.
