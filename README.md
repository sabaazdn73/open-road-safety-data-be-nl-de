<img src="docs/banner.png" alt="Open road safety data: Belgium, the Netherlands, Germany. Logo with an arch bridge on pavement layers drawn as a data matrix. Published, live in the plugin directory of Claude" width="100%">

# Open road safety data for Belgium, the Netherlands and Germany

Crashes, roads, traffic, bridges, works and pavement of three countries, from public sources, in tables with the same fields. The tables are joined per road, per junction, per bridge and per region. The dataset is meant for researchers and for engineers who work on roads, road safety, pavements and bridges.

Version 2.0.0. Data as of 22 to 26 December 2026.

**[Open the map](https://sabaazdn73.github.io/open-road-safety-data-be-nl-de/)** | **[Get the data](guide/get-the-data.md)** | **[All tables](guide/tables.md)** | **[Which table for which question](guide/which-table.md)** | **[Read before you use a number](guide/before-you-use.md)**

## Why it exists

I compiled this dataset while preparing a doctoral research proposal for Hasselt University. For the United States a joined open dataset of crashes, road networks and traffic volumes exists: ML4RoadSafety (Nippani et al., NeurIPS 2023 Datasets and Benchmarks, arXiv:2311.00164). For Belgium, and for Flanders in particular, I found the sources only as separate files, with different formats, keys and languages. A search on 22 December 2026 showed no joined open dataset. This is not proof that none exists.

I therefore joined the open sources that I could reach, added the Netherlands and Germany where the same kind of source is open, and publish the result. The aim is that a researcher can take the data of any place without repeating this work.

The dataset contains records and joins in space. The data files hold no result of a safety analysis and no model. A study made with the tables is in [analysis/](analysis/volume_and_crashes); its code, results and limits stand there.

## What is in it

<!-- numbers: written by code/overview.py -->
| | Belgium | Netherlands | Germany |
|---|---|---|---|
| Injury crashes | 326,515 | 210,260 | 2,219,353 |
| Sections of main roads with a traffic volume and crashes per year | 7,561 | 4,720 | 2,329 |
| Junctions with their crashes | 239,517 | 474,446 | none |
| Road segments | 645,288 | 1,676,590 | none |
| Traffic volumes: places and years | 39,204 | 128,223 | 43,490 |
| Bridges | 5,738 | 7,144 | 41,509 |
| Works and closures | 752,876 | 9,231 | none |
| Pavement sections | 23,236 | 189,210 | none |
| Years of the crashes | 2017 to 2025 | 2016 to 2025 | 2017 to 2025 |
<!-- end of the numbers -->

Coverage differs per country. Belgian roads, junctions and works are mainly those of Flanders, and most of its sections have one volume of the level of 2019 and none per year. The Dutch works are a picture of one day. The German bridges are those of the federal roads, and all German states have crashes from 2020 on.

## A first extract

```
git clone --depth 1 https://github.com/sabaazdn73/open-road-safety-data-be-nl-de
cd open-road-safety-data-be-nl-de
pip install pandas pyarrow openpyxl
python code/extract.py --region Hasselt --format xlsx --out hasselt
```

The clone downloads about 560 MB. The last line writes a folder with an Excel file of all tables for the region of Hasselt (NUTS level 3, larger than the town), the sources and the meaning of each field. For the town alone use `--municipality Hasselt`. Other ways, without a program or in Python, R and SQL: [Get the data](guide/get-the-data.md).

## Three things to know first

1. A crash near a bridge or a work is a relation in space, not a cause.
2. Levels cannot be compared between the countries: crashes are registered differently, and the bridge lists cover different roads.
3. An empty cell means that the source gives no value, or that a join found nothing. It does not mean zero.

The other limits: [Read before you use a number](guide/before-you-use.md).

## More pages

| Subject | Pages |
|---|---|
| Fields and tables | [every field](DATA_DICTIONARY.md), [values of the classes](code_lists.csv), [structure and joins](STRUCTURE.md), [description for programs](datapackage.json) |
| Quality | [quality report](DATA_QUALITY.md), [quality of each field](FIELD_QUALITY.csv), [all limits](LIMITS.md), [checks](CHECKS.md) |
| Methods | [how errors are found and records joined](METHODS.md), [tests of the methods](methods), [the tables as a database with rules](sql) |
| Use in research | [research questions](RESEARCH_USE.md), [a study: do crashes follow the volume of the same road?](analysis/volume_and_crashes), [short examples](examples), [work with an assistant](AGENT_SETUP.md) |
| Sources | [holders and licences](SOURCES.md), [attribution lines](DATA_LICENCES.md), [build the files again](REPRODUCE.md) |
| Project | [licence, how to refer to it](guide/about.md), [changes per version](CHANGELOG.md), [how to contribute](CONTRIBUTING.md) |

## Licence, reference and contact

Code: MIT. Joins and added fields: CC BY 4.0. Every source keeps its own terms, and the folder [noncommercial/](noncommercial/README.md) is neither for commercial use nor for advertising: [details](guide/about.md#licence-and-attribution).

Azadegan, S. (2026). Open road safety data for Belgium, the Netherlands and Germany, version 2.0.0. Zenodo. https://doi.org/10.5281/zenodo.25568485

Questions, errors and new sources: please open an issue.

AI was used as an assistant in preparing this dataset.
