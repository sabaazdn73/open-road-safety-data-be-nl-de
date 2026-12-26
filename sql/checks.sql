-- Rules on the meaning of the values, beside those of rules.sql. Each row: the rule, the rows it applies to and the rows that break it. Expected: 0 in the last column.
-- duckdb roads.duckdb -f sql/checks.sql

-- One counting place has one region, one road and one position in all its years.
SELECT 'a counting place keeps its region, road and position' AS rule, count(*) AS applies_to, count(*) FILTER (WHERE n > 1) AS breaking FROM (SELECT site_id, count(DISTINCT (nuts3, road, lon, lat)) AS n FROM traffic_per_year GROUP BY site_id)
UNION ALL
-- Two directions of one place name each other.
SELECT 'the opposite counting place names this one', count(*), count(*) FILTER (WHERE b.opposite_site_id IS DISTINCT FROM a.site_id) FROM count_sites AS a JOIN count_sites AS b ON b.site_id = a.opposite_site_id
UNION ALL
SELECT 'more heavy vehicles than vehicles only where the row is marked', count(*), count(*) FILTER (WHERE heavy_per_day > vehicles_per_day AND coalesce(heavy_plausible, '') NOT IN ('no', 'doubtful') AND coalesce(value_plausible, '') NOT IN ('no', 'doubtful')) FROM traffic_per_year WHERE heavy_per_day IS NOT NULL AND vehicles_per_day IS NOT NULL
UNION ALL
SELECT 'both directions are never less than one', count(*), count(*) FILTER (WHERE vehicles_per_day_both < vehicles_per_day) FROM traffic_per_year WHERE vehicles_per_day_both IS NOT NULL
UNION ALL
SELECT 'a jump is a factor of 1.25 or more away from the years beside it', count(*), count(*) FILTER (WHERE abs(ln(jump_ratio)) < ln(1.249)) FROM traffic_per_year WHERE jump_check IN ('one method', 'two methods')
UNION ALL
SELECT 'jump_nearby stands only beside a jump', count(*), count(*) FILTER (WHERE jump_check NOT IN ('one method', 'two methods')) FROM traffic_per_year WHERE jump_nearby IS NOT NULL
UNION ALL
SELECT 'the first year of a counting place is not after its last year', count(*), count(*) FILTER (WHERE first_year > last_year) FROM count_sites WHERE first_year IS NOT NULL AND last_year IS NOT NULL
UNION ALL
SELECT 'works that end before they start are marked', count(*), count(*) FILTER (WHERE "end" < start AND period_doubtful IS NULL) FROM works WHERE start IS NOT NULL AND "end" IS NOT NULL
UNION ALL
SELECT 'a class from the words names its method', count(*), count(*) FILTER (WHERE kind_from_text_method IS NULL) FROM works WHERE kind_from_text IS NOT NULL
UNION ALL
-- One position lies in one region: a dependency between places, which holds for points at the same position.
SELECT 'crashes at one position have one region', count(*), count(*) FILTER (WHERE n > 1) FROM (SELECT count(DISTINCT nuts3) AS n FROM crashes WHERE lon IS NOT NULL GROUP BY lon, lat)
UNION ALL
SELECT 'a crash has at most one road segment', count(*), count(*) - count(DISTINCT crash_id) FROM crash_segments
UNION ALL
SELECT 'a surface layer is not laid after the survey that found it', count(*), count(*) FILTER (WHERE laid > survey_date) FROM pavement_surface WHERE laid IS NOT NULL AND survey_date IS NOT NULL
UNION ALL
SELECT 'every record of a bridge belongs to a bridge of the same country', count(*), count(*) FILTER (WHERE b.cluster_id IS NULL OR b.country <> m.country) FROM bridge_members AS m LEFT JOIN bridge_clusters AS b USING (cluster_id)
UNION ALL
SELECT 'fatal, serious and slight crashes of a section and year give its injury crashes', count(*), count(*) FILTER (WHERE crashes_fatal + crashes_serious + crashes_slight <> crashes_injury) FROM road_section_years WHERE crashes_serious IS NOT NULL
UNION ALL
SELECT 'a section has at most as many injury crashes on a certain segment as in all', count(*), count(*) FILTER (WHERE injury_segment_certain > crashes_injury OR crashes_fatal > crashes_injury) FROM road_section_years WHERE crashes_injury IS NOT NULL
UNION ALL
SELECT 'a junction has three legs or more, and no more legs than lines', count(*), count(*) FILTER (WHERE legs < 3 OR legs > lines_out) FROM road_junctions;
