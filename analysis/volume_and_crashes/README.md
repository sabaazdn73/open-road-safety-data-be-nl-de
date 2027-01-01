# Do injury crashes follow the volume of the same road?

A study with the tables of this dataset. Belgium (Flanders) and Germany 2017 to 2025, the Netherlands 2016 to 2025 (the Dutch motorways in the model 2016 to 2023). Written on 26 December 2026 and calculated again with the corrected volumes of versions 2.0.1 and 2.0.2 of the dataset.

## Question

Crash prediction models compare many roads with each other. Their exponent of the traffic volume says how many more crashes a road with more traffic has. The same exponent is often used for another question: what happens when the volume of one road changes? This study asks whether the two exponents are the same.

An exponent of 1 means that 10% more traffic goes with 10% more crashes, 0.5 with about 5% more, and 0 with no change.

## Result

![Change of injury crashes for 10% more volume, between roads and on the same road](exponents.png)

*Point: estimate. Line: 95% interval, drawn as 1.96 standard errors. Grey, for motorways only: 95% interval of the pooled value of 17 estimates for freeways [1, Table 10]. With the t distribution of the text the Dutch interval on the same road is -1 to +48% and holds zero. The Belgian value on the same road is not certain in size or sign (see below).*

- **Between roads** no difference was found between the motorways of the three countries (p 0.22). The exponents are 1.32 (0.25) in Belgium, 1.02 (0.14) in the Netherlands and 1.26 (0.04) in Germany (standard error in brackets). The Belgian value rests on the ring roads of Brussels and Antwerp: without them it is 0.98 (0.14). The three are close to published values: 1.31 for freeways from 17 estimates, or 1.17 from 12 estimates without one group of authors [1, Table 10], and 1.20 to 1.24 for rural motorways in Italy [3, Table 3].
- **On the same road** the motorways of Belgium and Germany differ (p <0.001, t distribution with 26 degrees of freedom).
  - Belgium, motorways: -0.70 (0.31), 95% interval -1.34 to -0.06. The value is smaller than the exponent between roads (p <0.001). On the same road crashes did not rise with the volume as they do between roads. Neither the size nor the sign of the value is certain. It rests on the later years: before the correction it is -0.08 (95% interval -0.92 to 0.76) for 2017 to 2021 and -1.11 (-1.57 to -0.64) for 2022 to 2025. This split was tried after the results, and the way in which the place of a crash is recorded on motorways changed in April 2022. It also rests on the marks of doubtful volumes: with the 14 marked volumes put back it is -0.27 (-0.78 to 0.23), before the correction. Other choices of data give -1.43 to -0.33, and four of them have intervals that hold zero (without the ring roads R0 and R1, with year effects per province, from pairs of years, and without the section named next). With the two choices named before (the years 2017 to 2021, and the doubtful volumes put back) and the estimate from the neighbouring counting places (-1.05 to 0.47), seven variants have an interval that holds zero, and the values run from -1.43 to -0.08. A few sections decide the size. One is the inner ring of Brussels between Wezembeek-Oppem and Tervuren. Its volume fell to about half from spring 2024 to early 2025, also on the stretches beside it, and 2024 has 11 injury crashes against 1 to 3 in the other years. The register of AWV has works between km 21.0 and 25.9 of the ring from 18 March 2024 to 28 February 2025, which reach into the southern end of this section. Less traffic and works came together there, so the exponent mixes their effects. Without this section the value is -0.52 (0.29), 95% interval -1.12 to 0.09. The road, the registration and the recorded place may also play a part; this was not tested.
  - Germany, motorways: 0.84 (0.24). Crashes rise with the volume of the same road. No clear difference from the exponent between roads was found (p 0.09); the 95% interval runs from 0.35 to 1.32, and the answer depends on the size of the counting error.
  - Germany, federal roads with one carriageway: 1.02 (0.17). No difference from the exponent between roads was found (p 0.15). Without the years with a flagged jump of the volume the value is 1.25 (0.20), which is higher than between roads. One exponent does not fit all changes: it is 1.84 (0.27) for changes within 10% of the median of the section and -0.05 (0.22) for falls beyond that.
  - Netherlands: the interval is too wide for an answer.

