[Back to the start page](../README.md)

# How good the data are

The table on the [start page](../README.md#how-good-the-data-are) gives a level to each kind of data. This page says how each level was found, for whom which part is useful, and what was not tested.

## The rule

Each kind of data is judged on two sides.

- **Complete**: the share of what should be there that is there. Where an official total or a second list exists, it is the measure. Elsewhere it is the share of the records in which the field is filled.
- **Right**: the share of the tested records that agree with a second source or with a known answer.

| Level | Share |
|---|---|
| High | 95% or more |
| Medium | 80% up to 95% |
| Low | below 80% |

- The totals of crashes and the yearly traffic volumes are shares per year. They get the level of their lowest year. The other measures take all records together.
- "Not certain" means that the 95% interval (Wilson) reaches into another level: the test is small, or the share lies close to a limit.
- The two sides start from the definitions of completeness and accuracy in the guide of the National Highway Traffic Safety Administration of the United States for the quality of traffic records [1, p. 16]. In that guide accuracy means that the data are free of error, and a comparison with other sources is one way to find errors. The tests on this page are such comparisons. The report in [DATA_QUALITY.md](../DATA_QUALITY.md) follows the elements of ISO 19157.
- The limits of 95% and 80% are a choice of this project. ISO 19157-1 sets no lowest acceptable level [2]. A use can need a stricter limit.

## For whom

| For | Useful | Look first at |
|---|---|---|
| Researchers | road_section_years: crashes and volumes per section and year, on Flemish motorways, on Dutch state and provincial roads and on German roads with a permanent counter | [series_breaks.csv](../compiled/series_breaks.csv), the years in which a definition changed, and [RESEARCH_USE.md](../RESEARCH_USE.md) |
| Road safety engineers | crashes and road_segments: where injury crashes were registered, with their circumstances and the road | the field certain in crash_segments. For one site the file of the police decides |
| Road agencies | works and clusters/bridges: what was registered, with place and period, and the bridges on the main roads | a second source for each closure, and the list of the owner for the condition of a bridge |
| Data engineers | keys, relations, code lists and checksums ([datapackage.json](../datapackage.json), [files.json](../files.json)) | the relations with gaps in [DATA_QUALITY.md](../DATA_QUALITY.md#relations-with-gaps). An empty cell means no value, and not zero |

## The tests

One row per measure. The same rows are in [compiled/data_level.csv](../compiled/data_level.csv). [code/data_level.py](../code/data_level.py) calculates them from the published files. Some rows rest on results that are stored in the repository and are not calculated again: the two rows on closures, the lanes of two registers, and the rows "right" of modelled traffic, bridges and kind of works. Where such a result is a rounded share, the number under Agree can differ from the exact one by a few records. The last column names the file or page.

<!-- tests: written by code/data_level.py -->
| Data | Side | Area | Agree | Of | Share | 95% interval | Level | What was compared | Calculated from |
|---|---|---|---|---|---|---|---|---|---|
| crashes per year | complete | Belgium | 36,967 | 36,968 | 100.0% (highest year 100.0%) | 100.0 to 100.0 | high | injury crashes against the total that Statbel published. Year with the lowest share of 2017 to 2025 (2025) | compiled/official_totals.csv |
| crashes per year | complete | Germany | 256,492 | 289,672 | 88.5% (highest year 92.4%) | 88.4 to 88.7 | medium | injury crashes against the total of the Statistisches Bundesamt. In 2019 one state is not in the source. Year with the lowest share of 2019 to 2025 (2022) | compiled/official_totals.csv |
| crashes per year, 2017 and 2018 | complete | Germany | 195,229 | 302,656 | 64.5% (highest year 68.6%) | 64.3 to 64.7 | low | injury crashes against the total of the Statistisches Bundesamt. In 2017 four states and in 2018 three states are not in the source. Year with the lowest share of 2017 to 2018 (2017) | compiled/official_totals.csv |
| crashes per year | complete | Netherlands | 612 | 759 | 80.6% (highest year 88.9%) | 77.7 to 83.3 | medium, not certain | persons killed registered in the source against the total of Statistics Netherlands. No total of injury crashes is published. Year with the lowest share of 2019 to 2025 (2025) | compiled/official_totals.csv |
| crashes per year | right | Belgium | 164,507 | 166,063 | 99.1% | 99.0 to 99.1 | high | light noted with the crash against the height of the sun in that month and hour, where the sun is more than 6 degrees above or below the horizon during the whole hour in the whole month. March and October are left out, and twilight counts as a difference | crashes |
| crashes per year | right | Germany | 1,386,094 | 1,395,376 | 99.3% | 99.3 to 99.3 | high | light noted with the crash against the height of the sun in that month and hour, where the sun is more than 6 degrees above or below the horizon during the whole hour in the whole month. March and October are left out, and twilight counts as a difference | crashes |
| crashes per year | right | Netherlands | 62,094 | 67,726 | 91.7% | 91.5 to 91.9 | medium | injury crashes with a certain segment: inside or outside a built-up area as noted with the crash, against the road register of today on that segment | crashes, crash_segments, road_segments |
| road segment of a crash | complete | Netherlands | 73,918 | 210,260 | 35.2% | 35.0 to 35.4 | low | injury crashes with one certain segment (field certain) | crashes, crash_segments |
| road segment of a crash | complete | Belgium | 103,509 | 326,515 | 31.7% | 31.5 to 31.9 | low | injury crashes with one certain segment (field certain) | crashes, crash_segments |
| road segment of a crash | right | Flanders | 73,956 | 81,755 | 90.5% | 90.3 to 90.7 | medium | kind of road in the police record against the manager of the segment, crashes with a certain segment. motorway: 99.9%, municipal road: 96.2%, regional road: 78.1% | crashes, crash_segments, road_segments |
| yearly volumes, motorways | complete | Flanders | 871 | 903 | 96.5% (highest year 99.4%) | 95.0 to 97.5 | high | sections with a volume of the year. Year with the lowest share of 2017 to 2025 (2017). All years together: 98.2% | road_sections, road_section_years |
| yearly volumes, regional roads | complete | Flanders | 0 | 6,658 | 0.0% (highest year 0.0%) | 0.0 to 0.1 | low | sections with a volume of the year | road_sections, road_section_years |
| yearly volumes, motorways | complete | Netherlands | 2,300 | 2,770 | 83.0% (highest year 100.0%) | 81.6 to 84.4 | medium | sections with a volume of the year. Year with the lowest share of 2017 to 2025 (2017). All years together: 88.6% | road_sections, road_section_years |
| yearly volumes, motorways, observed only | complete | Netherlands | 1,734 | 2,770 | 62.6% (highest year 66.3%) | 60.8 to 64.4 | low | sections with an observed volume of the year. The other volumes are modelled, corrected or derived by the road manager (field method). Year with the lowest share of 2017 to 2025 (2024). All years together: 64.1% | road_sections, road_section_years |
| yearly volumes, provincial roads | complete | Netherlands | 361 | 1,156 | 31.2% (highest year 89.5%) | 28.6 to 34.0 | low | sections with a volume of the year. Year with the lowest share of 2017 to 2025 (2017). All years together: 52.9% | road_sections, road_section_years |
| yearly volumes, motorways | complete | Germany | 780 | 1,416 | 55.1% (highest year 67.0%) | 52.5 to 57.7 | low | sections with a volume of the year, German sections with a permanent counter only. Year with the lowest share of 2017 to 2025 (2017). All years together: 60.0% | road_sections, road_section_years |
| yearly volumes, federal roads | complete | Germany | 634 | 913 | 69.4% (highest year 84.2%) | 66.4 to 72.3 | low | sections with a volume of the year, German sections with a permanent counter only. Year with the lowest share of 2017 to 2025 (2025). All years together: 77.2% | road_sections, road_section_years |
| yearly volumes at the Dutch border | right | Germany | 83 | 97 | 85.6% | 77.2 to 91.2 | medium, not certain | yearly volume of both directions in the Dutch file and in that of the neighbour, on the same motorway at two places at most 3.5 km apart, within 10%. 7 motorways, 2012 to 2025, without the volumes marked as doubtful | traffic_per_year, count_sites |
| yearly volumes at the Dutch border | right | Flanders | 39 | 41 | 95.1% | 83.9 to 98.7 | high, not certain | yearly volume of both directions in the Dutch file and in that of the neighbour, on the same motorway at two places at most 3.5 km apart, within 10%. 4 motorways, 2013 to 2025, without the volumes marked as doubtful | traffic_per_year, count_sites |
| modelled traffic | complete | Belgium | 390,889 | 390,889 | 100.0% | 100.0 to 100.0 | high | links with a volume of one direction. The model gives one for every link | links |
| modelled traffic | right | Belgium | 1,721 | 2,173 | 79.2% | 77.4 to 80.9 | low, not certain | modelled volume within a factor of two of the counted one | compiled/modelled_traffic_against_counts.csv |
| modelled traffic | complete | Netherlands | 675,706 | 675,706 | 100.0% | 100.0 to 100.0 | high | links with a volume of one direction. The model gives one for every link | links |
| modelled traffic | right | Netherlands | 3,779 | 4,987 | 75.8% | 74.6 to 76.9 | low | modelled volume within a factor of two of the counted one | compiled/modelled_traffic_against_counts.csv |
| modelled traffic | complete | Germany | 3,290,486 | 3,290,486 | 100.0% | 100.0 to 100.0 | high | links with a volume of one direction. The model gives one for every link | links |
| modelled traffic | right | Germany | 4,429 | 6,499 | 68.1% | 67.0 to 69.3 | low | modelled volume within a factor of two of the counted one | compiled/modelled_traffic_against_counts.csv |
| speed limits | complete | Flanders | 532,391 | 613,459 | 86.8% | 86.7 to 86.9 | medium | road segments with a speed limit | road_segments |
| lanes | complete | Flanders | 81,447 | 613,459 | 13.3% | 13.2 to 13.4 | low | road segments with a number of lanes | road_segments |
| lanes, main roads | complete | Flanders | 61,237 | 66,945 | 91.5% | 91.3 to 91.7 | medium | segments of numbered roads with a number of lanes | road_segments |
| speed limits | complete | Netherlands | 1,292,471 | 1,350,803 | 95.7% | 95.6 to 95.7 | high | road segments with a speed limit, without paths | road_segments |
| lanes, main roads | complete | Netherlands | 225,857 | 261,239 | 86.5% | 86.3 to 86.6 | medium | segments of motorways, expressways, regional and urban main roads with a number of lanes | road_segments |
| speed limits | right | Flanders | 20,833 | 29,453 | 70.7% | 70.2 to 71.2 | low | limit of the register equal to that of OpenStreetMap, on segments with a crash. Within 20 km/h: 96% | road_segments, links, crashes |
| speed limits | right | Netherlands | 84,192 | 93,488 | 90.1% | 89.9 to 90.2 | medium | limit of the register equal to that of OpenStreetMap, on segments with a crash. Within 20 km/h: 97% | road_segments, links, crashes |
| speed limits, police record of 2025 | right | Netherlands | 54,338 | 62,207 | 87.4% | 87.1 to 87.6 | medium | limit that the police noted with a crash of 2025 equal to the limit of its segment in the register of December 2026 (max_speed or max_speed_lowest). For the crashes of 2018 it is 50.8% (DATA_QUALITY.md) | crashes, crash_segments, road_segments |
| lanes, main roads | right | Netherlands | 5,579 | 6,673 | 83.6% | 82.7 to 84.5 | medium | number of lanes in two registers of the Dutch state roads | FIELD_QUALITY.csv, road_segments, lanes |
| bridges | complete | Flanders | 3,025 | 3,343 | 90.5% | 89.4 to 91.4 | medium | links marked as a bridge in the road network of the traffic model with a bridge of this dataset within 100 m, all classes of road | links, clusters/bridges |
| bridges on motorways | complete | Flanders | 658 | 709 | 92.8% | 90.7 to 94.5 | medium | the same, motorways only | links, clusters/bridges |
| condition of bridges | complete | Belgium | 568 | 5,738 | 9.9% | 9.2 to 10.7 | low | bridges with a condition mark or class of their owner | clusters/bridges |
| bridges | complete | Netherlands | 6,669 | 15,477 | 43.1% | 42.3 to 43.9 | low | links marked as a bridge in the road network of the traffic model with a bridge of this dataset within 100 m, all classes of road | links, clusters/bridges |
| bridges on motorways | complete | Netherlands | 2,400 | 2,671 | 89.9% | 88.7 to 90.9 | medium | the same, motorways only | links, clusters/bridges |
| condition of bridges | complete | Netherlands | 0 | 7,151 | 0.0% | 0.0 to 0.1 | low | bridges with a condition mark or class of their owner | clusters/bridges |
| bridges | complete | Germany | 36,014 | 82,576 | 43.6% | 43.3 to 44.0 | low | links marked as a bridge in the road network of the traffic model with a bridge of this dataset within 100 m, all classes of road | links, clusters/bridges |
| bridges on motorways | complete | Germany | 13,502 | 14,372 | 93.9% | 93.5 to 94.3 | medium | the same, motorways only | links, clusters/bridges |
| condition of bridges | complete | Germany | 39,937 | 41,509 | 96.2% | 96.0 to 96.4 | high | bridges with a condition mark or class of their owner | clusters/bridges |
| bridges | right | Flanders | 72 | 74 | 97.3% | 90.7 to 99.3 | high, not certain | records of two registers joined to one bridge that lie at the right road | methods/result_linking_belgium.csv |
| bridges | right | Netherlands | 123 | 129 | 95.3% | 90.2 to 97.9 | high, not certain | records of two registers joined to one bridge that belong to the right structure. To the right complex of structures: 133 of 134 | methods/result_linking_outlines.csv |
| kind of works | right | Flanders | 6,022 | 6,490 | 92.8% | 92.1 to 93.4 | medium | class read from the words against the type that the agency gave, records of the Agency for Roads and Traffic whose words name a class (45% of 14,311) | methods/result_classification.csv |
| kind of works | complete | Belgium | 48,386 | 752,876 | 6.4% | 6.4 to 6.5 | low | records of works that say what is built | works |
| kind of works, road agency | complete | Flanders | 47,018 | 49,624 | 94.7% | 94.5 to 94.9 | medium | the same, records of the Agency for Roads and Traffic only | works |
| closures | right | Flanders | 317 | 790 | 40.1% | 36.8 to 43.6 | low | class of the closure in two registers for the same request, period and place | METHODS.md, section 7 |
| closures on motorways | right | Flanders | 191 | 743 | 25.7% | 22.7 to 29.0 | low | months registered as closed in which less than 80% of the usual traffic was counted | LIMITS.md, works |
| type of surface | complete | Flanders | 23,130 | 23,236 | 99.5% | 99.4 to 99.6 | high | sections with a type of surface. Roads of the Agency for Roads and Traffic, archive of 2019 | pavement_surface |
| date of laying | complete | Flanders | 47 | 23,236 | 0.2% | 0.2 to 0.3 | low | sections with the date on which the surface was laid | pavement_surface |
| type of surface | complete | Netherlands | 143,933 | 189,210 | 76.1% | 75.9 to 76.3 | low | sections with a type of surface. Of the area in m2: 94.9%. State roads and the provinces of Utrecht and Zuid-Holland | pavement_surface |
| date of laying | complete | Netherlands | 105,208 | 189,210 | 55.6% | 55.4 to 55.8 | low | sections with the date on which the surface was laid | pavement_surface |
| files, keys | right | all | 18,163,161 | 18,163,161 | 100.0% |  | high | rows whose key occurs once | compiled/data_quality.csv |
| files, relations | right | all | 34,868,061 | 34,909,733 | 99.9% |  | high | references to another table that find their row. 5 relations miss more than 5% (7% to 20%) | compiled/data_quality.csv |
<!-- end of the tests -->

## How to read the numbers

- The Belgian total of crashes comes from the holder of the open file. 100% shows that the copy is complete, and not that every crash was reported.
- For the Netherlands only the number of persons killed can be compared. How complete the injury crashes are is not known.
- The light at a crash tests whether hour, month and light fit together. It does not test the place: with the places exchanged at random within a country the share stays the same. An hour that is three too late lowers the share to 83%, and one that is one too late only to 98%. The test says nothing about the severity or the cause.
- The kind of road in the police record tests whether a crash was given to a road of the right kind. It does not tell two roads of one kind apart, and motorways and regional roads have the same manager. For regional roads the share is lower than for the others.
- The volumes at a border come from two files of two holders, at two places up to 3.5 km apart. A part of the Dutch volumes is modelled or derived, and a junction can lie between the places. The values of one motorway in several years are not independent of each other, so the interval is too narrow. The Dutch A37 is left out, because the German road behind the border, the B402, is no motorway. With it the German share is 82% (89 of 108).
- The volumes of the traffic model fit counts of one direction. [LIMITS.md](../LIMITS.md) says how to use them for a road with two directions.
- OpenStreetMap is no official register of speed limits. Where the two differ, either can be wrong. For the Netherlands the limits that the police noted are a second test.
- One lane in Flanders often means a carriageway without marked lanes, and not one lane of traffic.
- The network of the traffic model also marks small bridges on streets. Most bridges of provinces, states and municipalities are not in the Dutch and German lists.
- The records of works in the row "right" are those whose words name a class. The other records keep the class of the source or have none.
- The two rows on closures show what the registers can prove, and not that a register is wrong. A period of works is reserved time.
- The sum over all relations hides the few that have gaps: see [relations with gaps](../DATA_QUALITY.md#relations-with-gaps).

## What was not tested

- The project made these tests itself. No outside party has checked the data.
- Nothing was measured in the field: no crash, sign, bridge or pavement.
- Of the 1,295 entries in [FIELD_QUALITY.csv](../FIELD_QUALITY.csv), 65 have the level confirmed: they were compared with an independent second source or another holder. The others are equal to their source, follow from a rule, or are estimates.
- A level holds for a kind of data and not for one record. Read [LIMITS.md](../LIMITS.md) before a number is used.

## References

1. Osbourn, C., Ruiz, C., Haney, K., Scopatz, B., Palmateer, C., and Bianco, M. (2024). Traffic Records Data Quality Management Guide: Update to the Model Performance Measures for State Traffic Records Systems. Report DOT HS 813 544. National Highway Traffic Safety Administration. https://rosap.ntl.bts.gov/view/dot/78153
2. ISO 19157-1:2023. Geographic information, Data quality, Part 1: General requirements. International Organization for Standardization. Abstract, read on 30 December 2026: https://www.iso.org/standard/78900.html
