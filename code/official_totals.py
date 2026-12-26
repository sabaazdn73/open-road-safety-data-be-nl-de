# compiled/official_totals.csv: the crashes of this dataset beside the totals that the statistical offices publish, per country and year. It shows how complete the crash tables are.
# The official figures were read on 26 December 2026 on the pages named in the file: a table in a report (Belgium) and tables on a page (Germany, Netherlands). They are typed in here. The figures of the dataset come from compiled/crashes_per_year.csv.
# Usage: python official_totals.py (after crash_totals.py)
from common import *
VIAS = 'https://www.vias.be/nl/kennisbank/publicaties/statistisch-rapport-verkeersongevallen-2025'
DEST = 'https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Verkehrsunfaelle/Tabellen/liste-strassenverkehrsunfaelle.html'
RWS = 'https://www.rijkswaterstaat.nl/wegen/wegbeheer/onderzoek/verkeersveiligheid-en-ongevallencijfers/actuele-verkeersongevallencijfers'
BE = {2017: 38025, 2018: 38453, 2019: 37719, 2020: 30251, 2021: 34660, 2022: 37650, 2023: 36858, 2024: 35932, 2025: 36968}                                      # Statbel, table 2 of the report of Vias institute of 3 November 2026, figures that Statbel published on 15 July 2026
DE = {2017: 302656, 2018: 308721, 2019: 300143, 2020: 264499, 2021: 258987, 2022: 289672, 2023: 291890, 2024: 290701, 2025: 297364}                 # Destatis, state of 7 July 2026
CBS = {2019: 661, 2020: 610, 2021: 582, 2022: 745, 2023: 684, 2024: 675, 2025: 759}; BRON = {2019: 586, 2020: 515, 2021: 509, 2022: 655, 2023: 608, 2024: 566, 2025: 612}      # persons killed: all, and those registered in BRON
t = pd.read_csv(OUT + 'compiled/crashes_per_year.csv').set_index(['country', 'year']); R = []
def row(c, y, q, off, holder, page, val, what, note=''): R.append(dict(country=c, year=y, quantity=q, official_value=off, holder=holder, address=page, value_compared=int(val), what_is_compared=what, percent=round(100 * val / off, 1), note=note))
for y, v in BE.items(): row('BE', y, 'injury crashes', v, 'Statbel, in the report of Vias institute', VIAS, t.loc[('BE', y), 'injury_crashes'], 'injury crashes of the table crashes', 'the open file of Statbel holds one crash fewer' if v != t.loc[('BE', y), 'injury_crashes'] else '')
for y, v in DE.items():
    m = t.loc[('DE', y), 'states_missing']; row('DE', y, 'injury crashes', v, 'Statistisches Bundesamt', DEST, t.loc[('DE', y), 'injury_crashes'], 'injury crashes of the table crashes', 'states not in the source: ' + m if isinstance(m, str) and m else 'all states; crashes without a place in the source are not in the Unfallatlas')
for y, v in CBS.items(): row('NL', y, 'persons killed', v, 'CBS and Rijkswaterstaat', RWS, BRON[y], 'persons killed that are registered in BRON, the source of the table crashes, as published by its holder', f"{int(t.loc[('NL', y), 'fatal'])} fatal crashes in the table crashes")
d = pd.DataFrame(R); d.to_csv(OUT + 'compiled/official_totals.csv', index=False); print(d[['country', 'year', 'official_value', 'value_compared', 'percent']].to_string())
