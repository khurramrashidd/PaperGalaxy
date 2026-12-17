"""PaperGalaxy - see the shape of any research field. By Ibtidaa Tech.

Entry point for Streamlit:  streamlit run app.py
MCP server (Claude Desktop, VS Code ...):  python mcp_server.py
"""

from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent

st.set_page_config(
    page_title="PaperGalaxy · Ibtidaa Tech",
    page_icon=str(ROOT / "assets" / "logo.png"),
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": "PaperGalaxy by Ibtidaa Tech, From Beginning to Impact. https://ibtidaatech.com",
        "Report a bug": "mailto:ibtidaatech@gmail.com",
    },
)

from papergalaxy import branding, ui  # noqa: E402  (after set_page_config)

if branding.LOGO_PNG.exists():
    st.logo(str(branding.LOGO_PNG), link="https://ibtidaatech.com", size="large")

ui.keep_widget_state()
ui.inject_css()
t = ui.t
P = ui.PAGES
pages = {
    t("sec_map"): [
        st.Page(P["explore"], title=t("nav_explore"), icon=":material/travel_explore:", url_path="explore", default=True),
        st.Page(P["themes"], title=t("nav_themes"), icon=":material/hub:", url_path="themes"),
        st.Page(P["trends"], title=t("nav_trends"), icon=":material/trending_up:", url_path="trends"),
        st.Page(P["authors"], title=t("nav_authors"), icon=":material/groups:", url_path="authors"),
        st.Page(P["compare"], title=t("nav_compare"), icon=":material/compare_arrows:", url_path="compare"),
    ],
    t("sec_write"): [
        st.Page(P["ask"], title=t("nav_ask"), icon=":material/forum:", url_path="ask"),
        st.Page(P["review"], title=t("nav_review"), icon=":material/edit_document:", url_path="review"),
        st.Page(P["gaps"], title=t("nav_gaps"), icon=":material/lightbulb:", url_path="gaps"),
        st.Page(P["library"], title=t("nav_library"), icon=":material/bookmarks:", url_path="library"),
    ],
    t("sec_more"): [
        st.Page(P["report"], title=t("nav_report"), icon=":material/picture_as_pdf:", url_path="report"),
        st.Page(P["mcp"], title=t("nav_mcp"), icon=":material/extension:", url_path="mcp"),
        st.Page(P["about"], title=t("nav_about"), icon=":material/info:", url_path="about"),
    ],
}
nav = st.navigation(pages, position="sidebar")

ui.sidebar()
ui.header()
nav.run()
ui.footer()
