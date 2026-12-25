#!/usr/bin/env python
"""Fetch the newest version of each source and rebuild the dataset.

  python refresh.py --list                  sources, how often they change, and whether a script can fetch them
  python refresh.py --get daily             the sources that change every day: works of today (NDW, Autobahn API) and new GIPOD events
  python refresh.py --get monthly yearly    the others that a script may fetch
  python refresh.py --get gipod             one source
  python refresh.py --build                 run the scripts that make the tables, the clusters and the checks

Files are saved under RAW/incoming/<date>/, never over an older file. Sources that show a check for people, need a sign-in or need a new link each year (Statbel, Straatvinken, BASt counts, NRW census, Flemish traffic portal)
are listed with the page to open and are not fetched. Works of today are kept as one file per day, so that a history grows from the first run.
"""
import argparse, datetime as dt, gzip, io, json, os, re, subprocess, sys, time, urllib.parse, urllib.request
RAW = os.environ.get('RAW', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'raw')); DAY = dt.date.today().isoformat(); DIR = os.path.join(RAW, 'incoming', DAY)
AWV = 'https://opendata.apps.mow.vlaanderen.be/opendata-geoserver/awv/wfs'; RWS = 'https://geo.rijkswaterstaat.nl/services/ogc/gdr/'; MOW = 'https://geoserver.gis.cloud.mow.vlaanderen.be/geoserver/wfs'
WAL = 'https://geoservices.wallonie.be/arcgis/rest/services/MOBILITE/BDOA/MapServer/'; ESRI = 'https://services2.arcgis.com/jUpNdisbWqRpMo35/arcgis/rest/services/Br%C3%BCckenstatistik_Deutschland/FeatureServer/0'
def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'open-road-dataset/0.2 (research)', 'Accept-Encoding': 'gzip'}), timeout=180) as r: b = r.read(); return gzip.decompress(b) if r.headers.get('Content-Encoding') == 'gzip' else b
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 404, 407): raise                 # refused: do not try again
            time.sleep(5 * 2 ** i)
        except OSError: time.sleep(5 * 2 ** i)
    raise RuntimeError('no answer from ' + urllib.parse.urlsplit(url).netloc)
def put(name, data):
    os.makedirs(DIR, exist_ok=True); p = os.path.join(DIR, name); open(p, 'wb').write(data); print(f'  {name}  {len(data) / 1e6:.1f} MB'); return p
def wfs(base, layer, srs, flt=''): return get(f'{base}?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&srsName=EPSG:{srs}&typeName={layer}' + ('&CQL_FILTER=' + urllib.parse.quote(flt) if flt else ''))
def awv_works():                                                      # the server gives at most 50,000 rows per request
    for i, f in enumerate(('Werf_ID < 40000', 'Werf_ID >= 40000 AND Werf_ID < 48000', 'Werf_ID >= 48000 AND Werf_ID < 56000', 'Werf_ID >= 56000'), 1):
        b = wfs(AWV, 'awv:Werf_Innames', 31370, f); n = len(re.findall(rb'(?m)^Werf_Innames\.', b)); put(f'Werf_Innames_part{i}.csv', b)
        if n >= 50000: print('  part', i, 'reached the limit of the server: split the range')
def arcgis(url, name, size=1000):
    rows, off = [], 0
    while True:
        j = json.loads(get(f'{url}/query?where=1%3D1&outFields=*&returnGeometry=true&f=json&orderByFields=OBJECTID&resultRecordCount={size}&resultOffset={off}')); f = j.get('features') or []
        if not f: break
        rows += f; off += len(f)
    put(name, json.dumps(rows).encode())
