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

## Files of version 1.4.0

These files are in raw/added_2026_12/. The addresses are those from which the files were downloaded on 24 December 2026.

| Script | File under raw/added_2026_12/ | Address |
|---|---|---|
| add_counts.py | Zeitreihe.csv | https://www.bast.de/DE/Themen/Digitales/HF_1/Massnahmen/verkehrszaehlung/Daten/2025_1/Jawe2025.csv?view=renderTcDataExportCSVAlleJahre (the site can show a check for people; the meaning of the fields is in the PDF on https://www.bast.de/DE/Themen/Digitales/HF_1/Massnahmen/verkehrszaehlung/zaehl_node.html) |
| add_counts.py | Intensiteiten_beide_richtingen_weekdag.csv | https://services.geodata-utrecht.nl/geoserver/v01_1_mobiliteit/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=v01_1_mobiliteit:Intensiteiten_beide_richtingen_weekdag |
| add_counts.py | verkeersintensiteit_etmaal_weekdag.csv, telpunten.csv | the two download links on https://data.overheid.nl/dataset/49261-verkeersintensiteiten-provinciale-wegen-flevoland |
| add_counts.py | B22_Verkeersintensiteit_op_provinciale_wegen.csv | https://services.geodataoverijssel.nl/geoserver/B22_wegen/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=B22_wegen:B22_Verkeersintensiteit_op_provinciale_wegen |
| add_counts.py | geocst_vrkteljarvpn.csv, geocst_vrktellinjarvln.csv | https://opengeodata.zeeland.nl/geoserver/Infra/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=Infra: followed by the name of the file |
| add_points.py | traffic_signs.csv | https://data.mobility.brussels/geoserver/bm_equipment/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=bm_equipment:traffic_signs |
| add_points.py | zaca_2020_2021.csv, zaca_2024.csv | https://data.mobility.brussels/geoserver/bm_security/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=bm_security: followed by the name of the file |
| add_points.py | ABS_W_VERHARDING.csv | https://geodata.zuid-holland.nl/geoserver/verkeer/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=verkeer:ABS_W_VERHARDING |
| add_points.py | Assetdata_Verhardingen.csv | https://services.geodata-utrecht.nl/geoserver/v01_2_1_Wegen_Assets/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=v01_2_1_Wegen_Assets:Assetdata_Verhardingen |
| add_roads.py | wkd/Snelheden.gpkg | https://downloads.rijkswaterstaatdata.nl/wkd/geogegevens/Geopackage/Maximum%20snelheden/01-12-2026.zip |
| add_roads.py | wkd/WKD_WEG_CATV2.gpkg | https://downloads.rijkswaterstaatdata.nl/wkd/geogegevens/Geopackage/Wegcategorisering/01-12-2026.zip |
| add_roads.py | wkd/WKD_WEGBRDTV2.gpkg | https://downloads.rijkswaterstaatdata.nl/wkd/geogegevens/Geopackage/Wegbreedte/01-12-2025.zip |
| add_roads.py | wkd/WKD_KOM_BORDEN.gpkg | https://downloads.rijkswaterstaatdata.nl/wkd/geogegevens/Geopackage/Komgrenzen/01-12-2026.zip |
| add_roads.py | wkd/WKD_RIJ_DG_STR.gpkg | https://downloads.rijkswaterstaatdata.nl/wkd/geogegevens/Geopackage/Rijstroken/01-01-2026.zip |
| add_roads.py | wkd/WKD_LASTBPV2.gpkg, WKD_ASLASTBPV2.gpkg, WKD_HOOGTEBPV2.gpkg, WKD_LENGTEBPV2.gpkg | https://downloads.rijkswaterstaatdata.nl/wkd/geogegevens/Geopackage/ folders Lastbeperkingen, Aslastbeperkingen, Hoogtebeperkingen and Lengtebeperkingen, 01-12-2026.zip |
| add_roads.py | wkd/WKD_WEGVRSMLV2.gpkg | https://downloads.rijkswaterstaatdata.nl/wkd/geogegevens/Geopackage/Wegversmallingen/01-12-2026.zip |
| add_roads.py | wkd/WKD_MBERMBRV2.gpkg, wkd/WKD_GLDRAILSv2.gpkg | https://downloads.rijkswaterstaatdata.nl/wkd/geogegevens/Geopackage/ folders Middenbermbreedte and Geleiderails, 01-01-2026.zip |
| add_roads.py | brr_segments_speed.csv | https://data.mobility.brussels/geoserver/bm_network/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=bm_network:brr_segments_speed |
| add_roads.py, add_network.py | awv_speed_cycle_refs_2026-12-24.json | layers awv:Afgeleide_snelheidsregimes, awv:Fietspaden and awv:Referentiepunten of https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs, read in slices of at most 50,000 rows and kept as the fields that the scripts name |
| add_network.py | awv_layers_2026-12-24.json | layers Uitzonderlijk_vervoer_klasse_autosnelwegen, _90t, _120t, _kraan_108t, LZV_trajecten, Middenbermen, Afschermende_constructies and Trajectcontroles of the same service |
| add_network.py | be_cycle_path_condition_2021.json | layers of the record https://metadata.vlaanderen.be/srv/api/records/5174b07f-5567-4bff-a2ea-325c2b310575 |
| add_roads.py, add_network.py | wallonia_network_2026-12-24.json | layers 4 to 6 and 2 of https://geoservices.wallonie.be/arcgis/rest/services/MOBILITE/RES_ROUTIER_REGIONAL/MapServer, and the services RES_ROUTIER_REGIONAL_THEMATIQUE (4, 8, 11, 14, 17 to 20) and RES_ROUTIER_REGIONAL_PMQ (2, 4, 5, 7) beside it |
| add_network.py | weggeg_2026-12-24.json | layers kunstinweg_kenmerk, kunstoverweg_kenmerk, inhaalverboden_kenmerk and kantstroken_kenmerk of https://geo.rijkswaterstaat.nl/services/ogc/gdr/weggeg/ows |
| add_network.py | ABS_W_KUNSTWERKEN.csv, ABS_W_GELEIDERAIL.csv | https://geodata.zuid-holland.nl/geoserver/verkeer/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=verkeer: followed by the name of the file |
| add_network.py | Assetdata_Kunstwerken.csv | https://services.geodata-utrecht.nl/geoserver/v01_2_1_Wegen_Assets/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=v01_2_1_Wegen_Assets:Assetdata_Kunstwerken |
| add_network.py | Tunnelsections.csv | https://data.mobility.brussels/geoserver/bm_network/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=bm_network:Tunnelsections |

