# Data dictionary

Every table has one Parquet file per country in data/<table>/. Empty cells mean that the source gives no value. The share of filled cells is given per country.

## bridges

One row per record of a source: a bridge, a part of a bridge or another structure (tunnel, underpass, culvert, noise barrier, wildlife crossing). Records of the same bridge have the same cluster in clusters/. 796 parts of the German files have no coordinates. 37 of them are attached to the cluster of their structure number; the other 759 are in no cluster. Rows: BE 6,388, NL 9,553, DE 54,549. Key: bridge_id.

| Field | Meaning | BE | NL | DE |
|---|---|---|---|---|
| bridge_id | Key. Outlines of KernGIS have the identifier of the source. Where the source gives none or uses it for more than one outline, the number of the outline in the layer follows (NL-K-F45969, NL-K2102341503-F5924) | 100% | 100% | 100% |
| country | BE, NL or DE | 100% | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% | 99% |
| municipality | Municipality. Germany: place in words as in the source, for example a district | 87% | 38% | 96% |
| name | Name in the source language. Empty where the source has only a placeholder such as "naam onbekend" | 14% | 94% | 100% |
| structure_kind | Kind of structure as the source gives it: by its type, its function, the road on top or, for the waterway register and a part of KernGIS, by the words of its name and note. Classes: road bridge, movable road bridge, bridge over a waterway, movable bridge over a waterway (kind of traffic not given), rail bridge, foot or cycle bridge, bridge at a road, bridge (kind not given), pipe culvert (Germany: a bridge of the federal statistics that is built as a pipe), canal bridge, underpass, tunnel, wildlife crossing, noise barrier. A bridge for road and rail together is a road bridge | 100% | 100% | 100% |
| carries | Road on the structure | 0% | 0% | 93% |
| crosses | Road, water or railway under the structure | 13% | 41% | 70% |
| roads_at_bridge | Flanders: street names that meet the outline of the bridge in plan, over or under it | 62% | 0% | 0% |
| road_numbers | Flanders: numbers of regional roads and motorways that meet the outline | 34% | 0% | 0% |
| road_class | Class of the main road | 66% | 0% | 0% |
| road_manager | Manager of the main road | 78% | 0% | 0% |
| owner | Owner or manager | 1% | 61% | 96% |
| design | Structural type, source language. Germany: text of the older layer of BASt, or of the csv file of March 2026 where the older layer has none or names another type (352 parts) | 0% | 0% | 97% |
| material | Main material | 0% | 0% | 97% |
| year_built | Year of construction | 0% | 51% | 97% |
| length_m | Length in metres | 1% | 1% | 97% |
| width_m | Width in metres. Germany: from the csv file of BASt, which has the decimal sign. For 820 parts the width differs by more than 31% from area divided by length; the values are those of the source | 1% | 1% | 97% |
| area_m2 | Area in square metres | 86% | 58% | 97% |
| condition_value | Condition mark of the source. Only comparable within one scale. Germany: Zustandsnote, 1.0 (very good) to 4.0 (insufficient), state of March 2026 | 1% | 0% | 97% |
| condition_text | Condition in words | 1% | 0% | 0% |
| condition_scale | Scale of the mark | 1% | 0% | 97% |
| last_inspection | Year of the last main inspection. Germany: from an older state of the same statistics (inspections up to 2025), so it can be older than the inspection on which the mark rests | 0% | 0% | 96% |
| load_index | Germany: Traglastindex I to V, V is the largest gap to the required load level. A traffic restriction lowers the required level: 18% of the parts with index I have a restriction for heavy traffic, against 1.5% with index III. Index I alone does not show a strong bridge. Empty when the source gives no index from I to V, see load_index_source | 0% | 0% | 89% |
| service_state | State of service | 0% | 0% | 97% |
| restriction | Restriction for traffic | 0% | 1% | 6% |
| strengthening | Germany: state of recalculation and strengthening | 0% | 0% | 13% |
| increased_inspection | Netherlands: yes when the structure is under increased inspection. Read from all maps of the source | 0% | 1% | 0% |
| deferred_works | Netherlands: yes when works are deferred. Read from all maps of the source | 0% | 2% | 0% |
| planned_works | Planned works. Netherlands: renewal or maintenance, read from all maps of the source. Belgium: on the list of fixed bridges of the regional programme | 1% | 1% | 0% |
| source_id | Key of CATALOGUE.csv | 100% | 100% | 100% |
| source_key | Identifier in the source | 100% | 99% | 100% |
| group_key | Structures with the same value are parts of one bridge (Germany: structure number) | 86% | 0% | 97% |
| lon | Longitude, WGS 84 | 100% | 100% | 99% |
| lat | Latitude, WGS 84 | 100% | 100% | 99% |
| structure_code | Code of the structure at its owner. Netherlands: code of Rijkswaterstaat (map sheet, complex, object), the same in KernGIS and in the state of the infrastructure; the first seven characters name the complex. Germany: structure number (Bauwerksnummer), shared by the parts. Empty where the source has none | 0% | 57% | 97% |
| load_index_source | Germany: the text of the source in the field of the Traglastindex. Beside I to V it has kZN (1,700 parts), GR (807), * (376) and >GR (89). The sign - of the source (about 1,470 parts) is left empty. The files do not explain these codes. GR stands mostly at foot and cycle bridges | 0% | 0% | 94% |
| runs_beside | Germany: road that runs beside the structure. The source marks it with the prefix E, so the structure does not carry it | 0% | 0% | 3% |
| movable | yes when the source describes a movable bridge, no when it describes a fixed one. Empty when the source does not say. It keeps this property for rail, foot and cycle bridges | 13% | 41% | 3% |
| position_doubtful | Germany: yes when the place of the part in the source is too far from the other parts of its structure number: more than 500 m and more than the lengths of the parts can explain (35 parts of 18 numbers), or when it lies more than 25 km from the sheet of the map 1:25,000 that the first four digits of the number name (4 parts) | 0% | 0% | 0% |
| source_status | Netherlands, state of the infrastructure: "finished" and the date where the source marks the measure as finished. The source keeps these structures on its maps, so the fields on deferred works and inspection can be out of date for them (6 records) | 0% | 0% | 0% |
| record_note | Remark on the record: no identifier in the source, identifier used more than once, or a German part that stands in only one of the two files of BASt | 0% | 1% | 1% |

## works

One row per work, road and period. Rows: BE 752,876, NL 9,231, DE 0. Key: work_id.

| Field | Meaning | BE | NL | DE |
|---|---|---|---|---|
| work_id | Key | 100% | 100% |  |
| country | BE, NL or DE | 100% | 100% |  |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% |  |
| road | Road number of the source. Empty for GIPOD, and for the Netherlands, where the feed names roads on its detour records only | 6% | 0% |  |
| place | Place in words. Filled only with the source autobahn_api, which is not in the files | 0% | 0% |  |
| kind | Kind of the object, from the type that the source gives. For AWV the type is often Andere (other) or a list of every object of the contract. Records of GIPOD have the value event (42,932 events on the road) or other, because the file read from the event stream holds no text. safety measure: projects of Wallonia for the safety of a road. In the Netherlands 1,051 of the 1,082 records with the cause Herinrichting / onderhoud van Weg (redesign or maintenance of a road) have the value other. See kind_from_text | 100% | 100% |  |
| action | Kind of works | 100% | 100% |  |
| source_type | Type in the source language | 100% | 95% |  |
| description | Description in the source language. Names of persons, telephone numbers, e-mail addresses and logins are taken out by rule and read [removed] | 7% | 95% |  |
| owner | Owner or manager. GIPOD: the organisation that registered the record | 100% | 100% |  |
| start | Start of the period. AWV: local time. GIPOD and the Netherlands: UTC, 60 minutes earlier than local time in winter and 120 minutes in summer. A GIPOD period from midnight therefore starts at 22:00 or 23:00 of the day before (114,583 records). A GIPOD start before the year 2000 is left out (180 records). 1,689 records of AWV have no dates | 100% | 100% |  |
| end | End of the period, in the time of the field start. Empty for six works of Wallonia that the source gives as going on | 100% | 100% |  |
| date_precision | Meaning and precision of start and end. Values with minute hold local time for AWV and UTC for GIPOD and the Netherlands | 100% | 100% |  |
| status | State of the works. AWV: the state of the whole site, not of the period: executed (Uitgevoerd), under way (InUitvoering) or planned. Planned joins four states: InOpmaak (being drawn up), NietConcreetGepland (no firm date), ConcreetGepland and ConcreetVoorUitvoering (firm date). On 24 December 2026 the period was over in 1,561 of the 2,954 planned and in 2,302 of the 2,628 under way records of AWV: compare end with the date of use. Cancelled works of AWV (23,777 source records of 6,394 sites) are not in the table. GIPOD and the Netherlands: computed from the dates on 22 December 2026; period over when the end lies before that day, no dates when a GIPOD record has neither start nor end. Wallonia: listed as project, because the source gives no state | 100% | 100% |  |
| closure | Largest effect on motor traffic that the source records. full carriageway; closed except local traffic; one direction closed; lanes (one or more lanes closed, or alternating traffic); narrowed lanes (lanes are narrower and none is closed); slip road closed (entry, exit or connecting road); closed to goods vehicles (goods vehicles, buses or other heavy vehicles only); cycle path closed (cyclists and mopeds only, in a few records also agricultural vehicles); no carriageway lane (only the hard shoulder, verge, cycle path or another part is occupied); unknown. On a road with separate carriageways a closed carriageway can mean one direction. AWV: from the parts of the road that are occupied, see lanes_open, and where none is named from the measure, see closure_basis. Netherlands: see closure_basis | 100% | 100% |  |
| detour | yes when the source records a detour. See detour_for for the road users | 100% | 100% |  |
| mobile | yes for moving works | 7% | 0% |  |
| site_key | Works with the same value belong to one site | 100% | 100% |  |
| gipod_id | Number in GIPOD. AWV gives the number of the parent record. No such number is the number of a GIPOD record in this table, but 3,696 of them are the parent of GIPOD records, and these GIPOD records have the site_key of AWV | 99% | 0% |  |
| structure_key | Number of the structure in the source. Wallonia: number in the regional bridge database, which is not in these files | 0% | 0% |  |
| length_m | Length in metres. Parts that lie on each other in several source records are counted once. Two carriageways count as two lines. 0 or empty where the source gives a line of length zero (records of AWV that mark a point) | 7% | 0% |  |
| source_id | Key of CATALOGUE.csv | 100% | 100% |  |
| lon | Longitude, WGS 84 | 100% | 100% |  |
| lat | Latitude, WGS 84 | 100% | 100% |  |
| wkt | Line or outline in WGS 84, simplified by up to 5 m | 99% | 0% |  |
| closure_basis | Netherlands: where the closure was read: management record (the feed names the measure, the vehicles and the carriageway), warning text (only the text for road users says it) or both. AWV: measure only, where the record names no part of the road and the class comes from the measure (alternating traffic or narrowed lanes). Empty when the closure is unknown and for the other sources | 0% | 68% |  |
| lanes_open | AWV: number of lanes that stay open for traffic as the source states it, the lowest number when a row joins several source records. Also given for 2,317 records with a closed carriageway, for example when traffic uses the other carriageway. The source does not say whether the number is per direction | 3% | 0% |  |
| detour_for | Road users for whom the detour is meant: all road users, motor vehicles, goods vehicles, cyclists, pedestrians. 831 detours of AWV and 536 of the Netherlands are for cyclists or pedestrians only. Netherlands: all road users when the feed names no vehicle | 2% | 45% |  |
| status_source | State in the words of the source. Netherlands: 182 records have the state initial or alignmentFinished, before publication. GIPOD: only records with the state Gevalideerd (validated) were read | 100% | 100% |  |
| kind_from_text | Class read from the words of the record, where they name another class than kind: pavement, structure, road equipment and roadside, or cycle path. AWV: from description; Netherlands: from source_type. Empty when the words name no class, several classes or the class in kind. In a sample of 60 records, not used to write the rule, 57 were right (one reader) | 1% | 3% |  |
| periods | GIPOD and the Netherlands: number of periods between start and end, as far as the source gives it. With more than one (1,852 records of GIPOD, 995 of the Netherlands) start and end are the outer limits, and the works do not last all the time between them | 93% | 75% |  |

