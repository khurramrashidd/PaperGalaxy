"""Paper sources. Every one is free; each paper keeps a link back to where it
came from. Results are cached for 6 hours for every visitor, and each source
is paced to its published rate limit.

- arXiv API (Atom XML): one request every 3 seconds
- OpenAlex (free key, needed since Feb 2026; keyless calls get a tiny test budget)
- Semantic Scholar Graph API (key optional; shared keyless pool is often busy)
- PubMed (NCBI E-utilities: esearch + efetch; 3 requests/second, key optional)
- Europe PMC REST
- Crossref REST (only papers that have an abstract)
- DOAJ (open-access journals; 2 requests/second)
- CORE v3 (free key)"""

from __future__ import annotations

import re
import threading
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from urllib.parse import quote

import httpx

from . import config
from .net import client
from .paper import Paper, merge

SOURCES = {
    "arxiv": {"label": "arXiv", "site": "https://arxiv.org", "key": "", "gap": 3.1, "fields": "CS, physics, maths, bio"},
    "openalex": {"label": "OpenAlex", "site": "https://openalex.org", "key": "OPENALEX_API_KEY", "gap": 0.2,
                 "fields": "all fields"},
    "s2": {"label": "Semantic Scholar", "site": "https://www.semanticscholar.org", "key": "SEMANTIC_SCHOLAR_API_KEY",
           "gap": 1.1, "fields": "all fields"},
    "pubmed": {"label": "PubMed", "site": "https://pubmed.ncbi.nlm.nih.gov", "key": "NCBI_API_KEY", "gap": 0.35,
               "fields": "medicine, life sciences"},
    "europepmc": {"label": "Europe PMC", "site": "https://europepmc.org", "key": "", "gap": 0.2,
                  "fields": "medicine, life sciences"},
    "crossref": {"label": "Crossref", "site": "https://www.crossref.org", "key": "", "gap": 0.2, "fields": "all publishers"},
    "doaj": {"label": "DOAJ", "site": "https://doaj.org", "key": "", "gap": 0.55, "fields": "open-access journals"},
    "core": {"label": "CORE", "site": "https://core.ac.uk", "key": "CORE_API_KEY", "gap": 1.0,
             "fields": "open-access repositories"},
}
DEFAULT = ("arxiv", "openalex", "crossref", "europepmc")
NEEDS_KEY = {"core"}  # skipped without a key
# Off until an agreement allows company use. Semantic Scholar: part of its data is CC BY-NC. CORE: products need a licence.
# Set the variable to 1 only after you have that permission in writing.
NEEDS_LICENCE = {"s2": "SEMANTIC_SCHOLAR_LICENSED", "core": "CORE_LICENSED"}
TTL = 6 * 3600
ATOM = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}

_transport: httpx.BaseTransport | None = None
_cache: dict[tuple, tuple[float, list[Paper]]] = {}
_lock = threading.Lock()
_pace: dict[str, threading.Lock] = {k: threading.Lock() for k in SOURCES}
_last: dict[str, float] = {}


class SourceError(Exception):
    pass


@dataclass
class Result:
    papers: list[Paper]
    status: dict[str, dict] = field(default_factory=dict)  # source -> {ok, count, error}


def set_transport(transport: httpx.BaseTransport | None) -> None:
    global _transport
    _transport = transport
    with _lock:
        _cache.clear()
    _last.clear()


def has_key(name: str) -> bool:
    env = SOURCES[name]["key"]
    return bool(env and config.get_secret(env))


def _wait_turn(name: str) -> None:
    """Space calls to one source across all visitors."""
    gap = SOURCES[name]["gap"]
    if name == "pubmed" and config.ncbi_key():
        gap = 0.11
    if _transport is not None:  # tests
        gap = 0
    with _pace[name]:
        wait = _last.get(name, 0) + gap - time.time()
        if wait > 0:
            time.sleep(min(wait, 6))
        _last[name] = time.time()


