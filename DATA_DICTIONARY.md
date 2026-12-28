# Data dictionary

Every table has one Parquet file per country in data/<table>/. An empty cell means: no value in the source, or, for a field that was made here, not tested, no match or not applicable; the field says which. Some fields write a missing value as a word (unknown, not recorded, not stated, none), and these cells count as filled. In Parquet an empty cell is null; there are no codes such as 9 or 999. The share of filled cells is given per country, rounded: 0% can stand for less than 0.5%.

The column Unit gives the unit of a number. The word class stands for a field with a fixed list of values: code_lists.csv in the root gives each value with its meaning and the number of rows per country. A field of a class can hold several values, separated by "; ". Dates are text with the year first (2026-12-26, or 2026-12-26 14:30).
The same facts in a form for software are in datapackage.json (Data Package standard, version 2): type, unit, limits, keys and the relations between the tables. python tests/test_schema.py tests the files against it.

## bridges

One row per record of a source: a bridge, a part of a bridge or another structure (tunnel, underpass, culvert, noise barrier, wildlife crossing). Records of the same bridge have the same cluster in clusters/. 796 parts of the German files have no coordinates. 37 of them are attached to the cluster of their structure number; the other 759 are in no cluster. Rows: BE 6,361, NL 9,553, DE 54,549. Key: bridge_id.

| Field | Meaning | Unit | BE | NL | DE |
|---|---|---|---|---|---|
| bridge_id | Key. Outlines of KernGIS have the identifier of the source. Where the source gives none or uses it for more than one outline, the number of the outline in the layer follows (NL-K-F45969, NL-K2102341503-F5924) |  | 100% | 100% | 100% |
| country | BE, NL or DE |  | 100% | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Germany: 534 parts without coordinates have the region of their district, or of the other parts of their structure number |  | 100% | 100% | 100% |
| municipality | Municipality. Flanders: in one spelling, that of the municipalities of 2025, by the place of the bridge on the reference map; another name in the source stands in place. Netherlands: municipality of the nearest road segment within 250 m, computed here. Germany: place in words as in the source, for example a district |  | 97% | 98% | 96% |
| name | Name in the source language. Empty where the source has only a placeholder such as "naam onbekend" |  | 14% | 94% | 100% |
| structure_kind | Kind of structure as the source gives it: by its type, its function, the road on top or, for the waterway register and a part of KernGIS, by the words of its name and note. Classes: road bridge, movable road bridge, bridge over a waterway, movable bridge over a waterway (kind of traffic not given), rail bridge, foot or cycle bridge, bridge at a road, bridge (kind not given), pipe culvert (Germany: a bridge of the federal statistics that is built as a pipe), canal bridge, underpass, tunnel, wildlife crossing, noise barrier. A bridge for road and rail together is a road bridge | class | 100% | 100% | 100% |
| carries | Highest-ranking road on the structure, as in the source (Germany): A motorway, B federal road, L or S state road, K district road, G municipal road, WiWeg. farm track, Forstw. forest track, G+R foot and cycle path. The same as a class: road_on_class |  | 0% | 0% | 93% |
| crosses | What lies under the structure. Belgium and Netherlands: only for the bridges of the waterway register and the movable bridges of Flanders. Germany: only the highest-ranking road below; the source names no water and no railway, so an empty field does not mean that nothing is crossed, see crosses_from_name |  | 13% | 39% | 70% |
| roads_at_bridge | Belgium (Flanders): names of the streets that meet the outline of the bridge in plan, all of them since version 1.8.0. The register does not say which road runs over and which under the bridge |  | 65% | 0% | 0% |
| road_numbers | Flanders: numbers of regional roads and motorways that meet the outline |  | 34% | 0% | 0% |
| road_class | Class of the main road | class | 69% | 0% | 0% |
| road_manager | Manager of the main road |  | 82% | 0% | 0% |
| owner | Owner, only where the source tells it in words or by a clear code. Belgium: Agentschap Wegen en Verkeer or De Vlaamse Waterweg, for the 93 records of three lists. Netherlands: Rijkswaterstaat, municipality, province or water authority. Germany: empty, because the source names only the office that keeps the file, see file_office |  | 1% | 60% | 0% |
| design | Structural type, source language. Germany: text of the older layer of BASt, or of the csv file of March 2026 where the older layer has none or names another type (352 parts) |  | 0% | 0% | 97% |
| material | Main material | class | 0% | 0% | 97% |
| year_built | Year of construction | year | 0% | 51% | 97% |
| length_m | Length in metres. Germany: length of the part. It is not a span, and not the length of the bridge where parts lie in a row | m | 1% | 1% | 97% |
| width_m | Width in metres. Germany: from the csv file of BASt, which has the decimal sign. For 820 parts the width differs by more than 31% from area divided by length; the values are those of the source | m | 1% | 1% | 97% |
| area_m2 | Area in square metres | m2 | 86% | 58% | 97% |
| condition_value | Condition mark of the source. Only comparable within one scale. Germany: Zustandsnote, 1.0 (very good) to 4.0 (insufficient), state of March 2026 | mark, see condition_scale | 0% | 0% | 97% |
| condition_text | Condition in words | class | 0% | 0% | 0% |
| condition_scale | Scale of the condition mark. "Zustandsnote, 1.0 to 4.0": Germany, 1.0 very good, 4.0 insufficient. "movable bridges, 1 to 4": Flanders, field beoordeling of the map layer of movable bridges, 1 good, 4 poor; the layer does not describe the method. Marks of different scales cannot be compared | class | 0% | 0% | 97% |
| last_inspection | Year of the last main inspection. Germany: from an older state of the same statistics (inspections up to 2025), so it can be older than the inspection on which the mark rests |  | 0% | 0% | 96% |
| load_index | Germany: Traglastindex I to V, V is the largest gap to the required load level. A traffic restriction lowers the required level: 18% of the parts with index I have a restriction for heavy traffic, against 1.5% with index III. Index I alone does not show a strong bridge. Empty when the source gives no index from I to V, see load_index_source | class | 0% | 0% | 89% |
| service_state | State of service. "demolished, by its name": the name in the waterway register says so (afgebroken), the record has no other sign of it | class | 0% | 0% | 97% |
| restriction | Restriction for traffic as the source gives it. Germany: yes in the field Sperrung SV, which the source does not define further; read here as a restriction for heavy traffic. Empty does not mean that there is no restriction | class | 0% | 1% | 6% |
| strengthening | Germany: state of recalculation and strengthening | class | 0% | 0% | 13% |
| increased_inspection | Netherlands: yes when the structure is under increased inspection. Read from all maps of the source | class | 0% | 1% | 0% |
| deferred_works | Netherlands: yes when works are deferred. Read from all maps of the source | class | 0% | 2% | 0% |
| planned_works | Planned works. Netherlands: renewal or maintenance, read from all maps of the source. Belgium: on the list of fixed bridges of the regional programme | class | 1% | 1% | 0% |
| source_id | Key of CATALOGUE.csv |  | 100% | 100% | 100% |
| source_key | Identifier in the source |  | 100% | 99% | 100% |
| group_key | Structures with the same value are parts of one bridge (Germany: structure number) |  | 86% | 0% | 97% |
| lon | Longitude, WGS 84 | degree (WGS 84) | 100% | 100% | 99% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% | 100% | 99% |
| structure_code | Code of the structure at its owner. Belgium: number of the structure in the lists of the Flemish administration (93 records), the key to bridge_condition. Netherlands: code of Rijkswaterstaat (map sheet, complex, object), the same in KernGIS and in the state of the infrastructure; the first seven characters name the complex. Germany: structure number (Bauwerksnummer) |  | 1% | 57% | 97% |
| load_index_source | Germany: the text of the source in the field of the Traglastindex. Beside I to V it has kZN (1,700 parts), GR (807), * (376) and >GR (89). The sign - of the source (about 1,470 parts) is left empty. The files do not explain these codes. GR stands mostly at foot and cycle bridges | class | 0% | 0% | 94% |
| runs_beside | Germany: road that runs beside the structure. The source marks it with the prefix E, so the structure does not carry it |  | 0% | 0% | 3% |
| movable | yes when the source describes a movable bridge, no when it describes a fixed one. Empty when the source does not say. It keeps this property for rail, foot and cycle bridges | class | 13% | 41% | 3% |
| position_doubtful | Germany: yes when the place of the part in the source is too far from the other parts of its structure number: more than 500 m and more than the lengths of the parts can explain (35 parts of 18 numbers), or when it lies more than 25 km from the sheet of the map 1:25,000 that the first four digits of the number name (4 parts) | class | 0% | 0% | 0% |
| source_status | Netherlands, state of the infrastructure: "finished" and the date where the source marks the measure as finished. The source keeps these structures on its maps, so the fields on deferred works and inspection can be out of date for them (6 records) |  | 0% | 0% | 0% |
| record_note | Remark on the record: no identifier in the source; identifier used more than once; only in the older layer or only in the file of March 2026 (Germany: the part stands in one of the two files of BASt; the first has mark, size and state of the older layer, the second has no place and no name); built with parts of an older bridge |  | 0% | 1% | 1% |
| place | Another name of the place in the source. Netherlands: field city of the waterway register, which is often not the name of the municipality. Flanders: the name in the list where it differs from the municipality of 2025, for example Overpelt for Pelt |  | 0% | 38% | 0% |
| manager | Netherlands: manager, read from the code in manager_code in the same way as the owner |  | 0% | 55% | 0% |
| description | Netherlands: text of the source on the structure, in Dutch: the second name in KernGIS, or the description in the state of the infrastructure. It often says what is on and under the bridge |  | 0% | 31% | 0% |
| road_types_at_bridge | Belgium (Flanders): types of the roads that meet the outline in plan, the type with most metres inside the outline first. 723 outlines meet only foot or cycle paths. Over or under is not known |  | 82% | 0% | 0% |
| type_class | Germany: structural type in 43 classes of BASt, translated. From the csv file of March 2026, or from the older layer for the 160 parts that stand only there | class | 0% | 0% | 97% |
| superstructure_material | Germany: material of the superstructure in 45 classes of BASt, translated, from the older layer. Finer than material | class | 0% | 0% | 96% |
| spans | Germany: number of spans, read here from the text in design, for example 3-feldrig. Empty where the text gives no number, names two systems, or gives one span of more than 100 m that is no arch, cable or box girder bridge. In a sample of 100 parts all were right | number | 0% | 0% | 45% |
| mean_span_m | Germany: length_m divided by spans, computed here. The spans of a bridge can differ | m | 0% | 0% | 45% |
| year_substructure | Germany: year of construction of the substructure, from the older layer. It can be older than the superstructure (year_built) | year | 0% | 0% | 96% |
| substance_mark | Germany: Substanzkennzahl of the older layer, a mark for the state of the structure alone. The files do not define it. It belongs to the older state of the statistics and not to the mark of March 2026 | mark, 1.0 to 4.0 | 0% | 0% | 96% |
| federal_road_position | Germany: place of the federal road at the structure: on, under or beside | class | 0% | 0% | 97% |
| federal_road_kind | Germany: kind of that federal road: motorway, federal road, slip road of a motorway, or slip road of a federal road | class | 0% | 0% | 97% |
| road_on_class | Germany: class of the road in carries: motorway, federal road, state road, district road, municipal road, farm, forest or access road, foot or cycle path, other road | class | 0% | 0% | 93% |
| road_under_class | Germany: class of the road in crosses, with the same classes | class | 0% | 0% | 66% |
| crosses_from_name | Germany: water, railway, or both, where the name of the part says so. Read here from the name and not given by the source as a field. Only for parts that carry the federal road and for which the source names no road below. In the last samples 60 of 60 names for water and 60 of 60 for railway were right. Empty does not mean that there is no water or railway | class | 0% | 0% | 19% |
| priority_network | Germany: yes when the older layer places the part in the priority network of bridges (tbw_vord_netz) | class | 0% | 0% | 18% |
| on_bast_list | Germany: yes when the older layer says that the part is on the list of BASt (teil_der_bast_liste). The files do not say what the list is for; 1,899 of the 1,931 parts have a state of strengthening | class | 0% | 0% | 4% |
| network_section | Germany: key of the section of the federal road network, from the older layer |  | 0% | 0% | 95% |
| station_m | Germany: distance along that section in metres | m | 0% | 0% | 95% |
| district | Germany: district (Kreis) of the part |  | 0% | 0% | 96% |
| maintenance_depot | Germany: road maintenance depot, from the older layer |  | 0% | 0% | 96% |
| owner_code | Owner as the source writes it. Belgium: the owner with its regional office, for example AWV Limburg. Netherlands: code of the register of Rijkswaterstaat. The codes of its regional offices (WNZN, ZNM and others), GEM, PROV, WS and RWS are read into owner; OV, NITW, CD, RIJK, GEEN, PART, TBO and BEDR are not explained by the source, and owner is empty for them | class | 1% | 59% | 0% |
| manager_code | Netherlands: code of the manager in the register of Rijkswaterstaat. DBFM and TBO are kinds of contract; the source does not name the company | class | 0% | 59% | 0% |
| file_office | Germany: office that keeps the file of the bridge (field Amt of BASt). It is not the owner |  | 0% | 0% | 96% |
| doubt | A mark where the record may not be a bridge that exists: outline under 10 m2 (Netherlands, 248 outlines, mostly pieces of a larger structure); perhaps demolished, by its name (the name says afgebroken with a question mark). Empty: no such mark | class | 0% | 3% | 0% |
| road_label | Numbers of the roads at the bridge in one spelling (A13; N19), the same as road_label in the other tables. Belgium: from road_numbers, so the roads over and under the bridge; Germany: from carries, so the road on the bridge. Empty for the Netherlands, whose road stands in the table structures |  | 34% | 0% | 81% |

## works

One row per work, road and period. The fields after periods are new since version 1.8.0. Those of them that are taken from the place (municipality, street, segment_id, road_by_place) are joined by this dataset and are not a statement of the source. Rows: BE 752,876, NL 9,231, DE 0. Key: work_id.

| Field | Meaning | Unit | BE | NL | DE |
|---|---|---|---|---|---|
| work_id | Key |  | 100% | 100% | 0% |
| country | BE, NL or DE |  | 100% | 100% | 0% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% | 100% | 0% |
| road | Road number of the source. Empty for GIPOD, for the Netherlands (the feed names roads on its detour records only) and for 2,979 records of AWV whose line was drawn by hand and is not tied to a road. road_by_place gives the road at the place of the works of GIPOD and of the Netherlands. The three newest road codes of AWV are R1a, R1t and F203h (34 records); all others have five characters |  | 6% | 0% | 0% |
| place | Place in words. Filled only with the source autobahn_api, which is not in the files |  | 0% | 0% | 0% |
| kind | Kind of the object, from the type that the source gives. For AWV the type is often Andere (other) or a list of every object of the contract. Records of GIPOD have the value event (42,932 events on the road) or other, because the file read from the event stream holds no text. safety measure: projects of Wallonia for the safety of a road. In the Netherlands 1,051 of the 1,082 records with the cause Herinrichting / onderhoud van Weg (redesign or maintenance of a road) have the value other. See kind_from_text | class | 100% | 100% | 0% |
| action | Kind of works. AWV: construction or renewal, structural maintenance, repair, measurement or inspection, cleaning. Wallonia: milling and two new layers, milling and one new layer, heavy rehabilitation, surface dressing, works on a structure, safety improvement, new road. GIPOD: works above ground, excavation, event. Netherlands: the types of the feed in plain English (maintenanceWork is maintenance, overheadWorks is overhead works, resurfacingWork is resurfacing) | class | 100% | 100% | 0% |
| source_type | Type in the source language. GIPOD: the effects on traffic, in English, because the file read holds no type of works. Netherlands: the cause named in the feed |  | 100% | 95% | 0% |
| description | Description in the source language. Names of persons, telephone numbers, e-mail addresses and logins are taken out by rule and read [removed] |  | 7% | 95% | 0% |
| owner | Owner or manager. GIPOD: the organisation that registered the record |  | 100% | 100% | 0% |
| start | Start of the period. AWV: local time. GIPOD and the Netherlands: UTC, 60 minutes earlier than local time in winter and 120 minutes in summer. A GIPOD period from midnight therefore starts at 22:00 or 23:00 of the day before (114,583 records). A GIPOD start before the year 2000 is left out (180 records). 1,689 records of AWV have no dates |  | 100% | 100% | 0% |
| end | End of the period, in the time of the field start. Empty for 42 works of Wallonia: six that the source gives as going on and 36 without an end |  | 100% | 100% | 0% |
| date_precision | Meaning and precision of start and end. Values with minute hold local time for AWV and UTC for GIPOD and the Netherlands | class | 100% | 100% | 0% |
| status | State of the works. AWV: the state of the whole site, not of the period: executed (Uitgevoerd), under way (InUitvoering) or planned. Planned joins four states: InOpmaak (being drawn up), NietConcreetGepland (no firm date), ConcreetGepland and ConcreetVoorUitvoering (firm date). On 24 December 2026 the period was over in 1,561 of the 2,954 planned and in 2,302 of the 2,628 under way records of AWV: compare end with the date of use, and see last_change. Cancelled works of AWV (23,777 source records of 6,394 sites) are not in the table. GIPOD and the Netherlands: computed from the dates on 22 December 2026; period over when the end lies before that day, which does not say that the works took place; no dates when a GIPOD record has neither start nor end. Wallonia: listed as project, because the source gives no state | class | 100% | 100% | 0% |
| closure | Largest effect on motor traffic that the source records. It says for what the space was reserved and is no proof that the road was closed (LIMITS.md, test with counted volumes). full carriageway; closed except local traffic; one direction closed; lanes (one or more lanes closed, or alternating traffic); narrowed lanes (lanes are narrower and none is closed); slip road closed (entry, exit or connecting road); closed to goods vehicles (goods vehicles, buses or other heavy vehicles only); cycle path closed (cyclists and mopeds only, in a few records also agricultural vehicles); no carriageway lane (only the hard shoulder, verge, cycle path or another part is occupied; Netherlands: also when the feed names closed or shifted lanes and counts none as closed, 64 records); unknown. On a road with separate carriageways a closed carriageway mostly means one direction, see closed_direction. AWV: from the parts of the road that are occupied, see lanes_open, and where none is named from the measure, see closure_basis. Netherlands: see closure_basis. AWV and GIPOD do not judge a closure in the same way: for 790 records of GIPOD with the request, the period and the place (100 m) of a record of AWV, 317 have the same class | class | 100% | 100% | 0% |
| detour | yes when the source records a detour. See detour_for for the road users. GIPOD and Wallonia: always not recorded, because the files read have no such field | class | 100% | 100% | 0% |
| mobile | yes for moving works. Empty for GIPOD, Wallonia and 182 works of the Netherlands, where the source does not say it | class | 7% | 98% | 0% |
| site_key | Works with the same value belong to one site |  | 100% | 100% | 0% |
| gipod_id | Number that AWV gives for the works in GIPOD. It is the number of the parent record and not of a GIPOD record in this table, so do not join on it. Join by site_key, which the GIPOD records of the same works share with AWV |  | 99% | 0% | 0% |
| structure_key | Number of the structure in the source. Wallonia: number in the regional bridge database, which is not in these files |  | 0% | 0% | 0% |
| length_m | Length in metres. Parts that lie on each other in several source records are counted once. Two carriageways count as two lines. 0 or empty where the source gives a line of length zero (records of AWV that mark a point). Netherlands: length of the lines in the field wkt, for 5,385 works | m | 7% | 58% | 0% |
| source_id | Key of CATALOGUE.csv |  | 100% | 100% | 0% |
| lon | Longitude, WGS 84 | degree (WGS 84) | 100% | 100% | 0% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% | 100% | 0% |
| wkt | Line or outline in WGS 84, simplified by up to 5 m. Netherlands: the lines of the closure, or of the works where the feed draws no closure (219 works). Their point lon and lat is the one that the feed gives for the works |  | 99% | 58% | 0% |
| closure_basis | Netherlands: where the closure was read: management record (the feed names the measure, the vehicles and the carriageway), warning text (only the text for road users says it) or both. AWV: measure only, where the record names no part of the road and the class comes from the measure (alternating traffic or narrowed lanes). Empty when the closure is unknown and for the other sources | class | 0% | 68% | 0% |
| lanes_open | AWV: number of lanes that stay open for traffic as the source states it, the lowest number when a row joins several source records. Also given for 2,317 records with a closed carriageway, for example when traffic uses the other carriageway. The source does not say whether the number is per direction | number | 3% | 0% | 0% |
| detour_for | Road users for whom the detour is meant: all road users, motor vehicles, goods vehicles, other vehicles, cyclists, pedestrians. 831 detours of AWV and 536 of the Netherlands are for cyclists or pedestrians only. Netherlands: the classes of detours.road_users | class | 2% | 45% | 0% |
| status_source | State in the words of the source. Netherlands: 182 records have the state initial or alignmentFinished, before publication. GIPOD: only records with the state Gevalideerd (validated) were read | class | 100% | 100% | 0% |
| kind_from_text | Class read from the words of the record, where they name another class than kind: pavement, structure, road equipment and roadside, or cycle path. AWV: from description; Netherlands: from source_type. Empty when the words name no class, several classes or the class in kind. kind_from_text_method says how the class was found: in samples that were not used to make the methods, 57 of 60 classes of the word lists and 146 of 148 of the text model were right | class | 1% | 3% | 0% |
| periods | GIPOD and the Netherlands: number of periods between start and end, as far as the source gives it. With more than one (1,852 records of GIPOD, 995 of the Netherlands) start and end are the outer limits, and the works do not last all the time between them | number | 93% | 75% | 0% |
| road_code | AWV: road number of the source in full: number, index, kind of carriageway and direction (N0800001). Several codes are separated by a semicolon. The same codes stand in reference_points, road_segments, road_features and pavement_surface |  | 6% | 0% | 0% |
| direction | Direction of the kilometres of the road: ascending, descending or both. AWV: last digit of the road code (1 or 2). At 14,890 of 14,900 pairs of kilometre posts carriageway 2 lies left of carriageway 1 when one looks to rising kilometres, so with traffic on the right 1 is ascending. Wallonia: the sign + or - of the source, read as rising and falling kilometres (not tested) | class | 6% | 0% | 0% |
| closed_direction | AWV: direction whose whole carriageway is taken, for the closures full carriageway and closed except local traffic. Empty for 1,352 of these 12,772 records, which have no road code. It can be the direction of a ramp: see closed_part. On roads that are no motorway a part of the older records with ascending probably stands for the whole road (LIMITS.md) | class | 2% | 0% | 0% |
| carriageway_part | main, side, or main and side. AWV: from the sixth and seventh character of the road code, 00 for the main carriageway; side stands for ramps, link roads, roundabouts and parallel roads. Netherlands: from the carriageway in the feed; side stands for slip roads, connecting and parallel carriageways | class | 6% | 100% | 0% |
| km_from | Lowest kilometre of the works on the road, from the kilometre posts and distances of the source. For works on a road and its ramps (carriageway_part main and side) the sections of the road alone are used. For works on a ramp or link road only (side; 7,139 rows) it is the kilometre on the scale of that ramp, which starts at 0, and not that of the road. Several sections can lie far apart: in 711 rows more than 5 km, so read sections. See km_matches_posts | km | 6% | 0% | 0% |
| km_to | Highest kilometre of the works on the road, see km_from. AWV: for 28,005 of 28,653 rows of one record km_to minus km_from agrees with length_m within 100 m or 10%. Wallonia: 1,270 of 1,272 | km | 6% | 0% | 0% |
| sections | AWV: the sections of the works, one per source record, separated by a semicolon: road code, post and metres to post and metres. N0730001: 5.1+0 to 7.4+0 is the road N73 in the direction of the rising posts, from post 5.1 to post 7.4. The number behind the sign is the distance from the post in metres and can be more than 100 or negative (13+400, 0-14) |  | 6% | 0% | 0% |
| phase | AWV: number of the phase, the contract (KB/00024) or the week, or the month, as written by the agency. Other texts in this free field are left out, because they can hold names (6,226 rows are empty) |  | 6% | 0% | 0% |
| records | AWV: number of source records joined in the row (same site, road, period and state) | number | 7% | 0% | 0% |
| last_change | Day of the last change of the record in the source. AWV: 37,716 of the 42,744 executed records with dates were last changed after the end of the period; 830 were last changed before the start, so their dates are those of the plan. Netherlands: version of the record in the feed | date | 7% | 100% | 0% |
| standard_detour | AWV: standard detour of the motorway that the measures name (198 records). It is the field route_code of the table detours |  | 0% | 0% | 0% |
| hindrance_class | Netherlands: class of hindrance 0 to 4 of the road authority. In the feed 0 goes with a negligible delay, 1 and 2 with up to 10 minutes, 3 with 10 to 30 minutes and 4 with 30 to 60 minutes | class | 0% | 90% | 0% |
| hindrance_category | Netherlands: category of hindrance A to E of the road authority. The feed does not explain the letters | class | 0% | 97% | 0% |
| expected_delay | Netherlands: delay that the road authority expects: negligible, up to 10 minutes, 10 to 30 minutes, 30 to 60 minutes. A forecast, not a measurement | class | 0% | 100% | 0% |
| subject | Netherlands: object of the works named in the feed, for example road, bridge, tunnel, buried cables, crash barrier. other for 6,146 of the 8,440 filled records | class | 0% | 91% | 0% |
| hours_in_periods | Netherlands: hours inside the single periods of the works, added. With night works it is much less than the time between start and end. 26 works have more than ten years, one of them because the source ends it in the year 9999 | hour | 0% | 75% | 0% |
| closed_part | AWV: the part whose whole carriageway is taken, for the closures full carriageway and closed except local traffic: main (the main carriageway), side (only a ramp, link road, roundabout or parallel road, also when the record names a lane of the main carriageway) or main and side. Empty when no road code is given or when the code does not name the part (1,358 of 12,772 records). Use closed_part and not carriageway_part to find a closed main carriageway | class | 2% | 0% | 0% |
| start_local | Start of the period in local time (Brussels and Amsterdam have the same clock). AWV and Wallonia: the same as start. GIPOD and the Netherlands: converted from UTC. For 129,923 records of GIPOD the day differs from the day in start. Use this field to compare sources |  | 100% | 100% | 0% |
| end_local | End of the period in local time, see start_local. For 70,907 records of GIPOD the day differs from the day in end |  | 100% | 100% | 0% |
| municipality | Municipality in which the point of the works lies. Flanders: outlines of the reference map (GRB) with the names of 2025; for 99.3% of the GIPOD records of a municipal body it is the municipality where most records of this body lie. Netherlands: municipality of the segment in segment_id. Empty for Brussels and Wallonia, except one project of Wallonia at the border |  | 100% | 94% | 0% |
| street | Street at the place of the works. GIPOD: the street with the greatest length inside the outline and 5 m around it, from the Wegenregister, or the street of the nearest segment within 20 m. Netherlands: street of the nearest segment of the national road database within 20 m, without cycle paths and footpaths; 7,576 of 8,235 descriptions name this street. Empty for AWV, whose works have a road number |  | 91% | 94% | 0% |
| street_share | GIPOD: share of the street named in street in the length of all roads inside the outline (0 to 1). 77% of the outlines with a road have 0.9 or more. A low value means that the outline covers several streets | share, 0 to 1 | 87% | 0% | 0% |
| segment_id | Key of the table road_segments: the longest segment of the street in the outline (GIPOD) or the nearest segment (Netherlands). Empty where that segment is not in road_segments |  | 92% | 94% | 0% |
| segment_distance_m | Distance in metres from the outline (GIPOD) or the point (Netherlands) to the segment, at most 20. 0 when the segment lies in the outline or within 5 m of it | m | 92% | 94% | 0% |
| road_by_place | Number of the road on which the segment lies, for GIPOD and the Netherlands. Belgium: as in the field road (N0800). Netherlands: as in road_segments (002 is the A2, N207). Of 1,337 GIPOD records with the period of a record of AWV, 1,040 have its road number; the others lie on another road of the same site. 752 of the 758 Dutch descriptions with a road number name this road |  | 10% | 16% | 0% |
| km_matches_posts | AWV: yes when the nearest kilometre post of the road (of the ramp for works on a ramp only), at most 150 m from the point of the works, lies between km_from and km_to with 1 km to spare. no for 527 records: 229 of them are on the A1, all but one from before 2019 or without dates, most with kilometres 10.0 lower than those of the posts of today. Empty when no post of the road lies within 150 m | class | 5% | 0% | 0% |
| period_relation | GIPOD records with the site_key of a site of AWV: relation of their period to the periods of that site, in local time: same period, same period within 2 hours (start and end together), overlaps, no overlap, no dates | class | 1% | 0% | 0% |
| awv_work_id | GIPOD records with the site_key of a site of AWV: work_id of the period of AWV that differs least from their period or, where none is the same, of the period with the longest overlap. Do not add the days of the two records |  | 1% | 0% | 0% |
| period_doubtful | Why the period cannot be used as it stands: end before start; end is a placeholder (2099 or 9999); start outside 2000 to 2035; end after 2060; longer than ten years. Empty: nothing found. The dates themselves stay as the source gives them | class | 0% | 0% | 0% |
| kind_from_text_method | How kind_from_text was found. word list: fixed words for each class. text model: a linear support vector machine that learned from 14,311 records of AWV with a known class; used only for the class road equipment and roadside, for records of kind other in which the word lists find no class and this class leads the second by 1.0 or more. See METHODS.md | class | 1% | 3% | 0% |
| road_label | One spelling of the road number, the same in every table: search and join roads by this field. Belgium: as on the signs (N80, A13, N12g; ring roads with an index R1-1). Germany: A45, B1, K7(SI). Netherlands: the number alone (2 for the A2, 207 for the N207), because the letter differs between the sources; three numbers of the road register that a provincial road elsewhere has too read state road 708, state road 783 and state road 835 (a part of the N35). Made in this dataset from the field road, and where that is empty from road_by_place. Empty where the source gives no road or something else than a number |  | 17% | 16% | 0% |

