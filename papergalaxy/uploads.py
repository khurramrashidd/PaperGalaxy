"""Your own papers: PDFs (title and abstract read from the first pages),
CSV / Excel-exported lists, BibTeX (.bib) and RIS (.ris) files from Zotero,
Mendeley, Google Scholar or any reference manager."""

from __future__ import annotations

import csv
import io
import re

from .paper import Paper

HEAD_STOP = re.compile(r"^\s*(?:\d+\.?\s*|I\.?\s+)?(?:introduction|keywords?|index terms|key\s*words|background|"
                       r"1\s+introduction)\b", re.I | re.M)
ABSTRACT = re.compile(r"\b(?:abstract|a\s*b\s*s\s*t\s*r\s*a\s*c\s*t|summary)\b[\s:.\-—]*", re.I)


def pdf_paper(name: str, data: bytes) -> Paper:
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(data)
    try:
        meta = doc.get_metadata_dict() or {}
        pages = [doc[i].get_textpage().get_text_range() for i in range(min(3, len(doc)))]
    finally:
        doc.close()
    text = "\n".join(pages).replace("\r", "")
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    title = (meta.get("Title") or "").strip()
    if len(title) < 8 or title.lower().endswith((".pdf", ".docx", ".tex")) or "untitled" in title.lower():
        title = next((ln for ln in lines[:12] if 15 <= len(ln) <= 220 and not re.search(r"@|arxiv|doi|http", ln, re.I)),
                     name.rsplit(".", 1)[0])
    m = ABSTRACT.search(text)
    abstract = ""
    if m:
        rest = text[m.end():]
        stop = HEAD_STOP.search(rest)
        abstract = rest[: stop.start() if stop and stop.start() > 200 else 2500]
    if len(abstract.strip()) < 200:
        start = text.find(title) + len(title) if title in text else 0
        abstract = text[start: start + 1800]
    doi = re.search(r"\b10\.\d{4,9}/[^\s\"<>]+", text)
    year = re.search(r"\b(19[5-9]\d|20[0-4]\d)\b", meta.get("CreationDate", "") + " " + text[:3000])
    authors = [a.strip() for a in re.split(r",|;| and ", meta.get("Author") or "") if a.strip()]
    return Paper(title=title, abstract=re.sub(r"\s+", " ", abstract)[:3000], authors=authors,
                 year=int(year.group(1)) if year else None, doi=doi.group(0).rstrip(".,;)") if doi else "",
                 source="upload", venue=name)


def _first(row: dict, *names: str) -> str:
    low = {k.lower().strip(): v for k, v in row.items() if k}
    for n in names:
        if low.get(n):
            return str(low[n])
    return ""


def csv_papers(data: bytes) -> list[Paper]:
    text = data.decode("utf-8-sig", errors="replace")
    sample = text[:4000]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel
    out = []
    for row in csv.DictReader(io.StringIO(text), dialect=dialect):
        title = _first(row, "title", "document title", "article title", "name")
        if not title:
            continue
        authors = _first(row, "authors", "author", "author full names", "creators")
        out.append(Paper(title=title, abstract=_first(row, "abstract", "summary", "description"),
                         authors=[a.strip() for a in re.split(r";|\band\b|\|", authors) if a.strip()],
                         year=int(m.group(0)) if (m := re.search(r"(19|20)\d\d", _first(row, "year", "publication year",
                                                                                            "date", "pubyear"))) else None,
                         venue=_first(row, "journal", "source title", "venue", "publication title", "source"),
                         doi=_first(row, "doi"), url=_first(row, "url", "link"),
                         citations=int(c) if (c := _first(row, "cited by", "citations", "times cited")).isdigit() else None,
                         source="upload"))
    return out


def _bib_value(raw: str) -> str:
    raw = raw.strip().rstrip(",").strip()
    if raw.startswith("{") and raw.endswith("}") or raw.startswith('"') and raw.endswith('"'):
        raw = raw[1:-1]
    raw = re.sub(r"\\[a-zA-Z]+\s*", "", raw).replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", raw).strip()


def bibtex_papers(data: bytes) -> list[Paper]:
    text = data.decode("utf-8", errors="replace")
    out = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,]*),", text):
        if m.group(1).lower() in ("comment", "string", "preamble"):
            continue
        # walk to the matching closing brace
        depth, i = 1, m.end()
        while i < len(text) and depth:
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        body = text[m.end(): i - 1]
        fields: dict[str, str] = {}
        for f in re.finditer(r"(\w+)\s*=\s*", body):
            j, start = f.end(), f.end()
            if j < len(body) and body[j] == "{":
                d = 0
                while j < len(body):
                    d += {"{": 1, "}": -1}.get(body[j], 0)
                    j += 1
                    if d == 0:
                        break
            elif j < len(body) and body[j] == '"':
                j = body.find('"', j + 1) + 1 or len(body)
            else:
                j = body.find(",", j) if body.find(",", j) != -1 else len(body)
            fields.setdefault(f.group(1).lower(), _bib_value(body[start:j]))
        if not fields.get("title"):
            continue
        out.append(Paper(title=fields["title"], abstract=fields.get("abstract", ""),
                         authors=[a.strip() for a in fields.get("author", "").split(" and ") if a.strip()],
                         year=int(y.group(0)) if (y := re.search(r"\d{4}", fields.get("year", ""))) else None,
                         venue=fields.get("journal") or fields.get("booktitle") or fields.get("publisher", ""),
                         doi=fields.get("doi", ""), url=fields.get("url", ""), source="upload"))
    return out


def ris_papers(data: bytes) -> list[Paper]:
    text = data.decode("utf-8-sig", errors="replace")
    out, cur = [], {}
    for line in text.splitlines():
        m = re.match(r"^([A-Z][A-Z0-9])  - ?(.*)$", line)
        if not m:
            continue
        tag, val = m.group(1), m.group(2).strip()
        if tag == "ER":
            if cur.get("TI") or cur.get("T1"):
                out.append(Paper(title=(cur.get("TI") or cur.get("T1"))[0], abstract=" ".join(cur.get("AB", cur.get("N2", []))),
                                 authors=cur.get("AU", []) + cur.get("A1", []),
                                 year=int(y.group(0)) if (y := re.search(r"\d{4}", " ".join(cur.get("PY", cur.get("Y1", [])))))
                                 else None, venue=(cur.get("JO") or cur.get("T2") or cur.get("JF") or [""])[0],
                                 doi=(cur.get("DO") or [""])[0], url=(cur.get("UR") or [""])[0], source="upload"))
            cur = {}
        else:
            cur.setdefault(tag, []).append(val)
    return out


def read(name: str, data: bytes) -> list[Paper]:
    low = name.lower()
    if low.endswith(".pdf"):
        return [pdf_paper(name, data)]
    if low.endswith((".csv", ".tsv", ".txt")):
        return csv_papers(data)
    if low.endswith(".bib"):
        return bibtex_papers(data)
    if low.endswith(".ris"):
        return ris_papers(data)
    raise ValueError("type")