## crashes

One row per crash. Belgium and Germany: crashes with injured or killed persons. Netherlands: all registered crashes, including damage only. Rows: BE 326,515, NL 1,237,603, DE 2,219,353. Key: crash_id.

| Field | Meaning | BE | NL | DE |
|---|---|---|---|---|
| crash_id | Key. Belgium and Germany: the number of the row in the file of the source, so the key can change when the holder publishes a new file. Do not use it to join two versions | 100% | 100% | 100% |
| country | BE, NL or DE | 100% | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% | 100% |
| municipality_code | Code of the municipality in the source | 100% | 100% | 100% |
| municipality | Municipality | 100% | 100% | 0% |
| year | Year | 100% | 100% | 100% |
| month | Month | 100% | 0% | 100% |
| weekday | 1 Monday to 7 Sunday | 100% | 0% | 100% |
| hour | Hour, 0 to 23. Empty when the source gives no hour | 100% | 0% | 100% |
| severity | Class of the crash by its most severe consequence, as coded by the source. Belgium: fatal joins the codes 1 (killed) and 2 (fatally injured), serious is code 3, slight is code 4; the variable list of Statbel gives no definition of the classes. Germany: categories 1, 2 and 3 of the Unfallatlas (killed, seriously injured, slightly injured); the description of the data set names the most severe consequence as the criterion and leaves the definition of the classes to the web pages of Destatis. Netherlands: fatal (DOD), injury (LET), damage only (UMS); the open file does not split the injuries. The manual of BRON states that the difference between admission to hospital and first aid is no longer reliable since 2019. No source file read here states a period after the crash within which a death counts. Do not compare serious between countries without the definitions of the holders | 100% | 100% | 100% |
| pedestrian | 1 when a pedestrian was involved, 0 when none is among the known road users, empty when no type of road user is known and the type of collision names none. In Belgium and the Netherlands also 1 when the type of collision is one with a pedestrian. Belgium: the source gives the first two road users only | 90% | 76% | 100% |
| bicycle | 1 when a bicycle was involved, 0 when none is among the known road users, empty when no type of road user is known. Belgium: first two road users only | 90% | 76% | 100% |
| motorcycle_moped | 1 when a motorcycle or moped was involved, 0 when none is among the known road users, empty when no type of road user is known. Belgium: first two road users only | 90% | 76% | 100% |
| car | 1 when a passenger car was involved, 0 when none is among the known road users, empty when no type of road user is known. Belgium: first two road users only | 90% | 76% | 100% |
| goods_vehicle | 1 when a goods vehicle was involved, 0 when none is among the known road users, empty when no type of road user is known. Belgium (first two road users only) and the Netherlands: vans included. Germany: goods vehicles as defined by the source (over 3.5 t), not given for 2017 | 90% | 76% | 91% |
| junction | At a junction | 100% | 65% | 0% |
| collision | Type of collision, classes of the source. Netherlands: unknown for 507,497 crashes, most of them with damage only | 100% | 100% | 100% |
| light | Light: day, twilight or dark. The state of the street lights is in the field lighting | 97% | 100% | 100% |
| surface | State of the road surface, or type of the surface layer | 100% | 65% | 100% |
| pavement | Netherlands: type of pavement recorded by the police | 0% | 64% | 0% |
| weather | Belgium: weather, classes of the source. Netherlands: dry, rain, fog, snow or hail, strong gusts; a second class follows after a semicolon | 100% | 64% | 0% |
| built_up | Inside the built-up area | 96% | 66% | 0% |
| road_type | Type of the road | 100% | 28% | 0% |
| speed_limit | Speed limit in km/h | 0% | 85% | 0% |
| on_bridge | Netherlands: 1 when the police recorded bridge or viaduct (code 200 of BRON) | 0% | 100% | 0% |
| in_tunnel | Netherlands: 1 when the police recorded tunnel (code 280 of BRON) | 0% | 100% | 0% |
| road_works | 1 when road works were recorded. Netherlands: work in progress as a special circumstance. Belgium: only when works on the carriageway were the obstacle that was hit, so it does not count all crashes at works; empty when the obstacle was not recorded | 90% | 100% | 0% |
| temporary_closure | Netherlands: 1 when a temporary closure was recorded | 0% | 100% | 0% |
| location_level | What the point stands for. Belgium: coordinates, municipality (a point that the source uses for the whole municipality, see location_note) or none. Germany: coordinates; the file of the source holds only crashes with a place. Netherlands: junction, hectometre post or middle of road segment (these three are the level exact of BRON and were called exact up to version 1.4.0); junction, one of several and hectometre post, one of several (the source could not tell which one and chose one); street and municipality (a road segment or a junction in that street or municipality chosen by the source). The manual of BRON gives an accuracy of 200 m for roads with hectometre posts and no place within a road segment | 100% | 100% | 100% |
| road | Road number. Belgium: regional road or motorway of Flanders whose axis lies within 30 m, added in this dataset; Netherlands: number of the source | 32% | 36% | 0% |
| road_manager_kind | Kind of road manager. Netherlands: other stands for the code T of the source | 32% | 73% | 0% |
| lon | Longitude, WGS 84 | 89% | 100% | 100% |
| lat | Latitude, WGS 84 | 89% | 100% | 100% |
| link_id | Key of links: the nearest link within 30 m. Empty for crashes placed only on a street or a municipality, and for Dutch crashes on the middle of a segment longer than 200 m | 83% | 67% | 95% |
| link_distance_m | Distance to that link in metres | 83% | 67% | 95% |
| road_users_known | Whether the source gives the type of the road users: all, some (at least one is unknown) or none. For the shares of road users leave out the crashes with none: 31,856 in Belgium (all with injury) and 294,163 in the Netherlands (4,484 of them with injury) | 100% | 100% | 100% |
| obstacle | Belgium: the obstacle that was hit, or none. Empty when the source does not record it or gives it as unknown | 90% | 0% | 0% |
| lighting | Street lights on, street lights off or no street lights. Belgium: for crashes in the dark only. Netherlands: for crashes at any time of the day, given by the source for 65% of them. Germany: not in the source | 23% | 65% | 0% |
| accident_type | Germany: type of accident (UTYP1), the conflict that led to the crash. It differs from collision, which is the kind of the first contact. The column PLST of the files of 2023 to 2025 is not in this table | 0% | 0% | 100% |
| place_segment_length_m | Netherlands: length of the road segment on whose middle the crash is placed, in metres. The crash can have happened up to half this length from the point | 0% | 27% | 0% |
| location_note | Belgium: remark on a point that is not the place of the crash | 0% | 0% | 0% |
| place_outside_municipality | Flanders: yes when the point lies more than 500 m outside the municipality of the record, no otherwise. Empty where there are no coordinates, and for Wallonia and Brussels, whose outlines were not at hand | 56% | 0% | 0% |

## count_sites

One row per counting place. A census section of North Rhine-Westphalia that the source gives in several parts has one row per part, with the suffix -2 to -9 and the same values. Rows: BE 5,404, NL 8,719, DE 13,340. Key: site_id.

