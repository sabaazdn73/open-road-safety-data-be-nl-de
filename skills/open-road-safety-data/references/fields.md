# Fields of every table

Every table has one Parquet file per country in data/<table>/. Empty cells mean that the source gives no value. The share of filled cells is given per country.

## bridges

One row per record of a source: a bridge, a part of a bridge or another structure (tunnel, underpass, culvert, retaining wall, wildlife crossing). Records of the same bridge have the same cluster in clusters/. A record without coordinates (564 parts of the German file) is in no cluster. Rows: BE 6,388, NL 9,605, DE 54,317. Key: bridge_id.

| Field | Meaning | BE | NL | DE |
|---|---|---|---|---|
| bridge_id | Key | 100% | 100% | 100% |
| country | BE, NL or DE | 100% | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% | 99% |
| municipality | Municipality | 87% | 38% | 97% |
| name | Name in the source language | 14% | 94% | 100% |
| structure_kind | Kind of structure | 100% | 100% | 100% |
| carries | Road on the structure | 0% | 0% | 96% |
| crosses | Road, water or railway under the structure | 13% | 41% | 70% |
| roads_at_bridge | Flanders: street names that meet the outline of the bridge in plan, over or under it | 62% | 0% | 0% |
| road_numbers | Flanders: numbers of regional roads and motorways that meet the outline | 34% | 0% | 0% |
| road_class | Class of the main road | 66% | 0% | 0% |
| road_manager | Manager of the main road | 78% | 0% | 0% |
| owner | Owner or manager | 1% | 62% | 97% |
| design | Structural type, source language for Wallonia and Germany | 0% | 0% | 90% |
| material | Main material | 0% | 0% | 97% |
| year_built | Year of construction | 0% | 52% | 97% |
| length_m | Length in metres | 1% | 1% | 97% |
| width_m | Width in metres | 1% | 1% | 95% |
| area_m2 | Area in square metres | 86% | 59% | 97% |
| condition_value | Condition mark of the source. Only comparable within one scale | 1% | 0% | 97% |
| condition_text | Condition in words | 1% | 0% | 0% |
| condition_scale | Scale of the mark | 1% | 0% | 97% |
| last_inspection | Year of the last main inspection | 0% | 0% | 97% |
| load_index | Germany: Traglastindex I to V, V is the largest gap to the required load level | 0% | 0% | 89% |
| service_state | State of service | 0% | 0% | 97% |
| restriction | Restriction for traffic | 0% | 1% | 6% |
| strengthening | Germany: state of recalculation and strengthening | 0% | 0% | 13% |
| increased_inspection | Netherlands: yes when the structure is under increased inspection | 0% | 1% | 0% |
| deferred_works | Netherlands: yes when works are deferred | 0% | 2% | 0% |
| planned_works | Planned works | 1% | 0% | 0% |
| source_id | Key of CATALOGUE.csv | 100% | 100% | 100% |
| source_key | Identifier in the source | 100% | 100% | 100% |
| group_key | Structures with the same value are parts of one bridge | 86% | 0% | 97% |
| lon | Longitude, WGS 84 | 100% | 100% | 99% |
| lat | Latitude, WGS 84 | 100% | 100% | 99% |

## works

One row per work, road and period. Rows: BE 752,876, NL 9,231, DE 0. Key: work_id.

| Field | Meaning | BE | NL | DE |
|---|---|---|---|---|
| work_id | Key | 100% | 100% |  |
| country | BE, NL or DE | 100% | 100% |  |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 93% |  |
| road | Road number of the source | 6% | 0% |  |
| place | Place in words | 0% | 0% |  |
| kind | Kind of the object | 100% | 100% |  |
| action | Kind of works | 100% | 100% |  |
| source_type | Type in the source language | 100% | 95% |  |
| description | Description in the source language | 7% | 95% |  |
| owner | Owner or manager | 7% | 100% |  |
| start | Start of the period. GIPOD records: 60 or 120 minutes earlier than the AWV record of the same works, the difference between UTC and local time | 100% | 100% |  |
| end | End of the period | 100% | 100% |  |
| date_precision | Meaning and precision of start and end | 100% | 100% |  |
| status | State of the works | 100% | 100% |  |
| closure | Largest effect on motor traffic that the source records. On a road with separate carriageways a closed carriageway can mean one direction | 100% | 100% |  |
| detour | yes when the source records a detour | 100% | 100% |  |
| mobile | yes for moving works | 7% | 0% |  |
| site_key | Works with the same value belong to one site | 100% | 100% |  |
| gipod_id | Number in GIPOD. The numbers that AWV gives do not occur among the GIPOD records of this table | 99% | 0% |  |
| structure_key | Number of the structure in the source. Wallonia: number in the regional bridge database, which is not in these files | 0% | 0% |  |
| length_m | Length in metres | 7% | 0% |  |
| source_id | Key of CATALOGUE.csv | 100% | 100% |  |
| lon | Longitude, WGS 84 | 100% | 93% |  |
| lat | Latitude, WGS 84 | 100% | 93% |  |
| wkt | Line or outline in WGS 84, simplified by up to 5 m | 99% | 0% |  |

## crashes

One row per crash. Belgium and Germany: crashes with injured or killed persons. Netherlands: all registered crashes, including damage only. Rows: BE 326,515, NL 1,237,603, DE 2,219,353. Key: crash_id.

