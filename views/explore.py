"""Explore: search papers (or upload your own), build the galaxy, rotate the
3D map, click a paper in the 2D map, find papers by meaning."""

import json

import streamlit as st

from papergalaxy import DATA, config, embed, sources, ui, uploads, viz
from papergalaxy import galaxy as gx
from papergalaxy.paper import Paper, merge

t = ui.t
ui.warm_up()
ui.hero(t("ex_title"), t("ex_text"))
SRC = {k: v["label"] for k, v in sources.available().items()}
ss = st.session_state
ss.setdefault("q_sources", list(sources.DEFAULT))
ss.setdefault("q_n", 150)
ss.setdefault("q_years", (2015, 2026))
ss.setdefault("q_k", "auto")
K_OPTS = ["auto"] + [str(k) for k in range(2, gx.MAX_K + 1)]
K_LABEL = {k: (t("k_auto") if k == "auto" else k) for k in K_OPTS}


def build(query: str, papers: list[Paper], status: dict | None = None) -> None:
    k = None if ss.get("q_k", "auto") == "auto" else int(ss["q_k"])
    with st.spinner(t("ex_building", n=len(papers))):
        try:
            g = gx.build(query, papers, k=k, status=status)
        except ValueError:
            st.error(t("ex_too_few"))
            return
    ui.set_galaxy(g)
    st.rerun()


tab_search, tab_upload, tab_sample = st.tabs([t("ex_tab_search"), t("ex_tab_upload"), t("ex_tab_sample")])
with tab_search:
    with st.form("search"):
        st.text_input(t("ex_topic"), key="q_topic", placeholder=t("ex_topic_ph"), max_chars=200)
        c1, c2 = st.columns([3, 2])
        c1.multiselect(t("ex_sources"), list(SRC), key="q_sources", format_func=SRC.get, help=t("ex_sources_help"))
        c2.select_slider(t("ex_n"), [50, 100, 150, 200, 300, 400], key="q_n", help=t("ex_n_help"))
        c3, c4, c5 = st.columns([1, 2, 1])
        c3.toggle(t("ex_years_on"), key="q_years_on")
        c4.slider(t("ex_years"), 1990, 2026, key="q_years")
        c5.selectbox(t("ex_k"), K_OPTS, key="q_k", format_func=K_LABEL.get)
        go = st.form_submit_button(t("ex_go"), type="primary", icon=":material/travel_explore:")
    if not config.openalex_key():
        st.caption(t("ex_openalex_key"))
    if go:
        topic = ss.get("q_topic", "").strip()
        if len(topic) < 3:
            st.warning(t("ex_need_topic"))
        elif not ss.get("q_sources"):
            st.warning(t("ex_need_source"))
        elif ui.use("search"):
            years = tuple(ss["q_years"]) if ss.get("q_years_on") else None
            with st.spinner(t("ex_searching")):
                res = sources.search(topic, tuple(ss["q_sources"]), n=int(ss["q_n"]), years=years, budget=ui.budget)
            ss["last_status"] = res.status
            if len(res.papers) < 10:
                st.warning(t("ex_few_found", n=len(res.papers)))
                if len(res.papers) >= 3:
                    build(topic, res.papers, res.status)
            else:
                build(topic, res.papers, res.status)
with tab_upload:
    st.caption(t("ex_upload_note"))
    ups = st.file_uploader(t("ex_upload"), type=["pdf", "bib", "ris", "csv", "tsv"], accept_multiple_files=True,
                           key="ex_files")
    name = st.text_input(t("ex_upload_name"), key="ex_upload_name", max_chars=120, placeholder=t("ex_upload_name_ph"))
    if st.button(t("ex_upload_go"), type="primary", disabled=not ups, icon=":material/upload_file:"):
        files = list(ups or [])[: config.MAX_UPLOADS]
        if len(ups or []) > config.MAX_UPLOADS:
            st.warning(t("ex_too_many", n=config.MAX_UPLOADS))
        if ui.use("upload", len(files)):
            got, bad = [], []
            for up in files:
                data = up.getvalue()
                if len(data) > config.MAX_FILE_MB * 1024 * 1024:
                    bad.append(up.name)
                    continue
                try:
                    got += uploads.read(up.name, data)
                except Exception:  # noqa: BLE001 - one bad file must not stop the rest
                    bad.append(up.name)
            if bad:
                st.warning(t("ex_bad_files", files=", ".join(bad)))
            got = merge(got)[: config.MAX_PAPERS]
            if len(got) < 3:
                st.error(t("ex_too_few"))
            else:
                build(name.strip() or t("ex_my_papers"), got, {"upload": {"ok": True, "count": len(got), "error": ""}})
with tab_sample:
    st.caption(t("ex_sample_note"))
    if st.button(t("ex_sample_go"), icon=":material/auto_awesome:"):
        raw = json.loads((DATA / "sample_papers.json").read_text(encoding="utf-8"))
        build(t("ex_sample_topic"), [Paper(**p) for p in raw["papers"]], {"sample": {"ok": True, "count": 80,
                                                                                       "error": ""}})