## crashes

One row per crash. Belgium and Germany: crashes with injured or killed persons. Netherlands: all registered crashes, including damage only. Rows: BE 326,515, NL 1,237,603, DE 2,219,353. Key: crash_id.

| Field | Meaning | Unit | BE | NL | DE |
|---|---|---|---|---|---|
| crash_id | Key. Belgium and Germany: the number of the row in the file of the source, so the key can change when the holder publishes a new file. Do not use it to join two versions |  | 100% | 100% | 100% |
| country | BE, NL or DE |  | 100% | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% | 100% | 100% |
| municipality_code | Code of the municipality in the source. Belgium: the 565 municipalities of 2025 in all years. Netherlands: the 342 municipalities of the road network of 26 August 2026 in all years. Germany: the code of the year of the crash, so a municipality that merged changes its code; use nuts3 for a series |  | 100% | 100% | 100% |
| municipality | Municipality |  | 100% | 100% | 0% |
| year | Year | year | 100% | 100% | 100% |
| month | Month |  | 100% | 0% | 100% |
| weekday | 1 Monday to 7 Sunday | class | 100% | 0% | 100% |
| hour | Hour, 0 to 23. Empty when the source gives no hour | hour of the day | 100% | 0% | 100% |
| severity | Class of the crash by its most severe consequence, as coded by the source. Belgium: fatal joins the codes 1 (killed) and 2 (fatally injured), serious is code 3, slight is code 4; the variable list of Statbel gives no definition of the classes. Germany: categories 1, 2 and 3 of the Unfallatlas (killed, seriously injured, slightly injured); the description of the data set names the most severe consequence as the criterion and leaves the definition of the classes to the web pages of Destatis. Netherlands: fatal (DOD), injury (LET), damage only (UMS); the open file does not split the injuries. The manual of BRON states that the difference between admission to hospital and first aid is no longer reliable since 2019. No source file read here states a period after the crash within which a death counts. Do not compare serious between countries without the definitions of the holders | class | 100% | 100% | 100% |
| pedestrian | 1 when a pedestrian was involved, 0 when none is among the known road users, empty when no type of road user is known and the type of collision names none. In Belgium and the Netherlands also 1 when the type of collision is one with a pedestrian. Belgium: the source gives the first two road users only | class | 90% | 76% | 100% |
| bicycle | 1 when a bicycle was involved, 0 when none is among the known road users, empty when no type of road user is known. Belgium: first two road users only | class | 90% | 76% | 100% |
| motorcycle_moped | 1 when a motorcycle or moped was involved, 0 when none is among the known road users, empty when no type of road user is known. Belgium: first two road users only | class | 90% | 76% | 100% |
| car | 1 when a passenger car was involved, 0 when none is among the known road users, empty when no type of road user is known. Belgium: first two road users only | class | 90% | 76% | 100% |
| goods_vehicle | 1 when a goods vehicle was involved, 0 when none is among the known road users, empty when no type of road user is known. Belgium (first two road users only) and the Netherlands: vans included. Germany: goods vehicles as defined by the source (over 3.5 t), not given for 2017. The field has not the same meaning in the three countries: use lorry for a comparison | class | 90% | 76% | 91% |
| junction | At a junction. Netherlands: as recorded by the police. It can differ from location_level, which is the place that BRON gives: in the municipality of Utrecht 621 of 5,976 crashes placed on a junction have the value no | class | 100% | 65% | 0% |
| collision | Type of collision, classes of the source. Netherlands: unknown for 507,497 crashes, most of them with damage only | class | 100% | 100% | 100% |
| light | Light: day, twilight or dark. The state of the street lights is in the field lighting | class | 97% | 100% | 100% |
| surface | State of the road surface as the source gives it. Belgium gives dry, wet, ice or snow, clean, dirty and pairs of them. Where only clean or dirty stands (37,618 crashes) the source does not say whether the surface was dry or wet: use surface_state | class | 100% | 65% | 100% |
| pavement | Netherlands: type of pavement recorded by the police | class | 0% | 64% | 0% |
| weather | Belgium: weather, classes of the source. Netherlands: dry, rain, fog, snow or hail, strong gusts; a second class follows after a semicolon | class | 100% | 64% | 0% |
| built_up | Inside the built-up area | class | 96% | 66% | 0% |
| road_type | Type of the road | class | 100% | 28% | 0% |
| speed_limit | Speed limit in km/h | km/h | 0% | 85% | 0% |
| on_bridge | Netherlands: 1 when the police recorded bridge or viaduct (code 200 of BRON). The mark does not find all crashes on bridges: of the 4,972 marked crashes with a link 1,025 lie on a link that is marked as bridge, and 19,173 crashes on such links have no mark. Empty for the crashes with a short registration | class | 0% | 66% | 0% |
| in_tunnel | Netherlands: 1 when the police recorded tunnel (code 280 of BRON). The mark does not find all crashes in tunnels: of the 6,835 marked crashes with a link 840 lie on a link that is marked as tunnel, and 3,312 crashes on such links have no mark. Empty for the crashes with a short registration | class | 0% | 66% | 0% |
| road_works | 1 when road works were recorded. Netherlands: work in progress as a special circumstance. Belgium: only when works on the carriageway were the obstacle that was hit, so it does not count all crashes at works; empty when the obstacle was not recorded. Netherlands: empty for the 421,796 crashes with a short registration (7,689 with injury), which hold no circumstances | class | 90% | 66% | 0% |
| temporary_closure | Netherlands: 1 when a temporary closure was recorded | class | 0% | 66% | 0% |
| location_level | What the point stands for. Belgium: coordinates, municipality (a point that the source uses for the whole municipality, see location_note) or none. Germany: coordinates; the file of the source holds only crashes with a place. Netherlands: junction, hectometre post or middle of road segment (these three are the level exact of BRON and were called exact up to version 1.4.0); junction, one of several and hectometre post, one of several (the source could not tell which one and chose one); street and municipality (a road segment or a junction in that street or municipality chosen by the source). The manual of BRON gives an accuracy of 200 m for roads with hectometre posts and no place within a road segment | class | 100% | 100% | 100% |
| road | Road number. Belgium: the regional road or motorway whose axis lies within 30 m, added in this dataset. Flanders writes five characters (N0800), Wallonia writes N80 or N237a (46,959 crashes, since version 1.8.0; a branch or a junction lane has the number of its road). Netherlands: number of the source |  | 46% | 36% | 0% |
| road_manager_kind | Kind of road manager. Belgium: region for the crashes with a road number. Netherlands: other stands for the code T of the source | class | 46% | 73% | 0% |
| lon | Longitude, WGS 84 (EPSG:4326). Read location_level first: in the Netherlands the point can be the middle of a road segment or a place that the source chose in a street or a municipality | degree (WGS 84) | 89% | 100% | 100% |
| lat | Latitude, WGS 84 (EPSG:4326), see lon | degree (WGS 84) | 89% | 100% | 100% |
| link_id | Key of links: the nearest link within 30 m. Empty for crashes placed only on a street or a municipality, and for Dutch crashes on the middle of a segment longer than 200 m |  | 83% | 67% | 95% |
| link_distance_m | Distance to that link in metres | m | 83% | 67% | 95% |
| road_users_known | Whether the source gives the type of the road users: all, some (at least one is unknown) or none. For the shares of road users leave out the crashes with none: 31,856 in Belgium (all with injury) and 294,163 in the Netherlands (4,484 of them with injury) | class | 100% | 100% | 100% |
| obstacle | Belgium: the obstacle that was hit, or none. Empty when the source does not record it or gives it as unknown | class | 90% | 0% | 0% |
| lighting | Street lights on, street lights off or no street lights. Belgium: for crashes in the dark only. Netherlands: for crashes at any time of the day, given by the source for 65% of them. Germany: not in the source | class | 23% | 65% | 0% |
| accident_type | Germany: type of accident (UTYP1), the conflict that led to the crash. It differs from collision, which is the kind of the first contact. The column PLST of the files of 2023 to 2025 is not in this table | class | 0% | 0% | 100% |
| place_segment_length_m | Netherlands: length of the road segment on whose middle the crash is placed, in metres. The crash can have happened up to half this length from the point | m | 0% | 27% | 0% |
| location_note | Belgium: remark on a point that is not the place of the crash | class | 0% | 0% | 0% |
| place_outside_municipality | Flanders: yes when the point lies more than 500 m outside the municipality of the record, no otherwise. Empty where there are no coordinates, and for Wallonia and Brussels, whose outlines were not at hand | class | 56% | 0% | 0% |
| injury_crash | 1 for a crash with an injured or killed person, 0 for damage only (Netherlands). It is the same class in the three countries, a registered crash with an injured or killed person, but not the same degree of registration: compare changes inside a country and not levels between countries | class | 100% | 100% | 100% |
| lorry | 1 when a lorry was involved, 0 when none is among the known road users, empty when no type of road user is known. Belgium: code 04, first two road users only. Netherlands: lorry, tractor unit and articulated lorry. Germany: the field IstGkfz, not given for 2017. The one class of goods vehicles that can be compared between the countries | class | 90% | 76% | 91% |
| van | 1 when a van was involved (Belgium code 05, Netherlands Bestelauto), else as in lorry. Empty for Germany: the source has no mark for vans | class | 90% | 76% | 0% |
| other_road_user | 1 when a road user was involved that has no field of its own: bus, tram, tractor, mobility scooter or other. Germany: the field IstSonstige, in 2017 with the goods vehicles | class | 90% | 76% | 100% |
| surface_state | dry, wet, or ice or snow, with one meaning in the three countries. Empty where the source gives nothing, unknown, or only clean or dirty | class | 80% | 65% | 100% |
| road_layout | Netherlands: shape of the road at the place of the crash: straight, bend, roundabout, junction with 3 arms, junction with 4 arms, slip road. The field junction joins the roundabouts and the junctions | class | 0% | 65% | 0% |
| road_km | Kilometre on the road. Netherlands: hectometre post of the source, for the crashes that it places on a post, and for 8,945 crashes that are placed only on a street or a municipality. Belgium: added in this dataset; Flanders the nearest kilometre post of the road within 60 m (posts of ramps, which have a scale of their own, only where the road has no others), Wallonia the place between the two nearest posts of the road, which are one kilometre apart | km | 40% | 30% | 0% |
| road_label | One spelling of the road number, the same in every table: search and join roads by this field. Belgium: as on the signs (N80, A13, N12g; ring roads with an index R1-1). Germany: A45, B1, K7(SI). Netherlands: the number alone (2 for the A2, 207 for the N207), because the letter differs between the sources; three numbers of the road register that a provincial road elsewhere has too read state road 708, state road 783 and state road 835 (a part of the N35). Made in this dataset from the field road. Empty where the source gives no road or something else than a number |  | 46% | 36% | 0% |

## count_sites

One row per counting place. A census section of North Rhine-Westphalia that the source gives in several parts has one row per part, with the suffix -2 to -9 and the same values. INWEVA: main carriageways, and since version 1.8.0 ramps, link roads and roundabouts. For the traffic on a road keep the places whose road_part is empty or main carriageway. Rows: BE 5,502, NL 16,029, DE 13,340. Key: site_id.

| Field | Meaning | Unit | BE | NL | DE |
|---|---|---|---|---|---|
| site_id | Key. Cycle paths of Zeeland: NL-SK, road, begin and end in metres. Sections of INWEVA: NL-I and the number of the section in 2025, or NL-I, the last year of the section and its number in the file of that year. One key joins the years of a section, by the links that the source gives between its yearly networks where at least 80% of the lines agree, and otherwise by side, length (within 10%) and line (90% in common) |  | 100% | 100% | 100% |
| country | BE, NL or DE |  | 100% | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% | 100% | 100% |
| name | Name in the source language |  | 66% | 98% | 18% |
| road | Road number of the source. In Zeeland also numbers of water boards and municipalities (4190, 5057). INWEVA: up to 2023 the files give the number without A or N. The letter comes from the road of 2024 or 2025 on the same line, or from the number where only one road has it today; elsewhere the number stands alone. Ramps and link roads take the letter of the nearest main carriageway with the same number within 1 km |  | 57% | 96% | 98% |
| direction | Direction in the source. INWEVA: Re and Li are the right and the left side on the kilometre scale, with the kind of road at the begin and the end of the section in the codes of the source: HR main carriageway, OPR on ramp, AFR off ramp, PST point where a ramp leaves or meets a carriageway, VBS, VBR, VBD, VBW, VBI and VBK link roads, NRB, MRB, TRB and GRB roundabouts |  | 100% | 99% | 100% |
| lon | Longitude, WGS 84. Loops of AWV: the reference point of the kilometre in the name. Counters of BASt and sections of INWEVA: place of the last year | degree (WGS 84) | 100% | 100% | 100% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% | 100% | 100% |
| source_id | Key of CATALOGUE.csv |  | 100% | 100% | 100% |
| first_year | First year with a value | year | 100% | 100% | 100% |
| last_year | Last year with a value | year | 100% | 100% | 100% |
| values | Number of values | number | 100% | 100% | 100% |
| moved_m | Counters of BASt that stood at another place in part of their years: largest distance between two places of the series in metres, given above 200 m. Compare the years before and after with care | m | 0% | 0% | 1% |
| note | Remark on the counting place, for example the road numbers of earlier years. INWEVA: tells that a section is not in the network of 2025, and of which year its place is. Cycle paths of Zeeland: tells that the source does not say whether both sides of the road are counted. Posts of awv_telposten: tells when several posts stand at one kilometre, and when the place is that of the other carriageway |  | 1% | 35% | 0% |
| same_counter_as | Another counting place of this table with the same measurements. Germany: a section of the census of North Rhine-Westphalia and a counter of BASt on the same road, within 2 km, with the same volumes of all and of heavy vehicles in 2021. Zeeland: a point (values to 2022) and a section (values from 2023) of the same road and hectometre, whose volumes in the two files of the province agree within 0.5%. Belgium: a post of awv_telposten that is a permanent loop of awv_loops, read from another file of AWV; in the 38 years that both files give, the means agree within 10%. Do not add the two |  | 0% | 0% | 3% |
| road_part | The part of the road that is counted. main carriageway, interchange (link road of an interchange) and on or off ramp: Verkeerscentrum by the road category of the source, INWEVA by the kind of road. ramp or link road: posts of awv_telposten by the road code, and sections of INWEVA between two points where a ramp leaves or meets a carriageway. lanes at a junction: posts of awv_telposten that count a part of the lanes. roundabout and other (crossings of the median, bus lanes, reversible lanes, service areas): INWEVA. cycle path: Zeeland. Empty for the other sources. The clusters and the map use only places on a main carriageway and places without this field | class | 46% | 90% | 0% |
| municipality | Municipality of 2025 in whose outline the point of the record lies (Flanders, GRB of 22 December 2026). Joined in this dataset by place, not a statement of the source. Empty outside Flanders |  | 91% | 0% | 0% |
| opposite_site_id | The counting place of the other direction of the same road, for sources that count one direction. INWEVA: named by the source for the network of 2025. Loops of AWV: the other loop of the same kilometre. Verkeerscentrum and Flevoland: the same two ends in reverse order. Volumes of the two may be added for the traffic in both directions |  | 34% | 14% | 0% |
| road_label | One spelling of the road number, the same in every table: search and join roads by this field. Belgium: as on the signs (N80, A13, N12g; ring roads with an index R1-1). Germany: A45, B1, K7(SI). Netherlands: the number alone (2 for the A2, 207 for the N207), because the letter differs between the sources; three numbers of the road register that a provincial road elsewhere has too read state road 708, state road 783 and state road 835 (a part of the N35). Made in this dataset from the field road. Empty where the source gives no road or something else than a number |  | 57% | 96% | 98% |

## counts

Traffic counts in long form: one row per counting place, year, month or day, quantity and period. These fields together are the key of a row. For one volume per place and year use the table traffic_per_year. Rows: BE 777,441, NL 252,736, DE 86,646. Key: site_id, year, month, day, quantity, period.

| Field | Meaning | Unit | BE | NL | DE |
|---|---|---|---|---|---|
| site_id | Key |  | 100% | 100% | 100% |
| year | Year | year | 100% | 100% | 100% |
| month | Month |  | 99% | 0% | 1% |
| day | Date for counts of one day | date | 0% | 0% | 1% |
| quantity | What was counted. Heavy differs per source: vehicles longer than 6.9 m (Verkeerscentrum, interchanges and ramps included), longer than 5.6 m (Flevoland, and Zeeland from 2023; includes long vans), the classes middle and heavy together (INWEVA, Utrecht, Zeeland 2020 to 2022), goods vehicles (Overijssel), vehicles over 3.5 t (BASt), heavy traffic of the census, class heavy of Telraam. heavy vehicles and cars with a trailer: counters of type 2 of BASt, which cannot tell the two apart. bicycles and mopeds: Zeeland, 2020 to 2022 | class | 100% | 100% | 100% |
| value | Number | see quantity | 100% | 100% | 100% |
| period | Time to which the value refers. Overijssel (all vehicles) and Utrecht give two values for a year, for all days and for the working days: do not add them. The means of AWV for 2016 rest on at most 307 days. Mean of the days counted in the year: the posts of awv_telposten, 6 to 15 days for the posts of 2017 and 2018, up to a year for the permanent loops (field days_counted) | class | 100% | 100% | 100% |
| directions | one or both. part of one direction: a post of awv_telposten that counts a part of the lanes at a junction. not stated: bicycles and mopeds of Zeeland | class | 100% | 100% | 100% |
| method | How the value was obtained. INWEVA gives it for each section and year, apart for all vehicles and for the classes of length: observed, derived from other counters, model, or corrected, all by the road manager. 2024 and 2025: from the quality figure of the source, 90 and more observed, 80 to 90 derived, below 80 model (mainly floating car data). 54 values of 2013 have a code that the source does not explain | class | 100% | 100% | 100% |
| days_counted | Number of days in the value. Empty when the source gives none or 0 days for a mean, which holds for 1,197 values of BASt. 241 yearly means of BASt rest on 1 to 29 days | day | 1% | 0% | 74% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% | 100% | 100% |
| source_id | Key of CATALOGUE.csv |  | 100% | 100% | 100% |
| note | Remark on the value: remarks of the source (for example works at the counting place) and how the value was read. INWEVA: tells where a volume is far below that of the other direction, where more heavy vehicles than vehicles are given (nine values, doubtful), and where 0 heavy vehicles were counted on a main carriageway because they use the parallel carriageway. Verkeerscentrum: tells for eleven segments in which months the source lists them in another category (interchange or ramp) than road_part |  | 0% | 3% | 21% |
| value_plausible | yes: tested and in order. no and doubtful: see the rules. Empty: not tested (the census, Utrecht, Telraam, bicycles, places with fewer than three years of BASt, Flevoland, Overijssel and Zeeland, and all but seven values of Zuid-Holland). Loops of AWV, no: the loop counted wrongly in that year (the last part of the rule is also used for the permanent loops of awv_telposten). Rule: the volume from 3 to 4 h is more than 30% of the volume from 17 to 18 h and more than twice its share in the other years of the loop; or more than 25,000 vehicles per day and lane; or more than three times above or below the median of the years of the loop. doubtful: the loops of the two directions of the same place differ by more than a factor of 1.7 in that year (95% of the pairs stay below 1.31), so one of them is probably too low. The rule on two directions also holds for Flevoland. Verkeerscentrum, doubtful: a month with less than a tenth of the median of the year, or fewer than 0.5% long vehicles at more than 5,000 vehicles per day; on interchanges and ramps also a month with 0 vehicles, which can be a closure. Also the months of a motorway stretch that is out of balance with the stretch beside it for a year or more (note says so, METHODS.md section 3). Zuid-Holland, doubtful: the total is not the sum of the two directions. INWEVA, doubtful: more than three times above or below the median of the years of the section while no year beside it lies within 20%, or more than twice above or below the years before and after, which agree within 20%; it can be a year with a long closure. Also a volume that was not observed and is more than 1.7 times below that of the other direction on the same line, and values of no or almost no heavy vehicles on busy sections. BASt, Flevoland, Overijssel and Zeeland, doubtful: more than twice above or below the years before and after, which agree within 20%, or more than three times above or below the median and outside the range of both years beside it. Such a year can be a real year of works, see note. Heavy vehicles of these four sources take the mark of the volume of all vehicles | class | 100% | 97% | 74% |

