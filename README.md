# Open road safety data for Belgium, the Netherlands and Germany

Open records of bridges, road works, crashes, traffic counts and road links from 30 public sources, in tables with the same fields in each country and joined per bridge, per road and per region.

- Map: https://sabaazdn73.github.io/open-road-safety-data-be-nl-de/
- Files: 35 Parquet files in [data/](data) and [clusters/](clusters), about 309 MB, listed in [files.json](files.json)
- Fields: [DATA_DICTIONARY.md](DATA_DICTIONARY.md). Sources and licences: [CATALOGUE.csv](CATALOGUE.csv). Checks: [CHECKS.md](CHECKS.md)
- For AI agents: [AGENTS.md](AGENTS.md), [llms.txt](llms.txt), [datapackage.json](datapackage.json), [files.json](files.json)

Version 1.0.0, data as of 22 December 2026.

## Why this dataset exists

I compiled this dataset while preparing a doctoral research proposal for Hasselt University. For the United States a joined open dataset of crashes, road networks and traffic volumes exists: ML4RoadSafety (Nippani et al., NeurIPS 2023 Datasets and Benchmarks, arXiv:2311.00164). For Belgium, and for Flanders in particular, I found the sources only as separate files, with different formats, keys and languages. A search on 22 December 2026 showed no joined open dataset. This is not proof that none exists.

I therefore joined the open sources that I could reach, added the Netherlands and Germany where the same kind of source is open, and publish the result. The aim is that a researcher can take the data of any place without repeating this work.

The dataset contains records and joins in space. It contains no safety analysis and no model.

## What is in it

| Content | Belgium | Netherlands | Germany |
|---|---|---|---|
| Bridges (one group per bridge) | 5,739 | 7,029 | 41,499 |
| Other structures (tunnels, underpasses, wildlife crossings) | none in the open sources | 768 | none in the source |
| Bridges with a condition mark | 17 | 0 | 39,937 |
| Records of bridges and parts of bridges | 6,361 | 9,605 | 54,317 |
| Crashes | 326,515 | 1,237,603 | 2,219,353 |
| of these, injury crashes with a location | 289,862 | 208,503 | 2,219,353 |
| Records of works and events | 752,876 | 9,231 | none |
| Counting places | 2,911 | 4,381 | 10,910 |
| Count values | 326,748 | 12,766 | 21,820 |
| Signs that limit mass or size | 14,098 | 15,934 | none found |
| Road links with modelled traffic | 390,889 | 675,706 | 3,290,486 |
| Pavement surface sections | 23,236 | 120,957 | none |
| Detour lines | 22,860 | none | none |
| Dangerous points (official lists) | 2,709 | none | none |
| Small safety measures | 888 | none | none |

Periods: crashes of Belgium 2017 to 2025, of the Netherlands 2016 to 2025, of Germany 2017 to 2025 with a later start in some states. Works of Flanders from 2009 (AWV) and from January 2021 (GIPOD) to December 2026. Works of the Netherlands: the records of 22 December 2026 only.

## How the data are organised

