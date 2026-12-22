# Source files that the build scripts read

The scripts in code/ read the source files from the folder raw/ (or the folder named in the variable RAW). The files themselves are not in this repository: fetch them from the addresses in CATALOGUE.csv, with `python code/refresh.py --get` where a script can do it. The paths below are the ones used for the release of 22 December 2026. A file name with a date is a snapshot of that day.

| Script | File under raw/ |
|---|---|
| bridges.py | raw_be_nl_de/nl_rws/nl_rws_state_of_infrastructure_and_bridges_*.json |
| bridges.py | raw_be_nl_de/be_grb/be_flanders_grb_bridges_and_municipalities_2026-12-22.json |
| bridges.py | raw_be_nl_de/be_grb/roads_at_bridges.csv |
| bridges.py | raw_be_nl_de/be_mow/be_mow_points_bridges_2026-12-22.json |
| bridges.py | raw_be_nl_de/be_vr2021/condition_classes_41_structures_july_2021.csv |
| bridges.py | raw_be_nl_de/be_wallonia/be_wallonia_structures_and_projects_2026-12-22.json |
| bridges.py | raw_be_nl_de/nl_rws/kunstwerken_vlakken.csv |
| bridges.py | raw_be_nl_de/nl_rws/nl_rws_state_of_infrastructure_and_bridges_2026-12-22.json |
| bridges.py | raw_be_nl_de/de_bast_bridges/de_bridges_bast_esri_2026-11.json |
| clusters_roads.py | map/be_awv_beheersegmenten.csv |
| common.py | boundaries/nuts3_2024_be_de_nl_lu.geojson |
| region_groups.py | boundaries/NUTS_AT_2024.csv (names of all NUTS levels, from https://gisco-services.ec.europa.eu/distribution/v2/nuts/csv/) |
| counts.py | awv_counts_2007_2016/telposten_hourly_2007_2016.csv |
| counts.py | awv_counts_2007_2016/telposten_locations.csv |
| counts.py | verkeerscentrum_2013_2026/raw/verkeerscentrum_volume_segments_month_2013_2026.json |
| counts.py | straatvinken_2019_2026/raw/*.xls |
| counts.py | map/telraam_be_nl_de_2026-10.json |
| counts.py | map/nl_inweva_2025_weekday_mean.json |
| counts.py | map/nl_zuid_holland_meetvakken_2010_2025.csv |
| counts.py | map/zh_map.json |
| counts.py | map/nrw_map.json |
| crashes.py | map/detail/crashes.json |
| crashes.py | statbel_crashes_geolocated/unzipped/opendata_map_2017-2025.txt |
| crashes.py | map/be_awv_beheersegmenten.csv |
| crashes.py | raw_be_nl_de/nl_bron/01-01-2016_31-12-2025.zip |
| crashes.py | raw_be_nl_de/de_unfallatlas/*.zip |
| gipod.py | raw_be_nl_de/be_gipod/gipod_hindrances_*.json* |
| other_tables.py | raw_be_nl_de/be_awv_flanders/Verkeersborden_C21_C23_C24_C25_C27_C29.csv |
| other_tables.py | raw_be_nl_de/nl_ndw/nl_signs_weight_height_width_length.csv |
| other_tables.py | raw_be_nl_de/be_mow/be_mow_points_bridges_2026-12-22.json |
| other_tables.py | raw_be_nl_de/nl_rws/nl_rws_deklaag_surface_layer_2026-12-22.json |
| other_tables.py | pavement_limburg/raw/Toplagen.zip |
| other_tables.py | pavement_limburg/raw/Werf_Lokale_omleidingen.zip |
| other_tables.py | raw_be_nl_de/be_awv_flanders/Standaardomleidingen.csv |
| roads_at_bridges.py | raw_be_nl_de/be_grb/be_flanders_grb_bridges_and_municipalities_2026-12-22.json |
| roads_at_bridges.py | wegenregister/Wegenregister_Wegsegment_WFS_2026-12-16.geojson.gz |
| roads_at_bridges.py | map/be_awv_beheersegmenten.csv |
| roads_at_bridges.py | raw_be_nl_de/be_grb/roads_at_bridges.csv |
| works.py | raw_be_nl_de/be_awv_flanders/Werf_Innames_part*.csv |
| works.py | raw_be_nl_de/be_wallonia/be_wallonia_structures_and_projects_2026-12-22.json |
| works.py | raw_be_nl_de/nl_ndw/planningsfeed_wegwerkzaamheden_en_evenementen.xml.gz |
| works.py | raw_be_nl_de/de_autobahn/de_autobahn_works_closures_2026-12-22.json |

The rebuild from the source files was run on one machine. It has not been repeated on a second machine yet.
