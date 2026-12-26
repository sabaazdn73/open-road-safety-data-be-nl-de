[Back to the start page](../README.md)

# Which table for which question

| Question | Start with | Then join | Look out for |
|---|---|---|---|
| How many injury crashes per year, road or region? | crashes, with injury_crash = 1 | nuts3, road_label or municipality | compare years inside a country, not levels between countries |
| How many crashes does a section of a main road have for its traffic? | road_section_years, with no_overlap = yes in road_sections | road_sections by section_id for length, speed limit, lanes and width | the extent of a section is known in four ways (basis); choose observed volumes (method); INWEVA has breaks between its series. In Belgium 902 sections, all of motorways, have a volume per year; 6,658 sections of regional roads have one of 2019 (volume_2019) |
| How many crashes do junctions of a kind have? | road_junctions | crashes and crash_segments by junction_group for single years and types of crash | no volumes of the legs; the Belgian numbers hold injury crashes only |
| How do crashes relate to any road segment? | crashes and crash_segments | road_segments by segment_id; section_volume_segments (Flanders) or count_site_segments, then traffic_per_year | certain = yes leaves out most crashes at junctions; see [RESEARCH_USE.md](../RESEARCH_USE.md) |
| Which bridges lie on a road, and in which state are they? | clusters/bridges, by road_label | bridge_members for all records behind a row; bridge_segments (Flanders) for the roads | an empty class is an unknown class; see condition_known |
| Where can a heavy transport pass? | transport_routes and limit_signs | bridge_closures, works | it shows networks and signs and is not a permit; ask the road manager |
| Which works are planned on a road? | works, by road_label and start | detours by work_id | a period is reserved time and not proof of a closure |
| How much traffic is there? | traffic_per_year | count_sites by site_id | the fields directions, method, attention and jump_check |
| What surface does a road have, and how old is it? | pavement_surface | road_label | date of laying for the Netherlands only; no condition |

Keys and joins of all tables: [AGENTS.md](../AGENTS.md). How records of one bridge or road are put together: [STRUCTURE.md](../STRUCTURE.md#clusters).
