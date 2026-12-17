"""Themes: what each cluster is about (key terms, AI name and summary) and
its most central papers."""

import html

import streamlit as st

from papergalaxy import ai, ui

t = ui.t
ui.hero(t("th_title"), t("th_text"))
g = ui.need_galaxy()
c1, c2 = st.columns([2, 3])
if c1.button(t("th_ai"), type="primary", icon=":material/auto_awesome:", width="stretch"):
    if ui.use("ai"):
        with st.spinner(t("ai_thinking")):
            ok = ai.name_clusters(g, ui.lang(), ui.allow_cloud_text)
        if not ok:
            st.info(t("ai_busy"))
c2.caption(t("th_ai_note"))
named = [c.ai for c in g.clusters if c.ai]
if named:
    ui.ai_note(named[0])

for c in g.clusters:
    col = ui.colour(c.id)
    summary = c.summary or ai.rule_summary(g, c, ui.lang())
    st.markdown(f'<div class="pg-theme" style="--c:{col}" {ui.dir_attr()}><b>{c.id + 1}. {html.escape(c.name)}</b> · '
                f'{c.size} {html.escape(t("papers_word"))}<br>{html.escape(summary)}<br>'
                + "".join(f'<span class="pg-pill">{html.escape(w)}</span>' for w in c.terms) + "</div>",
                unsafe_allow_html=True)
    with st.expander(t("th_papers", n=min(6, c.size))):
        for i in c.top[:6]:
            st.markdown(ui.paper_html(g.papers[i], None, c.id), unsafe_allow_html=True)
        if st.button(t("th_save_all"), key=f"th_save_{c.id}"):
            for i in c.top[:6]:
                ui.save_paper(g.papers[i])
            st.success(t("lib_added", n=min(6, c.size)))
