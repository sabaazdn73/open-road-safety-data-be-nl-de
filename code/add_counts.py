# Traffic counts of the sources that were added with version 1.4.0. Reads the tables count_sites and counts, takes out the rows of these sources if they are there, and adds them again.
# Usage: python add_counts.py (after counts.py, or on the published files)
from common import *
S, C = {k: [] for k in ('NL', 'DE')}, {k: [] for k in ('NL', 'DE')}
VC = ['site_id', 'year', 'month', 'day', 'quantity', 'value', 'period', 'directions', 'method', 'days_counted', 'note']
NEW_ = {'bast_counts', 'utrecht_counts', 'flevoland_counts', 'overijssel_counts', 'zeeland_counts'}
def site(cc, **k): S[cc].append(pd.DataFrame(k))
def cnt(cc, **k): C[cc].append(pd.DataFrame(k).reindex(columns=VC))
# Sources added with version 1.4.0, in the folder added_2026_12 ----------------------------------------------------
ADD = RAW + 'added_2026_12/'
def mids(w, crs):
    g = shapely.force_2d(shapely.from_wkt(w)); m = shapely.line_interpolate_point(shapely.line_merge(g), .5, normalized=True); m = np.where(shapely.is_empty(m) | shapely.is_missing(m), shapely.centroid(g), m); return to_wgs(shapely.get_x(m), shapely.get_y(m), crs)
# Germany: permanent counters on motorways and federal roads, 2003 to 2025. DTV_Kfz_MobisSo_Q: all days, both directions; DTV_SV_MobisSo_Q: heavy vehicles; vT_MobisSo: days counted in full; Anmerkungen: remarks of BASt
q = pd.read_csv(ADD + 'Zeitreihe.csv', sep=';', encoding='latin1', dtype=str); q['Jahr'] = q.Jahr.str.strip().astype(int); num = lambda s: pd.to_numeric(s.str.replace('.', '', regex=False).str.replace(',', '.', regex=False), errors='coerce'); q['id'] = 'DE-B' + q.DZ_Nr; q = q.sort_values(['id', 'Jahr'])
u = q.drop_duplicates('id', keep='last'); site('DE', site_id=u.id.values, name=u.DZ_Name.str.strip().values, road=(u.Str_Kl + u.Str_Nr + u.Str_Zus.fillna('')).values, direction='both', lon=num(u.Koor_WGS84_E).round(6).values, lat=num(u.Koor_WGS84_N).round(6).values, source_id='bast_counts')
for col, lab in (('DTV_Kfz_MobisSo_Q', 'motor vehicles per day'), ('DTV_SV_MobisSo_Q', 'heavy vehicles per day')):
    v = num(q[col]); m = v > 0; cnt('DE', site_id=q.id[m], year=q.Jahr[m], quantity=lab, value=v[m], period='mean of all days of the year', directions='both', method='permanent counter', days_counted=num(q.vT_MobisSo)[m], note=q.Anmerkungen[m].str.strip())
# Netherlands: Utrecht 2022. The source gives the mean hour of a working day; its record says that the value of a day is this mean times 24
q = pd.read_csv(ADD + 'Intensiteiten_beide_richtingen_weekdag.csv'); g = [c for c in q if q[c].astype(str).str.match(r'^(MULTI)?LINESTRING').any()][0]; lon, lat = mids(q[g], RD); q['id'] = 'NL-U' + q.OBJECTID.astype(str)
site('NL', site_id=q.id.values, name=(q.STT_NAAM.fillna('') + ', ' + q.VAN_ZIJWEG.fillna('') + ' to ' + q.NAAR_ZIJWEG.fillna('')).str.strip(', ').values, road=q.WEGNR.values, direction='both', lon=lon, lat=lat, source_id='utrecht_counts')
for v, lab in ((q.GEM_WERKDAG_ETMAAL_TOTAAL, 'motor vehicles per day'), (q.GEM_WERKDAG_ETMAAL_MIDDEL + q.GEM_WERKDAG_ETMAAL_ZWAAR, 'heavy vehicles per day')): m = v > 0; cnt('NL', site_id=q.id[m], year=2022, quantity=lab, value=(v[m] * 24).round(0), period='mean of the working days of the year', directions='both', method='published by the source', note='mean hour of the working day times 24, as the record of the source describes')
# Flevoland 2018 to 2025, one place per direction. The province leaves out known large works and outliers. Length class 0 is all vehicles, 30, 40 and 50 are vehicles longer than 5.6 m
q = pd.read_csv(ADD + 'verkeersintensiteit_etmaal_weekdag.csv'); s = pd.read_csv(ADD + 'telpunten.csv', sep=';', decimal=','); s = s[s.dgl_loc.isin(q.id_meetlocatie)].drop_duplicates('dgl_loc'); q = q[q.id_meetlocatie.isin(s.dgl_loc)]; print('Flevoland', q.id_meetlocatie.nunique(), 'places')
site('NL', site_id=('NL-F' + s.dgl_loc).values, name=s.naam.values, road=s.weg.values, direction=s.richting.values, lon=s.x.round(6).values, lat=s.y.round(6).values, source_id='flevoland_counts')
a = q[q.lengteklasse == 0]; h = q[q.lengteklasse.isin([30, 40, 50])].groupby(['id_meetlocatie', 'jaar']).etmaalintensiteit.sum().reset_index()
for x, lab in ((a, 'motor vehicles per day'), (h, 'vehicles longer than 5.6 m per day')): m = x.etmaalintensiteit > 0; cnt('NL', site_id='NL-F' + x.id_meetlocatie[m], year=x.jaar[m], quantity=lab, value=x.etmaalintensiteit[m].round(0), period='mean of all days of the week', directions='one', method='observed', note='days with known large works and outliers left out by the source')
# Overijssel, five years to 2025. The source numbers the years 1 to 5 and does not name them; its record says 2025 and the years before
q = pd.read_csv(ADD + 'B22_Verkeersintensiteit_op_provinciale_wegen.csv'); g = [c for c in q if q[c].astype(str).str.match(r'^(MULTI)?LINESTRING').any()][0]; lon, lat = mids(q[g], RD); q['id'] = 'NL-O' + q.OBJECTID.astype(str)
site('NL', site_id=q.id.values, name=q.WEGVAK.values, road=q.WEGNR.values, direction='both', lon=lon, lat=lat, source_id='overijssel_counts')
for k in range(1, 6):
    for col, lab, per in (('WEEK', 'motor vehicles per day', 'mean of all days of the week'), ('VRACHT', 'heavy vehicles per day', 'mean of the working days of the year')): v = pd.to_numeric(q[f'{col}{k}'], errors='coerce'); m = v > 0; cnt('NL', site_id=q.id[m], year=2026 - k, quantity=lab, value=v[m], period=per, directions='both', method='observed', note=f'year number {k} of the source, read as {2026 - k}: with this order the change from year to year follows the counts of Flevoland and Zeeland')