On Flemish motorways the exponent between roads did not describe what happened on the same road. The German data do not decide the question. This suggests that the exponent needs a check before it is used for a change on one road. The study shows relations and no causes.

## Data and rules

Tables [road_sections](../../guide/tables.md) and road_section_years: one row per section of road and year, with the volume and the injury crashes. The main rules were fixed before the results were seen; no dated plan was published, so a reader cannot check this. Three choices came later: the limit of half the length for built-up areas, the class of the Dutch state roads, and leaving out the ring roads among the regional roads of Flanders.

- only observed volumes that are marked plausible, no modelled ones;
- a section needs three such years or more;
- on the same road it also needs at least one crash, because a section without a crash holds no information in a model with section effects; between roads these sections stay in;
- a new series of the source (Netherlands 2016, 2020 and 2024) counts as a new section;
- only sections that share no road segment with each other (no_overlap), of 160 m or longer;
- built-up area: half of the length or more inside it (built_up_share). For Germany this is not known, so its federal roads can include built-up stretches;
- Dutch state roads that are no motorway count as roads with separate carriageways;
- the Belgian class motorway is the network of the Verkeerscentrum. It holds some main roads that are no motorway by law: parts of R4, and N16, N31, N49, N177, N186 and B402, with at most 6% of the crashes of the class.

| Step | Choice | Source |
|---|---|---|
| Unit | section of road with one volume, 160 m or longer | [3], pp. 130 to 131 |
| Class of road | motorway; outside built-up areas with one carriageway or separate ones; built-up area | [4], B.I-04, B.I-06 and B.I-08 to B.I-10 |
| One model per class | a model for mixed classes pulls the exponent towards 1 | [5], pp. 7 to 12 |
| Exponent on the same road | Poisson regression with an effect per section and per year | [6], p. C32; [7], pp. 1 to 2 |
| Exponent between roads | crashes = exp(b0) x length x volume^b1, with an effect per year | [2], eq. 2; [3], eq. 4 and 6 |
| Both in one model | volume split into the mean of the section and the deviation from it | [8], eq. 12 |
| Standard errors | clustered by road number | [9], section IV |
| Counting error | measured on pairs of counters, and removed from the slope | [10], eq. 1.4, 1.9 and 1.10; [11] |
| Three countries, and roads of one class | random effects, variance of Paule and Mandel, Q-profile interval | [12], section 3.7 |
| Shape of the model | cumulative residuals along the volume | [3], p. 132 |

## Each country and class

Exponent of injury crashes, standard error in brackets. The corrected value is the value divided by 1 - e2 (1 - 1/T) / v. Here e2 is the variance of the counting error, T the mean number of years per section, and v the variance of the logarithm of the volume on the same road after the year effects. The standard error of the corrected value includes an uncertainty of 20% in the counting error. The p values use the t distribution with the number of roads minus one.

| Country | Class | Sections, between roads | Sections, same road | Roads | Injury crashes | Between roads | Same road | Same road, corrected | p of the difference |
|---|---|---|---|---|---|---|---|---|---|
| Belgium | motorway | 882 | 810 | 27 | 11,179 | 1.32 (0.25) | -0.59 (0.26) | -0.70 (0.31) | <0.001 |
| Netherlands | motorway | 3,503 | 1,949 | 39 | 5,124 | 1.02 (0.14) | 1.33 (0.62) | 2.00 (1.03) | 0.35 |
| Netherlands | outside, separate carriageways | 343 | 147 | 30 | 296 | 0.96 (0.25) | 1.05 (1.04) | 1.25 (1.24) | 0.82 |
| Netherlands | outside, one carriageway | 324 | 138 | 81 | 234 | 0.29 (0.17) | -0.22 (0.62) | -0.26 (0.75) | 0.48 |
| Germany | motorway | 1,039 | 1,031 | 101 | 29,631 | 1.26 (0.04) | 0.72 (0.20) | 0.84 (0.24) | 0.09 |
| Germany | outside, separate carriageways | 144 | 138 | 73 | 2,304 | 0.85 (0.19) | 0.20 (0.40) | 0.23 (0.46) | 0.23 |
| Germany | outside, one carriageway | 652 | 633 | 241 | 13,586 | 0.77 (0.07) | 0.95 (0.16) | 1.02 (0.17) | 0.15 |

