"""PDF report of a map (themes, trends, gaps, most cited papers, a picture of
the map) and the share card."""

from __future__ import annotations

from datetime import date

from . import APP_NAME, APP_URL, APP_VERSION, COMPANY
from . import ai as ai_mod
from . import galaxy as gx
from .card import PALETTE, Doc, family, has_arabic, make_png, rgb, scatter
from .i18n import translate
from .paper import SOURCE_LABEL, apa


def card_data(g: gx.Galaxy, lang: str) -> dict:
    T = lambda key_, **kw: translate(key_, lang, **kw)  # noqa: E731
    srcs = sorted({SOURCE_LABEL.get(s, s) for p in g.papers for s in p.sources})
    return {"query": g.query, "xy": g.xy, "labels": [int(x) for x in g.labels],
            "clusters": [(c.name, c.size) for c in g.clusters],
            "labels_ui": {"papers": T("card_papers", n=len(g.papers), k=len(g.clusters), sources=", ".join(srcs[:4])),
                          "themes": T("card_themes"), "footer": T("card_footer")}}


def share_card(g: gx.Galaxy, lang: str) -> bytes:
    return make_png(card_data(g, lang), lang)


def share_text(g: gx.Galaxy, lang: str) -> str:
    themes = "; ".join(f"{c.name} ({c.size})" for c in g.clusters[:5])
    return translate("share_line", lang, n=len(g.papers), query=g.query, k=len(g.clusters), themes=themes) + \
        f"\n{APP_NAME}: {APP_URL}"


def pdf(g: gx.Galaxy, lang: str, gaps: list[dict] | None = None) -> bytes:
    T = lambda key_, **kw: translate(key_, lang, **kw)  # noqa: E731
    fam = family(lang)
    doc = Doc(unit="mm", fmt="A4")
    doc.set_auto_page_break(True, margin=16)
    doc.set_margins(16, 16, 16)
    doc.add_page()
    W = doc.w - 32

    def text(t, size=10, bold=False, colour=(20, 35, 31), gap=5.2):
        on = has_arabic(t)
        doc.set_font(fam, "B" if bold else "", size)
        doc.set_text_color(*colour)
        doc.rtl(on)
        doc.multi_cell(W, gap, t, align="R" if on else "L", new_x="LMARGIN", new_y="NEXT")
        doc.rtl(False)

    def heading(t):
        doc.ln(2)
        text(t, 12.5, True, (15, 71, 132), 7)

    # banner
    doc.set_fill_color(15, 71, 132)
    doc.rect(0, 0, doc.w, 30, style="F")
    doc.set_fill_color(242, 169, 59)
    doc.rect(0, 30, doc.w, 1.6, style="F")
    doc.set_text_color(255, 255, 255)
    doc.set_xy(16, 8)
    doc.set_font(fam, "B", 16)
    doc.rtl(has_arabic(g.query))
    doc.cell(W - 50, 9, g.query[:70], align="L")
    doc.rtl(False)
    doc.set_xy(16, 18)
    doc.set_font("Latin", "", 9.5)
    doc.cell(W - 50, 6, f"{len(g.papers)} papers · {len(g.clusters)} themes · {g.space.model_name} + {g.reducer}")
    doc.set_xy(16, 9)
    doc.set_font("Latin", "B", 12)
    doc.cell(W, 6, "PaperGalaxy", align="R")
    doc.set_xy(16, 16)
    doc.set_font("Latin", "", 8.5)
    doc.cell(W, 5, "by Ibtidaa Tech", align="R")
    doc.set_y(38)
    # map picture + legend
    y0 = doc.get_y()
    doc.set_draw_color(227, 232, 240)
    doc.set_fill_color(255, 255, 255)
    doc.rect(16, y0, 110, 82, style="DF")
    scatter(doc, 19, y0 + 3, 104, 76, g.xy, [int(x) for x in g.labels], r=0.9)
    yy = y0 + 2
    for c in g.clusters:
        doc.set_fill_color(*rgb(PALETTE[c.id]))
        doc.circle(x=131, y=yy + 2.2, radius=1.8, style="F")
        doc.set_xy(135, yy)
        doc.set_font("Latin", "", 8.5)
        doc.set_text_color(20, 35, 31)
        doc.multi_cell(W - 119, 4.2, f"{c.name} ({c.size})", new_x="LMARGIN", new_y="NEXT")
        yy = max(doc.get_y(), yy + 5) + 1
    doc.set_y(max(y0 + 86, yy))
    text(T("rp_map_note"), 8.5, colour=(91, 107, 122), gap=4.2)
    heading(T("rp_themes"))
    for c in g.clusters:
        text(f"{c.id + 1}. {c.name} · {c.size}", 10.5, True)
        text(c.summary or ai_mod.rule_summary(g, c, lang), 9.5)
        for i in c.top[:3]:
            p = g.papers[i]
            text(f"• {p.title} ({p.year or 'n.d.'})", 8.8, colour=(60, 70, 80), gap=4.4)
    em = [c for c in gx.emerging(g) if c.growth > 0][:3]
    if em:
        heading(T("rp_trends"))
        for c in em:
            text(T("rp_growth", name=c.name, pct=round(100 * c.growth)), 9.5)
    gaps = gx.gaps(g, 3) if gaps is None else gaps
    if gaps:
        heading(T("rp_gaps"))
        for x in gaps:
            a, b = g.clusters[x["a"]], g.clusters[x["b"]]
            text(T("gap_line", a=a.name, b=b.name, n=len(x["bridge"]), close=round(100 * x["closeness"])), 9.5)
    cited = sorted((p for p in g.papers if p.citations), key=lambda p: -p.citations)[:8]
    if cited:
        heading(T("rp_cited"))
        for p in cited:
            text(f"{p.citations} · {apa(p)}", 8.8, gap=4.4)
    doc.ln(4)
    doc.set_font("Latin", "", 8)
    doc.set_text_color(91, 107, 122)
    srcs = sorted({SOURCE_LABEL.get(s, s) for p in g.papers for s in p.sources})
    doc.multi_cell(W, 4.2, f"{APP_NAME} v{APP_VERSION} · {APP_URL} · {COMPANY['website']} · {date.today().isoformat()} · "
                   f"Sources: {', '.join(srcs)}", align="C", new_x="LMARGIN", new_y="NEXT")
    return bytes(doc.output())
