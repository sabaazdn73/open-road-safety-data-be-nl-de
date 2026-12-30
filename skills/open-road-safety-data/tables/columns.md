# Meaning of the columns

tables|column|meaning
---|---|---
crashes_regions, crashes_municipalities|injury_YEAR|registered crashes with an injured or killed person in that year
crashes_regions, crashes_municipalities|fatal_YEAR|of these, crashes with a person killed
crashes_regions|serious_YEAR|of these, crashes with a person seriously injured and nobody killed. Not given for the Netherlands
crashes_regions, crashes_municipalities|pedestrian_YEAR, bicycle_YEAR|injury crashes with a pedestrian or a cyclist. One crash can stand in several columns, so do not add them. Belgium: at most two road users per crash are recorded, and none is known for 7 to 14 percent of the injury crashes, so the numbers are too low. The Netherlands: cyclists are too low in 2016, compare from 2017
crashes_regions|motorcycle_YEAR, lorry_YEAR|the same for motorcycles and mopeds, and for lorries. Lorries: not given for Germany in 2017
crashes_municipalities|municipality|Belgium: the municipalities of 2025 in all years. The Netherlands: those of 2026 in all years. For the total of a region use crashes_regions and do not add municipalities
roads|road|number of the road. The Netherlands: the number without a letter
roads|network|the Netherlands: national or provincial road, with the letter for provincial roads. The same number can stand for several roads
roads|length_km|length of the road in kilometres. Roads without a crash and without a volume, many of them ramps, are left out for Belgium and the Netherlands
roads|injury_crashes, fatal_crashes|crashes with a place on the road in all years of the source together: 9 years in Belgium (2017 to 2025), 10 in the Netherlands (2016 to 2025), not given for Germany. The Dutch numbers leave out crashes at junctions
roads|bridges|Belgium: bridges on, over or under the road. Germany: bridges that carry the road
roads|median_vehicles_per_day|median of the volumes along the road, in both directions, from the last year of each counting place
roads|volume_year|newest year among these volumes. In Belgium many are of 2010 to 2018
roads|main_speed_limit|speed limit in km/h on the longest part of the road
roads|mean_condition_mark, bridges_with_mark_3_0_or_worse, bridges_with_load_index_4_or_5|Germany: mean mark and numbers of bridges of the road, see condition_mark and load_index
main_roads_by_region|road_kind|motorway, regional road, provincial road, or state road, no motorway. Germany: only motorways
main_roads_by_region|directions|directions of travel that each section and its volume hold: one or both. Germany: both. Read it before two volumes are compared
main_roads_by_region|sections, length_km|number and total length of the sections of the road in the region that share no part with each other. Where a section holds one direction, the two carriageways are counted apart. Not every road is covered over its whole length
main_roads_by_region|sections_with_volume_2025|number of these sections with a volume for 2025. Values that the dataset marks as doubtful are left out
main_roads_by_region|lowest_volume_2025, median_volume_2025, highest_volume_2025|motor vehicles per day in 2025 over these sections, in the directions of the section. Counted, or modelled or derived by the road manager
main_roads_by_region|injury_YEAR|injury crashes on these sections in that year. The Dutch numbers leave out crashes at junctions
bridges_by_region|bridges|number of bridges in the list of the dataset, see rule 3 for the coverage
bridges_by_region|year_known, built_before_1950 and the next columns|bridges with a known year, and numbers per period. Not given for Belgium, where the year is known for few bridges
bridges_by_region|class_4_in_2026, class_5_in_2026|Flanders: structures in these classes in the list of 28 April 2026. They come from another source than the column bridges, so do not divide the two. Empty: the list does not cover the region
bridges_by_region|mark_known, mark_3_0_or_worse, mark_3_5_or_worse|Germany: bridges with a condition mark, and with a mark of 3.0 or 3.5 or worse
bridges_by_region|load_index_4, load_index_5|Germany: bridges with load index IV and V. The index is known for 87 percent of the bridges
bridges_by_region|restricted|bridges with a known restriction for traffic on at least one part. A 0 is no proof that there is none
lists of bridges|bridge_id|key of the bridge in the full dataset
lists of bridges|name|name in the source language. Spaces and some signs in names were changed
lists of bridges|crosses|what lies under the bridge
lists of bridges|road|number of the road on, under or beside the bridge
bridges_classes_4_and_5_be|condition_class|Flanders, list of 28 April 2026: 4 is poor, 5 is very poor. The list names only these two of five classes. For some structures works were done since the inspection
bridges_classes_4_and_5_be|road_above, road_below|A, B, N, R: number of the road. G: municipal road. W: waterway. S: railway. X: not explained in the source. 000 after G, W, S or X is not a road number
bridges_classes_4_and_5_be|works, works_year|works planned in the list. A question mark is that of the source
bridges_classes_4_and_5_be|restriction|given for a few structures only. Empty does not mean that there is no restriction
lists of bridges|year_built, length_m|building year and length in metres. Several parts of one bridge: values of the longest part
lists of bridges|condition_mark|Germany: mark of the owner from 1.0 (very good) to 4.0 (insufficient). Several parts of one bridge: the worst value
lists of bridges|load_index|Germany: from I to V. V is the largest gap to the required load level. Several parts of one bridge: the worst value
bridge_closures_be|dates_complete|yes when start and end are both known to the day
works_full_carriageway_be|periods_YEAR|number of recorded periods that start in that year and for which a whole carriageway was reserved, also planned ones. One site can have many periods. Periods without a road number (1,166) and periods with access for local traffic (288) are not counted. It is no proof that the road was closed
dangerous_points_2025_be|list|the road users for whom the list is made: all, or cyclists on or outside the regional cycle network
dangerous_points_2025_be|priority|score of the source
pavement_works_be|works_class|class of the pavement works. Works without a road number (17) are left out
pavement_works_be|days|calendar days, the first and the last day included
pavement_works_be|full_carriageway_closed|yes when the whole carriageway was reserved
all|nuts3|code of the region, see the table regions
all|lon, lat|longitude and latitude in degrees, WGS 84
all|empty cell|the source gives no value, or it does not apply. It does not mean zero
