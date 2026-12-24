# Tables

Version 1.4.0. A table exists only for the countries that are named. The first number is the number of rows, the second the size of the file.

| Table | Files | Key |
|---|---|---|
| bridge_closures | BE 15 rows, less than 0.1 MB | closure_id |
| bridges | BE 6,388 rows, 0.3 MB; DE 54,317 rows, 3.3 MB; NL 9,605 rows, 0.4 MB | bridge_id |
| count_sites | BE 3,936 rows, 0.1 MB; DE 13,340 rows, 0.4 MB; NL 5,477 rows, 0.2 MB | site_id |
| counts | BE 332,075 rows, 1.2 MB; DE 86,670 rows, 0.5 MB; NL 21,038 rows, 0.1 MB | site_id |
| counts_hourly | BE 29,244 rows, 1.4 MB | site_id |
| crashes | BE 326,515 rows, 8.2 MB; DE 2,219,353 rows, 63.9 MB; NL 1,237,603 rows, 27.4 MB | crash_id |
| cycle_path_condition | BE 136,062 rows, 4.0 MB | section_id |
| cycle_paths | BE 60,229 rows, 2.0 MB | path_id |
| dangerous_points | BE 2,853 rows, 0.1 MB | point_id |
| detours | BE 22,860 rows, 5.8 MB | detour_id |
| limit_signs | BE 14,579 rows, 0.6 MB; NL 15,934 rows, 0.7 MB | sign_id |
| links | BE 390,889 rows, 10.5 MB; DE 3,290,486 rows, 87.2 MB; NL 675,706 rows, 17.9 MB | link_id |
| pavement_surface | BE 23,236 rows, 0.6 MB; NL 192,452 rows, 5.0 MB | surface_id |
| pavement_works | BE 839 rows, 0.1 MB | pavement_work_id |
| reference_points | BE 93,644 rows, 2.3 MB | point_id |
| road_features | BE 45,100 rows, 1.4 MB; NL 18,913 rows, 0.6 MB | feature_id |
| road_segments | BE 562,481 rows, 11.0 MB; NL 1,676,590 rows, 35.2 MB | segment_id |
| safety_measures | BE 888 rows, less than 0.1 MB | measure_id |
| structures | BE 191 rows, less than 0.1 MB; NL 8,372 rows, 0.4 MB | structure_id |
| transport_routes | BE 111,043 rows, 2.3 MB | route_id |
| works | BE 752,876 rows, 53.1 MB; DE 0 rows, less than 0.1 MB; NL 9,231 rows, 0.7 MB | work_id |
| clusters/bridge_members | BE 124,099 rows, 0.8 MB; DE 242,075 rows, 2.1 MB; NL 247,699 rows, 1.6 MB | cluster_id, table, record_id |
| clusters/bridges | BE 5,739 rows, 0.3 MB; DE 41,499 rows, 3.0 MB; NL 7,797 rows, 0.4 MB | cluster_id |
| clusters/roads | BE 822 rows, less than 0.1 MB; DE 512 rows, less than 0.1 MB; NL 584 rows, less than 0.1 MB | road |
| clusters/works_sites | BE 603,084 rows, 17.9 MB | site_key |

Joins:

- crashes.link_id is links.link_id. counts.site_id is count_sites.site_id. works.site_key is the key of clusters/works_sites.
- transport_routes.segment_id is road_segments.segment_id (Flanders).
- bridge_members gives the records of a bridge: cluster_id, table, record_id, relation, distance_m, theme.
- link_id (traffic model) and segment_id (road register) are different networks. They join only by place.
- Do not add the rows of structures to those of bridges: one structure can be in both.
