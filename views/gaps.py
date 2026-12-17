"""Research gaps: themes that are close in meaning but joined by few papers."""

import html

import streamlit as st

from papergalaxy import ai, ui
from papergalaxy import galaxy as gx

t = ui.t
ui.hero(t("gp_title"), t("gp_text"))
g = ui.need_galaxy()
gaps = [x for x in gx.gaps(g, 5) if x["score"] > 0]
if not gaps:
    st.info(t("gp_none"))
    st.stop()
st.caption(t("gp_how"))
ideas = st.session_state.setdefault("gap_ideas", {})
for k, x in enumerate(gaps):
    a, b = g.clusters[x["a"]], g.clusters[x["b"]]
    st.markdown(f'<div class="pg-theme" style="--c:{ui.colour(a.id)}" {ui.dir_attr()}><b>{k + 1}. '
                f'{html.escape(a.name)} ↔ {html.escape(b.name)}</b><br>'
                f'{html.escape(t("gap_line", a=a.name, b=b.name, n=len(x["bridge"]), close=round(100 * x["closeness"])))}'
                f'</div>', unsafe_allow_html=True)
    with st.expander(t("gp_examples")):
        for i in a.top[:2] + b.top[:2]:
            st.markdown(ui.paper_html(g.papers[i], None, int(g.labels[i])), unsafe_allow_html=True)
        if x["bridge"]:
            st.markdown(f"**{t('gp_bridge')}**")
            for i in x["bridge"][:3]:
                st.markdown(ui.paper_html(g.papers[i], None, int(g.labels[i])), unsafe_allow_html=True)
    key = (x["a"], x["b"])
    if st.button(t("gp_ai"), key=f"gp_ai_{k}", icon=":material/lightbulb:"):
        if ui.use("ai"):
            with st.spinner(t("ai_thinking")):
                ideas[key] = ai.gap_idea(g, x, ui.lang(), ui.allow_cloud_text)
    res = ideas.get(key)
    if key in ideas:
        if res and res.text:
            ex = [g.papers[i] for i in a.top[:3] + b.top[:3]]
            st.markdown(f'<div class="pg-answer" {ui.dir_attr()}>{html.escape(res.text)}</div>', unsafe_allow_html=True)
            st.caption(" · ".join(f"[{n}] {p.title[:70]}" for n, p in enumerate(ex, 1)))
            ui.ai_note(res.provider)
        else:
            st.info(t("ai_busy"))
st.caption(t("gp_caveat"))
