#!/usr/bin/env python
"""Take the data of any place, road, bridge or municipality out of the dataset.

Examples
  python extract.py --region BE211 --out antwerp                    all tables of one region, by its NUTS 2024 code of any level: BE211 (arrondissement), BE22 (province), BE2 (Flanders), NL (country)
  python extract.py --region Hasselt --out hasselt                  or by its name. A name of several regions, such as Limburg, is answered with the list of their codes
  python extract.py --municipality Genk --out genk                  one municipality, in the tables that name it (Flanders, crashes, road segments of the Netherlands)
  python extract.py --near 4.4025 51.2194 --km 2 --out point        everything within 2 km of a point (longitude latitude)
  python extract.py --bbox 4.3 51.15 4.5 51.3 --out box             everything in a rectangle
  python extract.py --road N80 --country BE --out n80               one road in all tables that know its number. Every spelling works: N80, N0800, A2, 002, "state road 2", A45, and in Belgium E313
  python extract.py --road A13 --region BE22 --format xlsx --out a13   one road in one region, municipality, circle or rectangle, as one Excel file
  python extract.py --bridge BR-BE-000181 --out one_bridge          every record of one bridge cluster, with the rule and the distance of each relation
  python extract.py --find limburg                                  list the regions whose name holds a word
  python extract.py --name haringvliet                              list the bridges whose name holds a word, with their code
Options, with every place:
  --year 2022 | --year 2017 2025     only these years, in the tables that have a year or a period
  --country BE                       only this country
  --tables crashes works             only these tables (their names are those of the folders in data/, and bridge_clusters, bridge_members, bridge_segments and road_clusters)
  --format csv | xlsx | gpkg | parquet     csv with a mark for UTF-8, so that Excel reads the letters; xlsx: one file with a sheet per table; gpkg: one file for QGIS with a layer per table and kind of geometry
  --all-columns                      also the columns that are empty in the result
The folder of the result holds the tables and four small files: about.txt (version of the dataset, the request, tables without a result, empty columns, notes), fields.csv (meaning, unit, origin, reliability and known errors of each column),
sources.csv (holders and licences) and attribution.txt (the text to put under a map or in a report).
Needs pandas and pyarrow; xlsx also openpyxl, gpkg also geopandas.
"""
import argparse, datetime, glob, importlib.util, json, os, re, sys, unicodedata
import numpy as np, pandas as pd, pyarrow.parquet as pq
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CC = ('BE', 'NL', 'DE')
ROAD_FIELDS = ('road', 'road_by_place', 'road_numbers', 'carries', 'crosses', 'road_above', 'road_below', 'road_on', 'road_under')      # fields that can hold the number of a road
LINKS = {'site_id': 'count_sites', 'crash_id': 'crashes', 'cluster_id': 'bridge_clusters', 'volume_id': 'section_volumes', 'section_id': 'road_sections'}   # tables without a place follow the rows of another table by this key
CLUSTER_FIELDS = ('cluster_id', 'nearest_bridge_cluster', 'bridge_cluster')                                            # fields of a table that name a bridge cluster
YEAR_FIELDS = ('year', 'list_year', 'survey_year')

# Road numbers -------------------------------------------------------------------------------------------------------
# The Dutch register gives some state roads a number that is not on the signs. Three of these numbers belong to a provincial road elsewhere, so they keep the words state road
STATE_ONLY = {'708', '783', '835'}
HINT = {('NL', '35'): 'A part of the N35 has the number 835 in the road register: ask for "state road 835" too.', ('NL', '29'): 'A part of the A29, with the Haringvlietbrug, has the number 4 in the road register: its crashes and segments stand under the A4.', ('NL', '4'): 'The road register counts a part of the A29, with the Haringvlietbrug, as road 4.'}
# The European number is not in the files. It is on the signs of the motorways of Belgium, and names of works and sections in the tables show which national road carries it
EUROPEAN = {'E17': ['A14'], 'E313': ['A13'], 'E314': ['A2'], 'E403': ['A17'], 'E411': ['A4'], 'E429': ['A8'], 'E19': ['A1', 'A7'], 'E25': ['A25', 'A26'], 'E34': ['A11', 'A21', 'N49'], 'E40': ['A3', 'A10', 'A18'], 'E42': ['A7', 'A15']}
def one_label(v, cc):
    """The spelling of a road number that is the same in every table: as on signs in Belgium (N80, A13, N12g, R1-1) and Germany (A45, B1, K7(SI)), the number alone in the Netherlands, where the letter differs between the sources."""
    v = str(v).strip()
    if cc == 'NL':
        if re.fullmatch(r'0\d|10', v): return None                              # Zuid-Holland numbers its waterways 01 to 10 in the same field: 10 is the Merwedekanaal and not the A10
        m = re.fullmatch(r'(state road |national |provincial )?([ANS]?)0*(\d{1,4})([a-zA-Z]?)', v)
        if not m: return None
        return 'state road ' + m[3] if m[3] in STATE_ONLY and not m[2] and m[1] != 'provincial ' else (m[2] if m[2] == 'S' else '') + m[3] + m[4].lower()
    if cc == 'DE': m = re.match(r'([ABLKS]) ?0*(\d+)([a-z]?)(\([A-ZÄÖÜ]+\))?', v); return ''.join(x or '' for x in m.groups()) if m else None
    m = re.fullmatch(r'([ABNRT])(\d{3})(\d)(\d{3})?', v)                       # Flanders: N0800, N0800001. The fourth digit is the letter behind the number (N0127 is N12g), on ring roads a number (R0011 is R1-1)
    if m: return m[1] + str(int(m[2])) + ('' if m[3] == '0' else '-' + m[3] if m[1] == 'R' else chr(96 + int(m[3])))
    m = re.fullmatch(r'([ABNR])(\d{3})(\d{3})', v)                             # Wallonia: N089031
    if m: return m[1] + str(int(m[2]))
    m = re.fullmatch(r'(R\d{1,2})([atAT])[12]', v)                               # new codes of the ring of Antwerp: R1a2
    if m: return m[1] + m[2].lower()
    m = re.fullmatch(r'([ABFNRT])0*(\d{1,3})([a-z]?)(_[A-Z])?', v)                 # N80, N080, N63a
    return m[1] + m[2] + m[3] if m else None
