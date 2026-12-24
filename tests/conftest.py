"""Test setup: fully offline. All eight paper sources are answered by fakes
built from the fictional sample papers; the meaning model is replaced by
TF-IDF (or a small fake model where a test asks for it); the AI chain is off
unless a test scripts it."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from urllib.parse import unquote

import httpx
import pytest

ROOT = Path(__file__).resolve().parent.parent
TESTS = Path(__file__).resolve().parent
for p in (ROOT, TESTS):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

os.environ["PAPERGALAXY_AI_OFFLINE"] = "1"
os.environ["PAPERGALAXY_EMBED_OFFLINE"] = "1"
os.environ["SEMANTIC_SCHOLAR_LICENSED"] = os.environ["CORE_LICENSED"] = "1"  # their clients are tested; off by default
KEYS = ("POLLINATIONS_API_KEY", "CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_API_TOKEN", "GROQ_API_KEY", "GEMINI_API_KEY",
        "OPENALEX_API_KEY", "SEMANTIC_SCHOLAR_API_KEY", "CORE_API_KEY", "NCBI_API_KEY")
for _k in KEYS:
    os.environ[_k] = ""

import papergalaxy.config as _cfg  # noqa: E402

_real_get_secret = _cfg.get_secret


def _test_get_secret(name: str, default: str = "") -> str:
    """Ignore a developer's real .streamlit/secrets.toml while testing."""
    if name in KEYS or name.startswith("PAPERGALAXY_"):
        return os.environ.get(name, "") or default
    return _real_get_secret(name, default)


_cfg.get_secret = _test_get_secret

from papergalaxy import sources  # noqa: E402

SAMPLE = json.loads((ROOT / "data" / "sample_papers.json").read_text(encoding="utf-8"))["papers"]
CALLS: list[httpx.Request] = []


def _pick(topic_words: tuple[str, ...], q: str, offset: int, n: int = 20) -> list[dict]:
    """Sample papers matching the query words, shifted so each source returns a different slice."""
    q = q.lower()
    hits = [p for p in SAMPLE if any(w in q for w in topic_words)] or SAMPLE
    return (hits[offset:] + hits[:offset])[:n]


def _doi(p: dict) -> str:
    return "10.5555/sample." + p["title"].rsplit("sample ", 1)[-1].rstrip("]")


WORDS = ("agri", "crop", "farm", "leaf", "yield", "irrigation", "price")


def arxiv_xml(q):
    entries = []
    for p in _pick(WORDS, q, 0):
        entries.append(f"""<entry><id>http://arxiv.org/abs/2401.{abs(hash(p['title'])) % 99999:05d}v1</id>
<published>{p['year']}-03-01T00:00:00Z</published><title>{p['title']}</title><summary>{p['abstract']}</summary>
{''.join(f'<author><name>{a}</name></author>' for a in p['authors'])}
<link title="pdf" href="http://arxiv.org/pdf/2401.00001v1"/><arxiv:primary_category term="cs.LG"/></entry>""")
    return ('<feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">'
            + "".join(entries) + "</feed>")


def openalex_json(q, cursor):
    if cursor != "*":
        return {"results": [], "meta": {"next_cursor": None}}
    res = []
    for p in _pick(WORDS, q, 10):
        words = p["abstract"].split()
        inv: dict[str, list[int]] = {}
        for i, w in enumerate(words):
            inv.setdefault(w, []).append(i)
        res.append({"id": "https://openalex.org/W1", "doi": "https://doi.org/" + _doi(p), "title": p["title"],
                    "publication_year": p["year"], "cited_by_count": p["citations"] + 5,
                    "authorships": [{"author": {"display_name": a}} for a in p["authors"]],
                    "abstract_inverted_index": inv, "open_access": {"is_oa": True},
                    "primary_location": {"landing_page_url": "https://example.org/" + _doi(p),
                                         "source": {"display_name": p["venue"]}},
                    "best_oa_location": {"pdf_url": ""}, "keywords": [{"display_name": "agriculture"}]})
    return {"results": res, "meta": {"next_cursor": "next"}}


