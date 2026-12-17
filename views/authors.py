"""Authors and citations: most active authors, most cited papers and who
writes with whom."""

import pandas as pd
import streamlit as st

from papergalaxy import galaxy as gx
from papergalaxy import ui, viz

t = ui.t
ui.hero(t("au_title"), t("au_text"))
g = ui.need_galaxy()
rows, pairs = gx.authors(g, 15)
tab_a, tab_c, tab_n = st.tabs([t("au_tab_authors"), t("au_tab_cited"), t("au_tab_network")])
with tab_a:
    if not rows:
        st.info(t("au_none"))
    else:
        st.dataframe(pd.DataFrame([{t("au_c_author"): r["author"], t("au_c_papers"): r["papers"],
                                    t("au_c_cites"): r["citations"], t("au_c_theme"): f"{r['cluster'] + 1}. "
                                    f"{g.clusters[r['cluster']].name}"} for r in rows]), hide_index=True, width="stretch")
        st.caption(t("au_note"))
with tab_c:
    cited = sorted((p for p in g.papers if p.citations), key=lambda p: -p.citations)[:15]
    if not cited:
        st.info(t("au_no_cites"))
    for p in cited:
        i = g.papers.index(p)
        st.markdown(ui.paper_html(p, None, int(g.labels[i])), unsafe_allow_html=True)
with tab_n:
    if len(rows) < 2 or not pairs:
        st.info(t("au_no_pairs"))
    else:
        st.plotly_chart(viz.network_figure(rows, pairs), width="stretch", config={"displaylogo": False})
        st.caption(t("au_net_note"))
