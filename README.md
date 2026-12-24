# Open Road Safety Data: Belgium, the Netherlands and Germany

![Arch bridge on pavement layers drawn as a data matrix](.claude-plugin/icon.png)

This plugin adds one skill to Claude. With it Claude can look up open road data of Belgium, the Netherlands and Germany and name the source of every number: bridges, road works, injury crashes, traffic counts, speed limits, road width, pavement surface, cycle paths, mass and height limits, and routes for exceptional transport.

The data come from the public dataset [open-road-safety-data-be-nl-de](https://github.com/sabaazdn73/open-road-safety-data-be-nl-de): 58 open sources in tables with the same fields in each country. The dataset is archived at Zenodo with the DOI [10.5281/zenodo.25568485](https://doi.org/10.5281/zenodo.25568485), and a [map](https://sabaazdn73.github.io/open-road-safety-data-be-nl-de/) shows the records.

## What you can ask

- How many injury crashes per year were there in the province of Limburg in Belgium, and which sources do the numbers come from?
- Which bridges around Hasselt have a mass limit?
- Which road works with a closure were there on the N80 in 2025?
- What are the speed limit, the width and the surface of the road at this point?

## What the plugin does and does not do

- It holds instructions and tables in text form. It has no program, no hook and no server.
- Claude writes and runs a short piece of Python that is printed in the skill. It fetches Parquet files from raw.githubusercontent.com, compares each file with its published SHA-256 value and reads it. Files are between 0.01 and 87 MB.
- It needs no account and no key. It reads no file of yours and sends no data of yours. The only requests are those for the files of the dataset, to GitHub.
- It only reads. It changes nothing.

Claude must be able to run code and to reach raw.githubusercontent.com. In a chat, code execution and network access are set in the settings of Claude.

## Install

From the plugin directory of Claude, or in Claude Code from this branch:

```
/plugin marketplace add sabaazdn73/open-road-safety-data-be-nl-de@claude-plugin
/plugin install open-road-safety-data-be-nl-de@open-road-safety-data
```

## Privacy

The plugin collects, stores and sends no personal data. The maintainer receives nothing from it. GitHub sees the requests for the files, as for any visit of a public page; the [privacy statement of GitHub](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement) applies to them. The dataset holds no names, no number plates and no exact dates of crashes.

## If something does not work

- "The files cannot be reached": allow network access to raw.githubusercontent.com for code that Claude runs.
- "No module named pyarrow": let Claude install pandas and pyarrow with pip.
- "Differs from files.json": a new version is being published; try again later.
- "No file": the table does not exist for this country; [tables.md](skills/open-road-safety-data/references/tables.md) lists what exists.

## Limits

- The answers hold what the sources hold. An empty value means that the source gives none.
- A link between a crash and a bridge, a road or a work is a relation in space and not a cause.
- The lists of bridges differ in coverage between the countries, and the marks of condition have different scales.
- The data were read on 22 and 24 December 2026. They are not live.

## Licence and contact

The text and code of the plugin have the MIT licence. The data keep the terms of their sources, which are listed with holder, licence and address in [sources.md](skills/open-road-safety-data/references/sources.md).

Maintained by Saba Azadegan, independent researcher. Errors and questions: [issues of the dataset](https://github.com/sabaazdn73/open-road-safety-data-be-nl-de/issues).
