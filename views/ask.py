"""Ask the papers: answers built only from the papers on your map, with every
claim cited to a paper you can open."""

import html

import streamlit as st

from papergalaxy import ai, ui

t = ui.t
ui.hero(t("ak_title"), t("ak_text"))
g = ui.need_galaxy()
chat = st.session_state.setdefault("chat", [])
if not chat:
    st.caption(t("ak_examples"))
    ex = [t("ak_ex1"), t("ak_ex2"), t("ak_ex3")]
    cols = st.columns(3)
    for i, q in enumerate(ex):
        if cols[i].button(q, key=f"ak_ex_{i}", width="stretch"):
            st.session_state["ak_q_next"] = q
            st.rerun()
pending = st.session_state.pop("ak_q", None)
q = st.chat_input(t("ak_input")) or pending
if q:
    if ui.use("ai"):
        with st.spinner(t("ai_thinking")):
            res = ai.ask(g, q.strip()[:500], ui.lang(), allow_cloud=ui.allow_cloud_text)
        chat.append({"q": q, **res})
for k, turn in enumerate(reversed(chat)):
    with st.chat_message("user"):
        st.write(turn["q"])
    with st.chat_message("assistant", avatar=":material/auto_awesome:"):
        st.markdown(f'<div class="pg-answer" {ui.dir_attr()}>{html.escape(turn["answer"])}</div>', unsafe_allow_html=True)
        ui.ai_note(turn["provider"])
        ui.read_aloud(turn["answer"], key=f"ak_say_{len(chat) - k}")
        with st.expander(t("ak_sources", n=len(turn["papers"])), expanded=k == 0):
            for n, i in enumerate(turn["papers"], 1):
                st.markdown(ui.paper_html(g.papers[i], n, int(g.labels[i]),
                                          badge=t("ak_cited") if n in turn["cited"] else ""), unsafe_allow_html=True)
if chat and st.button(t("ak_clear"), icon=":material/delete_sweep:"):
    st.session_state["chat"] = []
    st.rerun()
