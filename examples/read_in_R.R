# The files in R: a table of one region, a join of two tables, and dates and classes in the right form.
# Needs the packages arrow and dplyr: install.packages(c("arrow", "dplyr"))
# Usage: Rscript examples/read_in_R.R          from the folder of the clone. Without a clone the files are read by address.
# This script was written for R 4 and was not run when version 1.8.0 was made: R was not at hand. Report an error on the page of the repository.
library(arrow)
library(dplyr)

base <- if (dir.exists("data")) "" else "https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/v1.8.0/"
read_table <- function(path, columns = NULL) {
  file <- paste0(base, path)
  if (base != "") { local <- tempfile(fileext = ".parquet"); download.file(file, local, mode = "wb"); file <- local }
  d <- if (is.null(columns)) read_parquet(file) else read_parquet(file, col_select = all_of(columns))
  mutate(d, across(where(is.factor), as.character))      # classes are stored as a dictionary, which arrow gives as a factor
}

# Bridges of the province of Limburg in Belgium with a condition class. Codes of the regions: data/region_groups.csv
bridges <- read_table("clusters/bridges_BE.parquet") |>
  filter(startsWith(nuts3, "BE22"), !is.na(condition_class_2026)) |>
  select(cluster_id, name, municipality, road_label, condition_class_2020, condition_class_2026)
print(bridges)

# Injury crashes per year and speed limit, with the road segment of each crash. crash_id and segment_id are unique in the tables on the right, so no crash gets a second row
crashes <- read_table("data/crashes/BE.parquet", c("crash_id", "year", "nuts3", "injury_crash")) |>
  filter(startsWith(nuts3, "BE22"), injury_crash == 1)
segments <- read_table("data/crash_segments/BE.parquet", c("crash_id", "segment_id", "certain")) |>
  filter(certain == "yes")
limits <- read_table("data/road_segments/BE.parquet", c("segment_id", "max_speed", "speed_plausible")) |>
  filter(is.na(speed_plausible) | speed_plausible == "yes")
joined <- crashes |>
  inner_join(select(segments, crash_id, segment_id), by = "crash_id") |>
  inner_join(select(limits, segment_id, max_speed), by = "segment_id")
stopifnot(!anyDuplicated(joined$crash_id))
cat(nrow(crashes), "injury crashes,", nrow(joined), "with a certain segment and a plausible row of the register\n")
print(count(joined, year, max_speed))

# Dates are text with the year first
closures <- read_table("data/bridge_closures/BE.parquet") |>
  mutate(start = as.Date(start), end = as.Date(end), days = as.integer(end - start) + 1)
print(select(closures, name, start, end, days))
# When you read a CSV file of extract.py, keep the codes as text: read.csv(file, fileEncoding = "UTF-8-BOM", colClasses = c(municipality_code = "character", road = "character"))
