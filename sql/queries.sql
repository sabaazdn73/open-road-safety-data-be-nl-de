-- Ten questions to the dataset in SQL. They run on the views of views.sql; queries.txt holds the answers of this version.
-- duckdb roads.duckdb -f sql/queries.sql

-- 1. How many injury crashes and deadly crashes does each country have per year? From 2020, the first year with all German states. The registers are not equally complete (LIMITS.md; compiled/official_totals.csv has the official totals where they exist), so neither column compares the safety of the countries.
SELECT year, country, count(*) FILTER (WHERE injury_crash = 1) AS injury_crashes, count(*) FILTER (WHERE severity = 'fatal') AS fatal_crashes
FROM crashes WHERE year BETWEEN 2020 AND 2025 GROUP BY ALL ORDER BY year, country;

-- 2. How much traffic did the N80 in Belgian Limburg carry in the last year of each counting place, and how good is each value? The places with one or two weeks of counting have one year here, and then no jump_check.
SELECT site_id, year, directions, vehicles_per_day, heavy_per_day, basis, days_counted, attention, jump_ratio, jump_check
FROM traffic_per_year WHERE road_label = 'N80' AND nuts3 LIKE 'BE22%' AND vehicles_per_day IS NOT NULL AND coalesce(value_plausible, '') NOT IN ('no', 'doubtful')
QUALIFY year = max(year) OVER (PARTITION BY site_id) ORDER BY year DESC, vehicles_per_day DESC, site_id LIMIT 12;

-- 3. How did traffic change from year to year at the same places of the main carriageway? The median of the ratio, for places with both years. Left out: ramps and interchanges, a second name of the same counter, volumes of 100 or less or marked in value_plausible, volumes that both methods of METHODS.md flag and no place nearby confirms, and pairs of years between which the source changed its method (field series; for INWEVA 2020 and 2024).
WITH v AS (SELECT country, source_id, site_id, year, series, vehicles_per_day AS v FROM traffic_per_year
           WHERE vehicles_per_day > 100 AND coalesce(road_part, 'main carriageway') = 'main carriageway' AND same_counter_as IS NULL AND coalesce(value_plausible, '') NOT IN ('no', 'doubtful') AND NOT coalesce(jump_check = 'two methods' AND coalesce(jump_nearby, 'no') = 'no', false)),
     r AS (SELECT *, v / lag(v) OVER w AS ratio, year - lag(year) OVER w AS gap, series IS NOT DISTINCT FROM lag(series) OVER w AS same_method FROM v WINDOW w AS (PARTITION BY site_id ORDER BY year))
SELECT source_id, year, count(*) AS places, round(100 * (median(ratio) - 1), 1) AS change_percent
FROM r WHERE gap = 1 AND same_method AND year BETWEEN 2019 AND 2025 AND source_id IN ('verkeerscentrum', 'rws_inweva', 'bast_counts') GROUP BY ALL ORDER BY source_id, year;

-- 4. When were the bridges built? Bridges with a known year of construction, without tunnels, underpasses, wildlife crossings and noise barriers. The lists differ: Germany has the federal roads, the Netherlands the state roads. For Belgium only the 17 movable bridges have a year.
SELECT CASE WHEN year_built < 1945 THEN 'before 1945' WHEN year_built < 1965 THEN '1945 to 1964' WHEN year_built < 1985 THEN '1965 to 1984' WHEN year_built < 2005 THEN '1985 to 2004' ELSE '2005 and later' END AS built,
       count(*) FILTER (WHERE country = 'BE') AS be, count(*) FILTER (WHERE country = 'NL') AS nl, count(*) FILTER (WHERE country = 'DE') AS de
FROM bridge_clusters WHERE year_built IS NOT NULL AND structure_group = 'bridge' GROUP BY built ORDER BY min(year_built);

-- 5. How many heavy vehicles use the German bridges of each load index? Only bridges with a counting place on the road that runs over the bridge, at most 2 km away, and counts with one definition of heavy: vehicles over 3.5 t. Motorways and federal roads stand apart, because their share differs per class. In the load index of BASt V is the largest gap to the required load level; I alone does not show a strong bridge. The counts hold both directions, and one counting place can serve several bridges.
SELECT CASE WHEN b.road_count_road LIKE 'A%' THEN 'motorway' ELSE 'federal road' END AS road, load_index, count(*) AS bridges, median(road_count_heavy_per_day) AS median_heavy_per_day, round(avg(2026 - year_built), 0) AS mean_age
FROM bridge_clusters AS b JOIN traffic_per_year AS t ON t.site_id = b.road_count_site AND t.year = b.road_count_year
WHERE b.country = 'DE' AND road_count_position = 'on the bridge' AND road_count_heavy_per_day IS NOT NULL AND load_index IS NOT NULL AND t.heavy_definition = 'vehicles over 3.5 t' GROUP BY 1, 2 ORDER BY 1, 2;