def road_labels(v, cc): return [x for x in (one_label(p, cc) for p in re.split(r'\s*[;,/]\s*', str(v))) if x]      # a field can name several roads: A0130; N0190
def road_label(s, cc):
    """road_label for a whole field. Used by add_labels.py too."""
    s = pd.Series(s); return s.astype(object).map({v: one_label(v, cc) for v in s.dropna().astype(str).unique()})
def asked_roads(text):
    """{country: label} for the road that a user types."""
    v = re.sub(r'\s+', ' ', text.strip()); v = v if re.match(r'(?i)(state road|national|provincial) ', v) else v.replace(' ', ''); v = v[0].upper() + v[1:] if re.match(r'[a-z]\d', v) else v
    if re.fullmatch(r'[ABNRT]\d{4}(\d{3})?|[ABNR]\d{6}', v): return {'BE': one_label(v, 'BE')}
    if v in EUROPEAN:
        if len(EUROPEAN[v]) > 1: sys.exit(f'The {v} runs over several national roads of Belgium, among them {", ".join(EUROPEAN[v])}. Give one of them.')
        print(f'The {v} is the {EUROPEAN[v][0]} of Belgium.'); return {'BE': EUROPEAN[v][0]}
    return {c: one_label(v, c) for c in CC if one_label(v, c)}

# Regions ------------------------------------------------------------------------------------------------------------
def km(lon, lat, x, y): return 111.32 * np.hypot((lon - x) * np.cos(np.radians(y)), lat - y)
def norm(s): return ''.join(c for c in unicodedata.normalize('NFD', str(s).lower()) if not unicodedata.combining(c)).strip()
def plain(s): return re.sub(r'(^|/)\s*(arr\. |prov\. )(de )?', r'\1', re.sub(r' \((be|nl|de)\)$', '', norm(s)))
def region_table():
    """Every region of every level: code, level, country, name and the words by which it is found."""
    r = pd.read_csv(f'{HERE}/data/regions.csv', dtype=str); g = pd.read_csv(f'{HERE}/data/region_groups.csv', dtype=str).fillna('')
    t = pd.concat([pd.DataFrame(dict(code=g.code, level=g.level.astype(int), country=g.country, name=g.name, words=g.search_words)), pd.DataFrame(dict(code=r.nuts3, level=3, country=r.country, name=r.region, words=''))], ignore_index=True)
    t['keys'] = [sorted({plain(n)} | set(plain(n).split('/')) | {norm(w) for w in ws.split(';') if w.strip()}) for n, ws in zip(t.name, t.words)]; return t, sorted(r.nuts3)
def regions_of(words):
    """NUTS 3 codes for codes of any level (BE, BE2, BE22, BE224) or names (Hasselt, Flanders, Zuid-Limburg)."""
    t, n3 = region_table(); codes = set(t.code); out = []
    for w in words:
        if w.upper() in codes: c = w.upper()
        elif w.upper()[:4] in ('NL31', 'NL33'): sys.exit(f'{w} is a code of NUTS 2021. In NUTS 2024 Utrecht is NL35 and Zuid-Holland is NL36.')
        else:
            h = t[[norm(w) in k for k in t['keys']]]
            if len(h) > 1 and len({tuple(x for x in n3 if x.startswith(c)) for c in h.code}) == 1: h = h.sort_values('level').head(1)   # one area with a code on several levels, such as Berlin
            if len(h) != 1: sys.exit((f'"{w}" is the name of {len(h)} regions. Give the code:\n' + h[['code', 'level', 'country', 'name']].to_string(index=False)) if len(h) else f'No region is called "{w}". Try: python extract.py --find {w}\nA municipality is not a region: python extract.py --municipality {w} --out folder')
            c = h.code.iloc[0]
        out += [x for x in n3 if x.startswith(c)]
    return sorted(set(out))

# Files --------------------------------------------------------------------------------------------------------------
CLUSTERS = {'bridge_clusters': 'bridges', 'road_clusters': 'roads', 'bridge_members': 'bridge_members', 'bridge_segments': 'bridge_segments'}
def files():
    """{table: {country: path}} of the files that are there: the folders of data/, and four kinds of cluster files."""
    out = {}
    for f in sorted(glob.glob(f'{HERE}/data/*/*.parquet')): out.setdefault(os.path.basename(os.path.dirname(f)), {})[os.path.basename(f)[:2]] = f
    for name, stem in CLUSTERS.items():
        q = {c: f'{HERE}/clusters/{stem}_{c}.parquet' for c in CC}; q = {c: f for c, f in q.items() if os.path.exists(f)}; out.update({name: q} if q else {})
    return out