## counts_hourly

Mean volume per hour of all motor vehicles, one direction. Belgium: loops of AWV, 2007 to 2016, by kind of day. Netherlands: sections of INWEVA in 2025, all days and working days, ramps and link roads included. The volumes of INWEVA are partly derived or modelled: see method in counts. Rows: BE 35,084, NL 17,354. Key: site_id, year, day_type.

| Field | Meaning | Unit | BE | NL |
|---|---|---|---|---|
| site_id | Key |  | 100% | 100% |
| year | Year | year | 100% | 100% |
| day_type | Days in the mean | class | 100% | 100% |
| days_counted | Number of days in the value. Empty when the source gives none or 0 days for a mean, and for INWEVA | day | 100% | 0% |
| t16 | Vehicles from 6:00 to 22:00 | vehicles in 16 hours | 100% | 100% |
| t24 | Vehicles in 24 hours. INWEVA: total of the hourly file. It lies within 1% of the volume in counts for 89% of the sections and within 5% for all with more than 500 vehicles per day | vehicles in 24 hours | 100% | 100% |
| h00 | Vehicles from 0:00 to 1:00 | vehicles per hour | 100% | 100% |
| h01 | Vehicles from 1:00 to 2:00 | vehicles per hour | 100% | 100% |
| h02 | Vehicles from 2:00 to 3:00 | vehicles per hour | 100% | 100% |
| h03 | Vehicles from 3:00 to 4:00 | vehicles per hour | 100% | 100% |
| h04 | Vehicles from 4:00 to 5:00 | vehicles per hour | 100% | 100% |
| h05 | Vehicles from 5:00 to 6:00 | vehicles per hour | 100% | 100% |
| h06 | Vehicles from 6:00 to 7:00 | vehicles per hour | 100% | 100% |
| h07 | Vehicles from 7:00 to 8:00 | vehicles per hour | 100% | 100% |
| h08 | Vehicles from 8:00 to 9:00 | vehicles per hour | 100% | 100% |
| h09 | Vehicles from 9:00 to 10:00 | vehicles per hour | 100% | 100% |
| h10 | Vehicles from 10:00 to 11:00 | vehicles per hour | 100% | 100% |
| h11 | Vehicles from 11:00 to 12:00 | vehicles per hour | 100% | 100% |
| h12 | Vehicles from 12:00 to 13:00 | vehicles per hour | 100% | 100% |
| h13 | Vehicles from 13:00 to 14:00 | vehicles per hour | 100% | 100% |
| h14 | Vehicles from 14:00 to 15:00 | vehicles per hour | 100% | 100% |
| h15 | Vehicles from 15:00 to 16:00 | vehicles per hour | 100% | 100% |
| h16 | Vehicles from 16:00 to 17:00 | vehicles per hour | 100% | 100% |
| h17 | Vehicles from 17:00 to 18:00 | vehicles per hour | 100% | 100% |
| h18 | Vehicles from 18:00 to 19:00 | vehicles per hour | 100% | 100% |
| h19 | Vehicles from 19:00 to 20:00 | vehicles per hour | 100% | 100% |
| h20 | Vehicles from 20:00 to 21:00 | vehicles per hour | 100% | 100% |
| h21 | Vehicles from 21:00 to 22:00 | vehicles per hour | 100% | 100% |
| h22 | Vehicles from 22:00 to 23:00 | vehicles per hour | 100% | 100% |
| h23 | Vehicles from 23:00 to 24:00 | vehicles per hour | 100% | 100% |
| source_id | Key of CATALOGUE.csv |  | 100% | 100% |
| value_plausible | Loops of AWV: no when the loop counted wrongly in that year, doubtful when the loops of the two directions differ too much (rules in the table counts). Empty when there is no mean of all days, and for INWEVA | class | 100% | 0% |

## limit_signs

Signs that limit mass, axle load, height, width or length, and in Belgium signs that prohibit goods vehicles (C23). Netherlands: about 1,190 signs carry a distance in their text, such as VOOR(500 m). They announce a limit that applies that far ahead and not at the place of the sign. 350 signs name an exemption (UIT). Rows: BE 14,579, NL 15,934. Key: sign_id.

| Field | Meaning | Unit | BE | NL |
|---|---|---|---|---|
| sign_id | Key |  | 100% | 100% |
| country | BE, NL or DE |  | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% | 100% |
| limit | What the sign limits: total mass, axle load, height, width, length, or goods vehicles prohibited (Belgian sign C23; its value, where the sign has one, has no unit) | class | 100% | 100% |
| value | Number | see unit | 79% | 99% |
| unit | Unit of the value | class | 79% | 100% |
| text | Text or value of the sign |  | 79% | 99% |
| sign_code | National code of the sign | class | 100% | 100% |
| manager | Manager of the sign, as in the source. In Flanders written with spaces since version 1.8.0 (Gemeente Hasselt); AWV and a number is a district of the road agency |  | 100% | 100% |
| placed | Date of placing, Netherlands: first seen | date | 40% | 100% |
| source_id | Key of CATALOGUE.csv |  | 100% | 100% |
| lon | Longitude, WGS 84 | degree (WGS 84) | 100% | 100% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% | 100% |
| value_plausible | yes when the value lies in the usual range of the limit (mass 0.5 to 60 t, axle load 0.5 to 20 t, height and width 1.5 to 7 m, length 3 to 30 m), no when it is in another unit or misread | class | 78% | 99% |
| last_seen | Netherlands: date on which the sign was last seen by the source. 10,773 of the 15,934 signs were last seen in 2022. Empty for Belgium | date | 0% | 100% |
| street | Name of the road at the sign. Netherlands: as the source gives it. Flanders: name of the road segment that was joined by place, see segment_id |  | 59% | 98% |
| segment_id | Road segment of the sign, the key of road_segments. Netherlands: named by the source (13,488 signs). Flanders: joined by place, the nearest road for motor vehicles within 15 m, and only when no other road lies less than 5 m farther away (9,065 of 14,098 signs). Of the signs of municipalities 93% have the same manager as this segment |  | 62% | 85% |
| direction_deg | Netherlands: direction of travel of the traffic that the sign addresses, in degrees from north, as in the source | degree from north | 0% | 100% |
| road | Number of the road of that segment, where it has one |  | 6% | 2% |
| segment_distance_m | Flanders: distance from the sign to the segment that was joined by place, in metres. Empty where the source names the segment | m | 62% | 0% |
| municipality | Municipality of 2025 in whose outline the point of the record lies (Flanders, GRB of 22 December 2026). Joined in this dataset by place, not a statement of the source. Empty outside Flanders |  | 96% | 0% |
| road_label | One spelling of the road number in road, the same in every table: search and join roads by this field |  | 6% | 2% |

## dangerous_points

Official yearly lists of dangerous places in Flanders, and the crash concentration zones of Brussels. One row is a place in the list of one year: count place_key to count places. A place is on the list because of its crashes in the years before, so more crashes there are the rule of the list, and fewer crashes afterwards are partly chance. The place is a point inside the published outline. Municipality names are those of the list year. Rows: BE 2,853. Key: point_id.

| Field | Meaning | Unit | BE |
|---|---|---|---|
| point_id | Key |  | 100% |
| country | BE, NL or DE |  | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% |
| list_year | Year of the list. Brussels: the last year of the crashes on which the list rests (2021 and 2023); the source calls the second one the list of 2024 | year | 100% |
| list | Road users for whom the list is made | class | 100% |
| municipality | Municipality |  | 95% |
| description | Description in the source language |  | 100% |
| priority | Priority score of the source | score | 17% |
| by_casualties | On the list because of casualties. yes for all points of the lists for all road users | class | 78% |
| by_vulnerable_users | On the list because of vulnerable road users. The list of 2018 has no for all its points: the mark was not used in that year | class | 78% |
| lon | Longitude, WGS 84 | degree (WGS 84) | 100% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% |
| source_id | Key of CATALOGUE.csv |  | 100% |
| place_key | Key of the place over the years: the point_id of its first point. Points of the lists for all road users within 25 m of each other are one place: 862 places, 26 of them on all eight lists. Points of the lists for cyclists have the key of the nearest point of the same year within 100 m when the source says that they are on that list too |  | 90% |
| on_dynamic_list | Lists for cyclists: yes when the source says that the point is on the list for all road users too. A point of that list of the same year lies within 100 m of 342 of the 345 points with yes and of 2 of the 131 with no | class | 17% |

## safety_measures

Small safety measures of AWV. Measures of the programme of dangerous points name their list years; the list of 2026 is not in dangerous_points. Rows: BE 888. Key: measure_id.

| Field | Meaning | Unit | BE |
|---|---|---|---|
| measure_id | Key |  | 100% |
| country | BE, NL or DE |  | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% |
| programme | Programme. 21 measures are in both programmes of the source and are given here as dangerous point | class | 100% |
| status | State of the measure: finished or soon. The source gives no date | class | 100% |
| list_years | Years in which the place was on the list |  | 40% |
| measures_nl | Measures, in Dutch |  | 100% |
| source_id | Key of CATALOGUE.csv |  | 100% |
| lon | Longitude, WGS 84. The point is the centre of the parts of the measure, or the nearest place of a part where the centre lies more than 100 m from all of them | degree (WGS 84) | 100% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% |
| measures | The measures in English, separated by a semicolon | class | 100% |
| place_key | Key of the place in dangerous_points: the nearest point within 50 m on a list of a year that the measure names |  | 36% |
| place_distance_m | Distance to that point in metres | m | 36% |
| municipality | Municipality of 2025 in whose outline the point of the record lies (Flanders, GRB of 22 December 2026). Joined in this dataset by place, not a statement of the source. Empty outside Flanders |  | 100% |

## pavement_surface

Surface layer of roads. Zuid-Holland lists the binder and base courses of some places beside the surface layer; they are left out where the same outline has a surface layer, and 25 without one are kept. The two carriageways of a Flemish road are two rows, see road_code and direction. Rows: BE 23,236, NL 189,210. Key: surface_id.

| Field | Meaning | Unit | BE | NL |
|---|---|---|---|---|
| surface_id | Key |  | 100% | 100% |
| country | BE, NL or DE |  | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% | 100% |
| surface | Type of the surface layer. State roads of the Netherlands: from the code of the source. The source publishes no list of its codes. Read are ZOAB and ZOEAB (porous asphalt), SMA, DAB, OAB, CEBE, ACSURF, ACBIND and ACBASE (asphalt concrete), DIV-BI, STAB, GAB and EAB (asphalt), DGD, COMBID and ZSA (thin surface layer) and BSS (block or stone paving). 43,468 areas have another code or none and an empty surface; the most frequent codes are TV, DIV-BE, GS, CGV, SKS, BBN and OGV | class | 100% | 76% |
| source_code | Code of the source |  | 57% | 98% |
| laid | Date of laying, or the year alone. Belgium: only 47 sections, because the date in the source is the day on which the record was made or the section was surveyed in the other rows. See laid_precision, record_date, survey_date and last_pavement_works |  | 0% | 56% |
| road | Road number of the source |  | 100% | 17% |
| length_m | Length in metres | m | 100% | 0% |
| manager | Manager |  | 100% | 100% |
| source_id | Key of CATALOGUE.csv |  | 100% | 100% |
| lon | Longitude, WGS 84 | degree (WGS 84) | 100% | 100% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% | 100% |
| on_structure | yes when the layer lies on a structure. State roads of the Netherlands only; the provinces and Flanders do not say it, so the field is empty there | class | 0% | 64% |
| area_m2 | Area in square metres. State roads of the Netherlands: whole square metres as in the source, 0 for 4,801 areas of less than 1 m2 | m2 | 0% | 100% |
| road_part | Part of the road to which the surface belongs (provinces of Zuid-Holland and Utrecht). Utrecht: from the first part of the description, or from the material where there is no description | class | 0% | 36% |
| record_date | Belgium: day on which the record was made in the register of the agency. It says nothing about the age of the pavement | date | 100% | 0% |
| laid_precision | day or year. State roads of the Netherlands: year for the 13,844 dates on 1 January. 13,049 more dates fall on the first day of another month, about six times as many as on an average day, so many of them are known to the month only | class | 0% | 56% |
| road_code | Flanders: road number of the source in full, with the direction in the last digit (N0800001). It joins the kilometre posts and road_segments |  | 100% | 0% |
| direction | Flanders: direction of the kilometres on this carriageway, ascending or descending. 6,191 rows differ from another row only in this field and the road code | class | 100% | 0% |
| km_from | Lowest kilometre. Flanders and Utrecht: from the source; 4,816 Flemish sections lie on ramps and link roads and have the kilometres of the ramp. Zuid-Holland: from the number of the hectometre in the name of the object. State roads of the Netherlands: kilometre of the centre of the area, computed from the kilometres of the segment in the national road network; km_to has the same value. The same computation agrees with the kilometres of Utrecht within 100 m in 26,929 of 27,878 areas and with those of Zuid-Holland in 24,665 of 25,507 | km | 100% | 80% |
| km_to | Highest kilometre, see km_from | km | 100% | 80% |
| survey_date | Flanders: day on which the agency last recorded the state of the section. The type of the surface holds for this day. 10,437 sections were recorded in 2021 and 1,527 before 1995 | date | 100% | 0% |
| mixture | Flanders: asphalt mixture of the surface layer, read from the remark of the source (SMA-C2, AB-4C). A question mark is that of the source. 34 sections of the type concrete have one, so their type is older than the remark | class | 9% | 0% |
| layers_nl | Flanders: layers and thicknesses in the words of the agency, in Dutch (66 sections) |  | 0% | 0% |
| works_site_key | Flanders: works site that the remark of the source names. Key of works (154 sections) |  | 1% | 0% |
| last_pavement_works | Flanders: end of the last works on the pavement by AWV that cover at least half of the section, by road code and kilometre: construction, renewal or structural maintenance, not moving, over before 22 December 2026. It is the date of works and does not prove a new surface layer. Only works that cover more than 20 m of a section count, so the 3,124 sections shorter than 20 m are always empty. Empty for 16,066 sections: works before 2010 are not in the source | date | 31% | 0% |
| last_pavement_action | Action of these works, as in works | class | 31% | 0% |
| last_pavement_work_id | Key of these works in the table works |  | 31% | 0% |
| works_after_survey | yes when these works started after the day in survey_date, so that the type of the surface may be out of date | class | 31% | 0% |
| road_by_place | Netherlands: road number of the segment in segment_id. State roads: 002 is the A2 |  | 0% | 78% |
| segment_id | Netherlands: key of the table road_segments: the nearest segment within 15 m of the centre of the area. State roads: only state roads, and only when one road number lies within 15 m. Provinces: only numbered provincial roads, and in Zuid-Holland only the road that the source names. A cycle path or verge gets the segment of its road |  | 0% | 78% |
| side | Utrecht: side of the road in the direction of the kilometres: left, right or middle | class | 0% | 16% |
| width_m | Zuid-Holland: width of the area in metres as given by the source | m | 0% | 3% |
| treatment | State roads of the Netherlands: later treatment of the surface, a class read from the name of the product or the method in treatment_nl. Empty when the source names none or a name that could not be read | class | 0% | 1% |
| treatment_nl | State roads of the Netherlands: name of the treatment in the source, without numbers of contracts |  | 0% | 1% |
| treatment_date | State roads of the Netherlands: date of the treatment. Empty for the placeholders of the source | date | 0% | 1% |
| level | State roads of the Netherlands: level of the area, 0 at ground level, 1 and higher above it. 7,672 of the 9,879 areas on level 1 or higher lie on a structure |  | 0% | 64% |
| same_as_surface | Key of an earlier row that the source gives with the same values under another number: 837 areas of the Dutch state roads (253,562 square metres) and 76 sections of Flanders. Leave these rows out when you add lengths or areas |  | 0% | 0% |
| municipality | Municipality of 2025 in whose outline the point of the record lies (Flanders, GRB of 22 December 2026). Joined in this dataset by place, not a statement of the source. Empty outside Flanders |  | 100% | 0% |
| road_label | One spelling of the road number, the same in every table: search and join roads by this field. Belgium: as on the signs (N80, A13, N12g; ring roads with an index R1-1). Germany: A45, B1, K7(SI). Netherlands: the number alone (2 for the A2, 207 for the N207), because the letter differs between the sources; three numbers of the road register that a provincial road elsewhere has too read state road 708, state road 783 and state road 835 (a part of the N35). Made in this dataset from the field road, and where that is empty from road_by_place. Empty where the source gives no road or something else than a number Zuid-Holland: empty for the numbers 01 to 10, which are waterways of the province |  | 100% | 80% |

## detours

Detour lines of works in Flanders and the Netherlands and the standard detours of the motorways of Flanders. Flanders: a line of a works site belongs to one period of the works, named in work_id. The same line can be there for several periods of a site: 6,470 lines repeat another line of their site, and 1,876 of them also have the same work_id, because a row of works can join several source records. Netherlands: one row per detour of a work in the feed of 22 December 2026 (9,150 lines of 4,062 works); the detours of events are not in the table. Rows: BE 22,860, NL 9,150. Key: detour_id.

| Field | Meaning | Unit | BE | NL |
|---|---|---|---|---|
| detour_id | Key |  | 100% | 100% |
| country | BE, NL or DE |  | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% | 100% |
| kind | Kind of the object | class | 100% | 100% |
| site_key | Works with the same value belong to one site |  | 98% | 100% |
| route | Route in words |  | 2% | 0% |
| road_users | Road users for whom the detour is meant. Empty for 50 Belgian lines without a value in the source. Netherlands: all road users when the feed names no vehicle, or cars and bicycles; motor vehicles when it names cars; goods vehicles when it names lorries and no cars; cyclists when it names bicycles or mopeds only; other vehicles for the rest, for example buses or farm vehicles only. See vehicles | class | 98% | 100% |
| length_m | Length in metres | m | 100% | 100% |
| source_id | Key of CATALOGUE.csv |  | 100% | 100% |
| lon | Longitude, WGS 84 | degree (WGS 84) | 100% | 100% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% | 100% |
| wkt | Line in WGS 84, simplified by up to 8 m for works sites in Flanders, up to 15 m for the standard routes of motorways and up to 5 m in the Netherlands |  | 100% | 100% |
| work_id | Key of the works period for which the line was drawn. Empty for the standard routes and for cancelled works |  | 90% | 100% |
| works_cancelled | yes for 1,708 lines of 302 sites whose works were cancelled: these detours did not take place. no for the other works sites of Flanders. 831 more lines belong to works with the status planned. Empty for the standard routes and the Netherlands | class | 98% | 0% |
| route_code | Standard detours: name of the route in the source, for example A10/18-19 (motorway, exit of departure and of return). The field standard_detour of works names it. Twelve names stand for more than one route |  | 2% | 0% |
| sign_letter | Standard detours: letter on the signs of the route | class | 1% | 0% |
| via | Standard detours: places or roads on the way, in the words of the source |  | 0% | 0% |
| signed | Standard detours: no for 133 routes that have no signs on site according to the source; empty when the source says nothing. Netherlands: yes for 2,178 detours that the feed calls signed; empty when it says nothing | class | 1% | 24% |
| map_address | Standard detours: address of the map of the route at the Flemish traffic centre |  | 2% | 0% |
| remark_nl | Standard detours: remark of the source, in Dutch, for example that the route is not complete or is meant for goods vehicles |  | 1% | 0% |
| vehicles | Netherlands: vehicles named in the feed for the detour. Empty when it names none (6,742 lines) | class | 0% | 26% |
| compliance | Netherlands: mandatory or advisory | class | 0% | 100% |
| line_plausible | Netherlands: no for 188 lines with a straight piece of more than 1.5 km that does not follow a road (less than 80% of 19 points on it lie within 30 m of a road). Do not use their length. Empty for 10 lines whose straight piece lies outside the Netherlands | class | 0% | 100% |
| municipality | Municipality of 2025 in whose outline the point of the record lies (Flanders, GRB of 22 December 2026). Joined in this dataset by place, not a statement of the source. Empty outside Flanders |  | 99% | 0% |

## bridge_closures

Dated closures and restrictions of bridges in Flanders, compiled from the pages of the owners named in the field sources. One row per bridge and closure. The list is compiled/bridge_closures_flanders.csv. Rows: BE 15. Key: closure_id.

| Field | Meaning | Unit | BE |
|---|---|---|---|
| closure_id | Key |  | 100% |
| country | BE, NL or DE |  | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% |
| name | Name in the source language |  | 100% |
| place | Place in words |  | 100% |
| crosses | Road, water or railway under the structure |  | 100% |
| owner | Owner or manager |  | 100% |
| type | closure, restriction, or announced or unknown | class | 100% |
| start | Start of the closure or restriction (date) | date | 80% |
| end | End of the closure. Empty when it is not known. Two ends are those of the works period in the table works, see date_note | date | 80% |
| date_note | Note on the dates |  | 40% |
| dates_complete | yes when start and end are both known to the day from the pages named in sources. no when one is missing or rests on a works record, see date_note | class | 100% |
| reason | Reason given by the owner |  | 93% |
| condition | What the owner says about the condition |  | 27% |
| detour_route | Detour named by the owner |  | 60% |
| bridge_record | bridge_id of the outline in the table bridges; two for a pair of bridges |  | 100% |
| bridge_cluster | cluster_id in clusters/bridges_BE.parquet |  | 100% |
| note | Note on the closure |  | 53% |
| sources | Pages the row was taken from |  | 100% |
| source_id | Key of CATALOGUE.csv |  | 100% |
| lon | Longitude, WGS 84 | degree (WGS 84) | 100% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% |
| next_closure | Closure that the owner has announced, in short. The date, where one is published, stands in start |  | 13% |
| municipality | Municipality of 2025 in whose outline the point of the record lies (Flanders, GRB of 22 December 2026). Joined in this dataset by place, not a statement of the source. Empty outside Flanders |  | 100% |

## pavement_works

Pavement works of AWV in the province of Limburg: 839 executed periods of 354 sites whose Dutch description names works on the pavement. The class is a reading of the type and the description, not a field of the source. A row is a period of works on a road section. The list holds fewer sites than the works of kind pavement in the table works (806 sites in Limburg), which follow the type of AWV alone. The same sites are in works under site_key. The list is compiled/pavement_works_limburg.csv. Rows: BE 839. Key: pavement_work_id.

