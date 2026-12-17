"""Shareable galaxy card (1080 x 1350 PNG) for WhatsApp and LinkedIn.

Drawn with fpdf2 + HarfBuzz shaping (Hindi and right-to-left Urdu come out
right on every computer), then turned into a PNG with pdfium."""

from __future__ import annotations

import io

from fpdf import FPDF

from . import APP_URL, COMPANY, FONTS

W, H = 1080, 1350
NAVY = (15, 71, 132)
INK = (20, 35, 31)
MUTED = (91, 107, 122)
FONT_FILES = {
    "Latin": ("NotoSans-Regular.ttf", "NotoSans-Bold.ttf"),
    "Deva": ("NotoSansDevanagari-Regular.ttf", "NotoSansDevanagari-Bold.ttf"),
    "Arab": ("NotoNaskhArabic-Regular.ttf", "NotoNaskhArabic-Bold.ttf"),
}


def rgb(hex_colour: str) -> tuple[int, int, int]:
    h = hex_colour.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


class Doc(FPDF):
    """FPDF with the three Noto families and text shaping."""

    def __init__(self, unit: str = "pt", fmt=(W, H)):
        super().__init__(unit=unit, format=fmt)
        for family, (reg, bold) in FONT_FILES.items():
            self.add_font(family, "", str(FONTS / reg))
            self.add_font(family, "B", str(FONTS / bold))
        self.set_text_shaping(True)
        self.set_fallback_fonts(["Latin", "Deva", "Arab"], exact_match=False)

    def rtl(self, on: bool) -> None:
        self.set_text_shaping(True, direction="rtl") if on else self.set_text_shaping(True)


def has_arabic(text: str) -> bool:
    """Right-to-left shaping only for text that is really in Urdu script (job titles and skills stay left-to-right)."""
    return any("\u0600" <= ch <= "\u06ff" or "\ufb50" <= ch <= "\ufeff" for ch in text or "")


def family(lang: str) -> str:
    return {"hi": "Deva", "ur": "Arab"}.get(lang, "Latin")


# Categorical slots in fixed order (validated palette): one colour per cluster, never cycled.
PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
GROUP_COLOURS = {"a": "#257de0", "b": "#f47230", "both": "#6a4ce2"}


def scatter(pdf: FPDF, x0: float, y0: float, w: float, h: float, xy, labels, r: float = 6.0, colours=None) -> None:
    """Points of the 2D map inside the box, coloured by cluster, with a thin surface ring."""
    import numpy as np

    xy = np.asarray(xy, dtype=float)
    if not len(xy):
        return
    lo, hi = xy.min(axis=0), xy.max(axis=0)
    span = np.where(hi - lo == 0, 1, hi - lo)
    pts = (xy - lo) / span
    pdf.set_line_width(max(0.4, r / 5))
    pdf.set_draw_color(255, 255, 255)
    for (u, v), lab in zip(pts, labels, strict=True):
        col = (colours or PALETTE)[int(lab) % len(colours or PALETTE)] if not isinstance(lab, str) else GROUP_COLOURS.get(
            lab, "#5B6B7A")
        pdf.set_fill_color(*rgb(col))
        pdf.circle(x=x0 + r + u * (w - 2 * r), y=y0 + r + (1 - v) * (h - 2 * r), radius=r, style="DF")


def make_pdf(c: dict, lang: str = "en") -> bytes:
    """c: query, n, k, sources, method, xy, labels, clusters [(name, size)], labels_ui {papers, themes, footer}."""
    pdf = Doc()
    pdf.set_auto_page_break(False)
    pdf.set_margins(70, 70, 70)
    pdf.add_page()
    fam = family(lang)
    L = c["labels_ui"]
    pdf.set_fill_color(246, 248, 252)
    pdf.rect(0, 0, W, H, style="F")
    pdf.set_fill_color(*NAVY)
    pdf.rect(0, 0, W, 200, style="F")
    pdf.set_fill_color(242, 169, 59)
    pdf.rect(0, 200, W, 10, style="F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_xy(70, 44)
    pdf.set_font(fam, "B", 42)
    on = has_arabic(c["query"])
    pdf.rtl(on)
    pdf.multi_cell(W - 420, 52, c["query"][:70], align="R" if on else "L", max_line_height=52, new_x="LMARGIN")
    pdf.rtl(False)
    pdf.set_xy(70, 150)
    pdf.set_font(fam, "", 24)
    line = L["papers"]
    pdf.rtl(has_arabic(line))
    pdf.cell(W - 420, 32, line, align="R" if has_arabic(line) else "L")
    pdf.rtl(False)
    pdf.set_xy(W - 330, 64)
    pdf.set_font("Latin", "B", 30)
    pdf.set_text_color(242, 169, 59)
    pdf.cell(260, 36, "PaperGalaxy", align="R")
    pdf.set_xy(W - 330, 106)
    pdf.set_font("Latin", "", 20)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(260, 30, "by Ibtidaa Tech", align="R")
    # map panel
    pdf.set_fill_color(255, 255, 255)
    pdf.set_draw_color(227, 232, 240)
    pdf.rect(70, 240, W - 140, 620, style="DF", round_corners=True, corner_radius=24)
    scatter(pdf, 100, 270, W - 200, 560, c["xy"], c["labels"], r=7.5)
    # legend: one row per cluster with size
    y = 890
    pdf.set_font(fam, "B", 24)
    pdf.set_text_color(*MUTED)
    t = L["themes"]
    pdf.set_xy(70, y)
    pdf.rtl(has_arabic(t))
    pdf.cell(W - 140, 32, t, align="R" if has_arabic(t) else "L")
    pdf.rtl(False)
    y += 44
    for i, (name, size) in enumerate(c["clusters"][:8]):
        col = rgb(PALETTE[i])
        cx = 70 + (i % 2) * ((W - 140) / 2)
        cy = y + (i // 2) * 52
        pdf.set_fill_color(*col)
        pdf.circle(x=cx + 12, y=cy + 18, radius=11, style="F")
        pdf.set_text_color(*INK)
        pdf.set_font("Latin", "", 21)
        pdf.set_xy(cx + 34, cy + 2)
        pdf.cell((W - 140) / 2 - 44, 32, f"{name[:30]} ({size})", align="L")
    pdf.set_text_color(*MUTED)
    pdf.set_xy(70, 1262)
    pdf.set_font("Latin", "", 22)
    pdf.cell(W - 140, 34, f"PaperGalaxy · {APP_URL.removeprefix('https://')}  ·  {COMPANY['website'].removeprefix('https://')}",
             align="C")
    pdf.set_xy(70, 1296)
    pdf.set_font(fam, "", 18)
    f = L["footer"]
    pdf.rtl(has_arabic(f))
    pdf.cell(W - 140, 26, f, align="C")
    pdf.rtl(False)
    return bytes(pdf.output())


def to_png(pdf_bytes: bytes, scale: float = 1.0) -> bytes:
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(pdf_bytes)
    try:
        image = doc[0].render(scale=scale).to_pil()
    finally:
        doc.close()
    buf = io.BytesIO()
    image.convert("RGB").save(buf, format="PNG")
    return buf.getvalue()


def make_png(c: dict, lang: str = "en") -> bytes:
    return to_png(make_pdf(c, lang))