def fields(f): return pq.read_schema(f).names
def towns(v): return {norm(p) for p in re.split(r'\s*[,/(]\s*|\)', v)} if isinstance(v, str) else set()
def values(f, field): return [v for v in pq.read_table(f, columns=[field])[field].combine_chunks().unique().to_pylist() if v is not None]
def read(f, flt=None): return pd.read_parquet(f, filters=flt)
def in_years(d, n, years):
    """The rows of the years asked for, and False when the table has no year."""
    if not years: return d, True
    y0, y1 = years[0], years[-1]; k = next((k for k in YEAR_FIELDS if k in n), None)
    if k: return d[pd.to_numeric(d[k].astype(object), errors='coerce').between(y0, y1)], True
    if 'first_year' in n and 'last_year' in n: return d[(d.first_year.astype(float) <= y1) & (d.last_year.astype(float) >= y0)], True
    if 'start' in n and 'end' in n:                                            # a period that touches the years. An open end counts as going on
        a, b = (pd.to_numeric(d[k].astype(object).astype(str).str[:4], errors='coerce') for k in ('start', 'end')); return d[(a <= y1) & ((b >= y0) | b.isna()) | a.isna() & (b >= y0)], True
    return d, False

class Take:
    """Rows of one table and country for the place asked for. rows() gives a data frame, or a text that says why there is none."""
    def __init__(self, a): self.a, self.segments = a, {}                       # segments: {country: road segments of the road asked for}, by which signs and routes without a number are found
    def rows(self, t, cc, f):
        a, n = self.a, fields(f)
        if a.road:                                                             # the road, and of it the part in the place asked for
            d = self.on_road(t, cc, f, n)
            if isinstance(d, str) or not (a.region or a.near or a.bbox or a.municipality): return d
            if t == 'road_clusters': return 'holds whole roads: ask for the road without a place'
            if a.region: return d[d.nuts3.isin(a.region)] if 'nuts3' in n else 'has no region'
            if a.municipality: return d[[a.municipality in towns(v) for v in d.municipality]] if 'municipality' in n else 'has no municipality'
            return self.near(d) if 'lon' in n else 'has no coordinates'
        if a.region: return read(f, [('nuts3', 'in', a.region)]) if 'nuts3' in n else 'has no region'
        if a.near or a.bbox:
            if 'lon' not in n: return 'has no coordinates'
            x0, y0, x1, y1 = a.box; return self.near(read(f, [('nuts3', 'in', a.near_regions), ('lon', '>=', x0), ('lon', '<=', x1), ('lat', '>=', y0), ('lat', '<=', y1)] if 'nuts3' in n else None))
        if a.municipality:
            if 'municipality' not in n: return 'has no municipality. Use --bbox or --near'
            v = [v for v in values(f, 'municipality') if a.municipality in towns(v)]; return read(f, [('municipality', 'in', v)]) if v else 'nothing found'
        return read(f)                                                         # a whole country
    def near(self, d):
        a = self.a; x0, y0, x1, y1 = a.box; d = d[d.lon.astype(float).between(x0, x1) & d.lat.astype(float).between(y0, y1)]
        if a.near: d = d.assign(distance_km=km(d.lon.astype(float), d.lat.astype(float), *a.near).round(3)); d = d[d.distance_km <= a.km].sort_values('distance_km')
        return d
    def on_road(self, t, cc, f, n):
        a, k, hit = self.a, [k for k in ROAD_FIELDS if k in n and not (k == 'crosses' and cc != 'DE')], {}; seg = self.segments.get(cc) if 'segment_id' in n and t != 'road_segments' else None
        if not k and seg is None: return 'has no road number. Use --near or --bbox'
        for q in k: hit[q] = [v for v in values(f, q) if a.road[cc] in road_labels(v, cc)]
        hit = {q: v for q, v in (hit | {'segment_id': seg or []}).items() if v}
        if not hit: return 'nothing found' if k or values(f, 'segment_id') else 'has no road number. Use --near or --bbox'
        d = read(f, [[(q, 'in', v)] for q, v in hit.items()]); return d.assign(road_found_in=['; '.join(q for q in hit if r[q]) for r in pd.DataFrame({q: d[q].isin(v) for q, v in hit.items()}).to_dict('records')]) if set(hit) != {'road'} or k != ['road'] else d
def one_bridge(code, F):
    """{table: rows} for a bridge cluster: its members, and the rows of other tables that name the cluster or a road segment at the bridge."""
    cc = code[3:5]; P = f'{HERE}/clusters/'; out = {}
    if not re.fullmatch(r'BR-(BE|NL|DE)-\d{6}', code) or not os.path.exists(f'{P}bridges_{cc}.parquet'): sys.exit('A bridge has a code such as BR-BE-000181. To find it: python extract.py --name word')
    h = read(f'{P}bridges_{cc}.parquet', [('cluster_id', '==', code)])
    if h.empty: sys.exit('No bridge cluster ' + code + '. Codes of version 1.4.0 are translated in clusters/bridge_codes_1.4_to_1.5.csv')
    m = read(f'{P}bridge_members_{cc}.parquet', [('cluster_id', '==', code)]); out['bridge'], out['members'] = h, m
    for t, q in m.groupby('table', observed=True):
        if cc not in F.get(t, {}): continue
        f = F[t][cc]; key = fields(f)[0]; ids = q.drop_duplicates('record_id').set_index('record_id'); v = [int(x) for x in ids.index] if str(pq.read_schema(f).field(key).type).startswith('int') else list(ids.index)      # the first field of a table is its key
        d = read(f, [(key, 'in', v)]); d.insert(0, 'distance_to_bridge_m', d[key].astype(str).map(ids.distance_m).values); out[t] = d.sort_values('distance_to_bridge_m')
    for t in F:                                                                # tables that name the cluster in a field of their own, such as structures and bridge_condition
        if t in out or cc not in F[t] or t in CLUSTERS: continue
        f = F[t][cc]; k = next((k for k in CLUSTER_FIELDS if k in fields(f)), None); v = [v for v in values(f, k) if code in v.split('; ')] if k else []
        if v: out[t] = read(f, [(k, 'in', v)])
    f = f'{P}bridge_segments_{cc}.parquet'
    if os.path.exists(f) and 'bridges' in out:
        d = read(f, [('bridge_id', 'in', list(out['bridges'].bridge_id))])
        if len(d):
            out['bridge_segments'] = d
            for t in ('road_segments', 'transport_routes'):
                if cc in F.get(t, {}): q = read(F[t][cc], [('segment_id', 'in', sorted(set(d.segment_id)))]); out.update({t: q} if len(q) else {})
    return out, cc