def status_chips(status: dict) -> str:
    out = []
    for k, v in status.items():
        label = SRC.get(k, k.title())
        if v["ok"]:
            out.append(f'<span class="pg-pill">{label}: {v["count"]}</span>')
        else:
            why = t("src_err_key") if "key" in v["error"] else (t("src_err_cap") if "cap" in v["error"] else
                                                                  t("src_err_busy"))
            out.append(f'<span class="pg-pill" style="color:#b42318">{label}: {why}</span>')
    return "".join(out)


if ss.get("last_status") and ss.get("galaxy") is None:
    st.markdown(status_chips(ss["last_status"]), unsafe_allow_html=True)

g = ui.galaxy()
if g is None:
    ui.attribution()
    st.stop()

# ---------------------------------------------------------------- the galaxy
st.markdown(f"### {g.query}")
st.markdown(status_chips(g.status), unsafe_allow_html=True)
c = st.columns(4)
c[0].metric(t("m_papers"), len(g.papers))
c[1].metric(t("m_themes"), len(g.clusters))
years = [p.year for p in g.papers if p.year]
c[2].metric(t("m_years"), f"{min(years)}–{max(years)}" if years else "—")
c[3].metric(t("m_method"), "MiniLM" if g.space.method == embed.MINILM else "TF-IDF", g.reducer, delta_arrow="off",
            delta_color="off")
if g.space.method != embed.MINILM:
    ui.note(t("ex_fallback_note"))

st.text_input(t("ex_find"), key="find_q", placeholder=t("ex_find_ph"), max_chars=200)
hits = gx.search(g, ss["find_q"], top=10) if ss.get("find_q", "").strip() else []
hit_idx = [i for i, _ in hits]
view = st.radio(t("ex_view"), ["3d", "2d"], horizontal=True, key="map_view",
                format_func={"3d": t("ex_view_3d"), "2d": t("ex_view_2d")}.get)
picked = ss.get("picked")
if view == "3d":
    st.plotly_chart(viz.map_figure(g, 3, hit_idx, picked), width="stretch", config={"displaylogo": False})
    st.caption(t("ex_3d_note"))
else:
    event = st.plotly_chart(viz.map_figure(g, 2, hit_idx, picked), width="stretch", key="map2d", on_select="rerun",
                            selection_mode=("points",), config={"displaylogo": False, "scrollZoom": True})
    pts = (getattr(event, "selection", None) or {}).get("points", []) if event else []
    if pts:
        cd = pts[0].get("customdata")
        if isinstance(cd, list):
            cd = cd[0] if cd else None
        if cd is not None and int(cd) != picked:
            ss["picked"] = picked = int(cd)
    st.caption(t("ex_2d_note"))
st.markdown("".join(ui.theme_chip(g, cl.id) for cl in g.clusters), unsafe_allow_html=True)

if hits:
    st.markdown(f"#### {t('ex_hits', q=ss['find_q'])}")
    for rank, (i, _s) in enumerate(hits, 1):
        cols = st.columns([12, 2])
        cols[0].markdown(ui.paper_html(g.papers[i], rank, int(g.labels[i])), unsafe_allow_html=True)
        if cols[1].button(t("ex_open"), key=f"hit_{i}", width="stretch"):
            ss["picked"] = i
            st.rerun()

st.markdown(f"#### {t('ex_read')}")
order = sorted(range(len(g.papers)), key=lambda i: g.papers[i].title.lower())
if picked is None or picked >= len(g.papers):
    picked = g.clusters[0].top[0] if g.clusters and g.clusters[0].top else 0
if ss.get("ex_synced") != picked:  # picked on the map or in a list: move the box to it
    ss["ex_pick"] = picked
    ss["ex_synced"] = picked
titles = {i: g.papers[i].title[:120] for i in order}
choice = st.selectbox(t("ex_pick"), order, key="ex_pick", format_func=titles.get)
if choice != picked:
    ss["picked"] = ss["ex_synced"] = choice
p = g.papers[choice]
st.markdown(ui.theme_chip(g, int(g.labels[choice])), unsafe_allow_html=True)
st.markdown(ui.paper_html(p, None, int(g.labels[choice]), full=True), unsafe_allow_html=True)
b1, b2 = st.columns(2)
in_lib = p.id in ui.library()
if b1.button(t("lib_saved") if in_lib else t("lib_save"), key=f"save_{p.id}", disabled=in_lib, width="stretch",
             icon=":material/bookmark_added:" if in_lib else ":material/bookmark_add:"):
    ui.save_paper(p)
    st.rerun()
if p.url:
    b2.link_button(t("open_paper"), p.url, icon=":material/open_in_new:", width="stretch")
with st.expander(t("ex_similar"), expanded=True):
    for j, _s in gx.similar(g, choice, 5):
        cols = st.columns([12, 2])
        cols[0].markdown(ui.paper_html(g.papers[j], None, int(g.labels[j])), unsafe_allow_html=True)
        if cols[1].button(t("ex_open"), key=f"sim_{choice}_{j}", width="stretch"):
            ss["picked"] = j
            st.rerun()
ui.attribution()