# Zeeland: points for 2010 to 2022, lines for 2023 to 2025. The totals of the lines are given in hundredths: divided by 100 they equal the values of the points of the same place and year
q = pd.read_csv(ADD + 'geocst_vrkteljarvpn.csv'); q = q[q.jaar <= 2022].drop_duplicates(['id', 'jaar']); p = shapely.from_wkt(q['shape']); q['lon'], q['lat'] = to_wgs(shapely.get_x(p), shapely.get_y(p), RD); q['sid'] = 'NL-S' + q.id.astype('category').cat.codes.astype(str); u = q.drop_duplicates('sid', keep='first')
site('NL', site_id=u.sid.values, name=u.straatnaam.values, road=u.wegnr.values, direction='both', lon=u.lon.values, lat=u.lat.values, source_id='zeeland_counts')
cnt('NL', site_id=q.sid, year=q.jaar, quantity='motor vehicles per day', value=q.gem_frq_weekdgn.round(0), period='mean of all days of the week', directions='both', method='observed')
q = pd.read_csv(ADD + 'geocst_vrktellinjarvln.csv'); q = q[q.voertuig_type == 'motorvoertuigen'].drop_duplicates(['wegvak_id', 'jaar']); lon, lat = mids(q['shape'], RD); q['lon'], q['lat'] = lon, lat; q['sid'] = 'NL-SL' + q.wegvak_id.astype(str); u = q.drop_duplicates('sid')
site('NL', site_id=u.sid.values, name=u.straatnaam.values, road=u.wegnr.values, direction='both', lon=u.lon.values, lat=u.lat.values, source_id='zeeland_counts')
for v, lab in ((q.weekdag_totaal, 'motor vehicles per day'), (q.weekdag_560_1220 + q.weekdag_groter_1220, 'vehicles longer than 5.6 m per day')): cnt('NL', site_id=q.sid, year=q.jaar, quantity=lab, value=(v / 100).round(0), period='mean of all days of the week', directions='both', method='observed', note=np.where(q.jaar == 2023, 'the values of 2023 are low against 2022 and 2024 on part of the sections, compare before use', None))
for c in S:
    o = pd.read_parquet(f'{OUT}data/count_sites/{c}.parquet'); s = pd.concat(S[c], ignore_index=True); s = s[np.isfinite(s.lon) & np.isfinite(s.lat)]
    for k in ('name', 'road', 'direction'): s[k] = s[k].where(s[k].fillna('').astype(str).str.strip() != '')
    s['country'] = c; s['nuts3'] = nuts3(s.lon, s.lat, c); assert s.site_id.is_unique, c
    v = pd.concat(C[c], ignore_index=True); v = v[v.value.notna() & v.site_id.isin(s.site_id)].merge(s[['site_id', 'nuts3', 'source_id']], on='site_id'); assert not v.duplicated(['site_id', 'year', 'quantity']).any(), c
    s = s.merge(v.groupby('site_id').agg(first_year=('year', 'min'), last_year=('year', 'max'), values=('value', 'size')).reset_index(), on='site_id', how='inner')
    o = o[~o.source_id.astype(str).isin(NEW_)]; p = pd.read_parquet(f'{OUT}data/counts/{c}.parquet'); p = p[~p.source_id.astype(str).isin(NEW_)]; print(c, 'before', len(o), len(p), 'added', len(s), len(v), s.source_id.value_counts().to_dict())
    j = lambda a, b: pd.concat([a.astype({k: object for k in a if str(a[k].dtype) == 'category'}), b.reindex(columns=list(a.columns) + [k for k in b if k not in a and k in VC])], ignore_index=True)
    s = j(o, s); v = j(p, v); v['year'] = v.year.astype('int16')
    for k in ('month', 'days_counted'): v[k] = pd.to_numeric(v[k]).round().astype('Int32')
    save(s, 'count_sites', c); save(v, 'counts', c, ('nuts3', 'site_id', 'year'))
