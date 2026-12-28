<img src="docs/banner.png" alt="Open road safety data: Belgium, the Netherlands, Germany. Logo with an arch bridge on pavement layers drawn as a data matrix. Published, live in the plugin directory of Claude" width="100%">

# Open road safety data for Belgium, the Netherlands and Germany

Crashes, roads, traffic, bridges, works and pavement of three countries, from public sources, in tables with the same fields. The tables are joined per road, per junction, per bridge and per region. The dataset is meant for researchers and for engineers who work on roads, road safety, pavements and bridges.

Version 2.0.2. Data as of 22 to 26 December 2026.

**[Open the map](https://sabaazdn73.github.io/open-road-safety-data-be-nl-de/)** | **[Get the data](guide/get-the-data.md)** | **[All tables](guide/tables.md)** | **[Which table for which question](guide/which-table.md)** | **[Read before you use a number](guide/before-you-use.md)**

## Why it exists

I compiled this dataset while preparing a doctoral research proposal for Hasselt University. For the United States a joined open dataset of crashes, road networks and traffic volumes exists: ML4RoadSafety (Nippani et al., NeurIPS 2023 Datasets and Benchmarks, arXiv:2311.00164). For Belgium, and for Flanders in particular, I found the sources only as separate files, with different formats, keys and languages. A search on 22 December 2026 showed no joined open dataset. This is not proof that none exists.

I therefore joined the open sources that I could reach, added the Netherlands and Germany where the same kind of source is open, and publish the result. The aim is that a researcher can take the data of any place without repeating this work.

The dataset contains records and joins in space. The data files hold no result of a safety analysis and no crash model. Some traffic volumes come from models; the field method tells it where the source does. A study made with the tables is in [analysis/](analysis/volume_and_crashes); its code, results and limits stand there.

## What is in it

<!-- numbers: written by code/overview.py -->
| | Belgium | Netherlands | Germany |
|---|---|---|---|
| Injury crashes | 326,515 | 210,260 | 2,219,353 |
| Sections of main roads with their crashes per year | 7,561 | 4,720 | 2,329 |
| Junctions with their crashes | 239,517 | 474,446 | none |
| Road segments | 645,288 | 1,676,590 | none |
| Traffic volumes: places and years | 39,204 | 128,223 | 43,490 |
| Bridges | 5,738 | 7,151 | 41,509 |
| Works, events and closures | 752,876 | 9,231 | none |
| Pavement sections | 23,236 | 189,210 | none |
| Years of the crashes | 2017 to 2025 | 2016 to 2025 | 2017 to 2025 |
<!-- end of the numbers -->

## Public data that you have to fetch yourself

Everyone can fetch these data, but their terms do not allow a copy here, or do not say whether a copy is allowed. So they are not in the files. The addresses were read in December 2026.

| Data | For where | What is in it | Useful for | Why it is not here |
|---|---|---|---|---|
| [Traffic per road segment, 2009 to 2021 (NSL)](https://www.cimlk.nl/documentatie/downloads/nsl-downloads/) and [2022 to 2025 (CIMLK)](https://www.cimlk.nl/downloaden), RIVM | Netherlands, all provinces | cars, medium and heavy lorries and buses per day, on 186,000 to 270,000 road segments a year, municipal and provincial roads included. One file per province and year. The volumes come from counts and from models, and the files do not say which; a value can stay the same for years | the traffic on roads without a counter, mostly busy roads | no licence is stated. The files of 2022 to 2025 ask for an e-mail address |
| [Straatvinken](https://www.straatvinken.be/index.php/voor-lokale-besturen), University of Antwerp, HIVA KU Leuven and Ringland Academie | Belgium, Flanders | 21,752 counts by residents, 2019 to 2026: cars, vans, lorries, buses, cyclists and pedestrians in one hour (17:00 to 18:00) on a Thursday in May. One Excel file per year | municipal streets, beside the 1,218 places in Flanders of street_counts | no terms were found |
| [Bridges of the regional roads (BDOA)](https://geoservices.wallonie.be/arcgis/rest/services/MOBILITE/BDOA/MapServer), SPW | Belgium, Wallonia | 6,286 bridges, culverts, walls and tunnels with type, material, length, manager and state of service. A map service, also for GIS programs | the Walloon bridges that are missing in the table bridges | free to use, not to pass on or to publish through a web service |
| [Autobahn API](https://verkehr.autobahn.de/o/autobahn/), Die Autobahn GmbH des Bundes | Germany, motorways | works and closures of today and announced ones, with place and period; 1,793 on 22 December 2026. JSON, one address per motorway | works in Germany, which are missing in the table works. It keeps no past, so save it regularly | no licence is stated |
| [41 structures with their condition class, July 2021](https://themis.vlaanderen.be/files/60ec984fd129f6000c000c86/download), Vlaamse Regering | Belgium, Flanders | number, name, municipality, manager and condition class of bridges and other structures. A document, not a data file | a state between the lists of 2020 and 2022 in the table bridge_condition | the document states no licence |
| [Largest mass, axle load, height, width and length per road segment](https://nationaalgeoregister.nl/geonetwork/srv/api/records/db1fa1a1-b2f6-4a06-9dd3-780b622043bf), RDW | Netherlands | the limits for lorries on the road network | a second source beside the limits in road_segments | the licence asks for consent before the data are passed on |
| [Outlines of the regions, NUTS 2024](https://gisco-services.ec.europa.eu/distribution/v2/nuts/), Eurostat GISCO | the three countries | the borders behind the field nuts3 | maps per region | the right of use cannot be passed on. Non-commercial use only |

The code can read five of them: Straatvinken, BDOA, the Autobahn API, the list of 2021 and the outlines. [SOURCE_FILES.md](SOURCE_FILES.md) says where the files must lie and [REPRODUCE.md](REPRODUCE.md#6-files-in-a-form-of-this-project) in which form. Set the variable EXCLUDE to an empty value, because the build skips the first four by default. Data that need a sign-in or a request are in [SOURCES.md](SOURCES.md#data-behind-a-sign-in-or-a-request).

## More pages

| Subject | Pages |
|---|---|
| Fields and tables | [every field](DATA_DICTIONARY.md), [values of the classes](code_lists.csv), [structure and joins](STRUCTURE.md), [description for programs](datapackage.json) |
| Quality | [quality report](DATA_QUALITY.md), [quality of each field](FIELD_QUALITY.csv), [all limits](LIMITS.md), [checks](CHECKS.md) |
| Methods | [how errors are found and records joined](METHODS.md), [tests of the methods](methods), [the tables as a database with rules](sql) |
| Use in research | [research questions](RESEARCH_USE.md), [a study: do crashes follow the volume of the same road?](analysis/volume_and_crashes), [short examples](examples), [work with an assistant](AGENT_SETUP.md) |
| Sources | [holders and licences](SOURCES.md), [attribution lines](DATA_LICENCES.md), [build the files again](REPRODUCE.md) |
| Project | [licence](guide/about.md), [changes per version](CHANGELOG.md), [how to contribute](CONTRIBUTING.md) |

## Reference and contact

Azadegan, S. (2026). Open road safety data for Belgium, the Netherlands and Germany, version 2.0.2. Zenodo. https://doi.org/10.5281/zenodo.25568485

[Licence and attribution](guide/about.md#licence-and-attribution). Questions, errors and new sources: please open an issue.

AI was used as an assistant in preparing this dataset.
