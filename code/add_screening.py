# Adds the results of two methods that METHODS.md compares and tests. Values of the sources are not changed.
# 1. traffic_per_year: jump_ratio, jump_check, jump_years and jump_nearby, for volumes that differ from the years beside them (screening.py).
# 2. works of Belgium: kind_from_text gets the class "road equipment and roadside" from a text model where the word lists of works.py find none, and kind_from_text_method says which of the two gave the class (text_class.py).
#    The other classes of the model are not used: read against the texts, 24 of 42 records of the class pavement and 31 of 40 of the class structure were right, 146 of 148 of road equipment and roadside (methods/sample_text_classes.csv).
# Runs after add_traffic.py and works.py; can be run twice with the same result.
from common import *
import screening as S, text_class as T
KEEP = ['road equipment and roadside']
def volumes():
    d = S.load(OUT); x = S.features(d, d.vehicles_per_day.values.astype(float)); rule = S.jump(x); both = rule & S.top(S.forest(x)); near = S.nearby(x, S.places_nearby(d))
    step = np.exp(x.mean_step.values); r = pd.DataFrame(dict(jump_ratio=np.where(x['prev'].notna() | x['next'].notna(), step.round(3), np.nan), jump_check=np.where(both, 'two methods', np.where(rule, 'one method', 'no jump')), jump_years=pd.array(x.beside.values, 'Int8'), jump_nearby=np.where(rule & (near == 1), 'yes', np.where(rule & (near == 0), 'no', None))), index=pd.MultiIndex.from_arrays([d.site_id.astype(str), d.year.astype(int)]))
    for c in ('BE', 'NL', 'DE'):
        k = pd.read_parquet(f'{OUT}data/traffic_per_year/{c}.parquet', columns=['site_id', 'year']); n = r.reindex(pd.MultiIndex.from_arrays([k.site_id.astype(str), k.year.astype(int)])).reset_index(drop=True); extend('traffic_per_year', c, n, ['jump_ratio', 'jump_check', 'jump_years', 'jump_nearby'])
        print(c, n.jump_check.value_counts().to_dict(), 'also nearby', n.jump_nearby.value_counts().to_dict(), 'not judged', int(n.jump_check.isna().sum()))
def texts():
    w = pd.read_parquet(OUT + 'data/works/BE.parquet', columns=['work_id', 'source_id', 'site_key', 'kind', 'kind_from_text', 'source_type', 'description']); have = pq.read_schema(OUT + 'data/works/BE.parquet').names
    if 'kind_from_text_method' in have: m = pd.read_parquet(OUT + 'data/works/BE.parquet', columns=['kind_from_text_method']).kind_from_text_method.astype(object); w['kind_from_text'] = w.kind_from_text.astype(object).where(m.ne('text model'))      # a second run starts from the word lists
    k = w.kind_from_text.astype(object).where(w.kind_from_text.notna(), None); L = T.labelled(w); m = T.Model().fit(L.text, L.kind.values); print('learned from', len(L), 'records')
    q = w[w.source_id.astype(str).eq('awv_works') & w.kind.astype(object).eq('other') & k.isna() & w.description.notna()]; q = q[T.words(q.description).str.len() > 2]; c, lead = m.predict(q.description); use_ = np.isin(c, KEEP) & (lead >= T.SURE)
    how = pd.Series(np.where(k.notna(), 'word list', None), index=w.index, dtype=object); k[q.index[use_]] = c[use_]; how[q.index[use_]] = 'text model'; print('records without a class', len(q), 'class from the model', int(use_.sum()))
    write_kind(k, how)
def write_kind(k, how):
    """kind_from_text stays where it is among the fields; kind_from_text_method is new, behind the older fields. The other countries get the method too, so that all have the same fields."""
    for c, a, b in (('BE', k, how), ('NL', None, None), ('DE', None, None)):
        p = f'{OUT}data/works/{c}.parquet'; t = pq.read_table(p)
        if 'kind_from_text' not in t.column_names: continue
        if a is None: v = t['kind_from_text'].to_pandas(); b = pd.Series(np.where(v.notna(), 'word list', None), dtype=object)
        else: i = t.column_names.index('kind_from_text'); t = t.set_column(i, t.schema.field(i), pa.chunked_array([pa.array(a.tolist(), t.schema.field(i).type)])); pq.write_table(t, p, compression='zstd', row_group_size=50000)
        extend('works', c, pd.DataFrame(dict(kind_from_text_method=b.values)), ['kind_from_text_method'])
if __name__ == '__main__': volumes(); texts()
