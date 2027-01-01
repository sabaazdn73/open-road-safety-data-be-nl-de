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

| Files | What is in them | From where |
|---|---|---|
| **Crashes**<br>[crashes](data/crashes), [dangerous_points](data/dangerous_points) | registered crashes with year, severity, road users and, for most of them, the place. Month and hour in Belgium and Germany. Light and weather where the source gives them. The official lists of dangerous points in Flanders and Brussels | BE: Statbel, MOW, Brussels Mobility. NL: Rijkswaterstaat (BRON). DE: statistical offices (Unfallatlas) |
| **Main roads: crashes and traffic per year**<br>[road_sections](data/road_sections), [road_section_years](data/road_section_years), [clusters/roads](clusters) | sections of main roads with their length, their crashes per year and, where it is known, their traffic per year. Not for Wallonia, and in Germany only at permanent counters. Numbered roads as a whole | joined here from the crashes and the traffic volumes |
| **Junctions**<br>[road_junctions](data/road_junctions) | junctions in Flanders, Brussels and the Netherlands with their roads, speed limits and crashes | joined here from the crashes and the road registers |
| **Roads**<br>[road_segments](data/road_segments), [road_stretches](data/road_stretches) | road segments of Flanders, Brussels and the Netherlands and the regional roads of Wallonia, with speed limit, lanes, width, class, manager and limits of mass and size, as far as they are known | BE: AWV, Digitaal Vlaanderen (Wegenregister), SPW, Brussels Mobility. NL: Rijkswaterstaat |
| **Along the road**<br>[road_features](data/road_features), [traffic_signs](data/traffic_signs), [limit_signs](data/limit_signs), [reference_points](data/reference_points), [transport_routes](data/transport_routes) | barriers and signs in Belgium and the Netherlands. Medians, crossings, kilometre posts and the routes for exceptional transport in Belgium. Hard shoulders and bays in the Netherlands | BE: AWV, SPW, Brussels Mobility. NL: Rijkswaterstaat, NDW, province of Zuid-Holland |
| **Cycle paths**<br>[cycle_paths](data/cycle_paths), [cycle_path_condition](data/cycle_path_condition) | the cycle paths along the regional roads of Flanders, and a class of evenness or layout | BE: AWV, MOW |
| **Counted traffic**<br>[traffic_per_year](data/traffic_per_year), [counts](data/counts), [counts_hourly](data/counts_hourly), [count_sites](data/count_sites), [street_counts](data/street_counts), [section_volumes](data/section_volumes), [traffic_loads](data/traffic_loads) | vehicles per day at a place in a year, a month or an hour. Cyclists and pedestrians on some streets. Lorries and axles in Germany. A part of the Dutch volumes is modelled by the road manager (field method). The source of section_volumes does not say which values were counted | BE: Verkeerscentrum, AWV, Departement Omgeving. NL: Rijkswaterstaat (INWEVA) and five provinces. DE: BASt, Straßen.NRW. All three: Telraam |
| **Modelled traffic**<br>[links](data/links) | light and heavy vehicles per day on every road link of a model, and the crashes on it | Markelj and others (2026), NILU |
| **Bridges**<br>[clusters/bridges](clusters), [bridges](data/bridges), [bridge_outlines](data/bridge_outlines), [bridge_condition](data/bridge_condition), [bridge_closures](data/bridge_closures), [structures](data/structures) | the bridges in the lists of the holders, with place, road, size, material, year, condition, limits, and the works and crashes near them, as far as they are known. Start with the first file | BE: Digitaal Vlaanderen, MOW, Vlaams Parlement, Brussels Mobility, pages of the bridge owners. NL: Rijkswaterstaat, two provinces. DE: BASt. BE and DE, bridges over waterways: Rijkswaterstaat |
| **Works and closures**<br>[works](data/works), [clusters/works_sites](clusters), [detours](data/detours), [pavement_works](data/pavement_works), [safety_measures](data/safety_measures) | works and events in Belgium and the Netherlands with place, period and class of closure. Detours. Small safety measures | BE: AWV, Digitaal Vlaanderen (GIPOD), SPW. NL: NDW |
| **Pavement**<br>[pavement_surface](data/pavement_surface) | the type of surface, and in the Netherlands the date of laying where it is known | BE: AWV. NL: Rijkswaterstaat, two provinces |
| **Links between the tables**<br>[crash_segments](data/crash_segments), [count_site_segments](data/count_site_segments), [road_section_segments](data/road_section_segments), [section_volume_segments](data/section_volume_segments), [clusters/bridge_members](clusters), [clusters/bridge_segments](clusters) | which road segment belongs to a crash, a counter, a section or a bridge, and which records belong to a bridge | made here, with the rules of [METHODS.md](METHODS.md) |
| **For Excel and QGIS**<br>[ready](ready) | the bridges of the three countries as Excel files and as map layers | made here from the tables |
| **Regional roads of Wallonia**<br>[noncommercial](noncommercial) | traffic volumes of 2024 and 2025. Non-commercial use only | BE: SPW (Trafiroutes) |
| **Summaries**<br>[compiled](compiled) | crashes per year, official totals, coverage, breaks in the series and quality | made here from the tables. The official totals come from the statistical offices |
| **A study with the data**<br>[volume_and_crashes](analysis/volume_and_crashes) | do injury crashes follow the traffic volume of the same road? Text, figures, code and results | made here from the sections of main roads |

