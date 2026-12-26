"""Bridges of a region with their condition, the scale of the mark and its source: a German district and a Belgian province.
Rules used: marks are only compared within one scale; a bridge without a mark is shown as such and is not a good bridge;
the classes of the Flemish administration stand in the table bridge_condition, most of them without a link to a bridge,
so they are listed beside the clusters and not added to them. Needs pandas and pyarrow; reads 9 MB.
Other regions: python 3_condition_of_bridges.py DEA5 BE24 (codes of NUTS 2024; the lists by class exist for Flanders only)."""
import os, sys
import pandas as pd
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '')      # the files of this clone, when they are there. Else by address, with the tag of the version, so that the numbers stay the same
BASE = os.environ.get('BASE') or (HERE if os.path.isdir(HERE + 'data') else 'https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/v2.0.0/')
SCALE_2020 = 'class of April 2020, 1 good, 2 acceptable, 3 moderate, 4 very poor'
SCALE_2026 = 'class of April 2026, only 4 poor and 5 very poor are named'

def bridges(code):
    cc = code[:2]; b = pd.read_parquet(f'{BASE}clusters/bridges_{cc}.parquet')
    b = b[b.nuts3.astype(str).str.startswith(code) & (b.structure_group.astype(str) == 'bridge')]
    m = pd.read_parquet(f'{BASE}clusters/bridge_members_{cc}.parquet', filters=[('table', '==', 'bridges')], columns=['cluster_id', 'record_id'])
    r = pd.read_parquet(f'{BASE}data/bridges/{cc}.parquet', columns=['bridge_id', 'condition_value', 'source_id'])
    m = m.merge(r[r.condition_value.notna()], left_on='record_id', right_on='bridge_id')      # the record that gave the mark
    return b.assign(condition_source=b.cluster_id.map(m.groupby('cluster_id').source_id.agg(lambda s: '; '.join(sorted(set(s.astype(str)))))))

CODES = sys.argv[1:] or ['DEA23', 'BE22']
for code in CODES:
    b = bridges(code); k = b[b.condition_value.notna()]
    print(f'\n{code}: {len(b)} bridges, {len(k)} with a mark, {len(b) - len(k)} without')
    if k.empty: continue
    print(k.groupby(['condition_scale', 'condition_source'], observed=True).condition_value.describe()[['count', 'min', '50%', 'max']].to_string())
    print(k.sort_values('condition_value', ascending=False)[['cluster_id', 'name', 'year_built', 'condition_value', 'last_inspection']].head(5).to_string(index=False))
code = next((k for k in CODES if k.startswith('BE2')), 'BE2'); c = pd.read_parquet(BASE + 'data/bridge_condition/BE.parquet'); c = c[c.nuts3.astype(str).str.startswith(code)]
print(f'\n{code}, table bridge_condition (source vp_bridge_condition): {len(c)} structures, {c.cluster_id.notna().sum()} linked to a bridge')
for field, scale in (('condition_class_2020', SCALE_2020), ('condition_class_2026', SCALE_2026)):
    print(f'  {scale}: ' + ', '.join(f'{int(v)}: {n}' for v, n in c[field].value_counts().sort_index().items()) + f', none given: {c[field].isna().sum()}')
worst = c[c.condition_class_2026.notna()].sort_values(['condition_class_2026', 'structure_number'], ascending=[False, True])
print(worst[['structure_number', 'name', 'municipality', 'condition_class_2020', 'condition_class_2026', 'latest_inspection', 'cluster_id']].head(5).to_string(index=False))
print('Sources: BASt, CC BY 4.0; Vlaams Parlement and Departement MOW, see DATA_LICENCES.md. Dataset version 2.0.0')