| Field | Meaning | BE | NL | DE |
|---|---|---|---|---|
| site_id | Key. Sections of INWEVA: NL-I and the number of the section in 2025, or NL-I, the last year of the section and its number in the file of that year. One key joins the years of a section, by the links that the source gives between its yearly networks where at least 80% of the lines agree, and otherwise by side, length (within 10%) and line (90% in common) | 100% | 100% | 100% |
| country | BE, NL or DE | 100% | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% | 100% |
| name | Name in the source language | 65% | 97% | 18% |
| road | Road number of the source. In Zeeland also numbers of water boards and municipalities (4190, 5057). INWEVA: up to 2023 the files give the number without A or N. The letter comes from the road of 2024 or 2025 on the same line, or from the number where only one road has it today; elsewhere the number stands alone | 56% | 97% | 98% |
| direction | Direction in the source | 100% | 100% | 100% |
| lon | Longitude, WGS 84. Counters of BASt and sections of INWEVA: place of the last year | 100% | 100% | 100% |
| lat | Latitude, WGS 84 | 100% | 100% | 100% |
| source_id | Key of CATALOGUE.csv | 100% | 100% | 100% |
| first_year | First year with a value | 100% | 100% | 100% |
| last_year | Last year with a value | 100% | 100% | 100% |
| values | Number of values | 100% | 100% | 100% |
| moved_m | Counters of BASt that stood at another place in part of their years: largest distance between two places of the series in metres, given above 200 m. Compare the years before and after with care | 0% | 0% | 1% |
| note | Remark on the counting place, for example the road numbers of earlier years. INWEVA: tells that a section is not in the network of 2025, and of which year its place is. Posts of awv_telposten: tells when several posts stand at one kilometre, and when the place is that of the other carriageway | 1% | 37% | 0% |
| same_counter_as | Another counting place of this table with the same measurements. Germany: a section of the census of North Rhine-Westphalia and a counter of BASt on the same road, within 2 km, with the same volumes of all and of heavy vehicles in 2021. Zeeland: a point (values to 2022) and a section (values from 2023) of the same road and hectometre, whose volumes in the two files of the province agree within 0.5%. Belgium: a post of awv_telposten that is a permanent loop of awv_loops, read from another file of AWV; in the 38 years that both files give, the means agree within 10%. Do not add the two | 0% | 1% | 3% |
| road_part | Belgium: the part of the road that is counted. main carriageway, interchange (link between two motorways) and on or off ramp (Verkeerscentrum, by the road category of the source); ramp or link road and lanes at a junction (posts of awv_telposten, by the road code and by the number of posts at one kilometre). Empty for awv_loops and telraam, and for the other countries. The clusters and the map use only places on a main carriageway and places without this field | 47% | 0% | 0% |

## counts

Traffic counts in long form: one row per counting place, year, month or day, and quantity. The key of a row is these fields together. Rows: BE 776,133, NL 129,287, DE 86,646. Key: site_id.

| Field | Meaning | BE | NL | DE |
|---|---|---|---|---|
| site_id | Key | 100% | 100% | 100% |
| year | Year | 100% | 100% | 100% |
| month | Month | 99% | 0% | 1% |
| day | Date for counts of one day | 0% | 0% | 1% |
| quantity | What was counted. Heavy differs per source: vehicles longer than 6.9 m (Verkeerscentrum, interchanges and ramps included), longer than 5.6 m (Flevoland, Zeeland, which includes long vans), the classes middle and heavy (Utrecht), goods vehicles on working days (Overijssel, whose total is a mean of all days), the classes middle and heavy together (INWEVA), heavy traffic of BASt and the census (counters of type 2: vehicles like lorries), class heavy of Telraam | 100% | 100% | 100% |
| value | Number | 100% | 100% | 100% |
| period | Time to which the value refers. The means of AWV for 2016 rest on at most 307 days. Mean of the days counted in the year: the posts of awv_telposten, 6 to 15 days for the posts of 2017 and 2018, up to a year for the permanent loops (field days_counted) | 100% | 100% | 100% |
| directions | one or both. part of one direction: a post of awv_telposten that counts a part of the lanes at a junction | 100% | 100% | 100% |
| method | How the value was obtained. INWEVA gives it for each section and year, apart for all vehicles and for the classes of length: observed, derived from other counters, model, or corrected, all by the road manager. 2024 and 2025: from the quality figure of the source, 90 and more observed, 80 to 90 derived, below 80 model (mainly floating car data). 24 values of 2013 have a code that the source does not explain | 100% | 100% | 100% |
| days_counted | Number of days in the value. Empty when the source gives none or 0 days for a mean, which holds for 1,197 values of BASt. 241 yearly means of BASt rest on 1 to 29 days | 1% | 0% | 74% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% | 100% |
| source_id | Key of CATALOGUE.csv | 100% | 100% | 100% |
| note | Remark on the value: remarks of the source (for example works at the counting place) and how the value was read. INWEVA: tells where 0 heavy vehicles were counted on a main carriageway because they use the parallel carriageway. Verkeerscentrum: tells for eleven segments in which months the source lists them in another category (interchange or ramp) than road_part | 0% | 5% | 21% |
| value_plausible | no and doubtful are given for loops of AWV, and doubtful also for the Verkeerscentrum, Zuid-Holland and INWEVA. Loops of AWV, no: the loop counted wrongly in that year (the last part of the rule is also used for the permanent loops of awv_telposten). Rule: the volume from 3 to 4 h is more than 30% of the volume from 17 to 18 h and more than twice its share in the other years of the loop; or more than 25,000 vehicles per day and lane; or more than three times above or below the median of the years of the loop. doubtful: the loops of the two directions of the same place differ by more than a factor of 1.7 in that year (95% of the pairs stay below 1.31), so one of them is probably too low. Verkeerscentrum, doubtful: a month with less than a tenth of the median of the year, or fewer than 0.5% long vehicles at more than 5,000 vehicles per day; on interchanges and ramps also a month with 0 vehicles, which can be a closure. Zuid-Holland, doubtful: the total is not the sum of the two directions. INWEVA, doubtful: more than three times above or below the median of the years of the section while no year beside it lies within 20%, or more than twice above or below the years before and after, which agree within 20%; it can be a year with a long closure. Also 47 values of no or almost no heavy vehicles on busy sections, which the years before and after contradict or which nothing confirms. Empty: not tested | 100% | 89% | 0% |

## counts_hourly

Hourly means of the loops of AWV, one direction, 2008 to 2016. Rows: BE 29,244. Key: site_id.

| Field | Meaning | BE |
|---|---|---|
| site_id | Key | 100% |
| year | Year | 100% |
| day_type | Days in the mean | 100% |
| days_counted | Number of days in the value. Empty when the source gives 0 days for a mean | 100% |
| t16 | Vehicles from 6:00 to 22:00 | 100% |
| t24 | Vehicles in 24 hours | 100% |
| h00 | Vehicles from 0:00 to 1:00 | 100% |
| h01 | Vehicles from 1:00 to 2:00 | 100% |
| h02 | Vehicles from 2:00 to 3:00 | 100% |
| h03 | Vehicles from 3:00 to 4:00 | 100% |
| h04 | Vehicles from 4:00 to 5:00 | 100% |
| h05 | Vehicles from 5:00 to 6:00 | 100% |
| h06 | Vehicles from 6:00 to 7:00 | 100% |
| h07 | Vehicles from 7:00 to 8:00 | 100% |
| h08 | Vehicles from 8:00 to 9:00 | 100% |
| h09 | Vehicles from 9:00 to 10:00 | 100% |
| h10 | Vehicles from 10:00 to 11:00 | 100% |
| h11 | Vehicles from 11:00 to 12:00 | 100% |
| h12 | Vehicles from 12:00 to 13:00 | 100% |
| h13 | Vehicles from 13:00 to 14:00 | 100% |
| h14 | Vehicles from 14:00 to 15:00 | 100% |
| h15 | Vehicles from 15:00 to 16:00 | 100% |
| h16 | Vehicles from 16:00 to 17:00 | 100% |
| h17 | Vehicles from 17:00 to 18:00 | 100% |
| h18 | Vehicles from 18:00 to 19:00 | 100% |
| h19 | Vehicles from 19:00 to 20:00 | 100% |
| h20 | Vehicles from 20:00 to 21:00 | 100% |
| h21 | Vehicles from 21:00 to 22:00 | 100% |
| h22 | Vehicles from 22:00 to 23:00 | 100% |
| h23 | Vehicles from 23:00 to 24:00 | 100% |
| source_id | Key of CATALOGUE.csv | 100% |
| value_plausible | no when the loop counted wrongly in that year, doubtful when the loops of the two directions differ too much (rules in the table counts). Empty when there is no mean of all days | 100% |

## limit_signs

Signs that limit mass, axle load, height, width or length, and in Belgium signs that prohibit goods vehicles (C23). Netherlands: about 1,190 signs carry a distance in their text, such as VOOR(500 m). They announce a limit that applies that far ahead and not at the place of the sign. 350 signs name an exemption (UIT). The direction of a sign and the road name of the source are not in the table. Rows: BE 14,579, NL 15,934. Key: sign_id.