def gipod():                                                          # only the events since the last run
    st = os.path.join(RAW, 'incoming', 'gipod_last_event.txt'); t = open(st).read().strip() if os.path.exists(st) else '2026-12-22T16:00:00Z'; url = 'https://gipod.api.vlaanderen.be/api/v1/ldes/mobility-hindrances?generatedAtTime=' + t; rec, last, n = {}, t, 0
    M = {'Geen doorgang voor gemotoriseerd verkeer': 1, 'Geen doorgang voor gemotoriseerd verkeer uitgezonderd plaatselijk verkeer': 2, 'Afgesloten in 1 rijrichting': 4, 'Vermindering van rijstroken': 8, 'Wisselend verkeer via verkeersborden': 16, 'Wisselend verkeer via verkeerslichten': 16, 'Versmalde rijstroken': 32}
    while url:
        d = json.loads(get(url)); n += 1
        for i in d.get('items', []):
            mask, rings = 0, []
            for z in i.get('zone') or []:
                for c in z.get('consequence') or []: mask |= M.get(c.get('prefLabel'), 0)
                w = (z.get('geometry') or {}).get('wkt', ''); rings += [[round(float(v)) for v in re.findall(r'-?\d+\.?\d*', r)] for r in re.findall(r'\(([^()]+)\)', w)]
            p = i.get('period') or []; k = i.get('isConsequenceOf') or [{}]
            rec[str(i['gipodId'])] = [i['generatedAtTime'], (i.get('status') or {}).get('prefLabel'), i.get('eventName'), mask, min((x['start'] for x in p), default=None), max((x.get('end') or '' for x in p), default=None), len(p), k[0].get('@type'), k[0].get('gipodId'), (i.get('description') or '')[:140], (i.get('owner') or {}).get('preferredName'), rings]; last = max(last, i['generatedAtTime'])
        g = next((r for r in d.get('tree:relation', []) if 'Greater' in str(r.get('@type'))), None); nxt = g and g['tree:node']; url = nxt if nxt != url else None
    put('gipod_new_events.json.gz', gzip.compress(json.dumps(rec).encode())); open(st, 'w').write(last); print('  pages', n, 'records', len(rec), 'to', last)
def autobahn():
    A = 'https://verkehr.autobahn.de/o/autobahn/'; roads = sorted({r.strip().split('/')[0] for r in json.loads(get(A))['roads']}); out = {}
    for r in roads:
        for s in ('roadworks', 'closure'):
            for x in json.loads(get(f'{A}{r}/services/{s}')).get(s, []): out.setdefault(x['identifier'], dict(road=r, service=s, **x))
    put('de_autobahn_works_closures.json', json.dumps(dict(read=dt.datetime.utcnow().isoformat(), items=list(out.values())), ensure_ascii=False).encode())
def bron():
    page = get('https://downloads.rijkswaterstaatdata.nl/bron/').decode(); f = sorted(re.findall(r'01-01-(\d{4})_31-12-(\d{4})\.zip', page), key=lambda v: (int(v[1]) - int(v[0]) == 9, v[1]))[-1]; n = f'01-01-{f[0]}_31-12-{f[1]}.zip'; put('bron_' + n, get('https://downloads.rijkswaterstaatdata.nl/bron/' + n))
def inweva():
    page = get('https://downloads.rijkswaterstaatdata.nl/inweva/').decode(); n = max(re.findall(r'INWEVA_\d{4}\.zip', page)); put(n, get('https://downloads.rijkswaterstaatdata.nl/inweva/' + n))
def unfallatlas():
    page = get('https://www.opengeodata.nrw.de/produkte/transport_verkehr/unfallatlas/').decode('utf-8', 'replace'); y = max(re.findall(r'Unfallorte(\d{4})_EPSG25832_CSV\.zip', page)); n = f'Unfallorte{y}_EPSG25832_CSV.zip'; put(n, get('https://www.opengeodata.nrw.de/produkte/transport_verkehr/unfallatlas/' + n))