BE Belgium, NL Netherlands, DE Germany. AWV: Agentschap Wegen en Verkeer. BASt: Bundesanstalt für Straßen- und Verkehrswesen. MOW: Departement Mobiliteit en Openbare Werken. NDW: Nationaal Dataportaal Wegverkeer. SPW: Service public de Wallonie.

Each folder of data/ holds one Parquet file per country, for example BE.parquet. In clusters/ the country stands in the name. [Every table with its rows and years](guide/tables.md) | [Every source with its address, period and licence](SOURCES.md) | [How to open the files](guide/get-the-data.md)

<!-- numbers: written by code/overview.py -->
| | Belgium | Netherlands | Germany |
|---|---|---|---|
| Injury crashes | 326,515 | 210,260 | 2,219,353 |
| Sections of main roads with their crashes per year | 7,561 | 4,720 | 2,329 |
| Junctions with their crashes | 239,517 | 474,446 | none |
| Road segments | 645,288 | 1,676,590 | none |
| Traffic volumes: places and years | 39,204 | 128,223 | 43,490 |
| Bridges and other structures | 5,738 | 7,151 | 41,509 |
| Works, events and closures | 752,876 | 9,231 | none |
| Pavement sections | 23,236 | 189,210 | none |
| Years of the crashes | 2017 to 2025 | 2016 to 2025 | 2017 to 2025 |
<!-- end of the numbers -->

## How good the data are

*Complete*: how much of what should be there is there, or in how many rows the field is filled. *Right*: how often the data agree with a second source or a known answer. **High**: 95% or more. **Medium**: 80% up to 95%. **Low**: below 80%. Of a series of years the lowest year counts. "Not certain": the test is small or the share lies close to a limit, so that the level can be another one. BE Belgium, FL Flanders, NL Netherlands, DE Germany. An area that is not named has no data or was not tested.

