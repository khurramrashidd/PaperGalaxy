"""Compare two topics on one map: how much they overlap, which themes they
share and which papers bridge them."""

import streamlit as st

from papergalaxy import galaxy as gx
from papergalaxy import sources, ui, viz

t = ui.t
ui.hero(t("cp_title"), t("cp_text"))
ss = st.session_state
SRC = {k: v["label"] for k, v in sources.available().items()}
ss.setdefault("cmp_n", 100)
ss.setdefault("cmp_src", list(sources.DEFAULT))
with st.form("cmp"):
    c1, c2 = st.columns(2)
    c1.text_input(t("cp_a"), key="cmp_a", placeholder="federated learning", max_chars=160)
    c2.text_input(t("cp_b"), key="cmp_b", placeholder="differential privacy", max_chars=160)
    c3, c4 = st.columns([3, 2])
    c3.multiselect(t("ex_sources"), list(SRC), key="cmp_src", format_func=SRC.get)
    c4.select_slider(t("cp_n"), [50, 100, 150, 200], key="cmp_n")
    go = st.form_submit_button(t("cp_go"), type="primary", icon=":material/compare_arrows:")
if go:
    a, b = ss.get("cmp_a", "").strip(), ss.get("cmp_b", "").strip()
    if len(a) < 3 or len(b) < 3:
        st.warning(t("cp_need"))
    elif ui.use("search", 2):
        with st.spinner(t("ex_searching")):
            ra = sources.search(a, tuple(ss["cmp_src"]), n=int(ss["cmp_n"]), budget=ui.budget)
            rb = sources.search(b, tuple(ss["cmp_src"]), n=int(ss["cmp_n"]), budget=ui.budget)
        if len(ra.papers) < 5 or len(rb.papers) < 5:
            st.error(t("cp_few", a=len(ra.papers), b=len(rb.papers)))
        else:
            with st.spinner(t("ex_building", n=len(ra.papers) + len(rb.papers))):
                ss["compare"] = gx.compare(a, ra.papers, b, rb.papers)
res = ss.get("compare")
if not res:
    st.stop()
g = res["galaxy"]
a, b = res["topics"]
c = st.columns(4)
c[0].metric(t("cp_mix", t=a), f"{round(100 * res['mix'].get(a, 0))}%")
c[1].metric(t("cp_mix", t=b), f"{round(100 * res['mix'].get(b, 0))}%")
c[2].metric(t("cp_both"), res["both"])
c[3].metric(t("cp_shared"), len(res["shared"]))
st.caption(t("cp_mix_note"))
st.plotly_chart(viz.map_figure(g, 2, by_group=True, both_label=t("cp_both")), width="stretch", config={"displaylogo": False})
st.markdown(f"#### {t('cp_themes')}")
for r in res["per_cluster"]:
    cl = g.clusters[r["cluster"]]
    tag = t("cp_tag_shared") if r["cluster"] in res["shared"] else (a if r["a"] > r["b"] else b)
    st.markdown(f'<div class="pg-theme" style="--c:{ui.colour(cl.id)}"><b>{cl.id + 1}. {cl.name}</b> · {a}: {r["a"]} · '
                f'{b}: {r["b"]} · <i>{tag}</i></div>', unsafe_allow_html=True)
if res["bridge"]:
    st.markdown(f"#### {t('cp_bridge')}")
    for i, j, s in res["bridge"][:3]:
        cols = st.columns(2)
        cols[0].markdown(ui.paper_html(g.papers[i], None, int(g.labels[i])), unsafe_allow_html=True)
        cols[1].markdown(ui.paper_html(g.papers[j], None, int(g.labels[j])), unsafe_allow_html=True)
        st.caption(t("cp_sim", s=round(s, 2)))
if st.button(t("cp_use"), icon=":material/travel_explore:"):
    ui.set_galaxy(g)
    st.switch_page(ui.PAGES["explore"])
