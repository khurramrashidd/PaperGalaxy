"""One paper from any source, merging of duplicates, and citation formats
(APA 7, IEEE, BibTeX, RIS)."""

from __future__ import annotations

import hashlib
import re
import unicodedata
from dataclasses import asdict, dataclass, field

SOURCE_LABEL = {"arxiv": "arXiv", "openalex": "OpenAlex", "s2": "Semantic Scholar", "pubmed": "PubMed",
                "europepmc": "Europe PMC", "crossref": "Crossref", "doaj": "DOAJ", "core": "CORE", "upload": "Upload", "sample": "Sample"}


@dataclass
class Paper:
    title: str
    abstract: str = ""
    authors: list[str] = field(default_factory=list)
    year: int | None = None
    venue: str = ""
    doi: str = ""
    url: str = ""
    pdf_url: str = ""
    citations: int | None = None
    source: str = ""
    sources: list[str] = field(default_factory=list)
    open_access: bool | None = None
    tldr: str = ""
    keywords: list[str] = field(default_factory=list)
    id: str = ""

    def __post_init__(self):
        self.title = clean(self.title)
        self.abstract = clean(self.abstract)
        self.doi = norm_doi(self.doi)
        self.authors = [clean(a) for a in self.authors if clean(a)][:60]
        if self.source and self.source not in self.sources:
            self.sources = [self.source, *self.sources]
        if not self.id:
            self.id = hashlib.sha1(self.key().encode()).hexdigest()[:12]
        if not self.url and self.doi:
            self.url = f"https://doi.org/{self.doi}"

    def key(self) -> str:
        return ("doi:" + self.doi) if self.doi else "t:" + title_key(self.title)

    @property
    def text(self) -> str:
        """What gets embedded: title + abstract (or TLDR)."""
        return f"{self.title}. {self.abstract or self.tldr}".strip()

    @property
    def first_author(self) -> str:
        return self.authors[0] if self.authors else ""

    def as_dict(self) -> dict:
        return asdict(self)


def clean(text) -> str:
    text = re.sub(r"<[^>]+>", " ", str(text or ""))
    text = re.sub(r"\s+", " ", text).strip()
    return text.removeprefix("Abstract ").removeprefix("ABSTRACT ").strip() if len(text) > 40 else text


def norm_doi(doi: str) -> str:
    doi = (doi or "").strip().lower()
    doi = re.sub(r"^(?:https?://)?(?:dx\.)?doi\.org/", "", doi).removeprefix("doi:").strip()
    return doi if doi.startswith("10.") else ""


def title_key(title: str) -> str:
    t = unicodedata.normalize("NFKD", title.lower())
    return re.sub(r"[^a-z0-9]+", "", t)[:120]


def merge(papers: list[Paper]) -> list[Paper]:
    """Join the same paper found in several sources (by DOI, else by title):
    keep the longest abstract, the highest citation count, every source."""
    by_key: dict[str, Paper] = {}
    by_title: dict[str, str] = {}
    for p in papers:
        if not p.title or len(p.title) < 6:
            continue
        tk = title_key(p.title)
        k = p.key() if p.key() in by_key else by_title.get(tk, p.key())
        cur = by_key.get(k)
        if cur is None:
            by_key[k] = p
            by_title.setdefault(tk, k)
            continue
        if len(p.abstract) > len(cur.abstract):
            cur.abstract = p.abstract
        cur.doi = cur.doi or p.doi
        cur.year = cur.year or p.year
        cur.venue = cur.venue or p.venue
        cur.pdf_url = cur.pdf_url or p.pdf_url
        cur.tldr = cur.tldr or p.tldr
        cur.authors = cur.authors or p.authors
        if p.citations is not None and (cur.citations is None or p.citations > cur.citations):
            cur.citations = p.citations
        cur.open_access = cur.open_access or p.open_access
        cur.sources = list(dict.fromkeys(cur.sources + p.sources))
        cur.keywords = list(dict.fromkeys(cur.keywords + p.keywords))[:12]
    return list(by_key.values())


# ------------------------------------------------------------------ citations
def _split_name(name: str) -> tuple[str, str]:
    name = name.strip()
    if "," in name:
        last, first = [x.strip() for x in name.split(",", 1)]
    else:
        bits = name.split()
        last, first = (bits[-1], " ".join(bits[:-1])) if len(bits) > 1 else (name, "")
    return last, first


