"""Finds the class of road works from the words of a record: TF-IDF weights of words, word pairs and groups of three to five letters, and a linear support vector machine.

It learns from the works of the Agency for Roads and Traffic of Flanders (AWV) whose type names one kind of object. METHODS.md explains the choice, methods/test_classification.py measures it. The functions here are used by both.
"""
import numpy as np, pandas as pd
from scipy.sparse import hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
CLASSES = ['pavement', 'structure', 'road equipment and roadside', 'cycle path']
SURE = 1.0      # the best class must lead the second by this much in the decision value


def words(text): return text.astype(str).str.lower().str.replace(r'[\W\d_]+', ' ', regex=True).str.strip()


def labelled(d):
    """the records to learn from: one row per site, class and text. A type with a list of objects names no single class and is left out."""
    d = d[d.source_id.astype(str).eq('awv_works') & d.kind.astype(object).isin(CLASSES) & d.description.notna() & ~d.source_type.astype(str).str.contains(',')]
    d = d.assign(kind=d.kind.astype(str), text=d.description.astype(str), same_text=words(d.description)); return d[d.same_text.str.len() > 2].sort_values('work_id', kind='stable').drop_duplicates(['site_key', 'kind', 'same_text']).reset_index(drop=True)


class Model:
    def fit(self, text, kind):
        self.v = [TfidfVectorizer(sublinear_tf=True, min_df=2, ngram_range=(1, 2)), TfidfVectorizer(sublinear_tf=True, min_df=3, analyzer='char_wb', ngram_range=(3, 5))]
        self.A = hstack([x.fit_transform(text) for x in self.v]).tocsr(); self.m = LinearSVC(C=.5, class_weight='balanced', random_state=0).fit(self.A, kind); return self

    def weights(self, text): return hstack([x.transform(text) for x in self.v]).tocsr()

    def predict(self, text):
        """the class, and how far it leads the second"""
        s = self.m.decision_function(self.weights(text)); o = np.sort(s, 1); return self.m.classes_[s.argmax(1)].astype(object), o[:, -1] - o[:, -2]