<!-- level: written by code/data_level.py -->
| Data | Complete | Right | Good for | Not for |
|---|---|---|---|---|
| **Injury crashes** | **High** BE 100%<br>**Medium** DE from 2019 89%, NL persons killed 81% (not certain)<br>**Low** DE 2017 and 2018 65% | **High** BE 99%, DE 99%<br>hour and light fit the sun<br>**Medium** NL 92%<br>built-up area fits the register | numbers per region in one country; per year after a look at the [breaks](compiled/series_breaks.csv) | a ranking of countries; crashes that nobody reported |
| **Road segment of a crash** | **Low** NL 35%, BE 32% | **Medium** FL 90%<br>fits the kind of road of the police | crashes away from junctions | all crashes of a road |
| **Yearly traffic volumes, motorways** | **High** FL 96%<br>**Medium** NL 83%<br>**Low** DE 55%<br>NL observed volumes only 63% | **High** FL with NL 95% (not certain)<br>**Medium** DE with NL 86% (not certain)<br>two countries agree within 10% at the border | traffic per year on main roads | traffic on a given day or hour |
| **Yearly traffic volumes, other main roads** | **Low** DE federal roads 69%, NL provincial roads 31%, FL regional roads none | not tested | places with a counter | regional roads of Flanders in a given year |
| **Modelled traffic, one direction** | **High** BE 100%, NL 100%, DE 100%<br>the model gives a value for every link | **Low** BE 79% (not certain), NL 76%, DE 68%<br>within a factor of two of a count | a rough picture of a region | one road; heavy vehicles |
| **Speed limits** | **High** NL 96%<br>**Medium** FL 87% | **Medium** NL 90%<br>**Low** FL 71%<br>equal to OpenStreetMap | NL: classes of speed. FL: a rough class | legal proof; an earlier year |
| **Lanes of main roads** | **Medium** FL 91%, NL 86% | **Medium** NL 84%<br>equal in two registers<br>FL not tested | main roads | streets; roads without marked lanes |
| **Bridges on motorways** | **Medium** DE 94%, FL 93%, NL 90% | **High** FL 97% (not certain), NL 95% (not certain)<br>records joined to the right road (FL) or structure (NL), all roads<br>DE not tested | lists of bridges per road | the strength of a bridge |
| **Bridges on all roads** | **Medium** FL 90%<br>**Low** DE 44%, NL 43% | as above | bridges on all roads of Flanders | the number of bridges per country |
| **Condition of bridges** | **High** DE 96%<br>**Low** BE 10%, NL none | not tested, the mark is that of the owner | the bridges of the German federal roads as a group | one bridge; a comparison of countries |
| **Kind of road works** | **Medium** FL road agency 94.7%<br>**Low** BE all holders 6% | **Medium** FL 93%<br>where the words name a class | works of the Flemish road agency | works of municipalities |
| **Closed roads** | not known, no list to compare with | **Low** FL 40%<br>two registers agree<br>**Low** FL 26%<br>the traffic fell by more than a fifth | finding places for a closer look | proof that a road was closed |
| **Type of pavement** | **High** FL roads of the agency over 99%<br>**Low** NL state roads and two provinces 76% | not tested | the surface layer | the condition of the carriageway, which is in no table |
| **Files and keys** | an empty cell means no value, and not zero | **High** 100%<br>rows with a key of their own<br>**High** over 99%<br>references that find their row | joining the tables | [5 relations](DATA_QUALITY.md#relations-with-gaps) that miss 7% to 20% of their rows |
<!-- end of the level -->

The meaning of complete and right starts from the guide of the road safety agency of the United States (NHTSA) for the quality of traffic records ([report DOT HS 813 544](https://rosap.ntl.bts.gov/view/dot/78153), 2024, p. 16). That guide sets no fixed limits. The limits of 95% and 80% are a choice of this project, and the project made the tests itself: no outside party has checked them. A level holds for a kind of data and not for one record. [How each level was found, for whom the data are useful, and what was not tested](guide/data-level.md)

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
| Quality | [how good the data are](guide/data-level.md), [quality report](DATA_QUALITY.md), [quality of each field](FIELD_QUALITY.csv), [all limits](LIMITS.md), [checks](CHECKS.md) |
| Methods | [how errors are found and records joined](METHODS.md), [tests of the methods](methods), [the tables as a database with rules](sql) |
| Use in research | [research questions](RESEARCH_USE.md), [a study: do crashes follow the volume of the same road?](analysis/volume_and_crashes), [short examples](examples), [work with an assistant](AGENT_SETUP.md) |
| Sources | [holders and licences](SOURCES.md), [attribution lines](DATA_LICENCES.md), [build the files again](REPRODUCE.md) |
| Project | [licence](guide/about.md), [changes per version](CHANGELOG.md), [how to contribute](CONTRIBUTING.md) |

## Reference and contact

Azadegan, S. (2026). Open road safety data for Belgium, the Netherlands and Germany, version 2.0.2. Zenodo. https://doi.org/10.5281/zenodo.25568485

[Licence and attribution](guide/about.md#licence-and-attribution). Questions, errors and new sources: please open an issue.

AI was used as an assistant in preparing this dataset.
