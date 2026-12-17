"""Literature review draft from the map: one section per cluster, trends,
gaps and a reference list, in APA 7 (author, year) or IEEE [n] style.
Exports to Word (.docx) and PDF. The rules draft only restates the papers'
own abstracts; the AI draft must cite every paper it uses."""

from __future__ import annotations

import io
import re
from dataclasses import dataclass, field

from . import APP_NAME, APP_URL, llm
from . import ai as ai_mod
from . import galaxy as gx
from .card import Doc, family, has_arabic
from .paper import SOURCE_LABEL, Paper, _split_name, apa, ieee

_SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")


@dataclass
class Review:
    title: str
    style: str  # "apa" or "ieee"
    sections: list[tuple[str, str]]  # (heading, text with [n] markers)
    refs: list[Paper]  # numbered 1..n
    provider: str = "rules"
    notes: list[str] = field(default_factory=list)

    def in_text(self, n: int) -> str:
        p = self.refs[n - 1]
        if self.style == "ieee":
            return f"[{n}]"
        last = _split_name(p.first_author)[0] if p.authors else p.title.split(":")[0][:40]
        who = last + (" et al." if len(p.authors) > 2 else (f" & {_split_name(p.authors[1])[0]}" if len(p.authors) == 2
                                                             else ""))
        return f"({who}, {p.year or 'n.d.'})"

    def render(self, text: str) -> str:
        """Replace [n] / [1, 3] markers (and <<n>> narrative markers after an author name) with the chosen style."""
        def narrative(m):
            n = int(m.group(1))
            if self.style == "ieee" or not 1 <= n <= len(self.refs):
                return f"[{n}]"
            return f"({self.refs[n - 1].year or 'n.d.'})"

        text = re.sub(r"<<(\d+)>>", narrative, text)
        if self.style == "ieee":
            return text

        def sub(m):
            nums = [int(x) for x in re.findall(r"\d+", m.group(1)) if 1 <= int(x) <= len(self.refs)]
            if not nums:
                return m.group(0)
            return "(" + "; ".join(self.in_text(n)[1:-1] for n in nums) + ")"

        return re.sub(r"\[(\d+(?:\s*,\s*\d+)*)\]", sub, text)

    def reference_list(self) -> list[str]:
        if self.style == "ieee":
            return [ieee(p, i) for i, p in enumerate(self.refs, 1)]
        return sorted(apa(p) for p in self.refs)

    def markdown(self, level: int = 1) -> str:
        h1, h2 = "#" * level, "#" * (level + 1)
        out = [f"{h1} {self.title}", ""]
        for h, t in self.sections:
            out += [f"{h2} {h}", "", self.render(t), ""]
        out += [f"{h2} References", ""] + [f"- {r}" if self.style == "apa" else r for r in self.reference_list()]
        return "\n".join(out) + "\n"


def _first_sentence(p: Paper) -> str:
    s = _SENT.split(p.abstract or p.tldr or p.title)[0].strip()
    s = re.sub(r"^(?:In this (?:paper|study|work),?\s*|Here,?\s*|This (?:paper|study|work)\s+)", "", s, flags=re.I)
    return s


def _lower_first(s: str) -> str:
    first = s.split()[0] if s.split() else ""
    if not first or any(ch.isupper() for ch in first[1:]):  # LSTM, Grad-CAM, NDVI: keep
        return s
    return s[0].lower() + s[1:]


def rules_review(g: gx.Galaxy, style: str = "apa", per_cluster: int = 4) -> Review:
    refs: list[Paper] = []
    num: dict[str, int] = {}

    def ref(i: int) -> int:
        p = g.papers[i]
        if p.id not in num:
            refs.append(p)
            num[p.id] = len(refs)
        return num[p.id]

    years = [p.year for p in g.papers if p.year]
    span = f"{min(years)} to {max(years)}" if years else "several years"
    srcs = sorted({SOURCE_LABEL.get(s, s) for p in g.papers for s in p.sources})
    sections = [("Introduction", (
        f"This review maps {len(g.papers)} papers on \"{g.query}\" published from {span}, gathered from "
        f"{', '.join(srcs)}. Grouping the papers by the meaning of their titles and abstracts gives {len(g.clusters)} "
        f"themes, described below from the largest to the smallest."))]
    for c in g.clusters:
        lines = [f"{c.summary or ai_mod.rule_summary(g, c)}"]
        for i in c.top[:per_cluster]:
            p = g.papers[i]
            n = ref(i)
            if not p.authors:
                who = "One study"
            elif len(p.authors) == 2:
                who = f"{_split_name(p.authors[0])[0]} and {_split_name(p.authors[1])[0]}"
            else:
                who = _split_name(p.first_author)[0] + (" et al." if len(p.authors) > 2 else "")
            sent = _first_sentence(p).rstrip(".")
            m = re.match(r"^we\s+(.+)$", sent, re.I)
            if m:  # "We train a CNN ..." -> "Sharma et al. (2023) train a CNN ..."
                lines.append(f"{who} <<{n}>> {m.group(1)}.")
            else:
                lines.append(f"{who} <<{n}>> report that {_lower_first(sent)}.")
        sections.append((c.name, " ".join(lines)))
    em = [c for c in gx.emerging(g) if c.growth >= 0.4][:2]
    if em:
        sections.append(("Trends", " ".join(
            f"{c.name} is growing: {round(100 * c.growth)}% of its {c.size} papers appeared in the last three years."
            for c in em)))
    gaps = [x for x in gx.gaps(g, 3) if x["score"] > 0]
    if gaps:
        txt = []
        for x in gaps[:2]:
            a, b = g.clusters[x["a"]], g.clusters[x["b"]]
            txt.append(f"{a.name} and {b.name} are related in meaning, yet only {len(x['bridge'])} of the papers "
                       f"connect them, which suggests room for work that combines the two (for example "
                       f"[{ref(a.top[0])}] and [{ref(b.top[0])}]).")
        sections.append(("Research gaps", " ".join(txt)))
    sections.append(("Conclusion", (
        f"The field of \"{g.query}\" spans {len(g.clusters)} themes in these papers. This draft was made automatically "
        f"by {APP_NAME} from titles and abstracts: read the cited papers in full before you rely on it.")))
    return Review(f"Literature review: {g.query}", style, sections, refs)


