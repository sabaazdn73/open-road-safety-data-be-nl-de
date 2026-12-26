# Writes source_checksums.csv: every source file that a script reads, with its size, SHA-256 value, date, source, form and address.
# Usage: RAW=/path/to/raw python source_checksums.py            writes the list
#        RAW=/path/to/raw python source_checksums.py --check    compares the files under RAW with the list, for a researcher who has fetched them
# It then names the source files that stand in the code and are missing in the list below, so that the list cannot fall behind.
from common import *
import csv, hashlib, datetime as dt
A = 'added_2026_12/'; R = 'raw_be_nl_de/'
DOWN, OWN, UNZIP = 'as downloaded', 'form of this project', 'unpacked from a download'
# pattern under RAW, text by which the scripts name it, keys of CATALOGUE.csv, form, direct address where one is known. What the form of this project is: REPRODUCE.md
F = [
 ('boundaries/nuts3_2024_be_de_nl_lu.geojson', 'nuts3_2024_be_de_nl_lu.geojson', 'nuts', OWN, ''),
 ('boundaries/NUTS_AT_2024.csv', 'NUTS_AT_2024.csv', 'nuts', DOWN, 'https://gisco-services.ec.europa.eu/distribution/v2/nuts/csv/NUTS_AT_2024.csv'),
 ('statbel_crashes_geolocated/unzipped/opendata_map_2017-2025.txt', 'opendata_map_2017-2025.txt', 'statbel_crashes', UNZIP, ''),
 ('map/detail/crashes.json', 'map/detail/crashes.json', 'statbel_crashes', OWN, ''),
 ('map/be_awv_beheersegmenten.csv', 'be_awv_beheersegmenten.csv', '', DOWN, ''),
 ('map/telraam_be_nl_de_2026-10.json', 'telraam_be_nl_de_2026-10.json', 'telraam', OWN, ''),
 ('telraam_2026/telraam_be_nl_de_2026_daytime.txt.gz', 'telraam_be_nl_de_2026_daytime.txt.gz', 'telraam', OWN, ''),
 ('telraam_2026/telraam_wegenregister_2026-12-21.csv', 'telraam_wegenregister_2026-12-21.csv', 'telraam; wegenregister', OWN, ''),
 ('map/nl_zuid_holland_meetvakken_2010_2025.csv', 'nl_zuid_holland_meetvakken_2010_2025.csv', 'zuid_holland_counts', DOWN, ''),
 ('map/zh_map.json', 'zh_map.json', 'zuid_holland_counts', OWN, ''),
 ('map/nrw_map.json', 'nrw_map.json', 'nrw_census_2021', OWN, ''),
 ('awv_counts_2007_2016/telposten_*.csv', 'awv_counts_2007_2016/', 'awv_loops', OWN, ''),
 ('awv_counts_2007_2016/raw/*.xls', 'raw/Waarden telposten', 'awv_loops', DOWN, ''),
 ('verkeerscentrum_2013_2026/raw/verkeerscentrum_volume_segments_month_2013_2026.json', 'verkeerscentrum_volume_segments_month_2013_2026.json', 'verkeerscentrum', OWN, ''),
 ('straatvinken_2019_2026/raw/*.xls', 'straatvinken_2019_2026/raw', 'straatvinken', DOWN, ''),
 ('nilu_adt_2026/*.parquet', 'nilu_adt_2026/', 'nilu_adt', DOWN, ''),
 ('wegenregister/Wegenregister_Wegsegment_WFS_2026-12-16.geojson.gz', 'wegenregister/', 'wegenregister', OWN, ''),
 ('wegenregister/wegsegmenten_v3_missing_2026-12-25.json.gz', 'wegsegmenten_v3_missing_2026-12-25.json.gz', 'wegenregister', OWN, ''), ('wegenregister/wegsegmenten_v3_network_2026-12-26.json.gz', 'wegsegmenten_v3_network_2026-12-26.json.gz', 'wegenregister', OWN, ''), ('wegenregister/wegsegmenten_v2_main_roads_2026-12-25.json.gz', 'wegsegmenten_v2_main_roads_2026-12-25.json.gz', 'wegenregister', OWN, ''),
 ('pavement_limburg/raw/Toplagen.zip', 'Toplagen.zip', 'awv_surface_layer_2019', DOWN, ''),
 ('pavement_limburg/raw/Werf_Lokale_omleidingen.zip', 'Werf_Lokale_omleidingen.zip', 'awv_local_detours', DOWN, ''),
 ('be_bridge_condition/VP_*.pdf', 'be_bridge_condition/', 'vp_bridge_condition', DOWN, ''),
 (R + 'be_grb/be_flanders_grb_bridges_and_municipalities_2026-12-22.json', 'be_flanders_grb_bridges_and_municipalities_2026-12-22.json', 'grb_knw', OWN, ''),
 (R + 'be_mow/be_mow_points_bridges_2026-12-22.json', 'be_mow_points_bridges_2026-12-22.json', 'mow_movable_bridges; mow_fixed_bridges; mow_dangerous_points', OWN, ''),
 (R + 'be_vr2021/condition_classes_41_structures_july_2021.csv', 'condition_classes_41_structures_july_2021.csv', 'vr_2021_condition', OWN, ''),
 (R + 'be_wallonia/be_wallonia_structures_and_projects_2026-12-22.json', 'be_wallonia_structures_and_projects_2026-12-22.json', 'wallonia_projects; wallonia_bdoa', OWN, ''),
 (R + 'be_gipod/gipod_hindrances_2021_2026.json.gz', 'be_gipod/', 'gipod', OWN, ''),
 (R + 'be_awv_flanders/Werf_Innames_part*.csv', 'Werf_Innames_part', 'awv_works', DOWN, ''),
 (R + 'be_awv_flanders/Verkeersborden_C21_C23_C24_C25_C27_C29.csv', 'Verkeersborden_C21', 'awv_signs', DOWN, ''),
 (R + 'be_awv_flanders/Standaardomleidingen.csv', 'Standaardomleidingen.csv', 'awv_standard_detours', DOWN, ''),
 (R + 'be_awv_flanders/KleineVerkeersveiligheidsingrepen_*.csv', 'KleineVerkeersveiligheidsingrepen_', 'awv_small_measures', DOWN, ''),
 (R + 'be_awv_telposten_2018/telposten.geojson', 'be_awv_telposten_2018/', 'awv_telposten', DOWN, ''),
 (R + 'be_awv_telposten_2018/publicatie_*.csv.gz', 'be_awv_telposten_2018/', 'awv_telposten', DOWN, ''),
 (R + 'be_verkeerscentrum_ramps/verkeerscentrum_segments_ramps_2012_2026.json.gz', 'be_verkeerscentrum_ramps/', 'verkeerscentrum', OWN, ''),
 (R + 'be_major_roads_noise_2021/hh_belangrijke_wegen_2021.zip', 'be_major_roads_noise_2021/', 'flanders_major_roads_2021', DOWN, 'https://dataplatform.omgeving.vlaanderen.be/public/mercatornet/hh_belangrijke_wegen_2021'),
 (R + 'be_major_roads_noise_2021/**/DF_1_5_MajorRoadSource_output_FL.gpkg', 'be_major_roads_noise_2021/', 'flanders_major_roads_2021', UNZIP, ''),
 (R + 'be_wallonia_traffic/*.xlsx', 'be_wallonia_traffic/', 'wallonia_traffic', DOWN, ''),
 (R + 'nl_rws/nl_rws_state_of_infrastructure_and_bridges_2026-12-22.json', 'nl_rws_state_of_infrastructure_and_bridges_', 'rws_state_of_infrastructure; rws_fis_bridges', OWN, ''),
 (R + 'nl_rws/kunstwerken_vlakken.csv', 'kunstwerken_vlakken.csv', 'rws_kerngis_structures', DOWN, 'https://geo.rijkswaterstaat.nl/services/ogc/gdr/kerngis_droog/ows?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&srsName=EPSG:28992&typeName=kerngis_droog:kunstwerken_vlakken'),
 (R + 'nl_rws/nl_rws_deklaag_surface_layer_2026-12-22.json', 'nl_rws_deklaag_surface_layer_2026-12-22.json', 'rws_surface_layer', OWN, ''),
 (R + 'nl_bron/01-01-2016_31-12-2025.zip', '01-01-2016_31-12-2025.zip', 'bron', DOWN, 'https://downloads.rijkswaterstaatdata.nl/bron/01-01-2016_31-12-2025.zip'),
 (R + 'nl_ndw/nl_signs_weight_height_width_length.csv', 'nl_signs_weight_height_width_length.csv', 'ndw_signs', OWN, ''),
 (R + 'nl_ndw/verkeersborden_actueel_beeld.csv.gz', 'verkeersborden_actueel_beeld.csv.gz', 'ndw_signs', DOWN, 'https://opendata.ndw.nu/verkeersborden_actueel_beeld.csv.gz'),
 (R + 'nl_ndw/planningsfeed_wegwerkzaamheden_en_evenementen.xml.gz', 'planningsfeed_wegwerkzaamheden_en_evenementen.xml.gz', 'ndw_planned_works', DOWN, 'https://opendata.ndw.nu/planningsfeed_wegwerkzaamheden_en_evenementen.xml.gz'),
 (R + 'de_bast_bridges/de_bridges_bast_esri_2026-11.json', 'de_bridges_bast_esri_2026-11.json', 'bast_bridges', OWN, ''),
 (R + 'de_unfallatlas/Unfallorte*_EPSG25832_CSV.zip', 'de_unfallatlas/', 'unfallatlas', DOWN, 'https://www.opengeodata.nrw.de/produkte/transport_verkehr/unfallatlas/{name}'),
 (R + 'de_autobahn/de_autobahn_works_closures_2026-12-22.json', 'de_autobahn/', 'autobahn_api', OWN, ''),
 (A + 'Brueckenstatistik-csv.csv', 'Brueckenstatistik-csv.csv', 'bast_bridges', DOWN, ''),
 (A + 'Zeitreihe.csv', 'Zeitreihe.csv', 'bast_counts', DOWN, 'https://www.bast.de/DE/Themen/Digitales/HF_1/Massnahmen/verkehrszaehlung/Daten/2025_1/Jawe2025.csv?view=renderTcDataExportCSVAlleJahre'),
 (A + 'Intensiteiten_beide_richtingen_weekdag.csv', 'Intensiteiten_beide_richtingen_weekdag.csv', 'utrecht_counts', DOWN, 'https://services.geodata-utrecht.nl/geoserver/v01_1_mobiliteit/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=v01_1_mobiliteit:Intensiteiten_beide_richtingen_weekdag'),
 (A + 'verkeersintensiteit_etmaal_weekdag.csv', 'verkeersintensiteit_etmaal_weekdag.csv', 'flevoland_counts', DOWN, ''), (A + 'telpunten.csv', 'telpunten.csv', 'flevoland_counts', DOWN, ''),
 (A + 'B22_Verkeersintensiteit_op_provinciale_wegen.csv', 'B22_Verkeersintensiteit', 'overijssel_counts', DOWN, 'https://services.geodataoverijssel.nl/geoserver/B22_wegen/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=B22_wegen:{stem}'),
 (A + 'geocst_vr*.csv', 'geocst_vr', 'zeeland_counts', DOWN, 'https://opengeodata.zeeland.nl/geoserver/Infra/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=Infra:{stem}'),
 (A + 'traffic_signs.csv', 'traffic_signs.csv', 'brussels_signs', DOWN, 'https://data.mobility.brussels/geoserver/bm_equipment/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=bm_equipment:{stem}'),
 (A + 'zaca_20*.csv', 'zaca_2020_2021', 'brussels_zaca', DOWN, 'https://data.mobility.brussels/geoserver/bm_security/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=bm_security:{stem}'),
 (A + 'ABS_W_VERHARDING.csv', 'ABS_W_VERHARDING.csv', 'zuid_holland_surface', DOWN, 'https://geodata.zuid-holland.nl/geoserver/verkeer/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=verkeer:{stem}'),
 (A + 'ABS_W_KUNSTWERKEN.csv', 'ABS_W_KUNSTWERKEN.csv', 'zuid_holland_structures', DOWN, 'https://geodata.zuid-holland.nl/geoserver/verkeer/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=verkeer:{stem}'),
 (A + 'ABS_W_GELEIDERAIL.csv', 'ABS_W_GELEIDERAIL.csv', 'zuid_holland_barriers', DOWN, 'https://geodata.zuid-holland.nl/geoserver/verkeer/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=verkeer:{stem}'),
 (A + 'Assetdata_Verhardingen.csv', 'Assetdata_Verhardingen.csv', 'utrecht_surface', DOWN, 'https://services.geodata-utrecht.nl/geoserver/v01_2_1_Wegen_Assets/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=v01_2_1_Wegen_Assets:{stem}'),
 (A + 'Assetdata_Kunstwerken.csv', 'Assetdata_Kunstwerken.csv', 'utrecht_structures', DOWN, 'https://services.geodata-utrecht.nl/geoserver/v01_2_1_Wegen_Assets/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=v01_2_1_Wegen_Assets:{stem}'),
 (A + 'Tunnelsections.csv', 'Tunnelsections.csv', 'brussels_tunnels', DOWN, 'https://data.mobility.brussels/geoserver/bm_network/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=bm_network:{stem}'),
 (A + 'brr_segments_speed.csv', 'brr_segments_speed.csv', 'brussels_segments', DOWN, 'https://data.mobility.brussels/geoserver/bm_network/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv&typeNames=bm_network:{stem}'),
 (A + 'wkd/*.gpkg', 'wkd/', 'rws_wkd', UNZIP, ''), (A + 'inweva/INWEVA_*.zip', 'inweva/', 'rws_inweva', DOWN, 'https://downloads.rijkswaterstaatdata.nl/inweva/{name}'),
 (A + 'awv_speed_cycle_refs_2026-12-24.json', 'awv_speed_cycle_refs_2026-12-24.json', 'awv_speed; awv_cycle_paths; awv_reference_points', OWN, ''),
 (A + 'awv_layers_2026-12-24.json', 'awv_layers_2026-12-24.json', 'awv_exceptional_transport; awv_medians; awv_barriers; awv_section_control', OWN, ''),
 (A + 'be_cycle_path_condition_2021.json', 'be_cycle_path_condition_2021.json', 'awv_cycle_path_condition', OWN, ''),
 (A + 'wallonia_network_2026-12-24.json', 'wallonia_network_2026-12-24.json', 'wallonia_network', OWN, ''),
 (A + 'weggeg_2026-12-24.json', 'weggeg_2026-12-24.json', 'rws_weggeg', OWN, '')]
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()
def main():
    p = OUT + 'source_checksums.csv'
    if '--check' in sys.argv:
        bad = 0
        for r in csv.DictReader(open(p, encoding='utf-8')):
            f = RAW + r['file']; s = 'missing' if not os.path.exists(f) else 'other size' if os.path.getsize(f) != int(r['bytes']) else 'other content' if sha(f) != r['sha256'] else ''
            if s: bad += 1; print(f'{s:14s}{r["file"]}')
        print('files that are missing or differ:', bad); return
    code = {os.path.basename(f): open(f, encoding='utf-8').read() for f in glob.glob(HERE + '/*.py') if os.path.basename(f) not in ('source_checksums.py', 'refresh.py')}; adr = pd.read_csv(OUT + 'CATALOGUE.csv', keep_default_na=False).set_index('source_id').address.to_dict(); out, seen = [], set()
    for pat, key, ids, form, url in F:
        g = sorted(q for q in glob.glob(RAW + pat, recursive=True) if '__MACOSX' not in q); scripts = sorted(f for f, t in code.items() if key in t)
        if not g: print('not there:', pat)
        if not scripts: print('read by no script:', pat)
        for q in g:
            f = q[len(RAW):]; seen.add(os.path.basename(f)); out.append([f, os.path.getsize(q), sha(q), dt.date.fromtimestamp(os.path.getmtime(q)).isoformat(), ids, form, '; '.join(dict.fromkeys(adr.get(i, '') for i in ids.split('; ') if i)), url.format(name=os.path.basename(f), stem=os.path.basename(f).rsplit('.', 1)[0]), '; '.join(scripts)])
    have = {os.path.basename(f) for f in glob.glob(RAW + '**/*.*', recursive=True)}; named = {os.path.basename(x) for t in code.values() for x in re.findall(r"[\w/ .-]+\.(?:csv|json|geojson|gz|zip|gpkg|parquet|xlsx|xls|txt|pdf)\b", t)}
    print('named in the code, there under RAW, and not in this list:', sorted((named & have) - seen) or 'none')
    out.sort(); w = csv.writer(open(p, 'w', newline='', encoding='utf-8')); w.writerow(['file', 'bytes', 'sha256', 'file_date', 'source_id', 'form', 'address', 'direct_address', 'scripts']); w.writerows(out); print(len(out), 'files', round(sum(r[1] for r in out) / 1e9, 2), 'GB', pd.Series([r[5] for r in out]).value_counts().to_dict())
if __name__ == '__main__': main()