```
30 open sources (CATALOGUE.csv)
        |  code/bridges.py, crashes.py, works.py, gipod.py, counts.py, network.py, other_tables.py
        v
11 tables, one Parquet file per table and country        data/<table>/<BE|NL|DE>.parquet
   same fields, same order and same types in each country (code/harmonise.py)
   every record has: country, region (NUTS 2024 level 3), longitude, latitude, source_id, source_key
        |  code/clusters_bridges.py, works_sites.py, clusters_roads.py
        v
clusters: all records that belong to one object           clusters/
   bridges_<country>         one row per bridge or other structure, with the best value of every source
   bridge_members_<country>  every record of that bridge, with the rule and the distance of the relation
   works_sites_BE            one row per works site in Belgium, with all its periods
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
| links | a road link with modelled traffic and the number of crashes on it | link_id |
| limit_signs | a sign that limits mass, axle load, height, width or length | sign_id |
| pavement_surface | a section with one surface layer | surface_id |
| detours | a detour line in Flanders | detour_id |
| dangerous_points | a place on an official yearly list of Flanders | point_id |
| safety_measures | a small safety measure of AWV | measure_id |

All fields, with the share of filled cells per country, are in [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

### Clusters

A bridge is recorded by several bodies, under different names and keys. The cluster files give every bridge one identifier (for example BR-BE-000181) and attach all records to it. One bridge in Belgium has records of up to 12 sources.

Rules of the join, in this order:

1. Identifier. Records with the same identifier of the source are one bridge (parts of one German structure number, outlines of one Flemish bridge).
2. Name and distance. Records of another list are attached to the nearest bridge within 75 m.
3. Distance from the centre point of the bridge: 60 m for works on a structure, 100 m for crashes and limit signs, 200 m for dangerous points, 1 km for the nearest count with a volume per day, 300 m for the nearest short count.
4. Road links. The links of the traffic model that are marked as a bridge and lie at the bridge are stored, with the crashes on these links.

Groups of one identifier whose parts lie more than 150 m from their common centre are split by distance (single linkage at 200 m). The field structure_number keeps the parts together.

Each row of bridge_members names the rule (field relation) and the distance, so that a user can apply a stricter rule.

Two numbers describe crashes at a bridge, and they differ in meaning:

- crashes_injury_100m: injury crashes within 100 m of the centre point. These are crashes around the structure.
- crashes_injury_on_bridge_links: injury crashes on the road links of the bridge itself. This is 6% of the first number in Belgium, 8% in the Netherlands and 10% in Germany.

### Regions

Every record has the code of its statistical region (NUTS 2024, level 3; 61 groups of level 2 on the map). [data/regions.csv](data/regions.csv) gives the name, the bounding box and the number of records of each table per region.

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
| Bridges and other structures | NL | [KernGIS droog, structures](https://geo.rijkswaterstaat.nl/services/ogc/gdr/kerngis_droog/ows) | Rijkswaterstaat | snapshot, December 2026 | CC0 |
| Bridges and other structures | BE NL DE | [Fairway information, bridges](https://geo.rijkswaterstaat.nl/services/ogc/gdr/fis_vnds/ows) | Rijkswaterstaat | snapshot, December 2026 | CC0 |
| Bridges and other structures | NL | [Staat van de Infrastructuur Rijkswaterstaat](https://geo.rijkswaterstaat.nl/services/ogc/gdr/staatvandeinfrastructuur_rws/ows) | Rijkswaterstaat | version of 3 August 2026 | CC0 |
| Bridges and other structures | DE | [Brückenstatistik](https://www.bast.de/fokusbruecken) | Bundesanstalt für Straßen- und Verkehrswesen, hosted by Esri Deutschland | data of March 2026 | CC BY 4.0 |
| Road works | BE | [Werf_Innames](https://www.vlaanderen.be/datavindplaats/catalogus/werf-werven) | Agentschap Wegen en Verkeer | 2009 to 2026 | Modellicentie gratis hergebruik v1.0 |
| Road works | BE | [GIPOD, event stream of mobility hindrances](https://gipod.api.vlaanderen.be/api/v1/ldes/mobility-hindrances) | Digitaal Vlaanderen | January 2021 to December 2026 | Modellicentie gratis hergebruik v1.0 |
| Detours | BE | [Werf_Lokale_omleidingen](https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs) | Agentschap Wegen en Verkeer | to December 2026 | Modellicentie gratis hergebruik v1.0 |
| Detours | BE | [Standaardomleidingen](https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs) | Agentschap Wegen en Verkeer | snapshot | Modellicentie gratis hergebruik v1.0 |
| Road works | BE | [Réseau routier régional, projets](https://geoservices.wallonie.be/arcgis/rest/services/MOBILITE/RES_ROUTIER_PROJETS/MapServer) | SPW Mobilité et Infrastructures | 2010 to 2018 | CC BY 4.0 |
| Road works | NL | [Planned works and events](https://opendata.ndw.nu/) | Nationaal Dataportaal Wegverkeer | snapshot, 22 December 2026 | CC0 1.0 |
| Limit signs | BE | [Verkeersborden, signs C21, C23, C25, C27 and C29](https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs) | Agentschap Wegen en Verkeer and municipalities | snapshot, December 2026 | Modellicentie gratis hergebruik v1.0 |
| Limit signs | NL | [Traffic signs, types C17 to C21](https://opendata.ndw.nu/) | Nationaal Dataportaal Wegverkeer | 5 December 2026 | CC0 1.0 |
| Dangerous points | BE | [Gevaarlijke punten 2018 to 2025](https://geoserver.gis.cloud.mow.vlaanderen.be/geoserver/wfs) | Departement Mobiliteit en Openbare Werken | 2018 to 2025 | Modellicentie gratis hergebruik v1.0 (2018 to 2024), Gratis Open Data Licentie Vlaanderen (2025) |
| Safety measures | BE | [Kleine verkeersveiligheidsingrepen](https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs) | Agentschap Wegen en Verkeer | to December 2026 | Modellicentie gratis hergebruik v1.0 |
| Pavement surface | NL | [KernGIS droog, surface layer](https://geo.rijkswaterstaat.nl/services/ogc/gdr/kerngis_droog/ows) | Rijkswaterstaat | snapshot, December 2026 | CC0 |
| Pavement surface | BE | [Toplagen](https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs) | Agentschap Wegen en Verkeer | historical archive of 2019 | Modellicentie gratis hergebruik v1.0 |
| Traffic counts | BE | [Traffic indicators, volume per segment and month](https://indicatoren.verkeerscentrum.be) | Vlaams Verkeerscentrum | 2013 to November 2026 | Gratis Open Data Licentie Vlaanderen |
| Traffic counts | BE NL DE | [Telraam LDES](https://ldes.telraam-api.net/measurements/by-time) | Telraam | 13 October 2026 | CC0 |
| Traffic counts | NL | [INWEVA 2025](https://data.overheid.nl/dataset/84377-inweva-weekdagen-2025) | Rijkswaterstaat | 2025 | CC0 |
| Traffic counts | NL | [Traffic volumes on provincial roads](https://geodata.zuid-holland.nl/geoserver/verkeer/wfs) | Provincie Zuid-Holland | 2010 to 2025 | public domain |
| Traffic counts | DE | [Straßenverkehrszählung 2021](https://www.strassen.nrw.de/de/periodische-verkehrszaehlungen.html) | Straßen.NRW | 2021 | dl-de/zero-2-0 |
| Road links with modelled traffic | BE NL DE | [Modelled Light and Heavy duty Annual Daily Traffic on all European roads](https://doi.org/10.5281/zenodo.22638377) | Markelj, Grythe, Schneider, Mijling and Lopez-Aparicio (2026) | 2026 | CC BY 4.0 |
| Regions | BE NL DE | [NUTS 2024 level 3](https://gisco-services.ec.europa.eu/distribution/v2/nuts/) | Eurostat GISCO | 2024 | codes only in the files; outlines not redistributed |

Full description of each source, with what it is used for and how often it changes: [CATALOGUE.csv](CATALOGUE.csv).

### Sources that are not in the files

The code can read five more sources. Their records are not published here, because the terms do not permit redistribution or do not state it. A user who fetches them can build a fuller version on their own machine (see Rebuilding).

| Source | Holder | Reason |
|---|---|---|
| Ouvrages d'art régionaux (BDOA) | SPW Mobilité et Infrastructures | the terms of SPW permit free use, but no redistribution to third parties. The code can read the file when you fetch it yourself |
| List of 41 structures with condition class, annex to the note VR 2021 1607 DOC.0913 | Vlaamse Regering | no terms of reuse were found for this annex. The code can read the list when you add it yourself |
| Autobahn API | Die Autobahn GmbH des Bundes | the documentation of the API states no licence. The code can read a file that you fetch yourself |
| Waarden telposten | Agentschap Wegen en Verkeer | it is not confirmed that the open data licence of AWV covers these files. The code can read them when you fetch them yourself |
| Straatvinken | University of Antwerp, HIVA KU Leuven and Ringland Academie | no terms of reuse were found on the pages read. The code can read the files when you fetch them yourself |

Consequences: no regional bridges of Wallonia (only bridges over waterways), no works for Germany, no counts of AWV loops, and a condition mark for 17 bridges of Flanders only.

## Getting the data

### On the map

https://sabaazdn73.github.io/open-road-safety-data-be-nl-de/ shows the bridges in five classes, works with a closure or on a structure, injury crashes, counting places and limit signs. "Data of a region" and "Data around a point" save all tables of that place as CSV files in one ZIP file. Each card saves its item as an Excel file or a GeoJSON file.

### One file by address

Every file has a fixed address under the tag v1.0.0. [files.json](files.json) lists all files with their address, size, number of rows and SHA-256 value.

```python
import pandas as pd
base = "https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/v1.0.0/"
bridges = pd.read_parquet(base + "clusters/bridges_BE.parquet")
crashes = pd.read_parquet(base + "data/crashes/BE.parquet", columns=["crash_id", "year", "severity", "lon", "lat", "nuts3"])
```

```sql
-- DuckDB
INSTALL httpfs; LOAD httpfs;
SELECT nuts3, count(*) AS bridges
FROM 'https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/v1.0.0/clusters/bridges_DE.parquet'
WHERE condition_value >= 3.0 GROUP BY nuts3 ORDER BY bridges DESC;
```

### All files, and the data of one place

```
git clone --depth 1 https://github.com/sabaazdn73/open-road-safety-data-be-nl-de      # about 400 MB with the map
cd open-road-safety-data-be-nl-de
pip install pandas pyarrow

