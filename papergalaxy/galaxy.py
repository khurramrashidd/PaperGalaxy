"""The map: 2D and 3D coordinates (UMAP, or PCA as fallback), clusters
(K-means, number chosen by silhouette unless given), cluster names from
class-based TF-IDF, representative papers, trends by year, research gaps and
semantic search."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field

import numpy as np

from .embed import Space, embed
from .paper import Paper

MAX_K = 8  # eight distinguishable colours; more topics fold into bigger clusters
EXTRA_STOP = {
    "paper", "papers", "study", "studies", "result", "results", "method", "methods", "approach", "approaches", "propose",
    "proposed", "using", "based", "new", "show", "shows", "present", "use", "used", "different", "data", "model",
    "models", "also", "however", "two", "one", "first", "work", "provide", "provides", "may", "can", "well", "high",
    "large", "research", "analysis", "performance", "significant", "significantly", "including", "within", "among",
    "across", "via", "towards", "toward", "novel", "existing", "recent", "various", "important", "potential", "effect",
    "effects", "found", "number", "level", "time", "case", "aim", "aims", "objective", "conclusion", "conclusions",
    "background", "introduction", "patients", "participants", "et", "al", "abstract", "article", "review",
}


@dataclass
class Cluster:
    id: int
    size: int
    terms: list[str]
    name: str  # short human label (rules: top terms; AI may rename)
    summary: str = ""
    top: list[int] = field(default_factory=list)  # paper indexes closest to the centre
    years: dict[int, int] = field(default_factory=dict)
    growth: float = 0.0  # share of papers from the last 3 years
    ai: str = ""  # provider that named it, if any


@dataclass
class Galaxy:
    query: str
    papers: list[Paper]
    space: Space
    xyz: np.ndarray  # (n, 3)
    xy: np.ndarray  # (n, 2)
    labels: np.ndarray  # (n,)
    clusters: list[Cluster]
    reducer: str  # "UMAP" or "PCA"
    group: list[str] = field(default_factory=list)  # for compare: which topic each paper came from
    status: dict = field(default_factory=dict)

    @property
    def vectors(self) -> np.ndarray:
        return self.space.vectors

    def cluster_of(self, i: int) -> Cluster:
        return self.clusters[int(self.labels[i])]


# ------------------------------------------------------------------ reduce
def _pca(X: np.ndarray, d: int) -> np.ndarray:
    Xc = X - X.mean(axis=0)
    if min(Xc.shape) <= d:
        out = np.zeros((X.shape[0], d), dtype=np.float32)
        out[:, : min(Xc.shape)] = Xc[:, : min(Xc.shape)]
        return out
    u, s, _ = np.linalg.svd(Xc, full_matrices=False)
    return (u[:, :d] * s[:d]).astype(np.float32)


def reduce(X: np.ndarray, d: int, seed: int = 42) -> tuple[np.ndarray, str]:
    n = X.shape[0]
    if n >= 20:
        try:
            import inspect
            import warnings

            import umap

            kw = dict(n_components=d, n_neighbors=min(15, n - 1), min_dist=0.1, metric="cosine", random_state=seed,
                      n_jobs=1, low_memory=True)
            if "compatibility_layout" in inspect.signature(umap.UMAP).parameters:
                kw["compatibility_layout"] = True  # same layout as umap-learn 0.5 (the notebook)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                return umap.UMAP(**kw).fit_transform(X).astype(np.float32), "UMAP"
        except Exception:  # noqa: BLE001 - numba trouble or tiny data: fall back
            pass
    return _pca(X, d), "PCA"


def _scale(Y: np.ndarray) -> np.ndarray:
    Y = Y - Y.mean(axis=0)
    m = np.abs(Y).max() or 1.0
    return (Y / m * 10).astype(np.float32)


# ------------------------------------------------------------------ cluster
def choose_k(X: np.ndarray, lo: int = 3, hi: int = MAX_K, seed: int = 42) -> int:
    from sklearn.cluster import KMeans
    from sklearn.metrics import silhouette_score

    n = X.shape[0]
    hi = min(hi, max(2, n // 8))
    if n < 12 or hi < lo:
        return max(1, min(lo, n // 4 or 1))
    best, best_s = lo, -1.0
    for k in range(lo, hi + 1):
        lab = KMeans(n_clusters=k, n_init=4, random_state=seed).fit_predict(X)
        s = silhouette_score(X, lab, metric="cosine", sample_size=min(n, 400), random_state=seed)
        if s > best_s + 0.005:
            best, best_s = k, s
    return best


def cluster(X: np.ndarray, k: int, seed: int = 42) -> tuple[np.ndarray, np.ndarray]:
    from sklearn.cluster import KMeans

    if k <= 1:
        return np.zeros(X.shape[0], dtype=int), X.mean(axis=0, keepdims=True)
    km = KMeans(n_clusters=k, n_init=8, random_state=seed).fit(X)
    # number clusters by size, biggest first, so colours are stable for the same data
    order = np.argsort(-np.bincount(km.labels_, minlength=k))
    remap = {int(old): new for new, old in enumerate(order)}
    return np.array([remap[int(x)] for x in km.labels_]), km.cluster_centers_[order]


def label_terms(texts: list[str], labels: np.ndarray, k: int, top: int = 6) -> list[list[str]]:
    """Class-based TF-IDF: words frequent in one cluster and rare in the others."""
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, CountVectorizer

    stop = list(ENGLISH_STOP_WORDS | EXTRA_STOP)
    docs = [" ".join(t for t, lab in zip(texts, labels, strict=True) if lab == c) for c in range(k)]
    try:
        cv = CountVectorizer(stop_words=stop, ngram_range=(1, 2), min_df=1, token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z\-]{2,}\b")
        M = cv.fit_transform(docs).toarray().astype(float)
    except ValueError:
        return [[] for _ in range(k)]
    vocab = np.array(cv.get_feature_names_out())
    tf = M / np.maximum(M.sum(axis=1, keepdims=True), 1)
    idf = np.log(1 + M.sum(axis=1).mean() / np.maximum(M.sum(axis=0), 1))
    score = tf * idf
    out = []
    for c in range(k):
        picks: list[str] = []
        for j in np.argsort(-score[c]):
            term = vocab[j]
            if score[c, j] <= 0:
                break
            if any(term in p or p in term for p in picks):
                continue
            picks.append(term)
            if len(picks) == top:
                break
        out.append(picks)
    return out


def name_from_terms(terms: list[str]) -> str:
    return " · ".join(t.title() if t.islower() else t for t in terms[:3]) or "Mixed"


# ------------------------------------------------------------------ build
def build(query: str, papers: list[Paper], k: int | None = None, group: list[str] | None = None,
          status: dict | None = None, seed: int = 42) -> Galaxy:
    if len(papers) < 3:
        raise ValueError("too_few")
    space = embed(papers)
    X = space.vectors
    if k is None:
        k = choose_k(X, seed=seed)
    k = max(1, min(k, MAX_K, len(papers)))
    labels, centres = cluster(X, k, seed)
    xyz, red = reduce(X, 3, seed)
    xy, _ = reduce(X, 2, seed)
    texts = [p.text for p in papers]
    terms = label_terms(texts, labels, k)
    this_year = max([p.year for p in papers if p.year] or [2026])
    clusters = []
    for c in range(k):
        idx = np.where(labels == c)[0]
        sims = X[idx] @ (centres[c] / (np.linalg.norm(centres[c]) or 1))
        top = [int(idx[j]) for j in np.argsort(-sims)[:6]]
        years = Counter(papers[i].year for i in idx if papers[i].year)
        recent = sum(v for y, v in years.items() if y >= this_year - 2)
        clusters.append(Cluster(id=c, size=len(idx), terms=terms[c], name=name_from_terms(terms[c]), top=top,
                                years=dict(sorted(years.items())), growth=recent / max(1, sum(years.values()))))
    return Galaxy(query=query, papers=papers, space=space, xyz=_scale(xyz), xy=_scale(xy), labels=labels,
                  clusters=clusters, reducer=red, group=group or [], status=status or {})


# ------------------------------------------------------------------ use the map
def stems(text: str) -> set[str]:
    """Crude stems (first 5 letters) so 'accurate' meets 'accuracy' and 'phones' meets 'phone'."""
    return {w[:5] for w in re.findall(r"[a-z0-9\-]{3,}", text.lower()) if w not in EXTRA_STOP}


def search(g: Galaxy, text: str, top: int = 10) -> list[tuple[int, float]]:
    """Semantic search: cosine similarity in the paper space, with a small boost
    for exact word overlap so names and acronyms still count."""
    q = g.space.query(text)
    sims = g.vectors @ q
    words = stems(text)
    if words:
        bonus = np.array([len(words & stems(p.text)) / len(words) for p in g.papers])
        sims = sims + 0.15 * bonus
    order = np.argsort(-sims)[:top]
    return [(int(i), float(sims[i])) for i in order]


def similar(g: Galaxy, i: int, top: int = 6) -> list[tuple[int, float]]:
    sims = g.vectors @ g.vectors[i]
    order = [int(j) for j in np.argsort(-sims) if j != i][:top]
    return [(j, float(sims[j])) for j in order]


def trends(g: Galaxy) -> list[dict]:
    """Rows of {year, cluster, count} for papers with a year."""
    rows = Counter((g.papers[i].year, int(g.labels[i])) for i in range(len(g.papers)) if g.papers[i].year)
    return [{"year": y, "cluster": c, "count": n} for (y, c), n in sorted(rows.items())]


def gaps(g: Galaxy, top: int = 5) -> list[dict]:
    """Pairs of clusters that are close in meaning but joined by few papers.

    For every pair (a, b): closeness = cosine similarity of the centres;
    bridge = papers whose two nearest centres are a and b with a small margin.
    A gap is a close pair with a thin bridge; its words are the terms the two
    clusters share least, which suggests what a paper joining them would study."""
    k = len(g.clusters)
    if k < 2:
        return []
    X = g.vectors
    C = np.vstack([X[g.labels == c].mean(axis=0) for c in range(k)])
    C = C / np.maximum(np.linalg.norm(C, axis=1, keepdims=True), 1e-9)
    S = X @ C.T
    two = np.argsort(-S, axis=1)[:, :2]
    margin = S[np.arange(len(X)), two[:, 0]] - S[np.arange(len(X)), two[:, 1]]
    out = []
    for a in range(k):
        for b in range(a + 1, k):
            close = float(C[a] @ C[b])
            pair = ((two[:, 0] == a) & (two[:, 1] == b)) | ((two[:, 0] == b) & (two[:, 1] == a))
            bridge = [int(i) for i in np.where(pair & (margin < 0.05))[0]]
            size = min(g.clusters[a].size, g.clusters[b].size)
            thin = 1 - min(1.0, len(bridge) / max(1, 0.25 * size))
            score = max(0.0, close) * thin
            out.append({"a": a, "b": b, "closeness": round(close, 3), "bridge": bridge, "score": round(score, 3),
                        "terms": [t for t in g.clusters[a].terms[:3]] + [t for t in g.clusters[b].terms[:3]]})
    out.sort(key=lambda x: -x["score"])
    return out[:top]


def emerging(g: Galaxy) -> list[Cluster]:
    return sorted((c for c in g.clusters if c.size >= 3), key=lambda c: -c.growth)


def authors(g: Galaxy, top: int = 15) -> tuple[list[dict], list[tuple[str, str, int]]]:
    """Top authors (papers, citations) and co-author pairs among them."""
    count, cites, clus = Counter(), Counter(), {}
    for i, p in enumerate(g.papers):
        for a in p.authors[:25]:
            count[a] += 1
            cites[a] += p.citations or 0
            clus.setdefault(a, Counter())[int(g.labels[i])] += 1
    names = [a for a, _ in count.most_common(top)]
    rows = [{"author": a, "papers": count[a], "citations": cites[a], "cluster": clus[a].most_common(1)[0][0]}
            for a in names]
    pairs = Counter()
    keep = set(names)
    for p in g.papers:
        au = [a for a in p.authors[:25] if a in keep]
        for x in range(len(au)):
            for y in range(x + 1, len(au)):
                pairs[tuple(sorted((au[x], au[y])))] += 1
    return rows, [(a, b, n) for (a, b), n in pairs.most_common(60)]


def compare(topic_a: str, papers_a: list[Paper], topic_b: str, papers_b: list[Paper], k: int | None = None) -> dict:
    """One map for two topics, and how much they overlap."""
    seen, papers, group = set(), [], []
    for t, ps in ((topic_a, papers_a), (topic_b, papers_b)):
        for p in ps:
            if p.key() in seen:
                idx = next(i for i, q in enumerate(papers) if q.key() == p.key())
                group[idx] = "both"
                continue
            seen.add(p.key())
            papers.append(p)
            group.append(t)
    g = build(f"{topic_a} vs {topic_b}", papers, k=k, group=group)
    X = g.vectors
    S = X @ X.T
    np.fill_diagonal(S, -1)
    nn = np.argmax(S, axis=1)
    lab = np.array(group)
    mix = {}
    for t in (topic_a, topic_b):
        idx = np.where(lab == t)[0]
        other = topic_b if t == topic_a else topic_a
        mix[t] = float(np.mean([lab[nn[i]] in (other, "both") for i in idx])) if len(idx) else 0.0
    per_cluster = []
    for c in g.clusters:
        idx = np.where(g.labels == c.id)[0]
        n_a = int(sum(lab[i] in (topic_a, "both") for i in idx))
        n_b = int(sum(lab[i] in (topic_b, "both") for i in idx))
        per_cluster.append({"cluster": c.id, "a": n_a, "b": n_b})
    shared = [r["cluster"] for r in per_cluster if min(r["a"], r["b"]) >= max(2, 0.2 * (r["a"] + r["b"]))]
    bridge = []
    if mix[topic_a] or mix[topic_b]:
        ia, ib = np.where(lab == topic_a)[0], np.where(lab == topic_b)[0]
        if len(ia) and len(ib):
            cross = S[np.ix_(ia, ib)]
            flat = np.argsort(-cross, axis=None)[:5]
            bridge = [(int(ia[f // len(ib)]), int(ib[f % len(ib)]), float(cross.flat[f])) for f in flat]
    return {"galaxy": g, "topics": (topic_a, topic_b), "mix": mix, "per_cluster": per_cluster, "shared": shared, "both": int((lab == "both").sum()),
            "bridge": bridge}
