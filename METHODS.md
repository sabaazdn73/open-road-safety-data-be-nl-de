# Methods of cleaning, joining and classification

This file explains how records are screened for errors, how records of the same bridge are joined, how a crash gets its road segment, and how the class of road works is read from a text. Section 2 starts from the kinds of data in this repository, because the kind of data decides which method fits. Sections 3 to 7 cover five tasks. Each compares methods or rules, tests them on the data of this repository with a known answer, and gives the reason for the method in use. The scripts, the results and the samples are in [methods/](methods/). Section 10 explains the technical terms.

| Task | Methods compared | Method in use | Result of the test |
|---|---|---|---|
| Find wrong yearly traffic volumes | limits and rules; robust statistics; machine learning without labels | a rule and an isolation forest together, and a comparison with the counting places nearby | with errors of one single year put into 1% of the volumes: 82% of the flagged volumes are wrong ones, and 74% of the errors are found. Errors that last two years or more are nearly all missed; for the Flemish motorways a test of the balance with the next stretch finds a part of them |
| Join records of one bridge | rules of distance; clustering; probabilistic linkage; supervised learning | the identifier of the source; where there is none, rules of distance and kind | Belgium: 72 of 74 joined records lie at the right road. Netherlands: 133 of 134 joined records have the right complex; of the 129 whose own structure code is in the register of outlines, 123 have the right structure. Germany, a simple rule of distance: 94% of the joined pairs are right. Two thirds of the pairs in that register have one and the same position, so this is an easier task than a join of two registers |
| Find the road segment of a crash | nearest line; nearest line with a check on other lines; probability; road name | the nearest line within 10 m, marked certain only when no other line is near | a certain answer is right for 99.98% or more while the point is up to 10 m off. This follows from the limits of the rule; beyond 10 m the share falls, to 53% (Netherlands) and 72% (Flanders) at 20 m. Not tested for Germany. The answer is given for 49 to 76% of the crashes in the test that were moved by 2 to 10 m. In the published table 42% of the joined crashes of Belgium have one, because junctions are included |
| Read the class of road works from the text | word lists; clustering of texts; supervised learning | word lists; a text model for one class that the lists miss | Flanders only. Word lists: 93% right, an answer for 45% of the records. The lists hold terms and names of the Flemish road agency, so this result does not hold for other texts. Text model for road equipment and roadside: 146 of 148 records of two samples right. The Dutch texts were not tested |
| Cut a road into sections with one volume, and put the nodes of a junction together | fixed distances against pairs of counters and against the numbers of the source | the extent of the source where there is one; otherwise from the counter to the next junction. Nodes joined by a line of at most 20 m | Germany, up to 4 km: volumes of two counters in one section differ by 4 to 10%, in two sections by 12 to 30%. Dutch provincial roads: 18% against 20% for pairs at the same distances, so the section hardly helps there. Junctions: F1 0.82 against the Dutch numbers |

![Results of the four tests](methods/methods.png)

*Results of the tests. Methods in use are in bold; in b none is, because the German list has the number of the structure. a: mean of 20 runs on 185,846 yearly volumes with 1% known errors. b: 51,989 parts of bridges in Germany. c: 100,000 crashes in the Netherlands and 60,126 in Flanders whose point was moved by a known distance. d: 14,311 records of road works in Flanders.*

## 1. Principles

1. **Three steps.** Data cleaning is a repeated process of screening, diagnosing and editing [1]. This repository screens and diagnoses. It edits a value only where the source itself shows the right one, and then says so in a field.
2. **Mark, do not repair.** A user must be able to see the value that the source gives. Values of a source therefore stay as they are, and a separate field says what was found. Automatic repair has a cost: in a comparison of 12 repair algorithms on 12 datasets, most of them introduced more errors than they removed in the majority of cases. The authors still find repair worthwhile when the algorithm is chosen for the data and the use [2]. That choice belongs to the user of the data.
3. **Test limits, do not assume them.** Limits set by experts can be inaccurate for series of numbers [3]. The two limits that decide most, the size of a jump and the distance between two parts of a bridge, were varied, and the results are given below.
4. **Use the place.** Two records of one object seldom have exactly the same position, so rules that compare equal values fail on coordinates. A cleaning system that also used the values of the neighbourhood corrected far more errors in collision records of New York, mostly empty fields, than the same system without them [4].
5. **Combine methods that look at different things.** In section 3 a volume is flagged with more certainty when a rule, a method without labels and the place nearby agree. A combination of many detectors was also more accurate and more stable than one detector in [5], where they were decision trees.
6. **Let the data choose the method.** A newer or more complex method is used only where a test on these data shows that it is better, and where its conditions hold.

## 2. The data and the methods that fit them