| Field | Meaning | Unit | BE |
|---|---|---|---|
| pavement_work_id | Key |  | 100% |
| country | BE, NL or DE |  | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% |
| site_key | Works with the same value belong to one site |  | 100% |
| gipod_id | Number in GIPOD. The numbers that AWV gives do not occur among the GIPOD records of this table |  | 96% |
| road | Road number of the source |  | 94% |
| works_class | Class of the works: renewal; local repair; combined with redesign or cycle path works; small block or concrete works, place on road not stated; asphalt works, kind not stated. A renovation of the pavement counts as renewal, and patches of less than 100 square metres in all count as local repair. In a sample of 129 sites, read before the last correction, 120 were in the right class (one reader) | class | 100% |
| source_type | Type in the source language |  | 100% |
| description | Description in the source language, without names of persons and logins |  | 100% |
| start | Start of the period, local time, with a T between date and time | date and time | 98% |
| end | End of the period | date and time | 98% |
| days | Calendar days, the first and the last day included. A single night counts as 2 | day | 98% |
| full_carriageway_closed | yes when the whole carriageway was taken | class | 87% |
| carriageway_occupation | Lanes taken, in the source language | class | 87% |
| other_occupation | Other parts taken (hard shoulder, cycle path, verge), in the source language | class | 15% |
| measures | Traffic measures, in the source language |  | 84% |
| detour_in_measures | yes when the measures name a detour | class | 84% |
| detour_lines | Detour lines of the site in the table detours | number | 100% |
| phase | Phase, in the source language |  | 100% |
| reference_points | Road and reference points of the section |  | 94% |
| section_length_m | Length between the reference points, summed over the source records of the row; it can differ from length_m of the same site in works | m | 100% |
| records | Number of source records behind the row | number | 100% |
| quality_note | What is missing in the row |  | 19% |
| possible_duplicate_of | Key of a row with the same site, section and dates |  | 2% |
| source_id | Key of CATALOGUE.csv |  | 100% |
| lon | Longitude, WGS 84 | degree (WGS 84) | 100% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% |
| work_id | Key of the row in the table works, where direction, kilometres and closure stand |  | 100% |
| municipality | Municipality of 2025 in whose outline the point of the record lies (Flanders, GRB of 22 December 2026). Joined in this dataset by place, not a statement of the source. Empty outside Flanders |  | 100% |
| road_label | One spelling of the road number, the same in every table: search and join roads by this field. Belgium: as on the signs (N80, A13, N12g; ring roads with an index R1-1). Germany: A45, B1, K7(SI). Netherlands: the number alone (2 for the A2, 207 for the N207), because the letter differs between the sources; three numbers of the road register that a provincial road elsewhere has too read state road 708, state road 783 and state road 835 (a part of the N35). Made in this dataset from the field road. Empty where the source gives no road or something else than a number |  | 94% |

## links

Road links with modelled traffic and the number of crashes, for use as a road graph. The geometry is in the source file under the same link_id. Rows: BE 390,889, NL 675,706, DE 3,290,486. Key: link_id.

| Field | Meaning | Unit | BE | NL | DE |
|---|---|---|---|---|---|
| link_id | Key of links |  | 100% | 100% | 100% |
| country | BE, NL or DE |  | 100% | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% | 100% | 100% |
| osm_category | Road class of OpenStreetMap | class | 100% | 100% | 100% |
| speed_limit | Speed limit in km/h, from OpenStreetMap. A few German values are typing errors (3, 4, 21, 32, 39, 55, 69, 140) | km/h | 55% | 99% | 62% |
| length_m | Length in metres | m | 100% | 100% | 100% |
| light_per_day | Modelled light vehicles per day. The values agree with counts of ONE direction, also on roads with two directions on one line: double them for the volume of such a road. See compiled/modelled_traffic_against_counts.csv. The source states no reference year for the volumes; it was published in September 2026 | vehicles per day | 100% | 100% | 100% |
| heavy_per_day | Modelled heavy vehicles per day, one direction as light_per_day. On main roads the values are two to four times the counted volume of heavy vehicles. Do not use them for loads without a calibration | vehicles per day | 100% | 100% | 100% |
| bridge | yes when the link is on a bridge | class | 100% | 100% | 100% |
| tunnel | yes when the link is in a tunnel | class | 100% | 100% | 100% |
| crashes_injury | Crashes with injured or killed persons whose nearest link is this one, sum over the years in crash_years. Crashes of both directions, while the volume of a link is that of one direction: do not divide one by the other | crashes | 100% | 100% | 100% |
| crashes_fatal | Crashes with a killed person whose nearest link is this one, sum over the years in crash_years | crashes | 100% | 100% | 100% |
| crashes_damage_only | Netherlands: crashes with damage only, sum over the years in crash_years. Empty for Belgium and Germany, whose sources hold no such crashes | crashes | 0% | 100% | 0% |
| crashes_pedestrian_or_bicycle | Injury crashes with a pedestrian or a cyclist whose nearest link is this one, sum over the years in crash_years | crashes | 100% | 100% | 100% |
| lon | Longitude, WGS 84 | degree (WGS 84) | 100% | 100% | 100% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% | 100% | 100% |
| crash_years | Number of years that the crash fields of this link add up. Belgium 9 (2017 to 2025), Netherlands 10 (2016 to 2025), Germany 9 (2017 to 2025), but Berlin 8, North Rhine-Westphalia and Thuringia 7, Mecklenburg-Vorpommern 6, all up to 2025. Divide by it before you compare links | year | 100% | 100% | 100% |
| municipality | Municipality of 2025 in whose outline the point of the record lies (Flanders, GRB of 22 December 2026). Joined in this dataset by place, not a statement of the source. Empty outside Flanders |  | 57% | 0% | 0% |

## section_volumes

One row per section of the main roads of Flanders (more than 3 million vehicles per year) with one yearly volume. The sections of Wallonia are in noncommercial/, because the terms of their source differ. Rows: BE 9,164. Key: volume_id.

| Field | Meaning | Unit | BE |
|---|---|---|---|
| volume_id | Key: BE-M, the number of the section in the source and the year |  | 100% |
| country | BE, NL or DE |  | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% |
| section_key | Identifier of the section in the source |  | 100% |
| road | Road number: the first five characters of the code of the source (N0800 is the N80) |  | 100% |
| road_code | Road number of the source in full: number, index, kind of carriageway and direction (N0800001) |  | 100% |
| road_part | main carriageway, or ramp or link road (the last three characters of the code are neither 001 nor 002) | class | 100% |
| directions | both for the main carriageways: the line is drawn once and the value holds the two directions, as the comparison with the loops shows. one for 87 sections where the loops or the counted stretches of the same road show that the value is that of one direction. Empty for ramps and link roads: the source does not state it and it was not tested | class | 91% |
| year | Reference year of the source. The values agree with the counts of 2019 and not with those of 2021, see LIMITS.md | year | 100% |
| length_m | Length of the line in metres | m | 100% |
| vehicles_per_day | Vehicles per year of the source divided by 365, all vehicle classes together | vehicles per day | 100% |
| method | How the value was obtained, as far as the source says it | class | 100% |
| note | Tells where the value is that of one direction |  | 1% |
| lon | Longitude of the middle of the line, WGS 84 | degree (WGS 84) | 100% |
| lat | Latitude of the middle of the line, WGS 84 | degree (WGS 84) | 100% |
| wkt | Line in WGS 84, simplified by up to 2 m |  | 100% |
| source_id | Key of CATALOGUE.csv |  | 100% |
| level_year | Year whose counts the volumes agree with: 2019 (field year gives the reference year of the source). Empty for ramps and link roads, which were not tested | year | 91% |
| municipality | Municipality of 2025 in whose outline the point of the record lies (Flanders, GRB of 22 December 2026). Joined in this dataset by place, not a statement of the source. Empty outside Flanders |  | 100% |
| road_label | One spelling of the road number, the same in every table: search and join roads by this field. Belgium: as on the signs (N80, A13, N12g; ring roads with an index R1-1). Germany: A45, B1, K7(SI). Netherlands: the number alone (2 for the A2, 207 for the N207), because the letter differs between the sources; three numbers of the road register that a provincial road elsewhere has too read state road 708, state road 783 and state road 835 (a part of the N35). Made in this dataset from the field road. Empty where the source gives no road or something else than a number |  | 100% |

## bridge_condition

One row per structure of the Flemish administration in four lists that were given to the Flemish Parliament: the class of the last main inspection in April 2020; the same for West Flanders in 2022; the priority structures of 31 December 2025; and the structures in poor or very poor condition in April 2026. The lists were read from PDF files. They give no coordinates. The scales of the lists differ, so every class stands under the year of its list. Rows: BE 2,825. Key: condition_id.

| Field | Meaning | Unit | BE |
|---|---|---|---|
| condition_id | Key: BE-C and the number of the structure |  | 100% |
| country | BE, NL or DE |  | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3: that of the linked bridge, otherwise that of the municipality, and always inside the province that the list names. Empty for 121 structures whose municipality is not in the other tables, lies in two regions or does not fit the province |  | 99% |
| province | Province in the source |  | 100% |
| municipality | Municipality of 2025 in one spelling: that of the linked bridge, otherwise the name in the list, and after a merger the new municipality. The lists write the names of 2020 in capitals |  | 100% |
| name | Name in the source, in Dutch. 33 names that were read wrongly up to version 1.7.0 are corrected |  | 100% |
| structure_number | Identification number in the source. First digit: 0 motorway (A), 1 ring road (R) or connecting road (B), 2 waterway (W), 9 regional road (N); others are rare. Digits 2 to 4: number of the road or waterway. Third group: running number along it, not a kilometre |  | 94% |
| old_number | Older number of the structure |  | 50% |
| road_above | Number of the road on the structure (A, B, N, R: numbered road; G: municipal road; W: waterway; S: railway; other letters as in the source) |  | 94% |
| road_below | Number of the road, waterway or railway under the structure |  | 93% |
| manager | Manager. Several names: each manages a part |  | 100% |
| condition_class_2020 | Class of the last main inspection in the list of 9 April 2020: 1 good, 2 acceptable, 3 moderate, 4 very poor. Where two managers have a class, the worse one. Empty when the list gives no class | class | 90% |
| previous_inspection | Date of the main inspection before the last one, in the list of 2020 | date | 89% |
| latest_inspection | Date of the last main inspection in the list of 2020 | date | 92% |
| condition_class_2026 | 4 poor or 5 very poor on 28 April 2026. The list of 2026 names only these two classes, on a scale of five that differs from that of 2020. Empty: the structure is not on that list | class | 8% |
| works_2026 | Works planned in the list of 2026, translated. A question mark is that of the source, also where it stands alone | class | 8% |
| works_2026_timing | Year of the works in the list of 2026 |  | 7% |
| cluster_id | Bridge in clusters/bridges_BE.parquet, only where exactly one bridge fits |  | 20% |
| link | How the bridge was found: number of the structure (66); both road numbers and the municipality (164, right for 9 of 9 structures that could be tested); road number, municipality and street (331, weaker: the same bridge for 57 of 59 that could be tested); roads and street of the description of 2026 (12, the same bridge for 33 of 33 that could be tested). Leave the third kind out where a wrong link would do harm | class | 20% |
| lon | Longitude of the centre of the linked bridge, WGS 84. The lists give no coordinates | degree (WGS 84) | 20% |
| lat | Latitude of the centre of the linked bridge, WGS 84 | degree (WGS 84) | 20% |
| source_id | Key of CATALOGUE.csv |  | 100% |
| source_key | Number of the structure in the source (vnr) |  | 100% |
| restriction_2026 | Restriction or measure in the list of April 2026, translated. The list gives it for a few structures only; empty does not mean that there is no restriction |  | 0% |
| remark_2026 | Remark on the works in the list of April 2026, translated. For nine structures it says that works or a renovation were done, so the class can be that before the works |  | 5% |
| description_2026 | Description of the structure in the list of April 2026, in Dutch. It names the road on the bridge and the roads, waterways or railways below |  | 8% |
| action_2025 | Action in the list of priority structures of 31 December 2025: to be replaced, to be repaired, or to be decided. 39 structures are on that list | class | 1% |
| target_date_2025 | Target date of that action. Many of the dates had passed when the list was made | date | 1% |
| on_list_since_2025 | Date since which the structure is on the list of priority structures | date | 1% |
| cost_2025_eur | Estimated cost of the action in euro without VAT, only where the list gives a plain amount (17 structures) | EUR | 1% |
| restriction_2025 | Restriction that the text of the list of 31 December 2025 describes, read one by one and translated (10 structures). The text can be older than the list |  | 0% |
| condition_class_2022 | Class of the last main inspection in the list of West Flanders of 2022: 1 good, 2 acceptable, 3 moderate, 4 poor, 5 very poor. This scale has five classes, that of 2020 has four | class | 24% |
| inspection_2022 | Date of the last main inspection in the list of 2022 | date | 25% |
| next_inspection_2022 | Date of the next main inspection in the list of 2022, as planned then | date | 25% |
| priority_2020 | Priority in the list of April 2020: first or second, to be replaced or to be repaired (43 structures) | class | 2% |
| place | Name of the municipality in the list, where it is another one than in municipality: municipalities that merged in 2019 or 2025, and bridges near a border |  | 7% |

## street_counts

One row per sensor of Telraam with hours counted between 14 April and 5 September 2026, from 7:00 to 19:00 local time, both directions together. The places are chosen by volunteers, so they are no sample of the roads. The hours were read on every eighth day: 19 days, 14 of them working days, 3 Saturdays and 2 Sundays; 8 of the 19 days lie in July and August. The count of one day in October 2026 is in the table counts. Rows: BE 1,598, NL 214, DE 288. Key: site_id.

| Field | Meaning | Unit | BE | NL | DE |
|---|---|---|---|---|---|
| site_id | Key. The same number as in count_sites: country, T and the number of the sensor's road segment at Telraam |  | 100% | 100% | 100% |
| country | BE, NL or DE |  | 100% | 100% | 100% |
| nuts3 | NUTS 3 region of 2024 by the coordinates |  | 100% | 100% | 100% |
| segment_id | Road segment of road_segments. Flanders: joined with the Wegenregister, at most 10 m. Netherlands and Brussels: the nearest line for motor vehicles within 15 m. Empty for Germany, for Wallonia and where no road for motor vehicles is near. speed_limit is empty where the segment has no known limit |  | 76% | 98% | 0% |
| segment_distance_m | Distance between the place and the line of the segment, in metres | m | 76% | 98% | 0% |
| speed_limit | Field max_speed of the segment, in km/h: the state of the register and not of the days of the counts. Where the segment has two limits this is the higher one (22% of the places in Belgium with a plausible V85 and a limit). Join max_speed_lowest and max_speed_highest of road_segments and leave these places out of a comparison of the V85 with the limit | km/h | 67% | 97% | 0% |
| days_counted | Days with at least one road user seen. A place needs 10 of the 19 days | day | 100% | 100% | 100% |
| weekend_days_counted | Saturdays and Sundays among them. A place needs 2 | day | 100% | 100% | 100% |
| car_workday | Cars in the 12 hours from 7:00 to 19:00 on a working day, both directions. Sum of the mean of each hour. The source counts a van as a car or as a heavy vehicle, by its size in the image | vehicles in 12 hours | 100% | 100% | 100% |
| car_weekend_day | Cars in the 12 hours from 7:00 to 19:00 on a day of the weekend, both directions. Sum of the mean of each hour | vehicles in 12 hours | 100% | 100% | 100% |
| car_mean_day | Cars in the 12 hours from 7:00 to 19:00 on the mean day: five working days and two days of the weekend, both directions. Sum of the mean of each hour | vehicles in 12 hours | 100% | 100% | 100% |
| heavy_workday | Heavy vehicles: lorries, buses, tractors and a part of the vans, by their size in the image in the 12 hours from 7:00 to 19:00 on a working day, both directions. Sum of the mean of each hour | vehicles in 12 hours | 100% | 100% | 100% |
| heavy_weekend_day | Heavy vehicles: lorries, buses, tractors and a part of the vans, by their size in the image in the 12 hours from 7:00 to 19:00 on a day of the weekend, both directions. Sum of the mean of each hour | vehicles in 12 hours | 100% | 100% | 100% |
| heavy_mean_day | Heavy vehicles: lorries, buses, tractors and a part of the vans, by their size in the image in the 12 hours from 7:00 to 19:00 on the mean day: five working days and two days of the weekend, both directions. Sum of the mean of each hour | vehicles in 12 hours | 100% | 100% | 100% |
| bicycle_workday | Two-wheelers: bicycles, and motorcycles as well, by the description of the source in the 12 hours from 7:00 to 19:00 on a working day, both directions. Sum of the mean of each hour | two-wheelers in 12 hours | 100% | 100% | 100% |
| bicycle_weekend_day | Two-wheelers: bicycles, and motorcycles as well, by the description of the source in the 12 hours from 7:00 to 19:00 on a day of the weekend, both directions. Sum of the mean of each hour | two-wheelers in 12 hours | 100% | 100% | 100% |
| bicycle_mean_day | Two-wheelers: bicycles, and motorcycles as well, by the description of the source in the 12 hours from 7:00 to 19:00 on the mean day: five working days and two days of the weekend, both directions. Sum of the mean of each hour | two-wheelers in 12 hours | 100% | 100% | 100% |
| pedestrian_workday | Pedestrians in the 12 hours from 7:00 to 19:00 on a working day, both directions. Sum of the mean of each hour | pedestrians in 12 hours | 100% | 100% | 100% |
| pedestrian_weekend_day | Pedestrians in the 12 hours from 7:00 to 19:00 on a day of the weekend, both directions. Sum of the mean of each hour | pedestrians in 12 hours | 100% | 100% | 100% |
| pedestrian_mean_day | Pedestrians in the 12 hours from 7:00 to 19:00 on the mean day: five working days and two days of the weekend, both directions. Sum of the mean of each hour | pedestrians in 12 hours | 100% | 100% | 100% |
| car_workday_sd | Standard deviation of the cars per working day, over the working days with all 12 hours | vehicles in 12 hours | 100% | 100% | 100% |
| v85_car | Speed that 85% of the cars do not exceed, in km/h: median over the hours of the V85 that the source gives for each hour, both directions. Only hours with 20 cars or more. Empty with fewer than 24 such hours. The source estimates the speed from the time in which a car of usual length passes the sensor and states an error of 10% as possible | km/h | 93% | 93% | 92% |
| v85_car_p10 | Tenth percentile of the hourly V85 | km/h | 93% | 93% | 92% |
| v85_car_p90 | Ninetieth percentile of the hourly V85 | km/h | 93% | 93% | 92% |
| v85_hours | Hours with 20 cars or more and a V85 | hour | 100% | 100% | 100% |
| value_plausible | yes or doubtful, for the volumes. Doubtful: the standard deviation of the cars per working day is more than three quarters of their mean, or more heavy vehicles than cars are counted | class | 100% | 100% | 100% |
| speed_plausible | yes or doubtful, for the measured V85. The field of the same name in road_segments is about the speed limit. Doubtful: the ninetieth percentile of the hourly V85 is more than 2.5 times the tenth, the V85 is below 15 km/h, or it is more than 40 km/h above the limit. A mark is no proof of an error | class | 93% | 93% | 92% |
| source_id | Key of CATALOGUE.csv |  | 100% | 100% | 100% |
| lon | Longitude in degrees (WGS 84), the middle of the segment at Telraam | degree (WGS 84) | 100% | 100% | 100% |
| lat | Latitude in degrees (WGS 84) | degree (WGS 84) | 100% | 100% | 100% |
| municipality | Municipality in which the place lies, joined with the outlines of the GRB (Flanders). A join of this dataset, not a statement of the source |  | 76% | 0% | 0% |

## traffic_per_year

One row per counting place and year, made from count_sites and counts: vehicles per day and heavy vehicles per day with their definition, the directions, the method and what to look at before use. Nothing is estimated: a value is a value of the source or the mean of its months. Telraam is not in this table, because it is one day. Interchanges, ramps and other parts are included, see road_part. Rows: BE 39,204, NL 128,223, DE 43,490. Key: site_id, year.

| Field | Meaning | Unit | BE | NL | DE |
|---|---|---|---|---|---|
| site_id | Key together with year. The counting place in count_sites |  | 100% | 100% | 100% |
| country | BE, NL or DE |  | 100% | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% | 100% | 100% |
| year | Year. The values of the Verkeerscentrum for 2026 end in November | year | 100% | 100% | 100% |
| road | Road number, from count_sites |  | 83% | 99% | 100% |
| road_part | The part of the road that is counted, see count_sites. For the traffic on a road keep the rows where it is empty or main carriageway | class | 83% | 92% | 0% |
| vehicles_per_day | Motor vehicles per day in the directions that the field directions names. Mean of all days where the source gives it. Verkeerscentrum: mean of the months, weighted by their days, over the months marked yes; where no month is marked yes, over all months, and the row is doubtful | vehicles per day | 100% | 100% | 100% |
| heavy_per_day | Heavy vehicles per day, made in the same way. The definition is in heavy_definition: do not compare rows with different definitions | vehicles per day | 83% | 95% | 98% |
| heavy_definition | What the source counts as heavy | class | 83% | 95% | 98% |
| directions | one, both, or part of one direction | class | 100% | 100% | 100% |
| basis | Days of the mean in vehicles_per_day: all days, or days counted (posts of awv_telposten) | class | 100% | 100% | 100% |
| heavy_basis | Days of the mean in heavy_per_day. working days for Overijssel and for Zeeland 2020 to 2022: divide by vehicles_per_working_day for a share | class | 83% | 95% | 98% |
| vehicles_per_working_day | Motor vehicles per working day, for Overijssel and Utrecht. BASt, INWEVA and the loops of AWV give this mean too; it is not taken over | vehicles per working day | 0% | 1% | 0% |
| months_used | Verkeerscentrum: number of months in the mean. A year with 6 months lies within 5% of the mean of 12 months in 95% of the cases, a year with one month within 17% | month | 83% | 0% | 0% |
| heavy_months_used | The same for the heavy vehicles | month | 83% | 0% | 0% |
| days_counted | Number of days counted, where the source gives it | day | 17% | 0% | 74% |
| method | How the volume was obtained, see counts | class | 100% | 100% | 100% |
| heavy_method | How the volume of heavy vehicles was obtained, see counts | class | 83% | 95% | 98% |
| value_plausible | yes, doubtful, no, or empty when not tested: rules in counts. A year made from months is also doubtful when it lies below a tenth of the median year of the place, for places with four years or more, and when months out of balance with the stretch beside it were left out and fewer than nine others remain | class | 100% | 96% | 75% |
| heavy_plausible | The same for the heavy vehicles | class | 83% | 95% | 73% |
| vehicles_per_day_both | Motor vehicles per day in both directions: the value itself where the source counts both; the sum of the two places where the other direction has a value of the same year and the same number of months, neither is doubtful, and they differ by no more than a factor of 1.7. Never the double of one direction | vehicles per day | 40% | 26% | 100% |
| heavy_per_day_both | Heavy vehicles per day in both directions, made in the same way | vehicles per day | 25% | 21% | 98% |
| attention | What to look at before the value is used, separated by semicolons: below a tenth of the usual volume of the place (a year made from months, against the median of the place: the section was closed or not measured); months out of balance with the stretch beside it (Verkeerscentrum: these months are left out of the mean, or the whole year consists of them); fewer than nine months; one or two weeks of counting; heavy vehicles of working days only; part of the lanes; further part of a section that has a row already (census of North Rhine-Westphalia); the two directions differ by more than a factor of 1.7; more than twice above or below the years before and after, which agree within 20%: it can be a year of works; more than 60% heavy vehicles, for places with more than 500 vehicles | class | 2% | 2% | 7% |
| series | INWEVA: the group of years that can be compared. The source changed its network or its method in 2016, 2020 and 2024 | class | 0% | 92% | 0% |
| same_counter_as | Another place with the same measurements, see count_sites. Do not add the two |  | 0% | 0% | 9% |
| in_latest_network | INWEVA: yes when the section is in the network of 2025. Sections with no lie on or beside newer ones | class | 0% | 92% | 0% |
| lon | Longitude, WGS 84 | degree (WGS 84) | 100% | 100% | 100% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% | 100% | 100% |
| source_id | Key of CATALOGUE.csv |  | 100% | 100% | 100% |
| municipality | Municipality of 2025 in whose outline the point of the record lies (Flanders, GRB of 22 December 2026). Joined in this dataset by place, not a statement of the source. Empty outside Flanders |  | 99% | 0% | 0% |
| jump_ratio | The volume divided by what the years beside it lead to expect: the geometric mean of the ratios to the year before and the year after, without the change that all places of the source share in that year. 1.00 is as expected. The years beside it are the nearest ones that the place has; the first and the last year have only one (jump_years). Empty for places with fewer than five years, for volumes of 100 vehicles per day or less, and for volumes marked doubtful or no | number | 97% | 90% | 74% |
| jump_check | Whether the volume differs from the years beside it, after the change that all places of the source share in that year is taken out. one method: at least 25% above both years, or at least 20% below both (a factor of 1.25). two methods: an isolation forest flags it too, so this is the strongest mark of doubt and not a double confirmation of the volume. The first and the last volume of a place are compared with one year only (jump_years), where a lasting change of the level cannot be told from an error. A jump can be an error of the source, and it can be real: works, a new road, or an opening during the year. Test of the methods: METHODS.md | class | 97% | 90% | 74% |
| jump_years | Number of years with which the volume is compared in jump_ratio and jump_check: 2, or 1 for the first and the last volume of the place | number | 97% | 90% | 74% |
| jump_nearby | For a jump: yes when one of the three nearest other counting places of the same source, road and directions, at most 5 km away, has a change of the same sign and at least half the size in the same years. The opposite direction, a second name of the same counter and places within 50 m are not used. The change can then be real, or one error that the source passes to several sections: 621 of the 903 rows with yes are volumes of INWEVA that were not observed (field method). no: such a place has these years and not this change. Empty: no jump, or no such place | class | 1% | 2% | 0% |
| opposite_site_id | The counting place of the other direction, from count_sites |  | 42% | 20% | 0% |
| road_label | One spelling of the road number, the same in every table: search and join roads by this field. Belgium: as on the signs (N80, A13, N12g; ring roads with an index R1-1). Germany: A45, B1, K7(SI). Netherlands: the number alone (2 for the A2, 207 for the N207), because the letter differs between the sources; three numbers of the road register that a provincial road elsewhere has too read state road 708, state road 783 and state road 835 (a part of the N35). Made in this dataset from the field road. Empty where the source gives no road or something else than a number |  | 83% | 99% | 100% |

