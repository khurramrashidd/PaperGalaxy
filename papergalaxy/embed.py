"""Turn papers into vectors.

1. all-MiniLM-L6-v2 (384 dimensions, the notebook's model) through fastembed's
   ONNX runtime: no PyTorch, small enough for Streamlit's free tier. The model
   (about 90 MB) downloads once and is cached.
2. If the model cannot load (no internet, blocked download, low memory), a
   TF-IDF + truncated SVD space (LSA) is built from the papers themselves, so
   the app always works. The map then shows word overlap rather than meaning,
   and the app says so.

Paper vectors are cached by (model, paper id), so searching the same topic
again, or a topic that shares papers, does not embed them twice."""

from __future__ import annotations

import threading
from collections import OrderedDict
from dataclasses import dataclass

import numpy as np

from . import config
from .paper import Paper

MINILM = "minilm"
LSA = "tfidf"
_model = None
_model_error = ""
_model_lock = threading.Lock()
_cache: OrderedDict[tuple[str, str], np.ndarray] = OrderedDict()
_cache_lock = threading.Lock()
CACHE_MAX = 20000
_factory = None  # tests can inject a fake model factory


@dataclass
class Space:
    """Vectors for a set of papers plus a way to embed a query into the same space."""

    vectors: np.ndarray  # (n, d), rows L2-normalised
    method: str  # MINILM or LSA
    model_name: str
    _lsa: tuple | None = None  # (vectorizer, svd) for LSA

    def query(self, text: str) -> np.ndarray:
        if self.method == MINILM:
            return _normalise(np.asarray(_embed_model([text]), dtype=np.float32))[0]
        vec, svd = self._lsa
        return _normalise(svd.transform(vec.transform([text])).astype(np.float32))[0]


def set_factory(factory) -> None:
    """factory(model_name) -> object with .embed(list[str]) -> iterable of vectors."""
    global _factory, _model, _model_error
    _factory, _model, _model_error = factory, None, ""
    with _cache_lock:
        _cache.clear()


def _normalise(m: np.ndarray) -> np.ndarray:
    n = np.linalg.norm(m, axis=1, keepdims=True)
    n[n == 0] = 1.0
    return m / n


def model_status() -> tuple[bool, str]:
    """(loaded, error) for the sidebar."""
    return _model is not None, _model_error


def _load():
    global _model, _model_error
    if _model is not None:
        return _model
    if _model_error or (config.embed_offline() and _factory is None):
        return None
    with _model_lock:
        if _model is None and not _model_error:
            try:
                if _factory is not None:
                    _model = _factory(config.embed_model())
                else:
                    from fastembed import TextEmbedding

                    _model = TextEmbedding(config.embed_model(), threads=2)
            except Exception as exc:  # noqa: BLE001 - any failure: fall back to TF-IDF
                _model_error = f"{type(exc).__name__}: {str(exc)[:160]}"
    return _model


def _embed_model(texts: list[str]) -> list:
    m = _load()
    if m is None:
        raise RuntimeError(_model_error or "model off")
    return list(m.embed(texts, batch_size=32))


def _lsa_space(texts: list[str], dims: int = 128):
    from sklearn.decomposition import TruncatedSVD
    from sklearn.feature_extraction.text import TfidfVectorizer

    vec = TfidfVectorizer(stop_words="english", max_df=0.8, min_df=1, ngram_range=(1, 2), sublinear_tf=True,
                          max_features=30000)
    X = vec.fit_transform(texts)
    k = max(2, min(dims, X.shape[0] - 1, X.shape[1] - 1))
    svd = TruncatedSVD(n_components=k, random_state=42)
    Z = svd.fit_transform(X).astype(np.float32)
    return _normalise(Z), (vec, svd)


def embed(papers: list[Paper]) -> Space:
    texts = [p.text[:2000] for p in papers]
    model = _load()
    if model is not None:
        name = config.embed_model()
        todo = [i for i, p in enumerate(papers) if (name, p.id) not in _cache]
        try:
            if todo:
                vecs = _normalise(np.asarray(_embed_model([texts[i] for i in todo]), dtype=np.float32))
                with _cache_lock:
                    for i, v in zip(todo, vecs, strict=True):
                        _cache[(name, papers[i].id)] = v
                        if len(_cache) > CACHE_MAX:
                            _cache.popitem(last=False)
            with _cache_lock:
                rows = [_cache[(name, p.id)] for p in papers]
                for p in papers:
                    _cache.move_to_end((name, p.id))
            return Space(np.vstack(rows), MINILM, name)
        except Exception:  # noqa: BLE001 - e.g. out of memory mid-way: fall back
            pass
    Z, lsa = _lsa_space(texts)
    return Space(Z, LSA, "TF-IDF + SVD", lsa)


def cached_count() -> int:
    return len(_cache)
