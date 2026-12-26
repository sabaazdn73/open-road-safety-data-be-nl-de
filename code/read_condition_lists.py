# Reads the four lists of the Flemish administration that were given to the Flemish Parliament (PDF) into compiled/bridge_condition_flanders.csv, one row per structure.
# 2020: class of the last main inspection of all structures (question 615, 9 April 2020). 2022: the same for West Flanders (question 1005, April 2022). 2025: list of priority structures (question 598, 31 December 2025). 2026: structures of class 4 or 5 (question 1222, 28 April 2026).
# Needs pdfplumber. Usage: python read_condition_lists.py. The table is made from the csv file by add_condition.py, so this script is needed only when a list changes.
from common import *
import pdfplumber
from persons import scrub
D = RAW + 'be_bridge_condition/'; one = lambda v: ' '.join((v or '').replace('\xa0', ' ').split()); day = lambda s: pd.to_datetime(s, format='%d/%m/%Y', errors='coerce').dt.strftime('%Y-%m-%d')
def ruled(f, names):      # lists with drawn cells. The last row of a page has no line under it, so one is added below the last word
    R = []
    with pdfplumber.open(D + f) as p:
        for g in p.pages:
            for t in g.extract_tables(dict(explicit_horizontal_lines=[max(w['bottom'] for w in g.extract_words()) + 2])): assert all(len(r) == len(names) for r in t), (f, g.page_number); R += [[one(c) for c in r] for r in t]
    return pd.DataFrame(R, columns=names)
def list_2026(f):      # no drawn cells: a column begins at its head, a row at its class (4 or 5); the number of the structure stands on the first or a later line of the row
    N = ['vnr', 'description', 'place', 'class', 'action', 'timing', 'info', 'measures']; R = []; X = prov = None
    with pdfplumber.open(D + f) as p:
        for g in p.pages[1:]:
            w = [dict(x, text=one(x['text'])) for x in g.extract_words(use_text_flow=True, keep_blank_chars=True, x_tolerance=2, y_tolerance=2, return_chars=True)]; h = [x for x in w if x['text'].lower() in ('volgnummer', 'volgnr.')]; top = 0
            if h: top = h[0]['top']; X = sorted(x['x0'] for x in w if abs(x['top'] - top) < 1.5); assert len(X) == 8; prov = ' '.join(x['text'] for x in w if x['bottom'] < top) or prov
            b = []
            for x in w:
                if x['top'] <= top + 4 or not x['text']: continue
                j = max(i for i in range(8) if x['x0'] >= X[i] - 2); m = re.fullmatch(r'(.*\D)([45])', x['text'])
                k = next((i for i, c in enumerate(x['chars']) if i and abs(c['x0'] - X[2]) < .5 and c['text'].isupper()), None) if j == 1 and x['x1'] > X[2] else None
                if k: b += [(1, x['top'], one(''.join(c['text'] for c in x['chars'][:k]))), (2, x['top'], one(''.join(c['text'] for c in x['chars'][k:])))]      # a long name that runs into the place
                elif j == 2 and m and x['x1'] > X[3]: b += [(2, x['top'], m[1]), (3, x['top'], m[2])]      # a long name of a place that runs into its class
                else: b.append((j, x['top'], x['text']))
            s = sorted(t for j, t, v in b if j == 3 and re.match(r'[45]', v))
            for i, t in enumerate(s): q = [x for x in b if t - 2.5 <= x[1] < (s[i + 1] - 2.5 if i + 1 < len(s) else 1e9)]; R.append(dict({k: ' '.join(v for j, _, v in q if j == n) for n, k in enumerate(N)}, province=prov))
    d = pd.DataFrame(R); d['vnr'] = d.vnr.str.lstrip('0'); assert d.vnr.str.fullmatch(r'\d+').all() and d.vnr.is_unique; return d