JOBS = {
 'daily': dict(ndw_planned_works=lambda: put('ndw_planned_works.xml.gz', get('https://opendata.ndw.nu/planningsfeed_wegwerkzaamheden_en_evenementen.xml.gz')), autobahn_api=autobahn, gipod=gipod),
 'monthly': dict(awv_works=awv_works, awv_signs=lambda: put('awv_signs.csv', wfs(AWV, 'awv:Verkeersborden.Vlaanderen_Borden', 31370, "bordcode IN ('C21','C23','C24A','C25','C27','C29')")), awv_standard_detours=lambda: put('Standaardomleidingen.csv', wfs(AWV, 'awv:Standaardomleidingen', 31370)),
   awv_local_detours=lambda: put('Werf_Lokale_omleidingen.csv', wfs(AWV, 'awv:Werf_Lokale_omleidingen', 31370)), wallonia_bdoa=lambda: [arcgis(WAL + str(i), f'wallonia_bdoa_{i}.json') for i in range(4)], ndw_signs=lambda: put('ndw_signs.csv.gz', get('https://opendata.ndw.nu/verkeersborden_actueel_beeld.csv.gz')),
   rws_state_of_infrastructure=lambda: put('rws_restrictions.csv', wfs(RWS + 'staatvandeinfrastructuur_rws/ows', 'staatvandeinfrastructuur_rws:kaart_1___infrastructuur_met_beperkingen_voor_weg__en_scheepvaartverkeer', 28992))),
 'yearly': dict(bron=bron, rws_inweva=inweva, unfallatlas=unfallatlas, bast_bridges=lambda: arcgis(ESRI, 'bast_bridges.json', 2000), rws_kerngis_structures=lambda: put('kunstwerken_vlakken.csv', wfs(RWS + 'kerngis_droog/ows', 'kerngis_droog:kunstwerken_vlakken', 28992)), rws_surface_layer=lambda: put('deklaag_vlakken.csv', wfs(RWS + 'kerngis_droog/ows', 'kerngis_droog:deklaag_vlakken', 28992)),
   mow_dangerous_points=lambda: put(f'gevaarlijke_punten_{str(dt.date.today().year)[2:]}.csv', wfs(MOW, f'beleid:gevaarlijke_punten_{str(dt.date.today().year)[2:]}', 31370)))}
STEPS = ['roads_at_bridges.py', 'bridges.py', 'crashes.py BE', 'crashes.py NL', 'crashes.py DE', 'network.py BE', 'network.py NL', 'network.py DE', 'add_roads.py', 'works.py', 'gipod.py', 'other_tables.py', 'add_points.py', 'counts.py', 'add_counts.py', 'add_ramps.py', 'add_inweva.py', 'clusters_bridges.py BE', 'clusters_bridges.py NL', 'clusters_bridges.py DE', 'add_network.py', 'add_volumes.py', 'add_condition.py', 'works_sites.py', 'clusters_roads.py', 'compiled_tables.py', 'clean_positions.py', 'harmonise.py', 'modelled_against_counts.py', 'regions.py', 'region_groups.py', 'map_packs.py ../docs/data/r', 'describe.py', 'files_list.py', 'checks.py']
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('--list', action='store_true'); p.add_argument('--get', nargs='+'); p.add_argument('--build', action='store_true'); a = p.parse_args(); here = os.path.dirname(os.path.abspath(__file__))
    if a.list:
        import csv
        for r in csv.DictReader(open(os.path.join(here, '..', 'CATALOGUE.csv'), encoding='utf-8')): print(f"{r['source_id']:28s}{r['refresh'][:34]:36s}{r['refresh_method']}")
    allj = {k: f for g in JOBS.values() for k, f in g.items()}; bad = []
    for n in a.get or []:
        for k, f in (JOBS[n] if n in JOBS else {n: allj[n]}).items():
            print(k)
            try: f()
            except Exception as e: bad.append(k); print('  not fetched:', type(e).__name__, str(e)[:160])
    if a.build:
        for s in STEPS: print('>>', s, flush=True); subprocess.run([sys.executable] + s.split(), cwd=here, check=True)
    if bad: sys.exit('Not fetched: ' + ', '.join(bad))
if __name__ == '__main__': main()
