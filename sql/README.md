# The dataset as a database

DuckDB reads the Parquet files of this repository directly. It is a free program without a server. The files of this folder make one database of all tables, with the countries together.

| File | What it does |
|---|---|
| [views.sql](views.sql) | one view per table, 44 in all, with a description of each |
| [rules.sql](rules.sql) | the rules of the tables: unique keys, filled fields, allowed values, limits and relations between tables. Each rule counts the rows that break it |
| [checks.sql](checks.sql) | 16 rules on the meaning of the values, such as: a volume of both directions is never less than that of one |
| [queries.sql](queries.sql) | ten questions, from the number of crashes to the licences behind an answer. The answers are in [queries.txt](queries.txt) |
| [run.py](run.py) | runs all of it and compares the answers with queries.txt |
| [make_sql.py](make_sql.py) | writes views.sql and rules.sql from [datapackage.json](../datapackage.json) |
| [Dockerfile](Dockerfile) | an image with the version of DuckDB that made the results |

## Use

In the main folder of a clone, with the program duckdb:

```
duckdb roads.duckdb -f sql/views.sql        # makes the database, below 1 MB, because it holds views and not the rows
duckdb roads.duckdb                         # then ask, for example:  SELECT country, count(*) FROM bridge_clusters GROUP BY country;
duckdb roads.duckdb -f sql/rules.sql        # the rules, about 20 seconds
```

Or with Python:

```
pip install duckdb
python sql/run.py                           # views, rules, checks and queries
python sql/run.py --copy all_tables.duckdb  # one file of about 820 MB that holds the rows, for work without the Parquet files
```

Or with Docker, without an installation of Python or DuckDB:

```
docker build -t road-safety-sql sql
docker run --rm -v "$PWD":/repo road-safety-sql
```

A view reads the files when it is used, so start DuckDB in the main folder of the repository. Names of tables: those of the folder data/, with regions and region_groups; for the folder clusters/ bridge_clusters, road_clusters, bridge_members, bridge_segments and works_sites; and catalogue, code_lists and field_quality for the lists. `SHOW TABLES;` gives all.

The views wallonia_section_volumes and wallonia_section_volumes_month_2025 read the folder noncommercial/. Their licence allows no commercial use and no advertising. `--copy` leaves them out.

## Result of this version

| Kind of rule | Rules | Broken |
|---|---|---|
| has the form of the field | 14 | 0 |
| is a number | 630 | 0 |
| is a value of the list | 734 | 0 |
| is filled | 1,088 | 0 |
| is not above its limit | 242 | 0 |
| is not below its limit | 947 | 0 |
| is the country of the file | 71 | 0 |
| key is unique | 81 | 0 |
| points to a row of another table | 208 | 0 |
| all | 4,015 | 0 |

The counts are in [rules_summary.csv](rules_summary.csv) and [checks.csv](checks.csv). When a rule is broken, run.py names the table, the field and the number of rows.

The rules on filled fields, lists of values, keys and relations describe this version: they were made from the tables. They find what changes in a later version or in a copy. The rules do not find a wrong value that is possible, such as a volume that is twice too high; for that see [METHODS.md](../METHODS.md).

PostgreSQL, SQL Server and other systems can load the Parquet files too. Types, keys and relations for them are in datapackage.json.