| Field | Meaning | BE | NL | DE |
|---|---|---|---|---|
| crash_id | Key | 100% | 100% | 100% |
| country | BE, NL or DE | 100% | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% | 100% |
| municipality_code | Code of the municipality in the source | 100% | 100% | 100% |
| municipality | Municipality | 100% | 100% | 0% |
| year | Year | 100% | 100% | 100% |
| month | Month | 100% | 0% | 100% |
| weekday | 1 Monday to 7 Sunday | 100% | 0% | 100% |
| hour | Hour, 0 to 23. Empty when the source gives no hour | 100% | 0% | 100% |
| severity | Severity of the crash | 100% | 100% | 100% |
| pedestrian | 1 when a pedestrian was involved. Belgium: first two road users only | 100% | 100% | 100% |
| bicycle | 1 when a bicycle was involved | 100% | 100% | 100% |
| motorcycle_moped | 1 when a motorcycle or moped was involved | 100% | 100% | 100% |
| car | 1 when a passenger car was involved | 100% | 100% | 100% |
| goods_vehicle | 1 when a goods vehicle was involved. Belgium and the Netherlands: vans included. Germany: goods vehicles as defined by the source, not given for 2017 | 100% | 100% | 91% |
| junction | At a junction | 100% | 65% | 0% |
| collision | Type of collision, classes of the source | 100% | 100% | 100% |
| light | Light | 97% | 100% | 100% |
| surface | State of the road surface, or type of the surface layer | 100% | 65% | 100% |
| pavement | Netherlands: type of pavement recorded by the police | 0% | 64% | 0% |
| weather | Belgium: weather | 100% | 0% | 0% |
| built_up | Inside the built-up area | 96% | 66% | 0% |
| road_type | Type of the road | 100% | 28% | 0% |
| speed_limit | Speed limit in km/h | 0% | 85% | 0% |
| on_bridge | yes when the source places the barrier on a bridge | 0% | 100% | 0% |
| in_tunnel | Netherlands: 1 when the police recorded tunnel | 0% | 100% | 0% |
| road_works | 1 when road works were recorded (Netherlands: work in progress; Belgium: works as an obstacle) | 100% | 100% | 0% |
| temporary_closure | Netherlands: 1 when a temporary closure was recorded | 0% | 100% | 0% |
| location_level | Precision of the place: coordinates or none (Belgium and Germany); exact, hectometre, junction, street or municipality (Netherlands) | 100% | 100% | 100% |
| road | Road number. Belgium: regional road or motorway of Flanders whose axis lies within 30 m, added in this dataset; Netherlands: number of the source | 32% | 36% | 0% |
| road_manager_kind | Kind of road manager | 32% | 73% | 0% |
| lon | Longitude, WGS 84 | 89% | 100% | 100% |
| lat | Latitude, WGS 84 | 89% | 100% | 100% |
| link_id | Key of links | 83% | 76% | 95% |
| link_distance_m | Distance to that link in metres | 83% | 76% | 95% |

## count_sites

One row per counting place. A census section of North Rhine-Westphalia that the source gives in several parts has one row per part, with the suffix -2 to -9 and the same values. Rows: BE 3,936, NL 5,477, DE 13,340. Key: site_id.

| Field | Meaning | BE | NL | DE |
|---|---|---|---|---|
| site_id | Key | 100% | 100% | 100% |
| country | BE, NL or DE | 100% | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% | 100% |
| name | Name in the source language | 53% | 96% | 18% |
| road | Road number of the source | 53% | 95% | 98% |
| direction | Direction in the source | 100% | 100% | 100% |
| lon | Longitude, WGS 84 | 100% | 100% | 100% |
| lat | Latitude, WGS 84 | 100% | 100% | 100% |
| source_id | Key of CATALOGUE.csv | 100% | 100% | 100% |
| first_year | First year with a value | 100% | 100% | 100% |
| last_year | Last year with a value | 100% | 100% | 100% |
| values | Number of values | 100% | 100% | 100% |

## counts

Traffic counts in long form: one row per counting place, year, month or day, and quantity. The key of a row is these fields together. Rows: BE 332,075, NL 21,038, DE 86,670. Key: site_id.

| Field | Meaning | BE | NL | DE |
|---|---|---|---|---|
| site_id | Key | 100% | 100% | 100% |
| year | Year | 100% | 100% | 100% |
| month | Month | 98% | 2% | 1% |
| day | Date for counts of one day | 1% | 2% | 1% |
| quantity | What was counted | 100% | 100% | 100% |
| value | Number | 100% | 100% | 100% |
| period | Time to which the value refers | 100% | 100% | 100% |
| directions | one or both | 100% | 100% | 100% |
| method | How the value was obtained | 100% | 100% | 100% |
| days_counted | Number of days in the value. Empty when the source gives 0 days for a mean | 3% | 2% | 76% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% | 100% |
| source_id | Key of CATALOGUE.csv | 100% | 100% | 100% |
| note | Remark on the value: remarks of the source (for example works at the counting place) and how the value was read | 0% | 29% | 21% |

## counts_hourly

Hourly means of the loops of AWV, one direction, 2008 to 2016. Rows: BE 29,244. Key: site_id.

| Field | Meaning | BE |
|---|---|---|
| site_id | Key | 100% |
| year | Year | 100% |
| day_type | Days in the mean | 100% |
| days_counted | Number of days in the value. Empty when the source gives 0 days for a mean | 100% |
| t16 | Vehicles from 6:00 to 22:00 | 100% |
| t24 | Vehicles in 24 hours | 100% |
| h00 | Vehicles from 0:00 to 1:00 | 100% |
| h01 | Vehicles from 1:00 to 2:00 | 100% |
| h02 | Vehicles from 2:00 to 3:00 | 100% |
| h03 | Vehicles from 3:00 to 4:00 | 100% |
| h04 | Vehicles from 4:00 to 5:00 | 100% |
| h05 | Vehicles from 5:00 to 6:00 | 100% |
| h06 | Vehicles from 6:00 to 7:00 | 100% |
| h07 | Vehicles from 7:00 to 8:00 | 100% |
| h08 | Vehicles from 8:00 to 9:00 | 100% |
| h09 | Vehicles from 9:00 to 10:00 | 100% |
| h10 | Vehicles from 10:00 to 11:00 | 100% |
| h11 | Vehicles from 11:00 to 12:00 | 100% |
| h12 | Vehicles from 12:00 to 13:00 | 100% |
| h13 | Vehicles from 13:00 to 14:00 | 100% |
| h14 | Vehicles from 14:00 to 15:00 | 100% |
| h15 | Vehicles from 15:00 to 16:00 | 100% |
| h16 | Vehicles from 16:00 to 17:00 | 100% |
| h17 | Vehicles from 17:00 to 18:00 | 100% |
| h18 | Vehicles from 18:00 to 19:00 | 100% |
| h19 | Vehicles from 19:00 to 20:00 | 100% |
| h20 | Vehicles from 20:00 to 21:00 | 100% |
| h21 | Vehicles from 21:00 to 22:00 | 100% |
| h22 | Vehicles from 22:00 to 23:00 | 100% |
| h23 | Vehicles from 23:00 to 24:00 | 100% |
| source_id | Key of CATALOGUE.csv | 100% |

