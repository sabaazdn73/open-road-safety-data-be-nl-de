<img src="docs/banner.png" alt="Open road safety data: Belgium, the Netherlands, Germany. Logo with an arch bridge on pavement layers drawn as a data matrix. Published, live in the plugin directory of Claude" width="100%">

# Open road safety data for Belgium, the Netherlands and Germany

Crashes, roads, traffic, bridges, works and pavement of three countries, from public sources, in tables with the same fields and joined per road, per bridge and per region. It is meant for researchers and for engineers who work on roads, road safety, pavements and bridges.

Version 1.8.0. Data as of 22 to 26 December 2026. [Map](https://sabaazdn73.github.io/open-road-safety-data-be-nl-de/) | [Get the data](#get-the-data) | [What is in it](#what-is-in-it) | [Which table for which question](#which-table-for-which-question) | [Read this first](#read-this-before-you-use-a-number) | [Documents](#documents)

| | |
|---|---|
| Use it for | overviews of a road, a region or a country, the choice of places for a closer look, and research on crashes, traffic, works and bridges |
| Do not use it for | a permit or a route for a transport, the assessment of a structure, legal proof of a speed limit, or a ranking of countries |
| Commercial use | allowed for all files except the folder [noncommercial/](noncommercial/README.md). Name the holders of the sources: each extract has a file attribution.txt with the text to copy |
| Crashes | Belgium 2017 to 2025, Netherlands 2016 to 2025, Germany 2017 to 2025 with all states from 2020. For injury crashes in the three countries use injury_crash = 1. The Dutch table also holds crashes with damage only |
| Bridges | Flanders: all bridges of the reference map. Wallonia and Brussels: over waterways only. Netherlands: state roads and waterways. Germany: federal roads |
| Works and speed limits | works: Flanders, some of Wallonia, and one day of the Netherlands; none for Germany. Speed limits from a register: Flanders, Brussels and the Netherlands |
| Units | places in WGS 84 (EPSG:4326) in the fields lon and lat, lengths in metres unless the name of the field ends in km, traffic in vehicles per day, mass in tonnes, speed in km/h. The unit of each field is in [DATA_DICTIONARY.md](DATA_DICTIONARY.md) |
| An empty cell | the source gives no value, or a join or a test found nothing or does not apply. It does not mean zero, no or none |
| Quality | tested by the elements of ISO 19157, with the results in [DATA_QUALITY.md](DATA_QUALITY.md), and field by field in [FIELD_QUALITY.csv](FIELD_QUALITY.csv) |

## Get the data

**Without a program.** [ready/](ready) holds the bridges of each country as an Excel file, and two GeoPackages for QGIS: the points of all bridges, and the outlines of the bridges of Flanders and of the state roads of the Netherlands. On the [map](https://sabaazdn73.github.io/open-road-safety-data-be-nl-de/), "Data of a region" and "Data around a point" save the records of a place as CSV files.

**One command for a road, a town or a region.** It writes an Excel file, CSV files or a GeoPackage for QGIS, with the sources, the text for the attribution and the meaning of each field. pandas and pyarrow are enough for CSV; Excel needs openpyxl and GeoPackage needs geopandas.

```
git clone --depth 1 https://github.com/sabaazdn73/open-road-safety-data-be-nl-de
cd open-road-safety-data-be-nl-de
pip install pandas pyarrow openpyxl geopandas

python code/extract.py --region Hasselt --format xlsx --out hasselt       # a region, by name or by code
python code/extract.py --road E313 --region BE22 --format xlsx --out e313 # a road in a region
python code/extract.py --municipality Genk --year 2024 2025 --out genk    # a municipality, two years
python code/extract.py --near 4.4025 51.2194 --km 2 --out point           # all within 2 km of a point
python code/extract.py --bridge BR-BE-000181 --out bridge                 # all records of one bridge
python code/extract.py --region BE22 --format gpkg --out limburg          # layers for QGIS
```

**One file by its address**, in Python, R or SQL. [files.json](files.json) lists all Parquet files with size, rows and SHA-256.

```python
import pandas as pd
base = "https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/main/"
crashes = pd.read_parquet(base + "data/crashes/BE.parquet", columns=["crash_id", "year", "severity", "lon", "lat", "nuts3"])
```

```r
library(arrow)
base <- "https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/main/"
bridges <- read_parquet(paste0(base, "clusters/bridges_BE.parquet"))
```

```sql
-- DuckDB
INSTALL httpfs; LOAD httpfs;
SELECT year, count(*) FROM 'https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/main/data/crashes/NL.parquet'
WHERE injury_crash = 1 GROUP BY year ORDER BY year;
```

For work that others must be able to repeat, put the tag of the version (v1.8.0) in the place of main. Six short scripts with their output, and one for R, are in [examples/](examples).

**With an assistant.** The data can be used from Claude, Codex, ChatGPT, Gemini, Cursor, GitHub Copilot and others by address, as a skill or as a local server: [AGENT_SETUP.md](AGENT_SETUP.md).

## What is in it

One Parquet file per table and country: `data/<table>/<country>.parquet`, and `clusters/<name>_<country>.parquet`. The numbers are rows. Years of works are those of 98% of the records.

<!-- tables: written by code/overview.py -->
| Subject | Table | One row is | Belgium | Netherlands | Germany | Years |
|---|---|---|---|---|---|---|
| Crashes | crashes | a registered crash. Belgium and Germany: injury crashes; Netherlands: damage only as well | 326,515 | 1,237,603 | 2,219,353 | BE 2017 to 2025, NL 2016 to 2025, DE 2017 to 2025 |
| Crashes | crashes, injury_crash = 1 | of these, injury crashes | 326,515 | 210,260 | 2,219,353 | the same |
| Crashes | crash_segments | a crash with its road segment and junction | 247,727 | 944,152 | none | crashes of 2017 to 2025 (BE), 2016 to 2025 (NL) |
| Crashes | dangerous_points | a place on an official list of dangerous points | 2,853 | none | none | 2018 to 2025 |
| Roads | road_segments | a road segment with speed limit, width, lanes, class and limits of mass and size | 645,288 | 1,676,590 | none | state of December 2026 |
| Roads | road_stretches | a stretch of a state road with one number of lanes, speed limit or surface | none | 28,442 | none | state of December 2026 |
| Roads | traffic_signs | a traffic sign on priority, speed, crossing, warning and others | none | 1,002,674 | none | state of December 2026 |
| Roads | limit_signs | a sign that limits mass, axle load, height, width or length | 14,579 | 15,934 | none | state of December 2026 |
| Roads | transport_routes | a segment of a network for exceptional or long transport, with its limits | 111,043 | none | none | state of December 2026 |
| Roads | road_features | a barrier, median, junction, crossing, hard shoulder or other object | 45,100 | 18,913 | none | state of December 2026 |
| Roads | cycle_paths | a section of a cycle path along a regional road | 60,229 | none | none | state of December 2026 |
| Roads | cycle_path_condition | a section of a cycle path with a class of evenness or layout | 136,062 | none | none | 2015 to 2021 |
| Roads | reference_points | a kilometre post | 93,644 | none | none | state of December 2026 |
| Roads | clusters/roads | a numbered road with length, crashes, volume and bridges | 822 | 584 | 510 | state of December 2026 |
| Traffic | traffic_per_year | a counting place and a year with one volume per day; the first choice for traffic | 39,204 | 128,223 | 43,490 | BE 2007 to 2026, NL 2010 to 2025, DE 2003 to 2025 |
| Traffic | traffic_loads | a permanent counter and a year with classes of lorries and axle passages | none | none | 32,908 | 2003 to 2025 |
| Traffic | count_sites | a counting place | 5,502 | 16,029 | 13,340 | BE 2007 to 2026, NL 2010 to 2026, DE 2003 to 2026 |
| Traffic | counts | one count value: place, period, quantity | 777,441 | 252,736 | 86,646 | BE 2007 to 2026, NL 2010 to 2026, DE 2003 to 2026 |
| Traffic | counts_hourly | a mean volume per hour of the day | 35,084 | 17,354 | none | BE 2007 to 2016, NL 2025 |
| Traffic | street_counts | a street with volumes of cars, heavy vehicles, cyclists and pedestrians, and the V85 | 1,598 | 214 | 288 | April to October 2026 |
| Traffic | section_volumes | a section of a main road with one yearly volume | 9,164 | none | none | level of 2019 |
| Traffic | section_volume_segments | a road segment along such a section | 49,266 | none | none | level of 2019 |
| Traffic | count_site_segments | a counting place and a road segment to which it belongs | 3,906 | 21,671 | none | state of December 2026 |
| Traffic | links | a road link with modelled traffic | 390,889 | 675,706 | 3,290,486 | published in 2026; the source states no reference year |
| Bridges | clusters/bridges | a bridge or other structure, with the best value of every source; the first choice for bridges | 5,738 | 7,144 | 41,509 | state of December 2026 |
| Bridges | clusters/bridge_members | a record of another table that belongs to a bridge | 124,743 | 202,852 | 243,330 | state of December 2026 |
| Bridges | clusters/bridge_segments | a road segment that meets the outline of a bridge | 11,728 | none | none | state of December 2026 |
| Bridges | bridge_outlines | the outline of a bridge | 5,495 | 5,612 | none | state of December 2026 |
| Bridges | bridges | a record of one source: a bridge or a part of it | 6,361 | 9,553 | 54,549 | state of December 2026 |
| Bridges | bridge_condition | a structure with its condition class in the lists of the Flemish administration | 2,825 | none | none | lists of 2020, 2022 and 2026 |
| Bridges | bridge_closures | a closure or restriction of a bridge | 15 | none | none | 2019 to 2026 |
| Bridges | structures | a structure in the list of a road authority | 191 | 8,522 | none | state of December 2026 |
| Works | works | a work or event with place, period and closure | 752,876 | 9,231 | none | BE 2014 to 2026, NL 2024 to 2027 |
| Works | clusters/works_sites | a site of works with a closure or narrowed lanes, all periods together | 603,498 | none | none | 2021 to 2026 |
| Works | detours | a detour line | 22,860 | 9,150 | none | state of December 2026 |
| Works | pavement_works | a period of pavement works in the province of Limburg, with a class | 839 | none | none | 2011 to 2029 |
| Works | safety_measures | a small safety measure of the road agency | 888 | none | none | state of December 2026 |
| Pavement | pavement_surface | a section with one type of surface, and in the Netherlands the date of laying | 23,236 | 189,210 | none | BE archive of 2019, NL December 2026 |
<!-- end of the tables -->

The same list with first and last year per country is in [compiled/tables_overview.csv](compiled/tables_overview.csv). Volumes on the regional roads of Wallonia are in [noncommercial/](noncommercial/README.md).

## Which table for which question

| Question | Start with | Then join | Look out for |
|---|---|---|---|
| How many injury crashes per year, road or region? | crashes, with injury_crash = 1 | nuts3, road_label or municipality | compare years inside a country, not levels between countries |
| How do crashes relate to the road and its traffic? | crashes and crash_segments | road_segments by segment_id; section_volume_segments (Flanders) or count_site_segments, then traffic_per_year | certain = yes leaves out most crashes at junctions; see [RESEARCH_USE.md](RESEARCH_USE.md) |
| Which bridges lie on a road, and in which state are they? | clusters/bridges, by road_label | bridge_members for all records behind a row; bridge_segments (Flanders) for the roads | an empty class is an unknown class; see condition_known |
| Where can a heavy transport pass? | transport_routes and limit_signs | bridge_closures, works | it shows networks and signs and is not a permit; ask the road manager |
| Which works are planned on a road? | works, by road_label and start | detours by work_id | a period is reserved time and not proof of a closure |
| How much traffic is there? | traffic_per_year | count_sites by site_id | the fields directions, method and attention |
| What surface does a road have, and how old is it? | pavement_surface | road_label | date of laying for the Netherlands only; no condition |

Keys and joins of all tables: [AGENTS.md](AGENTS.md). How records of one bridge or road are put together: [STRUCTURE.md](STRUCTURE.md#clusters).

## Read this before you use a number

The full list, by subject, is in [LIMITS.md](LIMITS.md). The most important points:

1. A relation between a crash and a bridge, a road or a work is a relation in space. It is not evidence of a cause.
2. The bridge lists differ in coverage: all bridges of the reference map in Flanders, bridges over waterways in Wallonia and Brussels, national roads and waterways in the Netherlands, federal roads in Germany. Numbers of bridges cannot be compared between countries.
3. Condition marks have different scales in the sources. The classes of the Flemish structures have four steps in 2020 and five in 2026, and most of these structures have no link to a bridge of the clusters yet.
4. A part of the crashes has no exact place: 17% of the Belgian crashes of 2017 to 2021 and 5% from 2022 have no coordinates of their own, and the Dutch file places a crash on a junction, a hectometre post or the middle of a road segment (field location_level).
5. The classes of severity are not harmonised between the countries, and the Dutch file gives neither the severity of injuries nor the month. From 2020 to 2025 the files hold 75 injury crashes per fatal crash in Belgium, 41 in the Netherlands and 106 in Germany. The files do not explain this. Do not read a difference in injury crashes between the countries as a difference in safety.
6. Traffic per road link is modelled, holds one direction, and overstates heavy vehicles on main roads by a factor of two to four. Use the counts where there is one. Volumes of the Dutch national roads are counted for 63% on main carriageways and 47% on ramps, link roads and other parts (field method), and their series has breaks in 2016, 2020 and 2024.
7. The open counts on the regional roads of Flanders are of 2007 to 2018, older than most crashes and works. The table section_volumes adds one yearly volume for the main roads, at the level of 2019; it cannot show a change over time.
8. A period of works is the time for which space was reserved. It is not proof of a continuous closure. More than half of the GIPOD records only narrow a lane (closure is narrowed lanes).
9. The open sources give no pavement condition per road section, and no date of laying for Flanders. For 7,170 Flemish sections the date of the last works on the pavement is given.
10. A record can belong to several clusters. Do not add a cluster field over clusters.

## Documents

| Document | What it holds |
|---|---|
| [DATA_DICTIONARY.md](DATA_DICTIONARY.md) | every field with meaning, unit and share of filled cells |
| [code_lists.csv](code_lists.csv) | every value that a class can take, with its meaning and number of rows |
| [datapackage.json](datapackage.json) | the same for programs: type, unit, constraints, keys and relations of each table (Data Package, version 2) |
| [DATA_QUALITY.md](DATA_QUALITY.md) | completeness, consistency, accuracy of place, theme and time, with the measured results |
| [FIELD_QUALITY.csv](FIELD_QUALITY.csv) | origin, reliability, test and known error of each field |
| [LIMITS.md](LIMITS.md) | all limits by subject |
| [STRUCTURE.md](STRUCTURE.md) | tables, clusters, regions and road numbers |
| [SOURCES.md](SOURCES.md), [CATALOGUE.csv](CATALOGUE.csv) | the sources, their holders and licences, and what was left out |
| [DATA_LICENCES.md](DATA_LICENCES.md) | attribution line of each holder |
| [RESEARCH_USE.md](RESEARCH_USE.md) | research questions that the tables can support, and what to settle first |
| [REPRODUCE.md](REPRODUCE.md), [SOURCE_FILES.md](SOURCE_FILES.md), [source_checksums.csv](source_checksums.csv) | how to build the files again from the sources |
| [CHECKS.md](CHECKS.md) | the checks that every version has to pass |
| [CHANGELOG.md](CHANGELOG.md) | what changed in each version |
| [AGENTS.md](AGENTS.md), [llms.txt](llms.txt), [AGENT_SETUP.md](AGENT_SETUP.md) | for assistants and agents |
| [CONTRIBUTING.md](CONTRIBUTING.md) | how to report an error or add a source |

## Why this dataset exists

I compiled this dataset while preparing a doctoral research proposal for Hasselt University. For the United States a joined open dataset of crashes, road networks and traffic volumes exists: ML4RoadSafety (Nippani et al., NeurIPS 2023 Datasets and Benchmarks, arXiv:2311.00164). For Belgium, and for Flanders in particular, I found the sources only as separate files, with different formats, keys and languages. A search on 22 December 2026 showed no joined open dataset. This is not proof that none exists.

I therefore joined the open sources that I could reach, added the Netherlands and Germany where the same kind of source is open, and publish the result. The aim is that a researcher can take the data of any place without repeating this work.

The dataset contains records and joins in space. It contains no safety analysis and no model.

## Licence and attribution

- Code: MIT ([LICENSE](LICENSE)).
- Joins, cluster identifiers and fields added in this dataset: CC BY 4.0.
- The files in [noncommercial/](noncommercial/README.md) are only for use that is neither commercial nor advertising. This is the condition of their source, and it holds for these two files only.
- Every source keeps its own terms. [DATA_LICENCES.md](DATA_LICENCES.md) gives the attribution line of each holder. Keep these lines when you reuse the files.
- Region outlines on the map: (c) EuroGeographics for the administrative boundaries. They are not part of the files.

## How to refer to this dataset

Azadegan, S. (2026). Open road safety data for Belgium, the Netherlands and Germany, version 1.8.0. Zenodo. https://doi.org/10.5281/zenodo.25568485

GitHub shows this reference under "Cite this repository" ([CITATION.cff](CITATION.cff)).

Archived at Zenodo. DOI of all versions, which always leads to the latest one: https://doi.org/10.5281/zenodo.25568485. The page behind this DOI lists the DOI of each version. The files of earlier versions are not open any more; please use the latest version.

## Contact

Maintained by Saba Azadegan, independent researcher. Questions, errors and sources that should be added: please open an issue in this repository. [CONTRIBUTING.md](CONTRIBUTING.md) says what an issue or a pull request should hold.

AI was used as an assistant in preparing this dataset.

Keywords: road safety, injury crashes, bridges, bridge condition, pavement, pavement works, road works, work zones, lane closures, detours, traffic counts, traffic volume, speed limits, exceptional transport, cycle paths, road network, Flanders, Wallonia, Brussels, Belgium, the Netherlands, Germany, North Rhine-Westphalia.
