"""AI on top of the map, always with a rules answer ready: cluster names and
summaries, question answering over the papers (RAG) with checked citations,
and a gap idea. The AI only sees the papers' titles and abstracts and must
cite them as [n]; a reply that cites a paper it was not given is rejected."""

from __future__ import annotations

import re

import numpy as np

from . import galaxy as gx
from . import llm
from .langs import OUTPUT
from .paper import Paper


def _lang_line(lang: str) -> str:
    return f"Write in {OUTPUT.get(lang, OUTPUT['en'])['label']}." if lang != "en" else "Write in clear, simple English."


def cited(text: str) -> set[int]:
    return {int(x) for grp in re.findall(r"\[(\d+(?:\s*[,\-–]\s*\d+)*)\]", text) for x in re.findall(r"\d+", grp)}


def citations_ok(text: str, n: int, need: bool = True) -> bool:
    c = cited(text)
    return (bool(c) or not need) and all(1 <= x <= n for x in c)


def context(papers: list[Paper], chars: int = 900) -> str:
    return "\n\n".join(f"[{i}] {p.title} ({p.year or 'n.d.'}; {p.first_author or 'unknown'}"
                       f"{' et al.' if len(p.authors) > 1 else ''})\n{(p.abstract or p.tldr)[:chars]}"
                       for i, p in enumerate(papers, 1))


# ------------------------------------------------------------------ cluster names
def name_clusters(g: gx.Galaxy, lang: str = "en", allow_cloud=None) -> bool:
    """Ask the AI for a short name and one-sentence summary per cluster. Returns True when applied."""
    blocks = []
    for c in g.clusters:
        titles = "; ".join(g.papers[i].title[:120] for i in c.top[:5])
        blocks.append(f"Cluster {c.id + 1} ({c.size} papers). Key terms: {', '.join(c.terms)}. Example titles: {titles}")
    system = ("You name research clusters. For each cluster write exactly one line: '<number>. <name, 2-5 words> | "
              "<one sentence on what these papers study>'. Use only the terms and titles given. " + _lang_line(lang))
    k = len(g.clusters)

    def ok(r: str) -> bool:
        return len(re.findall(r"^\s*\d+\.\s*[^|\n]+\|", r, re.M)) >= k

    res = llm.complete(system, "\n".join(blocks), ok, max_tokens=120 + 60 * k, allow_cloud=allow_cloud)
    if not res or res.provider == "rules" or not res.text:
        return False
    for m in re.finditer(r"^\s*(\d+)\.\s*([^|\n]+)\|\s*(.+)$", res.text, re.M):
        i = int(m.group(1)) - 1
        if 0 <= i < k:
            g.clusters[i].name = m.group(2).strip(" *#\"'")[:60]
            g.clusters[i].summary = m.group(3).strip()[:300]
            g.clusters[i].ai = res.provider
    return True


def rule_summary(g: gx.Galaxy, c: gx.Cluster, lang: str = "en") -> str:
    from .i18n import translate

    years = list(c.years)
    span = f"{min(years)}–{max(years)}" if years else "—"
    return translate("th_rule", lang, n=c.size, pct=round(100 * c.size / len(g.papers)),
                     terms=", ".join(c.terms[:4]) or "—", span=span, recent=round(100 * c.growth))


# ------------------------------------------------------------------ ask the papers
_SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9])")


def retrieve(g: gx.Galaxy, question: str, k: int = 8) -> list[int]:
    return [i for i, _ in gx.search(g, question, top=k)]


def extractive(question: str, papers: list[Paper], max_sent: int = 4) -> str:
    """No-AI answer: the abstract sentences that share most words with the question, each cited."""
    words = gx.stems(question)
    scored = []
    for n, p in enumerate(papers, 1):
        for s in _SENT.split(p.abstract or p.tldr):
            sw = gx.stems(s)
            score = len(words & sw) / (len(words) or 1) + 0.15 / n  # earlier = more relevant
            if len(s) > 40:
                scored.append((score, n, s.strip()))
    scored.sort(key=lambda x: -x[0])
    seen, out = set(), []
    for _, n, s in scored:
        if n in seen:
            continue
        seen.add(n)
        out.append(f"{s.rstrip('.')} [{n}].")
        if len(out) == max_sent:
            break
    return " ".join(out)


def ask(g: gx.Galaxy, question: str, lang: str = "en", k: int = 8, allow_cloud=None) -> dict:
    idx = retrieve(g, question, k)
    papers = [g.papers[i] for i in idx]
    system = ("You answer research questions using ONLY the numbered papers given. Cite every claim with the paper "
              "number in square brackets, like [2] or [1, 4]. If the papers do not answer the question, say so plainly "
              "and say what they do cover. Never invent papers, numbers or results. Under 220 words. "
              + _lang_line(lang))
    user = f"PAPERS:\n{context(papers)}\n\nQUESTION: {question}"
    res = llm.complete(system, user, lambda r: citations_ok(r, len(papers)) and len(r) > 60, max_tokens=600,
                       allow_cloud=allow_cloud)
    text = res.text if res and res.provider != "rules" and res.text else extractive(question, papers)
    return {"answer": text, "provider": res.provider if res and res.provider != "rules" and res.text else "rules",
            "papers": idx, "cited": sorted(cited(text))}


# ------------------------------------------------------------------ gap idea
def gap_idea(g: gx.Galaxy, gap: dict, lang: str = "en", allow_cloud=None) -> llm.TextResult | None:
    a, b = g.clusters[gap["a"]], g.clusters[gap["b"]]
    ex = [g.papers[i] for i in a.top[:3] + b.top[:3]]
    system = ("You suggest research directions. Given two research clusters that are related but rarely combined, "
              "propose 2 concrete study ideas that join them, each in 2 sentences, citing the example papers as [n]. "
              "Do not claim the idea is new; say it looks under-studied in these papers. " + _lang_line(lang))
    user = (f"CLUSTER A: {a.name} ({', '.join(a.terms)})\nCLUSTER B: {b.name} ({', '.join(b.terms)})\n\n"
            f"EXAMPLE PAPERS:\n{context(ex, 500)}")
    return llm.complete(system, user, lambda r: citations_ok(r, len(ex)) and len(r) > 80, max_tokens=450,
                        allow_cloud=allow_cloud)


def centroid_order(g: gx.Galaxy, c: gx.Cluster) -> list[int]:
    idx = np.where(g.labels == c.id)[0]
    centre = g.vectors[idx].mean(axis=0)
    return [int(i) for i in idx[np.argsort(-(g.vectors[idx] @ centre))]]