## limit_signs

Signs that limit mass, axle load, height, width or length, and in Belgium signs that prohibit goods vehicles (C23). Rows: BE 14,579, NL 15,934. Key: sign_id.

| Field | Meaning | BE | NL |
|---|---|---|---|
| sign_id | Key | 100% | 100% |
| country | BE, NL or DE | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% |
| limit | What the sign limits: total mass, axle load, height, width, length, or goods vehicles prohibited (Belgian sign C23; its value, where the sign has one, has no unit) | 100% | 100% |
| value | Number | 79% | 99% |
| unit | Unit of the value | 79% | 100% |
| text | Text or value of the sign | 79% | 99% |
| sign_code | National code of the sign | 100% | 100% |
| manager | Manager | 100% | 100% |
| placed | Date of placing, Netherlands: first seen | 40% | 100% |
| source_id | Key of CATALOGUE.csv | 100% | 100% |
| lon | Longitude, WGS 84 | 100% | 100% |
| lat | Latitude, WGS 84 | 100% | 100% |
| value_plausible | yes when the value lies in the usual range of the limit (mass 0.5 to 60 t, axle load 0.5 to 20 t, height and width 1.5 to 7 m, length 3 to 30 m), no when it is in another unit or misread | 78% | 99% |

## dangerous_points

Official yearly lists of dangerous places in Flanders. The place is a point inside the published outline. Municipality names are those of the list year. Rows: BE 2,853. Key: point_id.

| Field | Meaning | BE |
|---|---|---|
| point_id | Key | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| list_year | Year of the list | 100% |
| list | Road users for whom the list is made | 100% |
| municipality | Municipality | 95% |
| description | Description in the source language | 100% |
| priority | Priority score of the source | 17% |
| by_casualties | On the list because of casualties | 78% |
| by_vulnerable_users | On the list because of vulnerable road users | 78% |
| lon | Longitude, WGS 84 | 100% |
| lat | Latitude, WGS 84 | 100% |
| source_id | Key of CATALOGUE.csv | 100% |

## safety_measures

Small safety measures of AWV. Measures of the programme of dangerous points name their list years; the list of 2026 is not in dangerous_points. Rows: BE 888. Key: measure_id.

| Field | Meaning | BE |
|---|---|---|
| measure_id | Key | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| programme | Programme | 100% |
| status | State of the works | 100% |
| list_years | Years in which the place was on the list | 40% |
| measures_nl | Measures, in Dutch | 100% |
| source_id | Key of CATALOGUE.csv | 100% |
| lon | Longitude, WGS 84 | 100% |
| lat | Latitude, WGS 84 | 100% |

## pavement_surface

Surface layer of roads. Rows: BE 23,236, NL 192,452. Key: surface_id.

| Field | Meaning | BE | NL |
|---|---|---|---|
| surface_id | Key | 100% | 100% |
| country | BE, NL or DE | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% |
| surface | State of the road surface, or type of the surface layer | 100% | 70% |
| source_code | Code of the source | 57% | 98% |
| laid | Date of laying | 56% | 56% |
| road | Road number of the source | 100% | 19% |
| length_m | Length in metres | 100% | 0% |
| manager | Manager | 100% | 100% |
| source_id | Key of CATALOGUE.csv | 100% | 100% |
| lon | Longitude, WGS 84 | 100% | 100% |
| lat | Latitude, WGS 84 | 100% | 100% |
| on_structure | yes when the layer lies on a structure | 0% | 63% |
| area_m2 | Area in square metres | 0% | 100% |
| road_part | Part of the road to which the surface belongs (provinces of Zuid-Holland and Utrecht) | 0% | 37% |

## detours

Detour lines in Flanders. The source gives 6,474 lines more than once under different keys, and 1,708 lines belong to sites that are not in the works table. Rows: BE 22,860. Key: detour_id.

| Field | Meaning | BE |
|---|---|---|
| detour_id | Key | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| kind | Kind of the object | 100% |
| site_key | Works with the same value belong to one site | 98% |
| route | Route in words | 2% |
| road_users | Road users for whom the detour is meant | 98% |
| length_m | Length in metres | 100% |
| source_id | Key of CATALOGUE.csv | 100% |
| lon | Longitude, WGS 84 | 100% |
| lat | Latitude, WGS 84 | 100% |
| wkt | Line or outline in WGS 84, simplified by up to 5 m | 100% |

## bridge_closures

Dated closures and restrictions of bridges in Flanders, compiled from the pages of the owners named in the field sources. One row per bridge and closure. The list is compiled/bridge_closures_flanders.csv. Rows: BE 15. Key: closure_id.

