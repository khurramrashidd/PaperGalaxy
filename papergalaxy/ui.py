"""Streamlit glue: language, limits, the current galaxy, the reading list,
shared widgets, sidebar, header and footer."""

from __future__ import annotations

import html
import threading
import uuid
from datetime import datetime

import streamlit as st

from . import APP_NAME, branding, components, embed, i18n, llm, sources
from . import galaxy as gx
from .card import PALETTE
from .guard import UsageGuard
from .langs import OUTPUT
from .paper import SOURCE_LABEL, Paper

PAGES = {
    "explore": "views/explore.py",
    "themes": "views/themes.py",
    "trends": "views/trends.py",
    "ask": "views/ask.py",
    "review": "views/review.py",
    "gaps": "views/gaps.py",
    "authors": "views/authors.py",
    "compare": "views/compare.py",
    "library": "views/library.py",
    "report": "views/report.py",
    "mcp": "views/mcp.py",
    "about": "views/about.py",
}
PERSIST = ("lang", "q_topic", "q_sources", "q_n", "q_years_on", "q_years", "q_k", "find_q", "map_view", "rv_style",
           "rv_ai", "cmp_a", "cmp_b", "cmp_n", "mcp_tool", "lib_style")


# ------------------------------------------------------------------ language
def lang() -> str:
    value = st.session_state.get("lang", "en")
    return value if value in i18n.LANGUAGES else "en"


def t(key: str, **kwargs) -> str:
    return i18n.translate(key, lang(), **kwargs)


def rtl() -> bool:
    return lang() == "ur"


def dir_attr() -> str:
    return 'dir="rtl"' if rtl() else 'dir="auto"'


def keep_widget_state() -> None:
    """Keep widget values when the visitor moves between pages."""
    for key in PERSIST:
        if key in st.session_state:
            st.session_state[key] = st.session_state[key]
    for key in [k for k in list(st.session_state) if str(k).endswith("_next")]:
        st.session_state[str(key)[:-5]] = st.session_state.pop(key)


# ------------------------------------------------------------ shared objects
@st.cache_resource(show_spinner=False)
def guard() -> UsageGuard:
    return UsageGuard()


@st.cache_resource(show_spinner=False)
def warm_up() -> bool:
    """Compile UMAP's numba code in the background once per server, so the first real map is faster."""
    def run():
        try:
            import numpy as np

            gx.reduce(np.random.default_rng(0).normal(size=(30, 8)).astype("float32"), 2)
        except Exception:  # noqa: BLE001
            pass

    threading.Thread(target=run, daemon=True).start()
    return True


def visitor_id() -> str:
    if "visitor" not in st.session_state:
        st.session_state["visitor"] = uuid.uuid4().hex
    return st.session_state["visitor"]


def allow_cloud_text() -> bool:
    return guard().allow_daily("cloud_text")


def use(action: str, count: int = 1) -> bool:
    g, vid = guard(), visitor_id()
    if g.try_use(vid, action, count):
        return True
    what = {"ai": t("what_ai"), "search": t("what_search"), "upload": t("what_upload")}[action]
    st.warning(t("limit_reached", limit=g.limits[action], what=what, minutes=g.minutes_until_free(vid, action)))
    return False


def budget(name: str) -> bool:
    return name != "openalex" or guard().allow_daily("openalex")


# ------------------------------------------------------------------ galaxy + library
def galaxy() -> gx.Galaxy | None:
    return st.session_state.get("galaxy")


def set_galaxy(g: gx.Galaxy) -> None:
    st.session_state["galaxy"] = g
    for k in ("picked", "chat", "review", "gap_ideas", "find_hits"):
        st.session_state.pop(k, None)


def need_galaxy() -> gx.Galaxy:
    g = galaxy()
    if g is None:
        st.info(t("need_galaxy"), icon=":material/travel_explore:")
        st.page_link(PAGES["explore"], label=t("go_explore"), icon=":material/arrow_forward:")
        st.stop()
    return g


def library() -> dict[str, Paper]:
    return st.session_state.setdefault("library", {})


def save_paper(p: Paper) -> None:
    lib = library()
    lib[p.id] = p
    if len(lib) > 500:
        lib.pop(next(iter(lib)))


def colour(c: int) -> str:
    return PALETTE[c % len(PALETTE)]


# ------------------------------------------------------------------ display
def hero(title: str, text: str) -> None:
    st.markdown(f'<div class="pg-hero" {dir_attr()}><h1>{html.escape(title)}</h1><p>{html.escape(text)}</p></div>',
                unsafe_allow_html=True)


def note(text: str) -> None:
    st.markdown(f'<div class="pg-note" {dir_attr()}>{html.escape(text)}</div>', unsafe_allow_html=True)


def tips_block(lines: list[str]) -> None:
    st.markdown("".join(f'<div class="pg-tip" {dir_attr()}>{html.escape(x)}</div>' for x in lines), unsafe_allow_html=True)


def read_aloud(text: str, key: str) -> None:
    code = lang()
    components.read_aloud(text, OUTPUT[code]["speech"], t("read_aloud"), t("stop"), key,
                          novoice=t("no_voice", lang=OUTPUT[code]["label"]))


def sources_line(p: Paper) -> str:
    return ", ".join(SOURCE_LABEL.get(s, s) for s in p.sources)