# Result -------------------------------------------------------------------------------------------------------------
ORDER = [r'name|structure_group|structure_kind', r'country|nuts3|province|municipality.*|place|street|district|lon|lat', r'road_label|road(?!_count).*|speed_limits.*|runs_beside|carries|crosses.*|over_waterway|federal_road.*|network_section|station_m', r'owner.*|manager|file_office|maintenance_depot', r'year_built.*|year_substructure|length_m|width_m|area_m2|spans|mean_span_m|design|type_class|material|superstructure_material|movable|surface.*|parts.*|structure_number|complex_id',
    r'condition.*|last_inspection(_date)?|latest_inspection.*|substance_mark|load_index.*|service_state|restriction.*|strengthening|increased_inspection|deferred_works|priority_.*|transport_mass_rule|.*limit_sign.*|sign_.*', r'road_count.*|nearest_.*count.*|model_.*|bridge_links', r'.*works.*|action.*|.*closure.*|detour.*', r'crash.*']      # the groups of columns of a list of bridges; the others follow
def ordered(t, cols):
    """The key, name, place, road, size, condition, traffic, works, crashes and sources, for the lists of structures. In the other tables only the distance and the road label move."""
    own = [k for k in ('distance_km', 'distance_to_bridge_m', 'road_found_in') if k in cols]; rest = [k for k in cols if k not in own]
    if t in ('bridge', 'bridges', 'bridge_clusters', 'structures', 'bridge_condition'): g = {k: next((i for i, p in enumerate(ORDER) if re.fullmatch(p, k)), len(ORDER)) for k in rest[1:]}; rest = rest[:1] + sorted(rest[1:], key=lambda k: (g[k], k != 'road_label'))
    if 'road_label' in rest and 'road' in rest: rest.remove('road_label'); rest.insert(rest.index('road'), 'road_label')
    return rest[:1] + own + rest[1:]