| Data | What they are like | What follows | In use | Does not fit |
|---|---|---|---|---|
| **Crashes**, 3.8 million | Rare events. In nine or ten years 7% of the 0.61 million road segments of Flanders and 9% of the 1.68 million of the Netherlands have a crash whose segment is certain, and the variance of the number per segment is 6.5 and 71 times the mean. Crashes with slight injury or damage only are often missing from police files, and those of cyclists and motorcyclists most [13, 14] | A segment with many crashes is no error by itself: it can be long or busy, so compare per kilometre and with the traffic. Missing records are not missing at random | Lists of values, logical rules, and the totals of the statistical offices beside the files (compiled/official_totals.csv) | Removal of outliers, and filling in of missing crashes |
| **Yearly traffic volumes**, 210,917 | Numbers between about 550 and 97,000 (1% and 99%), hardly ever 0. Half of the places have four years or fewer (in Belgium 13), the longest has 23. All places of a source change together in some years, as in 2020 (Germany -14%, main roads of Flanders -21%), and a source can change its method | Compare ratios and not differences. Take out the change that all places share. Compare a year with the years beside it | Section 3 | One limit for all places, and models that learn from long series |
| **Registers of bridges**, 70,463 records | No identifier in common between most registers. A name is given for 99.6% of the records in Germany, 94% in the Netherlands and 14% in Belgium, a year of construction for 97%, 51% and 0.3%. Registers do not agree on what one bridge is | Identifier first, then the place. The other fields can confirm a join only where they are filled | Section 4 | Weights for fields that are mostly empty, and clustering that looks for changes in density (HDBSCAN): 75% of the German bridges have a single part |
| **Points of crashes and counting places** on 2.3 million road segments | One point with no track of the vehicle. Of the joined crashes in Belgium more than half lie on the line and 95% within 2.5 m; for 58% another line lies at most 10 m farther, mostly at junctions and parallel carriageways. Counting places lie beside the road: 95% within 11 m in Belgium | The nearest line, and a separate field that says whether another line is as near | Section 5 | Map matching made for the tracks of vehicles: it needs the points before and after, which a crash record does not have [15] |
| **Descriptions of road works**, 49,624 of AWV | Short: half of them have five words or fewer. Dutch, with technical terms and abbreviations that return often | Single words carry the class | Section 6 | Methods that learn from sentences and long texts |
| **Periods of road works**, 0.76 million | Plans, not measurements. An open end is often a date far ahead | Rules of logic: the end is not before the start, the dates are possible, the end is no placeholder | 3,728 periods in Belgium are marked in period_doubtful: 3,347 have a placeholder as end, 360 are longer than ten years | Statistical outliers of the length, and means of the length without a look at these marks |
| **Classes of condition** of bridges | Ordered classes. The scale differs per register, and the steps are not equal | Keep the class and name its scale (condition_scale) | No conversion between scales | A mean over scales, or one scale for all countries |
| **Speed limits and limits of mass and size** | Legal values from a short list | A value outside the list is an error; two sources can be compared | Lists of values, and fields such as speed_plausible | Means of two values, and outliers by distance from the mean |

## 3. Wrong yearly traffic volumes

**Task.** The table traffic_per_year holds one volume per counting place and year from eleven sources. An error can be a value of one direction in place of two, a misplaced decimal or digit, or the value of another place.

**Methods.**

| Family | Method in the test | What it needs | Weak point |
|---|---|---|---|
| Rules | Rules of the field value_plausible: more than twice above or below the years before and after, which agree within 20%; or more than three times above or below the median of the place. Rule on the years beside it: a factor of 1.25 or more above both or below both (25% above, 20% below) | knowledge of the subject | a wide limit misses errors, a narrow one flags real changes |
| Robust statistics | Modified z-score above 3.5 [6], and a difference of more than a factor of 1.25 from the median of the place | several values per place | can flag rare but right values |
| Machine learning without labels | Isolation forest, extended isolation forest, k nearest neighbours | the share of rows to flag | gives no reason for a single row |

The learning methods follow a comparison of 33 algorithms on 52 datasets: the extended isolation forest had the highest mean score and the isolation forest the third highest, and k nearest neighbours was best for deviations that are local [7].

Before the comparison the volumes are turned into logarithms, and the change that all places of a source share in a year is taken out. The years beside a volume are the nearest ones that the place has.

**Test.** The true errors of a source are not known. The test therefore puts known errors of five kinds into 1% of the 185,846 volumes of 15,094 places, and lets every method search the same table. This is repeated 20 times. The places have at least five years with more than 100 vehicles per day, and volumes that are already marked as doubtful are left out. Changes below 10% are not counted as errors, so 0.93% of the rows hold one.

| Method | Precision | Recall | F1 | F1 when each method flags 1% | Right volumes flagged, per 1,000 |
|---|---|---|---|---|---|
| Rules of value_plausible | 0.950 | 0.403 | 0.566 | | 0.2 |
| Robust statistics | 0.271 | 0.865 | 0.413 | 0.616 | 21.7 |
| Rule on the years beside it | 0.305 | 0.918 | 0.458 | 0.674 | 19.5 |
| k nearest neighbours | 0.295 | 0.319 | 0.306 | 0.306 | 7.1 |
| Extended isolation forest | 0.649 | 0.701 | 0.674 | 0.674 | 3.5 |
| Isolation forest | 0.690 | 0.747 | 0.717 | 0.717 | 3.1 |
| Rule and isolation forest agree | 0.785 | 0.743 | 0.763 | | 1.9 |
| **The two agree, and no place nearby has the same change** | **0.821** | **0.735** | **0.776** | | **1.5** |

The standard deviation between the runs is 0.015 or less. The three learning methods flag exactly 1% of the rows, close to the share of errors that was put in. The two rows that combine the rule with the isolation forest share this advantage. The remaining methods do not have it, so the fifth column lets each method flag its 1% most unusual rows. Volumes that the rules of value_plausible had marked are not in the table, which favours the precision of these rules.

The method in use by country, at 1% errors:

| Country | Volumes in the test | Sources | Precision | Recall | F1 |
|---|---|---|---|---|---|
| Belgium (Flanders) | 38,093 | loops of AWV 2007 to 2016, Verkeerscentrum 2013 to 2026 | 0.840 | 0.761 | 0.799 |
| Netherlands | 115,503 | INWEVA and four provinces | 0.782 | 0.720 | 0.750 |
| Germany | 32,250 | BASt | 0.959 | 0.759 | 0.847 |