def handler(request: httpx.Request) -> httpx.Response:
    CALLS.append(request)
    host, path, params = request.url.host, request.url.path, request.url.params
    if host == "export.arxiv.org":
        return httpx.Response(200, text=arxiv_xml(params.get("search_query", "")))
    if host == "api.openalex.org":
        return httpx.Response(200, json=openalex_json(params.get("search", ""), params.get("cursor", "*")))
    if host == "api.semanticscholar.org":
        data = [{"title": p["title"], "abstract": p["abstract"], "year": p["year"],
                 "authors": [{"name": a} for a in p["authors"]], "citationCount": p["citations"], "venue": p["venue"],
                 "externalIds": {"DOI": _doi(p)}, "url": "https://www.semanticscholar.org/paper/x",
                 "openAccessPdf": None, "tldr": {"text": "Short summary."}}
                for p in _pick(WORDS, params.get("query", ""), 20)]
        return httpx.Response(200, json={"total": len(data), "data": data})
    if host == "eutils.ncbi.nlm.nih.gov":
        picks = _pick(WORDS, params.get("term", ""), 30, 10)
        if path.endswith("esearch.fcgi"):
            return httpx.Response(200, json={"esearchresult": {"idlist": [str(1000 + i) for i in range(len(picks))]}})
        arts = "".join(f"""<PubmedArticle><MedlineCitation><PMID>{1000 + i}</PMID><Article><Journal><Title>{p['venue']}</Title>
<JournalIssue><PubDate><Year>{p['year']}</Year></PubDate></JournalIssue></Journal><ArticleTitle>{p['title']}</ArticleTitle>
<Abstract><AbstractText Label="BACKGROUND">{p['abstract']}</AbstractText></Abstract><AuthorList>
{''.join(f'<Author><LastName>{a.split()[-1]}</LastName><ForeName>{a.split()[0]}</ForeName></Author>' for a in p['authors'])}
</AuthorList></Article></MedlineCitation><PubmedData><ArticleIdList><ArticleId IdType="doi">{_doi(p)}</ArticleId>
</ArticleIdList></PubmedData></PubmedArticle>""" for i, p in enumerate(picks))
        return httpx.Response(200, text=f"<PubmedArticleSet>{arts}</PubmedArticleSet>")
    if host == "www.ebi.ac.uk":
        res = [{"id": str(2000 + i), "source": "MED", "title": p["title"], "abstractText": p["abstract"],
                "authorString": ", ".join(p["authors"]) + ".", "pubYear": str(p["year"]), "doi": "",
                "journalInfo": {"journal": {"title": p["venue"]}}, "citedByCount": p["citations"], "isOpenAccess": "Y"}
               for i, p in enumerate(_pick(WORDS, params.get("query", ""), 40))]
        return httpx.Response(200, json={"resultList": {"result": res}})
    if host == "api.crossref.org":
        items = [{"DOI": _doi(p), "title": [p["title"]], "abstract": f"<jats:p>{p['abstract']}</jats:p>",
                  "author": [{"given": a.split()[0], "family": a.split()[-1]} for a in p["authors"]],
                  "published": {"date-parts": [[p["year"], 1]]}, "container-title": [p["venue"]],
                  "is-referenced-by-count": p["citations"], "URL": "https://doi.org/" + _doi(p)}
                 for p in _pick(WORDS, params.get("query.bibliographic", ""), 50)]
        return httpx.Response(200, json={"message": {"items": items}})
    if host == "doaj.org":
        q = unquote(path.rsplit("/", 1)[-1])
        res = [{"id": f"d{i}", "bibjson": {"title": p["title"], "abstract": p["abstract"], "year": str(p["year"]),
                                           "author": [{"name": a} for a in p["authors"]],
                                           "journal": {"title": p["venue"]}, "identifier": [{"type": "doi", "id": _doi(p)}],
                                           "link": [{"type": "fulltext", "url": "https://doaj.example/" + str(i)}]}}
               for i, p in enumerate(_pick(WORDS, q, 60))]
        return httpx.Response(200, json={"results": res})
    if host == "api.core.ac.uk":
        if request.headers.get("authorization") != "Bearer core-test":
            return httpx.Response(401, json={"message": "bad key"})
        res = [{"id": 9000 + i, "title": p["title"], "abstract": p["abstract"], "authors": [{"name": a} for a in p["authors"]],
                "yearPublished": p["year"], "doi": "", "downloadUrl": "https://core.ac.uk/download/1.pdf",
                "links": [{"type": "display", "url": f"https://core.ac.uk/works/{9000 + i}"}]}
               for i, p in enumerate(_pick(WORDS, params.get("q", ""), 70))]
        return httpx.Response(200, json={"results": res})
    return httpx.Response(404, json={"error": "not faked"})


_TRANSPORT = httpx.MockTransport(handler)
sources.set_transport(_TRANSPORT)


@pytest.fixture(autouse=True)
def _fresh():
    sources.set_transport(_TRANSPORT)
    yield


@pytest.fixture
def scripted_ai(monkeypatch):
    """Turn the AI chain on, with Pollinations replaced by `replies`: functions
    (system, user) -> str|None tried in order; None means 'not me'."""
    from papergalaxy import llm

    monkeypatch.setenv("PAPERGALAXY_AI_OFFLINE", "0")
    replies: list = []
    seen: list[tuple[str, str]] = []

    def fake(system, user, max_tokens, transport=None):
        seen.append((system, user))
        for fn in replies:
            out = fn(system, user)
            if out is not None:
                return out
        raise llm.ServiceError("busy", 429)

    monkeypatch.setitem(llm.PROVIDERS, "pollinations", fake)
    return replies, seen


class FakeModel:
    """Stands in for fastembed: hashed bag of word stems, 384 numbers."""

    def __init__(self, name):
        self.name = name
        self.calls = 0

    def embed(self, texts, batch_size=32):
        import re

        import numpy as np

        self.calls += 1
        for t in texts:
            v = np.zeros(384, dtype=np.float32)
            for w in re.findall(r"[a-z]{3,}", t.lower()):
                v[hash(w[:5]) % 384] += 1
            yield v


@pytest.fixture
def fake_model(monkeypatch):
    from papergalaxy import embed

    made = []

    def factory(name):
        m = FakeModel(name)
        made.append(m)
        return m

    embed.set_factory(factory)
    yield made
    embed.set_factory(None)