| Field | Meaning | BE | NL |
|---|---|---|---|
| sign_id | Key | 100% | 100% |
| country | BE, NL or DE | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% |
| limit | What the sign limits: total mass, axle load, height, width, length, or goods vehicles prohibited (Belgian sign C23; its value, where the sign has one, has no unit) | 100% | 100% |
| value | Number | 79% | 99% |
| unit | Unit of the value | 79% | 100% |
| text | Text or value of the sign | 79% | 99% |
| sign_code | National code of the sign | 100% | 100% |
| manager | Manager | 100% | 100% |
| placed | Date of placing, Netherlands: first seen | 40% | 100% |
| source_id | Key of CATALOGUE.csv | 100% | 100% |
| lon | Longitude, WGS 84 | 100% | 100% |
| lat | Latitude, WGS 84 | 100% | 100% |
| value_plausible | yes when the value lies in the usual range of the limit (mass 0.5 to 60 t, axle load 0.5 to 20 t, height and width 1.5 to 7 m, length 3 to 30 m), no when it is in another unit or misread | 78% | 99% |
| last_seen | Netherlands: date on which the sign was last seen by the source. 10,773 of the 15,934 signs were last seen in 2022. Empty for Belgium | 0% | 100% |

## dangerous_points

Official yearly lists of dangerous places in Flanders, and the crash concentration zones of Brussels. The place is a point inside the published outline. Municipality names are those of the list year. Rows: BE 2,853. Key: point_id.

| Field | Meaning | BE |
|---|---|---|
| point_id | Key | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| list_year | Year of the list. Brussels: the last year of the crashes on which the list rests (2021 and 2023); the source calls the second one the list of 2024 | 100% |
| list | Road users for whom the list is made | 100% |
| municipality | Municipality | 95% |
| description | Description in the source language | 100% |
| priority | Priority score of the source | 17% |
| by_casualties | On the list because of casualties. yes for all points of the lists for all road users | 78% |
| by_vulnerable_users | On the list because of vulnerable road users. The list of 2018 has no for all its points: the mark was not used in that year | 78% |
| lon | Longitude, WGS 84 | 100% |
| lat | Latitude, WGS 84 | 100% |
| source_id | Key of CATALOGUE.csv | 100% |

## safety_measures

Small safety measures of AWV. Measures of the programme of dangerous points name their list years; the list of 2026 is not in dangerous_points. Rows: BE 888. Key: measure_id.

| Field | Meaning | BE |
|---|---|---|
| measure_id | Key | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| programme | Programme. 21 measures are in both programmes of the source and are given here as dangerous point | 100% |
| status | State of the works | 100% |
| list_years | Years in which the place was on the list | 40% |
| measures_nl | Measures, in Dutch | 100% |
| source_id | Key of CATALOGUE.csv | 100% |
| lon | Longitude, WGS 84. The point is the centre of the parts of the measure, or the nearest place of a part where the centre lies more than 100 m from all of them | 100% |
| lat | Latitude, WGS 84 | 100% |

## pavement_surface

Surface layer of roads. Zuid-Holland lists the binder and base courses of some places beside the surface layer; they are left out where the same outline has a surface layer, and 25 without one are kept. The source of the Dutch state roads also names later surface treatments (3,103 areas), which are not in this table. Rows: BE 23,236, NL 189,210. Key: surface_id.

| Field | Meaning | BE | NL |
|---|---|---|---|
| surface_id | Key | 100% | 100% |
| country | BE, NL or DE | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% |
| surface | Type of the surface layer. State roads of the Netherlands: from the code of the source. The source publishes no list of its codes. Read are ZOAB and ZOEAB (porous asphalt), SMA, DAB, OAB, CEBE, ACSURF, ACBIND and ACBASE (asphalt concrete), DIV-BI, STAB, GAB and EAB (asphalt), DGD, COMBID and ZSA (thin surface layer) and BSS (block or stone paving). 43,468 areas have another code or none and an empty surface; the most frequent codes are TV, DIV-BE, GS, CGV, SKS, BBN and OGV | 100% | 76% |
| source_code | Code of the source | 57% | 98% |
| laid | Date of laying, or the year alone. Belgium: only 47 sections, because the date in the source is the day on which the record was made or the section was surveyed in the other rows. See laid_precision and record_date | 0% | 56% |
| road | Road number of the source | 100% | 17% |
| length_m | Length in metres | 100% | 0% |
| manager | Manager | 100% | 100% |
| source_id | Key of CATALOGUE.csv | 100% | 100% |
| lon | Longitude, WGS 84 | 100% | 100% |
| lat | Latitude, WGS 84 | 100% | 100% |
| on_structure | yes when the layer lies on a structure | 0% | 64% |
| area_m2 | Area in square metres. State roads of the Netherlands: whole square metres as in the source, 0 for 4,801 areas of less than 1 m2 | 0% | 100% |
| road_part | Part of the road to which the surface belongs (provinces of Zuid-Holland and Utrecht). Utrecht: from the first part of the description, or from the material where there is no description | 0% | 36% |
| record_date | Belgium: day on which the record was made in the register of the agency. It says nothing about the age of the pavement | 100% | 0% |
| laid_precision | day or year. State roads of the Netherlands: year for the 13,844 dates on 1 January. 13,049 more dates fall on the first day of another month, about six times as many as on an average day, so many of them are known to the month only | 0% | 56% |

## detours

Detour lines in Flanders. A line of a works site belongs to one period of the works, named in work_id. The same line can be there for several periods of a site: 6,470 lines repeat another line of their site, and 1,876 of them also have the same work_id, because a row of works can join several source records. Rows: BE 22,860. Key: detour_id.

| Field | Meaning | BE |
|---|---|---|
| detour_id | Key | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| kind | Kind of the object | 100% |
| site_key | Works with the same value belong to one site | 98% |
| route | Route in words | 2% |
| road_users | Road users for whom the detour is meant. Empty for 50 lines without a value in the source | 98% |
| length_m | Length in metres | 100% |
| source_id | Key of CATALOGUE.csv | 100% |
| lon | Longitude, WGS 84 | 100% |
| lat | Latitude, WGS 84 | 100% |
| wkt | Line in WGS 84, simplified by up to 8 m for works sites and up to 15 m for the standard routes of motorways | 100% |
| work_id | Key of the works period for which the line was drawn. Empty for the standard routes and for cancelled works | 90% |
| works_cancelled | yes for 1,708 lines of 302 sites whose works were cancelled: these detours did not take place. no for the other works sites. 831 more lines belong to works with the status planned | 98% |

## bridge_closures

Dated closures and restrictions of bridges in Flanders, compiled from the pages of the owners named in the field sources. One row per bridge and closure. The list is compiled/bridge_closures_flanders.csv. Rows: BE 15. Key: closure_id.

| Field | Meaning | BE |
|---|---|---|
| closure_id | Key | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| name | Name in the source language | 100% |
| place | Place in words | 100% |
| crosses | Road, water or railway under the structure | 100% |
| owner | Owner or manager | 100% |
| type | closure, restriction, or announced or unknown | 100% |
| start | Start of the closure or restriction (date) | 80% |
| end | End of the closure. Empty when it is not known. Two ends are those of the works period in the table works, see date_note | 80% |
| date_note | Note on the dates | 40% |
| dates_complete | yes when start and end are both known to the day from the pages named in sources. no when one is missing or rests on a works record, see date_note | 100% |
| reason | Reason given by the owner | 93% |
| condition | What the owner or the list of July 2021 says about the condition | 53% |
| detour_route | Detour named by the owner | 60% |
| bridge_record | bridge_id of the outline in the table bridges; two for a pair of bridges | 100% |
| bridge_cluster | cluster_id in clusters/bridges_BE.parquet | 100% |
| note | Note | 53% |
| sources | Pages the row was taken from | 100% |
| source_id | Key of CATALOGUE.csv | 100% |
| lon | Longitude, WGS 84 | 100% |
| lat | Latitude, WGS 84 | 100% |

## pavement_works

Pavement works of AWV in the province of Limburg: 839 executed periods of 354 sites whose Dutch description names works on the pavement. The class is a reading of the type and the description, not a field of the source. A row is a period of works on a road section. The list holds fewer sites than the works of kind pavement in the table works (806 sites in Limburg), which follow the type of AWV alone. The same sites are in works under site_key. The list is compiled/pavement_works_limburg.csv. Rows: BE 839. Key: pavement_work_id.

| Field | Meaning | BE |
|---|---|---|
| pavement_work_id | Key | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| site_key | Works with the same value belong to one site | 100% |
| gipod_id | Number in GIPOD. The numbers that AWV gives do not occur among the GIPOD records of this table | 96% |
| road | Road number of the source | 94% |
| works_class | Class of the works: renewal; local repair; combined with redesign or cycle path works; small block or concrete works, place on road not stated; asphalt works, kind not stated. A renovation of the pavement counts as renewal, and patches of less than 100 square metres in all count as local repair. In a sample of 129 sites, read before the last correction, 120 were in the right class (one reader) | 100% |
| source_type | Type in the source language | 100% |
| description | Description in the source language, without names of persons and logins | 100% |
| start | Start of the period, local time | 98% |
| end | End of the period | 98% |
| days | Days from start to end | 98% |
| full_carriageway_closed | yes when the whole carriageway was taken | 87% |
| carriageway_occupation | Lanes taken, in the source language | 87% |
| other_occupation | Other parts taken (hard shoulder, cycle path, verge), in the source language | 15% |
| measures | Traffic measures, in the source language | 84% |
| detour_in_measures | yes when the measures name a detour | 84% |
| detour_lines | Detour lines of the site in the table detours | 100% |
| phase | Phase, in the source language | 100% |
| reference_points | Road and reference points of the section | 94% |
| section_length_m | Length between the reference points, summed over the source records of the row; it can differ from length_m of the same site in works | 100% |
| records | Number of source records behind the row | 100% |
| quality_note | What is missing in the row | 19% |
| possible_duplicate_of | Key of a row with the same site, section and dates | 2% |
| source_id | Key of CATALOGUE.csv | 100% |
| lon | Longitude, WGS 84 | 100% |
| lat | Latitude, WGS 84 | 100% |