| Field | Meaning | BE |
|---|---|---|
| closure_id | Key | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| name | Name in the source language | 100% |
| place | Place in words | 100% |
| crosses | Road, water or railway under the structure | 100% |
| owner | Owner or manager | 100% |
| type | closure, restriction, or announced or unknown | 100% |
| start | Start of the period. GIPOD records: 60 or 120 minutes earlier than the AWV record of the same works, the difference between UTC and local time | 80% |
| end | End of the period | 67% |
| date_note | Note on the dates | 40% |
| dates_complete | yes when start and end are both known to the day | 100% |
| reason | Reason given by the owner | 93% |
| condition | What the owner or the list of July 2021 says about the condition | 53% |
| detour_route | Detour named by the owner | 60% |
| bridge_record | bridge_id of the outline in the table bridges; two for a pair of bridges | 100% |
| bridge_cluster | cluster_id in clusters/bridges_BE.parquet | 100% |
| note | Note | 53% |
| sources | Pages the row was taken from | 100% |
| source_id | Key of CATALOGUE.csv | 100% |
| lon | Longitude, WGS 84 | 100% |
| lat | Latitude, WGS 84 | 100% |

## pavement_works

Pavement works of AWV in the province of Limburg: 839 executed periods of 354 sites whose Dutch description names works on the pavement. The class is a reading of the type and the description, not a field of the source. A row is a period of works on a road section. The list holds fewer sites than the works of kind pavement in the table works (785 sites in Limburg), which follow the type of AWV alone. The same sites are in works under site_key. The list is compiled/pavement_works_limburg.csv. Rows: BE 839. Key: pavement_work_id.

| Field | Meaning | BE |
|---|---|---|
| pavement_work_id | Key | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| site_key | Works with the same value belong to one site | 100% |
| gipod_id | Number in GIPOD. The numbers that AWV gives do not occur among the GIPOD records of this table | 96% |
| road | Road number of the source | 94% |
| works_class | Class of the works: renewal; local repair; combined with redesign or cycle path works; small block or concrete works, place on road not stated; asphalt works, kind not stated | 100% |
| source_type | Type in the source language | 100% |
| description | Description in the source language | 100% |
| start | Start of the period. GIPOD records: 60 or 120 minutes earlier than the AWV record of the same works, the difference between UTC and local time | 98% |
| end | End of the period | 98% |
| days | Days from start to end | 98% |
| full_carriageway_closed | yes when the whole carriageway was taken | 87% |
| carriageway_occupation | Lanes taken, in the source language | 87% |
| other_occupation | Other parts taken (hard shoulder, cycle path, verge), in the source language | 15% |
| measures | Traffic measures, in the source language | 84% |
| detour_in_measures | yes when the measures name a detour | 84% |
| detour_lines | Detour lines of the site in the table detours | 100% |
| phase | Phase, in the source language | 100% |
| reference_points | Road and reference points of the section | 94% |
| section_length_m | Length between the reference points, summed over the source records of the row; it can differ from length_m of the same site in works | 100% |
| records | Number of source records behind the row | 100% |
| quality_note | What is missing in the row | 19% |
| possible_duplicate_of | Key of a row with the same site, section and dates | 2% |
| source_id | Key of CATALOGUE.csv | 100% |
| lon | Longitude, WGS 84 | 100% |
| lat | Latitude, WGS 84 | 100% |

## links

Road links with modelled traffic and the number of crashes, for use as a road graph. The geometry is in the source file under the same link_id. Rows: BE 390,889, NL 675,706, DE 3,290,486. Key: link_id.

| Field | Meaning | BE | NL | DE |
|---|---|---|---|---|
| link_id | Key of links | 100% | 100% | 100% |
| country | BE, NL or DE | 100% | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% | 100% |
| osm_category | Road class of OpenStreetMap | 100% | 100% | 100% |
| speed_limit | Speed limit in km/h | 55% | 99% | 62% |
| length_m | Length in metres | 100% | 100% | 100% |
| light_per_day | Modelled light vehicles per day | 100% | 100% | 100% |
| heavy_per_day | Modelled heavy vehicles per day | 100% | 100% | 100% |
| bridge | yes when the link is on a bridge | 100% | 100% | 100% |
| tunnel | yes when the link is in a tunnel | 100% | 100% | 100% |
| crashes_injury | Crashes with injured or killed persons whose nearest link, within 30 m, is this link. Dutch crashes placed only on a street or a municipality are not counted | 100% | 100% | 100% |
| crashes_fatal | Fatal crashes | 100% | 100% | 100% |
| crashes_damage_only | Netherlands: crashes with damage only | 100% | 100% | 100% |
| crashes_pedestrian_or_bicycle | Injury crashes with a pedestrian or a bicycle | 100% | 100% | 100% |
| lon | Longitude, WGS 84 | 100% | 100% | 100% |
| lat | Latitude, WGS 84 | 100% | 100% | 100% |

## road_segments

One row per road segment with its speed limit, width, lanes and restrictions. Netherlands: all segments of the national road database with the characteristics of the WKD. Flanders: the speed regimes that AWV derives every day. Wallonia: the regional roads, without a speed limit. Brussels: the segments of Brussels Mobility. Rows: BE 562,481, NL 1,676,590. Key: segment_id.