**The place nearby.** A road that is closed or widened changes the volume at several counting places at once. For each jump the three nearest other places of the same source, road and directions within 5 km are compared in the same years. Of the errors put in on purpose that the rule flags and that have such a place, 1.8% (458 of 24,979) seem confirmed. Of the jumps in the published data that have one, 32% (903 of 2,825) are confirmed. These can be changes of the traffic. They can also be one error that a source passes to several sections: 621 of the 903 are volumes that INWEVA derived, corrected or took from a model.

**Choice.** The rules of value_plausible miss 60% of the errors. Their precision cannot be judged here, because the volumes that they had marked were left out. The rule on the years beside it finds 92%, and flags many right volumes. With the isolation forest and the place nearby, 74% are found, and four of five flagged volumes are wrong when 1% of the volumes hold an error of one single year. In the published data the share of errors is not known, and so neither is the share of right flags. Each flag still has a reason that can be read: the ratio to the years beside it.

**In the data.** value_plausible keeps its rules. Four new fields stand beside it. jump_ratio is the volume divided by what the years beside it lead to expect. jump_check is "no jump", "one method" (the rule) or "two methods". jump_years is 1 for the first and the last volume of a place, which have one year beside them. jump_nearby is "yes" or "no" for a jump with a place nearby. Of 185,831 volumes, 1,040 are flagged by both methods and 2,288 by the rule alone. A flag asks for a look at the volume and is no proof of an error: works, a new road or an opening during the year give a jump too. In Belgium 139 volumes are flagged by both methods and 300 by the rule alone. An example is the counting place BE-V1510001516 on the R2, with 2,262 vehicles per day in 2025: 19% of what the years beside it lead to expect. The tests above were made with the volumes of version 2.0.1.

**Errors that last: the balance of a motorway.** The number of a stretch of the Verkeerscentrum names its two ends, so the stretch before and after it is known. Between two interchanges a road carries at least as much as inside the interchange next to it, between its exit and its entry, and after the first of two entries at least as much as before it. [code/add_balance.py](code/add_balance.py) looks for periods under two conditions. The ratio to the stretches beside it differs by more than 20% from its own median for twelve months or more, with gaps of at most two months, and in at least half of these months the volume is more than 5% on the wrong side of a stretch that shares an end with it. All months of such a period are marked as doubtful. The period also takes the months before and after it in which the ratio is still more than 10% off, and other months of the same stretch that meet both conditions by themselves (one at Destelbergen, eight at Kruibeke). A few marked months therefore meet neither limit, and every marked month has the same note. Of 1,064 stretches 989 could be compared. In 18 the ratio differs that long, and 7 of these also break the balance:

| Counting place | Road | Months marked | Ratio to its usual level |
|---|---|---|---|
| BE-V2238002272, Lokeren, between the two entries | E17 | 41, July 2019 to November 2022 | 0.59 |
| BE-V4427001520, Destelbergen to Gentbrugge | E17 | 19, August 2019 and April 2020 to September 2021 | 0.66 |
| BE-V3357005179, Kruibeke to Zwijndrecht | E17 | 25, June 2020, November 2023 to March 2025, and July 2025 to January 2026 | 0.69 |
| BE-V5410004490, Ham to Tessenderlo | E313 | 19, December 2023 to June 2025 | 0.73 |
| BE-V3153003157, Wilsele-De Vunt, inside the interchange | E314 | 18, March 2020 to August 2021 | 1.23 |
| BE-V1898002533, Leugenberg to Poldervliet | A12 | 14, February 2018 to March 2019 | 0.80 |
| BE-V4172001510, Waaslandhaven-Noord to Waaslandhaven-Zuid | R2 | 12, and 8 with an older mark, July 2024 to February 2026 | 0.08 |

In Lokeren the count after the entry is 22% to 40% lower than before it in 39 of the 41 months, while the ratio between the stretches before and after the interchange stays the same. The source does not state a cause for any of the seven. A mark says that a volume does not fit the stretch beside it, and not that the counter was wrong. At Leugenberg the other direction and the next stretches fall in the same months, so the flow itself may have changed. At Kruibeke the interchange before the stretch counted almost no vehicles in June 2020, which points to a closure. At Wilsele-De Vunt the volume beside it may be the odd one.

Of the other 11 stretches, four were compared with a stretch that sets a limit and keep the balance. For seven no stretch beside them sets a limit, so the balance could not be tested. The test has this blind side everywhere: it cannot judge a low volume inside an interchange, except between two entries, or a high volume between two interchanges. These 11 have no mark.

The search was repeated with separate code that also adds up the volumes of the ramps. It gives the same months, within a month, for Lokeren, Destelbergen, Kruibeke, Ham and Leugenberg. It reads the R2 as a real change, because the whole road moves, and finds only a small deviation at Wilsele-De Vunt. Ten more stretches do not fit the volumes of their ramps for a year or more: BE-V1754003412, BE-V3381003809, BE-V3248002538, BE-V2533002539, BE-V2538001897, BE-V3719003724, BE-V3540005178, BE-V1517001523, BE-V4863005403 and BE-V5099002946. There a ramp can be wrong as well as the stretch, so they have no mark. Eight of them have a section in road_sections, with 0 to 7 injury crashes in the years concerned. In the Netherlands (state roads) and Germany the same search marks 21 and 4 places, with at most 4 injury crashes in the years concerned; these values are not marked in the files. Another 314 Dutch sections and about 94 German places are out of line and cannot be decided with these data, and about a quarter of the Dutch and two fifths of the German places could not be tested. The limits of 20%, 5% and twelve months are choices of this project and were not tested with known errors. An error in every month of a place, or one shared by a whole road, stays unseen.