def _initials(first: str) -> str:
    return " ".join(f"{p[0]}." for p in re.split(r"[\s\-]+", first) if p and p[0].isalpha())


def apa(p: Paper) -> str:
    names = [_split_name(a) for a in p.authors]
    fmt = [f"{last}, {_initials(first)}".strip(", ") for last, first in names]
    if len(fmt) > 20:
        who = ", ".join(fmt[:19]) + ", ... " + fmt[-1]
    elif len(fmt) > 1:
        who = ", ".join(fmt[:-1]) + ", & " + fmt[-1]
    else:
        who = fmt[0] if fmt else ""
    year = f"({p.year})" if p.year else "(n.d.)"
    title = p.title.rstrip(".")
    venue = f" {p.venue}." if p.venue else ""
    link = f" https://doi.org/{p.doi}" if p.doi else (f" {p.url}" if p.url else "")
    return f"{who} {year}. {title}.{venue}{link}".strip()


def ieee(p: Paper, n: int | None = None) -> str:
    names = [_split_name(a) for a in p.authors]
    fmt = [f"{_initials(first)} {last}".strip() for last, first in names]
    if len(fmt) > 6:
        who = fmt[0] + " et al."
    elif len(fmt) == 2:
        who = f"{fmt[0]} and {fmt[1]}"
    elif len(fmt) > 2:
        who = ", ".join(fmt[:-1]) + ", and " + fmt[-1]
    else:
        who = fmt[0] if fmt else ""
    bits = [f'{who}, "{p.title.rstrip(".")},"' if who else f'"{p.title.rstrip(".")},"']
    if p.venue:
        bits.append(f"{p.venue},")
    bits.append(f"{p.year}." if p.year else "n.d.")
    if p.doi:
        bits.append(f"doi: {p.doi}.")
    elif p.url:
        bits.append(f"[Online]. Available: {p.url}")
    return (f"[{n}] " if n else "") + " ".join(bits)


def cite_key(p: Paper, used: set[str] | None = None) -> str:
    last = _split_name(p.first_author)[0] if p.authors else "anon"
    last = re.sub(r"[^A-Za-z]", "", unicodedata.normalize("NFKD", last)) or "anon"
    word = next((w for w in re.findall(r"[A-Za-z]{4,}", p.title) if w.lower() not in {"with", "from", "towards", "using"}),
                "paper")
    key = f"{last.lower()}{p.year or ''}{word.lower()}"
    if used is not None:
        base, i = key, 2
        while key in used:
            key, i = f"{base}{chr(95 + i)}", i + 1
        used.add(key)
    return key


def _bib_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}").replace("&", "\\&").replace("%", "\\%")


def bibtex(papers: list[Paper]) -> str:
    used: set[str] = set()
    out = []
    for p in papers:
        kind = "misc" if (p.source == "arxiv" and not p.venue) else "article"
        fields = [("title", "{" + _bib_escape(p.title) + "}"), ("author", " and ".join(_bib_escape(a) for a in p.authors))]
        if p.year:
            fields.append(("year", str(p.year)))
        if p.venue:
            fields.append(("journal" if kind == "article" else "howpublished", _bib_escape(p.venue)))
        if p.doi:
            fields.append(("doi", p.doi))
        if p.url:
            fields.append(("url", p.url))
        if p.abstract:
            fields.append(("abstract", _bib_escape(p.abstract[:3000])))
        body = ",\n".join(f"  {k} = {{{v}}}" for k, v in fields if v)
        out.append(f"@{kind}{{{cite_key(p, used)},\n{body}\n}}")
    return "\n\n".join(out) + "\n"


def ris(papers: list[Paper]) -> str:
    out = []
    for p in papers:
        lines = ["TY  - JOUR", f"TI  - {p.title}"] + [f"AU  - {a}" for a in p.authors]
        if p.year:
            lines.append(f"PY  - {p.year}")
        if p.venue:
            lines.append(f"JO  - {p.venue}")
        if p.doi:
            lines.append(f"DO  - {p.doi}")
        if p.url:
            lines.append(f"UR  - {p.url}")
        if p.abstract:
            lines.append(f"AB  - {p.abstract[:3000]}")
        lines.append("ER  - ")
        out.append("\n".join(lines))
    return "\n\n".join(out) + "\n"