| Field | Meaning | BE | NL |
|---|---|---|---|
| segment_id | Key of the table road_segments. NL- and the number of the segment in the national road database (WVK_ID); BE-F and the number of the segment in the Wegenregister; BE-W for Wallonia; BE-B for Brussels | 100% | 100% |
| country | BE, NL or DE | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% |
| municipality | Municipality | 0% | 100% |
| road | Road number of the source. Netherlands: state roads have a number of three digits (002 is A2) | 13% | 4% |
| street | Name of the street or of the road | 1% | 100% |
| road_class | Class of the road. Netherlands: from the WKD; Flanders: only motorways and residential yards | 3% | 94% |
| manager_type | Kind of the manager | 5% | 100% |
| manager | Manager of the road | 3% | 100% |
| max_speed | Speed limit in km/h. For a segment with several limits, the limit of the longest part | 95% | 77% |
| max_speed_lowest | Lowest limit on the segment | 95% | 77% |
| max_speed_highest | Highest limit on the segment | 95% | 77% |
| max_speed_night | Netherlands: limit from 19 to 6 h where it differs | 0% | 0% |
| speed_basis | Netherlands: reliability that the source gives for the limit (100% or 50%). Flanders: the traffic sign from which AWV derives the limit | 95% | 77% |
| built_up_area | yes when the segment lies in a built-up area. Netherlands: yes from half of its length, partly below that | 94% | 100% |
| lanes | Number of lanes, both directions of the segment together | 4% | 14% |
| width_m | Width in metres | 0% | 69% |
| width_quality | Reliability of the width as given by the source | 0% | 69% |
| narrowest_width_m | Width at a narrowing with a traffic sign | 0% | 0% |
| median_width_m | Width of the median or traffic island beside the segment | 0% | 1% |
| guard_rail | Place of a guard rail on the segment: outer verge, median, or both | 0% | 1% |
| limit_total_mass_t | Lowest limit of the total mass on a sign of the segment (C21), in tonnes | 0% | 0% |
| limit_axle_load_t | Lowest limit of the axle load (C20), in tonnes | 0% | 0% |
| limit_height_m | Lowest limit of the height (C19), in metres | 0% | 0% |
| limit_length_m | Lowest limit of the length (C17), in metres | 0% | 0% |
| separate_carriageways | yes when the source marks a road with separate carriageways | 94% | 0% |
| length_m | Length of the segment in metres | 100% | 100% |
| source_type | Type in the source: carriageway code of the national road database, speed zones of AWV, subtype of Wallonia, typology of Brussels | 70% | 100% |
| source_id | Key of CATALOGUE.csv | 100% | 100% |
| lon | Longitude of the middle of the segment or of its longest part, WGS 84 | 100% | 100% |
| lat | Latitude of the middle of the segment or of its longest part, WGS 84 | 100% | 100% |

## transport_routes

Road segments of the networks for exceptional transport, cranes and long goods vehicles in Flanders and Wallonia, the main network and the network with a charge per kilometre in Wallonia. A road can be in several networks and has one row in each. Rows: BE 111,043. Key: route_id.

| Field | Meaning | BE |
|---|---|---|
| route_id | Key | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| network | Network to which the segment belongs | 100% |
| route_status | Long goods vehicles in Flanders: base network, access route or prohibited | 8% |
| max_mass_t | Largest mass allowed on the network, in tonnes. Empty when the network allows the legal mass only | 80% |
| max_height_m | Largest height allowed on the network | 88% |
| max_length_m | Largest length allowed on the network. Empty when the source gives none | 70% |
| max_width_m | Largest width allowed on the network | 88% |
| extra_restriction | What is restricted further on this segment | 1% |
| remark | Text of the source on the further restriction, in the source language | 2% |
| road | Road number of the source | 26% |
| street | Name of the street or of the road | 75% |
| municipality | Municipality | 21% |
| road_type | Type of the road | 89% |
| segment_id | Segment of the table road_segments. 85% of the numbers occur there; the others belong to another state of the Wegenregister | 62% |
| length_m | Length in metres | 100% |
| source_id | Key of CATALOGUE.csv | 100% |
| lon | Longitude, WGS 84 | 100% |
| lat | Latitude, WGS 84 | 100% |

## cycle_paths

Inventory of the cycle paths along the regional roads of Flanders. Sections without a cycle path are rows too (path_type is no cycle path). Rows: BE 60,229. Key: path_id.

| Field | Meaning | BE |
|---|---|---|
| path_id | Key | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| road | Road number of the source | 100% |
| from_reference_point | Kilometre post before the start | 100% |
| from_offset_m | Distance from that post to the start in metres, negative against the direction of the posts | 100% |
| to_reference_point | Kilometre post before the end | 100% |
| to_offset_m | Distance from that post to the end in metres | 100% |
| side | Side of the road in the direction of the kilometre posts | 92% |
| path_type | Position of the cycle path | 100% |
| raised | yes when the path is higher than the carriageway | 92% |
| distance_to_carriageway_m | Distance to the carriageway in metres | 92% |
| width_m | Width of the cycle path in metres | 92% |
| surface | Surface of the cycle path | 92% |
| surface_detail | Kind of the surface in the source language | 66% |
| two_way | yes when the path is used in both directions | 92% |
| surveyed | Date of the survey | 100% |
| length_m | Length in metres | 100% |
| source_id | Key of CATALOGUE.csv | 100% |
| lon | Longitude, WGS 84 | 100% |
| lat | Latitude, WGS 84 | 100% |

## cycle_path_condition

Survey of the cycle paths along the regional roads of Flanders: evenness per section (2015 to 2021) and layout (width and buffer to the carriageway). Rows: BE 136,062. Key: section_id.

| Field | Meaning | BE |
|---|---|---|
| section_id | Key | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| measure | evenness or layout | 100% |
| survey_year | Year of the survey. Layout: not given per section | 83% |
| evenness_class | Evenness class of the source, 1 (best) to 5. Classes 1 and 2 hold 60.6% of the length, which agrees with the share that AWV reports as excellent or fair for 2021 (60.5%) | 83% |
| layout_score | Score of the layout, 1 (best) to 5, made by the source from the two scores that follow. Scores 1 to 3 hold 57.2% of the length; AWV reports 57.5% as excellent, good or moderate for 2021 | 17% |
| width_score | Score of the width, 1 (best) to 5 | 17% |
| buffer_score | Score of the distance to the carriageway, 1 (best) to 5 | 17% |
| path_type | Position of the cycle path | 83% |
| surface | Surface of the cycle path | 83% |
| road | Road number of the source | 100% |
| from_km | Start on the kilometre scale of the road | 100% |
| to_km | End on the kilometre scale of the road | 100% |
| side | Side of the road in the direction of the kilometre posts | 100% |
| length_m | Length in metres | 100% |
| source_id | Key of CATALOGUE.csv | 100% |
| lon | Longitude, WGS 84 | 100% |
| lat | Latitude, WGS 84 | 100% |

