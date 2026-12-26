# Files for use that is neither commercial nor advertising

The two files in this folder hold figures of Trafiroutes, the traffic information site of the Service public de Wallonie, Mobilité et Infrastructures. The site permits the free use of its figures with the source named, when the use is neither commercial nor advertising (page Mentions légales of https://trafiroutes.wallonie.be, read on 25 December 2026). These are not open data in the usual sense, so the files are kept apart. No other file of this dataset holds a value from them.

If your work is commercial, leave this folder out or ask the holder.

Name as source: Service public de Wallonie, Mobilité et Infrastructures, Trafiroutes, https://trafiroutes.wallonie.be/trafiroutes/ficheinfo/59/

| File | One row is | Rows |
|---|---|---|
| wallonia_section_volumes.parquet | a section, a direction and a year (2024 or 2025) | 23,945 |
| wallonia_section_volumes_month_2025.parquet | a section, a direction and a month of 2025 | 144,060 |

The fields are in [DATA_DICTIONARY.md](../DATA_DICTIONARY.md), section noncommercial. The files are made by code/add_volumes.py from the two workbooks of the source, read on 25 December 2026.

## Limits

- The page of the source calls the values count data. Every section has a value, also on small roads. The source does not say which sections have a counter and which values are estimated.
- 2024 and 2025 cannot be compared with each other. In 2025 the vehicle kilometres of all sections are 10% higher, and the heavy vehicles of the median section 41% higher, so the way of working or the vehicle classes differ between the two workbooks. Use 2024 for a level, and the months of 2025 with each other. The field comparable_with says this in each row. The workbook of 2024 calls the classes VL (S) and PL (ML), that of 2025 VL, PL and OBU. The source does not explain the difference.
- The source gives no coordinates. The middle of a section was set between the kilometre posts of the open road network of Wallonia (table reference_points). 9,783 of 11,940 sections of 2024 and 9,819 of 12,005 of 2025 have a place. The others are mostly ramps and branches with a letter; about 80 per year lie between two posts whose distance on the map does not agree with their kilometres.
- 14 sections of 2024 have no number in the source. 145 monthly values are empty, on 72 sections. The yearly value of these sections is the mean of the months that have one (field months_with_value).

## Check

On five motorways at the border between the regions (A3, A4, A8, A13 and A17) the volumes of both directions were compared with the counts of the Vlaams Verkeerscentrum on the nearest Flemish segment. The ratio of Wallonia to Flanders is 0.96 to 1.10 in 2024 and 0.90 to 1.15 in 2025.