class Result:
    """Writes the tables in the form asked for, and the four small files."""
    def __init__(self, a, ccs):
        self.a, self.ccs, self.rows, self.empty, self.columns, self.notes, self.used, self.book, self.sheets, self.shapes = a, ccs, {}, {}, {}, [], set(), None, {}, []
        if a.format == 'xlsx': import openpyxl; self.book = openpyxl.Workbook(write_only=True); self.sheets = {k: self.book.create_sheet(k) for k in ('about', 'fields', 'sources')}
    def put(self, t, d, countries, cat):
        self.rows[t] = len(d); print(f'{t:24s}{len(d):>9,}', flush=True)
        if 'source_id' in d: self.used.update(d.source_id.dropna().astype(str))
        elif 'sources' in d and t.endswith('clusters'): self.used.update(x for v in d.sources.dropna().astype(str).unique() for x in v.split('; '))
        else: self.used.update(r.source_id for r in cat[cat.status == 'used'].itertuples() if t in re.split(r',\s*', r.tables) and set(r.country.split()) & set(countries))      # crashes and links have one source per country
        if t in ('bridges', 'road_segments') and 'BE' in countries: self.used.add('wegenregister')
        if not self.a.all_columns:
            e = [k for k in d if d[k].isna().all()]; d = d.drop(columns=e); self.empty.update({t: e} if e else {})
        if t == 'road_segments' and 'replaced_by' in d and d.replaced_by.notna().any(): self.notes.append(f'road_segments: {d.replaced_by.notna().sum():,} of the {len(d):,} rows are ended numbers of a road that also stands in the table under its newer number (field replaced_by). Leave them out before you count segments or add lengths.')
        d = d[ordered(t, list(d))]; self.columns[t] = list(d)
        if t == 'bridge': d = pd.DataFrame([dict(field=k, value=d[k].iloc[0], unit=u, meaning=m) for k in d for m, u in [MEANING.of('bridge_clusters', k, self.ccs)[:2]]]).astype(str)
        getattr(self, self.a.format)(t, d)
    def csv(self, t, d): d.to_csv(f'{self.a.out}/{t}.csv', index=False, encoding='utf-8-sig')
    def parquet(self, t, d): d.to_parquet(f'{self.a.out}/{t}.parquet', index=False)
    def xlsx(self, t, d):
        if len(d) > 1048575 or d.size > 5e6: self.csv(t, d); self.notes.append(f'{t} is too large for a sheet of Excel ({len(d):,} rows): see {t}.csv.'); return
        if 'wkt' in d: d = d.drop(columns='wkt'); self.shapes.append(t)
        self.sheet(self.book.create_sheet(t[:31]), d)
    def sheet(self, s, d):
        """A frozen and coloured header, a filter, and widths that follow the text"""
        from openpyxl.cell import WriteOnlyCell; from openpyxl.styles import Alignment, Font, PatternFill; from openpyxl.utils import get_column_letter
        bad = re.compile('[\x00-\x08\x0b\x0c\x0e-\x1f]'); c = [[None if v is None or v is pd.NA or isinstance(v, float) and v != v else v for v in d[k].astype(object)] for k in d]; c = [[bad.sub('', v) if isinstance(v, str) else v for v in q] for q in c]
        for i, k in enumerate(d, 1): s.column_dimensions[get_column_letter(i)].width = min(60, max([len(str(k)) + 4] + [len(str(v)) + 1 for v in c[i - 1][:300] if v is not None]))
        s.freeze_panes = 'B2'; s.auto_filter.ref = f'A1:{get_column_letter(max(1, d.shape[1]))}{len(d) + 1}'; head = []
        for k in d: h = WriteOnlyCell(s, value=str(k)); h.font = Font(bold=True, color='FFFFFF'); h.fill = PatternFill('solid', fgColor='1F4E79'); h.alignment = Alignment(vertical='top'); head.append(h)
        s.append(head)
        def cell(v):
            if isinstance(v, str) and v[:1] == '=': h = WriteOnlyCell(s, value=v); h.data_type = 's'; return h      # a text and no formula
            return v
        for r in zip(*c): s.append([cell(v) for v in r])
    def gpkg(self, t, d):
        """One layer per kind of geometry: points under the name of the table, lines and areas with _lines and _areas. Rows without a place go into a CSV file."""
        import geopandas as gpd, shapely
        if 'lon' not in d: return self.csv(t, d)
        p = gpd.points_from_xy(d.lon.astype(float), d.lat.astype(float)).to_numpy(); has = np.isfinite(d.lon.astype(float).to_numpy()); g = np.where(has, p, None); w = d.wkt.to_numpy(object) if 'wkt' in d else None
        if w is not None:
            line = shapely.from_wkt([v if isinstance(v, str) else None for v in w]); wrong = ~shapely.is_valid(line) & ~shapely.is_missing(line)
            if wrong.any():
                line[wrong] = [shapely.union_all([z for z in shapely.get_parts(shapely.make_valid(x)) if shapely.get_dimensions(z) == shapely.get_dimensions(x)]) for x in line[wrong]]
                area = shapely.get_dimensions(line[wrong]) == 2; self.notes += [f'{t}: {n} {s} for the map.' for n, s in ((area.sum(), 'outlines that cross themselves were repaired'), ((~area).sum(), 'lines were cleaned of parts without a length')) if n]
            g = np.where(shapely.is_missing(line) | shapely.is_empty(line), g, line)
        d = d.drop(columns='wkt', errors='ignore').reset_index(drop=True); d = d.astype({k: object for k in d if str(d[k].dtype) == 'category'}); kind = shapely.get_dimensions(g)      # -1 for a row without a place
        for n, end in ((0, ''), (1, '_lines'), (2, '_areas')):
            if (kind == n).any(): gpd.GeoDataFrame(d[kind == n], geometry=g[kind == n], crs=4326).to_file(f'{self.a.out}/extract.gpkg', layer=t + end, driver='GPKG')
        if (kind == -1).any(): self.csv(t + '_without_a_place', d[kind == -1]); self.notes.append(f'{t}: {(kind == -1).sum()} rows have no place and stand in {t}_without_a_place.csv.')
    def outlines(self, d):
        """The bridges of the list with their outline, as a layer of areas"""
        import geopandas as gpd, shapely; L = []
        for cc, f in files().get('bridge_outlines', {}).items():
            q = read(f, [('cluster_id', 'in', [c for c in d.cluster_id if c[3:5] == cc])])[['cluster_id', 'wkt']] if any(c[3:5] == cc for c in d.cluster_id) else None
            if q is not None and len(q): L.append(gpd.GeoSeries.from_wkt(q.wkt, crs=4326).groupby(q.cluster_id.to_numpy()).agg(lambda s: shapely.union_all(s.to_numpy())))
        if L: g = pd.concat(L); q = d[d.cluster_id.isin(g.index)][self.columns['bridge_clusters']]; gpd.GeoDataFrame(q.astype({k: object for k in q if str(q[k].dtype) == 'category'}), geometry=g.reindex(q.cluster_id).to_numpy(), crs=4326).to_file(f'{self.a.out}/extract.gpkg', layer='bridge_clusters_areas', driver='GPKG')
    def names(self, q):
        """The holders as DATA_LICENCES.md asks to name them"""
        f = f'{HERE}/DATA_LICENCES.md'; to_name = dict(re.findall(r'(?m)^\| (\w+) \| [^|]* \| ([^|]*?) \|', open(f, encoding='utf-8').read())) if os.path.exists(f) else {}; return [to_name.get(s, h) for s, h in zip(q.source_id, q.holder)]
    def close(self, cat, about):
        a = self.a; q = cat[cat.source_id.isin(self.used - {'nuts'})][['source_id', 'title', 'holder', 'period', 'licence', 'address']]; e = MEANING.table(self.columns, self.ccs)
        q = q.assign(name_as=self.names(q))
        v = version(); own = f'Open road safety data for Belgium, the Netherlands and Germany, version {v}, {DOI}'; names = list(dict.fromkeys(re.sub(r'^Bron: |, files of .*|\. .*', '', n) for n in q[q.source_id != 'compiled_bridge_closures'].name_as))
        text = ['Under a map or a figure:', f'Sources: {"; ".join(names)}. Compiled in: {own} (CC BY 4.0).', '', 'In a report:', f'This work uses records of the following sources, taken from "{own}". The joins and the added fields of that dataset are under CC BY 4.0. Every source keeps its own licence. The records were changed: fields were renamed, values were translated, coordinates were converted to WGS 84, and lines were simplified.'] + [f'- {r.name_as}: {r.title}. {r.licence}. {r.address}' for r in q.itertuples()]
        open(f'{a.out}/attribution.txt', 'w', encoding='utf-8-sig').write('\n'.join(text) + '\n'); open(f'{a.out}/about.txt', 'w', encoding='utf-8-sig').write('\n'.join(about) + '\n')
        q.to_csv(f'{a.out}/sources.csv', index=False, encoding='utf-8-sig'); e.to_csv(f'{a.out}/fields.csv', index=False, encoding='utf-8-sig')
        if self.book:
            s = self.sheets['about']; s.column_dimensions['A'].width = 150
            for l in about + ['', 'Text to name the sources'] + text: s.append([l])
            self.sheet(self.sheets['fields'], e); self.sheet(self.sheets['sources'], q); self.book.save(f'{a.out}/extract.xlsx')