## road_features

Objects and marks along the road: safety barriers, medians, section speed control, junctions, interchanges, pedestrian crossings, hard shoulders, emergency bays, rush-hour lanes, overtaking bans. Rows: BE 45,100, NL 18,913. Key: feature_id.

| Field | Meaning | BE | NL |
|---|---|---|---|
| feature_id | Key | 100% | 100% |
| country | BE, NL or DE | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% |
| kind | Kind of the object | 100% | 100% |
| detail | Kind of the object in more detail | 56% | 3% |
| road | Road number of the source. State roads of the Netherlands: state road and the number | 100% | 100% |
| from_km | Start on the kilometre scale of the road | 79% | 88% |
| to_km | End on the kilometre scale of the road | 54% | 88% |
| side | Side of the road in the direction of the kilometre posts | 52% | 88% |
| width_m | Width of the median in metres | 20% | 0% |
| distance_to_carriageway_m | Distance to the carriageway in metres | 37% | 0% |
| material | Main material | 36% | 1% |
| containment_level | Containment level of the barrier (N2, H1, H2, H4b) | 3% | 0% |
| working_width_class | Working width class of the barrier (W2 to W6) | 3% | 0% |
| impact_severity | Impact severity class of the barrier (A or B) | 3% | 0% |
| on_bridge | yes when the source places the barrier on a bridge | 7% | 0% |
| paved | yes when the median is paved | 21% | 0% |
| status | State of the section speed control | 1% | 0% |
| product | Product name in the source | 52% | 0% |
| name | Name of the object, or the roads that meet at the junction | 10% | 0% |
| length_m | Length in metres | 75% | 100% |
| source_id | Key of CATALOGUE.csv | 100% | 100% |
| lon | Longitude, WGS 84 | 100% | 100% |
| lat | Latitude, WGS 84 | 100% | 100% |

## structures

Structures from the lists of road authorities, kept apart from the table bridges. The same structure can be in both tables: nearest_bridge_cluster names the bridge cluster within 50 m. Rows: BE 191, NL 8,372. Key: structure_id.

| Field | Meaning | BE | NL |
|---|---|---|---|
| structure_id | Key | 100% | 100% |
| country | BE, NL or DE | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% |
| name | Name in the source language | 100% | 95% |
| structure_kind | Kind of structure | 100% | 100% |
| position | In the road or over the road; for a tunnel the part of the tunnel | 71% | 85% |
| road | Road number of the source. State roads of the Netherlands: state road and the number | 0% | 96% |
| from_km | Start on the kilometre scale of the road | 0% | 85% |
| to_km | End on the kilometre scale of the road | 0% | 40% |
| clearance_height_m | Clearance height in metres where the source gives it | 0% | 0% |
| year_built | Year of construction | 0% | 10% |
| owner | Owner or manager | 0% | 11% |
| manager | Manager of the structure | 100% | 100% |
| transport_mass_rule | Zuid-Holland: what the province allows for exceptional transport over the structure, translated | 0% | 8% |
| municipality | Municipality | 0% | 11% |
| nearest_bridge_cluster | cluster_id of the nearest bridge in clusters/ within 50 m | 0% | 75% |
| nearest_bridge_cluster_m | Distance to it in metres | 0% | 75% |
| length_m | Length of the structure along the road in metres | 0% | 40% |
| source_id | Key of CATALOGUE.csv | 100% | 100% |
| lon | Longitude, WGS 84 | 100% | 100% |
| lat | Latitude, WGS 84 | 100% | 100% |

## reference_points

Kilometre posts of the regional roads of Flanders and Wallonia. Rows: BE 93,644. Key: point_id.

| Field | Meaning | BE |
|---|---|---|
| point_id | Key | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| road | Road number of the source | 100% |
| km | Kilometre on the post | 100% |
| source_id | Key of CATALOGUE.csv | 100% |
| lon | Longitude, WGS 84 | 100% |
| lat | Latitude, WGS 84 | 100% |

## clusters

| File | Content | Rows |
|---|---|---|
| bridges_<country>.parquet | One row per bridge or other structure (field structure_group: bridge, tunnel or underpass, culvert, retaining wall, wildlife crossing, other structure): the best value of every source, the number of sources and themes, and summaries of works, crashes, counts, signs and surface. | BE 5,739, NL 7,797, DE 41,499 |
| bridge_members_<country>.parquet | Every record that belongs to a bridge, with theme, table, key, rule and distance. | BE 124,099, NL 247,699, DE 242,075 |
| works_sites_BE.parquet | One row per works site in Belgium, with all periods, sources, closures and detour lines. | BE 603,084 |
| roads_<country>.parquet | One row per numbered road. | BE 822, NL 584, DE 512 |

### bridges_<country>