def _get(name: str, url: str, params: dict | None = None, headers: dict | None = None, as_json: bool = True):
    if config.net_offline():
        raise SourceError("offline")
    _wait_turn(name)
    try:
        with client(_transport, timeout=httpx.Timeout(30.0, connect=8.0)) as c:
            r = c.get(url, params=params, headers=headers or {})
    except httpx.HTTPError as exc:
        raise SourceError(str(exc)[:120] or type(exc).__name__) from exc
    if r.status_code == 429:
        raise SourceError("busy (429)")
    if r.status_code in (401, 403):
        raise SourceError(f"key refused ({r.status_code})")
    if r.status_code != 200:
        raise SourceError(f"HTTP {r.status_code}")
    if not as_json:
        return r.text
    try:
        return r.json()
    except ValueError as exc:
        raise SourceError("bad JSON") from exc


def _year(text) -> int | None:
    m = re.search(r"(1[89]\d\d|20\d\d)", str(text or ""))
    return int(m.group(1)) if m else None


def _in_years(p: Paper, years: tuple[int, int] | None) -> bool:
    return not years or p.year is None or years[0] <= p.year <= years[1]


# ------------------------------------------------------------------ each source
def arxiv(query: str, n: int, years=None) -> list[Paper]:
    words = " AND ".join(f"all:{w}" for w in re.findall(r"[\w\-]+", query)[:8]) or "all:" + query
    xml = _get("arxiv", "https://export.arxiv.org/api/query", {"search_query": words, "start": "0",
                                                                 "max_results": str(min(n, 300)), "sortBy": "relevance"},
               as_json=False)
    try:
        root = ET.fromstring(xml)
    except ET.ParseError as exc:
        raise SourceError("bad XML") from exc
    out = []
    for e in root.findall("a:entry", ATOM):
        abs_url = (e.findtext("a:id", "", ATOM) or "").strip()
        if "/abs/" not in abs_url:
            continue
        pdf = next((ln.get("href") for ln in e.findall("a:link", ATOM) if ln.get("title") == "pdf"), "")
        cat = e.find("arxiv:primary_category", ATOM)
        out.append(Paper(title=e.findtext("a:title", "", ATOM), abstract=e.findtext("a:summary", "", ATOM),
                         authors=[a.findtext("a:name", "", ATOM) for a in e.findall("a:author", ATOM)],
                         year=_year(e.findtext("a:published", "", ATOM)), venue="arXiv",
                         doi=e.findtext("arxiv:doi", "", ATOM), url=abs_url.replace("http://", "https://"),
                         pdf_url=(pdf or "").replace("http://", "https://"), source="arxiv", open_access=True,
                         keywords=[cat.get("term")] if cat is not None and cat.get("term") else []))
    return out


def _openalex_abstract(inv: dict | None) -> str:
    if not inv:
        return ""
    pos: dict[int, str] = {}
    for word, places in inv.items():
        for i in places:
            pos[i] = word
    return " ".join(pos[i] for i in sorted(pos))


def openalex(query: str, n: int, years=None) -> list[Paper]:
    flt = "has_abstract:true"
    if years:
        flt += f",publication_year:{years[0]}-{years[1]}"
    params = {"search": query, "filter": flt, "per_page": "100", "mailto": config.contact_email(),
              "select": "id,doi,title,publication_year,authorships,cited_by_count,abstract_inverted_index,"
                        "primary_location,open_access,best_oa_location,keywords"}
    if config.openalex_key():
        params["api_key"] = config.openalex_key()
    out, cursor = [], "*"
    while len(out) < n and cursor:
        data = _get("openalex", "https://api.openalex.org/works", params | {"cursor": cursor})
        for w in data.get("results", []):
            loc = w.get("primary_location") or {}
            src = (loc.get("source") or {}) if isinstance(loc, dict) else {}
            oa = w.get("best_oa_location") or {}
            out.append(Paper(title=w.get("title") or "", abstract=_openalex_abstract(w.get("abstract_inverted_index")),
                             authors=[(a.get("author") or {}).get("display_name", "") for a in w.get("authorships") or []],
                             year=w.get("publication_year"), venue=src.get("display_name") or "", doi=w.get("doi") or "",
                             url=loc.get("landing_page_url") or w.get("doi") or w.get("id") or "",
                             pdf_url=(oa or {}).get("pdf_url") or "", citations=w.get("cited_by_count"),
                             source="openalex", open_access=(w.get("open_access") or {}).get("is_oa"),
                             keywords=[k.get("display_name", "") for k in (w.get("keywords") or [])[:5]]))
        cursor = (data.get("meta") or {}).get("next_cursor")
        if not data.get("results"):
            break
    return out[:n]


