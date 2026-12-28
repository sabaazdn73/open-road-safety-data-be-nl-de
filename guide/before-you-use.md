[Back to the start page](../README.md)

# Read this before you use a number

## In short

| | |
|---|---|
| Use it for | overviews of a road, a region or a country, the choice of places for a closer look, and research on crashes, traffic, works and bridges |
| Do not use it for | a permit or a route for a transport, the assessment of a structure, legal proof of a speed limit, or a ranking of countries |
| Commercial use | allowed for all files except the folder [noncommercial/](../noncommercial/README.md) and the rows of Telraam outside Flanders ([DATA_LICENCES.md](../DATA_LICENCES.md)). Name the holders of the sources: each extract has a file attribution.txt with the text to copy |
| Crashes | Belgium 2017 to 2025, Netherlands 2016 to 2025, Germany 2017 to 2025 with all states from 2020. For injury crashes in the three countries use injury_crash = 1. The Dutch table also holds crashes with damage only |
| Bridges | Flanders: all bridges of the reference map. Wallonia and Brussels: over waterways only. Netherlands: state roads and waterways. Germany: federal roads |
| Works and speed limits | works: Flanders, some of Wallonia, and the Dutch list of current and planned works of 22 December 2026; none for Germany. Speed limits from a register: Flanders, Brussels and the Netherlands |
| Units | places in WGS 84 (EPSG:4326) in the fields lon and lat, lengths in metres unless the name of the field ends in km, traffic in vehicles per day, mass in tonnes, speed in km/h. The unit of each field is in [DATA_DICTIONARY.md](../DATA_DICTIONARY.md) |
| An empty cell | the source gives no value, or a join or a test found nothing or does not apply. It does not mean zero, no or none |
| Quality | tested by the elements of ISO 19157, with the results in [DATA_QUALITY.md](../DATA_QUALITY.md), and field by field in [FIELD_QUALITY.csv](../FIELD_QUALITY.csv) |

## The most important limits

The full list, by subject, is in [LIMITS.md](../LIMITS.md). The most important points:

1. A relation between a crash and a bridge, a road or a work is a relation in space. It is not evidence of a cause.
2. The bridge lists differ in coverage (table above). Numbers of bridges cannot be compared between countries.
3. Condition marks have different scales in the sources. The classes of the Flemish structures have four steps in 2020 and five in 2026, and most of these structures have no link to a bridge of the clusters yet.
4. A part of the crashes has no exact place: 17% of the Belgian crashes of 2017 to 2021 and 5% from 2022 have no coordinates of their own, and the Dutch file places a crash on a junction, a hectometre post or the middle of a road segment (field location_level).
5. The classes of severity are not harmonised between the countries, and the Dutch file gives neither the severity of injuries nor the month. From 2020 to 2025 the files hold 75 injury crashes per fatal crash in Belgium, 41 in the Netherlands and 106 in Germany. The files do not explain this. Do not read a difference in injury crashes between the countries as a difference in safety. A change between years can come from the registration as well: read [series_breaks.csv](../compiled/series_breaks.csv) first.
6. Traffic per road link is modelled, holds one direction, and overstates heavy vehicles on main roads by a factor of two to four. Use the counts where there is one. Volumes of the Dutch national roads are counted for 63% on main carriageways and 47% on ramps, link roads and other parts (field method), and their series has breaks in 2016, 2020 and 2024.
7. Most open counts on the regional roads of Flanders are of 2007 to 2018, older than most crashes and works. Few places have later ones: 78 of the Verkeerscentrum on N31, N49, N203 and a few other roads, those on the R4, and 87 of Telraam (19 days in 2026). The table section_volumes adds one yearly volume for the main roads, at the level of 2019; it cannot show a change over time.
8. A period of works is the time for which space was reserved. It is no proof of a closure: on Flemish motorways the counted volume was at least 80% of the usual one in 74% of the months in which a record says that the main carriageway was closed. AWV and GIPOD give the same works the same closure class in 40% of the pairs. More than half of the GIPOD records only narrow a lane (closure is narrowed lanes).
9. The open sources give no pavement condition per road section, and no date of laying for Flanders. For 7,170 Flemish sections the date of the last works on the pavement is given.
10. The features of a road come from files of different dates, in the Netherlands from December 2025 to December 2026. [compiled/attribute_dates.csv](../compiled/attribute_dates.csv) gives the date of each field. They are the state of today and not of the year of a crash.
11. Coverage differs between regions and years. [compiled/coverage.csv](../compiled/coverage.csv) shows for each region and year how many crashes have a place, how many roads have a speed limit, lanes and a width, and how many sections have a volume. Look there before you choose a region.
12. A record can belong to several clusters. Do not add a cluster field over clusters.