## links

Road links with modelled traffic and the number of crashes, for use as a road graph. The geometry is in the source file under the same link_id. Rows: BE 390,889, NL 675,706, DE 3,290,486. Key: link_id.

| Field | Meaning | BE | NL | DE |
|---|---|---|---|---|
| link_id | Key of links | 100% | 100% | 100% |
| country | BE, NL or DE | 100% | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% | 100% |
| osm_category | Road class of OpenStreetMap | 100% | 100% | 100% |
| speed_limit | Speed limit in km/h, from OpenStreetMap. A few German values are typing errors (3, 4, 21, 32, 39, 55, 69, 140) | 55% | 99% | 62% |
| length_m | Length in metres | 100% | 100% | 100% |
| light_per_day | Modelled light vehicles per day. The values agree with counts of ONE direction, also on roads with two directions on one line: double them for the volume of such a road. See compiled/modelled_traffic_against_counts.csv | 100% | 100% | 100% |
| heavy_per_day | Modelled heavy vehicles per day, one direction as light_per_day. On main roads the values are two to four times the counted volume of heavy vehicles. Do not use them for loads without a calibration | 100% | 100% | 100% |
| bridge | yes when the link is on a bridge | 100% | 100% | 100% |
| tunnel | yes when the link is in a tunnel | 100% | 100% | 100% |
| crashes_injury | Crashes with injured or killed persons whose nearest link, within 30 m, is this link. Dutch crashes placed only on a street or a municipality are not counted | 100% | 100% | 100% |
| crashes_fatal | Fatal crashes | 100% | 100% | 100% |
| crashes_damage_only | Netherlands: crashes with damage only. Empty for Belgium and Germany, whose sources hold no such crashes | 0% | 100% | 0% |
| crashes_pedestrian_or_bicycle | Injury crashes with a pedestrian or a bicycle | 100% | 100% | 100% |
| lon | Longitude, WGS 84 | 100% | 100% | 100% |
| lat | Latitude, WGS 84 | 100% | 100% | 100% |

## section_volumes

One row per section of the main roads of Flanders (more than 3 million vehicles per year) with one yearly volume. The sections of Wallonia are in noncommercial/, because the terms of their source differ. Rows: BE 9,164. Key: volume_id.

| Field | Meaning | BE |
|---|---|---|
| volume_id | Key: BE-M, the number of the section in the source and the year | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| section_key | Identifier of the section in the source | 100% |
| road | Road number: the first five characters of the code of the source (N0800 is the N80) | 100% |
| road_code | Road number of the source in full: number, index, kind of carriageway and direction (N0800001) | 100% |
| road_part | main carriageway, or ramp or link road (the last three characters of the code are neither 001 nor 002) | 100% |
| directions | both for the main carriageways: the line is drawn once and the value holds the two directions, as the comparison with the loops shows. one for 26 sections where the loops show that the value is that of one direction. Empty for ramps and link roads: the source does not state it and it was not tested | 91% |
| year | Reference year of the source. The values agree with the counts of 2019 and not with those of 2021, see LIMITS.md | 100% |
| length_m | Length of the line in metres | 100% |
| vehicles_per_day | Vehicles per year of the source divided by 365, all vehicle classes together | 100% |
| method | How the value was obtained, as far as the source says it | 100% |
| note | Tells where the value is that of one direction | 0% |
| lon | Longitude of the middle of the line, WGS 84 | 100% |
| lat | Latitude of the middle of the line, WGS 84 | 100% |
| wkt | Line in WGS 84, simplified by up to 2 m | 100% |
| source_id | Key of CATALOGUE.csv | 100% |

## bridge_condition

One row per structure of the Flemish administration in two lists that were given to the Flemish Parliament: the class of the last main inspection in April 2020, and the structures in poor or very poor condition in April 2026. The list is compiled/bridge_condition_flanders.csv. Rows: BE 2,657. Key: condition_id.

| Field | Meaning | BE |
|---|---|---|
| condition_id | Key: BE-C and the number of the structure | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3: that of the linked bridge, otherwise that of the municipality. Empty for 122 structures whose municipality is not in the other tables or lies in two regions | 95% |
| province | Province in the source | 100% |
| municipality | Municipality in the source, with the names of 2020. Some rows add the part of the municipality | 100% |
| name | Name in the source, in Dutch | 100% |
| structure_number | Identification number in the source | 100% |
| old_number | Older number of the structure | 53% |
| road_above | Number of the road on the structure (A, B, N, R: numbered road; G: municipal road; W: waterway; S: railway; other letters as in the source) | 99% |
| road_below | Number of the road, waterway or railway under the structure | 99% |
| manager | Manager. Several names: each manages a part | 99% |
| condition_class_2020 | Class of the last main inspection in the list of 9 April 2020: 1 good, 2 acceptable, 3 moderate, 4 very poor. Where two managers have a class, the worse one. Empty when the list gives no class | 96% |
| previous_inspection | Date of the main inspection before the last one, in the list of 2020 | 95% |
| latest_inspection | Date of the last main inspection in the list of 2020 | 98% |
| condition_class_2026 | 4 poor or 5 very poor on 28 April 2026. The list of 2026 names only these two classes, on a scale of five that differs from that of 2020. Empty: the structure is not on that list | 9% |
| works_2026 | Works planned in the list of 2026, translated. A question mark is that of the source, also where it stands alone | 8% |
| works_2026_timing | Year of the works in the list of 2026 | 7% |
| cluster_id | Bridge in clusters/bridges_BE.parquet, only where exactly one bridge fits | 8% |
| link | How the bridge was found: number of the structure, or both road numbers and the municipality | 8% |
| lon | Longitude of the centre of the linked bridge, WGS 84. The lists give no coordinates | 8% |
| lat | Latitude of the centre of the linked bridge, WGS 84 | 8% |
| source_id | Key of CATALOGUE.csv | 100% |
| source_key | Number of the structure in the source (vnr) | 100% |

## road_segments

One row per road segment with its speed limit, width, lanes and restrictions. Netherlands: all segments of the national road database with the characteristics of the WKD. Flanders: the speed regimes that AWV derives every day. Wallonia: the regional roads, without a speed limit. Brussels: the segments of Brussels Mobility. Rows: BE 562,481, NL 1,676,590. Key: segment_id.

| Field | Meaning | BE | NL |
|---|---|---|---|
| segment_id | Key of the table road_segments. NL- and the number of the segment in the national road database (WVK_ID); BE-F and the number of the segment in the Wegenregister; BE-W for Wallonia; BE-B for Brussels | 100% | 100% |
| country | BE, NL or DE | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% |
| municipality | Municipality | 0% | 100% |
| road | Road number of the source. Netherlands: state roads have a number of three digits (002 is A2). 27,079 Flemish segments carry two or more road numbers, of which one is given. The source of Brussels names R0 and E411 on 92 segments in another field, which is not taken | 13% | 4% |
| street | Name of the street or of the road | 1% | 100% |
| road_class | Class of the road. Netherlands: from the WKD, with 325,773 cycle paths, moped paths and footpaths, which a length of roads should leave out; Flanders: only motorways, without their ramps and link roads, and residential yards | 3% | 94% |
| manager_type | Kind of the manager | 5% | 100% |
| manager | Manager of the road | 3% | 100% |
| max_speed | Speed limit in km/h. For a segment with several limits, the limit of the longest part; where two limits hold for the same length (the source gives them by direction of travel), the higher one (about 42,500 segments of Flanders). See max_speed_lowest and max_speed_highest. Netherlands: empty for 381,030 segments, mostly cycle paths and footpaths, where the source says that a limit does not apply | 95% | 77% |
| max_speed_lowest | Lowest limit on the segment | 95% | 77% |
| max_speed_highest | Highest limit on the segment. Netherlands: day limits only; the night limit in max_speed_night can be higher | 95% | 77% |
| max_speed_night | Netherlands: limit from 19 to 6 h where it differs, on most of the length that has the limit max_speed | 0% | 0% |
| speed_basis | Netherlands: reliability that the source gives for the limit (100% or 50%). Flanders: the traffic sign from which AWV derives the limit | 95% | 77% |
| built_up_area | yes when the segment lies in a built-up area. Netherlands: yes from half of its length, partly below that | 94% | 100% |
| lanes | Number of lanes, both directions of the segment together. Netherlands: where a segment has several values, that of the longest single part | 4% | 14% |
| width_m | Width in metres. Netherlands: where a segment has several values, that of the longest single part | 0% | 69% |
| width_quality | Reliability of the width as given by the source | 0% | 69% |
| narrowest_width_m | Width at a narrowing with a traffic sign | 0% | 0% |
| median_width_m | Width of the median or traffic island beside the segment. Where a segment has several values, that of the longest single part | 0% | 1% |
| guard_rail | Place of a guard rail on the segment: outer verge, median, or both | 0% | 1% |
| limit_total_mass_t | Lowest limit of the total mass on a sign of the segment (C21), in tonnes | 0% | 0% |
| limit_axle_load_t | Lowest limit of the axle load (C20), in tonnes | 0% | 0% |
| limit_height_m | Lowest limit of the height (C19), in metres | 0% | 0% |
| limit_length_m | Lowest limit of the length (C17), in metres | 0% | 0% |
| separate_carriageways | yes when the road has separate carriageways, no when it is one carriageway. Flanders: from the class of the segment in the Wegenregister. Empty for ramps, roundabouts, service roads and segments that the register does not hold | 86% | 0% |
| length_m | Length of the segment in metres. Flanders: the parts of the layer of AWV after one preceding segment, added. Wallonia: length of the line; a row is a whole road in one direction there, up to 174 km long | 100% | 100% |
| source_type | Type in the source: carriageway code of the national road database, speed zones of AWV, subtype of Wallonia, typology of Brussels | 70% | 100% |
| source_id | Key of CATALOGUE.csv | 100% | 100% |
| lon | Longitude of the middle of the segment or of its longest part, WGS 84. Wallonia: the middle of a whole road, so a search by place can miss it | 100% | 100% |
| lat | Latitude of the middle of the segment or of its longest part, WGS 84 | 100% | 100% |
| speed_plausible | no when the limit cannot be right for the road. Flanders: 90 km/h or more on a local access road of the Wegenregister without a road number, or in a built-up area, or 100 km/h or more on a parallel road, service or frontage road, entrance of a parking place, single carriageway, slip road at grade or roundabout (1,410 segments; the limit of a motorway runs into some streets). Netherlands: 90 km/h or more on a street, yard, path or unpaved road (8). Empty: no limit, or no class to test it with | 89% | 75% |
| width_plausible | Netherlands: no when a road for motor vehicles is narrower than 2 m in the source (1,547 segments). Not tested for cycle paths, footpaths and segments without a class | 0% | 58% |
| limits_plausible | Netherlands: no when a limit of mass, axle load, height or length lies outside the usual range of the table limit_signs (18 segments), for example a total mass of 180 t. Empty when there is no limit | 0% | 0% |