def paper_html(p: Paper, n: int | None = None, c: int | None = None, full: bool = False, badge: str = "") -> str:
    who = ", ".join(p.authors[:4]) + (" et al." if len(p.authors) > 4 else "")
    venue = "" if p.venue in sources_line(p) else p.venue
    meta = " · ".join(html.escape(x) for x in (who, str(p.year or ""), venue, sources_line(p),
                                                 f"{p.citations} {t('cites')}" if p.citations is not None else "") if x)
    dot = f'<span class="pg-dot" style="--c:{colour(c)}"></span>' if c is not None else ""
    num = f"[{n}] " if n else ""
    body = p.abstract or p.tldr
    if not full and len(body) > 420:
        body = body[:420].rsplit(" ", 1)[0] + "…"
    links = []
    if p.url:
        links.append(f'<a href="{html.escape(p.url)}" target="_blank">{html.escape(t("open_paper"))}</a>')
    if p.pdf_url:
        links.append(f'<a href="{html.escape(p.pdf_url)}" target="_blank">PDF</a>')
    if p.doi:
        links.append(f'<a href="https://doi.org/{html.escape(p.doi)}" target="_blank">DOI</a>')
    tag = f' <span class="pg-pill" style="color:#11845c">{html.escape(badge)}</span>' if badge else ""
    return (f'<div class="pg-paper" dir="ltr" style="text-align:left"><h4>{dot}{num}{html.escape(p.title)}{tag}</h4>'
            f'<div class="meta">{meta}</div><div class="abs">{html.escape(body)}</div>'
            f'<div class="meta">{" · ".join(links)}</div></div>')


def theme_chip(g: gx.Galaxy, c: int) -> str:
    cl = g.clusters[c]
    return (f'<span class="pg-pill"><span class="pg-dot" style="--c:{colour(c)}"></span>{html.escape(cl.name)} · '
            f'{cl.size}</span>')


def attribution() -> None:
    st.markdown(f'<div class="pg-attr" {dir_attr()}>{html.escape(t("attribution"))}</div>', unsafe_allow_html=True)


def ai_note(provider: str) -> None:
    if provider and provider != "rules":
        st.caption(t("written_by", who=llm.PROVIDER_LABELS.get(provider, provider)))
    else:
        st.caption(t("rules_note"))


# ------------------------------------------------------------------ chrome
def inject_css() -> None:
    st.markdown(branding.css(), unsafe_allow_html=True)
    if rtl():
        st.markdown(branding.rtl_css(), unsafe_allow_html=True)


def header() -> None:
    st.markdown(branding.header_html(t("tagline"), t("by")), unsafe_allow_html=True)


def footer() -> None:
    st.caption(t("disclaimer"))
    st.markdown(branding.footer_html(datetime.now().year, t("rights")), unsafe_allow_html=True)


def services_html() -> str:
    on = llm.configured()
    out = []
    for name in llm.ORDER:
        state = f'<span class="on">{t("ai_on")}</span>' if on[name] else f'<span class="off">{t("ai_no_key")}</span>'
        out.append(f"{len(out) + 1}. {html.escape(llm.PROVIDER_LABELS[name])}: {state}")
    out.append(f"{len(out) + 1}. {html.escape(t('ai_rules'))}")
    return '<div class="pg-status">' + "<br>".join(out) + "</div>"


def sources_html() -> str:
    rows = []
    for name, info in sources.available().items():
        if info["key"] and name in sources.NEEDS_KEY | {"openalex"}:
            ok = sources.has_key(name)
            state = f'<span class="on">{t("ai_on")}</span>' if ok else f'<span class="off">{t("src_needs_key")}</span>'
        else:
            state = f'<span class="on">{t("ai_on")}</span>'
        rows.append(f"{html.escape(info['label'])}: {state}")
    return '<div class="pg-status">' + "<br>".join(rows) + "</div>"


def embed_html() -> str:
    loaded, err = embed.model_status()
    g = galaxy()
    on = g.space.method == embed.MINILM if g is not None else loaded
    if g is not None and not on:
        err = err or "fallback"
    if on:
        return f'<div class="pg-status"><span class="on">MiniLM</span> · {html.escape(t("emb_minilm"))}</div>'
    if err:
        return f'<div class="pg-status"><span class="off">TF-IDF</span> · {html.escape(t("emb_fallback"))}</div>'
    return f'<div class="pg-status">{html.escape(t("emb_waiting"))}</div>'


def sidebar() -> None:
    with st.sidebar:
        st.selectbox(t("ui_language"), list(i18n.LANGUAGES), key="lang", format_func=i18n.LANGUAGES.get)
        g = galaxy()
        if g is not None:
            st.markdown(f"**{t('sb_galaxy')}**")
            st.caption(g.query)
            st.caption(f"{len(g.papers)} {t('papers_word')} · {len(g.clusters)} {t('themes_word')}")
        lib = library()
        if lib:
            st.caption(f"{t('sb_library')}: {len(lib)}")
        st.markdown(f"**{t('sb_embed')}**")
        st.markdown(embed_html(), unsafe_allow_html=True)
        st.divider()
        st.markdown(f"**{t('sb_sources')}**")
        st.markdown(sources_html(), unsafe_allow_html=True)
        st.markdown(f"**{t('ai_services')}**")
        st.markdown(services_html(), unsafe_allow_html=True)
        st.divider()
        if branding.IBTIDAA_LOGO.exists():
            st.image(str(branding.IBTIDAA_LOGO), width="stretch")
        st.caption(f"{APP_NAME} · Ibtidaa Tech")
