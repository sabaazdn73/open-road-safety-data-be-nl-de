# DuckDB in the version that made the results in this folder. The repository is mounted and not copied.
#   docker build -t road-safety-sql sql
#   docker run --rm -v "$PWD":/repo road-safety-sql                    the views, the rules, the checks and the queries
#   docker run --rm -it -v "$PWD":/repo road-safety-sql python         Python with duckdb, in the main folder
FROM python:3.12-slim
RUN pip install --no-cache-dir duckdb==2.0.1
WORKDIR /repo
CMD ["python", "sql/run.py", "--db", "/tmp/roads.duckdb"]