## transport_routes

Road segments of the networks for exceptional transport, cranes and long goods vehicles in Flanders and Wallonia, the main network and the network with a charge per kilometre in Wallonia. A road can be in several networks and has one row in each. Rows: BE 111,043. Key: route_id.

| Field | Meaning | BE |
|---|---|---|
| route_id | Key | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| network | Network to which the segment belongs | 100% |
| route_status | Long goods vehicles in Flanders: base network, access route or prohibited | 8% |
| max_mass_t | Largest mass allowed on the network, in tonnes. Empty when the network allows the legal mass only | 80% |
| max_height_m | Largest height allowed on the network | 88% |
| max_length_m | Largest length allowed on the network. Empty when the source gives none | 70% |
| max_width_m | Largest width allowed on the network | 88% |
| extra_restriction | What is restricted further on this segment | 1% |
| remark | Text of the source on the further restriction, in the source language | 2% |
| road | Road number of the source, where it gives one | 26% |
| street | Name of the street or of the road | 75% |
| municipality | Municipality | 21% |
| road_type | Type of the road | 89% |
| segment_id | Segment of the table road_segments. 85% of the numbers occur there; the others belong to another state of the Wegenregister | 62% |
| length_m | Length in metres | 100% |
| source_id | Key of CATALOGUE.csv | 100% |
| lon | Longitude, WGS 84 | 100% |
| lat | Latitude, WGS 84 | 100% |

## cycle_paths

Inventory of the cycle paths along the regional roads of Flanders. Sections without a cycle path are rows too (path_type is no cycle path). Rows: BE 60,229. Key: path_id.

| Field | Meaning | BE |
|---|---|---|
| path_id | Key | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| road | Road number of the source | 100% |
| from_reference_point | Kilometre post before the start | 100% |
| from_offset_m | Distance from that post to the start in metres, negative against the direction of the posts | 100% |
| to_reference_point | Kilometre post before the end | 100% |
| to_offset_m | Distance from that post to the end in metres | 100% |
| side | Side of the road in the direction of the kilometre posts | 92% |
| path_type | Position of the cycle path | 100% |
| raised | yes when the path is higher than the carriageway | 92% |
| distance_to_carriageway_m | Distance to the carriageway in metres. Empty where the source has 9999 | 92% |
| width_m | Width of the cycle path in metres. Empty where the source has 999 | 92% |
| surface | Surface of the cycle path | 92% |
| surface_detail | Kind of the surface in the source language | 66% |
| two_way | yes when the path is used in both directions | 92% |
| surveyed | Date of the survey | 100% |
| length_m | Length in metres | 100% |
| source_id | Key of CATALOGUE.csv | 100% |
| lon | Longitude, WGS 84 | 100% |
| lat | Latitude, WGS 84 | 100% |

## cycle_path_condition

Survey of the cycle paths along the regional roads of Flanders: evenness per section (2015 to 2021) and layout (width and buffer to the carriageway). 6,278 sections with the state not measured and 1,182 sections without a place in the source are left out. Rows: BE 136,062. Key: section_id.

| Field | Meaning | BE |
|---|---|---|
| section_id | Key | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| measure | evenness or layout | 100% |
| survey_year | Year of the survey. Layout: not given per section | 83% |
| evenness_class | Evenness class of the source, 1 (best) to 5. Classes 1 and 2 hold 60.6% of the length, which agrees with the share that AWV reports as excellent or fair for 2021 (60.5%) | 83% |
| layout_score | Score of the layout, 1 (best) to 5, made by the source from the two scores that follow. Scores 1 to 3 hold 57.2% of the length; AWV reports 57.5% as excellent, good or moderate for 2021 | 17% |
| width_score | Score of the width, 1 (best) to 5 | 17% |
| buffer_score | Score of the distance to the carriageway, 1 (best) to 5 | 17% |
| path_type | Position of the cycle path | 83% |
| surface | Surface of the cycle path | 83% |
| road | Road number of the source | 100% |
| from_km | Start on the kilometre scale of the road | 100% |
| to_km | End on the kilometre scale of the road | 100% |
| side | Side of the road in the direction of the kilometre posts | 100% |
| length_m | Length in metres | 100% |
| source_id | Key of CATALOGUE.csv | 100% |
| lon | Longitude, WGS 84 | 100% |
| lat | Latitude, WGS 84 | 100% |

## road_features

Objects and marks along the road: safety barriers, medians, section speed control, junctions, interchanges, gore areas, pedestrian crossings, hard shoulders, edge strips, emergency bays, parking bays, bus stops, rush-hour lanes, overtaking bans. 151 edge strips of the Netherlands that the source marks as without designation are left out. Rows: BE 45,100, NL 18,913. Key: feature_id.

| Field | Meaning | BE | NL |
|---|---|---|---|
| feature_id | Key | 100% | 100% |
| country | BE, NL or DE | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% |
| kind | Kind of the object | 100% | 100% |
| detail | Kind of the object in more detail | 56% | 3% |
| road | Road number of the source. State roads of the Netherlands: state road and the number | 100% | 100% |
| from_km | Start on the kilometre scale of the road | 79% | 88% |
| to_km | End on the kilometre scale of the road | 54% | 88% |
| side | Side of the road in the direction of the kilometre posts | 52% | 88% |
| width_m | Width of the median in metres | 20% | 0% |
| distance_to_carriageway_m | Distance to the carriageway in metres | 37% | 0% |
| material | Main material | 36% | 1% |
| containment_level | Containment level of the barrier (N2, H1, H2, H4b) | 3% | 0% |
| working_width_class | Working width class of the barrier (W2 to W6) | 3% | 0% |
| impact_severity | Impact severity class of the barrier (A or B) | 3% | 0% |
| on_bridge | yes when the source places the barrier on a bridge | 7% | 0% |
| paved | yes when the median is paved | 21% | 0% |
| status | State of the section speed control | 1% | 0% |
| product | Product name in the source | 52% | 0% |
| name | Name of the object, or the roads that meet at the junction | 10% | 0% |
| length_m | Length in metres | 75% | 100% |
| source_id | Key of CATALOGUE.csv | 100% | 100% |
| lon | Longitude, WGS 84 | 100% | 100% |
| lat | Latitude, WGS 84 | 100% | 100% |

## structures

Entries from the lists of road authorities, kept apart from the table bridges. An entry of the national roads is one structure on one carriageway of one road, so a viaduct can have several rows. The table also holds piers, abutments, foundations, pile caps, walls, kerbs, stairs, lift towers and noise barriers of KernGIS, which are parts and not bridges. The same structure can be in both tables: nearest_bridge_cluster names the bridge cluster within 50 m. Rows: BE 191, NL 8,522. Key: structure_id.

| Field | Meaning | BE | NL |
|---|---|---|---|
| structure_id | Key | 100% | 100% |
| country | BE, NL or DE | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% |
| name | Name in the source language | 100% | 95% |
| structure_kind | Kind of structure of the source. pier, abutment, foundation, pile cap, wall, kerb, stairs, lift tower and noise barrier: outlines of KernGIS that up to version 1.4.0 stood in the table bridges | 100% | 100% |
| position | In the road or over the road; for a tunnel the part of the tunnel | 100% | 84% |
| road | Road number of the source. State roads of the Netherlands: state road and the number | 0% | 94% |
| from_km | Start on the kilometre scale of the road | 0% | 84% |
| to_km | End on the kilometre scale of the road | 0% | 40% |
| clearance_height_m | Clearance height in metres where the source gives it | 0% | 0% |
| year_built | Year of construction | 0% | 12% |
| owner | Owner or manager | 0% | 11% |
| manager | Manager of the structure | 100% | 100% |
| transport_mass_rule | Zuid-Holland: what the province allows for exceptional transport over the structure, translated | 0% | 8% |
| municipality | Municipality | 0% | 11% |
| nearest_bridge_cluster | cluster_id of the nearest bridge in clusters/ within 50 m | 0% | 74% |
| nearest_bridge_cluster_m | Distance to it in metres | 0% | 74% |
| length_m | Length of the structure along the road in metres. National roads of the Netherlands: difference of the two kilometre positions; where it differs from the length of the line by more than 15% and more than 20 m, the length of the line (58 rows) | 0% | 40% |
| source_id | Key of CATALOGUE.csv | 100% | 100% |
| lon | Longitude, WGS 84 | 100% | 100% |
| lat | Latitude, WGS 84 | 100% | 100% |