The two Dutch classes that are not motorways have fewer than 300 crashes each. For the Dutch motorways only 2016 to 2023 is used: the series that starts in 2024 has two years, and a section needs three. No conclusion is drawn from them.

### Regional roads of Flanders

The noise maps give one volume per section, at the level of 2019. Only the comparison between roads is possible. The file holds roads with more than 3 million vehicles a year (about 8,200 a day), and its source does not say which volumes were counted. Crashes of 2017 to 2019. The ring roads of Brussels (R0) and Antwerp (R1) are left out, because they carry the traffic of a motorway. They were first in these classes, and were taken out after a check of the results.

| Class | Crashes of | Sections | Roads | Crashes | Between roads |
|---|---|---|---|---|---|
| outside, separate carriageways | all injury crashes | 1,700 | 209 | 4,764 | 0.72 (0.08) |
| outside, separate carriageways | one vehicle | 1,700 | 209 | 862 | 0.52 (0.10) |
| outside, separate carriageways | rear-end | 1,700 | 209 | 1,407 | 1.02 (0.09) |
| outside, separate carriageways | with a pedestrian or cyclist | 1,700 | 209 | 998 | 0.59 (0.17) |
| outside, separate carriageways | not at a junction | 1,700 | 209 | 3,339 | 0.72 (0.10) |
| outside, one carriageway | all injury crashes | 1,187 | 183 | 2,667 | 0.76 (0.12) |
| outside, one carriageway | one vehicle | 1,187 | 183 | 414 | -0.12 (0.18) |
| outside, one carriageway | rear-end | 1,187 | 183 | 722 | 1.19 (0.17) |
| outside, one carriageway | with a pedestrian or cyclist | 1,187 | 183 | 605 | 0.70 (0.18) |
| outside, one carriageway | not at a junction | 1,187 | 183 | 1,908 | 0.73 (0.12) |
| inside built-up area | all injury crashes | 1,928 | 230 | 6,522 | 0.83 (0.09) |
| inside built-up area | one vehicle | 1,928 | 230 | 606 | 0.46 (0.12) |
| inside built-up area | rear-end | 1,928 | 230 | 1,258 | 0.91 (0.11) |
| inside built-up area | with a pedestrian or cyclist | 1,928 | 230 | 2,684 | 0.93 (0.12) |
| inside built-up area | not at a junction | 1,928 | 230 | 4,356 | 0.77 (0.09) |

### Type of crash

| Country | Class | Crashes of | Crashes | Between roads | Same road, corrected |
|---|---|---|---|---|---|
| Belgium | motorway | one vehicle | 2,578 | 0.59 (0.09) | 0.82 (0.52) |
| Belgium | motorway | rear-end | 5,966 | 1.58 (0.23) | -1.02 (0.39) |
| Netherlands | motorway | one vehicle | 1,084 | 0.40 (0.11) | 2.07 (0.96) |
| Netherlands | motorway | rear-end | 2,653 | 1.30 (0.16) | 3.46 (2.06) |
| Netherlands | motorway | damage only | 120,813 | 1.10 (0.11) | 2.28 (0.86) |
| Netherlands | outside, separate carriageways | damage only | 4,200 | 1.06 (0.15) | 1.13 (0.78) |
| Netherlands | outside, one carriageway | damage only | 2,167 | 0.90 (0.11) | 0.53 (0.57) |
| Germany | motorway | one vehicle | 7,383 | 0.36 (0.06) | 0.14 (0.23) |
| Germany | motorway | rear-end | 14,988 | 1.75 (0.06) | 1.43 (0.43) |
| Germany | outside, one carriageway | one vehicle | 2,879 | 0.02 (0.12) | 0.53 (0.25) |
| Germany | outside, one carriageway | rear-end | 3,791 | 1.44 (0.08) | 1.70 (0.30) |

Between roads, crashes of one vehicle have a smaller exponent than rear-end crashes, as in [1, Table 3]. On the same road this order does not hold in Belgium.

### The three countries together, motorways