DOI = 'https://doi.org/10.5281/zenodo.25568485'
def version(): f = f'{HERE}/CITATION.cff'; v = re.search(r'(?m)^version: *(\S+)', open(f, encoding='utf-8').read()) if os.path.exists(f) else None; return v[1] if v else 'not known (CITATION.cff is missing)'
class Meaning:
    """Meaning, unit, origin, reliability and known errors of a column, from datapackage.json and FIELD_QUALITY.csv"""
    OWN = {'distance_km': ('Distance from the point asked for', 'km'), 'road_found_in': ('Fields in which the road asked for was found', ''), 'distance_to_bridge_m': ('Distance from the bridge asked for, by the rule in members', 'm')}
    M = Q = None
    def load(self):
        f = f'{HERE}/datapackage.json'; self.M, self.Q = {}, {}
        for r in json.load(open(f, encoding='utf-8'))['resources'] if os.path.exists(f) else []:
            for x in r['schema']['fields']: self.M.setdefault((self.name(r['path']), x['name']), (x.get('description', ''), x.get('unit', '')))
        f = f'{HERE}/FIELD_QUALITY.csv'
        for r in pd.read_csv(f, dtype=str, keep_default_na=False).itertuples() if os.path.exists(f) else []: self.Q.setdefault((r.table, r.field), []).append(r)
    def name(self, path): p = path.split('/'); return p[1] if p[0] == 'data' else 'clusters/' + p[-1][:-11] if p[0] == 'clusters' else p[-1]
    def of(self, t, k, ccs):
        if self.M is None: self.load()
        t = 'clusters/' + CLUSTERS[t] if t in CLUSTERS else {'bridge': 'clusters/bridges', 'members': 'clusters/bridge_members'}.get(t, t); q = [r for r in self.Q.get((t, k), []) if set(re.findall(r'BE|NL|DE', r.countries)) & set(ccs)]; one = lambda f: ' | '.join(dict.fromkeys(getattr(r, f) for r in q if getattr(r, f)))
        return (self.OWN.get(k) or self.M.get((t, k), ('', ''))) + (one('origin'), one('reliability'), one('known_error'))
    def table(self, columns, ccs): return pd.DataFrame([(t, k, *self.of(t, k, ccs)) for t, L in columns.items() for k in L], columns=['table', 'field', 'meaning', 'unit', 'origin', 'reliability', 'known_error'])
