# Terms of the sources and attribution

The files of this dataset hold records of the sources below. Each source keeps its own terms. When you reuse a file, name the holders of the sources that it holds. The field source_id of every record gives its source, and extract.py writes the list of the sources of an extract (sources.csv).

The joins, the cluster identifiers and the fields added in this dataset are under CC BY 4.0: name "Open road safety data for Belgium, the Netherlands and Germany", the version and the address of the repository.

All records were read from the sources on or before 26 December 2026. Fields were renamed, values were translated into English where the dictionary says so, coordinates were converted to WGS 84, and lines and outlines were simplified by up to 5 m (detour lines by up to 8 m, standard detour routes of motorways by up to 15 m).

| source_id | Source | Holder to name | Licence | Address |
|---|---|---|---|---|
| statbel_crashes | Geolocation of road traffic accidents 2017 to 2025 | Statbel | CC BY 4.0 | https://statbel.fgov.be/en/open-data/geolocation-road-traffic-accidents-2017-2025 |
| bron | Bestand geRegistreerde Ongevallen in Nederland (BRON) 2016 to 2025 | Rijkswaterstaat | CC0 | https://downloads.rijkswaterstaatdata.nl/bron/ |
| unfallatlas | Unfallatlas 2017 to 2025 | Statistical offices of the Federation and the Länder | Data licence Germany attribution 2.0 | https://www.opengeodata.nrw.de/produkte/transport_verkehr/unfallatlas/ |
| grb_knw | Grootschalig Referentiebestand, layer KNW, type overbrugging | Bron: Digitaal Vlaanderen | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://geo.api.vlaanderen.be/GRB/wfs |
| wegenregister | Wegenregister | Bron: Digitaal Vlaanderen | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://geo.api.vlaanderen.be/Wegenregister/wfs |
| mow_movable_bridges | Beweegbare bruggen | Bron: Departement Mobiliteit en Openbare Werken | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://geoserver.gis.cloud.mow.vlaanderen.be/geoserver/wfs |
| mow_fixed_bridges | Vaste bruggen | Bron: Departement Mobiliteit en Openbare Werken | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://geoserver.gis.cloud.mow.vlaanderen.be/geoserver/wfs |
| vp_bridge_condition | Annexes to the answers on written questions 615 (2019-2020), 1005 (2021-2022), 598 (2025-2026) and 1222 (2025-2026) on the condition of bridges | Bron: Vlaams Parlement | Gratis Open Data Licentie Vlaanderen | https://docs.vlaamsparlement.be/files/pfile?id=1548371 and https://docs.vlaamsparlement.be/files/pfile?id=2323964; questions 1005 and 598 by number in the search of https://www.vlaamsparlement.be |
| rws_kerngis_structures | KernGIS droog, structures | Rijkswaterstaat | CC0 | https://geo.rijkswaterstaat.nl/services/ogc/gdr/kerngis_droog/ows |
| rws_fis_bridges | Fairway information, bridges | Rijkswaterstaat | CC0 | https://geo.rijkswaterstaat.nl/services/ogc/gdr/fis_vnds/ows |
| rws_state_of_infrastructure | Staat van de Infrastructuur Rijkswaterstaat | Rijkswaterstaat | CC0 | https://geo.rijkswaterstaat.nl/services/ogc/gdr/staatvandeinfrastructuur_rws/ows |
| bast_bridges | Brückenstatistik | Bundesanstalt für Straßen- und Verkehrswesen, hosted by Esri Deutschland | CC BY 4.0 | https://www.bast.de/fokusbruecken |
| awv_works | Werf_Innames | Bron: Agentschap Wegen en Verkeer | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://www.vlaanderen.be/datavindplaats/catalogus/werf-werven |
| gipod | GIPOD, event stream of mobility hindrances | Bron: Digitaal Vlaanderen | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://gipod.api.vlaanderen.be/api/v1/ldes/mobility-hindrances |
| awv_local_detours | Werf_Lokale_omleidingen | Bron: Agentschap Wegen en Verkeer | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs |
| awv_standard_detours | Standaardomleidingen | Bron: Agentschap Wegen en Verkeer | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs |
| awv_loops | Waarden telposten | Agentschap Wegen en Verkeer, files of 2007 to 2016 | Gebruiksrecht Open Data Agentschap Wegen en Verkeer | https://wegenenverkeer.be/zakelijk/documenten |
| wallonia_projects | Réseau routier régional, projets | SPW Mobilité et Infrastructures | CC BY 4.0 | https://geoservices.wallonie.be/arcgis/rest/services/MOBILITE/RES_ROUTIER_PROJETS/MapServer |
| ndw_planned_works | Planned works and events | Nationaal Dataportaal Wegverkeer | CC0 1.0 (terms of use of the open data of NDW, read on 22 December 2026) | https://opendata.ndw.nu/ |
| awv_signs | Verkeersborden, signs C21, C23, C25, C27 and C29 | Bron: Agentschap Wegen en Verkeer and municipalities | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs |
| ndw_signs | Traffic signs, types C17 to C21 | Nationaal Dataportaal Wegverkeer | CC0 1.0 (terms of use of the open data of NDW, read on 22 December 2026) | https://opendata.ndw.nu/ |
| mow_dangerous_points | Gevaarlijke punten 2018 to 2025 | Bron: Departement Mobiliteit en Openbare Werken | Modellicentie voor gratis hergebruik Vlaanderen v1.0 (2018 to 2024), Gratis Open Data Licentie Vlaanderen (2025) | https://geoserver.gis.cloud.mow.vlaanderen.be/geoserver/wfs |
| awv_small_measures | Kleine verkeersveiligheidsingrepen | Bron: Agentschap Wegen en Verkeer | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs |
| compiled_bridge_closures | Dated closures and restrictions of bridges in Flanders (compiled/bridge_closures_flanders.csv) | Open road safety data for Belgium, the Netherlands and Germany. Each row names the pages of the bridge owners that its dates and texts were taken from | CC BY 4.0 for the compilation | https://github.com/sabaazdn73/open-road-safety-data-be-nl-de/blob/main/compiled/bridge_closures_flanders.csv |
| rws_surface_layer | KernGIS droog, surface layer | Rijkswaterstaat | CC0 | https://geo.rijkswaterstaat.nl/services/ogc/gdr/kerngis_droog/ows |
| awv_surface_layer_2019 | Toplagen | Bron: Agentschap Wegen en Verkeer | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs |
| verkeerscentrum | Traffic indicators, volume per segment and month | Bron: Vlaams Verkeerscentrum | Gratis Open Data Licentie Vlaanderen | https://indicatoren.verkeerscentrum.be |
| awv_telposten | Telposten | Bron: Agentschap Wegen en Verkeer | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs |
| flanders_major_roads_2021 | Belangrijke wegen met meer dan 3 miljoen voertuigpassages per jaar in kader van RL 2002/49/EG, referentiejaar 2021 | Bron: Departement Omgeving, Agentschap Wegen en Verkeer | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://metadata.vlaanderen.be/srv/dut/catalog.search#/metadata/aee99a80-8c38-5e4a-86e7-99d1fd4d4454 |
| wallonia_traffic | Données de comptage par section de route, 2024 and 2025 (only in the folder noncommercial) | Service public de Wallonie, Mobilité et Infrastructures, Trafiroutes | free use with the source named, for a use that is neither commercial nor advertising | https://trafiroutes.wallonie.be/trafiroutes/ficheinfo/59/ |
| telraam | Telraam LDES | Telraam | CC0 in the catalogue of the service, for Flanders; see the note on Telraam | https://ldes.telraam-api.net/measurements/by-time |
| rws_inweva | INWEVA 2012 to 2025 | Rijkswaterstaat | CC0 | https://downloads.rijkswaterstaatdata.nl/inweva/ |
| zuid_holland_counts | Traffic volumes on provincial roads | Provincie Zuid-Holland | public domain | https://geodata.zuid-holland.nl/geoserver/verkeer/wfs |
| nrw_census_2021 | Straßenverkehrszählung 2021 | Straßen.NRW | Data licence Germany Zero 2.0 | https://www.strassen.nrw.de/de/periodische-verkehrszaehlungen.html |
| bast_counts | Automatic traffic counts, series 2003 to 2025 | Bundesanstalt für Straßen- und Verkehrswesen | CC BY 4.0 | https://www.bast.de/DE/Themen/Digitales/HF_1/Massnahmen/verkehrszaehlung/zaehl_node.html |
| utrecht_counts | Verkeersintensiteiten, both directions, working day | Provincie Utrecht | Public Domain Mark | https://services.geodata-utrecht.nl/geoserver/v01_1_mobiliteit/wfs |
| flevoland_counts | Verkeersintensiteiten provinciale wegen Flevoland | Provincie Flevoland | CC0 | https://data.overheid.nl/dataset/49261-verkeersintensiteiten-provinciale-wegen-flevoland |
| overijssel_counts | Verkeersintensiteit op provinciale wegen (B22) | Provincie Overijssel | CC0 | https://services.geodataoverijssel.nl/geoserver/B22_wegen/wfs |
| zeeland_counts | Verkeerstellingen, points and road sections | Provincie Zeeland | CC0 | https://opengeodata.zeeland.nl/geoserver/Infra/wfs |
| rws_wkd | Wegkenmerkendatabase (WKD) on the national road database | Rijkswaterstaat | CC0 | https://downloads.rijkswaterstaatdata.nl/wkd/ |
| rws_weggeg | Weggegevens (WEGGEG): structures in and over the road, edge strips, overtaking bans | Rijkswaterstaat | CC0 | https://geo.rijkswaterstaat.nl/services/ogc/gdr/weggeg/ows |
| awv_speed | Afgeleide snelheidsregimes | Bron: Agentschap Wegen en Verkeer | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs |
| wallonia_network | Réseau routier régional: network, thematic networks, junctions and kilometre posts | SPW Mobilité et Infrastructures | CC BY 4.0 | https://geoservices.wallonie.be/arcgis/rest/services/MOBILITE/RES_ROUTIER_REGIONAL/MapServer |
| brussels_segments | Road segments of Brussels | Brussels Mobility | CC0 | https://data.mobility.brussels/geoserver/bm_network/wfs |
| awv_exceptional_transport | Networks for exceptional transport (motorways, 90 t, 120 t, crane 108 t) and for long goods vehicles (LZV) | Bron: Agentschap Wegen en Verkeer | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs |
| awv_cycle_paths | Fietspaden | Bron: Agentschap Wegen en Verkeer | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs |
| awv_cycle_path_condition | Staat van de fietspaden langs gewestwegen (2021) | Bron: Departement Mobiliteit en Openbare Werken | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://metadata.vlaanderen.be/srv/api/records/5174b07f-5567-4bff-a2ea-325c2b310575 |
| awv_barriers | Afschermende constructies | Bron: Agentschap Wegen en Verkeer | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs |
| awv_medians | Middenbermen | Bron: Agentschap Wegen en Verkeer | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs |
| awv_section_control | Trajectcontroles | Bron: Agentschap Wegen en Verkeer | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs |
| awv_reference_points | Referentiepunten | Bron: Agentschap Wegen en Verkeer | Modellicentie voor gratis hergebruik Vlaanderen v1.0 | https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs |
| zuid_holland_structures | Kunstwerken | Provincie Zuid-Holland | Public Domain Mark | https://geodata.zuid-holland.nl/geoserver/verkeer/wfs |
| zuid_holland_surface | Verharding | Provincie Zuid-Holland | Public Domain Mark | https://geodata.zuid-holland.nl/geoserver/verkeer/wfs |
| zuid_holland_barriers | Geleiderail | Provincie Zuid-Holland | Public Domain Mark | https://geodata.zuid-holland.nl/geoserver/verkeer/wfs |
| utrecht_structures | Assetdata kunstwerken | Provincie Utrecht | Public Domain Mark | https://services.geodata-utrecht.nl/geoserver/v01_2_1_Wegen_Assets/wfs |
| utrecht_surface | Assetdata verhardingen | Provincie Utrecht | Public Domain Mark | https://services.geodata-utrecht.nl/geoserver/v01_2_1_Wegen_Assets/wfs |
| brussels_signs | Traffic signs, types C21 to C29 | Brussels Mobility | CC0 | https://data.mobility.brussels/geoserver/bm_equipment/wfs |
| brussels_zaca | Crash concentration zones (ZACA), 2020 and 2021 and 2024 list | Brussels Mobility | CC0 | https://data.mobility.brussels/geoserver/bm_security/wfs |
| brussels_tunnels | Tunnel sections | Brussels Mobility | CC0 | https://data.mobility.brussels/geoserver/bm_network/wfs |
| nilu_adt | Modelled Light and Heavy duty Annual Daily Traffic on all European roads | Markelj, Grythe, Schneider, Mijling and Lopez-Aparicio (2026) | CC BY 4.0 | https://doi.org/10.5281/zenodo.22638377 |