| Crashes of | Exponent | Mean of the three | Spread between them | p equal | p equal, Belgium and Germany only |
|---|---|---|---|---|---|
| all injury crashes | between roads | 1.22 (0.07) | 0.08 | 0.22 | 0.82 |
| all injury crashes | same road, corrected | 0.52 (0.75) | 1.17 | <0.001 | <0.001 |
| one vehicle | between roads | 0.44 (0.07) | 0.09 | 0.10 | 0.03 |
| one vehicle | same road, corrected | 0.71 (0.50) | 0.68 | 0.09 | 0.23 |
| rear-end | between roads | 1.57 (0.14) | 0.19 | 0.03 | 0.47 |
| rear-end | same road, corrected | 0.81 (1.19) | 1.82 | <0.001 | <0.001 |

The p values of this table use the chi-square distribution and take the standard errors as known, so they are somewhat too small. Where p is small, the countries have no common exponent, and the mean has no practical meaning. With three countries the spread is very uncertain.

### Each road

[results/roads.csv](results/roads.csv) holds 592 rows for 530 roads (a road with sections of more than one class has a row per class) with their crashes, volumes and, for the 231 rows (222 roads) with enough data, the exponent on the same road. The exponent of a single road is very uncertain. The column slope_shrunk therefore holds a weighted mean of the road and its class: the less certain the road, the closer to the class. For German motorways no spread between the roads was found, so they all have the value of the class.

## How sure is this?

**Counting error.** A random error in the volume pulls the exponent on the same road towards 0. Pairs of permanent counters in one section in Germany give an error of 2.0% for one yearly volume. That rests on 14 pairs, 7 on motorways and 7 on federal roads. The motorway pairs alone give 1.1%, and with that value the difference between the two exponents of German motorways would be clearer. The value of 2.0% is slightly too low, because the mean of each pair was not counted as an estimated value. With 2.15% the exponent for German motorways is 0.87 (0.26) in place of 0.84 (0.24), and p rises from 0.09 to 0.13. No conclusion changes ([results/later_checks.csv](results/later_checks.csv)). The quality tests of this dataset use other rules and give 5.1% for the Dutch provinces (METHODS.md). Belgium and the Dutch state roads have no such pairs, and the same value was assumed for them. The provinces of the Netherlands give 4.1% (42 pairs). The next table shows what another error would do. The standard errors of this table and of the tables after it leave out the uncertainty of the counting error, so they are smaller than in the main table.

| Country | Class | Assumed error of a yearly volume | Same road |
|---|---|---|---|
| Belgium | motorway | 0.00% | -0.59 (0.26) |
| Belgium | motorway | 1.10% | -0.62 (0.27) |
| Belgium | motorway | 1.95% | -0.70 (0.31) |
| Belgium | motorway | 3.00% | -0.93 (0.41) |
| Netherlands | motorway | 0.00% | 1.33 (0.62) |
| Netherlands | motorway | 1.10% | 1.49 (0.70) |
| Netherlands | motorway | 1.95% | 2.00 (0.94) |
| Netherlands | motorway | 3.00% | 6.69 (3.15) |
| Germany | motorway | 0.00% | 0.72 (0.20) |
| Germany | motorway | 1.10% | 0.75 (0.21) |
| Germany | motorway | 1.95% | 0.84 (0.24) |
| Germany | motorway | 3.00% | 1.10 (0.31) |
| Germany | outside, separate carriageways | 0.00% | 0.20 (0.40) |
| Germany | outside, separate carriageways | 1.10% | 0.21 (0.42) |
| Germany | outside, separate carriageways | 1.95% | 0.23 (0.46) |
| Germany | outside, separate carriageways | 3.00% | 0.30 (0.58) |
| Germany | outside, one carriageway | 0.00% | 0.95 (0.16) |
| Germany | outside, one carriageway | 1.10% | 0.97 (0.16) |
| Germany | outside, one carriageway | 1.95% | 1.02 (0.17) |
| Germany | outside, one carriageway | 3.00% | 1.12 (0.18) |

A second way needs no value for the error. It compares pairs of years at different distances [10]. It gives 1.04 for German motorways (95% interval 0.47 to 1.66, from whole roads drawn again) and 1.02 (0.59 to 1.43) for German federal roads with one carriageway. For Belgian motorways it gives -0.66 (95% interval -1.45 to 0.23), so this way does not show whether the value lies below zero. A random error cannot change the sign of the exponent, so it does not explain the Belgian result.