MEANING = Meaning()
def unlinked(take, F, ccs, whole):
    """A sentence on the structures of the condition lists of Flanders that no bridge of the result stands for"""
    if 'BE' not in ccs or 'BE' not in F.get('bridge_condition', {}): return []
    a, f = take.a, F['bridge_condition']['BE']
    if a.near or a.bbox: n = read(f).cluster_id.isna().sum(); return [f'{n:,} structures of the condition lists of Flanders have no link to a bridge and no place, so they cannot be found by coordinates. Ask by region, municipality or road, and see bridge_condition.']
    d = read(f) if whole else take.rows('bridge_condition', 'BE', f)
    if isinstance(d, str) or not d.cluster_id.isna().any(): return []
    d = d[d.cluster_id.isna()]; return [f'{len(d):,} structures of the condition lists {"on this road" if a.road else "in this place" if not whole else "of Flanders"} have no link to a bridge, {int((d.condition_class_2026 >= 4).sum())} of them in class 4 (poor) or 5 (very poor) in the list of April 2026: see bridge_condition. A bridge without a condition class is not a bridge in good condition.']

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); g = p.add_mutually_exclusive_group()
    g.add_argument('--region', nargs='+'); g.add_argument('--municipality'); g.add_argument('--near', nargs=2, type=float, metavar=('LON', 'LAT')); g.add_argument('--bbox', nargs=4, type=float); g.add_argument('--bridge'); g.add_argument('--find'); g.add_argument('--name'); p.add_argument('--road')
    F = files(); p.add_argument('--country', choices=CC); p.add_argument('--km', type=float, default=1); p.add_argument('--year', nargs='+', type=int); p.add_argument('--tables', nargs='+', metavar='TABLE'); p.add_argument('--format', default='csv', choices=['csv', 'xlsx', 'gpkg', 'parquet']); p.add_argument('--all-columns', action='store_true'); p.add_argument('--out'); a = p.parse_args(); asked = ' '.join(sys.argv[1:])
    if a.find:
        t, _ = region_table(); q = norm(a.find); h = t[[any(q in k for k in ks) for ks in t['keys']]].sort_values(['level', 'code']); print(h[['code', 'level', 'country', 'name']].to_string(index=False) if len(h) else 'No region found'); return
    if a.name:
        L = [d[d.name.map(lambda v: norm(a.name) in norm(v) if isinstance(v, str) else False)] for d in (pd.read_parquet(f, columns=['cluster_id', 'name', 'municipality', 'structure_kind', 'year_built', 'lon', 'lat']) for c, f in F.get('bridge_clusters', {}).items() if a.country in (None, c))]; h = pd.concat(L) if L else pd.DataFrame()
        print(h.to_string(index=False, na_rep='') if len(h) else 'No bridge with this word in its name. Many bridges of Flanders have no name: try --near'); return
    if not (a.region or a.municipality or a.near or a.bbox or a.road or a.bridge or a.country): p.error('give a place: --region, --municipality, --near, --bbox, --road, --bridge or --country')
    if a.road and a.bridge: p.error('give --road or --bridge')
    if not a.out: p.error('--out is needed')
    need = {'gpkg': 'geopandas', 'xlsx': 'openpyxl'}.get(a.format)
    if need and not importlib.util.find_spec(need): sys.exit(f'--format {a.format} needs the package {need}, which is not installed here. Install it with: pip install {need}   or use --format csv')
    if a.year and (len(a.year) > 2 or a.year[0] > a.year[-1]): p.error('--year takes one year, or the first and the last one')
    bad = [t for t in a.tables or [] if t not in F]
    if bad: p.error(f'no table {", ".join(bad)}. Tables: {", ".join(F)}')
    ccs, label = [a.country] if a.country else list(CC), a.road
    if a.region: a.region = regions_of(a.region); ccs = [c for c in ccs if c in {r[:2] for r in a.region}]
    if a.near or a.bbox:                                                       # first the regions that the place touches, then the exact test
        reg = pd.read_csv(f'{HERE}/data/regions.csv'); x0, y0, x1, y1 = a.box = tuple(a.bbox) if a.bbox else (a.near[0] - a.km / 65, a.near[1] - a.km / 110, a.near[0] + a.km / 65, a.near[1] + a.km / 110)
        reg = reg[(reg.lon_max >= x0) & (reg.lon_min <= x1) & (reg.lat_max >= y0) & (reg.lat_min <= y1)]; ccs = [c for c in ccs if c in set(reg.country)]; a.near_regions = list(reg.nuts3)
    if a.municipality:
        a.municipality = norm(a.municipality); have = {c: {norm(q) for t in ('crashes', 'bridges', 'road_segments') if c in F.get(t, {}) for v in values(F[t][c], 'municipality') for q in towns(v)} for c in ccs}; hit = [c for c in ccs if a.municipality in have[c]]
        if len(hit) != 1: like = sorted({v for c in ccs for v in have[c] if v and a.municipality in v}); sys.exit(f'The name stands in {" and ".join(hit)}. Add --country.' if hit else f'No municipality has this name in the tables.' + (f' Names that hold it: {", ".join(like[:20])}' if like else ''))
        ccs = hit
    if a.road:
        a.road = {c: v for c, v in asked_roads(a.road).items() if c in ccs}
        if not a.road: sys.exit(f'"{label}" is not read as the number of a road' + (f' in {a.country}' if a.country else '') + '. Examples: N80, A2, B1, 002. Of the European numbers only those of Belgium are known (E313).')
        hit = [c for c in a.road if c in F.get('road_clusters', {}) and any(a.road[c] == one_label(v, c) for v in values(F['road_clusters'][c], 'road'))]      # one number can be a road in each country
        if len(hit) > 1: sys.exit(f'{label} is a road in {" and in ".join(hit)}. Add --country.')
        ccs = hit or list(a.road); print('road', ', '.join(f'{a.road[c]} ({c})' for c in ccs)); [print(HINT[c, a.road[c]]) for c in ccs if (c, a.road[c]) in HINT]
    os.makedirs(a.out, exist_ok=True); none, undated, found = {}, [], {}; cat = pd.read_csv(f'{HERE}/CATALOGUE.csv', keep_default_na=False)
    if a.format == 'gpkg' and os.path.exists(f'{a.out}/extract.gpkg'): os.remove(f'{a.out}/extract.gpkg')      # layers of an earlier run would stay in it
    whole = not (a.region or a.near or a.bbox or a.road or a.municipality or a.bridge)
    def dated(t, d, silent=False):
        q, ok = in_years(d, list(d), a.year); undated.extend([] if ok or silent or t in undated else [t]); return q
    if a.bridge:
        out, cc = one_bridge(a.bridge.upper(), F); ccs = [cc]; R = Result(a, ccs); ids = list(out['count_sites'].site_id) if 'count_sites' in out else []
        hits = list(out['crashes'].crash_id) if 'crashes' in out else []; jobs = list(out['works'].work_id) if 'works' in out else []; seg = list(out['bridge_segments'].segment_id.dropna().unique()) if 'bridge_segments' in out else []
        for t in F:                                                            # the values that belong to the counting places, the crashes, the works and the road segments of the bridge
            for k, v in (('site_id', ids), ('crash_id', hits), ('work_id', jobs), ('segment_id', seg)):
                if t not in out and cc in F[t] and t not in CLUSTERS and v and k in fields(F[t][cc]) and (k != 'segment_id' or t in ('section_volume_segments', 'transport_routes')): d = read(F[t][cc], [(k, 'in', v)]); out.update({t: d} if len(d) else {})
        for t, d in out.items():
            if t in ('bridge', 'members') or not a.tables or t in a.tables: d = dated(t, d) if t not in ('bridge', 'members', 'bridge_segments') else d; R.put(t, d, [cc], cat)
        kin = set(values(f'{HERE}/clusters/bridge_members_{cc}.parquet', 'table')); near = lambda t: t in kin or any(k in fields(F[t][cc]) for k in (*CLUSTER_FIELDS, 'site_id', 'crash_id', 'work_id')) or t in ('road_segments', 'section_volume_segments', 'transport_routes')
        none = {t: 'nothing linked to this bridge' if near(t) else 'this table has no link to bridges: ask with --near or --road' for t in F if t not in out and cc in F[t] and t not in CLUSTERS and (not a.tables or t in a.tables)}
    else:
        R = Result(a, ccs); take = Take(a); want = a.tables or list(F); first = [t for t in [*LINKS.values(), 'road_segments'] if t in F]; order = first + [t for t in F if t not in first]      # first the tables that others follow
        def follows(t, n):
            """The key by which a table takes its place from another one, when it has none of its own"""
            if whole or a.road and set(ROAD_FIELDS) & set(n) or not a.road and 'lon' in n: return None
            for k, o in LINKS.items():
                if k in n and o in F and t != o and not (k == 'cluster_id' and t == 'road_clusters') and not (k == 'section_id' and 'lon' in n) and (a.road or not a.region or 'nuts3' not in n or k in ('site_id', 'crash_id') and a.year and not set(YEAR_FIELDS) & set(n)): return k
        needed = {LINKS[k] for w in want for f in F[w].values() for k in [follows(w, fields(f))] if k} | ({'road_segments'} if a.road else set())
        for t in order:
            L, why = [], {}
            for cc in ccs:
                if cc not in F[t]: why[cc] = 'no table'; continue
                f = F[t][cc]; n = fields(f); link = follows(t, n)
                if t not in want and t not in needed: continue
                d = (f'needs the table {LINKS[link]}' if (link, cc) not in found else read(f, [(link, 'in', found[link, cc])]) if found[link, cc] else f'nothing found in {LINKS[link]}') if link else take.rows(t, cc, f)
                for k, o in LINKS.items():
                    if o == t: found[k, cc] = []
                if t == 'road_segments' and a.road and not isinstance(d, str): take.segments[cc] = list(d.segment_id)
                if isinstance(d, str): why[cc] = d; continue
                if len(d) == 0: why[cc] = 'nothing found'; continue
                d = dated(t, d, t not in want or link == 'crash_id')
                for k, o in LINKS.items():
                    if o == t: found[k, cc] = list(d[k])                     # the rows of the years asked for
                if len(d): L.append(d)
                else: why[cc] = 'nothing found in these years'
            if t not in want: continue
            if L:
                d = pd.concat(L, ignore_index=True) if len(L) > 1 else L[0]; R.put(t, d, [c for c in ccs if c not in why], cat)
                if t == 'bridge_clusters' and a.format == 'gpkg': R.outlines(d)
            if why and not L: none[t] = '; '.join(sorted(set(why.values())))
    absent = [t for t, w in none.items() if w == 'no table']; none = {t: w for t, w in none.items() if w != 'no table'}
    for t, w in none.items(): print(f'{t:24s}        0  {w}')
    if absent: print(f'No such table for {" and ".join(ccs)}:', ', '.join(absent))
    if undated: print('No year in these tables, so all their rows are given:', ', '.join(undated))
    notes = R.notes + ([f'The lines and outlines (column wkt) of {", ".join(R.shapes)} are not in the Excel file. Use --format gpkg for a map.'] if R.shapes else []) + ([] if a.bridge or not {'bridge_clusters', 'bridge_condition'} & set(want) else unlinked(take, F, ccs, whole)) + (['transport_routes is a snapshot of 24 December 2026. It is no permit and no advice on a route. The limits whose name starts with max_ are those of the network. A stricter limit of one segment stands in the fields whose name starts with segment_ and in extra_restriction and remark. Read max_mass_t together with mass_rule: legal mass only where it says so, and where mass_rule is empty the network says nothing about the mass. Ask the road manager before a transport.'] if 'transport_routes' in R.rows else [])
    for l in notes: print(l)
    about = [f'Open road safety data for Belgium, the Netherlands and Germany, version {version()}', DOI, f'Taken out on {datetime.date.today()} with: extract.py {asked}', '', 'Rows per table'] + [f'  {t}: {n}' for t, n in R.rows.items()] + (['Tables without a result'] + [f'  {t}: {w}' for t, w in none.items()] if none else []) + ([f'No such table for {" and ".join(ccs)}: {", ".join(absent)}'] if absent else []) + ([f'All years, because the table has no year: {", ".join(undated)}'] if undated else [])
    about += (['Notes'] + ['  ' + l for l in notes] if notes else []) + (['Columns left out, because they are empty in this result'] + [f'  {t}: {", ".join(k)}' for t, k in R.empty.items()] if R.empty else []) + ['',
        'Codes such as a municipality code or a road number are text and can start with a zero. Read a CSV file with pd.read_csv(file, dtype={"municipality_code": str, "road": str, "road_label": str}), or set these columns to text when you import it.' if a.format == 'csv' else 'Codes such as a municipality code or a road number are text and can start with a zero.',
        'Dates have the year first (2026-12-26). An empty cell means that the source gives no value, or that a test or a join found nothing or does not apply. It does not mean zero or no.', 'Holders and licences: sources.csv. The text to name them: attribution.txt. The joins and the fields added in this dataset are under CC BY 4.0.',
        'The codes in the field nuts3 are those of NUTS 2024 of Eurostat. The borders of the regions are not in this extract.', 'Meaning, unit, origin and known errors of the columns: fields.csv. The values of the classes: code_lists.csv of the dataset. Limits: LIMITS.md of the dataset.']
    R.close(cat, about); print('about.txt: the request, notes and empty columns. fields.csv: meaning of the columns. attribution.txt: the text to name the sources.')
    if not R.rows: sys.exit('Nothing was found for this place.')
if __name__ == '__main__': main()