python code/extract.py --region BE211 --out antwerp                    # all tables of one region
python code/extract.py --near 4.4025 51.2194 --km 2 --out point        # everything within 2 km of a point
python code/extract.py --bbox 4.3 51.15 4.5 51.3 --out box             # everything in a rectangle
python code/extract.py --bridge BR-BE-000181 --out one_bridge          # every record of one bridge
python code/extract.py --road N0020 --out n2                           # one road number (N2)
```

Without git: `python code/download.py crashes works --country BE` fetches single tables by address (the script and files.json are enough).

extract.py writes CSV, Parquet or GeoPackage (option --format) and adds the list of the sources used, with their licences.

## Checks

[CHECKS.md](CHECKS.md) lists 87 checks, all with the expected value: totals against the sources, unique keys, references between tables, places inside the country, equal fields and types in the three countries, and the sums of regions.csv. The share of crashes with coordinates is given per year and country.

## Limits

- A relation between a crash and a bridge, a road or a work is a relation in space. It is not evidence of a cause.
- The bridge lists differ in coverage. Flanders: all bridges of the reference map (GRB). Wallonia and Brussels: bridges over waterways only. Netherlands: national roads and bridges over waterways. Germany: federal roads. Measured against the road links marked as bridge in the traffic model, the lists of the Netherlands and Germany cover 91% and 93% of the motorway bridges, and 44% and 43% of the bridges of all road classes. Most bridges of provinces, states and municipalities are missing there.
- Condition marks have different scales. Germany: Zustandsnote 1.0 to 4.0 per part of a bridge. Flanders: a rating of 17 movable bridges. No open mark per bridge was found for the Netherlands.
- In Germany the field restriction means that the field Sperrung SV of the source is yes. The source does not define it further. 564 parts of German bridges have no coordinates in the source.
- The Dutch crash file gives the year, not the month or the day, and does not publish the severity of injuries. Dutch crashes that are placed only on a street or a municipality are not counted on road links.
- In Belgium a part of the crashes has no coordinates: see the table per year in CHECKS.md.
- Works: a period is the time for which space on the road was reserved or permitted. It is not proof of a continuous closure. 4,895 periods are longer than five years. The same works can be in GIPOD and in the AWV layer (4,998 are linked by number).
- Traffic per road link is modelled (NILU), not counted.
- Telraam counts are from one day (13 October 2026), in daylight, at places chosen by volunteers.
- Signs: 115 values are in another unit or misread in the source. The field value_plausible marks them.

## Rebuilding and refreshing

The scripts in code/ made the files of the release. [SOURCE_FILES.md](SOURCE_FILES.md) lists the source files that they read.

```
pip install -r requirements.txt
python code/refresh.py --list            # sources, how often they change, and whether a script can fetch them
python code/refresh.py --get monthly     # fetch what a script may fetch
python code/refresh.py --build           # make the tables, the clusters and the checks
EXCLUDE= python code/refresh.py --build  # also read the five sources that are not in the files, if you fetched them
```

Some sources show a check for people or need a new link each year. They are listed with the page to open and have to be fetched by hand. The rebuild was run on one machine and has not been repeated on a second machine yet. There is no automatic refresh.

## Licence and attribution

- Code: MIT ([LICENSE](LICENSE)).
- Joins, cluster identifiers and fields added in this dataset: CC BY 4.0.
- Every source keeps its own terms. [DATA_LICENCES.md](DATA_LICENCES.md) gives the attribution line of each holder. Keep these lines when you reuse the files.
- Region outlines on the map: (c) EuroGeographics for the administrative boundaries. They are not part of the files.

## How to refer to this dataset

Azadegan, S. (2026). Open road safety data for Belgium, the Netherlands and Germany, version 1.0.0. https://github.com/sabaazdn73/open-road-safety-data-be-nl-de

## Contact

Saba Azadegan, independent researcher. Questions, errors and sources that should be added: please open an issue in this repository.