![Result by the number of years between two observations](lags.png)

*Hollow points: fewer than 600 pairs of years, very uncertain.*

**Neighbours.** This way assumes that a counting error at one place does not appear at the next place. For Belgium this is not certain, because the source calculates all volumes itself. The change of the volume was also taken from the two nearest places on the same road, within 15 km. The plan named the volume of other years for this step; the neighbours were chosen instead because the volumes of one place are linked over the years. This gives 0.43 (95% interval -0.10 to 0.79) for German and -0.51 (95% interval -1.05 to 0.47) for Belgian motorways. For Germany the neighbours give a lower value than the pairs of years, but the two intervals overlap. The neighbours rest on 67 of the 101 roads, where the exponent without correction is 0.58 and not 0.72. The question stays open there.

**Simulation.** Crashes were drawn at random with a known exponent on the real volumes. The correction finds the exponent again. With 1.96 standard errors, and without the uncertainty of the counting error, the intervals hold the true value in 90 to 95% of the runs. With the intervals of the main table this is 95% for German and 96% for Belgian motorways. The simulated crashes are independent of each other, and the counting error in it is the assumed one. So it does not test what a wrong value of that error would do.

| Volumes of | True exponent | Found | Found, corrected | 95% interval holds the true value |
|---|---|---|---|---|
| Germany, motorway | 1.0 | 0.88 | 1.01 | 91% |
| Germany, motorway | 0.5 | 0.43 | 0.49 | 92% |
| Belgium, motorway | 1.0 | 0.84 | 0.99 | 90% |
| Germany, outside, one carriageway | 1.0 | 0.94 | 1.01 | 95% |
| Netherlands, motorway | 1.0 | 0.79 | 1.06 | 94% |

**Other choices.**

| Check | Country | Class | Same road | Same road, corrected |
|---|---|---|---|---|
| sections of any length | Belgium | motorway | -0.59 (0.26) | -0.70 (0.31) |
| sections of any length | Netherlands | motorway | 1.33 (0.62) | 2.00 (0.94) |
| sections of any length | Germany | motorway | 0.72 (0.20) | 0.84 (0.24) |
| sections of any length | Germany | outside, separate carriageways | 0.21 (0.40) | 0.24 (0.46) |
| sections of any length | Germany | outside, one carriageway | 0.95 (0.16) | 1.02 (0.17) |
| without years with a flagged jump | Belgium | motorway | -0.66 (0.29) | -0.83 (0.36) |
| without years with a flagged jump | Netherlands | motorway | 1.56 (0.77) | 2.79 (1.38) |
| without years with a flagged jump | Germany | motorway | 0.75 (0.26) | 0.94 (0.32) |
| without years with a flagged jump | Germany | outside, separate carriageways | 0.13 (0.44) | 0.15 (0.52) |
| without years with a flagged jump | Germany | outside, one carriageway | 1.15 (0.18) | 1.25 (0.20) |
| length 500 m or more | Belgium | motorway | -0.62 (0.22) | -0.73 (0.26) |
| length 500 m or more | Netherlands | motorway | 1.38 (0.58) | 2.09 (0.89) |
| length 500 m or more | Germany | motorway | 0.70 (0.21) | 0.82 (0.24) |
| length 500 m or more | Germany | outside, separate carriageways | 0.15 (0.42) | 0.17 (0.48) |
| length 500 m or more | Germany | outside, one carriageway | 0.95 (0.16) | 1.02 (0.17) |
| without sections whose volume varies more than twofold | Belgium | motorway | -0.80 (0.23) | -0.96 (0.28) |
| without sections whose volume varies more than twofold | Netherlands | motorway | 1.31 (0.63) | 2.00 (0.96) |
| without sections whose volume varies more than twofold | Germany | motorway | 0.77 (0.26) | 0.96 (0.33) |
| without sections whose volume varies more than twofold | Germany | outside, separate carriageways | 0.12 (0.45) | 0.14 (0.52) |
| without sections whose volume varies more than twofold | Germany | outside, one carriageway | 1.04 (0.17) | 1.13 (0.19) |
| without sections whose volume varies more than 1.5 times | Belgium | motorway | -1.07 (0.31) | -1.43 (0.41) |
| without sections whose volume varies more than 1.5 times | Netherlands | motorway | 1.36 (0.62) | 2.07 (0.95) |
| without sections whose volume varies more than 1.5 times | Germany | motorway | 0.69 (0.28) | 0.87 (0.35) |
| without sections whose volume varies more than 1.5 times | Germany | outside, separate carriageways | 0.31 (0.50) | 0.38 (0.61) |
| without sections whose volume varies more than 1.5 times | Germany | outside, one carriageway | 1.35 (0.21) | 1.54 (0.24) |
| without the ring roads R0 and R1 | Belgium | motorway | -0.28 (0.30) | -0.33 (0.37) |
| without 2020 and 2021 | Belgium | motorway | -0.82 (0.36) | -0.99 (0.43) |
| without 2020 and 2021 | Netherlands | motorway | 2.03 (0.68) | 3.41 (1.14) |
| without 2020 and 2021 | Germany | motorway | 0.79 (0.28) | 0.94 (0.33) |
| without 2020 and 2021 | Germany | outside, separate carriageways | 0.53 (0.45) | 0.63 (0.54) |
| without 2020 and 2021 | Germany | outside, one carriageway | 0.86 (0.18) | 0.92 (0.19) |
| year effects per state | Germany | motorway | 0.81 (0.20) | 0.96 (0.24) |
| year effects per state | Germany | outside, separate carriageways | -0.34 (0.38) | -0.41 (0.46) |
| year effects per state | Germany | outside, one carriageway | 0.96 (0.15) | 1.03 (0.16) |
| year effects per province | Belgium | motorway | -0.33 (0.32) | -0.40 (0.38) |
| year effects per province | Netherlands | motorway | 1.68 (0.61) | 2.69 (0.98) |