## traffic_loads

Permanent counters of BASt, one row per counter and year: lanes, directions, heavy traffic by class of vehicle, axle passages and the design hour. Fields of the open file of BASt that counts does not hold. Rows: DE 32,908. Key: site_id, year.

| Field | Meaning | Unit | DE |
|---|---|---|---|
| site_id | Key together with year. The counting place in count_sites |  | 100% |
| country | BE, NL or DE |  | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% |
| year | Year | year | 100% |
| road | Road number of the last year of the counter, from count_sites |  | 100% |
| counter_type | Type of the counter in the source (Erfassungsart). 8+1 and 5+1: number of classes of vehicles it can tell apart. 2: it tells only cars from vehicles like lorries, so its heavy vehicles include cars with a trailer. 1: all vehicles only. The files read do not explain 6+1 (45 rows) and 3+0 (17 rows) | class | 100% |
| direction_1 | Far destination of direction 1 in the source |  | 100% |
| direction_2 | Far destination of direction 2 |  | 100% |
| lanes | Lanes, both directions together | number | 100% |
| lanes_1 | Lanes in direction 1 | number | 100% |
| lanes_2 | Lanes in direction 2 | number | 100% |
| vehicles_per_day_1 | Motor vehicles per day in direction 1, all days | vehicles per day | 100% |
| vehicles_per_day_2 | Motor vehicles per day in direction 2, all days | vehicles per day | 100% |
| heavy_per_day_1 | Heavy vehicles (over 3.5 t) per day in direction 1. Counter type 2: with cars with a trailer. Empty for counter type 1 | vehicles per day | 97% |
| heavy_per_day_2 | The same for direction 2 | vehicles per day | 97% |
| buses_per_day | Buses per day, both directions. Buses, lorries without trailer and lorry combinations add up to the heavy vehicles | vehicles per day | 92% |
| lorries_without_trailer_per_day | Lorries without a trailer per day, both directions | vehicles per day | 92% |
| lorries_with_trailer_per_day | Lorries with a trailer per day, both directions: lorry combinations less articulated lorries | vehicles per day | 87% |
| articulated_lorries_per_day | Articulated lorries (Sattelzug) per day, both directions | vehicles per day | 87% |
| lorry_combinations_per_day | Lorries with a trailer and articulated lorries together per day, both directions (Lzg of the source) | vehicles per day | 92% |
| two_wheelers_percent | Share of motorised two-wheelers in the motor vehicles, in percent | % | 87% |
| axle_passages_per_day_1 | Axle passages of the heavy vehicles per day in direction 1, calculated by BASt from the classes of vehicles (AP EDS-1 2022) | axle passages per day | 92% |
| axle_passages_per_day_2 | The same for direction 2 | axle passages per day | 92% |
| equivalent_axles_per_year_1 | Equivalent standard axle passages in the year in direction 1, over all lanes (B of the German pavement design), calculated by BASt after AP EDS-1 2022 for one year of use, with the factors for lane width and gradient set to 1. Not a measured load | axle passages per year | 92% |
| equivalent_axles_per_year_2 | The same for direction 2 | axle passages per year | 92% |
| hour_50_volume_1 | Volume of the 50th highest hour of the year in direction 1, from 2014 | vehicles per hour | 57% |
| hour_50_volume_2 | The same for direction 2 | vehicles per hour | 57% |
| hour_30_volume | Volume of the 30th highest hour of the year, both directions together, 2003 to 2013 | vehicles per hour | 43% |
| source_id | Key of CATALOGUE.csv |  | 100% |
| road_label | One spelling of the road number, the same in every table: search and join roads by this field. Belgium: as on the signs (N80, A13, N12g; ring roads with an index R1-1). Germany: A45, B1, K7(SI). Netherlands: the number alone (2 for the A2, 207 for the N207), because the letter differs between the sources; three numbers of the road register that a provincial road elsewhere has too read state road 708, state road 783 and state road 835 (a part of the N35). Made in this dataset from the field road. Empty where the source gives no road or something else than a number |  | 100% |

## crash_segments

The road segment and the junction of each crash that can be placed on the network. A join by the number of the source or in space, with the rule of each row. Take certain = yes when the segment itself matters, and only for crashes away from junctions: it is not a random part of the crashes (see certain). Count the crashes at junctions per junction_id. Do not join the Netherlands by the segment number of the police file alone: that number still exists for 46% of the numbered crashes of 2016 and for 94% of those of 2025, which gives a rise that did not happen. Crashes without a row have no place of their own, or no segment within 10 m. Rows: BE 247,727, NL 944,152. Key: crash_id.

| Field | Meaning | Unit | BE | NL |
|---|---|---|---|---|
| crash_id | Key of the table crashes |  | 100% | 100% |
| country | BE, NL or DE |  | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% | 100% |
| segment_id | Segment of the table road_segments. Empty for a crash that the Dutch source places on a junction |  | 100% | 72% |
| distance_m | Distance from the crash to the line of the segment in metres. Empty beyond 40 m | m | 100% | 71% |
| rule | How the segment was found. number: the segment number of the source, whose line passes within 25 m. old number: the number is gone and one present segment covers the old line, with the same road number or street. one line: nearest segment within 10 m, and the next one at least 10 m farther. one road: other segments lie as near, all of the same road or street; the nearest is given. several roads: segments of other roads lie as near; the nearest is given. old number, split: the old segment is now several; the one nearest to its middle is given. number, far: the line of the number is more than 25 m away. junction: the source places the crash on a junction | class | 100% | 100% |
| certain | yes for the rules number, old number and one line, no for the others. It speaks of the coordinates as the source gives them, not of their accuracy. In Flanders it is yes for 69.7% of the crashes away from a junction and for 5.5% of those at a junction; in the Netherlands never for a crash on a junction. A rate that uses only these rows leaves out the junctions | class | 100% | 100% |
| junction_id | Node of the road network at which the crash is placed, as in node_from and node_to of road_segments. Netherlands: the junction of the source; 97% are a node of a present segment. Belgium: for a crash recorded at a junction, the nearest node with three or more arms within 10 m (Flanders and Brussels) |  | 30% | 28% |
| junction_distance_m | Belgium: distance to this node in metres | m | 30% | 0% |
| junction_arms | Number of branches of the node. Netherlands: as given by the source, cycle paths included. Belgium: segments for motor vehicles that meet there. One intersection of roads with separate carriageways has several nodes, so the number can be lower than that of the intersection | number | 30% | 28% |
| junction_group | Netherlands: number that the source gives to the nodes of one intersection together (code K), or the node itself where it stands alone. 125,261 nodes with crashes are 92,317 intersections; half of the groups with several nodes are smaller than 17 m, 99% smaller than 84 m. Belgium: nodes joined by a line of at most 20 m or by a line of a roundabout, made in this dataset. The key of road_junctions in both countries |  | 30% | 28% |

## count_site_segments

The road segments of each counting place. A section of INWEVA and a section of the Verkeerscentrum have one row for each of their segments, so do not add volumes over the rows. A segment can also have several places (two directions, the same loop from two files, or two sections in a row): 586 of the 3,109 segments in Belgium, and up to 21 places in the Netherlands. Before volumes are joined to crashes, reduce to one row per segment_id and year: leave out the place that has same_counter_as, keep value_plausible = yes and one kind of directions, then take the mean, or vehicles_per_day_both. Places without a row: interchanges and ramps of the Verkeerscentrum, 163 of its 1,064 places on main carriageways, most Telraam places of Wallonia, and places with no segment of their road within 25 m. Rows: BE 3,906, NL 21,671. Key: site_id, segment_id.

| Field | Meaning | Unit | BE | NL |
|---|---|---|---|---|
| site_id | Key of the table count_sites |  | 100% | 100% |
| country | BE, NL or DE |  | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% | 100% |
| segment_id | Segment of the table road_segments |  | 100% | 100% |
| distance_m | Distance from the place to the line of the segment in metres. Empty for the rule drawn shape and beyond 40 m | m | 70% | 70% |
| rule | How the segment was found. section list: the source of INWEVA 2025 lists the segments of the section. drawn shape: the band that the Verkeerscentrum draws beside a carriageway runs along this segment. one line, one road, several roads: as in crash_segments, within 25 m and only among segments with the road number of the place | class | 100% | 100% |
| certain | yes for section list, drawn shape and one line. Tested on 7,244 sections of INWEVA whose segments are known: one line is right in 98.6%, on main carriageways in 99.4% | class | 100% | 100% |

## road_stretches

State roads of the Netherlands: number of lanes, speed limit by day and by night, and surface, each on stretches that begin and end where the value changes. From the Weggegevens of Rijkswaterstaat, state of 24 December 2026. road_segments holds one value per segment; here 22% of the stretches with a limit or lanes have another value than their segment, among stretches of 50 m or more 17%. Stretches of one road, side and kilometre can lie on different carriageways: read carriageway_kind. Rows: NL 28,442. Key: stretch_id.

| Field | Meaning | Unit | NL |
|---|---|---|---|
| stretch_id | Key: NL, the layer and the number in the source |  | 100% |
| country | BE, NL or DE |  | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% |
| kind | What the row describes: lanes; speed limit, day; speed limit, night; surface | class | 100% |
| road | Road number, written as in road_features and structures |  | 100% |
| from_km | Start on the kilometre scale of the road | km | 100% |
| to_km | End on the kilometre scale of the road | km | 100% |
| side | Side of the road in the direction of the kilometre posts | class | 100% |
| carriageway_kind | Kind of the carriageway of the segment in segment_id, as in road_segments | class | 100% |
| lanes_start | Number of lanes at the start | number | 34% |
| lanes_end | Number of lanes at the end. It differs from lanes_start where a lane begins or ends | number | 34% |
| max_speed | Speed limit in km/h | km/h | 45% |
| from_hour | First hour of the limit. Empty when the limit holds all day | hour of the day | 10% |
| to_hour | Hour at which the limit ends | hour of the day | 10% |
| surface | Kind of the surface, in the words of pavement_surface | class | 21% |
| length_m | Length of the line in metres | m | 100% |
| segment_id | Segment of the table road_segments under the middle of the stretch. A stretch can run over several segments |  | 100% |
| source_id | Key of CATALOGUE.csv |  | 100% |
| lon | Longitude, WGS 84 | degree (WGS 84) | 100% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% |
| wkt | Line of the stretch, WGS 84 |  | 100% |
| road_label | One spelling of the road number, the same in every table: search and join roads by this field. Belgium: as on the signs (N80, A13, N12g; ring roads with an index R1-1). Germany: A45, B1, K7(SI). Netherlands: the number alone (2 for the A2, 207 for the N207), because the letter differs between the sources; three numbers of the road register that a provincial road elsewhere has too read state road 708, state road 783 and state road 835 (a part of the N35). Made in this dataset from the field road. Empty where the source gives no road or something else than a number |  | 100% |

## traffic_signs

Traffic signs of the Netherlands in seven groups: priority, speed, crossing, warning, cycle path, built-up area and roundabout. From the file of all signs of NDW, state of December 2026. Signs with a limit of mass or size are in limit_signs. 97% of the signs are not validated, and 74% were last seen in 2022. The text on plates under a sign is left out, because it can hold telephone numbers. Rows: NL 1,002,674. Key: sign_id.

| Field | Meaning | Unit | NL |
|---|---|---|---|
| sign_id | Key: NL and the first 13 characters of the id of the source |  | 100% |
| country | BE, NL or DE |  | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% |
| sign_group | Group of the sign | class | 100% |
| sign_code | Code of the sign in the Dutch traffic law (RVV 1990, annex 1) | class | 100% |
| sign | Meaning of the code | class | 100% |
| speed | Speed on the sign in km/h (codes A1 to A5) | km/h | 23% |
| zone | start or end of a zone. Two codes of the source, ZH and ZO, are given as they are, because the source files do not explain them | class | 18% |
| distance_ahead_m | Distance on a plate under the sign, for a sign that announces something farther on | m | 2% |
| times | Hours on a plate under the sign |  | 0% |
| exemption | yes when a plate names an exemption | class | 0% |
| above_road | yes when the sign hangs above the road, no when it stands beside it | class | 100% |
| segment_id | Segment of the table road_segments, by the segment number that the source gives (94%). Empty when the source gives none or when the number is no longer in the register. In a sample of 18,861 signs 22 stand more than 100 m from their segment |  | 94% |
| position_on_segment | Place along the segment, from 0 at the start of the line to 1 at the end | share, 0 to 1 | 94% |
| travel_direction | Direction of travel for which the sign stands, against the line of the segment | class | 84% |
| direction_deg | Direction of travel for which the sign stands, in degrees from north, clockwise. Tested on 11,045 signs: it agrees with travel_direction in 98% | degree from north | 100% |
| municipality | Municipality of the source, in the spelling of road_segments (changed for 4,778 signs) |  | 100% |
| manager | Manager of the segment, from road_segments |  | 94% |
| first_seen | Date on which the source first saw the sign | date | 100% |
| last_seen | Date on which the source last saw the sign | date | 100% |
| removed | Date of removal, given for 974 signs that the file still holds as placed | date | 0% |
| validated | yes when the source marks the sign as validated | class | 100% |
| source_id | Key of CATALOGUE.csv |  | 100% |
| lon | Longitude, WGS 84 | degree (WGS 84) | 100% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% |

## road_segments

One row per road segment with its speed limit, width, lanes and restrictions. Netherlands: all segments of the national road database with the characteristics of the WKD. Flanders: the speed regimes that AWV derives every day, with street, manager, type and nodes from the Wegenregister, and the roads without a speed limit. Wallonia: the regional roads, without a speed limit. Brussels: the segments of Brussels Mobility. Rows: BE 645,288, NL 1,676,590. Key: segment_id.

| Field | Meaning | Unit | BE | NL |
|---|---|---|---|---|
| segment_id | Key of the table road_segments. NL- and the number of the segment in the national road database (WVK_ID); BE-F and the number of the segment in the Wegenregister; BE-W for Wallonia; BE-B for Brussels |  | 100% | 100% |
| country | BE, NL or DE |  | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% | 100% |
| municipality | Municipality. Netherlands: as in the source. Flanders: the municipality of 2025 in whose outline the middle of the segment lies (GRB), joined in this dataset. Empty for Wallonia and Brussels |  | 95% | 100% |
| road | Road number of the source. Netherlands: state roads have a number of three digits (002 is A2). 30,615 Flemish segments carry the two codes of the two directions of one road (001 and 002), of which one is given: use road_label there. The source of Brussels names R0 and E411 on 92 segments in another field, which is not taken |  | 11% | 4% |
| street | Name of the street or of the road. Flanders: from the Wegenregister, the name that holds on most of the length; both names with a semicolon between them where the two sides have different ones (2,280 segments). Empty for Brussels and where the register gives no name, as on 47,274 of the 49,711 private roads of Flanders |  | 74% | 100% |
| road_class | Class of the road. Netherlands: from the WKD, with 325,773 cycle paths, moped paths and footpaths, which a length of roads should leave out; Flanders: only motorways, without their ramps and link roads, and residential yards. Use road_type and functional_class for the other roads of Flanders | class | 2% | 94% |
| manager_type | Kind of the manager. Flanders: region (Agentschap Wegen en Verkeer), province, municipality, private, state, other (among them waterway managers, ports and defence), from the code of the manager in the Wegenregister | class | 99% | 100% |
| manager | Manager of the road. Flanders: from the Wegenregister; the one with most of the length, and one of the two where the sides have different managers |  | 96% | 100% |
| max_speed | Speed limit in km/h. For a segment with several limits, the limit of the longest part; where two limits hold for the same length (the source gives them by direction of travel), the higher one (about 42,500 segments of Flanders). See max_speed_lowest and max_speed_highest. Flanders: empty for 81,068 roads for which AWV gives no limit; 1,739 roads have the limit of their older number, see speed_basis and replaced_by. Netherlands: empty for 381,030 segments, mostly cycle paths and footpaths, where the source says that a limit does not apply | km/h | 83% | 77% |
| max_speed_lowest | Lowest limit on the segment. In Belgium 75 segments have 3 to 8 km/h, the walking pace of yards, entrances and shared areas as the source gives it | km/h | 83% | 77% |
| max_speed_highest | Highest limit on the segment. Netherlands: day limits only; the night limit in max_speed_night can be higher | km/h | 83% | 77% |
| max_speed_night | Netherlands: limit from 19 to 6 h where it differs, on most of the length that has the limit max_speed | km/h | 0% | 0% |
| speed_basis | Netherlands: reliability that the source gives for the limit (100% or 50%). Flanders: the traffic sign from which AWV derives the limit, or limit of the older number of the road where the register gave the road a new number after AWV made its layer | class | 83% | 77% |
| built_up_area | yes when the segment lies in a built-up area. Netherlands: yes from half of its length, partly below that. Flanders: partly when the source gives a built-up area for a part of the segment or for one direction only | class | 82% | 100% |
| lanes | Number of lanes, both directions of the segment together. Flanders: main roads only, from the Wegenregister, the number that holds on most of the length; 1 often means a carriageway without marked lanes and not one lane of traffic, see LIMITS.md. Netherlands: where a segment has several values, that of the longest single part | number | 16% | 14% |
| width_m | Width in metres. Flanders: main roads only, whole metres from the Wegenregister, the width that holds on most of the length. Netherlands: where a segment has several values, that of the longest single part | m | 12% | 69% |
| width_quality | Reliability of the width as given by the source: very reliable, reliable or less reliable. The file of the source does not say what the three words mean in metres | class | 0% | 69% |
| narrowest_width_m | Width at a narrowing with a traffic sign | m | 0% | 0% |
| median_width_m | Width of the median or traffic island beside the segment. Where a segment has several values, that of the longest single part | m | 0% | 1% |
| guard_rail | Place of a guard rail on the segment: outer verge, median, or both | class | 0% | 1% |
| limit_total_mass_t | Lowest limit of the total mass on a sign of the segment (C21), in tonnes | t | 0% | 0% |
| limit_axle_load_t | Lowest limit of the axle load (C20), in tonnes | t | 0% | 0% |
| limit_height_m | Lowest limit of the height (C19), in metres | m | 0% | 0% |
| limit_length_m | Lowest limit of the length (C17), in metres | m | 0% | 0% |
| separate_carriageways | yes when the road has separate carriageways, no when it is one carriageway. Flanders: from the class of the segment in the Wegenregister. Empty for ramps, roundabouts, service roads and segments that have ended in the register | class | 91% | 0% |
| length_m | Length of the segment in metres. Flanders: the parts of the layer of AWV after one preceding segment, added; the length of the line in the register where the two differ by more than 1 m (4,462 segments) and for the segments with source_id wegenregister. Wallonia: length of the line; a row is a whole road in one direction there, up to 174 km long | m | 100% | 100% |
| source_type | Type in the source: carriageway code of the national road database, speed zones of AWV, subtype of Wallonia, typology of Brussels |  | 61% | 100% |
| source_id | Key of CATALOGUE.csv |  | 100% | 100% |
| lon | Longitude of the middle of the segment or of its longest part, WGS 84. Wallonia: the middle of a whole road, so a search by place can miss it | degree (WGS 84) | 100% | 100% |
| lat | Latitude of the middle of the segment or of its longest part, WGS 84 | degree (WGS 84) | 100% | 100% |
| speed_plausible | no when the limit cannot be right for the road. Flanders: 90 km/h or more on a local access road of the Wegenregister without a road number, or in a built-up area, or 100 km/h or more on a parallel road, service or frontage road, entrance of a parking place, single carriageway, slip road at grade or roundabout (1,745 segments; the limit of a motorway runs into some streets, 322 of them in Hoeilaart). Netherlands: 90 km/h or more on a street, yard, path or unpaved road (8). Empty: no limit, or no class to test it with. The field of the same name in street_counts is about the measured V85 | class | 82% | 75% |
| width_plausible | Flanders: no when the width is less than 2 m, or less than 2 m for each lane (134 segments): the width or the number of lanes is wrong. Netherlands: no when a road for motor vehicles is narrower than 2 m in the source (1,547 segments). Not tested for cycle paths, footpaths and segments without a class | class | 12% | 58% |
| limits_plausible | Netherlands: no when a limit of mass, axle load, height or length lies outside the usual range of the table limit_signs (18 segments), for example a total mass of 180 t. Empty when there is no limit | class | 0% | 0% |
| carriageway_kind | Netherlands: kind of the carriageway in words, from the code in source_type (HR main carriageway, AFR exit slip road, PST gore area) | class | 0% | 100% |
| one_way | yes when motor traffic may use the segment in one direction only, no for both directions. Netherlands: code H or T of the source against B. The source files hold no list of these codes; under this reading all roundabouts and 98% of the slip roads are one way. Empty for 39,905 segments that are not in the network file of BRON and 25,125 with the code O. Flanders: only for 30,097 segments in 24 municipalities, because the copy of the Wegenregister that holds the others does not have this field; empty there where the register says that no car may use the segment | class | 5% | 96% |
| travel_direction | Direction of travel against the direction of the line, which runs from node_from to node_to: along the line, against the line, or both. Netherlands, and Flanders where one_way is filled | class | 5% | 96% |
| ramp_letter | Netherlands: letter on the hectometre signs of slip roads, link roads and parallel roads of state roads |  | 0% | 1% |
| from_km | Kilometre of the road at the start of the line. Netherlands: from the hectometre intervals of the national road database, for 98% of the numbered segments of the state and 89% of those of the provinces; for 113 segments the source gives kilometres that differ from the length of the line by more than 200 m. Wallonia: chainage of the source, on the scale of the road or of the branch that road names | km | 1% | 3% |
| to_km | Kilometre of the road at the end of the line | km | 1% | 3% |
| km_direction | ascending or descending: how the kilometres run from the start to the end of the line. Wallonia: the direction of travel of the row | class | 1% | 3% |
| node_from | Node of the road network at the start of the line. Segments with the same node meet there. NL-N and the number of the junction in the national road database; BE-NF and the number of the node in the Wegenregister; BE-NB for Brussels. None for Wallonia |  | 98% | 98% |
| node_to | Node at the end of the line |  | 98% | 98% |
| max_speed_record_date | Netherlands: date of the record that holds the limit max_speed in the source. It is not the day on which the limit began: 39% of the segments have 2015-12-21, the day on which the file seems to have been filled. Of use only as a sign that a record was changed later | date | 0% | 77% |
| speed_code_source | Brussels: the code that the source gives in place of a speed, where max_speed is empty. The source files do not explain the codes. On 3,360 of 3,373 segments with code 1 that could be compared, OpenStreetMap has 30 km/h |  | 3% | 0% |
| road_on_signs | Netherlands: road number on the hectometre signs, with its letter (A2, N35). The number in road is that of the register and can differ: 835 is the N35 on the signs, and a part of 004 is the A29 |  | 0% | 4% |
| road_type | Flanders: type of the road in the Wegenregister: motorway, separate carriageways (no motorway), single carriageway, roundabout, slip road, service road, parallel road, entrance of a car park or service and others. Empty for 4,682 segments that have ended in the register and for 27 whose type the register does not know | class | 94% | 0% |
| functional_class | Flanders: category of the road in the Wegenregister: European main road, Flemish main road, regional road, interlocal road, local distributor road, local access road. Empty where the register gives none, as on most entrances of car parks and on maintenance roads | class | 91% | 0% |
| access | Flanders: access by the Wegenregister: public, private, no entry, not possible, toll, in some seasons. A road with a private manager can be open to the public: 40,772 of 49,711 are | class | 94% | 0% |
| replaced_by | Flanders: for a segment whose number has ended in the Wegenregister, the segment_id of the segment of this table that holds the road today, or two of them with a semicolon between them. It lies within 2 m of the middle of a part of the older one. Leave these rows out where you count segments or add lengths, or the road counts twice; keep them for a join by segment_id. Empty: the number is in use, or no newer segment was found (4,682 numbers have ended, 3,414 have a newer one here; most of the others are a path or an unpaved road today) |  | 1% | 0% |
| road_label | One spelling of the road number, the same in every table: search and join roads by this field. Belgium: as on the signs (N80, A13, N12g; ring roads with an index R1-1). Germany: A45, B1, K7(SI). Netherlands: the number alone (2 for the A2, 207 for the N207), because the letter differs between the sources; three numbers of the road register that a provincial road elsewhere has too read state road 708, state road 783 and state road 835 (a part of the N35). Made in this dataset from the field road. Empty where the source gives no road or something else than a number |  | 11% | 4% |