def s2(query: str, n: int, years=None) -> list[Paper]:
    params = {"query": query, "limit": str(min(n, 100)),
              "fields": "title,abstract,year,authors,citationCount,venue,externalIds,url,openAccessPdf,tldr"}
    if years:
        params["year"] = f"{years[0]}-{years[1]}"
    headers = {"x-api-key": config.s2_key()} if config.s2_key() else None
    data = _get("s2", "https://api.semanticscholar.org/graph/v1/paper/search", params, headers)
    out = []
    for w in data.get("data") or []:
        ext = w.get("externalIds") or {}
        out.append(Paper(title=w.get("title") or "", abstract=w.get("abstract") or "",
                         authors=[a.get("name", "") for a in w.get("authors") or []], year=w.get("year"),
                         venue=w.get("venue") or "", doi=ext.get("DOI") or "", url=w.get("url") or "",
                         pdf_url=(w.get("openAccessPdf") or {}).get("url") or "", citations=w.get("citationCount"),
                         source="s2", tldr=((w.get("tldr") or {}).get("text") or ""),
                         open_access=bool((w.get("openAccessPdf") or {}).get("url")) or None))
    return out


def pubmed(query: str, n: int, years=None) -> list[Paper]:
    base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    extra = {"tool": "PaperGalaxy", "email": config.contact_email()}
    if config.ncbi_key():
        extra["api_key"] = config.ncbi_key()
    term = query + (f" AND {years[0]}:{years[1]}[dp]" if years else "")
    ids = _get("pubmed", base + "esearch.fcgi", {"db": "pubmed", "term": term, "retmax": str(min(n, 200)),
                                                  "retmode": "json", "sort": "relevance"} | extra)
    idlist = (ids.get("esearchresult") or {}).get("idlist") or []
    if not idlist:
        return []
    xml = _get("pubmed", base + "efetch.fcgi", {"db": "pubmed", "id": ",".join(idlist), "retmode": "xml"} | extra,
               as_json=False)
    try:
        root = ET.fromstring(xml)
    except ET.ParseError as exc:
        raise SourceError("bad XML") from exc
    out = []
    for art in root.iter("PubmedArticle"):
        mc = art.find("MedlineCitation")
        a = mc.find("Article") if mc is not None else None
        if a is None:
            continue
        pmid = mc.findtext("PMID", "")
        abstract = " ".join("".join(t.itertext()) for t in a.findall("Abstract/AbstractText"))
        authors = [" ".join(x for x in (au.findtext("ForeName", ""), au.findtext("LastName", "")) if x) or
                   au.findtext("CollectiveName", "") for au in a.findall("AuthorList/Author")]
        doi = next((i.text or "" for i in art.findall("PubmedData/ArticleIdList/ArticleId") if i.get("IdType") == "doi"), "")
        year = _year(a.findtext("Journal/JournalIssue/PubDate/Year") or a.findtext("Journal/JournalIssue/PubDate/MedlineDate"))
        out.append(Paper(title="".join(a.find("ArticleTitle").itertext()) if a.find("ArticleTitle") is not None else "",
                         abstract=abstract, authors=authors, year=year, venue=a.findtext("Journal/Title", ""), doi=doi,
                         url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/", source="pubmed"))
    return out


def europepmc(query: str, n: int, years=None) -> list[Paper]:
    q = query + (f" AND PUB_YEAR:[{years[0]} TO {years[1]}]" if years else "") + " AND HAS_ABSTRACT:y"
    data = _get("europepmc", "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
                {"query": q, "format": "json", "resultType": "core", "pageSize": str(min(n, 200))})
    out = []
    for w in (data.get("resultList") or {}).get("result") or []:
        links = ((w.get("fullTextUrlList") or {}).get("fullTextUrl") or [])
        pdf = next((x.get("url", "") for x in links if x.get("documentStyle") == "pdf" and x.get("availability") in
                    ("Open access", "Free")), "")
        src, wid = w.get("source", "MED"), w.get("id", "")
        out.append(Paper(title=w.get("title") or "", abstract=w.get("abstractText") or "",
                         authors=[x.strip() for x in (w.get("authorString") or "").rstrip(".").split(",") if x.strip()],
                         year=_year(w.get("pubYear")),
                         venue=((w.get("journalInfo") or {}).get("journal") or {}).get("title", ""),
                         doi=w.get("doi") or "", url=f"https://europepmc.org/article/{src}/{wid}",
                         pdf_url=pdf, citations=w.get("citedByCount"), source="europepmc",
                         open_access=w.get("isOpenAccess") == "Y"))
    return out


def crossref(query: str, n: int, years=None) -> list[Paper]:
    flt = "has-abstract:true"
    if years:
        flt += f",from-pub-date:{years[0]},until-pub-date:{years[1]}"
    data = _get("crossref", "https://api.crossref.org/works",
                {"query.bibliographic": query, "rows": str(min(n, 200)), "filter": flt, "mailto": config.contact_email(),
                 "select": "DOI,title,abstract,author,published,container-title,is-referenced-by-count,URL,link"})
    out = []
    for w in (data.get("message") or {}).get("items") or []:
        pub = ((w.get("published") or {}).get("date-parts") or [[None]])[0]
        pdf = next((ln.get("URL", "") for ln in w.get("link") or [] if ln.get("content-type") == "application/pdf"), "")
        out.append(Paper(title=" ".join(w.get("title") or []), abstract=w.get("abstract") or "",
                         authors=[" ".join(x for x in (a.get("given"), a.get("family")) if x) or a.get("name", "")
                                  for a in w.get("author") or []], year=pub[0] if pub else None,
                         venue=" ".join((w.get("container-title") or [])[:1]), doi=w.get("DOI") or "",
                         url=w.get("URL") or "", pdf_url=pdf, citations=w.get("is-referenced-by-count"), source="crossref"))
    return out


def doaj(query: str, n: int, years=None) -> list[Paper]:
    q = query + (f" AND bibjson.year:[{years[0]} TO {years[1]}]" if years else "")
    data = _get("doaj", f"https://doaj.org/api/search/articles/{quote(q, safe='')}",
                {"page": "1", "pageSize": str(min(n, 100))})
    out = []
    for w in data.get("results") or []:
        b = w.get("bibjson") or {}
        doi = next((i.get("id", "") for i in b.get("identifier") or [] if str(i.get("type", "")).lower() == "doi"), "")
        link = next((ln.get("url", "") for ln in b.get("link") or [] if ln.get("type") == "fulltext"), "")
        out.append(Paper(title=b.get("title") or "", abstract=b.get("abstract") or "",
                         authors=[a.get("name", "") for a in b.get("author") or []], year=_year(b.get("year")),
                         venue=(b.get("journal") or {}).get("title", ""), doi=doi, url=link or (
                             f"https://doaj.org/article/{w.get('id')}" if w.get("id") else ""),
                         source="doaj", open_access=True, keywords=list(b.get("keywords") or [])[:6]))
    return out


def core(query: str, n: int, years=None) -> list[Paper]:
    if not config.core_key():
        raise SourceError("no key")
    q = query + (f" AND yearPublished>={years[0]} AND yearPublished<={years[1]}" if years else "")
    data = _get("core", "https://api.core.ac.uk/v3/search/works", {"q": q, "limit": str(min(n, 100))},
                {"Authorization": f"Bearer {config.core_key()}"})
    out = []
    for w in data.get("results") or []:
        out.append(Paper(title=w.get("title") or "", abstract=w.get("abstract") or "",
                         authors=[a.get("name", "") for a in w.get("authors") or []], year=w.get("yearPublished"),
                         venue=w.get("publisher") or "", doi=w.get("doi") or "",
                         url=next((ln.get("url", "") for ln in w.get("links") or [] if ln.get("type") == "display"),
                                  f"https://core.ac.uk/works/{w.get('id')}"),
                         pdf_url=w.get("downloadUrl") or "", citations=w.get("citationCount"), source="core",
                         open_access=True))
    return out


FETCH = {"arxiv": arxiv, "openalex": openalex, "s2": s2, "pubmed": pubmed, "europepmc": europepmc,
         "crossref": crossref, "doaj": doaj, "core": core}


def fetch(name: str, query: str, n: int, years=None) -> list[Paper]:
    secret = config.get_secret(SOURCES[name]["key"]) if SOURCES[name]["key"] else ""
    key = (name, query.lower().strip(), n, years, hash(secret))  # a new key is a new cache entry
    now = time.time()
    with _lock:
        hit = _cache.get(key)
        if hit and now - hit[0] < TTL:
            return [Paper(**p.as_dict()) for p in hit[1]]
    papers = [p for p in FETCH[name](query, n, years) if p.title and _in_years(p, years)]
    with _lock:
        _cache[key] = (time.time(), papers)
        if len(_cache) > 200:
            _cache.pop(next(iter(_cache)))
    return [Paper(**p.as_dict()) for p in papers]


def licensed(name: str) -> bool:
    flag = NEEDS_LICENCE.get(name)
    return not flag or config.get_secret(flag).lower() in ("1", "true", "yes", "on")


def available() -> dict[str, dict]:
    """Sources that may be used, for the pickers and the status list."""
    return {k: v for k, v in SOURCES.items() if licensed(k)}


def search(query: str, sources: tuple[str, ...] = DEFAULT, n: int = 150, years: tuple[int, int] | None = None,
           need_abstract: bool = True, budget=None) -> Result:
    """Search several sources, merge duplicates, keep papers with an abstract.
    `budget(name)` may return False to skip a source (daily caps)."""
    query = " ".join(query.split())[:200]
    per = max(20, min(config.MAX_PAPERS, n))
    status: dict[str, dict] = {}
    found: list[Paper] = []
    for name in sources:
        if name not in FETCH:
            continue
        if not licensed(name):
            status[name] = {"ok": False, "count": 0, "error": "needs a licence"}
            continue
        if name in NEEDS_KEY and not has_key(name):
            status[name] = {"ok": False, "count": 0, "error": "no key"}
            continue
        if budget is not None and not budget(name):
            status[name] = {"ok": False, "count": 0, "error": "daily cap"}
            continue
        try:
            got = fetch(name, query, per, years)
            status[name] = {"ok": True, "count": len(got), "error": ""}
            found.extend(got)
        except SourceError as exc:
            status[name] = {"ok": False, "count": 0, "error": str(exc)}
        except Exception as exc:  # noqa: BLE001 - one broken source must not stop the search
            status[name] = {"ok": False, "count": 0, "error": type(exc).__name__}
    papers = merge(found)
    if need_abstract:
        papers = [p for p in papers if len(p.abstract) >= 80 or len(p.tldr) >= 40]
    # round-robin across sources so one big source does not crowd out the others
    by_src: dict[str, list[Paper]] = {}
    for p in papers:
        by_src.setdefault(p.source, []).append(p)
    mixed: list[Paper] = []
    while any(by_src.values()) and len(mixed) < n:
        for name in list(by_src):
            if by_src[name]:
                mixed.append(by_src[name].pop(0))
    return Result(mixed[:n], status)