**Small and large changes.** The volume was split into changes within 10% of the median of the section and what lies beyond them. This check was not planned and was added after an independent check of the study. The values are not corrected for the counting error, which weighs most on the small changes.

| Country | Class | Changes within 10% | Falls beyond 10% | Rises beyond 10% | p, small changes and falls equal |
|---|---|---|---|---|---|
| Belgium | motorway | -1.35 (0.43) | -0.08 (0.60) | 3.31 (2.32) | 0.17 |
| Netherlands | motorway | 2.73 (0.67) | -2.55 (1.98) | -1.27 (1.44) | 0.010 |
| Germany | motorway | 0.73 (0.32) | 0.66 (0.43) | 0.74 (0.34) | 0.91 |
| Germany | outside, separate carriageways | 0.25 (0.64) | -0.45 (0.99) | 1.52 (0.98) | 0.57 |
| Germany | outside, one carriageway | 1.84 (0.27) | -0.05 (0.22) | 0.39 (0.52) | <0.001 |

**Shape.** Between motorways one power of the volume does not fit the whole range: only 23% (Belgium) and 52% (Germany) of the sections lie inside the band of two standard deviations. The exponent between roads is an average over the range. With speed limit and lanes in the model it is 1.05 (0.20) in Belgium and 1.13 (0.20) in the Netherlands. With the speed limit in the model it is 1.56 (0.09) in Germany, on the third of the crashes for which the limit is known.

## Limits

- The number of registered crashes in the Netherlands changed over the years in a different way per region. An effect per year removes only what is the same everywhere.
- The volumes are yearly. Congestion and the hours of the day are not in the model.
- Volumes that do not fit for years changed the Belgian result. In version 2.0.1 it was -0.33 (0.25), because the volumes of a stretch at Lokeren and one on the R2, marked as plausible, did not fit the stretches beside them or stood for a closed road. A further ten stretches of Flemish motorways do not fit the volumes of their ramps (METHODS.md, section 3), and eight of them are in this study. Without these the value is -0.75 (0.31). Smaller errors of this kind can remain.
- Works, new lanes and other changes of a road over the years are not in the model. They can change volume and crashes together. The split of the Belgian years above was tried after the results and was not planned.
- Crashes in Germany belong to the nearest link of a road network, at most 30 m away. This match was not tested against another source.
- The place of the Belgian crashes is recorded in another way since April 2022 (LIMITS.md), and this can move crashes between the two carriageways of a motorway.
- In Germany a section leaves out other lines of the road that lie beside a part of it, with their crashes and their length (263 of the 1,374 motorway sections of 160 m or longer without overlap, from which the 1,039 of this study come, LIMITS.md).
- Belgian and German sections include the crashes at junctions; Dutch sections do not.
- References 1, 4 and 6 to 12 were read in the parts named above, and not in full.