## transport_routes

Road segments of the networks for exceptional transport, cranes and long goods vehicles in Flanders and Wallonia, the main network and the network with a charge per kilometre in Wallonia. A road can be in several networks and has one row in each. Snapshot of 24 December 2026. It is not a permit and not a route advice: ask the road manager before a transport. Rows: BE 111,043. Key: route_id.

| Field | Meaning | Unit | BE |
|---|---|---|---|
| route_id | Key |  | 100% |
| country | BE, NL or DE |  | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% |
| network | Network to which the segment belongs | class | 100% |
| route_status | Long goods vehicles in Flanders: base network, access route or prohibited | class | 8% |
| max_mass_t | Largest mass allowed on the network, in tonnes. It is the limit of the network and not of this segment, see segment_max_mass_t. Empty for the motorway networks, which allow the legal mass only (mass_rule), and for networks that are not about exceptional transport | t | 80% |
| max_height_m | Largest height allowed on the network. It is the limit of the network and not of this segment, see segment_max_height_m. Exception: the 50 rows of Wallonia whose route_id begins with BE-W18 are motorway segments with a lower height, and the value is that of the segment | m | 88% |
| max_length_m | Largest length allowed on the network. Empty when the source gives none. No remark of the source limits the length of a segment further | m | 70% |
| max_width_m | Largest width allowed on the network. It is the limit of the network and not of this segment, see segment_max_width_m | m | 88% |
| extra_restriction | What is restricted further on this segment. The number stands in the fields segment_max_, the way to drive in segment_condition, the text of the source in remark | class | 1% |
| remark | Text of the source on the further restriction, in the language of the source. Network for long goods vehicles: also the words not formally approved yet (873 rows), which stand for the status that the source gives |  | 2% |
| road | Road number. Wallonia: as in the source. Flanders: the source gives none; it is that of road_segments, joined by segment_id (54,088 rows). Empty for roads without a number, for the long goods vehicles of Flanders and for segments that road_segments does not hold |  | 74% |
| street | Name of the street or of the road. Flanders: both names with a semicolon between them where the two sides have different ones |  | 75% |
| municipality | Municipality. Wallonia: as in the source. Flanders: the municipality of 2025 in whose outline the middle of the segment lies (GRB), joined in this dataset |  | 90% |
| road_type | Type of the road | class | 89% |
| segment_id | Segment of the table road_segments. 88% of the numbers occur there; the others are in no file of the Wegenregister that was read, because they belong to another state of it. Empty for Wallonia, for the long goods vehicles and for 408 Flemish rows without a number in the source |  | 61% |
| length_m | Length in metres | m | 100% |
| source_id | Key of CATALOGUE.csv |  | 100% |
| lon | Longitude, WGS 84 | degree (WGS 84) | 100% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% |
| mass_rule | What the network says about mass: legal mass only (the two motorway networks), or up to 90, 108 or 120 t. Empty for long goods vehicles, the main network and the network with a charge | class | 88% |
| segment_max_mass_t | Flanders: stricter limit of the mass on this segment, read from remark (12 rows, 90 t in the network of 120 t). Empty: the source names none, which does not prove that there is none | t | 0% |
| segment_max_axle_load_t | Flanders: largest axle load on this segment, read from remark (72 rows, 12 or 13 t) | t | 0% |
| segment_max_height_m | Flanders: stricter limit of the height on this segment, read from remark (18 rows) | m | 0% |
| segment_max_width_m | Flanders: stricter limit of the width on this segment, read from remark (743 rows, 3.5 to 4 m) | m | 1% |
| segment_condition | How a transport must drive on this segment, in English, translated from remark (36 rows): for example walking pace under the bridge. The place, where the source names it, stands in remark |  | 0% |
| wkt | Line in WGS 84, simplified by up to 1 m. In Wallonia one row can be a whole road of more than 100 km, so take the line and not the point for a map or a region |  | 100% |
| road_label | One spelling of the road number, the same in every table: search and join roads by this field. Belgium: as on the signs (N80, A13, N12g; ring roads with an index R1-1). Germany: A45, B1, K7(SI). Netherlands: the number alone (2 for the A2, 207 for the N207), because the letter differs between the sources; three numbers of the road register that a provincial road elsewhere has too read state road 708, state road 783 and state road 835 (a part of the N35). Made in this dataset from the field road. Empty where the source gives no road or something else than a number |  | 74% |

## cycle_paths

Inventory of the cycle paths along the regional roads of Flanders. Sections without a cycle path are rows too (path_type is no cycle path). Rows: BE 60,229. Key: path_id.

| Field | Meaning | Unit | BE |
|---|---|---|---|
| path_id | Key |  | 100% |
| country | BE, NL or DE |  | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% |
| road | Road number of the source |  | 100% |
| from_reference_point | Kilometre post before the start | number | 100% |
| from_offset_m | Distance from that post to the start in metres, negative against the direction of the posts | m | 100% |
| to_reference_point | Kilometre post before the end | number | 100% |
| to_offset_m | Distance from that post to the end in metres | m | 100% |
| side | Side as given by the source. It counts from the direction of the road code: right of a code that ends in 001 and right of one that ends in 002 are the two sides of the road. Nearly all paths are right for both (26,615 of 26,746 and 26,031 of 26,070) | class | 92% |
| path_type | Position of the cycle path | class | 100% |
| raised | yes when the path is higher than the carriageway | class | 92% |
| distance_to_carriageway_m | Distance to the carriageway in metres. Empty where the source has 9999 | m | 92% |
| width_m | Width of the cycle path in metres. Empty where the source has 999 | m | 92% |
| surface | Surface of the cycle path | class | 92% |
| surface_detail | Kind of the surface in the source language | class | 66% |
| two_way | yes when the path is used in both directions | class | 92% |
| surveyed | Date of the survey | date | 100% |
| length_m | Length in metres | m | 100% |
| source_id | Key of CATALOGUE.csv |  | 100% |
| lon | Longitude, WGS 84 | degree (WGS 84) | 100% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% |
| municipality | Municipality of 2025 in whose outline the point of the record lies (Flanders, GRB of 22 December 2026). Joined in this dataset by place, not a statement of the source. Empty outside Flanders |  | 100% |
| road_label | One spelling of the road number, the same in every table: search and join roads by this field. Belgium: as on the signs (N80, A13, N12g; ring roads with an index R1-1). Germany: A45, B1, K7(SI). Netherlands: the number alone (2 for the A2, 207 for the N207), because the letter differs between the sources; three numbers of the road register that a provincial road elsewhere has too read state road 708, state road 783 and state road 835 (a part of the N35). Made in this dataset from the field road. Empty where the source gives no road or something else than a number |  | 100% |

## cycle_path_condition

Survey of the cycle paths along the regional roads of Flanders: evenness per section (2015 to 2021) and layout (width and buffer to the carriageway). 6,278 sections with the state not measured and 1,182 sections without a place in the source are left out. Rows: BE 136,062. Key: section_id.

| Field | Meaning | Unit | BE |
|---|---|---|---|
| section_id | Key: BE-CE (evenness) or BE-CL (layout) and a running number, made here. It is not a section of road_sections |  | 100% |
| country | BE, NL or DE |  | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% |
| measure | evenness or layout | class | 100% |
| survey_year | Year of the survey. Layout: not given per section |  | 83% |
| evenness_class | Evenness class of the source, 1 (best) to 5. Classes 1 and 2 hold 60.6% of the length, which agrees with the share that AWV reports as excellent or fair for 2021 (60.5%) | class | 83% |
| layout_score | Score of the layout, 1 (best) to 5, made by the source from the two scores that follow. Scores 1 to 3 hold 57.2% of the length; AWV reports 57.5% as excellent, good or moderate for 2021 | class | 17% |
| width_score | Score of the width, 1 (best) to 5 | class | 17% |
| buffer_score | Score of the distance to the carriageway, 1 (best) to 5 | class | 17% |
| path_type | Position of the cycle path | class | 83% |
| surface | Surface of the cycle path | class | 83% |
| road | Road number of the source |  | 100% |
| from_km | Start on the kilometre scale of the road | km | 100% |
| to_km | End on the kilometre scale of the road | km | 100% |
| side | Side as given by the source. It counts from the direction of the road code: right of a code that ends in 001 and right of one that ends in 002 are the two sides of the road | class | 100% |
| length_m | Length in metres | m | 100% |
| source_id | Key of CATALOGUE.csv |  | 100% |
| lon | Longitude, WGS 84 | degree (WGS 84) | 100% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% |
| municipality | Municipality of 2025 in whose outline the point of the record lies (Flanders, GRB of 22 December 2026). Joined in this dataset by place, not a statement of the source. Empty outside Flanders |  | 100% |
| road_label | One spelling of the road number, the same in every table: search and join roads by this field. Belgium: as on the signs (N80, A13, N12g; ring roads with an index R1-1). Germany: A45, B1, K7(SI). Netherlands: the number alone (2 for the A2, 207 for the N207), because the letter differs between the sources; three numbers of the road register that a provincial road elsewhere has too read state road 708, state road 783 and state road 835 (a part of the N35). Made in this dataset from the field road. Empty where the source gives no road or something else than a number |  | 100% |

## road_features

Objects and marks along the road: safety barriers, medians, section speed control, junctions, interchanges, gore areas, pedestrian crossings, hard shoulders, edge strips, emergency bays, parking bays, bus stops, rush-hour lanes, overtaking bans. 151 edge strips of the Netherlands that the source marks as without designation are left out. Rows: BE 45,100, NL 18,913. Key: feature_id.

| Field | Meaning | Unit | BE | NL |
|---|---|---|---|---|
| feature_id | Key |  | 100% | 100% |
| country | BE, NL or DE |  | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% | 100% |
| kind | Kind of the object | class | 100% | 100% |
| detail | Kind of the object in more detail |  | 56% | 3% |
| road | Road number of the source. State roads of the Netherlands: state road and the number |  | 100% | 100% |
| from_km | Start on the kilometre scale of the road. Belgium: the kilometre post of the source plus the distance to it. Up to version 1.7.0 this distance was left out for the safety barriers and the section controls, and the field was empty for the medians | km | 100% | 88% |
| to_km | End on the kilometre scale of the road, made as from_km. In 31 medians it lies before the start, as in the source | km | 75% | 88% |
| side | Side of the road in the direction of the kilometre posts | class | 52% | 88% |
| width_m | Width of the median in metres | m | 20% | 0% |
| distance_to_carriageway_m | Distance to the carriageway in metres | m | 37% | 0% |
| material | Main material | class | 36% | 1% |
| containment_level | Containment level of the barrier (N2, H1, H2, H4b) | class | 3% | 0% |
| working_width_class | Working width class of the barrier (W2 to W6) | class | 3% | 0% |
| impact_severity | Impact severity class of the barrier (A or B) | class | 3% | 0% |
| on_bridge | yes when the source places the barrier on a bridge | class | 7% | 0% |
| paved | yes when the median is paved | class | 21% | 0% |
| status | State of the section speed control | class | 1% | 0% |
| product | Product name in the source |  | 52% | 0% |
| name | Name of the object, or the roads that meet at the junction |  | 10% | 0% |
| length_m | Length in metres | m | 75% | 100% |
| source_id | Key of CATALOGUE.csv |  | 100% | 100% |
| lon | Longitude, WGS 84 | degree (WGS 84) | 100% | 100% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% | 100% |
| surveyed | Flanders: date of the survey of a safety barrier (2013 to 2023) or a median (1990 to 2024) | date | 74% | 0% |
| municipality | Municipality of 2025 in whose outline the point of the record lies (Flanders, GRB of 22 December 2026). Joined in this dataset by place, not a statement of the source. Empty outside Flanders |  | 74% | 0% |
| road_label | One spelling of the road number, the same in every table: search and join roads by this field. Belgium: as on the signs (N80, A13, N12g; ring roads with an index R1-1). Germany: A45, B1, K7(SI). Netherlands: the number alone (2 for the A2, 207 for the N207), because the letter differs between the sources; three numbers of the road register that a provincial road elsewhere has too read state road 708, state road 783 and state road 835 (a part of the N35). Made in this dataset from the field road. Empty where the source gives no road or something else than a number Zuid-Holland: empty for the numbers 01 to 10, which are waterways of the province |  | 100% | 100% |

## structures

Entries from the lists of road authorities, kept apart from the table bridges. An entry of the national roads is one structure on one carriageway of one road, so a viaduct can have several rows. The table also holds piers, abutments, foundations, pile caps, walls, kerbs, stairs, lift towers and noise barriers of KernGIS, which are parts and not bridges. The same structure can be in both tables: nearest_bridge_cluster names the bridge cluster within 50 m. Rows: BE 191, NL 8,522. Key: structure_id.

| Field | Meaning | Unit | BE | NL |
|---|---|---|---|---|
| structure_id | Key |  | 100% | 100% |
| country | BE, NL or DE |  | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% | 100% |
| name | Name in the source language |  | 100% | 95% |
| structure_kind | Kind of structure of the source. pier, abutment, foundation, pile cap, wall, kerb, stairs, lift tower and noise barrier: outlines of KernGIS that up to version 1.4.0 stood in the table bridges | class | 100% | 100% |
| position | In the road or over the road; for a tunnel the part of the tunnel | class | 100% | 84% |
| road | Road number of the source. State roads of the Netherlands: state road and the number. Zuid-Holland: 01 to 10 (155 rows) are numbers of waterways of the province, along which the structure stands, and not of roads; 10 is the Merwedekanaal |  | 0% | 94% |
| from_km | Start on the kilometre scale of the road | km | 0% | 84% |
| to_km | End on the kilometre scale of the road | km | 0% | 40% |
| clearance_height_m | Clearance height in metres where the source gives it | m | 0% | 0% |
| year_built | Year of construction | year | 0% | 12% |
| owner | Owner in the lists of the provinces. Empty where the list says unknown or only "not the province" |  | 0% | 11% |
| manager | Manager. Empty where the list says unknown or only "not the province" |  | 100% | 99% |
| transport_mass_rule | Zuid-Holland: what the province allows for exceptional transport over the structure, translated | class | 0% | 8% |
| municipality | Municipality |  | 0% | 11% |
| nearest_bridge_cluster | cluster_id of the nearest bridge in clusters/ within 50 m |  | 0% | 74% |
| nearest_bridge_cluster_m | Distance to it in metres | m | 0% | 74% |
| length_m | Length of the structure along the road in metres. National roads of the Netherlands: difference of the two kilometre positions; where it differs from the length of the line by more than 15% and more than 20 m, the length of the line (58 rows) | m | 0% | 40% |
| source_id | Key of CATALOGUE.csv |  | 100% | 100% |
| lon | Longitude, WGS 84 | degree (WGS 84) | 100% | 100% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% | 100% |
| crossing_name | Netherlands, national roads: what runs on the other level, taken from the name in the source, in Dutch: VIAD.O/D KASTEELWEG gives KASTEELWEG. It can be a road, a railway or a waterway. Empty where the name does not say it |  | 0% | 70% |
| road_label | One spelling of the road number, the same in every table: search and join roads by this field. Belgium: as on the signs (N80, A13, N12g; ring roads with an index R1-1). Germany: A45, B1, K7(SI). Netherlands: the number alone (2 for the A2, 207 for the N207), because the letter differs between the sources; three numbers of the road register that a provincial road elsewhere has too read state road 708, state road 783 and state road 835 (a part of the N35). Made in this dataset from the field road. Empty where the source gives no road or something else than a number Zuid-Holland: empty for the numbers 01 to 10, which are waterways of the province |  | 0% | 93% |

## reference_points

Kilometre posts of the regional roads of Flanders and Wallonia. Rows: BE 93,644. Key: point_id.

| Field | Meaning | Unit | BE |
|---|---|---|---|
| point_id | Key |  | 100% |
| country | BE, NL or DE |  | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% |
| road | Road number of the source, written as in road_segments and road_features |  | 100% |
| km | Kilometre on the post. At least five posts are wrong in the source: km 472.0 of A0140002 (lies at km 47.2), km 15.6 of N0700001 (14 km from its neighbours), km 21.1 of N0360001 (BE-RF32504, 1.1 km), km 3.0 of N0600002 (BE-RF41595, more than 2 km) and km 0 of N973 (BE-RW93222, 48 km) | km | 100% |
| source_id | Key of CATALOGUE.csv |  | 100% |
| lon | Longitude, WGS 84 | degree (WGS 84) | 100% |
| lat | Latitude, WGS 84 | degree (WGS 84) | 100% |
| municipality | Municipality of 2025 in whose outline the point of the record lies (Flanders, GRB of 22 December 2026). Joined in this dataset by place, not a statement of the source. Empty outside Flanders |  | 88% |
| road_label | One spelling of the road number, the same in every table: search and join roads by this field. Belgium: as on the signs (N80, A13, N12g; ring roads with an index R1-1). Germany: A45, B1, K7(SI). Netherlands: the number alone (2 for the A2, 207 for the N207), because the letter differs between the sources; three numbers of the road register that a provincial road elsewhere has too read state road 708, state road 783 and state road 835 (a part of the N35). Made in this dataset from the field road. Empty where the source gives no road or something else than a number |  | 100% |

## bridge_outlines

Outline of a bridge in plan, one row per outline, for maps. Flanders: 5,495 outlines of the reference map (GRB). Netherlands: 5,612 outlines of the structures of the state roads (KernGIS). A bridge can have several outlines, for example one per carriageway. There is no open source of outlines for Germany, Wallonia and Brussels. Rows: BE 5,495, NL 5,612. Key: bridge_id.

| Field | Meaning | Unit | BE | NL |
|---|---|---|---|---|
| bridge_id | Key, the same as in bridges |  | 100% | 100% |
| cluster_id | Bridge in the bridge clusters |  | 100% | 100% |
| country | BE, NL or DE |  | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% | 100% |
| municipality | Municipality |  | 100% | 98% |
| area_m2 | Area of the outline in square metres. Computed here in the plane of the source, for both countries | m2 | 100% | 99% |
| source_id | Key of CATALOGUE.csv |  | 100% | 100% |
| lon | Longitude of the centre of the outline, WGS 84 | degree (WGS 84) | 100% | 100% |
| lat | Latitude of the centre of the outline, WGS 84 | degree (WGS 84) | 100% | 100% |
| wkt | Outline as text (WKT), polygon or multipolygon, longitude and latitude in WGS 84 with six decimals. 71 very small or crossing outlines were repaired or have a seventh decimal |  | 100% | 100% |

## road_junctions

A place where three or more roads for motor vehicles meet, with its legs, roads, speed limits and crashes. Flanders, Brussels and the Netherlands. Junctions without a crash are in the table. Crashes per year: join crashes to crash_segments by crash_id and take junction_group. Rows: BE 239,517, NL 474,446. Key: junction_id.

| Field | Meaning | Unit | BE | NL |
|---|---|---|---|---|
| junction_id | Key, equal to junction_group of crash_segments. Netherlands: the number that the source gives to the nodes of one junction together, or the node itself. Belgium: made in this dataset, nodes joined by a line of at most 20 m or by a line of a roundabout are one junction (methods/result_junctions.csv) |  | 100% | 100% |
| country | Country: BE, NL |  | 100% | 100% |
| nuts3 | Region of the junction |  | 100% | 100% |
| municipality | Municipality of a road at the junction |  | 96% | 100% |
| legs | Roads that leave the junction. Two lines of one direction each with less than 30 degrees between them count as one leg (the two carriageways of a road). Flanders: a line of a motorway or of a road with separate carriageways counts as a line of one direction | number | 100% | 100% |
| lines_out | Lines of the road network that leave the junction, before carriageways are put together | number | 100% | 100% |
| nodes | Nodes of the road network in the junction | number | 100% | 100% |
| roundabout | yes when a line of a roundabout touches or lies in the junction. Netherlands: the source numbers most entries of a roundabout as junctions of their own; roundabout_group holds them together | class | 100% | 100% |
| roundabout_group | Junctions that are connected by the lines of one roundabout have the same value here: the lowest junction_id among them. Empty without a roundabout. Take them together before roundabouts are counted |  | 1% | 2% |
| roads | Numbers of the roads at the junction, as in road_label, separated by a semicolon. Empty where no road has a number |  | 13% | 4% |
| highest_manager | Highest road authority among the legs: state, region, province, municipality or other | class | 100% | 100% |
| max_speed_highest | Highest speed limit of the legs in km/h | km/h | 90% | 100% |
| max_speed_lowest | Lowest speed limit of the legs in km/h | km/h | 90% | 100% |
| built_up_area | Whether the legs lie inside a built-up area: yes, no, partly. Legs without a value are left out, and it is empty when no leg has one | class | 90% | 100% |
| first_year | First year of the crashes | year | 100% | 100% |
| last_year | Last year of the crashes | year | 100% | 100% |
| crashes_injury | Injury crashes at the junction from first_year to last_year. Netherlands: crashes that the source places on a node of the junction. Belgium: crashes that the police recorded at a junction, at the nearest node within 10 m. 0 means that no crash could be placed here: of the 87,737 crashes that the police recorded at a junction in Flanders and Brussels 74,036 are in the table | crashes | 100% | 100% |
| crashes_fatal | Of these, crashes with a person killed | crashes | 100% | 100% |
| crashes_serious | Of these, with a person seriously injured and nobody killed. Empty for the Netherlands | crashes | 100% | 0% |
| crashes_slight | Of these, with slight injuries only. Empty for the Netherlands | crashes | 100% | 0% |
| crashes_damage_only | Netherlands: crashes with damage only | crashes | 0% | 100% |
| injury_pedestrian_or_bicycle | Of the injury crashes, those with a pedestrian or a cyclist | crashes | 100% | 100% |
| source_id | Source of the road network |  | 100% | 100% |
| lon | Longitude of the middle of the nodes (WGS 84) | degree (WGS 84) | 100% | 100% |
| lat | Latitude of the same point (WGS 84) | degree (WGS 84) | 100% | 100% |

## road_section_segments

The road segments of each section of road_sections; for Germany the links of the network of the modelled traffic. One row per section and segment. Rows: BE 39,078, NL 13,104, DE 16,287. Key: section_id, segment_id, link_id.

| Field | Meaning | Unit | BE | NL | DE |
|---|---|---|---|---|---|
| section_id | Key together with segment_id or link_id. The section in road_sections |  | 100% | 100% | 100% |
| country | Country: BE, NL, DE |  | 100% | 100% | 100% |
| nuts3 | Region of the section |  | 100% | 100% | 100% |
| segment_id | Segment in road_segments (Belgium, Netherlands) |  | 100% | 100% | 0% |
| link_id | Link of the modelled network (Germany), as in the field link_id of crashes. Links of ramps and minor roads are not used |  | 0% | 0% | 100% |

## road_section_years

A section of road_sections and a year, with the volume and the crashes of that year. Every section has a row for every year of the crash file, so a year without a crash has the value 0. An empty volume means that the source gives none for that year. Counts of crashes and volumes only, no model. Rows: BE 68,049, NL 47,200, DE 20,961. Key: section_id, year.