def ai_review(g: gx.Galaxy, style: str = "apa", lang: str = "en", allow_cloud=None) -> Review | None:
    base = rules_review(g, style, per_cluster=5)
    blocks = []
    for c in g.clusters:
        nums = [base.refs.index(g.papers[i]) + 1 for i in c.top[:5] if g.papers[i] in base.refs]
        blocks.append(f"THEME: {c.name} ({c.size} papers; terms: {', '.join(c.terms)}). Papers: "
                      + ", ".join(f"[{n}]" for n in nums))
    system = ("You write the body of an academic literature review from the numbered papers. Write one paragraph per "
              "theme (3-5 sentences), starting each with a line 'THEME: <theme name>'. Compare and connect the papers, "
              "citing them as [n]. Use ONLY the numbered papers; never invent results, numbers or papers. "
              + ai_mod._lang_line(lang))
    user = "\n".join(blocks) + "\n\nPAPERS:\n" + ai_mod.context(base.refs, 600)
    k = len(base.refs)
    res = llm.complete(system, user, lambda r: ai_mod.citations_ok(r, k) and r.count("THEME:") >= len(g.clusters) // 2 + 1,
                       max_tokens=1400, allow_cloud=allow_cloud)
    if not res or res.provider == "rules" or not res.text:
        return None
    parts = re.split(r"^\s*THEME:\s*", res.text, flags=re.M)
    themed = []
    for part in parts[1:]:
        head, _, body = part.partition("\n")
        if body.strip():
            themed.append((head.strip(" *#:")[:80], body.strip()))
    if not themed:
        return None
    sections = [base.sections[0]] + themed + [s for s in base.sections if s[0] in ("Trends", "Research gaps",
                                                                                     "Conclusion")]
    return Review(base.title, style, sections, base.refs, provider=res.provider)


# ------------------------------------------------------------------ exports
def to_docx(r: Review) -> bytes:
    from docx import Document
    from docx.shared import Pt

    d = Document()
    d.styles["Normal"].font.name = "Calibri"
    d.styles["Normal"].font.size = Pt(11)
    d.add_heading(r.title, 0)
    for h, t in r.sections:
        d.add_heading(h, 1)
        d.add_paragraph(r.render(t))
    d.add_heading("References", 1)
    for line in r.reference_list():
        para = d.add_paragraph(line)
        if r.style == "apa":
            para.paragraph_format.left_indent = Pt(36)
            para.paragraph_format.first_line_indent = Pt(-36)
    d.add_paragraph(f"Draft made with {APP_NAME} ({APP_URL}). Check every reference before you submit.")
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


def to_pdf(r: Review, lang: str = "en") -> bytes:
    pdf = Doc(unit="mm", fmt="A4")
    pdf.set_auto_page_break(True, margin=16)
    pdf.set_margins(18, 18, 18)
    pdf.add_page()
    fam = family(lang)
    W = pdf.w - 36

    def para(text, size=10.5, bold=False, gap=5.4):
        on = has_arabic(text)
        pdf.set_font(fam, "B" if bold else "", size)
        pdf.rtl(on)
        pdf.multi_cell(W, gap, text, align="R" if on else "L", new_x="LMARGIN", new_y="NEXT")
        pdf.rtl(False)

    pdf.set_text_color(15, 71, 132)
    para(r.title, 16, True, 8)
    pdf.set_text_color(20, 35, 31)
    for h, t in r.sections:
        pdf.ln(2)
        pdf.set_text_color(15, 71, 132)
        para(h, 12.5, True, 7)
        pdf.set_text_color(20, 35, 31)
        para(r.render(t))
    pdf.ln(2)
    pdf.set_text_color(15, 71, 132)
    para("References", 12.5, True, 7)
    pdf.set_text_color(20, 35, 31)
    for line in r.reference_list():
        para(line, 9, gap=4.6)
        pdf.ln(0.6)
    pdf.ln(3)
    pdf.set_text_color(91, 107, 122)
    para(f"Draft made with {APP_NAME} ({APP_URL}). Check every reference before you submit.", 8, gap=4)
    return bytes(pdf.output())
