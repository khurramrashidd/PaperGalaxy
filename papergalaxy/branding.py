"""Ibtidaa Tech brand constants, SDG colours and page CSS (same look as the
other Ibtidaa Tech Streamlit apps: AgriSpectra, DocSawal, VoiceRang, InfoDost, FactDost,
MausamIQ, SolarDost, JobGarden)."""

from __future__ import annotations

import html
import re

from . import APP_NAME, APP_VERSION, ASSETS, COMPANY

LOGO_PNG = ASSETS / "logo.png"
LOGO_SVG = ASSETS / "logo.svg"
IBTIDAA_LOGO = ASSETS / "ibtidaa-logo-card.png"

BRAND = {
    "primary": "#0F4784",
    "primary_dark": "#0A3361",
    "accent": "#F2A93B",
    "cyan": "#10A6D8",
    "pink": "#E5487B",
    "green": "#3CB371",
    "bg": "#F6F8FC",
    "card": "#FFFFFF",
    "ink": "#14231F",
    "muted": "#5B6B7A",
    "border": "#E3E8F0",
}

# Official UN SDG colours.
SDG = {
    4: {"color": "#C5192D", "en": "Quality Education", "hi": "गुणवत्तापूर्ण शिक्षा", "ur": "معیاری تعلیم", "label": "SDG 4"},
    9: {"color": "#FD6925", "en": "Industry, Innovation & Infrastructure", "hi": "उद्योग, नवाचार और बुनियादी ढाँचा",
        "ur": "صنعت، جدت اور بنیادی ڈھانچہ", "label": "SDG 9"},
    17: {"color": "#19486A", "en": "Partnerships for the Goals", "hi": "लक्ष्यों के लिए साझेदारी", "ur": "اہداف کے لیے شراکت داری",
         "label": "SDG 17"},
    10: {"color": "#DD1367", "en": "Reduced Inequalities", "hi": "असमानता में कमी", "ur": "عدم مساوات میں کمی",
         "label": "SDG 10"},
}
SDGS = (4, 9, 17, 10)
SDG_URL = "https://sdgs.un.org/goals/goal{n}"


def logo_svg(size: int = 46) -> str:
    svg = re.sub(r"<!--.*?-->", "", LOGO_SVG.read_text(encoding="utf-8"), flags=re.DOTALL)
    svg = re.sub(r">\s+<", "><", svg.strip())
    return svg.replace('width="64" height="64"', f'width="{size}" height="{size}"', 1)