| Field | Meaning | Unit | BE | NL | DE |
|---|---|---|---|---|---|
| section_id | Key together with year. The section in road_sections |  | 100% | 100% | 100% |
| country | Country: BE, NL, DE |  | 100% | 100% | 100% |
| nuts3 | Region of the section |  | 100% | 100% | 100% |
| year | Year | year | 100% | 100% | 100% |
| vehicles_per_day | Motor vehicles per day in the directions of the section, from traffic_per_year. For two counting places on one line the sum of both | vehicles per day | 12% | 78% | 67% |
| heavy_per_day | Heavy vehicles per day in the same directions. The definition differs between the countries, and some Dutch values hold for working days: see heavy_definition, heavy_basis and attention in traffic_per_year | vehicles per day | 12% | 71% | 63% |
| million_vehicle_km | Vehicle kilometres on the section in the year, in millions: vehicles per day x days of the year x length. Empty when the volume rests on fewer than twelve months | million vehicle kilometres | 12% | 78% | 67% |
| method | How the volume was obtained, as in traffic_per_year; empty where a section with two counting places has no volume of both. Choose observed volumes (and permanent counters) for research on changes over time | class | 12% | 78% | 67% |
| series | Netherlands, state roads: the group of years that can be compared. The source changed its network or method in 2016, 2020 and 2024 | class | 0% | 65% | 0% |
| months_used | Verkeerscentrum: number of months in the volume | month | 12% | 0% | 0% |
| value_plausible | yes, doubtful, no, or empty when not tested, as in traffic_per_year. For two counting places the worse of the two | class | 12% | 72% | 66% |
| heavy_plausible | The same for the heavy vehicles | class | 12% | 71% | 62% |
| jump_check | Whether the volume differs from the years beside it, as in traffic_per_year | class | 12% | 74% | 64% |
| jump_nearby | For a jump: whether a nearby counting place has the same change, as in traffic_per_year | class | 0% | 1% | 0% |
| crashes_injury | Injury crashes, fatal ones included. Belgium: crashes whose nearest road segment belongs to the section, also those at junctions (injury_at_junction). Netherlands: crashes whose segment belongs to the section; crashes that the source places on a junction have no segment and are not in it. Germany: crashes whose link belongs to it (field link_id of crashes, at most 30 m). Empty where the crash file of a German state does not hold the year | crashes | 100% | 100% | 93% |
| crashes_fatal | Of these, crashes with a person killed | crashes | 100% | 100% | 93% |
| crashes_serious | Of these, crashes with a person seriously injured and nobody killed. Empty for the Netherlands, whose file does not give it | crashes | 100% | 0% | 93% |
| crashes_slight | Of these, crashes with slight injuries only. Empty for the Netherlands | crashes | 100% | 0% | 93% |
| crashes_damage_only | Netherlands: crashes with damage only | crashes | 0% | 100% | 0% |
| injury_one_vehicle | Of the injury crashes, those with one vehicle and no other road user: collision with an object, off the road, or a fall. From the class collision of each source, so the definition differs a little between the countries | crashes | 100% | 100% | 93% |
| injury_rear_end | Of the injury crashes, rear-end collisions. Belgium: with chain collisions. Germany: collision with a vehicle that moves ahead or waits | crashes | 100% | 100% | 93% |
| injury_type_unknown | Of the injury crashes, those whose type of collision the source does not give or calls other | crashes | 100% | 100% | 93% |
| injury_lorry | Of the injury crashes, those with a lorry. Empty for Germany in 2017, when the source did not give it | crashes | 100% | 100% | 85% |
| injury_pedestrian_or_bicycle | Of the injury crashes, those with a pedestrian or a cyclist | crashes | 100% | 100% | 93% |
| injury_segment_certain | Belgium and the Netherlands: of the injury crashes, those whose segment is certain (field certain of crash_segments) | crashes | 100% | 100% | 0% |
| injury_at_junction | Belgium: of the injury crashes, those that the police recorded at a junction and that lie within 10 m of a node (junction_id in crash_segments). Nearly all of them are also in road_junctions, so do not add the two tables. Leave them out before a comparison with the Dutch sections, which hold no crash at a junction | crashes | 100% | 0% | 0% |

## road_sections

A section of a main road with one traffic volume, for research on crashes and traffic. Facts of the other tables side by side and no model. Its years are in road_section_years, its road segments (Germany: links) in road_section_segments. How the extent is known is in basis. Take no_overlap = yes when crashes are added over sections. Rows: BE 7,561, NL 4,720, DE 2,329. Key: section_id.

| Field | Meaning | Unit | BE | NL | DE |
|---|---|---|---|---|---|
| section_id | Key. The counting place (site_id), or the section of the noise maps (volume_id of section_volumes) for the regional roads of Flanders. Dutch sections with two counting places, one per direction, have the lower of the two keys |  | 100% | 100% | 100% |
| country | Country: BE, NL, DE |  | 100% | 100% | 100% |
| nuts3 | Region (NUTS 2024, level 3) of the counting place or the section |  | 100% | 100% | 100% |
| municipality | Municipality of the counting place or the section, where the source table has it (Flanders) |  | 100% | 0% | 0% |
| road | Road number as in count_sites or section_volumes |  | 100% | 100% | 100% |
| road_kind | Kind of road. Netherlands: motorway for a number that starts with A, state road, no motorway for the other roads of the state. Belgium: motorway for the network of the Verkeerscentrum, which holds a few main roads that are no motorway by law | class | 100% | 100% | 100% |
| directions | Directions of travel that the section and its volume hold: one or both | class | 100% | 100% | 100% |
| carriageways | Carriageways in the section: 2 when the other carriageway of the same road belongs to it, 1 otherwise. The Dutch state sections with both directions have 1, also where 94 of them have two lines on a part of their length. A motorway section of one direction has 1 | number | 100% | 100% | 100% |
| basis | How the extent of the section is known. The four ways differ in reliability: methods/result_sections.csv | class | 100% | 100% | 100% |
| ends | For a walked section: why the walk ended on its sides (junction, distance, end of the road), all reasons, separated by a semicolon. The distance counts from the end of the segment of the counting place | class | 0% | 24% | 100% |
| length_m | Length in metres along the road; two carriageways count once, as the mean of both. Netherlands, state roads with both directions: a line that belongs to one direction only counts half. Germany: the two carriageways are walked apart and can end at different places, so other lines of the road can lie beside a part of the section; the crashes and the length are those of the lines in road_section_segments. Flanders, regional roads: the sum of whole road segments, so it can differ from the length of the line that the source draws (length_m of section_volumes; median difference 11%) | m | 100% | 100% | 100% |
| parts | Number of road segments (Germany: links) in the section | number | 100% | 100% | 100% |
| max_speed | Speed limit in km/h that holds on the longest part of the section with a known limit. Germany: the limit in OpenStreetMap, empty where the map gives no number, as on motorways without a general limit | km/h | 100% | 100% | 62% |
| max_speed_known | Share of the length with a known speed limit (0 to 1) | share, 0 to 1 | 100% | 100% | 100% |
| lanes | Number of lanes that holds on the longest part, as in road_segments. Empty for Germany | number | 94% | 98% | 0% |
| lanes_known | Share of the length with a known number of lanes (0 to 1) | share, 0 to 1 | 94% | 98% | 0% |
| width_m | Mean width of the carriageway in metres over the parts with a width, weighted by length | m | 93% | 96% | 0% |
| built_up_share | Share of the length inside a built-up area (0 to 1). A segment with built_up_area partly counts for half of its length. Empty for Germany and where more than half of the parts have no value | share, 0 to 1 | 100% | 100% | 0% |
| volume_2019 | Flanders, regional roads: motor vehicles per day of section_volumes, in the directions that the field directions names, at the level of 2019. Empty where the source gives the volume of one direction and the section holds both carriageways. There is no volume per year for these sections | vehicles per day | 88% | 0% | 0% |
| years_with_volume | Number of years of road_section_years with a volume. 0 for the regional roads of Flanders, which have volume_2019 instead, and for 111 sections in Germany and one in Belgium whose counters have no volume in these years | year | 100% | 100% | 100% |
| crashes_injury | Injury crashes on the section in all years of road_section_years together: up to 9 years in Belgium and Germany (6 to 9 per state) and 10 in the Netherlands. Do not divide by years_with_volume. The Dutch number leaves out crashes at junctions | crashes | 100% | 100% | 100% |
| site_id | Counting place of the volume |  | 12% | 100% | 100% |
| site_id_2 | Netherlands: second counting place, for the other direction of the same line |  | 0% | 5% | 0% |
| no_overlap | yes for a choice of sections that share no road segment with each other: first the longest series of volumes, then the longest section, then the stretch for which the source draws the longest shape. no: a part of the section also lies in a chosen one, so its crashes would count twice | class | 100% | 100% | 100% |
| source_id | Source of the volume. The crashes come from the source of the table crashes |  | 100% | 100% | 100% |
| lon | Longitude of the counting place or the middle of the section (WGS 84) | degree (WGS 84) | 100% | 100% | 100% |
| lat | Latitude of the same point (WGS 84) | degree (WGS 84) | 100% | 100% | 100% |
| road_label | One spelling of the road number, the same in every table: search and join roads by this field. Belgium: as on the signs (N80, A13, N12g; ring roads with an index R1-1). Germany: A45, B1, K7(SI). Netherlands: the number alone (2 for the A2, 207 for the N207), because the letter differs between the sources; three numbers of the road register that a provincial road elsewhere has too read state road 708, state road 783 and state road 835 (a part of the N35). Made in this dataset from the field road. Empty where the source gives no road or something else than a number |  | 100% | 100% | 100% |

## section_volume_segments

The road segments along each section of section_volumes (main roads of Flanders), so that a crash or a bridge gets the volume of its road. Joined by the road number and the line. To give each crash one volume: crash_segments, then this table by segment_id with main_section = yes, then section_volumes by volume_id. The volumes are at the level of 2019 and hold both directions (field directions). Rows: BE 49,266. Key: volume_id, segment_id.

| Field | Meaning | Unit | BE |
|---|---|---|---|
| volume_id | Key of the table section_volumes |  | 100% |
| country | BE, NL or DE |  | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% |
| segment_id | Key of the table road_segments |  | 100% |
| distance_m | Median distance from the segment to the line of the section, in metres | m | 100% |
| share_of_segment | Share of the segment that runs along this section (0 to 1) | share, 0 to 1 | 100% |
| rule | on the line: the segment lies on the line of the section (up to 5 m). other carriageway: the source draws a road with separate carriageways once, and this is the carriageway beside it (road code ends with 002, up to 60 m). beside the line: another segment beside the line; the road was laid out anew or the line is rough | class | 100% |
| certain | yes when the rule is on the line or other carriageway and at least 80% of the segment runs along this section | class | 100% |
| main_section | yes for one row of each segment: the section that runs along most of it. Filter on it before a join, so that no crash is counted twice. 7,749 of 40,282 segments run along several sections; their volumes differ by up to 10% in 63% of these segments and by up to 25% in 84% | class | 100% |

## clusters

| File | Content | Rows |
|---|---|---|
| bridges_<country>.parquet | One row per bridge or other structure (field structure_group: bridge, tunnel or underpass, culvert, retaining wall, wildlife crossing, other structure): the best value of every source, the number of sources and themes, and summaries of works, crashes, counts, signs and surface. | BE 5,738, NL 7,151, DE 41,509 |
| bridge_members_<country>.parquet | Every record that belongs to a bridge, with theme, table, key, rule and distance. | BE 124,736, NL 203,039, DE 243,330 |
| works_sites_BE.parquet | One row per works site in Belgium with a period that closes a carriageway, a direction or lanes, or (GIPOD) narrows lanes, and that ends in 2017 or later. Left out: events on the road, sites that start after 2026, and records of AWV that only narrow lanes. 338,729 of the 603,498 sites have narrowed lanes only: no lane is closed there. Leave them out with closure_strongest. 730 sites hold only planned works (194 of AWV, 536 of GIPOD). | BE 603,498 |
| roads_<country>.parquet | One row per numbered road. | BE 822, NL 584, DE 510 |
| bridge_segments_BE.parquet | One row per bridge outline of Flanders and segment of the road register that meets it in plan: 11,728 pairs of 5,223 outlines. Only segments in use with at least 2 m inside the outline are given. It is the way from a bridge to the speed limit, the lanes and the limits in road_segments and to the networks in transport_routes. The files do not say which segment runs over and which under the bridge. | BE 11,728 |

### bridges_<country>

Key: cluster_id.

| Field | Meaning | Unit | BE | NL | DE |
|---|---|---|---|---|---|
| cluster_id | Key: BR-<country>-<number> |  | 100% | 100% | 100% |
| country | BE, NL or DE |  | 100% | 100% | 100% |
| structure_group | bridge, tunnel or underpass, culvert, retaining wall, wildlife crossing, or other structure. A pipe culvert of the German statistics is counted as a bridge, as the source does. Other structure in Germany: clusters that hold only noise barriers (47) | class | 100% | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Germany: 534 parts without coordinates have the region of their district, or of the other parts of their structure number |  | 100% | 100% | 100% |
| municipality | Municipality, see the table bridges. Belgium: that of the outline where there is one |  | 97% | 97% | 96% |
| name | Name in the source language. Empty where the source has only a placeholder such as "naam onbekend" |  | 14% | 93% | 100% |
| structure_kind | Kind of structure, from the first source in the order of SOURCES.md. A source that names the traffic (road, rail, foot) comes before the general kind of the waterway register or of the reference map, and a noise barrier beside a bridge does not name the bridge | class | 100% | 100% | 100% |
| carries | Highest-ranking road on the structure, as in the source (Germany): A motorway, B federal road, L or S state road, K district road, G municipal road, WiWeg. farm track, Forstw. forest track, G+R foot and cycle path. The same as a class: road_on_class |  | 0% | 0% | 94% |
| crosses | What lies under the bridge, see the table bridges. To select bridges over a waterway use over_waterway, because in Germany this field holds the road below |  | 14% | 51% | 69% |
| roads_at_bridge | Belgium (Flanders): names of the streets that meet the outline of the bridge in plan, all of them since version 1.8.0. The register does not say which road runs over and which under the bridge |  | 72% | 0% | 0% |
| road_numbers | Flanders: numbers of regional roads and motorways that meet the outline |  | 38% | 0% | 0% |
| owner | Owner, see the table bridges. Empty for Germany, where file_office names the office that keeps the file |  | 1% | 51% | 0% |
| design | Structural type, source language. Germany: of the longest part |  | 0% | 0% | 96% |
| material | Main material. Germany: of the longest part | class | 0% | 0% | 96% |
| year_built | Year of construction. Germany: of the longest part; the parts can differ | year | 0% | 44% | 96% |
| length_m | Length in metres. Germany: of the longest part | m | 1% | 1% | 96% |
| width_m | Width in metres. Germany: of the longest part | m | 1% | 2% | 96% |
| load_index | Germany: worst Traglastindex among the parts (I to V, V is the largest gap to the required load level) | class | 0% | 0% | 87% |
| service_state | State of service. Germany: of the longest part. "demolished, by its name": the name in the waterway register says so (Belgium 1) | class | 0% | 0% | 96% |
| restriction | Restriction for traffic. True of at least one part; other parts of the bridge can have none | class | 0% | 1% | 7% |
| strengthening | Germany: state of the recalculation and strengthening. Of several parts the least advanced state (up to version 1.7.0 that of the first part) | class | 0% | 0% | 11% |
| increased_inspection | Netherlands: yes when the structure is under increased inspection. Read from all maps of the source | class | 0% | 1% | 0% |
| deferred_works | Netherlands: yes when works are deferred. Read from all maps of the source | class | 0% | 2% | 0% |
| planned_works | Planned works. Netherlands: renewal or maintenance, read from all maps of the source. Belgium: on the list of fixed bridges of the regional programme | class | 1% | 1% | 0% |
| last_inspection | Year of the last main inspection. Germany: newest year among the parts, from an older state than the mark. Flanders: from the lists of 2020 and 2022, for the bridges with a linked structure and a date (571) |  | 10% | 0% | 96% |
| condition_value | Condition mark of the source, for several parts the worst. Flanders: the marks of 17 movable bridges. For the lists of 2020, 2022 and 2026 see condition_class_2020 and the fields after it | mark, see condition_scale | 0% | 0% | 96% |
| condition_text | Condition in words | class | 0% | 0% | 0% |
| condition_scale | Scale of the condition mark, see the table bridges. Marks of different scales cannot be compared | class | 0% | 0% | 96% |
| parts | Number of records of the table bridges in this cluster | number | 100% | 100% | 100% |
| structure_number | Number of the structure at its owner. Belgium: number in the lists of the Flemish administration. Germany: structure number shared by the parts. Netherlands: codes of Rijkswaterstaat of all parts, separated by a semicolon |  | 1% | 47% | 96% |
| parts_elsewhere | yes when parts with the same structure number lie in another cluster, because they are more than 150 m from their common centre | class | 0% | 0% | 1% |
| lon | Longitude of the centre point, WGS 84 | degree (WGS 84) | 100% | 100% | 100% |
| lat | Latitude of the centre point, WGS 84 | degree (WGS 84) | 100% | 100% | 100% |
| bridge_links | Number of road links of the traffic model that are marked as a bridge and belong to this bridge. The middle of the link lies within 40 m of the centre or, since version 1.8.0, the line of a long link runs along the bridge, see the relations of links in bridge_members | number | 39% | 56% | 58% |
| crashes_injury_on_bridge_links | Injury crashes whose nearest road link, within 30 m, is one of the links of this bridge. Sum over the years in crash_years. The number belongs to the link. A long link can pass several bridges of this file, and then its crashes count at each of them: do not add this field over bridges, add the links once | crashes | 39% | 56% | 58% |
| model_link_id | The link among them with most modelled traffic |  | 39% | 56% | 58% |
| model_osm_category | Road class of that link in OpenStreetMap | class | 39% | 56% | 58% |
| model_light_per_day | Modelled light vehicles per day on that link, in one direction (see links) | vehicles per day | 39% | 56% | 58% |
| model_heavy_per_day | Modelled heavy vehicles per day on that link, in one direction. Two to four times the counts on main roads (see links) | vehicles per day | 39% | 56% | 58% |
| crashes_injury_100m | Injury crashes within 100 m of the centre, all roads together. Sum over the years in crash_years | crashes | 100% | 100% | 100% |
| crashes_fatal_100m | Fatal crashes within 100 m of the centre, all roads together. Sum over the years in crash_years | crashes | 100% | 100% | 100% |
| crashes_damage_only_100m | Netherlands: crashes with damage only within 100 m. Empty for Belgium and Germany, whose sources hold no such crashes | crashes | 0% | 100% | 0% |
| nearest_count_site | Nearest counting place with a volume per day, within 1,000 m. Interchanges, ramps, link roads and roundabouts, sections of INWEVA that ended before 2025 and volumes marked as doubtful are left out, so another place can be nearer: see count_sites. It can lie on another road, see nearest_count_road; for a road of the bridge itself use road_count_site |  | 35% | 57% | 26% |
| nearest_count_m | Distance to it in metres | m | 35% | 57% | 26% |
| nearest_count_vehicles_per_day | Motor vehicles per day at that place in the last year with a plausible volume, from traffic_per_year. Read nearest_count_directions first: Belgium gives one direction, Germany both | vehicles per day | 35% | 57% | 26% |
| nearest_count_year | Year of that volume | year | 35% | 57% | 26% |
| nearest_count_directions | one or both directions | class | 35% | 57% | 26% |
| nearest_short_count_site | Nearest place with a count of one hour or twelve hours, within 300 m |  | 6% | 1% | 0% |
| nearest_short_count_m | Distance to it in metres | m | 6% | 1% | 0% |
| nearest_short_count_value | Latest value of the short count | see nearest_short_count_quantity | 6% | 1% | 0% |
| nearest_short_count_quantity | What the short count counted | class | 6% | 1% | 0% |
| nearest_short_count_year | Year of the short count | year | 6% | 1% | 0% |
| mass_limit_sign_t | Lowest plausible limit of the total mass on a sign within 100 m, in tonnes. It is a sign near the bridge and not a limit of the bridge: 3.5 t mostly keeps lorries out of a street. See the road, the distance and the manager of the sign | t | 8% | 5% | 0% |
| height_limit_sign_m | Lowest plausible limit of the height on a sign within 100 m, in metres. It is a sign near the bridge and not its clearance: it can belong to another road or announce a limit further on | m | 8% | 6% | 0% |
| surface | Surface layer within 30 m, first the one recorded on the structure | class | 7% | 40% | 0% |
| surface_laid | Year in which that layer was laid. Belgium: known for very few sections since version 1.5.0 |  | 0% | 36% | 0% |
| works | Works linked to the structure. Works lines longer than 1,500 m (works on a structure) or 5,000 m (other works) are not linked, and works on road equipment and roadsides only when the carriageway is closed | number | 100% | 100% | 0% |
| works_on_structure | Works linked to the structure itself: all of them, with inspections, measurements and cleaning. works_inspection counts these three | number | 100% | 100% | 0% |
| works_full_closure | Works at or near the bridge that close a carriageway, also a ramp or the road below. Not the number of times that the bridge itself was closed | number | 100% | 100% | 0% |
| last_works_on_structure | First day of the newest works that change the structure and began on or before 22 December 2026. Inspections, measurements and cleaning are left out since version 1.8.0, see last_inspection_works | date | 21% | 1% | 0% |
| detour_lines | Detour lines of the sites of the works on the structure | number | 14% | 3% | 0% |
| sources | Sources with a record in the cluster, keys of CATALOGUE.csv |  | 100% | 100% | 100% |
| n_sources | Number of these sources | number | 100% | 100% | 100% |
| themes | Themes with a record in the cluster |  | 100% | 100% | 100% |
| n_themes | Number of these themes | number | 100% | 100% | 100% |
| n_records | Number of records in the cluster | number | 100% | 100% | 100% |
| crashes_marked_on_bridge | Netherlands: crashes within 100 m for which the police recorded bridge or viaduct | crashes | 0% | 100% | 0% |
| complex_id | cluster_id of the group of neighbouring bridges that belong together: the lowest cluster_id of the group, or the own cluster_id when there is no group. Netherlands: same complex code of Rijkswaterstaat and outlines at most 15 m apart. Belgium (Flanders): outlines at most 10 m apart that run in the same direction (within 20 degrees) and share a street or a road number, or that touch end to end. Germany: clusters with the same structure number, without parts whose position is doubtful. Two German carriageways with two structure numbers are not joined. Count the different values of complex_id to count crossings instead of decks |  | 100% | 100% | 100% |
| nearest_count_road | Number of the road of that place, as on signs |  | 35% | 57% | 26% |
| nearest_count_heavy_per_day | Heavy vehicles per day in the same year and for the same directions, counted. The definition of heavy differs between the sources, see heavy_definition in traffic_per_year | vehicles per day | 24% | 55% | 25% |
| nearest_count_vehicles_per_day_both | Vehicles per day of both directions, where the opposite direction is counted too. This field can be compared between the countries | vehicles per day | 26% | 30% | 26% |
| mass_limit_sign_distance_m | Distance from the centre of the bridge to the sign with this limit of the mass, in metres. Of two signs with the same limit the nearer one | m | 8% | 5% | 0% |
| mass_limit_sign_road | Road number, or the street, of that sign. Empty where the road of the sign is not certain |  | 5% | 5% | 0% |
| mass_limit_sign_manager | Manager of that sign |  | 8% | 5% | 0% |
| height_limit_sign_distance_m | Distance from the centre of the bridge to the sign with this limit of the height, in metres. Of two signs with the same limit the nearer one | m | 8% | 6% | 0% |
| height_limit_sign_road | Road number, or the street, of that sign. Empty where the road of the sign is not certain |  | 5% | 6% | 0% |
| height_limit_sign_manager | Manager of that sign |  | 8% | 6% | 0% |
| last_works_status | Status of these works in the register: executed, under way, planned, listed as project; Netherlands: period over. Planned means that the register was not updated after the first day, so it is not certain that they took place | class | 21% | 1% | 0% |
| works_inspection | Of works_on_structure: works that look at the structure or clean it and do not change it. The class of the source is measurement or inspection, or cleaning, or the description names nothing else (Belgium). The Dutch feed has no such class | number | 100% | 100% | 0% |
| last_inspection_works | First day of the newest inspection, measurement or cleaning of the structure in the register of works. It is not the date of a main inspection, see last_inspection | date | 17% | 0% | 0% |
| over_waterway | yes when a waterway register has the bridge (Rijkswaterstaat for the three countries, De Vlaamse Waterweg). Empty does not mean that there is no water below | class | 14% | 51% | 4% |
| movable | yes when a source describes a movable part, no when the sources describe only fixed ones. Empty when no source says it | class | 14% | 52% | 4% |
| area_m2 | Area in plan in square metres, sum of the parts. Belgium and Netherlands: area of the outlines. Germany: area of the source | m2 | 96% | 51% | 96% |
| place | Netherlands: place in the waterway register |  | 0% | 51% | 0% |
| manager | Netherlands: manager, see the table bridges |  | 0% | 48% | 0% |
| manager_code | Netherlands: code of the manager, see the table bridges | class | 0% | 51% | 0% |
| file_office | Germany: office that keeps the file of the bridge. It is not the owner |  | 0% | 0% | 96% |
| description | Netherlands: text of the source on the structure, in Dutch |  | 0% | 26% | 0% |
| road_manager | Belgium (Flanders): manager of the highest-ranking road that meets the outline. It is not always the manager of the bridge |  | 91% | 0% | 0% |
| road_class | Belgium (Flanders): class of the highest-ranking road that meets the outline, over or under the bridge | class | 77% | 0% | 0% |
| road_types_at_bridge | Belgium (Flanders): types of the roads that meet the outline, the type with most metres first |  | 91% | 0% | 0% |
| road_on_class | Germany: see the table bridges. Of several parts the first that has a value | class | 0% | 0% | 94% |
| road_under_class | Germany: see the table bridges. Of several parts the first that has a value | class | 0% | 0% | 65% |
| crosses_from_name | Germany: see the table bridges. Of several parts the first that has a value | class | 0% | 0% | 21% |
| district | Germany: see the table bridges. Of several parts the first that has a value |  | 0% | 0% | 96% |
| maintenance_depot | Germany: see the table bridges. Of several parts the first that has a value |  | 0% | 0% | 96% |
| type_class | Germany: see the table bridges. Of several parts that of the longest | class | 0% | 0% | 96% |
| superstructure_material | Germany: see the table bridges. Of several parts that of the longest | class | 0% | 0% | 96% |
| spans | Germany: see the table bridges. Of several parts that of the longest | number | 0% | 0% | 44% |
| mean_span_m | Germany: see the table bridges. Of several parts that of the longest | m | 0% | 0% | 44% |
| year_substructure | Germany: see the table bridges. Of several parts that of the longest | year | 0% | 0% | 96% |
| federal_road_position | Germany: see the table bridges. Of several parts that of the longest | class | 0% | 0% | 96% |
| federal_road_kind | Germany: see the table bridges. Of several parts that of the longest | class | 0% | 0% | 96% |
| network_section | Germany: see the table bridges. Of several parts that of the longest |  | 0% | 0% | 96% |
| station_m | Germany: see the table bridges. Of several parts that of the longest | m | 0% | 0% | 96% |
| priority_network | Germany: yes when at least one part lies in the priority network | class | 0% | 0% | 13% |
| on_bast_list | Germany: yes when at least one part is on the list of BASt | class | 0% | 0% | 3% |
| position_doubtful | Germany: yes when the place of at least one part is doubtful, see the table bridges | class | 0% | 0% | 0% |
| load_index_source | Germany: all texts of the source in the field of the Traglastindex among the parts. It explains an empty load_index: kZN, GR, >GR or * in place of a class | class | 0% | 0% | 93% |
| runs_beside | Germany: roads that run beside the structure |  | 0% | 0% | 3% |
| owner_code | Owner as the source writes it, see the table bridges | class | 1% | 50% | 0% |
| doubt | A mark where this may not be a bridge that exists: outline under 10 m2 (all outlines together, Netherlands 126), or perhaps demolished, by its name (Belgium 1) | class | 0% | 2% | 0% |
| crash_years | Number of years that the crash fields of this row add up: 9 in Belgium (2017 to 2025), 10 in the Netherlands (2016 to 2025), and in Germany 9, but 8 in Berlin (from 2018), 7 in North Rhine-Westphalia and Thuringia (from 2019) and 6 in Mecklenburg-Vorpommern (from 2020). Divide by it before you compare bridges | year | 100% | 100% | 100% |
| road_km | Numbered road and its kilometre at the bridge. Belgium (Flanders): nearest kilometre post within 150 m for each road number that meets the outline (posts of ramps, which have a scale of their own, only where the road has no others). Netherlands: kilometre of the structure in the register of the state roads. The kilometre belongs to the road, which can run over or under the bridge |  | 36% | 31% | 0% |
| value_sources | Source of each value where more than one list of bridges holds the bridge, for example "rws_fis_bridges: name, crosses; rws_kerngis_structures: owner, year_built". Empty where one list gives all values; its name is then in sources. The area is a sum over the outlines or parts and is not named |  | 10% | 6% | 0% |
| condition_known | Flanders: what the lists of the administration tell about the condition: class of 2026 (the structure is on the list of poor and very poor structures); class of 2022; class of 2020 only; structure linked, no class; no structure linked. The last value does not mean that the condition is good: 125 of the 232 poor structures of 2026 could not be linked to a bridge, and the lists hold only the structures of the Flemish administration. Empty for Wallonia and Brussels, which the lists do not cover | class | 97% | 0% | 0% |
| condition_class_2020 | Flanders: class of the linked structure in the list of April 2020, 1 good to 4 very poor, see bridge_condition | class | 10% | 0% | 0% |
| condition_class_2022 | Flanders: class in the list of West Flanders of 2022, 1 good to 5 very poor | class | 3% | 0% | 0% |
| condition_class_2026 | Flanders: 4 poor or 5 very poor in the list of April 2026. Empty: the linked structure is not on that list, or no structure is linked | class | 2% | 0% | 0% |
| last_inspection_date | Flanders: full date of that inspection. The German source gives only the year | date | 10% | 0% | 0% |
| works_2026 | Flanders: works planned in the list of April 2026 | class | 2% | 0% | 0% |
| action_2025 | Flanders: action in the list of priority structures of 31 December 2025 | class | 0% | 0% | 0% |
| restriction_2025 | Flanders: restriction in the text of the list of 31 December 2025 |  | 0% | 0% | 0% |
| restriction_2026 | Flanders: restriction in the list of April 2026 |  | 0% | 0% | 0% |
| condition_link | Flanders: how the structure of the condition lists was linked to this bridge, with the values of the field link of bridge_condition. The links by road number, municipality and street are weaker than the others | class | 10% | 0% | 0% |
| road_above | Flanders: road on the bridge according to the linked structure of the condition lists: a road number, municipal road, waterway or railway |  | 10% | 0% | 0% |
| road_below | Flanders: what runs under the bridge according to the linked structure: a road number, municipal road, waterway or railway |  | 10% | 0% | 0% |
| closure_records | Flanders: number of records in bridge_closures for this bridge, with closures of which the date is not known | number | 0% | 0% | 0% |
| next_closure | Flanders: closure that the owner has announced, in short, from bridge_closures |  | 0% | 0% | 0% |
| speed_limits_at_bridge | Flanders: speed limits in km/h of the roads that meet the outline, first the numbered roads, for example "A13 120; Nederstraat 70". Two limits on one road are written 70/50. A road without number and name has its type in place of a name. The text does not say which road runs over and which under the bridge. Limits that are marked as not plausible in road_segments are left out  |  | 74% | 0% | 0% |
| road_on | Netherlands: state road on the bridge. A bridge or viaduct in the road, in the register of the state roads (table structures), lies within 30 m of the centre. Germany: see carries. Left empty for 116 bridges where the register gives the same road number on and under the bridge |  | 0% | 17% | 0% |
| road_under | Netherlands: state road under the bridge, found in the same way from the structures over the road. Germany: see crosses |  | 0% | 16% | 0% |
| year_built_other_list | Netherlands: year of construction in the list of the province of Zuid-Holland, for a bridge within 25 m whose name does not contradict. It is kept apart from year_built because the two can differ by many years | year | 0% | 2% | 0% |
| owner_other_list | Netherlands: owner in the list of the province of Zuid-Holland |  | 0% | 2% | 0% |
| transport_mass_rule | Netherlands: rule for exceptional transport in the list of the province of Zuid-Holland. It is not the capacity of the bridge | class | 0% | 1% | 0% |
| road_count_site | Counting place on a road over or under the bridge, by the road number, at most 2 km from the centre. A road on the bridge goes before one under it, a year from 2022 on before an older one, then the nearer place. Between the place and the bridge there can be a junction. Roads of which only a slip road meets the bridge are left out. Empty when there is none |  | 21% | 30% | 31% |
| road_count_road | Number of the road of that place, as on signs |  | 21% | 30% | 31% |
| road_count_position | Where this road runs: on the bridge; under the bridge; on or under, not known (Flanders, where only the condition lists tell it). Netherlands: from the register of the state roads. Germany: from carries and crosses | class | 21% | 30% | 31% |
| road_count_m | Distance from the centre of the bridge to that place in metres, in a straight line | m | 21% | 30% | 31% |
| road_count_year | Year of the volume | year | 21% | 30% | 31% |
| road_count_vehicles_per_day | Motor vehicles per day in the last year with a plausible volume, from traffic_per_year, for the directions in road_count_directions. This can be the road under the bridge, whose traffic does not load it: read road_count_position first | vehicles per day | 21% | 30% | 31% |
| road_count_heavy_per_day | Heavy vehicles per day in the same year, counted. This can be the road under the bridge: read road_count_position first. Empty where the place does not count them | vehicles per day | 17% | 30% | 29% |
| road_count_directions | one or both: the directions that the volume holds | class | 21% | 30% | 31% |
| road_count_vehicles_per_day_both | Vehicles per day of both directions, where the opposite direction is counted too | vehicles per day | 16% | 15% | 31% |
| road_label | Numbers of the roads at the bridge in one spelling (A13; N19), the same as road_label in the other tables. Belgium: from road_numbers, so the roads over and under the bridge; Germany: from carries, so the road on the bridge. Netherlands: from road_on and road_under, so only at the 2,214 bridges on or over a state road |  | 38% | 31% | 78% |