## Repeat

```
pip install numpy pandas pyarrow scipy matplotlib pyproj
python analysis/volume_and_crashes/run.py            # 2 minutes, writes results/
python analysis/volume_and_crashes/simulate.py       # 1 minute
python analysis/volume_and_crashes/later_checks.py   # 5 minutes, checks added in version 2.0.1
python analysis/volume_and_crashes/figures.py
```

The main exponents were computed a second time with separate code and agree.

| File in results/ | Content |
|---|---|
| classes.csv | exponent between roads and on the same road, per country, class and type of crash |
| belgium_regional_between.csv | regional roads of Flanders, between roads |
| roads.csv, roads_spread.csv | each road, and the spread of the exponent between the roads of a class |
| three_countries.csv | mean and spread of the three countries |
| counting_error.csv | result for other values of the counting error |
| lags.csv, lags_line.csv | pairs of years at a distance of 1 to 8 years, and the line through them |
| instrument.csv | change of the volume taken from the neighbours |
| between_with_features.csv | between motorways, with speed limit and lanes |
| cumulative_residuals.csv, cumulative_residuals_share.csv | shape of the model |
| checks.csv | other choices of data and model |
| size_of_change.csv | small and large changes of the volume apart |
| later_checks.csv | checks added later: roads drawn again, another counting error, single sections, the years apart, and the doubtful volumes put back |
| simulation.csv | crashes drawn with a known exponent |

## References

1. Høye A. K., Hesjevoll I. S. (2020). Traffic volume and crashes and how crash and road characteristics affect their relationship: a meta-analysis. Accident Analysis and Prevention 145, 105668. https://doi.org/10.1016/j.aap.2020.105668
2. Elvik R., Høye A. K. (2023). Changes over time in the relationship between road accidents and factors influencing them: the case of Norway. Accident Analysis and Prevention 183, 106989. https://doi.org/10.1016/j.aap.2023.106989
3. Cafiso S., D'Agostino C., Persaud B. (2018). Investigating the influence of segmentation in estimating safety performance functions for roadway sections. Journal of Traffic and Transportation Engineering (English Edition) 5(2), 129 to 136. https://doi.org/10.1016/j.jtte.2017.10.001
4. Eurostat, UNECE, ITF (2026). Glossary for transport statistics, 6th edition. KS-01-25-048-EN-N.
5. Dickerson A., Peirson J., Vickerman R. (2000). Road accidents and traffic flows: an econometric investigation. Economica 67, 101 to 121. Read as working paper 98/9, University of Kent, 1998.
6. Wooldridge J. M. (2023). Simple approaches to nonlinear difference-in-differences with panel data. The Econometrics Journal 26(3), C31 to C66. https://doi.org/10.1093/ectj/utad016
7. Correia S., Guimarães P., Zylkin T. (2020). Fast Poisson estimation with high-dimensional fixed effects. The Stata Journal 20(1). Read as arXiv 1903.01690.
8. Bell A., Jones K. (2015). Explaining fixed effects: random effects modeling of time-series cross-sectional and panel data. Political Science Research and Methods 3(1), 133 to 153. https://doi.org/10.1017/psrm.2014.7
9. Cameron A. C., Miller D. L. (2015). A practitioner's guide to cluster-robust inference. Journal of Human Resources 50(2), 317 to 372. Read as the version of the authors.
10. Griliches Z., Hausman J. A. (1986). Errors in variables in panel data. Journal of Econometrics 31, 93 to 118. Read as NBER technical paper 37.
11. Gilardi A., Borgoni R., Presicce L., Mateu J. (2023). Measurement error models for spatial network lattice data: analysis of car crashes in Leeds. Journal of the Royal Statistical Society Series A. Read as arXiv 2201.02394v2.
12. Veroniki A. A. and others (2016). Methods to estimate the between-study variance and its uncertainty in meta-analysis. Research Synthesis Methods 7(1), 55 to 79. https://doi.org/10.1002/jrsm.1164
