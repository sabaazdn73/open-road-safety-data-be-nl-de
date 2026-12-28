[Back to the start page](../README.md)

# All tables

One Parquet file per table and country: `data/<table>/<country>.parquet`, and `clusters/<name>_<country>.parquet`. The numbers are rows. Years of works are those of 98% of the records.

<!-- tables: written by code/overview.py -->
| Subject | Table | One row is | Belgium | Netherlands | Germany | Years |
|---|---|---|---|---|---|---|
| Crashes | crashes | a registered crash. Belgium and Germany: injury crashes; Netherlands: damage only as well | 326,515 | 1,237,603 | 2,219,353 | BE 2017 to 2025, NL 2016 to 2025, DE 2017 to 2025 |
| Crashes | crashes, injury_crash = 1 | of these, injury crashes | 326,515 | 210,260 | 2,219,353 | the same |
| Crashes | crash_segments | a crash with its road segment and junction | 247,727 | 944,152 | none | crashes of 2017 to 2025 (BE), 2016 to 2025 (NL) |
| Crashes | road_section_years | a section of a main road and a year, with its volume and its crashes; years without a crash included | 68,049 | 47,200 | 20,961 | BE 2017 to 2025, NL 2016 to 2025, DE 2017 to 2025 |
| Crashes | road_junctions | a junction with its legs, roads, speed limits and crashes; junctions without a crash included | 239,517 | 474,446 | none | crashes of 2017 to 2025 (BE), 2016 to 2025 (NL) |
| Crashes | dangerous_points | a place in the official list of dangerous points of one year. The same place can return each year: place_key joins the years, and is empty for Brussels and a part of the lists for cyclists | 2,853 | none | none | 2018 to 2025 |
| Roads | road_segments | a road segment with speed limit, width, lanes, class and limits of mass and size | 645,288 | 1,676,590 | none | state of December 2026, some Dutch fields older (compiled/attribute_dates.csv) |
| Roads | road_sections | a section of a main road with one traffic volume: length and, where known, speed limit, lanes and width (Germany: speed limit only) | 7,561 | 4,720 | 2,329 | state of December 2026, some Dutch fields older (compiled/attribute_dates.csv) |
| Roads | road_section_segments | a road segment (Germany: a link) of such a section | 39,078 | 13,104 | 16,287 | state of December 2026 |
| Roads | road_stretches | a stretch of a state road with one number of lanes, speed limit or surface | none | 28,442 | none | state of December 2026 |
| Roads | traffic_signs | a traffic sign on priority, speed, crossing, warning and others | none | 1,002,674 | none | state of December 2026 |
| Roads | limit_signs | a sign that limits mass, axle load, height, width or length | 14,579 | 15,934 | none | state of December 2026 |
| Roads | transport_routes | a segment of a network for exceptional or long transport, with its limits | 111,043 | none | none | state of December 2026 |
| Roads | road_features | a barrier, median, junction, crossing, hard shoulder or other object | 45,100 | 18,913 | none | state of December 2026 |
| Roads | cycle_paths | a section of a cycle path along a regional road | 60,229 | none | none | state of December 2026 |
| Roads | cycle_path_condition | a section of a cycle path with a class of evenness or layout | 136,062 | none | none | 2015 to 2021 |
| Roads | reference_points | a kilometre post | 93,644 | none | none | state of December 2026 |
| Roads | clusters/roads | a numbered road with length, crashes, volume and bridges | 822 | 584 | 510 | state of December 2026 |
| Traffic | traffic_per_year | a counting place and a year with one volume per day; the first choice for traffic | 39,204 | 128,223 | 43,490 | BE 2007 to 2026, NL 2010 to 2025, DE 2003 to 2025 |
| Traffic | traffic_loads | a permanent counter and a year with classes of lorries and axle passages | none | none | 32,908 | 2003 to 2025 |
| Traffic | count_sites | a counting place | 5,502 | 16,029 | 13,340 | BE 2007 to 2026, NL 2010 to 2026, DE 2003 to 2026 |
| Traffic | counts | one count value: place, period, quantity | 777,441 | 252,736 | 86,646 | BE 2007 to 2026, NL 2010 to 2026, DE 2003 to 2026 |
| Traffic | counts_hourly | a mean volume per hour of the day | 35,084 | 17,354 | none | BE 2007 to 2016, NL 2025 |
| Traffic | street_counts | a street with volumes of cars, heavy vehicles, cyclists and pedestrians, and the V85 | 1,598 | 214 | 288 | 19 days, April to September 2026 |
| Traffic | section_volumes | a section of a main road with one yearly volume | 9,164 | none | none | level of 2019 |
| Traffic | section_volume_segments | a road segment along such a section | 49,266 | none | none | level of 2019 |
| Traffic | count_site_segments | a counting place and a road segment to which it belongs | 3,906 | 21,671 | none | state of December 2026 |
| Traffic | links | a road link with modelled traffic | 390,889 | 675,706 | 3,290,486 | published in 2026; the source states no reference year |
| Bridges | clusters/bridges | a bridge or other structure, with the best value of every source; the first choice for bridges | 5,738 | 7,151 | 41,509 | state of December 2026 |
| Bridges | clusters/bridge_members | a record of another table that belongs to a bridge | 124,736 | 203,039 | 243,330 | state of December 2026 |
| Bridges | clusters/bridge_segments | a road segment that meets the outline of a bridge | 11,728 | none | none | state of December 2026 |
| Bridges | bridge_outlines | the outline of a bridge | 5,495 | 5,612 | none | state of December 2026 |
| Bridges | bridges | a record of one source: a bridge or a part of it | 6,361 | 9,553 | 54,549 | state of December 2026 |
| Bridges | bridge_condition | a structure with its condition class in the lists of the Flemish administration | 2,825 | none | none | lists of 2020, 2022 and 2026 |
| Bridges | bridge_closures | a dated closure or restriction of a bridge, chosen cases | 15 | none | none | 2019 to 2026 |
| Bridges | structures | a structure in the list of a road authority | 191 | 8,522 | none | state of December 2026 |
| Works | works | a work or event with place, period and closure | 752,876 | 9,231 | none | BE 2014 to 2026, NL 2024 to 2027 |
| Works | clusters/works_sites | a site of works with a closure or narrowed lanes, all periods together | 603,498 | none | none | 2021 to 2026 |
| Works | detours | a detour line | 22,860 | 9,150 | none | state of December 2026 |
| Works | pavement_works | a period of pavement works in the province of Limburg, with a class | 839 | none | none | 2011 to 2029 |
| Works | safety_measures | a small safety measure of the road agency | 888 | none | none | state of December 2026 |
| Pavement | pavement_surface | a section with one type of surface, and in the Netherlands the date of laying | 23,236 | 189,210 | none | BE archive of 2019, NL December 2026 |
<!-- end of the tables -->

The same list with first and last year per country is in [compiled/tables_overview.csv](../compiled/tables_overview.csv). Volumes on the regional roads of Wallonia are in [noncommercial/](../noncommercial/README.md).

Every field with its meaning and unit: [DATA_DICTIONARY.md](../DATA_DICTIONARY.md). Keys and joins: [AGENTS.md](../AGENTS.md). Clusters, regions and road numbers: [STRUCTURE.md](../STRUCTURE.md).