### bridge_members_<country>

Key: cluster_id, table, record_id.

| Field | Meaning | Unit | BE | NL | DE |
|---|---|---|---|---|---|
| cluster_id | Key of the bridge |  | 100% | 100% | 100% |
| theme | Theme of the record. New in version 1.8.0: condition (bridge_condition) and closure (bridge_closures), Belgium | class | 100% | 100% | 100% |
| table | Table of the record | class | 100% | 100% | 100% |
| record_id | Key of the record in that table. The keys of links are numbers that repeat between countries: use the file links of the same country |  | 100% | 100% | 100% |
| relation | Rule by which the record was attached. Links of the traffic model: within 40 m (the middle of the link); line within 40 m, along the outline (at least half of the link, or of the length of the outline, lies inside the outline); line within 20 m, class of the road fits (Germany, where no outline is known); line within 10 m (no outline and no class of the road). On bridges with an outline the last two limits were right for about nine of ten links. All rules are in the README | class | 100% | 100% | 100% |
| distance_m | Distance in metres. 0 for the own record and for German parts with the same identifier (not measured). Dutch outlines joined by a code or as a deck: to the nearest other outline of the cluster. Records attached by their point: to the outline or to the record that the relation names. Links attached by their line: from the centre of the bridge to the line. Empty for detour lines, structures of the condition lists and dated closures | m | 79% | 99% | 100% |

### works_sites_<country>

Key: cluster_id.

| Field | Meaning | Unit | BE |
|---|---|---|---|
| cluster_id | Key: WS-BE-<number> |  | 100% |
| site_key | Key of the site in the table works |  | 100% |
| country | BE, NL or DE |  | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv |  | 100% |
| road | Road number of the first record |  | 2% |
| kinds | Kinds of the works | class | 100% |
| owner | Owner of the first record; AWV where a record of AWV is in the site |  | 100% |
| start | Start of the first period | date and time | 100% |
| end | End of the last period | date and time | 100% |
| periods | Number of records with a closed carriageway, closed lanes or narrowed lanes. A period that AWV and GIPOD both hold counts twice, see days_in_works | number | 100% |
| days_max | Length of the longest period in days of 24 hours | day | 100% |
| closures | Closures of the periods | class | 100% |
| sources | Sources of the periods, keys of CATALOGUE.csv |  | 100% |
| lon | Longitude of the first record, WGS 84. See spread_m | degree (WGS 84) | 100% |
| lat | Latitude of the first record, WGS 84. See spread_m | degree (WGS 84) | 100% |
| detour_lines | Detour lines of the site in the table detours | number | 100% |
| closure_strongest | Largest effect in any of the periods, also when that period lasted only an hour. It is not the effect on all days_in_works. Order: full carriageway, closed except local traffic, one direction closed, lanes, narrowed lanes | class | 100% |
| spread_m | Largest distance between the points of the periods in metres, 0 for one period. Above 1,000 m (2,592 sites) the site is a contract with several places, and lon and lat stand for the first one only | m | 100% |
| same_as_site | site_key of an earlier site with exactly the same periods, closures and outlines (1,108 sites). Leave these rows out when you count sites |  | 0% |
| days_in_works | Days of 24 hours in the periods of all kinds of closure together, in local time. A period is reserved time. Periods that overlap count once | day | 100% |
| single_road | Road number when all periods of the site lie on one road: the road of the source or, for GIPOD, the road at the place |  | 12% |
| single_direction | Direction when all periods of AWV in the site have the same one: ascending, descending or both | class | 1% |
| period_doubtful | Why the period cannot be used as it stands: end before start; end is a placeholder (2099 or 9999); start outside 2000 to 2035; end after 2060; longer than ten years. Empty: nothing found. The dates themselves stay as the source gives them. Here for the first start and the last end of the site | class | 0% |

### roads_<country>

Key: cluster_id.

| Field | Meaning | Unit | BE | NL | DE |
|---|---|---|---|---|---|
| cluster_id | Key: RD-<country>-<road> |  | 100% | 100% | 100% |
| country | BE, NL or DE |  | 100% | 100% | 100% |
| road | Road number. Netherlands: national or provincial, then the number |  | 100% | 100% | 100% |
| length_km | Length of the road in the register of AWV, the longer of the two directions, without ramps and link roads. Empty for 256 numbers that are only ramps or link roads | km | 69% | 0% | 0% |
| crashes_injury | Crashes with injured or killed persons on the road. Belgium: crashes within 30 m of the axis of the road; Netherlands: road number recorded by the source | crashes | 100% | 100% | 0% |
| crashes_fatal | Fatal crashes among them | crashes | 100% | 100% | 0% |
| crashes_wet | Injury crashes on a wet surface | crashes | 100% | 100% | 0% |
| works_pavement | Works on the pavement, executed or under way | number | 100% | 0% | 0% |
| works_structure | Works on structures. Belgium: executed or under way; Germany: in the list of current works | number | 100% | 0% | 0% |
| works_full_closure | Works with a closed carriageway, executed or under way | number | 100% | 0% | 0% |
| last_pavement_renewal | Latest start of a construction, renewal or structural maintenance of the pavement, up to 22 December 2026 | date | 66% | 0% | 0% |
| bridges | Bridges on, over or under the road. Germany: bridges that carry the road, parts of one structure counted once | number | 100% | 0% | 100% |
| count_sites | Counting places with a volume per day | number | 100% | 100% | 100% |
| volume_median | Median over the counting places of the latest plausible volume per day in both directions. A count of one direction is doubled. The places of one road can have different years, in Belgium from 2008 to 2026; for places of the Verkeerscentrum it is the volume of the last month | vehicles per day | 18% | 48% | 81% |
| volume_last_year | Latest year among these volumes | year | 18% | 48% | 81% |
| asphalt_share_2019 | Share of asphalt in the length with a known surface, archive of 2019 | share, 0 to 1 | 83% | 0% | 0% |
| label | Road number as written on signs. Netherlands: the numbers on the hectometre signs that hold for at least 5% of the length, the longest first (national 007 is A7, N7; national 835 is N35) |  | 100% | 100% | 100% |
| crashes_per_km_year | crashes_injury per kilometre (length_km) and year, 2017 to 2025, for roads of 0.5 km or longer. Crashes on ramps are in the number. Crashes without a place are not: 17% in 2017 to 2021 and 5% from 2022. The error can go both ways | crashes per km and year | 59% | 0% | 0% |
| speed_limit_main | Speed limit of the longest part of the road, in km/h, without limits that are not plausible | km/h | 94% | 98% | 0% |
| cycle_path_km | Flanders: length of the cycle paths along the road, both sides added, in km | km | 66% | 0% | 0% |
| cycle_path_width_median | Flanders: median width of these cycle paths in metres | m | 66% | 0% | 0% |
| safety_barrier_km | Flanders: length of the safety barriers of the inventory of AWV, in km | km | 53% | 0% | 0% |
| route_120t_km | Flanders: length of its segments in the network for exceptional transport of 120 t, in km | km | 21% | 0% | 0% |
| crashes_damage_only | Netherlands: crashes with damage only | crashes | 0% | 100% | 0% |
| crashes_marked_on_bridge | Netherlands: crashes for which the police recorded bridge or viaduct | crashes | 0% | 100% | 0% |
| crashes_marked_road_works | Netherlands: crashes for which road works were recorded | crashes | 0% | 100% | 0% |
| crashes_on_porous_asphalt | Netherlands: crashes for which the police recorded porous asphalt | crashes | 0% | 100% | 0% |
| road_width_median | Netherlands: median width of its segments in metres | m | 0% | 98% | 0% |
| bridges_condition_3_0_or_worse | Germany: bridges with a condition mark of 3.0 or worse | number | 0% | 0% | 100% |
| bridges_load_index_4_or_5 | Germany: bridges with Traglastindex IV or V | number | 0% | 0% | 100% |
| bridges_restricted | Germany: bridges with a recorded restriction | number | 0% | 0% | 100% |
| mean_condition | Germany: mean of the condition marks. Bridges of all sizes count alike | mark, 1.0 to 4.0 | 0% | 0% | 100% |
| works_current | Germany: records in the list of current works. Empty in the files, because that source (autobahn_api) is not part of them | number | 0% | 0% | 0% |
| length_with_ramps_km | The same with the ramps and link roads that carry the number. Up to version 1.4.0 this was length_km | km | 100% | 0% | 0% |
| road_label | One spelling of the road number, the same in every table: search and join roads by this field. Belgium: as on the signs (N80, A13, N12g; ring roads with an index R1-1). Germany: A45, B1, K7(SI). Netherlands: the number alone (2 for the A2, 207 for the N207), because the letter differs between the sources; three numbers of the road register that a provincial road elsewhere has too read state road 708, state road 783 and state road 835 (a part of the N35). Made in this dataset from the field road. Empty where the source gives no road or something else than a number |  | 100% | 100% | 100% |

### bridge_segments_<country>

Key: bridge_id, segment_id.

| Field | Meaning | Unit | BE |
|---|---|---|---|
| bridge_id | Outline in the table bridges |  | 100% |
| cluster_id | Bridge in clusters/bridges_BE.parquet |  | 100% |
| segment_id | Key of the segment, the same as in road_segments |  | 100% |
| metres_inside | Metres of the segment inside the outline | m | 100% |
| road_type | Type of the road: motorway, separate carriageways, single carriageway, slip road, foot or cycle path, and others | class | 100% |
| street | Name of the street, by the road register |  | 57% |
| road_class | Class of the road in the register | class | 81% |
| road_manager | Manager of the road |  | 100% |
| in_road_segments | yes when road_segments has the segment (9,419 pairs). The other segments are mostly foot and cycle paths, which that table leaves out | class | 100% |

## noncommercial

Files of a source that permits the use of its figures only when the use is neither commercial nor advertising (noncommercial/README.md). They are in no other table and in no cluster.

### wallonia_section_volumes

One row per section, direction and year (2024, 2025) of the regional roads and motorways of Wallonia, with the vehicles per day. Rows: 23,945. Key: volume_id.

| Field | Meaning | Unit | BE |
|---|---|---|---|
| volume_id | Key: BE-W, the number of the section in the source and the year. 14 sections of 2024 have no number in the source and carry x and a running number |  | 100% |
| country | BE, NL or DE |  | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Empty for the sections without a place |  | 82% |
| section_key | Number of the section in the source |  | 100% |
| road | Road number as the kilometre posts write it (N63) |  | 100% |
| road_code | Road number of the source (N063000) |  | 100% |
| direction | Direction of travel on the kilometre scale of the road | class | 100% |
| directions | one: each direction is a section of its own | class | 100% |
| year | Year | year | 100% |
| from_km | Start on the kilometre scale of the road | km | 100% |
| to_km | End on the kilometre scale of the road | km | 100% |
| length_m | Length in metres. 2024: difference of the two kilometres | m | 100% |
| vehicles_per_day | Vehicles per day, light and heavy together, mean of all days | vehicles per day | 100% |
| light_per_day | Light vehicles per day (VL) | vehicles per day | 100% |
| heavy_per_day | Heavy vehicles per day (PL) | vehicles per day | 100% |
| toll_trucks_per_day | Vehicles with the box of the truck toll per day (OBU). The source does not say whether they are a part of the heavy vehicles. 2025 only | vehicles per day | 50% |
| months_with_value | 2025: number of months with a value, over which the yearly mean is taken | month | 50% |
| method | How the value was obtained, as far as the source says it | class | 100% |
| lon | Longitude of the middle of the section, set between the kilometre posts of the table reference_points, WGS 84 | degree (WGS 84) | 82% |
| lat | Latitude of the middle of the section, WGS 84 | degree (WGS 84) | 82% |
| source_id | Key of CATALOGUE.csv |  | 100% |
| comparable_with | The values with which a value can be compared: those of the same year only, because the two workbooks of the source differ in level | class | 100% |

### wallonia_section_volumes_month_2025

The same sections per month of 2025. Rows: 144,060. Key: volume_id, month.

| Field | Meaning | Unit | BE |
|---|---|---|---|
| volume_id | Key: BE-W, the number of the section in the source and the year. 14 sections of 2024 have no number in the source and carry x and a running number |  | 100% |
| year | Year | year | 100% |
| month | Month |  | 100% |
| light_per_day | Light vehicles per day (VL) | vehicles per day | 100% |
| heavy_per_day | Heavy vehicles per day (PL) | vehicles per day | 100% |
| toll_trucks_per_day | Vehicles with the box of the truck toll per day (OBU). The source does not say whether they are a part of the heavy vehicles. 2025 only | vehicles per day | 100% |
| vehicles_per_day | Vehicles per day, light and heavy together, mean of all days | vehicles per day | 100% |

## regions

Two CSV files in data/. The region of a record is the field nuts3 of its table.

| File | Content | Rows |
|---|---|---|
| regions.csv | One row per region of NUTS 2024 level 3 | 484 |
| region_groups.csv | One row per country and per area of NUTS levels 1 and 2, with the totals of its level 3 regions | 87 |

| Field | Meaning | File |
|---|---|---|
| nuts3, region | Code and name of the region of level 3 | regions.csv |
| nuts2, nuts2_name, nuts1, nuts1_name | Code and name of the province or government region (level 2) and of the region, group of provinces or state (level 1) | regions.csv |
| code, level, name | Code, NUTS level (0 country, 1, 2) and name of the area | region_groups.csv |
| part_of | Code of the next larger area | region_groups.csv |
| search_words | English and other common names, separated by a semicolon. An aid for the search, not official names | region_groups.csv |
| nuts3_regions | Number of level 3 regions in the area | region_groups.csv |
| country | BE, NL or DE | both |
| lon_min, lat_min, lon_max, lat_max | Bounding box, WGS 84 | both |
| area_km2 | Area in square kilometres | both |
| bridges, works, crashes, count_sites, limit_signs, dangerous_points, pavement_surface, detours, links, safety_measures, road_segments, transport_routes, cycle_paths, road_features, structures, reference_points, cycle_path_condition, section_volumes, pavement_works, bridge_condition, bridge_closures, traffic_signs, road_stretches, street_counts | Rows of each table with this region | both |
| crashes_injury, crashes_fatal, crash_first_year | Crashes with injuries, fatal crashes, first year of the crash table | both |
| bridge_clusters, other_structures, bridges_with_condition, bridges_restricted_or_closed | Bridges and other structures of the cluster files, bridges with a condition mark, bridges with a restriction or closed | both |

Names: Eurostat GISCO, NUTS 2024.