if __name__ == '__main__':
    a = ruled('VP_vraag615_2020_A-inspecties_alle_bruggen.pdf', 'province vnr structure_number old_number municipality part name road_above road_below manager scope state priority previous latest'.split()); a = a[a.vnr.str.fullmatch(r'\d+')].copy(); print('2020: rows', len(a), 'structures', a.vnr.nunique(), 'classes', a.state.str[:10].value_counts().to_dict())
    a['province'] = a.province.replace('Vlaams Brabant', 'Vlaams-Brabant'); r = a.road_above.str.extract(r'^(\S{1,3}) ([A-Z]\d{3})$'); k_ = r[1].notna(); a.loc[k_, 'name'] += r[0][k_]; a.loc[k_, 'road_above'] = r[1][k_]; print('names that ran into the next cell', a['name'][k_].tolist())
    a['c'] = pd.to_numeric(a.state.str.extract(r'^Toestand (\d)')[0]); a['p'], a['l'] = day(a.previous), day(a.latest)      # a structure can have a row for the superstructure and one for the substructure, or one per manager: the worse class and the later dates count
    g = a.sort_values(['vnr', 'c'], kind='stable').groupby('vnr'); f = lambda k: g[k].agg(lambda s: next((x for x in s if x), ''))
    m = pd.DataFrame({k: f(k) for k in ('province', 'structure_number', 'old_number', 'municipality', 'name', 'road_above', 'road_below')}); m['managers'] = g.manager.agg(lambda s: '; '.join(sorted({x for x in s if x}))); m['class_2020'] = g.c.max(); m['previous_inspection'] = g.p.max(); m['latest_inspection'] = g.l.max(); m['priority_2020'] = f('priority')
    b = ruled('VP_vraag1005_2022_bruggen_West-Vlaanderen.pdf', 'vnr name municipality manager last next state'.split()); b = b[b.vnr.str.fullmatch(r'\d{6}')].copy(); b['vnr'] = b.vnr.str.lstrip('0'); b = b.set_index('vnr'); assert b.index.is_unique; print('2022: structures', len(b), 'not in the list of 2020', len(b.index.difference(m.index)), b.state.value_counts().to_dict())
    c = ruled('VP_vraag598_2025-12-31_lijst_prioritaire_kunstwerken.pdf', 'manager action target vnr name municipality since cost todo detail detail_date'.split()); c = c[c.vnr.str.fullmatch(r'\d{6}')].copy(); c['vnr'] = c.vnr.str.lstrip('0'); c = c.set_index('vnr'); assert c.index.is_unique; print('2025: structures', len(c), 'not in the list of 2020', len(c.index.difference(m.index)))
    d = list_2026('VP_vraag1222_2026_bruggen_toestand4_5.pdf').set_index('vnr'); print('2026: structures', len(d), 'not in the list of 2020', len(d.index.difference(m.index)), d['class'].value_counts().to_dict())
    m = m.reindex(m.index.union(b.index).union(c.index).union(d.index)); P = {'ANTWERPEN': 'Antwerpen', 'LIMBURG': 'Limburg', 'OOST-VLAANDEREN': 'Oost-Vlaanderen', 'VLAAMS-BRABANT': 'Vlaams-Brabant', 'WEST-VLAANDEREN': 'West-Vlaanderen'}; new = m.province.isna()
    for k, x, y in (('province', pd.Series('West-Vlaanderen', b.index), d.province.map(P)), ('municipality', b.municipality.str.upper(), d.place.str.upper()), ('name', b.name, d.description), ('managers', b.manager.str.replace('Agentschap Wegen en Verkeer - ', 'AWV - ', regex=False), None)):      # a structure that the list of 2020 does not have
        m[k] = m[k].where(~new, y.reindex(m.index).where(lambda s: s.notna(), x.reindex(m.index)) if y is not None else x.reindex(m.index))
    m['class_2026'], m['action_2026'], m['timing_2026'] = d['class'], d.action.str.lower(), d.timing.str.replace(' ', '').replace('nyb', 'ntb')      # nyb: a typing error for ntb (to be decided)
    m['class_2022'] = b.state.str.extract(r'^toestand (\d)')[0]; m['inspection_2022'], m['next_inspection_2022'] = day(b['last']), day(b.next)
    m['action_2025'], m['target_date_2025'], m['on_list_since_2025'] = c.action, day(c.target), day(c.since); m['cost_2025_eur'] = c.cost.str.replace(r'[^\d]', '', regex=True).where(c.cost.str.fullmatch(r'[\d.]+ €'))
    m['description_2026'], m['info_2026'], m['measures_2026'] = d.description, d['info'], d.measures
    m.index.name = 'vnr'; m = m.reset_index(); m = m.assign(z=m.vnr.astype(int)).sort_values('z').drop(columns='z'); W = 'vnr province structure_number old_number municipality name road_above road_below managers class_2020 previous_inspection latest_inspection class_2026 action_2026 timing_2026 priority_2020 class_2022 inspection_2022 next_inspection_2022 action_2025 target_date_2025 on_list_since_2025 cost_2025_eur description_2026 info_2026 measures_2026'.split()
    for k in ('name', 'description_2026', 'info_2026', 'measures_2026'): m[k] = m[k].map(scrub)      # changes nothing in the four lists
    m['class_2020'] = m.class_2020.map(lambda v: '' if pd.isna(v) else str(int(v))); m[W].fillna('').to_csv(OUT + 'compiled/bridge_condition_flanders.csv', index=False); print('written', len(m), 'structures')