## Licences in short

- CC0 and public domain: no conditions.
- CC BY 4.0: name the holder and the licence, and say that the data were changed.
- Data licence Germany attribution 2.0 (dl-de/by-2-0): name the holder and the licence, with a note that the data were changed. Text: https://www.govdata.de/dl-de/by-2-0
- Data licence Germany Zero 2.0 (dl-de/zero-2-0): no conditions. Text: https://www.govdata.de/dl-de/zero-2-0
- Modellicentie voor gratis hergebruik (Flanders) and Gratis Open Data Licentie Vlaanderen: reuse for any lawful purpose, including copying, passing on, publishing, adapting and commercial use, with the source named: "Bron: <holder>" and where possible the date or year of the data (articles 3 and 4 of the licence, read on 22 December 2026). The licence of each layer is in the Flemish metadata catalogue, https://metadata.vlaanderen.be
- Open data of Agentschap Wegen en Verkeer (Gebruiksrecht Open Data Agentschap Wegen en Verkeer): datasets, defined as a data file or a report, may be copied, published, passed on, adapted and used commercially. Name "Agentschap Wegen en Verkeer" and the date of the last update, and give no impression of an official status. Terms: https://wegenenverkeer.be/gebruiksrecht (read on 22 December 2026). The open data page of the agency (https://wegenenverkeer.be/open-data) names its documents page as the place of its datasets; the files "Waarden telposten" are on that page.

