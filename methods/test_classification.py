"""Test 4 of METHODS.md: ways to find the class of road works from the text of a record.

    python methods/test_classification.py            # writes result_classification.csv and result_classification_limits.csv

The Agency for Roads and Traffic of Flanders (AWV) gives works a type from a list of its own. The test hides this type, finds the class from the description, and compares.
Records with the same words (numbers left out) are never split between learning and testing.
"""
import os, re, sys, numpy as np, pandas as pd
from sklearn.cluster import MiniBatchKMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics import f1_score
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import normalize
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.environ.get('BASE') or os.path.join(HERE, '..'); sys.path.insert(0, os.path.join(HERE, '..', 'code'))
import text_class as T


def rule():
    """text_kind of code/works.py, the word lists behind the field kind_from_text; read from the file, because works.py builds its table when it is imported"""
    p = os.path.join(HERE, '..', 'code', 'works.py'); t = open(p if os.path.exists(p) else os.path.join(BASE, 'code', 'works.py'), encoding='utf-8').read()
    g = {'re': re}; exec(t[t.index('OBJ = r'):t.index('def text_kind')] + t[t.index('def text_kind'):].split('\n\n')[0].split('\nR = ')[0], g); return g['text_kind']


def main():
    d = T.labelled(pd.read_parquet(os.path.join(BASE, 'data', 'works', 'BE.parquet'), columns=['work_id', 'source_id', 'site_key', 'kind', 'source_type', 'description'])); print(len(d), 'records,', d.site_key.nunique(), 'sites,', d.same_text.nunique(), 'different texts', d.kind.value_counts().to_dict())
    y = d.kind.values; P = {}; tk = rule(); lists = np.array([tk(t, None) or '' for t in d.text], object); sup, clu = (np.full(len(d), '', object) for _ in range(2)); lead = np.zeros(len(d))
    for a, b in GroupKFold(5, shuffle=True, random_state=0).split(d, groups=d.same_text):
        m = T.Model().fit(d.text[a], y[a]); sup[b], lead[b] = m.predict(d.text[b])
        z = TruncatedSVD(100, random_state=0).fit(m.A); km = MiniBatchKMeans(60, random_state=0, n_init=5).fit(normalize(z.transform(m.A))); name = pd.Series(y[a]).groupby(km.labels_).agg(lambda q: q.value_counts().index[0]); clu[b] = pd.Series(km.predict(normalize(z.transform(m.weights(d.text[b]))))).map(name).fillna('').values
    P['word lists'] = lists; P['clustering of the texts (k-means), each cluster named by its most frequent class'] = clu; P['TF-IDF and linear support vector machine'] = sup
    P[f'the same, only where the class leads by {T.SURE} or more'] = np.where(lead >= T.SURE, sup, ''); P['word lists and support vector machine agree'] = np.where(lists == sup, lists, ''); none = lists == ''; print('words per description, median', pd.Series(d.text).str.split().str.len().median(), '; records without an answer of the word lists', none.sum(), 'of which the model is sure of', (none & (lead >= T.SURE)).sum(), 'and right in', round((sup == y)[none & (lead >= T.SURE)].mean(), 4))
    out = []
    for w, p in P.items():
        k = p != ''; o = dict(method=w, answered=k.mean(), right_when_answered=(p[k] == y[k]).mean(), right_of_all=(p == y).mean(), macro_f1=f1_score(y, p, labels=T.CLASSES, average='macro', zero_division=0)); o.update({'f1: ' + c: f1_score(y == c, p == c) for c in T.CLASSES}); out.append(o)
    o = pd.DataFrame(out); o.round(5).to_csv(os.path.join(HERE, 'result_classification.csv'), index=False); print(o.round(3).to_string())
    o = pd.DataFrame([dict(lead_at_least=c, answered=(lead >= c).mean(), right_when_answered=(sup == y)[lead >= c].mean(), macro_f1=f1_score(y, np.where(lead >= c, sup, ''), labels=T.CLASSES, average='macro', zero_division=0), right_where_word_lists_have_no_answer=(sup == y)[none & (lead >= c)].mean()) for c in np.arange(0, 1.51, .25)]); o.round(5).to_csv(os.path.join(HERE, 'result_classification_limits.csv'), index=False); print(o.round(3).to_string())


if __name__ == '__main__': main()
