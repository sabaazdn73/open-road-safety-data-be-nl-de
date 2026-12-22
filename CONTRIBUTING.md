# Contributing

This dataset grows with sources that others know. You can help in three ways. All of them start in the [issues](https://github.com/sabaazdn73/open-road-safety-data-be-nl-de/issues) of this repository, and no step needs more than a GitHub account.

| You want to | Do this |
|---|---|
| Propose a source that is missing | Open an issue with the form "Propose a source" |
| Report a wrong value, a wrong place or a wrong join | Open an issue with the form "Report an error in the data" |
| Send code or a correction yourself | Open a pull request (see below) |

## Which sources fit

1. The records are about roads: bridges and other structures, road works, closures, detours, crashes, traffic counts, the road network, signs, pavement, condition or inspections.
2. The holder publishes them openly. Give the page where the terms are stated.
3. The terms allow passing the records on. A source whose terms do not allow this, or that states no terms, is not copied into the files. It can still be listed in CATALOGUE.csv with a script that reads it, so that users fetch it themselves.
4. There are no personal data: no names, no number plates, no exact date of a crash together with details of the persons.
5. Records with a place (coordinates, a road and a kilometre point, or an address) are the most useful, because they can be joined to bridges and roads.

The dataset covers Belgium, the Netherlands and Germany. Sources of other countries are welcome when their records fit the fields of the tables. Please open an issue first.

## How to send data

Do not attach large data files to an issue. Give the address of the source. The Parquet files in data/ and clusters/ are written by the scripts in code/ and are not edited by hand, so that every value can be traced to its source.

For a single wrong value, the issue should hold: the table, the key of the record (for example bridge_id or crash_id), the field, the value in the dataset, the value you expect, and a page that shows it. If the source itself is wrong, the value stays as the source gives it and the case is noted under Limits in the README.

## Pull requests

A pull request for a new source holds:

1. A script in code/ that reads the files of the source and writes rows with the fields of an existing table (DATA_DICTIONARY.md). Use the helpers in code/common.py: every record gets country, nuts3, lon, lat, source_id and source_key.
2. A row in CATALOGUE.csv: holder, period, coverage, licence, address, how often it changes.
3. The attribution line of the holder in DATA_LICENCES.md.
4. The meaning of each new field in code/describe.py.
5. At least one check in code/checks.py that compares a total of the new rows with a number published by the holder.
6. A line in CHANGELOG.md.

Do not commit the Parquet files of a new source. The maintainer runs the build, the checks and the map files, and adds them with the next version.

Other pull requests (a correction of a script, of the documentation or of the map page) are welcome without these steps. Keep one subject per pull request and describe how you tested the change.

## Licence of contributions

Code that you send is published under the MIT licence of this repository. Records keep the licence of their source. By sending a contribution you state that you have the right to share it.

## What happens next

The maintainer reads the terms of the source, runs the scripts, and answers in the issue or the pull request. A source that is accepted appears in the next version, with its row in the catalogue and its checks. This is the work of one person next to other work, so an answer can take some days.