def css() -> str:
    b = BRAND
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+Devanagari:wght@400;600&display=swap');
.block-container {{ padding-top: 3.2rem; padding-bottom: 1rem; max-width: 1200px; }}
html, body, [class*="css"] {{ font-family: 'Inter', 'Segoe UI', 'Noto Sans Devanagari', sans-serif; }}
.pg-header {{
    display:flex; align-items:center; gap:14px; padding:14px 20px; margin-bottom:14px;
    background: linear-gradient(110deg, {b['primary']} 0%, {b['primary_dark']} 70%, #0b2f52 100%);
    border-radius:16px; color:#fff; box-shadow:0 6px 20px rgba(15,71,132,.18);
}}
.pg-header .t1 {{ font-size:1.45rem; font-weight:700; letter-spacing:.2px; line-height:1.2; }}
.pg-header .t2 {{ font-size:.88rem; opacity:.9; }}
.pg-header a.pill, .pg-header a.pill:hover {{
    margin-left:auto; background:{b['accent']}; color:#1b1300 !important; font-weight:600; font-size:.78rem;
    padding:5px 12px; border-radius:999px; white-space:nowrap; text-decoration:none !important;
}}
.pg-line {{ height:4px; border-radius:4px; margin:-8px 0 16px 0;
    background:linear-gradient(90deg,#FFFFFF,{b['cyan']} 30%,{b['accent']} 55%,{b['pink']} 75%,{b['green']}); }}
.pg-card {{ background:{b['card']}; border:1px solid {b['border']}; border-radius:14px; padding:16px 18px;
    box-shadow:0 1px 3px rgba(16,24,40,.05); height:100%; }}
.pg-card h4 {{ margin:0 0 6px 0; color:{b['primary']}; font-size:1.02rem; }}
.pg-card p {{ margin:0; color:{b['muted']}; font-size:.92rem; }}
.pg-sdg-card {{ border-left:6px solid var(--c); }}
.pg-hero {{ background: radial-gradient(1200px 300px at 0% 0%, #e8f1fb 0%, {b['bg']} 60%);
    border:1px solid {b['border']}; border-radius:18px; padding:20px 24px; margin-bottom:12px; }}
.pg-hero h1 {{ color:{b['primary']}; font-size:1.6rem; line-height:1.25; margin:0 0 8px 0; padding:0; }}
.pg-hero p {{ color:{b['ink']}; font-size:.98rem; margin:0; }}
a.pg-sdg {{ display:inline-flex; align-items:center; gap:8px; padding:6px 12px 6px 6px; margin:3px 6px 3px 0;
    border-radius:999px; background:#fff; border:1px solid {b['border']}; font-size:.86rem;
    color:{b['ink']} !important; text-decoration:none !important; }}
a.pg-sdg b {{ color:#fff; border-radius:999px; padding:2px 9px; font-size:.8rem; }}
.pg-meta {{ color:{b['muted']}; font-size:.9rem; margin:-4px 0 8px 0; }}
.pg-pill {{ display:inline-block; padding:2px 10px; margin:2px 4px 2px 0; border-radius:999px; font-size:.8rem;
    background:#EAF0F8; color:{b['primary']}; border:1px solid {b['border']}; }}
.pg-tool {{ font-family: ui-monospace, Menlo, Consolas, monospace; font-size:.84rem; }}
.pg-ok {{ color:#11845c; font-weight:600; }}
.pg-bad {{ color:#b42318; font-weight:600; }}
.pg-event {{ border-left:4px solid {b['accent']}; padding:6px 12px; margin:6px 0; background:#fff;
    border-radius:0 10px 10px 0; }}
.pg-event b {{ color:{b['primary']}; }}
.pg-rtl {{ direction:rtl; text-align:right; font-family:'Noto Naskh Arabic','Noto Nastaliq Urdu',serif;
    font-size:1.08rem; line-height:1.9; }}
.pg-stats {{ display:flex; flex-wrap:wrap; gap:10px; margin:6px 0 12px 0; }}
.pg-stats div {{ background:#fff; border:1px solid {b['border']}; border-radius:12px; padding:8px 14px; min-width:110px; }}
.pg-stats span {{ display:block; color:{b['muted']}; font-size:.78rem; }}
.pg-stats b {{ color:{b['primary']}; font-size:1.05rem; }}
.pg-step {{ background:#fff; border:1px solid {b['border']}; border-radius:12px; padding:10px 14px; margin:6px 0; }}
.pg-step b {{ color:{b['primary']}; }}
.pg-src {{ background:#fff; border:1px solid {b['border']}; border-radius:12px; padding:10px 14px; margin:6px 0; font-size:.92rem; }}
.pg-rtl, .pg-rtl p, .pg-rtl li {{ direction:rtl; text-align:right; font-family:'Noto Naskh Arabic','Noto Nastaliq Urdu',serif; }}
.pg-attr {{ color:{b['muted']}; font-size:.78rem; }}
.pg-status {{ font-size:.82rem; line-height:1.55; color:{b['ink']}; }}
.pg-status .on {{ color:#11845c; font-weight:600; }}
.pg-status .off {{ color:{b['muted']}; }}
.pg-footer {{ margin-top:28px; padding:14px 4px 4px 4px; border-top:1px solid {b['border']};
    color:{b['muted']}; font-size:.84rem; text-align:center; }}
.pg-footer a {{ color:{b['primary']}; text-decoration:none; }}
.pg-big {{ border-radius:18px; padding:18px 22px; color:#fff; box-shadow:0 6px 18px rgba(16,24,40,.12);
    background:linear-gradient(110deg,{b['primary']} 0%,{b['primary_dark']} 75%); margin:6px 0 12px 0; }}
.pg-big .num {{ font-size:2.4rem; font-weight:700; line-height:1.1; color:{b['accent']}; }}
.pg-big .line {{ font-size:1.02rem; margin-top:6px; }}
.pg-note {{ background:#FFF4E5; border:1px solid {b['accent']}; border-radius:12px; padding:9px 14px; margin:6px 0;
    font-size:.92rem; }}
.pg-alert {{ border-radius:12px; padding:10px 14px; margin:6px 0; border:1px solid var(--c); border-left:6px solid var(--c);
    background:#fff; font-size:.93rem; }}
.pg-alert b {{ color:var(--c); }}
.pg-window {{ display:inline-block; border-radius:12px; padding:8px 14px; margin:4px 8px 4px 0; background:#fff;
    border:1px solid {b['border']}; border-left:6px solid var(--c); font-size:.92rem; }}
.pg-day {{ background:#fff; border:1px solid {b['border']}; border-radius:14px; padding:12px 14px; height:100%; }}
.pg-day .d {{ color:{b['muted']}; font-size:.82rem; }}
.pg-day .v {{ font-size:1.5rem; font-weight:700; }}
.pg-chip {{ display:inline-block; padding:2px 10px; border-radius:999px; color:#fff; font-size:.8rem; font-weight:600; }}
.pg-driver {{ display:flex; align-items:center; gap:10px; margin:4px 0; font-size:.9rem; }}
.pg-driver .bar {{ height:10px; border-radius:5px; }}
.pg-tip {{ background:#fff; border:1px solid {b['border']}; border-radius:12px; padding:8px 14px; margin:5px 0; font-size:.93rem; }}
.pg-paper {{ background:#fff; border:1px solid {b['border']}; border-radius:14px; padding:12px 16px; margin:8px 0; }}
.pg-paper h4 {{ margin:0 0 4px 0; color:{b['primary']}; font-size:1.02rem; }}
.pg-paper .meta {{ color:{b['muted']}; font-size:.84rem; }}
.pg-paper .abs {{ font-size:.92rem; line-height:1.5; margin-top:6px; }}
.pg-dot {{ display:inline-block; width:11px; height:11px; border-radius:50%; background:var(--c); margin-right:6px;
    vertical-align:middle; border:2px solid #fff; box-shadow:0 0 0 1px #E3E8F0; }}
.pg-theme {{ background:#fff; border:1px solid {b['border']}; border-left:6px solid var(--c); border-radius:0 12px 12px 0;
    padding:10px 14px; margin:6px 0; }}
.pg-answer {{ background:#fff; border:1px solid {b['border']}; border-radius:12px; padding:14px 16px; line-height:1.6; }}
.pg-job {{ background:#fff; border:1px solid {b['border']}; border-radius:14px; padding:12px 16px; margin:8px 0; }}
.pg-job h4 {{ margin:0; color:{b['primary']}; font-size:1.02rem; }}
.pg-job .co {{ color:{b['ink']}; font-size:.9rem; margin:2px 0 4px 0; }}
.pg-job .meta {{ color:{b['muted']}; font-size:.82rem; }}
.pg-score {{ display:inline-block; min-width:54px; text-align:center; border-radius:10px; padding:3px 8px; color:#fff;
    font-weight:700; font-size:.92rem; background:var(--c); }}
.pg-bar {{ height:8px; border-radius:4px; background:#EEF2F7; overflow:hidden; margin:3px 0 8px 0; }}
.pg-bar span {{ display:block; height:100%; background:var(--c); border-radius:4px; }}
.pg-skill {{ display:inline-block; padding:2px 10px; margin:2px 4px 2px 0; border-radius:999px; font-size:.82rem;
    border:1px solid var(--c); color:var(--c); background:#fff; }}
.pg-check {{ display:flex; gap:10px; align-items:flex-start; padding:7px 12px; margin:4px 0; background:#fff;
    border:1px solid {b['border']}; border-left:5px solid var(--c); border-radius:0 10px 10px 0; font-size:.92rem; }}
.pg-flag {{ background:#fff; border:1px solid {b['border']}; border-left:5px solid var(--c); border-radius:0 10px 10px 0;
    padding:7px 12px; margin:4px 0; font-size:.92rem; }}
.pg-blind {{ background:#fbfcfe; border:1px dashed {b['border']}; border-radius:12px; padding:12px 14px;
    font-family: ui-monospace, Menlo, Consolas, monospace; font-size:.82rem; white-space:pre-wrap; max-height:420px;
    overflow:auto; }}
.pg-letter {{ background:#fff; border:1px solid {b['border']}; border-radius:12px; padding:16px 18px; white-space:pre-wrap;
    font-size:.95rem; line-height:1.55; }}
div[data-testid="stMetric"] {{ background:#fff; border:1px solid {b['border']}; border-radius:12px; padding:10px 14px; }}
</style>
"""


def header_html(tagline: str, by: str) -> str:
    return f"""<div class="pg-header">{logo_svg(46)}
<div><div class="t1">{html.escape(APP_NAME)}</div><div class="t2">{html.escape(tagline)}</div></div>
<a class="pill" href="{COMPANY['website']}" target="_blank">{html.escape(by)}</a></div>
<div class="pg-line"></div>"""


def footer_html(year: int, rights: str) -> str:
    c = COMPANY
    return f"""<div class="pg-footer">&copy; {year} {html.escape(rights)}<br>
<a href="{c['website']}" target="_blank">ibtidaatech.com</a> &middot;
<a href="mailto:{c['email']}">{c['email']}</a> &middot;
<a href="{c['linkedin']}" target="_blank">LinkedIn</a> &middot;
<a href="{c['youtube']}" target="_blank">YouTube</a> &middot;
<a href="{c['instagram']}" target="_blank">Instagram</a> &middot;
<a href="{c['whatsapp']}" target="_blank">WhatsApp</a> &middot;
{html.escape(APP_NAME)} v{APP_VERSION}</div>"""


def sdg_badges(goals, lang: str = "en") -> str:
    out = []
    for g in goals:
        info = SDG[g]
        out.append(f'<a class="pg-sdg" href="{SDG_URL.format(n=g)}" target="_blank">'
                   f'<b style="background:{info["color"]}">{info["label"]}</b>{html.escape(info[lang])}</a>')
    return "".join(out)


def card(title: str, body: str, color: str | None = None) -> str:
    style = f' style="--c:{color}"' if color else ""
    cls = "pg-card pg-sdg-card" if color else "pg-card"
    return f'<div class="{cls}"{style}><h4>{html.escape(title)}</h4><p>{html.escape(body)}</p></div>'


def rtl_css() -> str:
    """Extra CSS when the interface language is Urdu."""
    return """<style>
[data-testid="stMain"] [data-testid="stMarkdownContainer"], [data-testid="stMain"] label,
[data-testid="stMain"] [data-testid="stCaptionContainer"], [data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] { direction: rtl; text-align: right; }
.pg-footer, .pg-header, .pg-header * { direction: ltr; }
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * { direction: ltr; text-align: right; }
[data-testid="stMetricDelta"] div { unicode-bidi: plaintext; }
.vega-embed, .vega-embed * { direction: ltr; }
.pg-header div { text-align: left; }
</style>"""
