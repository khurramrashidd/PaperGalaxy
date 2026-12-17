"""Trends: papers per theme per year, and which themes are growing."""

import pandas as pd
import streamlit as st

from papergalaxy import galaxy as gx
from papergalaxy import ui, viz

t = ui.t
ui.hero(t("tr_title"), t("tr_text"))
g = ui.need_galaxy()
rows = gx.trends(g)
if not rows:
    st.info(t("tr_no_years"))
    st.stop()
st.plotly_chart(viz.trends_figure(g), width="stretch", config={"displaylogo": False})
st.caption(t("tr_note"))
st.markdown(f"#### {t('tr_growing')}")
for c in gx.emerging(g)[:5]:
    st.markdown(f'<div class="pg-theme" style="--c:{ui.colour(c.id)}" {ui.dir_attr()}><b>{c.id + 1}. {c.name}</b> · '
                f'{t("tr_recent", pct=round(100 * c.growth), n=c.size)}</div>', unsafe_allow_html=True)
with st.expander(t("tr_table")):
    df = pd.DataFrame(rows)
    df["cluster"] = df["cluster"].map(lambda c: f"{c + 1}. {g.clusters[c].name}")
    table = df.pivot_table(index="year", columns="cluster", values="count", fill_value=0).astype(int)
    st.dataframe(table, width="stretch")
    st.download_button(t("dl_csv"), table.to_csv().encode("utf-8"), file_name="papergalaxy_trends.csv", mime="text/csv",
                       icon=":material/download:")