The steps add_counts.py and add_points.py read a table, take out the rows of their own sources and add them again, so they can run on the published files without the older source files.

The rebuild from the source files was run on one machine. It has not been repeated on a second machine yet.

## Files read in addition since version 1.5.0

| Script | File under raw/ | Note |
|---|---|---|
| bridges.py | added_2026_12/Brueckenstatistik-csv.csv | https://www.bast.de/fokusbruecken (Brückenstatistik, csv file, "Stand: März 2026", 52,625 parts, CC BY 4.0, downloaded on 24 December 2026) |
| outlines.py | raw_be_nl_de/nl_rws/kunstwerken_vlakken.csv | read by bridges.py, clusters_bridges.py and add_network.py |
| outlines.py | raw_be_nl_de/be_grb/be_flanders_grb_bridges_and_municipalities_2026-12-22.json | read by clusters_bridges.py |
| clusters_bridges.py | compiled/bridge_codes_1.4.0.parquet | part of this dataset: the cluster code of each bridge record in version 1.4.0. The script needs it to keep the codes |
| crashes.py | nilu_adt_2026/belgium.parquet | distance of a point to the nearest road, for the points that stand for a municipality |
| crashes.py | raw_be_nl_de/be_grb/be_flanders_grb_bridges_and_municipalities_2026-12-22.json | outlines of the municipalities of Flanders |
| crashes.py | raw_be_nl_de/nl_bron/01-01-2016_31-12-2025.zip, also Netwerkgegevens/lijnlocaties.txt | length of the road segments |
| add_roads.py | wegenregister/Wegenregister_Wegsegment_WFS_2026-12-16.geojson.gz | class and category of the segments |
| modelled_against_counts.py | nilu_adt_2026/belgium.parquet and netherlands.parquet | |
| network.py | nilu_adt_2026/belgium.parquet, netherlands.parquet and germany.parquet | |
| other_tables.py | raw_be_nl_de/be_awv_flanders/KleineVerkeersveiligheidsingrepen_*.csv | |
| other_tables.py | raw_be_nl_de/be_awv_flanders/Werf_Innames_part*.csv | key of the works period of each detour line |

## Files read in addition since version 1.6.0

| Script | File under raw/ | Address |
|---|---|---|
| clusters_bridges.py | compiled/bridge_codes_1.5.0.parquet | part of this dataset: the codes that were new in version 1.5.0 |
| add_inweva.py | added_2026_12/inweva/INWEVA_2012.zip to INWEVA_2025.zip | https://downloads.rijkswaterstaatdata.nl/inweva/ (14 files, 868 MB, CC0, downloaded on 24 December 2026). All 14 files are needed; refresh.py --get rws_inweva fetches the newest one only |

All tables of versions 1.5.0 and 1.6.0 were computed again from the source files, the road links of the three countries included. other_tables.py reads data/works/BE.parquet, so it runs after works.py.

## Files read in addition since version 1.7.0

| Script | File under raw/ | Address |
|---|---|---|
| add_ramps.py | raw_be_nl_de/be_verkeerscentrum_ramps/verkeerscentrum_segments_ramps_2012_2026.json.gz | https://indicatoren.verkeerscentrum.be, indicator Verkeersvolume, all days, 0 to 24 h, road categories 1, 2 and 3, vehicle classes 6 and 7, one request per month (read on 25 December 2026) |
| add_ramps.py | raw_be_nl_de/be_awv_telposten_2018/telposten.geojson and 57 files publicatie_*.csv.gz | layer awv:Telposten of https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs. The field Publicatie of each post gives the address of its count file (read on 25 December 2026) |
| add_volumes.py | raw_be_nl_de/be_major_roads_noise_2021/hh_belangrijke_wegen_2021.zip, unpacked | https://dataplatform.omgeving.vlaanderen.be/public/mercatornet/hh_belangrijke_wegen_2021 (geopackage, published on 24 August 2026, read on 25 December 2026) |
| add_volumes.py | raw_be_nl_de/be_wallonia_traffic/344_2443_Rapport_Trafic_2024_avec_ID_Segments.xlsx and 348_Trafic_2025.xlsx | the two workbooks on https://trafiroutes.wallonie.be/trafiroutes/ficheinfo/59/ (read on 25 December 2026) |
| add_condition.py | compiled/bridge_condition_flanders.csv | part of this dataset, read from https://docs.vlaamsparlement.be/files/pfile?id=1548371 (classes of April 2020) and https://docs.vlaamsparlement.be/files/pfile?id=2323964 (classes 4 and 5 of April 2026) |

The tables of version 1.6.0 were not computed again for version 1.7.0. count_sites and counts of Belgium were extended, and every count of version 1.6.0 was compared with the new file: none changed. In count_sites the fields values, first_year and last_year follow the longer series of eight places.