-- 6. At how many sites did the Agency for Roads and Traffic work on structures (bridges, tunnels and others) per year, and at how many was a full main carriageway closed? Without inspections, cleaning and planned works. A site counts in each year in which one of its periods starts.
SELECT left(start, 4) AS year, count(DISTINCT site_key) AS sites, count(DISTINCT site_key) FILTER (WHERE closure = 'full carriageway' AND carriageway_part LIKE 'main%') AS with_a_closed_main_carriageway
FROM works WHERE source_id = 'awv_works' AND kind IN ('structure', 'pavement and structure') AND coalesce(action, '') NOT IN ('measurement or inspection', 'cleaning') AND status <> 'planned' AND start >= '2015' AND start < '2027' GROUP BY 1 ORDER BY 1;

-- 7. How old are the surface layers of the main carriageways of the Dutch state roads, by the traffic of the same road segment? One row per class of volume, weighted by area. Only segments with a volume of 2024 (the highest one, where a segment has several) and surfaces with a date.
WITH t AS (SELECT g.segment_id, max(v.vehicles_per_day) AS v FROM count_site_segments AS g JOIN traffic_per_year AS v USING (site_id)
           WHERE g.country = 'NL' AND g.certain = 'yes' AND v.year = 2024 AND v.source_id = 'rws_inweva' AND v.directions = 'one' AND v.road_part = 'main carriageway' AND coalesce(v.value_plausible, '') NOT IN ('no', 'doubtful') GROUP BY 1),
     s AS (SELECT segment_id, area_m2, 2026 - CAST(left(laid, 4) AS INTEGER) AS age FROM pavement_surface WHERE country = 'NL' AND laid IS NOT NULL AND area_m2 > 0 AND segment_id IS NOT NULL AND same_as_surface IS NULL)
SELECT CASE WHEN v < 20000 THEN '1: under 20,000' WHEN v < 40000 THEN '2: 20,000 to 40,000' WHEN v < 60000 THEN '3: 40,000 to 60,000' ELSE '4: 60,000 and more' END AS vehicles_per_day_one_direction,
       count(DISTINCT segment_id) AS segments, round(sum(area_m2) / 1e6, 2) AS million_m2, round(sum(area_m2 * age) / sum(area_m2), 1) AS mean_age_years
FROM t JOIN s USING (segment_id) GROUP BY 1 ORDER BY 1;

-- 8. How much road, traffic and how many injury crashes do the sections of main roads hold per year? Only sections that share no segment with another one (no_overlap) and years with an observed volume. The number of sections changes with the counting places of each year. The countries register crashes differently, so the numbers do not compare their safety.
SELECT country, road_kind, year, count(*) AS sections, round(sum(length_m) / 1000) AS km, round(sum(million_vehicle_km)) AS million_vehicle_km, sum(y.crashes_injury)::BIGINT AS injury_crashes, sum(crashes_fatal)::BIGINT AS fatal_crashes, count(*) FILTER (WHERE y.crashes_injury = 0) AS sections_without_a_crash
FROM road_section_years y JOIN road_sections s USING (section_id, country)
WHERE no_overlap = 'yes' AND vehicles_per_day IS NOT NULL AND method IN ('observed', 'permanent counter', 'observed, calculated by the source') AND value_plausible = 'yes' AND y.crashes_injury IS NOT NULL AND year IN (2020, 2022, 2025) GROUP BY ALL ORDER BY country, road_kind, year;

-- 9. How are the junctions and their injury crashes spread over the number of legs, with and without a roundabout? Belgium is Flanders and Brussels. Most junctions join quiet streets, and the table holds no volumes, so the numbers do not show which form is safer.
SELECT country, CASE WHEN legs >= 5 THEN '5 or more' ELSE legs::VARCHAR END AS legs, roundabout, count(*) AS junctions, sum(crashes_injury)::BIGINT AS injury_crashes, count(*) FILTER (WHERE crashes_injury = 0) AS junctions_without_a_crash
FROM road_junctions GROUP BY ALL ORDER BY country, roundabout, legs;

-- 10. Which sources and licences stand behind the traffic volumes of a region? The answer belongs beside every number that is taken from the dataset.
SELECT c.source_id, c.title, c.holder, c.licence, count(*) AS volumes, min(t.year) AS first_year, max(t.year) AS last_year
FROM traffic_per_year AS t JOIN catalogue AS c USING (source_id) WHERE t.nuts3 LIKE 'BE22%' OR t.nuts3 LIKE 'NL42%' GROUP BY ALL ORDER BY volumes DESC;
