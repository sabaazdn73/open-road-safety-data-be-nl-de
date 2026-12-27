[Back to the start page](../README.md)

# Which table for which question

| Question | Start with | Then join | Look out for |
|---|---|---|---|
| How many injury crashes per year, road or region? | crashes, with injury_crash = 1 | nuts3, road_label or municipality | neither levels between countries nor years inside one country measure safety by themselves, because the registration changes too: read [series_breaks.csv](../compiled/series_breaks.csv) first |
| How many crashes does a section of a main road have for its traffic? | road_section_years, with no_overlap = yes in road_sections | road_sections by section_id for length and speed limit, and for Belgium and the Netherlands lanes and width | the extent of a section is known in four ways (basis); choose observed volumes (method observed, in Germany permanent counter); INWEVA has breaks between its series. In Belgium 902 sections, of motorways and a few other main roads, have a volume per year; 6,658 sections of regional roads have one of 2019 (volume_2019). The Dutch sections leave out the crashes at junctions |
| How many crashes do junctions of a kind have? | road_junctions | crashes and crash_segments by junction_group for single years and types of crash | no volumes of the legs; the Belgian numbers hold injury crashes only |
| How do crashes relate to any road segment? | crashes and crash_segments | road_segments by segment_id; section_volume_segments (Flanders) or count_site_segments, then traffic_per_year | certain = yes leaves out most crashes at junctions; see [RESEARCH_USE.md](../RESEARCH_USE.md) |
| Which bridges in Flanders are in poor condition? | bridge_condition | clusters/bridges by cluster_id, where the structure was found | many structures of the lists have no link to a bridge of the clusters |
| How much traffic does a bridge carry? | clusters/bridges, road_count_vehicles_per_day | count_sites | only rows with road_count_position = on the bridge: 194 of the 1,180 values in Belgium |
| For how many days was a closure of a road planned or permitted? | works, by road_label. Both directions: closure = full carriageway, and for AWV also closed_direction = both. Any closure: add one direction closed, and closed except local traffic where through traffic matters. From AWV leave out closed_part = side | works_sites for all periods of one site | the days are reserved time; the real closure can be shorter. AWV writes a closure of one direction as full carriageway (closed_direction tells it), and GIPOD as one direction closed. Join periods that overlap before you add them |
| Do crashes rise on the detour of a closure? | not possible for closures shorter than some months: the Belgian crashes have a month and no date | for longer ones detours by work_id, crash_segments and road_segments, for whole months | the line is the signed route, and nobody counted who took it; count the closed road and the streets around as well |
| Which bridges lie on, over or under a road, and in which state are they? | clusters/bridges, by road_label | bridge_members for all records behind a row; bridge_segments (Flanders) for the roads | in Belgium and the Netherlands the field holds the roads over and under the bridge (Netherlands: state roads only), in Germany the road on it. An empty class is an unknown class; see condition_known |
| Where can a heavy transport pass? | transport_routes and limit_signs | bridge_closures, works | it shows networks and signs and is not a permit; ask the road manager |
| Which works are planned on a road? | works, by road_label and start | detours by work_id | planned periods still change |
| How much traffic is there? | traffic_per_year | count_sites by site_id | the fields directions, method, attention and jump_check |
| Which roads are narrow for lorries? | road_segments, width_m and lanes | traffic_per_year for the volume of heavy vehicles | the width is that of the carriageway in whole metres and not of a lane; the regional roads of Flanders have no volume of heavy vehicles |
| What surface does a road have, and how old is it? | pavement_surface | road_label | date of laying for the Netherlands only; no condition |

Keys and joins of all tables: [AGENTS.md](../AGENTS.md). How records of one bridge or road are put together: [STRUCTURE.md](../STRUCTURE.md#clusters).