## reference_points

Kilometre posts of the regional roads of Flanders and Wallonia. Rows: BE 93,644. Key: point_id.

| Field | Meaning | BE |
|---|---|---|
| point_id | Key | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| road | Road number of the source, written as in road_segments and road_features | 100% |
| km | Kilometre on the post. At least five posts are wrong in the source: km 472.0 of A0140002 (lies at km 47.2), km 15.6 of N0700001 (14 km from its neighbours), km 21.1 of N0360001 (BE-RF32504, 1.1 km), km 3.0 of N0600002 (BE-RF41595, more than 2 km) and km 0 of N973 (BE-RW93222, 48 km) | 100% |
| source_id | Key of CATALOGUE.csv | 100% |
| lon | Longitude, WGS 84 | 100% |
| lat | Latitude, WGS 84 | 100% |

## clusters

| File | Content | Rows |
|---|---|---|
| bridges_<country>.parquet | One row per bridge or other structure (field structure_group: bridge, tunnel or underpass, culvert, retaining wall, wildlife crossing, other structure): the best value of every source, the number of sources and themes, and summaries of works, crashes, counts, signs and surface. | BE 5,738, NL 7,144, DE 41,509 |
| bridge_members_<country>.parquet | Every record that belongs to a bridge, with theme, table, key, rule and distance. | BE 123,966, NL 199,906, DE 242,146 |
| works_sites_BE.parquet | One row per works site in Belgium with a period that closes a carriageway, a direction or lanes, or (GIPOD) narrows lanes, and that ends in 2017 or later. Left out: events on the road, sites that start after 2026, and records of AWV that only narrow lanes. 338,729 of the 603,498 sites have narrowed lanes only: no lane is closed there. Leave them out with closure_strongest. 730 sites hold only planned works (194 of AWV, 536 of GIPOD). | BE 603,498 |
| roads_<country>.parquet | One row per numbered road. | BE 822, NL 584, DE 510 |

### bridges_<country>

| Field | Meaning | BE | NL | DE |
|---|---|---|---|---|
| cluster_id | Key: BR-<country>-<number> | 100% | 100% | 100% |
| country | BE, NL or DE | 100% | 100% | 100% |
| structure_group | bridge, tunnel or underpass, culvert, retaining wall, wildlife crossing, or other structure. A pipe culvert of the German statistics is counted as a bridge, as the source does. Other structure in Germany: clusters that hold only noise barriers (47) | 100% | 100% | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% | 100% | 100% |
| municipality | Municipality | 96% | 51% | 96% |
| name | Name in the source language | 14% | 93% | 100% |
| structure_kind | Kind of structure, from the first source in the order of the README. A noise barrier beside a bridge does not name the bridge | 100% | 100% | 100% |
| carries | Road on the structure | 0% | 0% | 94% |
| crosses | Road, water or railway under the structure | 14% | 53% | 69% |
| roads_at_bridge | Flanders: street names that meet the outline of the bridge in plan, over or under it | 69% | 0% | 0% |
| road_numbers | Flanders: numbers of regional roads and motorways that meet the outline | 38% | 0% | 0% |
| owner | Owner or manager | 1% | 53% | 96% |
| design | Structural type, source language. Germany: of the longest part | 0% | 0% | 96% |
| material | Main material. Germany: of the longest part | 0% | 0% | 96% |
| year_built | Year of construction. Germany: of the longest part; the parts can differ | 0% | 44% | 96% |
| length_m | Length in metres. Germany: of the longest part | 1% | 1% | 96% |
| width_m | Width in metres. Germany: of the longest part | 1% | 2% | 96% |
| load_index | Germany: worst Traglastindex among the parts (I to V, V is the largest gap to the required load level) | 0% | 0% | 87% |
| service_state | State of service (Germany), of the longest part | 0% | 0% | 96% |
| restriction | Restriction for traffic | 0% | 1% | 7% |
| strengthening | Germany: state of recalculation and strengthening | 0% | 0% | 11% |
| increased_inspection | Netherlands: yes when the structure is under increased inspection | 0% | 1% | 0% |
| deferred_works | Netherlands: yes when works are deferred | 0% | 2% | 0% |
| planned_works | Planned works | 1% | 1% | 0% |
| last_inspection | Newest year of a main inspection among the parts. Germany: from an older state than the mark, see the table bridges | 0% | 0% | 96% |
| condition_value | Worst condition mark among the parts. Only comparable within one scale | 1% | 0% | 96% |
| condition_text | Condition in words | 1% | 0% | 0% |
| condition_scale | Scale of the mark | 1% | 0% | 96% |
| parts | Number of records of the table bridges in this cluster | 100% | 100% | 100% |
| structure_number | Number of the structure at its owner. Germany: structure number shared by the parts. Netherlands: codes of Rijkswaterstaat of all parts, separated by a semicolon | 0% | 47% | 96% |
| parts_elsewhere | yes when parts with the same structure number lie in another cluster, because they are more than 150 m from their common centre | 0% | 0% | 1% |
| lon | Longitude of the centre point, WGS 84 | 100% | 100% | 100% |
| lat | Latitude of the centre point, WGS 84 | 100% | 100% | 100% |
| bridge_links | Road links of the traffic model that are marked as a bridge and lie within 40 m | 38% | 55% | 57% |
| crashes_injury_on_bridge_links | Crashes with injured or killed persons on these links | 38% | 55% | 57% |
| model_link_id | The link among them with most modelled traffic | 38% | 55% | 57% |
| model_osm_category | Road class of that link in OpenStreetMap | 38% | 55% | 57% |
| model_light_per_day | Modelled light vehicles per day on that link, in one direction (see links) | 38% | 55% | 57% |
| model_heavy_per_day | Modelled heavy vehicles per day on that link, in one direction. Two to four times the counts on main roads (see links) | 38% | 55% | 57% |
| crashes_injury_100m | Crashes with injured or killed persons within 100 m of the centre point. Dutch crashes placed only on a street or a municipality are not counted | 100% | 100% | 100% |
| crashes_fatal_100m | Fatal crashes among them | 100% | 100% | 100% |
| crashes_damage_only_100m | Netherlands: crashes with damage only within 100 m. Empty for Belgium and Germany, whose sources hold no such crashes | 0% | 100% | 0% |
| nearest_count_site | Nearest counting place with a volume per day, within 1 km. It can lie on another road | 35% | 57% | 26% |
| nearest_count_m | Distance to it in metres | 35% | 57% | 26% |
| nearest_count_vehicles_per_day | Latest volume per day at that place, in the directions given in nearest_count_directions | 35% | 57% | 26% |
| nearest_count_year | Year of that volume | 35% | 57% | 26% |
| nearest_count_directions | one or both directions | 35% | 57% | 26% |
| nearest_short_count_site | Nearest place with a count of one hour or twelve hours, within 300 m | 6% | 1% | 0% |
| nearest_short_count_m | Distance to it in metres | 6% | 1% | 0% |
| nearest_short_count_value | Latest value of the short count | 6% | 1% | 0% |
| nearest_short_count_quantity | What the short count counted | 6% | 1% | 0% |
| nearest_short_count_year | Year of the short count | 6% | 1% | 0% |
| mass_limit_sign_t | Lowest plausible limit of the total mass on a sign within 100 m, in tonnes. The sign can belong to another road, or announce a limit further on (Netherlands: plates with a distance) | 8% | 5% | 0% |
| height_limit_sign_m | Lowest plausible limit of the height on a sign within 100 m, in metres. The sign can belong to another road, or announce a limit further on (Netherlands: plates with a distance) | 8% | 6% | 0% |
| surface | Surface layer within 30 m, first the one recorded on the structure | 7% | 40% | 0% |
| surface_laid | Year in which that layer was laid. Belgium: known for very few sections since version 1.5.0 | 0% | 36% | 0% |
| works | Works linked to the structure. Works lines longer than 1,500 m (works on a structure) or 5,000 m (other works) are not linked, and works on road equipment and roadsides only when the carriageway is closed | 100% | 100% | 0% |
| works_on_structure | Works among them whose record names a structure | 100% | 100% | 0% |
| works_full_closure | Works among them with a closed carriageway | 100% | 100% | 0% |
| last_works_on_structure | Latest start of works on the structure, up to 22 December 2026 | 26% | 1% | 0% |
| detour_lines | Detour lines of the sites of the works on the structure | 14% | 0% | 0% |
| sources | Sources with a record in the cluster, keys of CATALOGUE.csv | 100% | 100% | 100% |
| n_sources | Number of these sources | 100% | 100% | 100% |
| themes | Themes with a record in the cluster | 100% | 100% | 100% |
| n_themes | Number of these themes | 100% | 100% | 100% |
| n_records | Number of records in the cluster | 100% | 100% | 100% |
| crashes_marked_on_bridge | Netherlands: crashes within 100 m for which the police recorded bridge or viaduct | 0% | 100% | 0% |
| complex_id | cluster_id of the group of neighbouring bridges that belong together: the lowest cluster_id of the group, or the own cluster_id when there is no group. Netherlands: same complex code of Rijkswaterstaat and outlines at most 15 m apart. Belgium (Flanders): outlines at most 10 m apart that run in the same direction (within 20 degrees) and share a street or a road number, or that touch end to end. Germany: clusters with the same structure number, without parts whose position is doubtful. Two German carriageways with two structure numbers are not joined. Count the different values of complex_id to count crossings instead of decks | 100% | 100% | 100% |

### bridge_members_<country>

