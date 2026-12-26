# Structure of the data

How the tables are built, what one row is in each of them, how the records are joined, and how regions and roads are named. The fields are in [DATA_DICTIONARY.md](DATA_DICTIONARY.md), the values that a class can take in [code_lists.csv](code_lists.csv).

Contents: [From the sources to the tables](#from-the-sources-to-the-tables), [Tables](#tables), [Pavement and road safety records](#pavement-and-road-safety-records), [Clusters](#clusters), [Regions](#regions), [How a road number is written](#how-a-road-number-is-written), [Periods and counts](#periods-and-counts), [Where the files are stored](#where-the-files-are-stored)

## From the sources to the tables

```
61 sources (CATALOGUE.csv)
        |  code/bridges.py, crashes.py, works.py, gipod.py, counts.py, network.py, other_tables.py, add_reference_points.py,
        |  add_roads.py, add_points.py, add_counts.py, add_ramps.py, add_inweva.py, add_network.py, add_volumes.py, add_condition.py,
        |  add_works.py, add_detours.py, add_surface.py, add_places.py, add_bridge_places.py, add_crash_fields.py, add_loops.py, add_directions.py,
        |  add_traffic.py, add_street_counts.py, add_segment_fields.py, add_stretches.py, add_signs.py, add_bridge_values.py, add_links.py, add_labels.py,
        |  add_screening.py (methods that METHODS.md compares and tests);
        |  outlines.py reads the outlines of bridges
        v
32 tables, one Parquet file per table and country        data/<table>/<BE|NL|DE>.parquet
   same fields, same order and same types in each country (code/harmonise.py)
   every record has: country, region (NUTS 2024 level 3), longitude, latitude and source_id; bridges: source_key
   apart from counts, counts_hourly, traffic_loads, crash_segments, count_site_segments and section_volume_segments, which take their
   place from count_sites, crashes or road_segments, and crashes, links, crash_segments, count_site_segments and
   section_volume_segments, which have no source_id
        |  code/clusters_bridges.py, works_sites.py, clusters_roads.py
        v
clusters: all records that belong to one object           clusters/
   bridges_<country>         one row per bridge or other structure, with the best value of every source
   bridge_members_<country>  every record of that bridge, with the rule and the distance of the relation
   bridge_codes_1.4_to_1.5   codes of version 1.4.0 that changed, with the new code and the reason
   works_sites_BE            one row per works site in Belgium with a closure or narrowed lanes that ends in 2017 or later, with these periods
   roads_<country>           one row per numbered road
   bridge_segments_BE        one row per bridge outline of Flanders and road segment that meets it
        |  code/regions.py, map_packs.py
        v
regions: data/regions.csv (records per region)   and   the map in docs/

noncommercial/: volumes on the regional roads of Wallonia. Other terms, so in no table, cluster or map
```

## Tables

| Table | One row is | Key |
|---|---|---|
| bridges | a record of a source: a bridge, a part of a bridge or another structure | bridge_id |
| works | a work, a road and a period | work_id |
| crashes | a crash. Belgium and Germany: injury crashes. Netherlands: all registered crashes | crash_id |
| count_sites | a counting place | site_id |
| counts | a count value in long form (place, year, month or day, quantity) | site_id, year, month, day, quantity, period |
| counts_hourly | a mean per hour of the day and day type: permanent loops of AWV, 2007 to 2016, and sections of INWEVA in 2025 | site_id, year, day_type |
| traffic_per_year | a counting place and a year, with one volume per day, the heavy vehicles, the directions and what to look at before use | site_id and year |
| traffic_loads | a permanent counter of BASt and a year: lanes, directions, classes of lorries, axle passages, design hour (Germany) | site_id and year |
| section_volumes | a section of a main road of Flanders with one yearly volume (both directions together on a main carriageway, see the field directions), reference year 2021 | volume_id |
| section_volume_segments | a road segment along such a section, with the rule and the share of the segment | volume_id and segment_id |
| street_counts | a sensor of Telraam: volumes from 7:00 to 19:00 per kind of day and the V85 of the cars, 19 days in 2026 | site_id |
| links | a road link with modelled traffic and the number of crashes on it | link_id |
| crash_segments | a crash with its road segment and junction, the rule of the join and whether it is certain | crash_id |
| road_sections | a section of a main road with one volume: length, speed limit, lanes, width, how its extent is known | section_id |
| road_section_years | such a section and a year: volume and crashes, years without a crash included | section_id and year |
| road_section_segments | a road segment (Germany: a link of the modelled network) of such a section | section_id and segment_id or link_id |
| road_junctions | a junction with three or more legs: roads, speed limits, roundabout, crashes | junction_id |
| count_site_segments | a counting place and a road segment to which it belongs | site_id and segment_id |
| bridge_outlines | the outline of a bridge as a line in WGS 84 | bridge_id |
| bridge_condition | a structure of the Flemish administration with its condition class of 2020, for West Flanders of 2022 and, if poor or very poor, of 2026, and the action of the list of priorities of 2025 | condition_id |
| bridge_segments_BE (in clusters/) | a road segment that meets the outline of a bridge in Flanders | bridge_id and segment_id |
| limit_signs | a sign that limits mass, axle load, height, width or length | sign_id |
| traffic_signs | a traffic sign of the Netherlands on priority, speed, crossing, warning, cycle path, built-up area or roundabout | sign_id |
| pavement_surface | a section with one surface layer | surface_id |
| detours | a detour line of works in Flanders or the Netherlands, or a standard detour of a motorway in Flanders | detour_id |
| dangerous_points | a place on an official list of Flanders or Brussels | point_id |
| safety_measures | a small safety measure of AWV | measure_id |
| bridge_closures | a dated closure or restriction of a bridge in Flanders, compiled from the pages of the owners (15 bridges) | closure_id |
| pavement_works | a period of pavement works of AWV in the province of Limburg, with a class (839 rows) | pavement_work_id |
| road_segments | a road segment with speed limit, width, lanes, limits of mass and size | segment_id |
| road_stretches | a stretch of a state road of the Netherlands with one number of lanes, one speed limit or one surface | stretch_id |
| transport_routes | a segment of a network for exceptional transport, cranes or long goods vehicles in Flanders or Wallonia, with the largest mass and size | route_id |
| cycle_paths | a section of the inventory of cycle paths along regional roads of Flanders | path_id |
| cycle_path_condition | a section with an evenness class or a layout score (Flanders, 2015 to 2021) | section_id |
| road_features | a barrier, median, junction, crossing, hard shoulder or other object along the road | feature_id |
| structures | a structure in the list of a road authority, with the nearest bridge cluster | structure_id |
| reference_points | a kilometre post of a regional road of Flanders or Wallonia | point_id |

All fields, with the share of filled cells per country, are in [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## Pavement and road safety records

- Pavement works: rows of the table works with the field kind equal to "pavement" (18,593 records of AWV in Flanders, 2009 to 2026, and 1,070 projects of Wallonia). The field action separates construction or renewal, structural maintenance and repair. The fields closure, closed_direction, lanes_open and detour say what was closed, and road_code, direction, km_from and km_to say where. The kind follows the type of the source; kind_from_text names 802 more records of AWV of kind other whose text describes pavement works.
- Pavement surface: the table pavement_surface, with the type of the surface (Flanders; the layer is called the archive of 2019, and its records were changed until November 2023), the type and date of laying (national roads of the Netherlands) and the type, the part of the road and, for Zuid-Holland, the year of laying (provincial roads of Zuid-Holland and Utrecht). Flanders: with road code, direction, kilometres, the day of the survey and the last works on the pavement. Netherlands: with road number and kilometre; state roads also with later surface treatments.
- Speed limits and layout: the table road_segments. For Flanders it holds the 530,652 segments for which AWV derives a speed limit from the signs. It also holds 82,807 other roads for motor vehicles of the road register (Wegenregister); 1,739 of them have the limit of their older number, the others none. Both have street, manager, type, class and nodes. Paths and unpaved roads without a limit have no row. Leave the 3,414 rows with replaced_by out where you count segments or add lengths: their road stands in the table under its newer number as well. Keep them for a join by segment_id. Lanes and width are given for the main roads of Flanders. For the Netherlands the table also holds width, lanes, built-up area, narrowings, medians, guard rails and limits of mass, axle load, height and length.
- Heavy transport: the table transport_routes, with the networks for 90 t, 120 t, cranes of 108 t and long goods vehicles. The field segment_id joins the Flemish rows to road_segments. The fields max_ are the limits of the network, segment_max_ those of the segment where the source names a stricter one, and wkt is the line. The table is not a permit.
- Cycle paths: the tables cycle_paths and cycle_path_condition. In both scores 1 is the best class.
- Along the road: the table road_features (safety barriers with their containment level where the source gives it, medians, section speed control, junctions, pedestrian crossings, hard shoulders, overtaking bans).
- Detours of works: the table detours, joined to the period of the works by work_id and to the site by site_key. 1,708 of the 22,860 Belgian lines belong to works that were cancelled (field works_cancelled). A line that serves several periods has one row for each of them. The 9,150 Dutch lines belong to the works in the feed of 22 December 2026.
- Dated closures of bridges: the table bridge_closures. Each row names the pages it was taken from, the bridge record and the cluster. Additions are welcome through an issue or a pull request on compiled/bridge_closures_flanders.csv.
- Pavement works by class: the table pavement_works (Limburg). Classes: renewal 376, local repair 297, combined with redesign or cycle path works 94, small block or concrete works 61, asphalt works of unknown kind 11.
- Road safety: injury crashes (crashes), the official lists of dangerous points of Flanders and of crash concentration zones of Brussels (dangerous_points) and the small safety measures of AWV (safety_measures).
- Traffic: one volume per counting place and year (traffic_per_year), the counting places and all counts behind it (count_sites, counts, counts_hourly), heavy traffic by class and axle passages of the German counters (traffic_loads), one yearly volume per section of the main roads of Flanders (section_volumes) and the modelled traffic per road link (links). For Wallonia: [noncommercial/](noncommercial/README.md).
- Condition of bridges in Flanders: the table bridge_condition. It has 2,825 structures, 2,649 of them with a class, and no damage per element. 574 structures are linked to a bridge of the clusters, 332 of them by a weaker rule (field link); the lists give no coordinates.

`python code/extract.py --region BE22 --out limburg` writes all of these tables for one region.

## Clusters

A bridge is recorded by several bodies, under different names and keys. The cluster files give every bridge one identifier (for example BR-BE-000181) and attach all records to it. One bridge in Belgium has records of 13 sources.

Rules of the join, in this order:

1. Identifier. Records with the same identifier of the source are one bridge. Germany: the parts of one structure number. Netherlands: the records with the same structure code of Rijkswaterstaat, at most 200 m apart. In Belgium the number of the administration joins the lists of movable and fixed bridges and the condition lists. The outlines of the reference map do not carry it.
2. Decks of one structure (Netherlands). Outlines at most 15 m apart whose codes name the same complex are one bridge. The complex numbers under 100 are junctions and locks with several different bridges; there the name must agree too. Outlines with the same name at most 60 m apart are joined when no code speaks against it.
3. Outline. A record of another list is attached to the outline at most 25 m away, or to one with the same name whose centre is at most 75 m away. In Belgium a road bridge of the waterway register is also attached to an outline up to 40 m away, when no other outline lies within that distance. Where no outline is known, a record is attached to the nearest bridge within 75 m. The kind is compared first: a rail, foot or cycle bridge is not joined with the road bridge beside it, and a tunnel is not joined with a bridge. The waterway register has one record per bridge, so a second record more than 5 m from the outline is taken as the bridge beside it.
4. Distance from the centre point of the bridge: 60 m for works on a structure, 100 m for crashes and limit signs, 200 m for dangerous points, 1 km for the nearest count with a volume per day, 300 m for the nearest short count.
5. Road links. The links of the traffic model that are marked as a bridge and lie at the bridge are stored, with the crashes on these links.

German groups of one structure number whose parts lie more than 150 m from their common centre are split by distance (single linkage at 200 m). The field structure_number keeps the parts together. The field complex_id joins neighbouring bridges that belong together, for example the two decks of a motorway crossing.

Bridge codes are kept between versions. Since version 1.5.0, 768 codes of version 1.4.0 are not used any more, because decks were joined or records were attached to another bridge, and they are not given to another bridge. [clusters/bridge_codes_1.4_to_1.5.csv](clusters/bridge_codes_1.4_to_1.5.csv) names the new code and the reason (still_used is no). It also lists the codes that stay in use and lost a record to another code (still_used is yes).

Each row of bridge_members names the rule (field relation) and the distance, so that a user can apply a stricter rule.

| Table of the record | Value of relation | Meaning |
|---|---|---|
| bridges | own record | The first record of a cluster, or a record that belongs to no other one. A German cluster of parts of BASt has no such record: all its parts carry the relation same identifier |
| bridges | same identifier | Parts with the same structure number (Germany) |
| bridges | same structure code | Records with the same code of Rijkswaterstaat (Netherlands) |
| bridges | deck or part of the same structure, within 15 m | Outlines of the same complex (Netherlands) |
| bridges | same complex, within 100 m of the outline | A record of the state of the infrastructure whose own code has no outline |
| bridges | same name within 60 m | Outlines with the same name, with centres at most 60 m apart or outlines that touch (Netherlands) |
| bridges | within 25 m of the outline | A record of another list, attached to the outline (Belgium, Netherlands) |
| bridges | the only outline within 40 m | A road bridge of the waterway register whose point lies 25 to 40 m from the only outline near it (Belgium, five records) |
| bridges | nearest within 75 m, nearest within 100 m | A record of another list, attached to the nearest bridge within this distance of the centre (75 m: also a record with the same name beside the outline; 100 m: state of the infrastructure to the waterway register, over 40 m only with the same name) |
| works | works on a structure, within 60 m | Works whose record names a structure |
| works | other works at the bridge, within 40 m | Other works at the place of the bridge |
| crashes, limit_signs | within 100 m | |
| dangerous_points, safety_measures | within 200 m | |
| count_sites | within 1000 m, 3 nearest | Counts with a volume per day |
| count_sites | within 300 m, 3 nearest | Short counts of one hour or twelve hours |
| pavement_surface | within 30 m | Without cycle paths, verges and other parts beside the carriageway |
| links | within 40 m | Road links of the traffic model that are marked as a bridge, by the middle of the link |
| links | line within 40 m, along the outline | Long links: the line passes within 40 m of the centre, and at least half of the link, or of the length of the outline, lies inside the outline (Belgium 133, Netherlands 227) |
| links | line within 20 m, class of the road fits | Germany, where no outline is known: the class of the road is that of the road on the bridge, and the link is at most ten times as long as the bridge (1,067) |
| links | line within 10 m | Bridges without an outline and without a class of the road (5, 76 and 117) |
| detours | same works site | Detour lines of works on the structure |
| bridge_condition | the rule of the field link | Structure of the condition lists (Belgium, 574) |
| bridge_closures | bridge named in the list | Dated closure (Belgium, 16) |

Two numbers describe crashes at a bridge, and they differ in meaning:

- crashes_injury_100m: injury crashes within 100 m of the centre point. These are crashes around the structure.
- crashes_injury_on_bridge_links: injury crashes on the road links of the bridge itself. The sum is 7% of the first number in Belgium and the Netherlands and 12% in Germany. The crashes belong to the link. A long link can pass several bridges and then counts at each of them, so do not add this field over bridges.

bridges_BE shows the classes of the condition lists in condition_class_2020, condition_class_2022 and condition_class_2026. They are not mixed with condition_value, because the scales differ. value_sources names the source of each value where more than one list holds the bridge. [clusters/bridge_segments_BE.parquet](clusters/bridge_segments_BE.parquet) leads from a bridge outline in Flanders to the segments of road_segments and transport_routes that meet it in plan.

## Regions

Every record has the code of its statistical region of NUTS 2024, level 3 (field nuts3): an arrondissement in Belgium, a COROP region in the Netherlands, a district (Kreis) in Germany. The code comes from the coordinates; for crashes of Belgium without coordinates it comes from the municipality. The first characters of the code give the larger areas, so one field serves every level.

| Level | Belgium | Netherlands | Germany | Example |
|---|---|---|---|---|
| 0 | country | country | country | BE |
| 1 | 3 regions | 4 groups of provinces | 16 states | BE2 Vlaams Gewest (Flanders) |
| 2 | 10 provinces and the Brussels region | 12 provinces | 38 government regions | BE22 Prov. Limburg (BE), NL42 Limburg (NL) |
| 3 | 44 arrondissements | 40 COROP regions | 400 districts | BE224 Arr. Hasselt |

- [data/regions.csv](data/regions.csv): the 484 regions of level 3, with name, the codes and names of levels 2 and 1, bounding box, area and the number of records of the main tables.
- [data/region_groups.csv](data/region_groups.csv): the 87 areas of levels 0, 1 and 2 with the same totals, and a column search_words with English and other common names (Flanders, Bavaria). These words help to find a region. They are not official names.
- Names are those of the table of Eurostat (GISCO, NUTS 2024). All 484 names of level 3 were compared with this table on 22 December 2026 and are equal.
- Two provinces are called Limburg: BE22 in Belgium and NL42 in the Netherlands. The city of Hasselt lies in the arrondissement BE224. A municipality is not a region of this dataset; use the search by point or by rectangle for a single town.
- The region of a crash comes from its coordinates and follows the borders of NUTS 2024. The field municipality of the Belgian crash table follows the municipalities of 2025. After a merger of municipalities the two can differ: the arrondissement of the municipality code differs from the region for 0.8% of the Belgian crashes.

## How a road number is written

**To find a road in any table, filter on country and road_label.** One number can be a road in each country, so country is needed.

| Country | road_label of | is written |
|---|---|---|
| Belgium | the N80, the motorway A13 (E313), the ring R4 | N80, A13, R4 |
| Netherlands | the A2, the N207 | 2, 207 |
| Germany | the A45, the B1 | A45, B1 |

European numbers are not in the tables: the E313 is the A13. extract.py and the map know the most used ones.

The field road keeps the text of the source, which differs from table to table:

- Flanders: N0800, or N0800001 and N0800002 for the two directions. bridge_condition writes N080 in road_above and road_below.
- Wallonia: N89, or N089031 in the road register.
- Netherlands, state roads: 002 in crashes and road_segments, A2 in count_sites, state road 2 in road_features and structures, national 002 in roads_NL. The road register gives a part of the N35 the number 835 and a part of the A29, with the Haringvlietbrug, the number 4, so crashes and volumes of these parts stand under two numbers.
- Germany: A45 in count_sites and roads_DE, A 45 in the field carries.

## Periods and counts

The numbers of bridges cannot be compared between countries, see [LIMITS.md](LIMITS.md). 1,315 Belgian crashes have only a point that stands for a whole municipality. Of the records of works in Belgium, 381,022 only narrow a lane.

Periods: crashes of Belgium 2017 to 2025, of the Netherlands 2016 to 2025, of Germany 2017 to 2025, without North Rhine-Westphalia for 2017 and 2018, Berlin for 2017, Thuringia for 2017 and 2018 and Mecklenburg-Vorpommern for 2017 to 2019. Works of Flanders from 2009 (AWV; two records start earlier) and from January 2021 (GIPOD) to December 2026. Works of the Netherlands: the records of 22 December 2026 only. Counts of the German permanent counters: 2003 to 2025. Volumes of the Dutch national roads: 2012 to 2025. Volumes of the Flemish motorways, ramps and interchanges: 2013 to November 2026, per month. The Belgian counting places include 431 places on interchanges, 980 on ramps and 27 posts for a ramp or a part of the lanes; the clusters do not use these and the map does not draw them (field road_part). The Dutch counting places include 14,320 sections of national roads: 7,052 on main carriageways and 7,268 on ramps, link roads, roundabouts and other parts. 5,627 of them are not in the network of 2025 any more. The clusters and the map use the main carriageways of 2025 only.

## Where the files are stored

The files are stored in this repository on GitHub, and each version is archived at Zenodo with a DOI. A reader needs no account and no key.

| What | Where | Size |
|---|---|---|
| Tables and clusters | data/ and clusters/ of the branch main, as Parquet files. Address of a file: https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/main/ followed by its path | about 490 MB, largest file 87 MB |
| Volumes of Wallonia, non-commercial use | noncommercial/ | 2.6 MB |
| Regions | data/regions.csv and data/region_groups.csv | below 0.1 MB |
| Map | docs/, served by GitHub Pages | about 77 MB, loaded per region |