| Field | Meaning | BE | NL | DE |
|---|---|---|---|---|
| cluster_id | Key: BR-<country>-<number> | 100% | 100% | 100% |
| country | BE, NL or DE | 100% | 100% | 100% |
| structure_group | bridge, tunnel or underpass, culvert, retaining wall, wildlife crossing, or other structure | 100% | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% | 100% |
| municipality | Municipality | 95% | 46% | 96% |
| name | Name in the source language | 14% | 93% | 100% |
| structure_kind | Kind of structure | 100% | 100% | 100% |
| carries | Road on the structure | 0% | 0% | 96% |
| crosses | Road, water or railway under the structure | 14% | 48% | 69% |
| roads_at_bridge | Flanders: street names that meet the outline of the bridge in plan, over or under it | 69% | 0% | 0% |
| road_numbers | Flanders: numbers of regional roads and motorways that meet the outline | 38% | 0% | 0% |
| owner | Owner or manager | 1% | 58% | 96% |
| design | Structural type, source language for Wallonia and Germany | 0% | 0% | 90% |
| material | Main material | 0% | 0% | 96% |
| year_built | Year of construction | 0% | 48% | 96% |
| length_m | Length in metres | 1% | 1% | 96% |
| width_m | Width in metres | 1% | 2% | 95% |
| load_index | Germany: Traglastindex I to V, V is the largest gap to the required load level | 0% | 0% | 87% |
| service_state | State of service | 0% | 0% | 96% |
| restriction | Restriction for traffic | 0% | 1% | 7% |
| strengthening | Germany: state of recalculation and strengthening | 0% | 0% | 11% |
| increased_inspection | Netherlands: yes when the structure is under increased inspection | 0% | 1% | 0% |
| deferred_works | Netherlands: yes when works are deferred | 0% | 2% | 0% |
| planned_works | Planned works | 1% | 0% | 0% |
| last_inspection | Newest year of a main inspection among the parts | 0% | 0% | 96% |
| condition_value | Worst condition mark among the parts. Only comparable within one scale | 1% | 0% | 96% |
| condition_text | Condition in words | 1% | 0% | 0% |
| condition_scale | Scale of the mark | 1% | 0% | 96% |
| parts | Number of records of the table bridges in this cluster | 100% | 100% | 100% |
| structure_number | Germany: structure number shared by the parts | 0% | 0% | 96% |
| parts_elsewhere | yes when parts with the same structure number lie in another cluster, because they are more than 150 m from their common centre | 0% | 0% | 1% |
| lon | Longitude of the centre point, WGS 84 | 100% | 100% | 100% |
| lat | Latitude of the centre point, WGS 84 | 100% | 100% | 100% |
| bridge_links | Road links of the traffic model that are marked as a bridge and lie within 40 m | 38% | 58% | 57% |
| crashes_injury_on_bridge_links | Crashes with injured or killed persons on these links | 38% | 58% | 57% |
| model_link_id | The link among them with most modelled traffic | 38% | 58% | 57% |
| model_osm_category | Road class of that link in OpenStreetMap | 38% | 58% | 57% |
| model_light_per_day | Modelled light vehicles per day on that link | 38% | 58% | 57% |
| model_heavy_per_day | Modelled heavy vehicles per day on that link | 38% | 58% | 57% |
| crashes_injury_100m | Crashes with injured or killed persons within 100 m of the centre point. Dutch crashes placed only on a street or a municipality are not counted | 100% | 100% | 100% |
| crashes_fatal_100m | Fatal crashes among them | 100% | 100% | 100% |
| crashes_damage_only_100m | Netherlands: crashes with damage only within 100 m | 100% | 100% | 100% |
| nearest_count_site | Nearest counting place with a volume per day, within 1 km. It can lie on another road | 35% | 60% | 26% |
| nearest_count_m | Distance to it in metres | 35% | 60% | 26% |
| nearest_count_vehicles_per_day | Latest volume per day at that place, in the directions given in nearest_count_directions | 35% | 60% | 26% |
| nearest_count_year | Year of that volume | 35% | 60% | 26% |
| nearest_count_directions | one or both directions | 35% | 60% | 26% |
| nearest_short_count_site | Nearest place with a count of one hour or twelve hours, within 300 m | 6% | 1% | 0% |
| nearest_short_count_m | Distance to it in metres | 6% | 1% | 0% |
| nearest_short_count_value | Latest value of the short count | 6% | 1% | 0% |
| nearest_short_count_quantity | What the short count counted | 6% | 1% | 0% |
| nearest_short_count_year | Year of the short count | 6% | 1% | 0% |
| mass_limit_sign_t | Lowest plausible limit of the total mass on a sign within 100 m, in tonnes. The sign can belong to another road | 8% | 5% | 0% |
| height_limit_sign_m | Lowest plausible limit of the height on a sign within 100 m, in metres. The sign can belong to another road | 8% | 6% | 0% |
| surface | Surface layer within 30 m, first the one recorded on the structure | 7% | 40% | 0% |
| surface_laid | Year in which that layer was laid | 4% | 41% | 0% |
| works | Works linked to the structure | 100% | 100% | 0% |
| works_on_structure | Works among them whose record names a structure | 100% | 100% | 0% |
| works_full_closure | Works among them with a closed carriageway | 100% | 100% | 0% |
| last_works_on_structure | Latest start of works on the structure, up to 22 December 2026 | 26% | 1% | 0% |
| detour_lines | Detour lines of the sites of the works on the structure | 14% | 0% | 0% |
| sources | Sources with a record in the cluster, keys of CATALOGUE.csv | 100% | 100% | 100% |
| n_sources | Number of these sources | 100% | 100% | 100% |
| themes | Themes with a record in the cluster | 100% | 100% | 100% |
| n_themes | Number of these themes | 100% | 100% | 100% |
| n_records | Number of records in the cluster | 100% | 100% | 100% |
| crashes_marked_on_bridge | Netherlands: crashes within 100 m for which the police recorded bridge or viaduct | 0% | 100% | 0% |

### bridge_members_<country>

| Field | Meaning | BE | NL | DE |
|---|---|---|---|---|
| cluster_id | Key of the bridge | 100% | 100% | 100% |
| theme | Theme of the record | 100% | 100% | 100% |
| table | Table of the record | 100% | 100% | 100% |
| record_id | Key of the record in that table. The keys of links are numbers that repeat between countries: use the file links of the same country | 100% | 100% | 100% |
| relation | Rule of the join, see README, Clusters | 100% | 100% | 100% |
| distance_m | Distance in metres. Empty for detours, which are joined by the works site | 80% | 100% | 100% |

### works_sites_<country>

