# Open Road Safety Data: Belgium, the Netherlands and Germany

This plugin adds one skill to Claude. With it Claude can look up open road data of Belgium, the Netherlands and Germany and name the holder of each source: injury crashes per region and year, and per municipality in Belgium and the Netherlands, traffic and crashes on numbered roads, numbers of bridges per region, lists of bridges in poor condition or with a restriction, and road works, bridge closures and dangerous points in Flanders.

The tables are an extract of version 2.0.2 of the public dataset [open-road-safety-data-be-nl-de](https://github.com/sabaazdn73/open-road-safety-data-be-nl-de). The dataset is archived at Zenodo with the DOI [10.5281/zenodo.25568485](https://doi.org/10.5281/zenodo.25568485), and a [map](https://sabaazdn73.github.io/open-road-safety-data-be-nl-de/) shows the records.

## What you can ask

- How many injury crashes per year were there in the province of Limburg in Belgium, and who holds the source?
- How did the injury crashes in Hasselt change between 2017 and 2025?
- Which bridges and other structures in Flanders were in the classes 4 (poor) and 5 (very poor) in the list of April 2026?
- How much traffic did the A13 (E313) carry in 2025 in the region of Hasselt, and how many injury crashes were registered on it per year?
- Which German districts have the most bridges with load index V?
- How often did the road agency of Flanders reserve a whole carriageway of the N74 for works in 2025?

## What the plugin does and does not do

- It holds instructions and tables in text form, together less than 500 KB. It has no program and no server.
- It uses no network, needs no account and no key, and reads no file of yours.
- It only reads. It changes nothing.

## New in version 2.1.0

- The tables are part of the plugin. Up to version 1.4.1 Claude read them from the dataset at GitHub.
- The plugin holds an extract. The full lists of bridges, single sections of roads, single works, speed limits and lanes, single crashes, junctions, detours, cycle paths and signs are only in the [full dataset](https://github.com/sabaazdn73/open-road-safety-data-be-nl-de).
- The numbers are those of version 2.0.2 of the dataset, with the state of 22 to 26 December 2026. They are not live.

## Limits

- A relation between a crash and a bridge, a road or a work is a relation in space and not a cause.
- The countries register crashes and list bridges in different ways. The numbers are not made for a ranking of countries.
- An empty cell means that there is no value. It does not mean zero.
- The page [how good the data are](https://github.com/sabaazdn73/open-road-safety-data-be-nl-de/blob/main/guide/data-level.md) gives a level for each kind of data.

## Privacy

The plugin collects, stores and sends no personal data. The full text is in [PRIVACY.md](PRIVACY.md).

## Licence and contact

The text of the plugin has the MIT licence. The data keep the terms of their sources. The table of sources in the skill names holder, title and licence, and the [list of sources](https://github.com/sabaazdn73/open-road-safety-data-be-nl-de/blob/main/SOURCES.md) of the dataset gives the addresses.

Errors and questions: [issues of the dataset](https://github.com/sabaazdn73/open-road-safety-data-be-nl-de/issues).