- Vlaams Parlement: the data of the parliament are free to reuse under the Gratis Open Data Licentie Vlaanderen, with the parliament named as source. Terms: https://www.vlaamsparlement.be/nl/parlementair-werk/dossiers/dossiers/open-data (read on 25 December 2026).
- Telraam: The holder gives two statements. The catalogue entry of the LDES service, from which the values were read, says CC0 and describes the data as traffic measurements in Flanders. The questions and answers on the website of the holder say that all data of Telraam are CC BY-NC. 1,031 of the 2,419 places in count_sites and 882 of the 2,100 rows of street_counts lie outside Flanders (nuts3 does not start with BE2). Treat these rows as CC BY-NC: name Telraam and do not use them commercially, unless the holder agrees.
- Trafiroutes (Service public de Wallonie): the site permits the free use of its figures with the source named, when the use is neither commercial nor advertising (page Mentions légales, read on 25 December 2026). This holds for the two files in [noncommercial/](noncommercial/README.md) and for no other file. If your work is commercial, leave that folder out or ask the holder.

This list is a summary for convenience. The text of each licence on the page of the holder is what counts.

## Regions

The region code of each record (field nuts3) was set with the NUTS 2024 borders of Eurostat GISCO. The codes and names are in the files. The outlines are not: the right to use them is not transferable. The map shows simplified outlines with the notice "(c) EuroGeographics for the administrative boundaries". Fetch the outlines from https://ec.europa.eu/eurostat/web/gisco/geodata/statistical-units