| Field | Meaning | BE | NL | DE |
|---|---|---|---|---|
| cluster_id | Key of the bridge | 100% | 100% | 100% |
| theme | Theme of the record | 100% | 100% | 100% |
| table | Table of the record | 100% | 100% | 100% |
| record_id | Key of the record in that table. The keys of links are numbers that repeat between countries: use the file links of the same country | 100% | 100% | 100% |
| relation | Rule of the join, see README, Clusters | 100% | 100% | 100% |
| distance_m | Distance in metres. 0 for the own record and for German parts with the same identifier (not measured). Dutch outlines joined by a code or as a deck: to the nearest other outline of the cluster. Records attached by their point: to the outline or to the record that the relation names. All others: to the centre point of the cluster. Empty for detours, which are joined by the works site, and for parts without coordinates | 80% | 100% | 100% |

### works_sites_<country>

| Field | Meaning | BE |
|---|---|---|
| cluster_id | Key: WS-BE-<number> | 100% |
| site_key | Key of the site in the table works | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Names and totals in data/regions.csv | 100% |
| road | Road number of the first record | 2% |
| kinds | Kinds of the works | 100% |
| owner | Owner of the first record; AWV where a record of AWV is in the site | 100% |
| start | Start of the first period | 100% |
| end | End of the last period | 100% |
| periods | Number of periods with a closed carriageway, closed lanes or narrowed lanes | 100% |
| days_max | Length of the longest period in days | 100% |
| closures | Closures of the periods | 100% |
| sources | Sources of the periods, keys of CATALOGUE.csv | 100% |
| lon | Longitude of the first record, WGS 84. See spread_m | 100% |
| lat | Latitude of the first record, WGS 84. See spread_m | 100% |
| detour_lines | Detour lines of the site in the table detours | 100% |
| closure_strongest | Largest effect among the periods, in the order full carriageway, closed except local traffic, one direction closed, lanes, narrowed lanes | 100% |
| spread_m | Largest distance between the points of the periods in metres, 0 for one period. Above 1,000 m (2,592 sites) the site is a contract with several places, and lon and lat stand for the first one only | 100% |
| same_as_site | site_key of an earlier site with exactly the same periods, closures and outlines (1,108 sites). Leave these rows out when you count sites | 0% |

### roads_<country>

| Field | Meaning | BE | NL | DE |
|---|---|---|---|---|
| cluster_id | Key: RD-<country>-<road> | 100% | 100% | 100% |
| country | BE, NL or DE | 100% | 100% | 100% |
| road | Road number. Netherlands: national or provincial, then the number | 100% | 100% | 100% |
| length_km | Length of the road in the register of AWV, the longer of the two directions, without ramps and link roads. Empty for 256 numbers that are only ramps or link roads | 69% | 0% | 0% |
| crashes_injury | Crashes with injured or killed persons on the road. Belgium: crashes within 30 m of the axis of the road; Netherlands: road number recorded by the source | 100% | 100% | 0% |
| crashes_fatal | Fatal crashes among them | 100% | 100% | 0% |
| crashes_wet | Injury crashes on a wet surface | 100% | 100% | 0% |
| works_pavement | Works on the pavement, executed or under way | 100% | 0% | 0% |
| works_structure | Works on structures. Belgium: executed or under way; Germany: in the list of current works | 100% | 0% | 0% |
| works_full_closure | Works with a closed carriageway, executed or under way | 100% | 0% | 0% |
| last_pavement_renewal | Latest start of a construction, renewal or structural maintenance of the pavement, up to 22 December 2026 | 66% | 0% | 0% |
| bridges | Bridges on, over or under the road. Germany: bridges that carry the road, parts of one structure counted once | 100% | 0% | 100% |
| count_sites | Counting places with a volume per day | 100% | 100% | 100% |
| volume_median | Median over the counting places of the latest plausible volume per day in both directions. A count of one direction is doubled. The places of one road can have different years, in Belgium from 2008 to 2026; for places of the Verkeerscentrum it is the volume of the last month | 17% | 48% | 81% |
| volume_last_year | Latest year among these volumes | 17% | 48% | 81% |
| asphalt_share_2019 | Share of asphalt in the length with a known surface, archive of 2019 | 83% | 0% | 0% |
| label | Road number as written on signs | 100% | 100% | 100% |
| crashes_per_km_year | crashes_injury per kilometre (length_km) and year, 2017 to 2025, for roads of 0.5 km or longer. Crashes on ramps are in the number. Crashes without a place are not: 17% in 2017 to 2021 and 5% from 2022, so the rate is too low | 59% | 0% | 0% |
| speed_limit_main | Speed limit of the longest part of the road, in km/h, without limits that are not plausible | 94% | 98% | 0% |
| cycle_path_km | Flanders: length of the cycle paths along the road, both sides added, in km | 66% | 0% | 0% |
| cycle_path_width_median | Flanders: median width of these cycle paths in metres | 66% | 0% | 0% |
| safety_barrier_km | Flanders: length of the safety barriers of the inventory of AWV, in km | 53% | 0% | 0% |
| route_120t_km | Flanders: length of its segments in the network for exceptional transport of 120 t, in km | 21% | 0% | 0% |
| crashes_damage_only | Netherlands: crashes with damage only | 0% | 100% | 0% |
| crashes_marked_on_bridge | Netherlands: crashes for which the police recorded bridge or viaduct | 0% | 100% | 0% |
| crashes_marked_road_works | Netherlands: crashes for which road works were recorded | 0% | 100% | 0% |
| crashes_on_porous_asphalt | Netherlands: crashes for which the police recorded porous asphalt | 0% | 100% | 0% |
| road_width_median | Netherlands: median width of its segments in metres | 0% | 98% | 0% |
| bridges_condition_3_0_or_worse | Germany: bridges with a condition mark of 3.0 or worse | 0% | 0% | 100% |
| bridges_load_index_4_or_5 | Germany: bridges with Traglastindex IV or V | 0% | 0% | 100% |
| bridges_restricted | Germany: bridges with a recorded restriction | 0% | 0% | 100% |
| mean_condition | Germany: mean of the condition marks | 0% | 0% | 100% |
| works_current | Germany: records in the list of current works. Empty in the files, because that source (autobahn_api) is not part of them | 0% | 0% | 0% |
| length_with_ramps_km | The same with the ramps and link roads that carry the number. Up to version 1.4.0 this was length_km | 100% | 0% | 0% |

## noncommercial

Files of a source that permits the use of its figures only when the use is neither commercial nor advertising (noncommercial/README.md). They are in no other table and in no cluster.

### wallonia_section_volumes

One row per section, direction and year (2024, 2025) of the regional roads and motorways of Wallonia, with the vehicles per day. Rows: 23,945. Key: volume_id.

| Field | Meaning | BE |
|---|---|---|
| volume_id | Key: BE-W, the number of the section in the source and the year. 14 sections of 2024 have no number in the source and carry x and a running number | 100% |
| country | BE, NL or DE | 100% |
| nuts3 | Statistical region, NUTS 2024 level 3. Empty for the sections without a place | 82% |
| section_key | Number of the section in the source | 100% |
| road | Road number as the kilometre posts write it (N63) | 100% |
| road_code | Road number of the source (N063000) | 100% |
| direction | Direction of travel on the kilometre scale of the road | 100% |
| directions | one: each direction is a section of its own | 100% |
| year | Year | 100% |
| from_km | Start on the kilometre scale of the road | 100% |
| to_km | End on the kilometre scale of the road | 100% |
| length_m | Length in metres. 2024: difference of the two kilometres | 100% |
| vehicles_per_day | Vehicles per day, light and heavy together, mean of all days | 100% |
| light_per_day | Light vehicles per day (VL) | 100% |
| heavy_per_day | Heavy vehicles per day (PL) | 100% |
| toll_trucks_per_day | Vehicles with the box of the truck toll per day (OBU). The source does not say whether they are a part of the heavy vehicles. 2025 only | 50% |
| months_with_value | 2025: number of months with a value, over which the yearly mean is taken | 50% |
| method | How the value was obtained, as far as the source says it | 100% |
| lon | Longitude of the middle of the section, set between the kilometre posts of the table reference_points, WGS 84 | 82% |
| lat | Latitude of the middle of the section, WGS 84 | 82% |
| source_id | Key of CATALOGUE.csv | 100% |

### wallonia_section_volumes_month_2025

The same sections per month of 2025. Rows: 144,060. Key: volume_id, month.

| Field | Meaning | BE |
|---|---|---|
| volume_id | Key: BE-W, the number of the section in the source and the year. 14 sections of 2024 have no number in the source and carry x and a running number | 100% |
| year | Year | 100% |
| month | Month | 100% |
| light_per_day | Light vehicles per day (VL) | 100% |
| heavy_per_day | Heavy vehicles per day (PL) | 100% |
| toll_trucks_per_day | Vehicles with the box of the truck toll per day (OBU). The source does not say whether they are a part of the heavy vehicles. 2025 only | 100% |
| vehicles_per_day | Vehicles per day, light and heavy together, mean of all days | 100% |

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
| bridges, works, crashes, count_sites, limit_signs, dangerous_points, pavement_surface, detours, links, safety_measures, road_segments, transport_routes, cycle_paths, road_features, structures | Rows of each table with this region | both |
| crashes_injury, crashes_fatal, crash_first_year | Crashes with injuries, fatal crashes, first year of the crash table | both |
| bridge_clusters, other_structures, bridges_with_condition, bridges_restricted_or_closed | Bridges and other structures of the cluster files, bridges with a condition mark, bridges with a restriction or closed | both |

Names: Eurostat GISCO, NUTS 2024.
