"""About: what PaperGalaxy is, how the map is made, the SDGs it serves, credits and Ibtidaa Tech."""

import html

import streamlit as st

from papergalaxy import APP_VERSION, ATTRIBUTION, AUTHOR, COMPANY, PREVIOUS_REPO_URL, REPO_URL, branding, ui

t = ui.t
lab = ui.lang()
ui.hero(t("ab_title"), t("ab_text"))
st.markdown(f"### {t('ab_how')}")
st.graphviz_chart("""
digraph G {
  rankdir=LR; bgcolor="transparent";
  node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=11, color="#E3E8F0", fillcolor="#FFFFFF"];
  edge [color="#5B6B7A"];
  src [label="8 free sources\\nor your own files", fillcolor="#EAF0F8"];
  merge [label="Merge duplicates\\n(DOI, title)"];
  emb [label="MiniLM embeddings\\n384 numbers per paper\\n(TF-IDF fallback)"];
  map [label="UMAP 3D / 2D\\n+ K-means themes"];
  name [label="Theme names\\nc-TF-IDF + AI"];
  out [label="Map, search, trends,\\nask, review, gaps,\\nauthors, compare", fillcolor="#0F4784", fontcolor="white"];
  src -> merge -> emb -> map -> name -> out;
}
""", width="stretch")
ui.tips_block([t("ab_how1"), t("ab_how2"), t("ab_how3"), t("ab_how4")])
st.markdown(f"### {t('ab_honest')}")
ui.tips_block([t("ab_honest1"), t("ab_honest2"), t("ab_honest3")])
st.markdown(f"### {t('ab_sdg')}")
st.markdown(branding.sdg_badges(branding.SDGS, lab), unsafe_allow_html=True)
cols = st.columns(2)
for i, goal in enumerate(branding.SDGS):
    info = branding.SDG[goal]
    with cols[i % 2]:
        st.markdown(branding.card(f"{info['label']} · {info[lab]}", t(f"sdg{goal}"), info["color"]), unsafe_allow_html=True)
st.markdown(f"### {t('ab_company')}")
c1, c2 = st.columns([1, 3], vertical_alignment="center")
with c1:
    if branding.IBTIDAA_LOGO.exists():
        st.image(str(branding.IBTIDAA_LOGO), width="stretch")
with c2:
    st.write(t("ab_company_text"))
    links = " · ".join(f'<a href="{html.escape(u)}" target="_blank">{n}</a>' for n, u in (
        ("ibtidaatech.com", COMPANY["website"]), ("LinkedIn", COMPANY["linkedin"]), ("YouTube", COMPANY["youtube"]),
        ("Instagram", COMPANY["instagram"]), ("WhatsApp", COMPANY["whatsapp"])))
    st.markdown(links, unsafe_allow_html=True)
    st.caption(f"Built by {AUTHOR['name']} · {AUTHOR['github']}")
st.markdown(f"### {t('ab_credits')}")
st.caption(ATTRIBUTION)
st.caption(f"PaperGalaxy v{APP_VERSION} · [{t('ab_source')}]({REPO_URL}) · [{t('ab_previous')}]({PREVIOUS_REPO_URL}) · "
           "all-MiniLM-L6-v2 (Apache 2.0) · Noto fonts (SIL Open Font License)")