| Field | Meaning | BE |
|---|---|---|
| cluster_id | Key: WS-BE-<number> | 100% |
| site_key | Key of the site in the table works | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| road | Road number of the first record | 2% |
| kinds | Kinds of the works | 100% |
| owner | Owner of the first record | 2% |
| start | Start of the first period | 100% |
| end | End of the last period | 100% |
| periods | Number of periods with a closed carriageway or closed lanes | 100% |
| days_max | Length of the longest period in days | 100% |
| closures | Closures of the periods | 100% |
| sources | Sources of the periods, keys of CATALOGUE.csv | 100% |
| lon | Longitude of the first record, WGS 84 | 100% |
| lat | Latitude of the first record, WGS 84 | 100% |
| detour_lines | Detour lines of the site in the table detours | 100% |

### roads_<country>

| Field | Meaning | BE | NL | DE |
|---|---|---|---|---|
| cluster_id | Key: RD-<country>-<road> | 100% | 100% | 100% |
| country | BE, NL or DE | 100% | 100% | 100% |
| road | Road number. Netherlands: national or provincial, then the number | 100% | 100% | 100% |
| length_km | Length of the road in the register of AWV, the longer of the two directions | 100% | 0% | 0% |
| crashes_injury | Crashes with injured or killed persons on the road. Belgium: crashes within 30 m of the axis of the road; Netherlands: road number recorded by the source | 100% | 100% | 0% |
| crashes_fatal | Fatal crashes among them | 100% | 100% | 0% |
| crashes_wet | Injury crashes on a wet surface | 100% | 100% | 0% |
| works_pavement | Works on the pavement, executed or under way | 100% | 0% | 0% |
| works_structure | Works on structures. Belgium: executed or under way; Germany: in the list of current works | 100% | 0% | 100% |
| works_full_closure | Works with a closed carriageway, executed or under way | 100% | 0% | 0% |
| last_pavement_renewal | Latest start of a construction, renewal or structural maintenance of the pavement, up to 22 December 2026 | 66% | 0% | 0% |
| bridges | Bridges on, over or under the road. Germany: bridges that carry the road, parts of one structure counted once | 100% | 0% | 100% |
| count_sites | Counting places with a volume per day | 100% | 100% | 100% |
| volume_median | Median over the counting places of the latest volume per day in both directions. A count of one direction is doubled | 17% | 48% | 80% |
| volume_last_year | Latest year among these volumes | 17% | 48% | 80% |
| asphalt_share_2019 | Share of asphalt in the length with a known surface, archive of 2019 | 83% | 0% | 0% |
| label | Road number as written on signs | 100% | 100% | 100% |
| crashes_per_km_year | crashes_injury per kilometre and year, 2017 to 2025, for roads of 0.5 km or longer | 85% | 0% | 0% |
| speed_limit_main | Speed limit of the longest part of the road, in km/h | 94% | 98% | 0% |
| cycle_path_km | Flanders: length of the cycle paths along the road, both sides added, in km | 66% | 0% | 0% |
| cycle_path_width_median | Flanders: median width of these cycle paths in metres | 66% | 0% | 0% |
| safety_barrier_km | Flanders: length of the safety barriers of the inventory of AWV, in km | 53% | 0% | 0% |
| route_120t_km | Flanders: length of its segments in the network for exceptional transport of 120 t, in km | 21% | 0% | 0% |
| crashes_damage_only | Netherlands: crashes with damage only | 0% | 100% | 0% |
| crashes_marked_on_bridge | Netherlands: crashes for which the police recorded bridge or viaduct | 0% | 100% | 0% |
| crashes_marked_road_works | Netherlands: crashes for which road works were recorded | 0% | 100% | 0% |
| crashes_on_porous_asphalt | Netherlands: crashes for which the police recorded porous asphalt | 0% | 100% | 0% |
| road_width_median | Netherlands: median width of its segments in metres | 0% | 98% | 0% |
| bridges_condition_3_0_or_worse | Germany: bridges with a condition mark of 3.0 or worse | 0% | 0% | 100% |
| bridges_load_index_4_or_5 | Germany: bridges with Traglastindex IV or V | 0% | 0% | 100% |
| bridges_restricted | Germany: bridges with a recorded restriction | 0% | 0% | 100% |
| mean_condition | Germany: mean of the condition marks | 0% | 0% | 100% |
| works_current | Germany: works in the list of current works | 0% | 0% | 100% |

## regions

Two CSV files in data/. The region of a record is the field nuts3 of its table.

| File | Content | Rows |
|---|---|---|
| regions.csv | One row per region of NUTS 2024 level 3 | 484 |
| region_groups.csv | One row per country and per area of NUTS levels 1 and 2, with the totals of its level 3 regions | 87 |

| Field | Meaning | File |
|---|---|---|
| nuts3, region | Code and name of the region of level 3 | regions.csv |
| nuts2, nuts2_name, nuts1, nuts1_name | Code and name of the province or government region (level 2) and of the region, group of provinces or state (level 1) | regions.csv |
| code, level, name | Code, NUTS level (0 country, 1, 2) and name of the area | region_groups.csv |
| part_of | Code of the next larger area | region_groups.csv |
| search_words | English and other common names, separated by a semicolon. An aid for the search, not official names | region_groups.csv |
| nuts3_regions | Number of level 3 regions in the area | region_groups.csv |
| country | BE, NL or DE | both |
| lon_min, lat_min, lon_max, lat_max | Bounding box, WGS 84 | both |
| area_km2 | Area in square kilometres | both |
| bridges, works, crashes, count_sites, limit_signs, dangerous_points, pavement_surface, detours, links, safety_measures, road_segments, transport_routes, cycle_paths, road_features, structures | Rows of each table with this region | both |
| crashes_injury, crashes_fatal, crash_first_year | Crashes with injuries, fatal crashes, first year of the crash table | both |
| bridge_clusters, other_structures, bridges_with_condition, bridges_restricted_or_closed | Bridges and other structures of the cluster files, bridges with a condition mark, bridges with a restriction or closed | both |

Names: Eurostat GISCO, NUTS 2024.
