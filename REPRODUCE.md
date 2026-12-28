# Reproduce

How another person can get the same files, use them in a way that can be repeated, and build them again from the sources. It also says what cannot be repeated, and why.

Contents: [The same files](#1-the-same-files), [What the rebuild needs](#2-what-the-rebuild-needs), [Run the rebuild](#3-run-the-rebuild), [Expected result](#4-expected-result), [Small test](#5-small-test), [Files in a form of this project](#6-files-in-a-form-of-this-project), [What cannot be repeated](#7-what-cannot-be-repeated)

## 1. The same files

The address with `main` always gives the newest version. For work that others must be able to repeat, put the tag of the version in its place:

```
https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/v2.0.2/clusters/bridges_BE.parquet
```

`python code/download.py --tag v2.0.2` fetches all Parquet files of one version and compares each with its SHA-256 value in files.json. Each version is also archived at Zenodo (https://doi.org/10.5281/zenodo.25568485), where the files of the latest version are open. An extract made with code/extract.py holds a file about.txt with the version and the request.

The folder [examples/](examples) has six short scripts with the output that they gave, and one for R that was not run. In a clone they read its files, elsewhere the files by address with the tag. With a clone: `BASE=/path/to/clone/ python examples/1_compare_injury_crashes.py`. `python tests/test_examples.py` runs all of them on the files of the clone and compares the output.

## 2. What the rebuild needs

| What | Detail |
|---|---|
| Python | 3.13 was used for the release. `pip install -r requirements.txt` installs the newest packages, `pip install -r requirements-lock.txt` those of the release |
| Source files | 182 files, 6.4 GB. [source_checksums.csv](source_checksums.csv) gives for each its size, SHA-256 value, date, source, address and the scripts that read it. [SOURCE_FILES.md](SOURCE_FILES.md) gives the same by script |
| Memory | 5 GB free. checks.py takes most, see the end of section 3. In the test of version 1.7.0 network.py DE took 3.1 GB and harmonise.py 2.9 GB |
| Disk | 0.5 GB for the result, 0.1 GB for the map |

Compare your source files with the list: `RAW=/path/to/raw python code/source_checksums.py --check`.

`python code/refresh.py --get monthly` fetches what a script may fetch. It saves the files under RAW/incoming/ with the date, and the build does not read that folder. Compare the form of a new file with the old one and put it in the place that SOURCE_FILES.md names.

## 3. Run the rebuild

```
pip install -r requirements-lock.txt
mkdir /path/to/result
export RAW=/path/to/raw OUT=/path/to/result
python code/refresh.py --build                                 # all steps, in the right order
python code/refresh.py --build --start "clusters_bridges.py BE"    # go on after an interruption
python tests/compare_build.py /path/to/result                  # compare every value with the clone
```

With OUT set to an empty folder the build writes all tables there and leaves out the last step, checks.py, which also reads the map, the tests and the documents. Compare such a build with a version by `python tests/compare_build.py`, or copy its tables into a clone and run `python code/checks.py` there.

- OUT is an empty folder. The build copies compiled/, CATALOGUE.csv and FIELD_QUALITY.csv into it, because some steps read them. Without OUT the build writes over the files of the clone.
- RAW is only read. Files that one step makes for a later one go into OUT/build/, which is not published.
- The order of the steps is the list STEPS in [code/refresh.py](code/refresh.py). OUT/build/steps.csv keeps the time and the memory of each step.

Time and memory of version 2.0.1 (26 December 2026, two processor cores shared with other work):

| Step | Seconds | GB | Step | Seconds | GB |
|---|---|---|---|---|---|
| roads_at_bridges.py | 29 | 0.9 | add_directions.py | 1 | 0.3 |
| bridges.py | 20 | 0.9 | add_traffic.py | 7 | 0.9 |
| crashes.py BE | 39 | 1.0 | crash_totals.py | 4 | 0.9 |
| crashes.py NL | 46 | 1.7 | clusters_bridges.py BE | 13 | 1.3 |
| crashes.py DE | 35 | 1.7 | clusters_bridges.py NL | 8 | 0.8 |
| network.py BE | 9 | 0.7 | clusters_bridges.py DE | 21 | 1.1 |
| network.py NL | 22 | 1.6 | add_network.py | 26 | 2.4 |
| network.py DE | 61 | 3.1 | add_volumes.py | 11 | 0.4 |
| add_roads.py | 103 | 2.5 | add_street_counts.py | 23 | 1.9 |
| add_segment_fields.py | 46 | 1.7 | add_condition.py | 6 | 0.5 |
| add_stretches.py | 6 | 1.0 | works_sites.py | 121 | 1.5 |
| add_signs.py | 32 | 1.1 | clusters_roads.py | 4 | 0.8 |
| works.py | 53 | 0.6 | compiled_tables.py | 1 | 0.4 |
| gipod.py | 179 | 2.4 | add_bridge_values.py | 10 | 0.7 |
| add_works.py | 281 | 2.1 | add_bridge_outlines.py | 3 | 0.4 |
| other_tables.py | 22 | 1.4 | clean_positions.py | 4 | 1.6 |
| add_points.py | 5 | 0.6 | add_links.py | 150 | 1.6 |
| add_detours.py | 16 | 0.5 | add_section_segments.py | 16 | 0.7 |
| add_surface.py | 8 | 0.8 | add_labels.py | 19 | 1.4 |
| add_places.py | 1 | 0.2 | add_screening.py | 12 | 2.1 |
| add_bridge_places.py | 13 | 1.2 | harmonise.py | 97 | 3.1 |
| add_sign_roads.py | 31 | 0.8 | add_sections.py | 26 | 2.0 |
| counts.py | 4 | 0.5 | add_junctions.py | 108 | 3.6 |
| add_counts.py | 4 | 0.5 | harmonise.py | 75 | 3.2 |
| add_reference_points.py | 6 | 1.3 | modelled_against_counts.py | 4 | 1.0 |
| add_crash_fields.py | 24 | 1.8 | regions.py | 2 | 0.6 |
| add_loops.py | 2 | 0.5 | region_groups.py | 1 | 0.1 |
| add_ramps.py | 9 | 1.2 | map_packs.py | 22 | 2.2 |
| add_inweva.py | 82 | 0.7 | add_balance.py (new in 2.0.2) | 8 | 0.6 |

The 57 steps took 33 minutes. harmonise.py runs twice: add_sections.py and add_junctions.py need its fields, and the tables that they write need it as well. The steps after these (official_totals.py to files_list.py in the list STEPS) write tables for reading, documents and lists and take about four minutes. checks.py takes seven minutes and 4.6 GB. Do not run it beside other heavy work on a machine with 8 GB: in a test the system stopped it once for lack of memory.

## 4. Expected result

Version 2.0.1 was built on 26 December 2026 from the source files in an empty folder. tests/compare_build.py compared the result with the files of version 2.0.0:

| Result | Files |
|---|---|
| Same number of rows, same fields, every value equal in the same order | 73 of 82 |
| Other values only in the fields that this version corrects (CHANGELOG.md) | 6: traffic_per_year and road_section_years of the three countries |
| One more field, closed_part, and every other value equal | 3: works of the three countries |

Version 2.0.2 was built from the 182 source files into an empty folder on 28 December 2026: 65 steps, 25 minutes, 3.7 GB of memory at most, without checks.py. Before its corrections were made, the same build with the code of that day gave 82 of 82 files equal to the tables that stood there, value by value. All files of this version are those of the build with the corrections.

Version 1.7.0 was built again on 25 December 2026 in a new environment with newer packages (pandas 3.1.2, numpy 2.5.5): 48 of 52 files were equal in the same order and 2 after sorting by the key; in 2 files some numbers differed in the last digit.

**A checksum is no test of a rebuild.** Each Parquet file stores the version of pandas that wrote it. With the newer pandas no file had the published SHA-256 value, although the values were equal. With pandas 3.0.5 all 22 files that were tested had it. Use tests/compare_build.py.

The rebuild has been done on one machine. A repeat on another operating system is not known.

## 5. Small test

```
RAW=/path/to/raw python tests/test_rebuild.py
```

It makes section_volumes, the two files of noncommercial/, bridge_closures and pavement_works again from 16 MB of source files, in a temporary folder, and compares every value. It takes about half a minute and 0.4 GB of memory. Exit code 0 means that every value is equal. It can run after each change of the code.

## 6. Files in a form of this project

Most source files are kept as they were downloaded. The files below hold the records of a source in another form. **The scripts that wrote them are not in this repository**, unless the table says so. The description follows from the files themselves, from the notes that were kept beside them and from the scripts that read them. A step that these do not show is not described. The form in source_checksums.csv is `form of this project`.

| File under raw/ | Source | What it holds | What is known of how it was made |
|---|---|---|---|
| boundaries/nuts3_2024_be_de_nl_lu.geojson | Eurostat GISCO, NUTS 2024 | outlines of the 485 regions of level 3 of BE, NL, DE and LU, with the fields of the source | a selection by country and level. The scale of the source file is not recorded |
| wegenregister/Wegenregister_Wegsegment_WFS_2026-12-16.geojson.gz | Wegenregister | 791,168 road segments of Flanders, Lambert 72 | layer Wegsegment of the service, read in pages of 10,000 by objectId on 16 December 2026 |
| wegenregister/wegsegmenten_v3_missing_2026-12-25.json.gz | Wegenregister, API v3 of the Basisregisters | 29,971 segments of the speed layer that the copy of 16 December lacks: 25,289 present, 8 ended, 4,674 no longer there | asked one by one by number on 25 December 2026. The lines are kept as numbers in g, the nodes in b; one line stands in Lambert 2008, the others in Lambert 72 |
| wegenregister/wegsegmenten_v3_network_2026-12-26.json.gz | Wegenregister, API v3 of the Basisregisters | 30,658 more segments of the 24 municipalities that the copy of 16 December lacks, 1,818 of them in neighbouring municipalities and one planned; the same fields as the file above | read on 26 December 2026 from node to node: the nodes of the segments of the file above, the segments at each node (https://api.basisregisters.vlaanderen.be/v3/wegknopen/ and the number), their nodes, and so on, at 38,045 nodes, until no new one came. Nodes of segments in the old form were not followed |
| wegenregister/wegsegmenten_v2_main_roads_2026-12-25.json.gz | Wegenregister, API v2 of the Basisregisters | lanes, width and surface along the line of 84,764 segments of main roads: 83,748 present, 1,016 no longer there | asked one by one by number on 25 December 2026. Fields: i number, m method, b nodes, s status, w surface, br width, r lanes with direction, nw road numbers, vs version |
| map/detail/crashes.json | variable list of Statbel | crashes.py reads only the part `en`: the English names of the codes for junction, weather, surface, built-up area, light, road, severity, road user, collision and obstacle | a list written for this project. The names stand in the table crashes; the codes are in the variable list of Statbel |
| map/telraam_be_nl_de_2026-10.json | Telraam | 51,365 hours of 13, 17 and 18 October 2026 (`site, day, utc_hour, cars, heavy`) and the lines of 2,650 places | read from the LDES of Telraam |
| telraam_2026/telraam_be_nl_de_2026_daytime.txt.gz | Telraam | hours from 14 April 2026, 7 to 19 h: one line per hour and place, with cars, heavy, bicycles and pedestrians per direction and the V85. The first line names the fields | read from the LDES of Telraam on 25 December 2026 |
| telraam_2026/telraam_wegenregister_2026-12-21.csv | Telraam, Wegenregister | the road segment beside each place in Flanders, with the distance | a join by place, made on 21 December 2026 |
| map/zh_map.json | Provincie Zuid-Holland | 329 counting sections: key, name, road, year, volume, line in WGS 84 | from the service that holds nl_zuid_holland_meetvakken_2010_2025.csv; the step is not recorded |
| map/nrw_map.json | Straßen.NRW, census of 2021 | 11,511 sections: key, road, class, vehicles per day, heavy vehicles per day, method, line in WGS 84 | the step is not recorded |
| awv_counts_2007_2016/telposten_hourly_2007_2016.csv, telposten_locations.csv | AWV, Waarden telposten | mean hours per loop, year and kind of day; road, kilometre, municipality and place of the loops | joined from the yearly workbooks of AWV. The workbook of 2007 is read as downloaded by add_loops.py |
| verkeerscentrum_2013_2026/raw/verkeerscentrum_volume_segments_month_2013_2026.json | Vlaams Verkeerscentrum | volume per segment and month, classes 7 and 8, road categories 1 and 11, and the outlines of five versions of the map | 668 requests to the indicator Verkeersvolume (all days, 0 to 24 h), read in a browser on 22 December 2026 |
| raw_be_nl_de/be_verkeerscentrum_ramps/verkeerscentrum_segments_ramps_2012_2026.json.gz | Vlaams Verkeerscentrum | the same indicator for road categories 1, 2 and 3 and classes 6 and 7: 746,440 values as text, 3,423 segments | one request per month, read on 25 December 2026 |
| raw_be_nl_de/be_grb/be_flanders_grb_bridges_and_municipalities_2026-12-22.json | GRB | 5,495 outlines of the layer KNW, type 1 (bridge), as key, two dates, shape, origin and ring; and the 285 municipalities as GeoJSON | read from the service of the GRB. The names of the fields are in the file (`cols`) |
| raw_be_nl_de/be_mow/be_mow_points_bridges_2026-12-22.json | Departement MOW | 16 layers with all their fields (`p`) and geometry (`g`), among them the bridges and the dangerous points of 2018 to 2025 | read from the service that the file names |
| raw_be_nl_de/be_vr2021/condition_classes_41_structures_july_2021.csv | Vlaamse Regering | the 41 structures of the annex: number, name, municipality, manager, class. Not used in the published files | taken over from the document of July 2021 |
| raw_be_nl_de/be_wallonia/be_wallonia_structures_and_projects_2026-12-22.json | SPW | layers of the services BDOA and RES_ROUTIER_PROJETS with all fields. BDOA is not used in the published files | read from the services that the file names |
| raw_be_nl_de/be_gipod/gipod_hindrances_2021_2026.json.gz | GIPOD | 701,824 records: last event, state, effect on traffic as a number, period, owner and outline. No free text | the last event per record of the event stream, state Gevalideerd, not deleted, with an effect on motor traffic. refresh.py shows the reading of new events in the same form (function gipod) |
| raw_be_nl_de/nl_rws/nl_rws_state_of_infrastructure_and_bridges_2026-12-22.json | Rijkswaterstaat | the six maps of the state of the infrastructure and the 6,951 bridges of the fairway information | read from the two services that the file names |
| raw_be_nl_de/nl_rws/nl_rws_deklaag_surface_layer_2026-12-22.json | Rijkswaterstaat, KernGIS | 123,231 areas of the surface layer: the fields of the source, a point (x, y) and the area in square metres. The outlines are left out | read from the layer deklaag_vlakken. The rule for the point is not recorded |
| raw_be_nl_de/nl_ndw/nl_signs_weight_height_width_length.csv | NDW, verkeersborden_actueel_beeld.csv.gz | the 15,951 signs with a code C17 to C21 and 19 of the 36 fields | tested: the same rows and values as the selection `rvvCode` C17 to C21 from the full file |
| raw_be_nl_de/de_bast_bridges/de_bridges_bast_esri_2026-11.json | BASt, layer hosted by Esri Deutschland | 52,553 parts of bridges with 40 fields (`cols`, `rows`) | read from the layer that the file names. refresh.py fetches the same layer, in the form of the service |
| raw_be_nl_de/de_autobahn/de_autobahn_works_closures_2026-12-22.json | Autobahn API | 1,793 works and closures. Not used in the published files | refresh.py fetches the same service (function autobahn) |
| added_2026_12/awv_speed_cycle_refs_2026-12-24.json | AWV | three layers with the fields that the scripts use: speed regimes (1,035,744 parts), cycle paths (60,229), reference points (82,706) | read from the service of AWV in slices of at most 50,000 rows |
| added_2026_12/awv_layers_2026-12-24.json | AWV | ten layers with all fields. For the cycle paths and the reference points it holds only the first 50,000 rows, so the file above is used for them | read from the service of AWV |
| added_2026_12/be_cycle_path_condition_2021.json | Departement MOW | evenness (120,800 sections) and layout (22,722) of the cycle paths; the names of the fields are in the file | read from the layers of the record that SOURCE_FILES.md names |
| added_2026_12/wallonia_network_2026-12-24.json | SPW | 16 layers of three services, with all fields | read from the services that SOURCE_FILES.md names |
| added_2026_12/weggeg_2026-12-24.json | Rijkswaterstaat, WEGGEG | eight layers with their fields | read from the service that the file names |

map/be_awv_beheersegmenten.csv (axes of the regional roads and motorways of Flanders) is kept as downloaded. It has no row in CATALOGUE.csv. Its keys begin with Beheersegmenten, the name of the layer.

## 7. What cannot be repeated

- **The state of the sources in December 2026.** Most sources are services that give only their present state. A file that is fetched later holds other records. The SHA-256 values show whether a file is the same. An archive of the source files would be the only full remedy; the terms of five sources that the code can read do not permit it or do not state it ([start page](README.md#public-data-that-you-have-to-fetch-yourself)).
- **The steps before the files of section 6.** They can be written again from the descriptions, but not repeated exactly.
- **Readings without a script.** The dated closures of bridges, the classes of the pavement works in Limburg, the translated works in the list of bridges of 2026 and the list of July 2021 were read one by one from the documents. They are in compiled/, with the pages they come from.
- **The outlines of the regions.** Eurostat does not permit their passing on, so they are not in this repository. Fetch the outlines of NUTS 2024, level 3, from https://ec.europa.eu/eurostat/web/gisco/geodata/statistical-units and use the field NUTS_ID, which is the nuts3 of the tables. The build reads them from RAW/boundaries/ and keeps a copy with the totals per region in OUT/build/ for the map.
- **The map.** 122 of its 124 data files had the same bytes in the build of version 1.8.0. The other two hold the list of the sources, in which a date was changed after the build.
