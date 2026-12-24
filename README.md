<img src="docs/banner.png" alt="Logo of the dataset: an arch bridge on pavement layers drawn as a data matrix. Open road safety data: Belgium, the Netherlands, Germany" width="100%">

# Open road safety data for Belgium, the Netherlands and Germany

Open records of bridges, road works, crashes, traffic counts, speed limits and road links from 58 sources, in tables with the same fields in each country and joined per bridge, per road and per region. The dataset is meant for researchers and engineers who work on roads, road safety, pavements and bridges.

Keywords: road safety, injury crashes, bridges, bridge condition, pavement, pavement works, road works, work zones, lane closures, detours, traffic counts, traffic volume, speed limits, exceptional transport, cycle paths, road network, Flanders, Wallonia, Brussels, Belgium, the Netherlands, Germany, North Rhine-Westphalia.

- Map: https://sabaazdn73.github.io/open-road-safety-data-be-nl-de/
- Files: 48 Parquet files in [data/](data) and [clusters/](clusters), about 376 MB, listed in [files.json](files.json)
- Fields: [DATA_DICTIONARY.md](DATA_DICTIONARY.md). Sources and licences: [CATALOGUE.csv](CATALOGUE.csv). Checks: [CHECKS.md](CHECKS.md)
- For AI agents: [use it with Claude, Codex, ChatGPT, Gemini, Cursor, GitHub Copilot and others](#with-your-own-assistant-or-agent). Files for agents: [AGENTS.md](AGENTS.md), [llms.txt](llms.txt), [files.json](files.json), [datapackage.json](datapackage.json)
- In Claude: the plugin [Open Road Safety Data: BE, NL, DE](#2-as-a-skill) is listed in the plugin directory since 24 December 2026, for Claude Code, Cowork and the Claude apps
- To add a source or report an error: [CONTRIBUTING.md](CONTRIBUTING.md). Changes per version: [CHANGELOG.md](CHANGELOG.md)

Version 1.4.0. The tables of version 1.3.0 hold data as of 22 December 2026; the 25 sources added with version 1.4.0 were read on 24 December 2026.

Archived at Zenodo. DOI of all versions, which always leads to the latest one: https://doi.org/10.5281/zenodo.25568485. DOI of version 1.4.0: https://doi.org/10.5281/zenodo.25608013.

## Why this dataset exists

I compiled this dataset while preparing a doctoral research proposal for Hasselt University. For the United States a joined open dataset of crashes, road networks and traffic volumes exists: ML4RoadSafety (Nippani et al., NeurIPS 2023 Datasets and Benchmarks, arXiv:2311.00164). For Belgium, and for Flanders in particular, I found the sources only as separate files, with different formats, keys and languages. A search on 22 December 2026 showed no joined open dataset. This is not proof that none exists.

I therefore joined the open sources that I could reach, added the Netherlands and Germany where the same kind of source is open, and publish the result. The aim is that a researcher can take the data of any place without repeating this work.

The dataset contains records and joins in space. It contains no safety analysis and no model.

## What is in it

| Content | Belgium | Netherlands | Germany |
|---|---|---|---|
| Bridges (one group per bridge) | 5,739 | 7,029 | 41,499 |
| Other structures (tunnels, underpasses, wildlife crossings) | none in the open sources | 768 | none in the source |
| Bridges with a condition mark | 44 | 0 | 39,937 |
| Records of bridges and parts of bridges | 6,388 | 9,605 | 54,317 |
| Crashes | 326,515 | 1,237,603 | 2,219,353 |
| of these, injury crashes with a location | 289,862 | 208,503 | 2,219,353 |
| Records of works and events | 752,876 | 9,231 | none |
| Counting places | 3,936 | 5,477 | 13,340 |
| Count values | 332,075 | 21,038 | 86,670 |
| Hourly means of permanent loops | 29,244 | none | none |
| Road segments with attributes (speed limit, width, lanes, limits) | 562,481 | 1,676,590 | none |
| Signs that limit mass or size | 14,579 | 15,934 | none found |
| Road links with modelled traffic | 390,889 | 675,706 | 3,290,486 |
| Pavement surface sections | 23,236 | 192,452 | none |
| Segments of networks for exceptional and long transport | 111,043 | none | none |
| Sections of cycle paths | 60,229 | none | none |
| Cycle path sections with evenness or layout class | 136,062 | none | none |
| Road features (barriers, medians, junctions, hard shoulders and others) | 45,100 | 18,913 | none |
| Structures in lists of road authorities, beside the table bridges | 191 | 8,372 | none |
| Kilometre posts | 93,644 | none | none |
| Detour lines | 22,860 | none | none |
| Dangerous points (official lists) | 2,853 | none | none |
| Small safety measures | 888 | none | none |

Periods: crashes of Belgium 2017 to 2025, of the Netherlands 2016 to 2025, of Germany 2017 to 2025 with a later start in some states. Works of Flanders from 2009 (AWV; two records start earlier) and from January 2021 (GIPOD) to December 2026. Works of the Netherlands: the records of 22 December 2026 only. Counts of the German permanent counters: 2003 to 2025.

## How the data are organised

```
58 open sources (CATALOGUE.csv)
        |  code/bridges.py, crashes.py, works.py, gipod.py, counts.py, network.py, other_tables.py,
        |  add_roads.py, add_points.py, add_counts.py, add_network.py
        v
21 tables, one Parquet file per table and country        data/<table>/<BE|NL|DE>.parquet
   same fields, same order and same types in each country (code/harmonise.py)
   every record has: country, region (NUTS 2024 level 3), longitude, latitude; all tables but crashes and links: source_id; bridges: source_key
        |  code/clusters_bridges.py, works_sites.py, clusters_roads.py
        v
clusters: all records that belong to one object           clusters/
   bridges_<country>         one row per bridge or other structure, with the best value of every source
   bridge_members_<country>  every record of that bridge, with the rule and the distance of the relation
   works_sites_BE            one row per works site in Belgium with a closure on the carriageway that ends in 2017 or later, with these periods
   roads_<country>           one row per numbered road
        |  code/regions.py, map_packs.py
        v
regions: data/regions.csv (records per region)   and   the map in docs/
```

### Tables

| Table | One row is | Key |
|---|---|---|
| bridges | a record of a source: a bridge, a part of a bridge or another structure | bridge_id |
| works | a work, a road and a period | work_id |
| crashes | a crash. Belgium and Germany: injury crashes. Netherlands: all registered crashes | crash_id |
| count_sites | a counting place | site_id |
| counts | a count value in long form (place, year, month or day, quantity) | site_id |
| counts_hourly | a mean per hour of the day and day type at a permanent loop of AWV, 2008 to 2016 | site_id |
| links | a road link with modelled traffic and the number of crashes on it | link_id |
| limit_signs | a sign that limits mass, axle load, height, width or length | sign_id |
| pavement_surface | a section with one surface layer | surface_id |
| detours | a detour line in Flanders | detour_id |
| dangerous_points | a place on an official list of Flanders or Brussels | point_id |
| safety_measures | a small safety measure of AWV | measure_id |
| bridge_closures | a dated closure or restriction of a bridge in Flanders, compiled from the pages of the owners (15 bridges) | closure_id |
| pavement_works | a period of pavement works of AWV in the province of Limburg, with a class (839 rows) | pavement_work_id |
| road_segments | a road segment with speed limit, width, lanes, limits of mass and size | segment_id |
| transport_routes | a segment of a network for exceptional transport, cranes or long goods vehicles in Flanders or Wallonia, with the largest mass and size | route_id |
| cycle_paths | a section of the inventory of cycle paths along regional roads of Flanders | path_id |
| cycle_path_condition | a section with an evenness class or a layout score (Flanders, 2015 to 2021) | section_id |
| road_features | a barrier, median, junction, crossing, hard shoulder or other object along the road | feature_id |
| structures | a structure in the list of a road authority, with the nearest bridge cluster | structure_id |
| reference_points | a kilometre post of a regional road of Flanders or Wallonia | point_id |

All fields, with the share of filled cells per country, are in [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

### Pavement and road safety records

- Pavement works: rows of the table works with the field kind equal to "pavement" (18,593 records of AWV in Flanders, 2009 to 2026, and 1,070 projects of Wallonia). The field action separates construction or renewal, structural maintenance and repair. The fields closure and detour say what was closed.
- Pavement surface: the table pavement_surface, with the type of the surface (Flanders, archive of 2019), the type and date of laying (national roads of the Netherlands) and the type, the part of the road and, for Zuid-Holland, the year of laying (provincial roads of Zuid-Holland and Utrecht).
- Speed limits and layout: the table road_segments. For Flanders it holds the speed limit that AWV derives from the signs for every road; for the Netherlands also width, lanes, built-up area, narrowings, medians, guard rails and limits of mass, axle load, height and length.
- Heavy transport: the table transport_routes, with the networks for 90 t, 120 t, cranes of 108 t and long goods vehicles. The field segment_id joins the Flemish rows to road_segments.
- Cycle paths: the tables cycle_paths and cycle_path_condition. In both scores 1 is the best class.
- Along the road: the table road_features (safety barriers with their containment level where the source gives it, medians, section speed control, junctions, pedestrian crossings, hard shoulders, overtaking bans).
- Detours of works: the table detours, joined to the works by site_key. 1,708 of its 22,860 lines belong to 302 sites that are not in the works table, and the source gives 6,474 lines more than once under different keys.
- Dated closures of bridges: the table bridge_closures. Each row names the pages it was taken from, the bridge record and the cluster. Additions are welcome through an issue or a pull request on compiled/bridge_closures_flanders.csv.
- Pavement works by class: the table pavement_works (Limburg). Classes: renewal 344, local repair 329, combined with redesign or cycle path works 94, small block or concrete works 61, asphalt works of unknown kind 11.
- Road safety: injury crashes (crashes), the official lists of dangerous points of Flanders and of crash concentration zones of Brussels (dangerous_points) and the small safety measures of AWV (safety_measures).
- Traffic: counting places and counts (count_sites, counts, counts_hourly) and the modelled traffic per road link (links).

`python code/extract.py --region BE22 --out limburg` writes all of these tables for one region.

### Clusters

A bridge is recorded by several bodies, under different names and keys. The cluster files give every bridge one identifier (for example BR-BE-000181) and attach all records to it. One bridge in Belgium has records of 13 sources.

Rules of the join, in this order:

1. Identifier. Records with the same identifier of the source are one bridge. This joins the parts of one German structure number. In Belgium and the Netherlands no source gives such an identifier, so every record starts with a key of its own.
2. Name and distance. Records of another list are attached to the nearest bridge within 75 m.
3. Distance from the centre point of the bridge: 60 m for works on a structure, 100 m for crashes and limit signs, 200 m for dangerous points, 1 km for the nearest count with a volume per day, 300 m for the nearest short count.
4. Road links. The links of the traffic model that are marked as a bridge and lie at the bridge are stored, with the crashes on these links.

Groups of one identifier whose parts lie more than 150 m from their common centre are split by distance (single linkage at 200 m). The field structure_number keeps the parts together.

Each row of bridge_members names the rule (field relation) and the distance, so that a user can apply a stricter rule.

| Table of the record | Value of relation | Meaning |
|---|---|---|
| bridges | own record | A record whose key of the source is its own (Belgium, the Netherlands, fairway records). A German cluster of parts of BASt has no such record: all its parts carry the relation same identifier |
| bridges | same identifier | Parts with the same structure number (Germany) |
| bridges | same name within 60 m | Parts with the same name, each at most 60 m from another part (Netherlands). distance_m is the distance to the first part and can be larger than 60 m |
| bridges | nearest within 5 m, nearest within 75 m, nearest within 100 m | A record of another list, attached to the nearest bridge within this distance (5 m: the list of July 2021 with condition marks) |
| works | works on a structure, within 60 m | Works whose record names a structure |
| works | other works at the bridge, within 40 m | Other works at the place of the bridge |
| crashes, limit_signs | within 100 m | |
| dangerous_points, safety_measures | within 200 m | |
| count_sites | within 1000 m, 3 nearest | Counts with a volume per day |
| count_sites | within 300 m, 3 nearest | Short counts of one hour or twelve hours |
| pavement_surface | within 30 m | Without cycle paths, verges and other parts beside the carriageway |
| links | within 40 m | Road links of the traffic model that are marked as a bridge |
| detours | same works site | Detour lines of works on the structure |

Two numbers describe crashes at a bridge, and they differ in meaning:

- crashes_injury_100m: injury crashes within 100 m of the centre point. These are crashes around the structure.
- crashes_injury_on_bridge_links: injury crashes on the road links of the bridge itself. This is 6% of the first number in Belgium, 8% in the Netherlands and 10% in Germany.

### Regions

Every record has the code of its statistical region of NUTS 2024, level 3 (field nuts3): an arrondissement in Belgium, a COROP region in the Netherlands, a district (Kreis) in Germany. The code comes from the coordinates. The first characters of the code give the larger areas, so one field serves every level.

| Level | Belgium | Netherlands | Germany | Example |
|---|---|---|---|---|
| 0 | country | country | country | BE |
| 1 | 3 regions | 4 groups of provinces | 16 states | BE2 Vlaams Gewest (Flanders) |
| 2 | 11 provinces | 12 provinces | 38 government regions | BE22 Prov. Limburg (BE), NL42 Limburg (NL) |
| 3 | 44 arrondissements | 40 COROP regions | 400 districts | BE224 Arr. Hasselt |

- [data/regions.csv](data/regions.csv): the 484 regions of level 3, with name, the codes and names of levels 2 and 1, bounding box, area and the number of records of each table.
- [data/region_groups.csv](data/region_groups.csv): the 87 areas of levels 0, 1 and 2 with the same totals, and a column search_words with English and other common names (Flanders, Bavaria). These words help to find a region. They are not official names.
- Names are those of the table of Eurostat (GISCO, NUTS 2024). All 484 names of level 3 were compared with this table on 22 December 2026 and are equal.
- Two provinces are called Limburg: BE22 in Belgium and NL42 in the Netherlands. The city of Hasselt lies in the arrondissement BE224. A municipality is not a region of this dataset; use the search by point or by rectangle for a single town.
- The region of a crash comes from its coordinates and follows the borders of NUTS 2024. The field municipality of the Belgian crash table follows the municipalities of 2025. After a merger of municipalities the two can differ: the arrondissement of the municipality code differs from the region for 1.4% of the Belgian crashes.

## Sources in the files

| Theme | Country | Source | Holder | Period | Licence |
|---|---|---|---|---|---|
| Crashes | BE | [Geolocation of road traffic accidents 2017 to 2025](https://statbel.fgov.be/en/open-data/geolocation-road-traffic-accidents-2017-2025) | Statbel | 2017 to 2025 | CC BY 4.0 |
| Crashes | NL | [Bestand geRegistreerde Ongevallen in Nederland (BRON) 2016 to 2025](https://downloads.rijkswaterstaatdata.nl/bron/) | Rijkswaterstaat | 2016 to 2025 | CC0 |
| Crashes | DE | [Unfallatlas 2017 to 2025](https://www.opengeodata.nrw.de/produkte/transport_verkehr/unfallatlas/) | Statistical offices of the Federation and the Länder | 2017 to 2025, some states later | dl-de/by-2-0 |
| Bridges and other structures | BE | [Grootschalig Referentiebestand, layer KNW, type overbrugging](https://geo.api.vlaanderen.be/GRB/wfs) | Digitaal Vlaanderen | snapshot, December 2026 | Modellicentie gratis hergebruik v1.0 |
| Bridges and other structures | BE | [Wegenregister](https://geo.api.vlaanderen.be/Wegenregister/wfs) | Digitaal Vlaanderen | snapshot, December 2026 | Modellicentie gratis hergebruik v1.0 |
| Bridges and other structures | BE | [Beweegbare bruggen](https://geoserver.gis.cloud.mow.vlaanderen.be/geoserver/wfs) | Departement Mobiliteit en Openbare Werken | snapshot | Modellicentie gratis hergebruik v1.0 |
| Bridges and other structures | BE | [Vaste bruggen](https://geoserver.gis.cloud.mow.vlaanderen.be/geoserver/wfs) | Departement Mobiliteit en Openbare Werken | snapshot | Modellicentie gratis hergebruik v1.0 |
| Bridges | BE | [List of 41 structures with condition class, annex to the note VR 2021 1607 DOC.0913](https://themis.vlaanderen.be/files/60ec984fd129f6000c000c86/download) | Vlaamse Regering | July 2021 | no licence line on the document, see DATA_LICENCES.md |
| Bridges and other structures | NL | [KernGIS droog, structures](https://geo.rijkswaterstaat.nl/services/ogc/gdr/kerngis_droog/ows) | Rijkswaterstaat | snapshot, December 2026 | CC0 |
| Bridges and other structures | BE NL DE | [Fairway information, bridges](https://geo.rijkswaterstaat.nl/services/ogc/gdr/fis_vnds/ows) | Rijkswaterstaat | snapshot, December 2026 | CC0 |
| Bridges and other structures | NL | [Staat van de Infrastructuur Rijkswaterstaat](https://geo.rijkswaterstaat.nl/services/ogc/gdr/staatvandeinfrastructuur_rws/ows) | Rijkswaterstaat | version of 3 August 2026 | CC0 |
| Bridges and other structures | DE | [Brückenstatistik](https://www.bast.de/fokusbruecken) | Bundesanstalt für Straßen- und Verkehrswesen, hosted by Esri Deutschland | data of March 2026 | CC BY 4.0 |
| Road works | BE | [Werf_Innames](https://www.vlaanderen.be/datavindplaats/catalogus/werf-werven) | Agentschap Wegen en Verkeer | 2009 to 2026 | Modellicentie gratis hergebruik v1.0 |
| Road works | BE | [GIPOD, event stream of mobility hindrances](https://gipod.api.vlaanderen.be/api/v1/ldes/mobility-hindrances) | Digitaal Vlaanderen | January 2021 to December 2026 | Modellicentie gratis hergebruik v1.0 |
| Detours | BE | [Werf_Lokale_omleidingen](https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs) | Agentschap Wegen en Verkeer | to December 2026 | Modellicentie gratis hergebruik v1.0 |
| Detours | BE | [Standaardomleidingen](https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs) | Agentschap Wegen en Verkeer | snapshot | Modellicentie gratis hergebruik v1.0 |
| Traffic counts | BE | [Waarden telposten](https://wegenenverkeer.be/zakelijk/documenten) | Agentschap Wegen en Verkeer | 2008 to 2016 | Gebruiksrecht Open Data AWV |
| Road works | BE | [Réseau routier régional, projets](https://geoservices.wallonie.be/arcgis/rest/services/MOBILITE/RES_ROUTIER_PROJETS/MapServer) | SPW Mobilité et Infrastructures | 2010 to 2018 | CC BY 4.0 |
| Road works | NL | [Planned works and events](https://opendata.ndw.nu/) | Nationaal Dataportaal Wegverkeer | snapshot, 22 December 2026 | CC0 1.0 |
| Limit signs | BE | [Verkeersborden, signs C21, C23, C25, C27 and C29](https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs) | Agentschap Wegen en Verkeer and municipalities | snapshot, December 2026 | Modellicentie gratis hergebruik v1.0 |
| Limit signs | NL | [Traffic signs, types C17 to C21](https://opendata.ndw.nu/) | Nationaal Dataportaal Wegverkeer | 5 December 2026 | CC0 1.0 |
| Dangerous points | BE | [Gevaarlijke punten 2018 to 2025](https://geoserver.gis.cloud.mow.vlaanderen.be/geoserver/wfs) | Departement Mobiliteit en Openbare Werken | 2018 to 2025 | Modellicentie gratis hergebruik v1.0 (2018 to 2024), Gratis Open Data Licentie Vlaanderen (2025) |
| Safety measures | BE | [Kleine verkeersveiligheidsingrepen](https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs) | Agentschap Wegen en Verkeer | to December 2026 | Modellicentie gratis hergebruik v1.0 |
| Bridge closures | BE | [Dated closures and restrictions of bridges in Flanders](compiled/bridge_closures_flanders.csv) | This dataset, from the pages of the bridge owners named in each row | 2019 to 2027 | CC BY 4.0 for the compilation |
| Pavement surface | NL | [KernGIS droog, surface layer](https://geo.rijkswaterstaat.nl/services/ogc/gdr/kerngis_droog/ows) | Rijkswaterstaat | snapshot, December 2026 | CC0 |
| Pavement surface | BE | [Toplagen](https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs) | Agentschap Wegen en Verkeer | historical archive of 2019 | Modellicentie gratis hergebruik v1.0 |
| Traffic counts | BE | [Traffic indicators, volume per segment and month](https://indicatoren.verkeerscentrum.be) | Vlaams Verkeerscentrum | 2013 to November 2026 | Gratis Open Data Licentie Vlaanderen |
| Traffic counts | BE NL DE | [Telraam LDES](https://ldes.telraam-api.net/measurements/by-time) | Telraam | 13 October 2026 | CC0 |
| Traffic counts | NL | [INWEVA 2025](https://data.overheid.nl/dataset/84377-inweva-weekdagen-2025) | Rijkswaterstaat | 2025 | CC0 |
| Traffic counts | NL | [Traffic volumes on provincial roads](https://geodata.zuid-holland.nl/geoserver/verkeer/wfs) | Provincie Zuid-Holland | 2010 to 2025 | public domain |
| Traffic counts | DE | [Straßenverkehrszählung 2021](https://www.strassen.nrw.de/de/periodische-verkehrszaehlungen.html) | Straßen.NRW | 2021 | dl-de/zero-2-0 |
| Traffic counts | DE | [Automatic traffic counts, series 2003 to 2025](https://www.bast.de/DE/Themen/Digitales/HF_1/Massnahmen/verkehrszaehlung/zaehl_node.html) | Bundesanstalt für Straßen- und Verkehrswesen | 2003 to 2025 | CC BY 4.0 |
| Traffic counts | NL | [Verkeersintensiteiten, both directions, working day](https://services.geodata-utrecht.nl/geoserver/v01_1_mobiliteit/wfs) | Provincie Utrecht | 2022 | Public Domain Mark |
| Traffic counts | NL | [Verkeersintensiteiten provinciale wegen Flevoland](https://data.overheid.nl/dataset/49261-verkeersintensiteiten-provinciale-wegen-flevoland) | Provincie Flevoland | 2018 to 2025 | CC0 |
| Traffic counts | NL | [Verkeersintensiteit op provinciale wegen (B22)](https://services.geodataoverijssel.nl/geoserver/B22_wegen/wfs) | Provincie Overijssel | 2021 to 2025 | CC0 |
| Traffic counts | NL | [Verkeerstellingen, points and road sections](https://opengeodata.zeeland.nl/geoserver/Infra/wfs) | Provincie Zeeland | 2010 to 2025 | CC0 |
| Road segments | NL | [Wegkenmerkendatabase (WKD) on the national road database](https://downloads.rijkswaterstaatdata.nl/wkd/) | Rijkswaterstaat | 1 December 2026 (speed, class, built-up area, limits, narrowings), January 2026 (lanes, medians, guard rails), December 2025 (width) | CC0 |
| Structures and road features | NL | [Weggegevens (WEGGEG): structures in and over the road, edge strips, overtaking bans](https://geo.rijkswaterstaat.nl/services/ogc/gdr/weggeg/ows) | Rijkswaterstaat | snapshot, 24 December 2026 | CC0 |
| Road segments | BE | [Afgeleide snelheidsregimes](https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs) | Agentschap Wegen en Verkeer | 24 December 2026 | Modellicentie gratis hergebruik v1.0 |
| Road network | BE | [Réseau routier régional: network, thematic networks, junctions and kilometre posts](https://geoservices.wallonie.be/arcgis/rest/services/MOBILITE/RES_ROUTIER_REGIONAL/MapServer) | SPW Mobilité et Infrastructures | snapshot, 24 December 2026 | CC BY 4.0 |
| Road segments | BE | [Road segments of Brussels](https://data.mobility.brussels/geoserver/bm_network/wfs) | Brussels Mobility | snapshot, 24 December 2026 | CC0 |
| Transport routes | BE | [Networks for exceptional transport (motorways, 90 t, 120 t, crane 108 t) and for long goods vehicles (LZV)](https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs) | Agentschap Wegen en Verkeer | snapshot, 24 December 2026 | Modellicentie gratis hergebruik v1.0 |
| Cycle paths | BE | [Fietspaden](https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs) | Agentschap Wegen en Verkeer | surveys to 2026 | Modellicentie gratis hergebruik v1.0 |
| Cycle paths | BE | [Staat van de fietspaden langs gewestwegen (2021)](https://metadata.vlaanderen.be/srv/api/records/5174b07f-5567-4bff-a2ea-325c2b310575) | Departement Mobiliteit en Openbare Werken | 2015 to 2021 | Modellicentie gratis hergebruik v1.0 |
| Road features | BE | [Afschermende constructies](https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs) | Agentschap Wegen en Verkeer | archive of the source | Modellicentie gratis hergebruik v1.0 |
| Road features | BE | [Middenbermen](https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs) | Agentschap Wegen en Verkeer | archive of the source | Modellicentie gratis hergebruik v1.0 |
| Road features | BE | [Trajectcontroles](https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs) | Agentschap Wegen en Verkeer | snapshot, 24 December 2026 | Modellicentie gratis hergebruik v1.0 |
| Reference points | BE | [Referentiepunten](https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs) | Agentschap Wegen en Verkeer | snapshot, 24 December 2026 | Modellicentie gratis hergebruik v1.0 |
| Structures | NL | [Kunstwerken](https://geodata.zuid-holland.nl/geoserver/verkeer/wfs) | Provincie Zuid-Holland | snapshot, 24 December 2026 | Public Domain Mark |
| Pavement surface | NL | [Verharding](https://geodata.zuid-holland.nl/geoserver/verkeer/wfs) | Provincie Zuid-Holland | snapshot, 24 December 2026 | Public Domain Mark |
| Road features | NL | [Geleiderail](https://geodata.zuid-holland.nl/geoserver/verkeer/wfs) | Provincie Zuid-Holland | snapshot, 24 December 2026 | Public Domain Mark |
| Structures | NL | [Assetdata kunstwerken](https://services.geodata-utrecht.nl/geoserver/v01_2_1_Wegen_Assets/wfs) | Provincie Utrecht | snapshot, 24 December 2026 | Public Domain Mark |
| Pavement surface | NL | [Assetdata verhardingen](https://services.geodata-utrecht.nl/geoserver/v01_2_1_Wegen_Assets/wfs) | Provincie Utrecht | snapshot, 24 December 2026 | Public Domain Mark |
| Limit signs | BE | [Traffic signs, types C21 to C29](https://data.mobility.brussels/geoserver/bm_equipment/wfs) | Brussels Mobility | snapshot, 24 December 2026 | CC0 |
| Dangerous points | BE | [Crash concentration zones (ZACA), 2020 and 2021 and 2024 list](https://data.mobility.brussels/geoserver/bm_security/wfs) | Brussels Mobility | crashes of 2020 and 2021, and of 2022 and 2023 | CC0 |
| Structures | BE | [Tunnel sections](https://data.mobility.brussels/geoserver/bm_network/wfs) | Brussels Mobility | snapshot, 24 December 2026 | CC0 |
| Road links with modelled traffic | BE NL DE | [Modelled Light and Heavy duty Annual Daily Traffic on all European roads](https://doi.org/10.5281/zenodo.22638377) | Markelj, Grythe, Schneider, Mijling and Lopez-Aparicio (2026) | 2026 | CC BY 4.0 |
| Regions | BE NL DE | [NUTS 2024 level 3](https://gisco-services.ec.europa.eu/distribution/v2/nuts/) | Eurostat GISCO | 2024 | codes only in the files; outlines not redistributed |

Full description of each source, with what it is used for and how often it changes: [CATALOGUE.csv](CATALOGUE.csv).

### Sources that are not in the files

The code can read three more sources. Their records are not published here, because the terms do not permit redistribution or do not state it. A user who fetches them can build a fuller version on their own machine (see Rebuilding).

| Source | Holder | Address | Reason |
|---|---|---|---|
| Ouvrages d'art régionaux (BDOA) | SPW Mobilité et Infrastructures | https://geoservices.wallonie.be/arcgis/rest/services/MOBILITE/BDOA/MapServer | the terms of SPW permit free use, but no redistribution to third parties |
| Autobahn API | Die Autobahn GmbH des Bundes | https://verkehr.autobahn.de/o/autobahn/ | the documentation of the API states no licence |
| Straatvinken | University of Antwerp, HIVA KU Leuven and Ringland Academie | https://www.straatvinken.be | no terms of reuse were found on the pages read |

A source that states no terms is not free to republish: without a licence the holder keeps the rights. These three sources are therefore named with their address, and the code reads the files that you fetch yourself.

Consequences: no regional bridges of Wallonia (only bridges over waterways), no works for Germany, and no counts by residents on municipal streets.

### Data behind a sign-in or a request

These data exist and are not open files. The address shows where to ask or sign in.

| Data | Holder | Address | What it needs |
|---|---|---|---|
| Traffic counts after 2016 on motorways, regional roads, local roads and cycle paths, per quarter of an hour, hour and day and per road segment (Vlaams Dataportaal Verkeersgegevens) | Vlaams Verkeerscentrum | https://wegenenverkeer.vlaanderen.be/dataportaalverkeersgegevens/ (described on https://www.verkeerscentrum.be/data) | sign-in with a Belgian digital key, for example itsme |
| Exact date of a Belgian injury crash | Statbel | https://statbel.fgov.be | request for microdata; the open files give year, month, weekday and hour |
| Pavement condition per road section in Flanders (rutting, skid resistance, evenness, visual class) | Agentschap Wegen en Verkeer | https://wegenenverkeer.be/wegen/wegennet/staat-van-de-wegen | request to the agency; the open reports give shares per province and road class |
| Inspection findings and condition per bridge in Flanders | Agentschap Wegen en Verkeer, De Vlaamse Waterweg | https://wegenenverkeer.be | request to the owner; open are the list of July 2021 and the rating of the movable bridges |
| Pavement condition of the German federal trunk roads (ZEB) | Bundesanstalt für Straßenwesen | https://www.bast.de/EN/Highway_Construction/Subjects/zeb.html | provided through the IT ZEB server of BASt; no open download was found on 23 December 2026 |

### Open sources that were read and left out

Up to version 1.3.0 this place held a list of open sources that were not used yet. Version 1.4.0 adds them. These are left out, with the reason:

| Data | Holder | Address | Reason |
|---|---|---|---|
| Maximum height, length, width and mass per road segment | RDW | https://nationaalgeoregister.nl/geonetwork/srv/api/records/db1fa1a1-b2f6-4a06-9dd3-780b622043bf | the Geo Gedeeld licence (article 4) asks for consent before the data are passed on. The limits are in road_segments from the WKD, which is CC0 |
| Counting sections of Noord-Brabant | Provincie Noord-Brabant | https://data.overheid.nl/dataset/73540-telvakken--verkeersintensiteit | the file gives the sections and no volumes |
| Composition of traffic of Gelderland | Provincie Gelderland | https://data.overheid.nl/en/dataset/samenstelling-verkeer | a web page, no file |
| Works and counts of Brussels | Brussels Mobility | https://data.mobility.brussels | the works have no dates, and the counts are live values without a history |
| Speed limits along the numbered roads of AWV, 2018 | Agentschap Wegen en Verkeer | https://metadata.vlaanderen.be/srv/api/records/ff75c4ae-279c-4a5a-858e-434e82b6c6a7 | not updated since 2018; road_segments holds the daily limits of the same agency |
| Speed limits, lanes and surface in the Weggegevens | Rijkswaterstaat | https://geo.rijkswaterstaat.nl/services/ogc/gdr/weggeg/ows | the same facts are in road_segments (WKD) and pavement_surface (KernGIS) of the same holder |
| Yearly traffic indicators of the Flemish motorways | Vlaams Verkeerscentrum | https://www.verkeerscentrum.be/studies | reports; the monthly volumes of the same holder are in counts |

If you know another open source, see [CONTRIBUTING.md](CONTRIBUTING.md).

### Where the specifications of a road section or a structure can be looked up

The tables of this dataset hold a selection of fields. The services below give the full record of a road section, a pavement layer or a structure at the source, for a user who needs a field that is not here.

| Country | What | Address |
|---|---|---|
| Belgium, Flanders | road segments: category, class, manager, street name (Wegenregister) | https://geo.api.vlaanderen.be/Wegenregister/wfs |
| Belgium, Flanders | surface layer per section, traffic signs, detours, small safety measures (AWV) | https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs |
| Belgium, Flanders | outline of bridges and other structures (GRB, layer KNW) | https://geo.api.vlaanderen.be/GRB/wfs |
| Belgium, Flanders | fixed and movable bridges over waterways, dangerous points | https://geoserver.gis.cloud.mow.vlaanderen.be/geoserver/wfs |
| Belgium, Flanders | works per road and reference point (Werf_Innames) | https://www.vlaanderen.be/datavindplaats/catalogus/werf-werven |
| Belgium, Wallonia | regional road network, kilometre posts and projects | https://geoservices.wallonie.be/arcgis/rest/services/MOBILITE/RES_ROUTIER_REGIONAL/MapServer |
| Netherlands | structures and surface layer of the national roads (KernGIS droog) | https://geo.rijkswaterstaat.nl/services/ogc/gdr/kerngis_droog/ows |
| Netherlands | state of the infrastructure of Rijkswaterstaat | https://geo.rijkswaterstaat.nl/services/ogc/gdr/staatvandeinfrastructuur_rws/ows |
| Netherlands | road characteristics of all roads (WKD) | https://downloads.rijkswaterstaatdata.nl/wkd/ |
| Netherlands | lanes, speed limits, structures and edge strips of the national roads (WEGGEG) | https://geo.rijkswaterstaat.nl/services/ogc/gdr/weggeg/ows |
| Netherlands | planned works and traffic signs (NDW) | https://opendata.ndw.nu/ |
| Germany | bridges of the federal trunk roads with condition mark (BASt) | https://www.bast.de/fokusbruecken |
| Germany | permanent counters on motorways and federal roads (BASt) | https://www.bast.de/DE/Themen/Digitales/HF_1/Massnahmen/verkehrszaehlung/zaehl_node.html |
| Germany | traffic census of North Rhine-Westphalia | https://www.strassen.nrw.de/de/periodische-verkehrszaehlungen.html |
| Germany | crashes with injury (Unfallatlas) | https://www.opengeodata.nrw.de/produkte/transport_verkehr/unfallatlas/ |


## Getting the data

### On the map

https://sabaazdn73.github.io/open-road-safety-data-be-nl-de/ shows the bridges in five classes, works with a closure or on a structure, pavement works with a closure, injury crashes, counting places, limit signs, the dangerous points of the official lists of Flanders, the small safety measures of AWV, the 15 bridges of Flanders with dated closures and the pavement works of Limburg by class. Counting places are coloured by vehicles per day in both directions (under 5,000, 5,000 to 15,000, 15,000 to 40,000, 40,000 and more); places with a count of one hour or 12 hours are grey. The search box finds towns and regions of every level by name (Limburg, Hasselt, Flanders, Bayern). "Data of a region" and "Data around a point" save all tables of that place as CSV files in one ZIP file; a region can be an arrondissement, a district or a province. Countries, states and the three Belgian regions show their totals and are too large for one download on the map. Each card saves its item as an Excel file or a GeoJSON file.

### One file by address

Every file has an address on the branch main. [files.json](files.json) lists all files with their address, size, number of rows and SHA-256 value.

```python
import pandas as pd
base = "https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/main/"
bridges = pd.read_parquet(base + "clusters/bridges_BE.parquet")
crashes = pd.read_parquet(base + "data/crashes/BE.parquet", columns=["crash_id", "year", "severity", "lon", "lat", "nuts3"])
```

```sql
-- DuckDB
INSTALL httpfs; LOAD httpfs;
SELECT nuts3, count(*) AS bridges
FROM 'https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/main/clusters/bridges_DE.parquet'
WHERE condition_value >= 3.0 GROUP BY nuts3 ORDER BY bridges DESC;
```

### All files, and the data of one place

```
git clone --depth 1 https://github.com/sabaazdn73/open-road-safety-data-be-nl-de      # about 450 MB with the map
cd open-road-safety-data-be-nl-de
pip install pandas pyarrow

python code/extract.py --region BE211 --out antwerp                    # all tables of one region, by code of any level (BE211, BE22, BE2, NL)
python code/extract.py --region Hasselt --out hasselt                  # or by name; a name of several regions is answered with their codes
python code/extract.py --find limburg                                  # list the regions whose name holds a word
python code/extract.py --near 4.4025 51.2194 --km 2 --out point        # everything within 2 km of a point
python code/extract.py --bbox 4.3 51.15 4.5 51.3 --out box             # everything in a rectangle
python code/extract.py --bridge BR-BE-000181 --out one_bridge          # every record of one bridge
python code/extract.py --road N0020 --out n2                           # one road number (N2)
```

Without git: `python code/download.py crashes works --country BE` fetches single tables by address (the script and files.json are enough).

extract.py writes CSV, Parquet or GeoPackage (option --format) and adds the list of the sources used, with their licences.

### With your own assistant or agent

Three ways, from the least to the most set-up. None needs an account or a key for the data.

| Way | Use it when | Needs |
|---|---|---|
| 1. By address | you want an answer now | an agent that can open web addresses and run Python or SQL |
| 2. As a skill | you ask such questions often | an agent that loads skills (a folder with a SKILL.md) and can run Python |
| 3. As a server | you want fast answers, also without internet | an assistant that connects to servers of the Model Context Protocol (MCP), Python 3.8, 3 GB of disk |

#### 1. By address, for any agent

Give the agent this text and add your question:

```
Read https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/main/AGENTS.md first.
Take the file addresses from files.json and the meaning of the fields from datapackage.json in the same repository.
How many injury crashes per year were there in the province of Limburg in Belgium, and which sources do the numbers come from?
```

A chat that cannot open web addresses can read a file that you attach: take the table from [files.json](files.json), or the data of a place from the [map](https://sabaazdn73.github.io/open-road-safety-data-be-nl-de/) (CSV files in one ZIP file).

#### 2. As a skill

The branch [claude-plugin](https://github.com/sabaazdn73/open-road-safety-data-be-nl-de/tree/claude-plugin) holds the skill in 0.1 MB: instructions, the list of the tables, the fields and the sources. It is text only and works with any agent that follows the open format of skills. The same branch is the plugin that is listed in the plugin directory of Claude since 24 December 2026:

<img src="docs/claude-directory.png" alt="Page of the plugin Open Road Safety Data: BE, NL, DE in the directory of Claude: published, listed in Claude Code, Cowork and the Claude apps" width="700">

| Agent | What to do |
|---|---|
| Claude apps, Cowork, Claude Code | open the plugin directory, search for Open Road Safety Data and install the plugin |
| Claude Code, from this repository | `/plugin marketplace add sabaazdn73/open-road-safety-data-be-nl-de@claude-plugin`, then `/plugin install open-road-safety-data-be-nl-de@open-road-safety-data` |
| Codex, Gemini CLI | the three lines below: both read the folder `~/.agents/skills` |
| GitHub Copilot in VS Code | the same lines with `~/.copilot/skills` |
| Cursor | the same lines with `.cursor/skills` in the folder of your project |
| Other agents | copy the folder `skills/open-road-safety-data` of the branch into the skills folder of the agent |

```
git clone --depth 1 --branch claude-plugin https://github.com/sabaazdn73/open-road-safety-data-be-nl-de road-skill
mkdir -p ~/.agents/skills
cp -r road-skill/skills/open-road-safety-data ~/.agents/skills/
```

The folder [skill/open-road-safety-data](skill/open-road-safety-data) of the branch main has the same skill with a command-line script instead of code to copy.

#### 3. As an MCP server

The server in [mcp/](mcp/README.md) runs on your computer, only reads, and has 12 tools. Make its data file once, and again after a new version:

```
git clone --depth 1 https://github.com/sabaazdn73/open-road-safety-data-be-nl-de
cd open-road-safety-data-be-nl-de/mcp
pip install pyarrow
python3 build_db.py
```

Then connect it. Replace `/path/to` by the folder of the clone.

| Assistant | What to do |
|---|---|
| Claude, desktop app | open [open-road-safety-data.mcpb](mcp/open-road-safety-data.mcpb), install it and choose the file road_data.sqlite |
| Claude Code | `claude mcp add --scope user open-road-safety-data -- python3 /path/to/mcp/server.py` |
| Codex and the ChatGPT desktop app | `codex mcp add open-road-safety-data -- python3 /path/to/mcp/server.py` |
| Gemini CLI | `gemini mcp add --scope user open-road-safety-data python3 /path/to/mcp/server.py` |
| Cursor | the block below in `~/.cursor/mcp.json`, or in `.cursor/mcp.json` of a project |
| GitHub Copilot in VS Code | the block below in `.mcp.json` of the workspace, or in `~/.copilot/mcp-config.json` |
| Other assistants | the block below in their file for MCP servers |

```json
{
  "mcpServers": {
    "open-road-safety-data": {
      "command": "python3",
      "args": ["/path/to/mcp/server.py"]
    }
  }
}
```

On Windows the command is `python`.

#### In your own code

Clone the repository, or fetch single tables with `python code/download.py`. The field source_id tells the source of a record, so your results can name it. For crashes and links the source is the same for a whole country and stands in [CATALOGUE.csv](CATALOGUE.csv).

### Where the files are stored

The files are stored in this repository on GitHub, and each version is archived at Zenodo with a DOI. A reader needs no account and no key.

| What | Where | Size |
|---|---|---|
| Tables and clusters | data/ and clusters/ of the branch main, as Parquet files. Address of a file: https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/main/ followed by its path | about 376 MB, largest file 87 MB |
| Regions | data/regions.csv and data/region_groups.csv | below 0.1 MB |
| Map | docs/, served by GitHub Pages | about 74 MB, loaded per region |

GitHub keeps every earlier state of the files in the history of the repository.

## Checks

[CHECKS.md](CHECKS.md) lists 184 checks, all with the expected value: totals against the sources, unique keys, references between tables and from the clusters to the tables, places inside the country, equal fields and types in the three countries, and the sums of regions.csv and region_groups.csv. The share of crashes with coordinates is given per year and country.

## Limits

- A relation between a crash and a bridge, a road or a work is a relation in space. It is not evidence of a cause.
- The bridge lists differ in coverage. Flanders: all bridges of the reference map (GRB). Wallonia and Brussels: bridges over waterways only. Netherlands: national roads and bridges over waterways. Germany: federal roads. Measured against the road links marked as bridge in the traffic model, the lists of the Netherlands and Germany cover 91% and 93% of the motorway bridges, and 44% and 43% of the bridges of all road classes. Most bridges of provinces, states and municipalities are missing there.
- Condition marks have different scales. Germany: Zustandsnote 1.0 to 4.0 per part of a bridge. Flanders: a rating of 17 movable bridges and the condition class of July 2021 of 27 structures, on two different scales. No open mark per bridge was found for the Netherlands.
- In Germany the field restriction means that the field Sperrung SV of the source is yes. The source does not define it further. 564 parts of German bridges have no coordinates in the source.
- The Dutch crash file gives the year, not the month or the day, and does not publish the severity of injuries. Dutch crashes that are placed only on a street or a municipality are not counted on road links.
- In Belgium a part of the crashes has no coordinates: see the table per year in CHECKS.md.
- Works: a period is the time for which space on the road was reserved or permitted. It is not proof of a continuous closure. About 4,900 periods are longer than five years; two of them end in the years 3202 and 6209 and are left out of the works sites. The same works can be in GIPOD and in the AWV layer: 4,998 GIPOD records carry the site key of AWV. The field gipod_id of the AWV records does not join them, since none of its numbers occurs among the GIPOD records. GIPOD is read from the event stream since January 2021; 4,839 of its records start earlier. Times of GIPOD are 60 or 120 minutes earlier than the times of AWV for the same works (about 2,200 comparable pairs), the difference between UTC and local time. In the Netherlands 1,300 records whose period is over were marked under way until version 1.2.2; they now have the status period over.
- Traffic per road link is modelled (NILU), not counted.
- Counts of the permanent loops of AWV on regional roads and motorways are open for 2008 to 2016 only, and 1,025 of the 1,167 loops have coordinates. They are older than most crashes and works in the files.
- Pavement: the open sources give the surface type and the works on the pavement. They give no condition per road section. AWV publishes the condition as shares per province and road class in its reports.
- Counts of version 1.4.0: the volumes of Utrecht are the mean hour of a working day times 24, as the record of the province describes. Overijssel numbers its five years 1 to 5 without naming them; they are read as 2025 to 2021, because the change from year to year then follows the counts of Flevoland and Zeeland. In Zeeland the values of 2023 are low against 2022 and 2024 on part of the sections. The field note holds these remarks and those of BASt (in German), for example works at the counter.
- Road segments: the speed limits of Flanders are derived by AWV from the signs and are not a legal record. The WKD gives 87,046 of its 1,699,920 road parts a reliability of 50% (field speed_basis). Speeds that Brussels gives as codes are left empty. The segments of Wallonia have no speed limit. Germany has no such file in the sources read.
- The table structures can hold a structure that is also in the table bridges. Do not add the two.
- Safety barriers and medians of Flanders come from an archive layer that AWV no longer updates; the class of the barrier is filled for 6% of the rows.
- Telraam counts are from one day (13 October 2026), in daylight, at places chosen by volunteers.
- Signs: 85 values are in another unit or misread in the source (36 in Belgium, 49 in the Netherlands). The field value_plausible marks them. The value is the number on the sign as read from the text of the source; up to version 1.2.2, 142 Belgian values written as 3t5, 3m80 or after a sign code were read wrongly. Belgian signs C23 (goods vehicles prohibited) have no unit and no mark. Limits of zero size: 455 road links, 59 Belgian and 4,801 Dutch pavement sections are shorter than half a metre or smaller than half a square metre and have length or area 0.
- Width of German bridges: the file of BASt gives the width without its decimal sign (149 for 14.9 m). The field width_m is restored with the factor 1, 0.1 or 0.01 that agrees with area divided by length. 849 parts where no factor agrees within 30% have no width. 153 parts keep a width above 100 m, because their area and length in the source give it.
- Values are those of the source. Known values that cannot be right: 3,418 Belgian works end after 2035 (3,347 of them in 2099, a placeholder of GIPOD), one starts in 1919, one is dated 2109, and nine works of Wallonia end before they start. The point of a GIPOD record is the centre of the largest part of its outline. Up to version 1.2.2 the centre of an outline that crosses itself was computed wrongly: 16,302 points lay more than 100 m from where they are now, and 74 of the 92 records that were left without coordinates in version 1.2.1 have their place again. Since version 1.3.0 the centre is taken from the outline after it is made valid. 18 Belgian works (10 of GIPOD, 8 of AWV) still have a point outside Belgium or off the coast and are kept without coordinates and region, and the same holds for 8 works sites. For a long or curved outline the centre lies outside the outline: 2,664 points are more than 100 m from their outline and 255 more than 1 km, so distances to works are better measured to the field wkt. 19.8% of the GIPOD outlines are not valid polygons, as in the source; make them valid before computing areas. For 45 Belgian crashes the source gives a municipality in the province of Liège and coordinates in Brussels; in all, about 240 Belgian crashes of 2017 to 2022 lie more than 25 km from the other crashes of their municipality.
- Crashes: an unknown hour is an empty cell. Regions follow the coordinates, see Regions.
- Found by the audit of version 1.2.1 and left as the sources give them. Bridges: two Dutch records have no identifier in the source (NL-K, NL-K0); 79 German parts have a last inspection before their year of construction; a German cluster shows the service state of its first part, and in 31 clusters another part is not in service; 18 Dutch clusters hold a bridge record and a tunnel or underpass record; 38 records lie in another region than the centre of their cluster; 425 German structures have no located part and are in data/bridges and in no cluster. Counting places: the census of North Rhine-Westphalia gives 2,010 sections in two to nine parts, so its 10,910 rows are 7,758 places; the road clusters count a section once. Count values of 0: 160 of Telraam, 73 of the Verkeerscentrum, 27 of the census of North Rhine-Westphalia and 3 of INWEVA. Dangerous points keep the municipality name of their list year (107 rows differ from the names of 2025 in the crash table); 97 safety measures name the list of 2026, which is not in the table. Links: one German link lies on the Dutch side of the Ems estuary and has no region; link_id repeats between countries, so the key is country and link_id. regions.csv: crash_first_year is the first year of a crash located in the region; in 16 regions of four German states it lies before the start of the series of that state, because 45 crashes of neighbouring states lie inside them.
- A record can be a member of several clusters (a crash of up to 11 bridge clusters, a works record of up to 74, a detour of up to 75). A sum of a cluster field over clusters counts such records more than once.

## Rebuilding and refreshing

The scripts in code/ made the files of the release. [SOURCE_FILES.md](SOURCE_FILES.md) lists the source files that they read.

```
pip install -r requirements.txt
python code/refresh.py --list            # sources, how often they change, and whether a script can fetch them
python code/refresh.py --get monthly     # fetch what a script may fetch
python code/refresh.py --build           # make the tables, the clusters and the checks
EXCLUDE= python code/refresh.py --build  # also read the three sources that are not in the files, if you fetched them
```

Some sources show a check for people or need a new link each year. They are listed with the page to open and have to be fetched by hand. The rebuild was run on one machine and has not been repeated on a second machine yet. There is no automatic refresh.

## Licence and attribution

- Code: MIT ([LICENSE](LICENSE)).
- Joins, cluster identifiers and fields added in this dataset: CC BY 4.0.
- Every source keeps its own terms. [DATA_LICENCES.md](DATA_LICENCES.md) gives the attribution line of each holder. Keep these lines when you reuse the files.
- Region outlines on the map: (c) EuroGeographics for the administrative boundaries. They are not part of the files.

## How to refer to this dataset

Azadegan, S. (2026). Open road safety data for Belgium, the Netherlands and Germany, version 1.4.0. Zenodo. https://doi.org/10.5281/zenodo.25568485

GitHub shows this reference under "Cite this repository" ([CITATION.cff](CITATION.cff)).

## Contact

Saba Azadegan, independent researcher. Questions, errors and sources that should be added: please open an issue in this repository. [CONTRIBUTING.md](CONTRIBUTING.md) says what an issue or a pull request should hold.