**Limits.**

- The share of errors in the sources is not known. With 0.25% errors the precision of the method in use falls to 0.35, with 5% the recall falls to 0.21 ([result_error_share.csv](methods/result_error_share.csv)). In the published data it flags 814 volumes, 0.4%. The share of errors of one single year is therefore probably below 1%. The number says nothing about errors that last two years or more.
- At the first and the last year of a place there is one year to compare with. These rows are 16% of the volumes and 55% of the jumps. A lasting change of the level cannot be told from an error there: precision is 0.65 and recall 0.55, against 0.85 and 0.77 for the others ([result_error_limits.csv](methods/result_error_limits.csv)).
- With a factor of 1.5 or 1.6 in place of 1.25 the rule alone has a better F1 (0.63 and 0.67) and finds fewer errors (86% and 84%). The low limit is kept because the isolation forest removes most of the right volumes.
- An error that lasts is hard to see, because the years beside it hold the same error. In a test with one factor (half, double, or ten times more or less) on neighbouring years of a place, the method in use finds 77% of the errors of one year, 2% of those of two years and 1% of those of five. The isolation forest alone finds 61% and 35% of the last two groups ([result_error_years.csv](methods/result_error_years.csv)). A volume that is wrong in every year of a place cannot be found this way at all.
- Two digits that changed places are found in 36% of the cases only, because the change is often small.

## 4. Records of the same bridge

**Task.** A bridge stands in several registers, and a register can list each part of a bridge apart. Records must be joined when they describe one structure and kept apart when they do not.

**Methods.**

| Family | Method in the test | What it needs | Weak point |
|---|---|---|---|
| Rules (deterministic linkage) | same kind of structure and at most 25 m apart | a few reliable fields | gives no measure of certainty; often less accurate than probabilistic linkage on noisy data [8] |
| Clustering | DBSCAN with a radius of 25 m; HDBSCAN, which finds the density by itself | the position | HDBSCAN looks for changes in density, and most bridges have a single part |
| Probabilistic linkage | model of Fellegi and Sunter with the package Splink: position, name, road, kind, year, length | several independent fields that are filled | needs a limit on the distance as well |
| Supervised learning | gradient boosting on pairs of records | many pairs with a known answer from the same register | cannot be checked where such pairs are missing |

Language models are a further family. In [9] rules need limits set by hand, trained language models need labelled pairs, and large language models used directly show limited spatial understanding at a high cost. They were not tested here.

**Test on Germany.** The list of BASt gives each part of a bridge the number of its structure. The test hides this number, groups 51,989 parts by each method and compares the groups with the 39,789 true bridges. Gradient boosting is tested on federal states from which it did not learn. Precision and recall count pairs of parts. Because the true groups are known, no internal score is needed, such as the one that [10] proposes for clusters without a known answer.

| Method | Precision | Recall | F1 | Bridges exactly right | Of those with several parts |
|---|---|---|---|---|---|
| No join at all | | 0 | | 74.6% | 0% |
| Same position | 0.965 | 0.661 | 0.785 | 93.0% | 77.0% |
| Rule of distance: same kind, at most 25 m | 0.942 | 0.825 | 0.880 | 95.7% | 91.4% |
| The same, and the names alike | 0.979 | 0.761 | 0.857 | 95.8% | 87.0% |
| Clustering: DBSCAN, 25 m | 0.918 | 0.841 | 0.878 | 94.5% | 92.6% |
| Clustering: HDBSCAN | 0.300 | 0.907 | 0.451 | 28.4% | 67.2% |
| Probabilistic linkage, 0.95 | 0.731 | 0.933 | 0.819 | 87.9% | 87.3% |
| Probabilistic linkage, 0.95, at most 25 m | 0.963 | 0.823 | 0.888 | 96.6% | 92.1% |
| Gradient boosting, learned in other states | 0.933 | 0.922 | 0.928 | 96.2% | 95.9% |

The limit of 25 m is not critical: the F1 score is 0.86 at 20 m and 0.88 or 0.89 between 25 and 50 m ([result_linking_distance.csv](methods/result_linking_distance.csv)).

**Test on the Netherlands.** The same rule was tested on 5,154 outlines of KernGIS whose structure code is hidden. At 25 m, 98% of the joined pairs belong to one complex, but only 35% have one structure code (F1 0.42). In this register structures side by side mostly have a code each, in the German list mostly one number.

**Choice.** At one and the same distance the rule, DBSCAN and probabilistic linkage differ little in Germany (F1 0.878 to 0.888). DBSCAN was run with a smallest group of one record, so it joins by the same distance as the rule, without the kind of structure. A test of the family of methods would need another setting. Gradient boosting is better, but it learned from pairs of the same register. In the Netherlands the rule of distance alone finds only 26% of the bridges with several outlines. Three choices follow:

- The identifier of the source comes first wherever it exists, as in the lists of Germany, Flanders and the Dutch state.
- Decks in the Netherlands are joined only when they lie at most 15 m apart and their codes name the same complex, or when they have the same name.
- Records of different registers are joined by the distance to the outline of the bridge (25 m) or to its centre (75 m), after the kind and with the name where there is one. bridge_members keeps the rule and the distance of each join, so that a user can apply a stricter one. [STRUCTURE.md](STRUCTURE.md#clusters) gives all rules.

**Tests of the rules in use between registers.** The rules that join records of different registers were tested in two countries ([result_linking_belgium.csv](methods/result_linking_belgium.csv), [result_linking_outlines.csv](methods/result_linking_outlines.csv)).

| Country | Test | Records | Joined with the rules in use | Of these right | With centres alone |
|---|---|---|---|---|---|
| Belgium | The names of 48 records of the waterway register and 33 of the list of fixed bridges hold a road number, which no rule uses. The outline that is found must lie at this road | 81 | 74 | 72 (97.3%, 95% interval 90.7 to 99.3%) | 70 of 71 joined |
| Netherlands, complex | For 135 of 255 records of the state of the infrastructure the complex, the first two parts of the code, is also in the register of outlines. The code is hidden | 135 | 134 | 133 (99.3%, 95% interval 95.9 to 99.9%) | 128 of 128 joined |
| Netherlands, structure | The same records, only those whose whole code is in the register of outlines | 129 | 129 | 123 (95.3%, 95% interval 90.2 to 97.9%) | 116 of 125 joined |

The outline finds more bridges than the centre alone, with nearly the same share of right ones. The Belgian test shows that the road is right. It does not tell two neighbouring bridges of one road apart, and it is an easy test for the many bridges that have no other one near.

**Limits.** In Germany the task is easier than elsewhere: 77% of the 10,106 bridges with several parts have one position for all their parts, and 796 parts without a position are left out. The F1 score of the rule lies between 0.72 and 0.95 in fifteen federal states and is 0.44 in Bremen, which has 281 parts.

## 5. Road segment of a crash

**Task.** A crash file gives a point, and most analyses need a road segment with its width, speed limit and traffic. For yearly numbers of crashes each crash must be given to one segment [13]. A wrong segment cannot be seen in the result.

**Methods.**

| Family | Method in the test | What it needs | Weak point |
|---|---|---|---|
| Nearest line | the nearest line within 25 m | the point | always answers, also between two carriageways |
| Nearest line with a check | the nearest line within 10 m, certain only when no other line lies within 10 m more | the point | no certain answer at junctions |
| Probability | weights from the distances to all lines within 40 m, answer at 0.95 | an assumption on the error of the point, here 5 m | depends on this assumption |
| Name of the road | the nearest line with the same road number or street | a name in the crash record | the names in the files must agree |

Models that also use the direction of the vehicles do better on motorways: in [15] a neural network gave 15.8% more right matches than the closest line. The open crash files of the three countries give no direction of travel, so this model cannot be used.

**Test.** Both parts of the test start from crashes away from a junction whose segment is known, move the point by a known distance in a random direction, and let each method choose among all lines of the network.

- Netherlands: the source names the segment, and the point lies on it. 100,000 of the 485,019 crashes whose segment is in the network of today.
- Flanders: the source names no segment. The test uses the 60,126 crashes whose point lies on one line only; this line is the answer to be found.

| Network | Point moved by | Nearest line: right | Same road or street: right | **Rule in use: certain** | **of these right** | Probability: answered | of these right |
|---|---|---|---|---|---|---|---|
| Netherlands | 0 m | 99.9% | 99.9% | **76.6%** | **99.99%** | 65.4% | 99.99% |
| Netherlands | 2 m | 99.0% | 99.5% | **70.0%** | **99.99%** | 64.3% | 99.99% |
| Netherlands | 5 m | 92.6% | 95.3% | **60.2%** | **99.99%** | 60.6% | 99.99% |
| Netherlands | 10 m | 75.6% | 81.9% | **49.2%** | **99.98%** | 53.9% | 99.99% |
| Netherlands | 20 m | 56.2% | 67.6% | **31.3%** | **52.5%** | 64.6% | 68.5% |
| Flanders | 0 m | 100.0% | 100.0% | **79.1%** | **100.00%** | 71.7% | 100.00% |
| Flanders | 2 m | 98.5% | 99.2% | **75.6%** | **100.00%** | 70.9% | 100.00% |
| Flanders | 5 m | 94.5% | 96.2% | **69.5%** | **100.00%** | 69.3% | 100.00% |
| Flanders | 10 m | 85.5% | 89.7% | **61.2%** | **100.00%** | 66.6% | 100.00% |
| Flanders | 20 m | 71.2% | 81.1% | **28.2%** | **72.2%** | 71.0% | 84.9% |

The rows of 0 m are the starting point and no test, because the points lie on the line.

**Choice.** The nearest line always gives an answer. When the point is 10 m off, it is wrong for 24% of the crashes in the Netherlands and 15% in Flanders. The rule in use gives fewer answers, and marks as certain only those that stay right while the point is up to 10 m off. This follows from its two limits, and the test confirms it. The probability gives an answer for a few percent more of the crashes at 10 m and is right more often at 20 m. The rule is kept because its two limits can be read and checked for each crash, while the probability rests on an assumed error of the point that is not known per country. The table crash_segments therefore gives the nearest line for all crashes within 10 m, with the field certain, and the user decides. In the Netherlands the number of the source comes first. Where this number has ended, only lines of the same road or street are compared, because the old segment gives their name; the test compares all lines, as the rule for Belgium does.

**Second test, Flanders.** The police record names the kind of road, which the rule does not use. It is compared with the manager of the segment for the 81,754 crashes with a certain segment and a known kind of road.

| Kind of road in the police record | Expected manager | Crashes | Segment has this manager |
|---|---|---|---|
| Motorway | region | 11,984 | 99.9% |
| Regional road | region | 28,449 | 78.1% |
| Municipal road | municipality | 41,321 | 96.3% |

The 21.9% of the regional roads can be wrong joins, or a difference between the two sources in what they call regional. The test cannot tell which.

**Limits.** The test holds for crashes away from junctions; at a junction the crash belongs to the junction (junction_id). It tests the join and not the place that the police recorded. When that place is 20 m off, a certain answer is right for 53% of the crashes in the Netherlands and 72% in Flanders. For Wallonia the files hold the lines of regional roads and motorways only, so crashes on municipal roads there get no segment. In the Dutch file the point is the middle of the segment or a hectometre post and not the place of the crash; the manual (BRON, version 3.0, page 5) gives 200 m as accuracy along a road with posts.

## 6. Class of road works from the text

**Task.** The Agency for Roads and Traffic of Flanders (AWV) gives works a type. For 6,674 of 49,624 records the type is "other", while the description often says what is done.

**Methods.**

| Family | Method in the test | What it needs | Weak point |
|---|---|---|---|
| Rules | word lists for each class | knowledge of the terms | no answer for words that are not in the list |
| Clustering of texts | k-means on weights of words, each cluster named by its most frequent class | the number of clusters | clusters follow the form of the texts and not the class |
| Supervised learning | weights of words (TF-IDF) with a linear support vector machine | records with a known class | forced to choose one of the classes it knows |

A linear model on weights of words was competitive with models of the BERT family on four of six collections of legal texts, and trained hundreds of times faster [11]. Those texts are long, and the descriptions of AWV are short, so the result need not carry over. A review of 2025 describes a study with a similar outcome for texts of a special field [12]. Language models were not tested here.

**Test 1.** 14,311 records whose type names one class, one per works site and class. The type is hidden and found from the description. Records with the same words are never split between learning and testing (five parts).

| Method | Answers | Right answers | Macro F1 |
|---|---|---|---|
| Word lists | 45.3% | 92.8% | 0.579 |
| Clustering of the texts | 100% | 71.6% | 0.669 |
| Linear support vector machine | 100% | 87.2% | 0.836 |
| The same, only where the class leads by 0.5 | 85.5% | 92.6% | 0.819 |
| The same, only where the class leads by 1.0 | 70.5% | 95.8% | 0.747 |

**Test 2.** The records that need a class are not those of test 1: their type is "other". A sample of 100 of them, for which the word lists have no answer and the model is sure (lead of 1.0 or more), was read against the text. The model was right for 79. Test 1 gives 94% for records without an answer of the word lists. Some texts name no class at all ("survey", "urgent repairs"), and the model then mostly answers "pavement". Two further samples were read for the classes that did well. All samples were read once, with the answer of the model in view ([sample_text_classes.csv](methods/sample_text_classes.csv)).

| Class given by the model | Read | Right |
|---|---|---|
| Road equipment and roadside | 148 | 146 (98.6%, 95% interval 95 to 99.6%) |
| Structure | 40 | 31 (77.5%) |
| Pavement | 42 | 24 (57.1%) |
| Cycle path | 4 | 2 |

**Choice.** The word lists stay the first method, because each answer can be traced to a word. In an earlier sample of their answers for this kind of record, 57 of 60 were right. The model is added only for records where the lists have no answer, and only for the class road equipment and roadside with a lead of 1.0 or more, where the samples support it. This gives a class to 989 more records. The field kind_from_text_method says for each record which of the two gave the class.

**Limits.** The class pavement of the model is not published, so a search for works on the pavement of type "other" still misses records.

## 7. Sections of road and junctions

### What is asked

Research on crashes needs a piece of road on which the traffic is the same, and a junction as one place. Cafiso, D'Agostino and Persaud [16] compared four ways to cut rural motorways in Italy into segments. The first follows the Highway Safety Manual: volume and curvature are the same inside a segment. The way in which every feature is constant gave very short segments and the poorest models, because the place of a crash is not exact and most short segments have no crash. For the shortest useful length they cite 0.16 km. The sections here therefore keep only the volume constant. The other features are given as means or shares, and length_m lets a user leave out short sections.

### Sections

Two sources name the extent of a section themselves: INWEVA for the Dutch state roads and the Verkeerscentrum for the Flemish motorways. The noise maps give the sections of the Flemish regional roads. For the German counters and the counting places of Dutch provinces the section is made here: from the counter along the same road to the first junction with a ramp or with a road of importance (Germany) or with another numbered road (Netherlands), at most a fixed distance beyond the road segment of the counter.

Test: pairs of counting places on the same road, both with observed volumes. When their sections share a part, their volumes should be alike ([methods/result_sections.csv](methods/result_sections.csv), median difference of the yearly volumes).

| Road | Distance | Pairs in one section | Difference | Pairs in two sections | Difference |
|---|---|---|---|---|---|
| Germany, motorway | up to 4 km | 12 | 4% | 556 | 12% |
| Germany, federal road | up to 4 km | 10 | 10% | 81 | 30% |
| Netherlands, provincial road | up to 1 km | 66 | 17% | 91 | 12% |
| Netherlands, provincial road | 1 to 2 km | 55 | 22% | 176 | 24% |
| Netherlands, provincial road | 2 to 4 km | 15 | 13% | 388 | 31% |

Pairs in one section also lie closer together than pairs in two sections. With the pairs in two sections weighted to the distances of the pairs in one section, the differences are 4% against 11% on German motorways, 10% against 30% on German federal roads and 18% against 20% on Dutch provincial roads ([methods/result_sections_equal_distance.csv](methods/result_sections_equal_distance.csv)).

In Germany the rule separates pieces of road with a like volume from others, but the pairs are few, and three pairs on federal roads less than 1 km apart differ by 29%. On Dutch provincial roads it does so only beyond 2 km. Below 1 km a pair in one section is less alike than a pair in two sections, because the volume also changes at junctions with municipal roads. The walk therefore ends at most 1 km beyond the segment of the counting place on each side, against 5 km in Germany. A long segment makes a long section: 267 of the 1,156 Dutch sections are longer than 2 km. The volume of a Dutch provincial section is best read as that of its counting place. The field basis tells how the extent is known, and ends why a walk ended.

At 15 segments of the Flemish motorways two sections hold the same segment. In most cases a short stretch lies on the same long segment as the stretch beside it, or one stretch has two numbers. For such a segment no_overlap keeps one section: the one with more years of volume, then the longer one, then the one for which the source draws the longer shape. Until version 2.0.1 the last step was missing, and the lower number of the counting place decided. This changes the choice at three segments: Lokeren (7.4 km), Zwijndrecht (1.1 km) and Groenendaal (0.6 km).

The same pairs show how exact one yearly volume is. The ratio of two counters in one section should not change from year to year. Its spread gives an error of 2.1% for one yearly volume of a German permanent counter (1.2% when the median is used, 14 pairs) and of 5.1% (2.3%, 124 pairs) for a counting place of a Dutch province ([methods/result_sections_error.csv](methods/result_sections_error.csv)). With so few German pairs this number is rough.

### Junctions

The Dutch source numbers the nodes of one junction together. The Belgian register has no such number. The rule for Belgium joins nodes that are connected by a short line. It was tested on the Netherlands, on 588,046 nodes, against the numbers of the source ([methods/result_junctions.csv](methods/result_junctions.csv)).

| Longest line that joins | Precision | Recall | F1 |
|---|---|---|---|
| 0 m (roundabouts only) | 0.684 | 0.246 | 0.362 |
| 10 m | 0.774 | 0.392 | 0.520 |
| 15 m | 0.832 | 0.580 | 0.683 |
| 20 m | 0.863 | 0.773 | 0.815 |
| 25 m | 0.725 | 0.792 | 0.757 |
| 30 m | 0.608 | 0.807 | 0.693 |
| 50 m | 0.277 | 0.835 | 0.416 |

A group of nodes is a junction when three or more roads for motor vehicles leave it. Two carriageways of one road count as one. In the Netherlands most entries of a roundabout have a number of their own; the field roundabout_group brings them together.

The rule uses 20 m. The test says how well it copies the Dutch numbering. How well it fits Belgian junctions is not known, because no list of them is open.

### Choices that no test or paper supports

These values were chosen in this project. They are written in the code, so that they can be changed, and a result that depends on one of them should be calculated again with another value.

| Choice | Value | What is known |
|---|---|---|
| Works around a bridge | 60 m for works on a structure, 40 m for other works | not tested |
| Crashes and signs around a bridge | 100 m | not tested. The number of crashes at a bridge changes with it |
| Dangerous points around a bridge | 200 m | not tested |
| Counting places around a bridge | 1 km, the three nearest; street sensors 300 m | not tested. The nearest count can be of another road |
| Belgian crash at a junction, to the nearest node with three legs | 10 m | not tested. 16% of the junction crashes get no node, and the share differs per year (12% in 2018, 20% in 2024) |
| German crash to a link of the modelled network | 30 m | not tested |
| Closure class of a works record | the largest effect that the codes of the source name | where AWV and GIPOD hold the same request, period and place, the class is the same in 317 of 790 pairs (40%) |
| Classes of roads, structures and collisions | the words of each source, translated | equal to the source in every row. No international list of classes was used, and the classes are not made equal between countries |
| Severity | the classes of each country | not made equal. The files do not state how long after a crash a death still counts |

The isolation forest of section 3 was compared on general datasets [7]. No paper with peer review was found that uses it on yearly road volumes, or that uses a balance between motorway stretches in the form of section 3. Both are methods of this project and were tested on its own data only.

## 8. Rules of the tables in SQL

Section 3 looks for values that are unlikely. A second group of checks looks for values that are impossible. These rules are written in SQL, so that they can be run and changed without this project: 4,014 rules, made of 81 keys, 208 relations between tables, 1,084 fields that are always filled, 737 lists of allowed values, 1,189 limits, 630 fields that must hold a number, 71 fields that must name the country of the file, and 14 forms of text ([sql/rules.sql](sql/rules.sql)), and 16 rules on the meaning of the values ([sql/checks.sql](sql/checks.sql)).

No rule is broken in this version. Most rules describe the version from which they were made: a field is "always filled" when it is filled in all its rows today. Their use is to find what changes in a later version or in a copy. Only the limits, the forms of text and the rules on the meaning were set apart from the values. Nine relations between tables have gaps and are not among the rules; datapackage.json lists them with the number of rows (relationsNotComplete). [sql/](sql/) explains how to run the rules.

## 9. Repeat the tests

```
pip install -r requirements.txt -r methods/requirements.txt
python methods/test_error_detection.py                       # 6 minutes
python methods/test_linking.py                               # 3 minutes
RAW=/path/to/raw python methods/test_points_to_lines.py      # 2 minutes, needs the lines of the road networks (SOURCE_FILES.md)
python methods/test_classification.py                        # 1 minute
OUT=./ python methods/test_sections.py                       # 10 seconds
RAW=/path/to/raw python methods/test_junctions.py            # 2 minutes, needs the lines of the Dutch road network
python sql/run.py                                            # half a minute
```

The random numbers have fixed seeds. The tests of sections 3 and 6 use the functions that make the fields of the tables ([code/screening.py](code/screening.py), [code/text_class.py](code/text_class.py)). The tests of sections 4 and 5 have the rules written again.

## 10. Terms

| Term | Meaning |
|---|---|
| Precision | share of the flagged records that are errors; for joins, share of the joined pairs that belong together |
| Recall | share of the errors that are flagged; for joins, share of the pairs that belong together and are joined |
| F1 | harmonic mean of precision and recall. Macro F1: the mean of the F1 of each class, so that a small class counts as much as a large one |
| Isolation forest | splits the data at random many times; a row that is soon alone is unusual. The extended form splits along slanted lines |
| k nearest neighbours | a row is unusual when the rows most like it are far away |
| Modified z-score | 0.6745 times the distance to the median, divided by the median distance to the median |
| DBSCAN, HDBSCAN | groups of points that lie close together; the second finds the distance by itself |
| Probabilistic linkage | each field that agrees or differs adds or takes away weight; the sum gives the probability that two records are one object |
| Gradient boosting | many small decision trees, each of which corrects the ones before |
| TF-IDF | weight of a word in a text: high when it is frequent there and rare elsewhere |
| Linear support vector machine | finds the weights of words that separate the classes best. The lead is the distance between the best class and the second one |
| k-means | divides records into a fixed number of groups around their centres |

## 11. References

Nearly all references are papers of journals and conferences with peer review; [6] is a handbook of the national institute of standards of the United States. The conferences VLDB, KDD, ICLR, EMNLP and ACL have the highest rank (A*) in the CORE ranking ICORE2026.

1. Van den Broeck J., Argeseanu Cunningham S., Eeckels R., Herbst K. (2005). Data cleaning: detecting, diagnosing, and editing data abnormalities. PLoS Medicine 2(10), e267. https://doi.org/10.1371/journal.pmed.0020267
2. Ni W., Miao X., Zhao X., Wu Y., Liang S., Yin J. (2024). Automatic data repair: are we ready to deploy? Proceedings of the VLDB Endowment 17(10), 2617 to 2630. https://doi.org/10.14778/3675034.3675051
3. Ding X., Zhou M., Liu Y., Wang C., Wang H., Wang J. (2025). bNDCRepair: cleaning both data errors and inaccurate constraints on numerical sequential data. Proceedings of the VLDB Endowment 18(13), 5676 to 5688. https://doi.org/10.14778/3773731.3773742
4. Huang Y., Mokbel M. F. (2024). Sparcle: boosting the accuracy of data cleaning systems through spatial awareness. Proceedings of the VLDB Endowment 17(9), 2349 to 2362. https://doi.org/10.14778/3665844.3665862
5. Wang M., Wang J., Liu Q., Xu X., Xing Z., Zhu L., Bain M., Zhang W. (2026). Ensembling LLM-induced decision trees for explainable and robust error detection. Proceedings of the 32nd ACM SIGKDD Conference on Knowledge Discovery and Data Mining, volume 2, 4963 to 4974. https://doi.org/10.1145/3770855.3817642
6. NIST/SEMATECH e-Handbook of Statistical Methods, section 1.3.5.17, Detection of outliers, after Iglewicz and Hoaglin. https://www.itl.nist.gov/div898/handbook/eda/section3/eda35h.htm
7. Bouman R., Bukhsh Z., Heskes T. (2024). Unsupervised anomaly detection algorithms on real-world data: how many do we need? Journal of Machine Learning Research 25(105), 1 to 34. https://jmlr.org/papers/v25/23-0570.html
8. Binette O., Steorts R. C. (2022). (Almost) all of entity resolution. Science Advances 8(12), eabi8021. https://doi.org/10.1126/sciadv.abi8021
9. Zhu H., Li Z., Jin J. (2025). GER-LLM: efficient and effective geospatial entity resolution with large language model. Proceedings of EMNLP 2025, 23261 to 23277. https://doi.org/10.18653/v1/2025.emnlp-main.1186
10. Beer A., Krieger L., Weber P., Ritzert M., Assent I., Plant C. (2026). Internal evaluation of density-based clusterings with noise. ICLR 2026. https://arxiv.org/abs/2503.00127
11. Lin Y.-C., Chen S.-A., Liu J.-J., Lin C.-J. (2023). Linear classifier: an often-forgotten baseline for text classification. Proceedings of ACL 2023, volume 2, 1876 to 1888. https://doi.org/10.18653/v1/2023.acl-short.160
12. Rostam Z. R. K., Kertész G. (2025). Advances in pre-trained language models for domain-specific text classification: a systematic review. ACM Transactions on Intelligent Systems and Technology 16(6), article 124. https://doi.org/10.1145/3763002
13. Imprialou M., Quddus M. (2019). Crash data quality for road safety research: current state and future directions. Accident Analysis and Prevention 130, 84 to 90. https://doi.org/10.1016/j.aap.2017.02.022
14. Mannering F. L., Bhat C. R. (2014). Analytic methods in accident research: methodological frontier and future directions. Analytic Methods in Accident Research 1, 1 to 22. https://doi.org/10.1016/j.amar.2013.09.001
15. Deka L., Quddus M. (2014). Network-level accident-mapping: distance based pattern matching using artificial neural network. Accident Analysis and Prevention 65, 105 to 113. https://doi.org/10.1016/j.aap.2013.12.001
16. Cafiso S., D'Agostino C., Persaud B. (2018). Investigating the influence of segmentation in estimating safety performance functions for roadway sections. Journal of Traffic and Transportation Engineering (English Edition) 5(2), 129 to 136. https://doi.org/10.1016/j.jtte.2017.10.001
