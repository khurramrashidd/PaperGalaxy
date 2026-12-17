"""Literature review writer: a draft with one section per theme, trends, gaps
and references in APA 7 or IEEE, downloadable as Word, PDF or Markdown."""

import streamlit as st

from papergalaxy import review, ui

t = ui.t
ui.hero(t("rv_title"), t("rv_text"))
g = ui.need_galaxy()
ss = st.session_state
ss.setdefault("rv_style", "apa")
c1, c2, c3 = st.columns([2, 2, 2])
c1.radio(t("rv_style"), ["apa", "ieee"], key="rv_style", horizontal=True, format_func={"apa": "APA 7", "ieee": "IEEE"}.get)
c2.toggle(t("rv_ai"), key="rv_ai", help=t("rv_ai_help"))
go = c3.button(t("rv_go"), type="primary", icon=":material/edit_document:", width="stretch")
if go:
    r = None
    if ss.get("rv_ai") and ui.use("ai"):
        with st.spinner(t("ai_thinking")):
            r = review.ai_review(g, ss["rv_style"], ui.lang(), ui.allow_cloud_text)
        if r is None:
            st.info(t("ai_busy"))
    ss["review"] = r or review.rules_review(g, ss["rv_style"])
r = ss.get("review")
if r is None:
    st.caption(t("rv_hint"))
    st.stop()
r.style = ss["rv_style"]  # switching style re-renders the citations
ui.ai_note(r.provider)
with st.container(border=True):
    st.markdown(r.markdown(level=3))
st.caption(t("rv_check"))
d1, d2, d3 = st.columns(3)
d1.download_button(t("dl_docx"), review.to_docx(r), file_name="literature_review.docx", icon=":material/description:",
                   mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document", width="stretch")
d2.download_button(t("dl_pdf"), review.to_pdf(r, ui.lang()), file_name="literature_review.pdf", mime="application/pdf",
                   icon=":material/picture_as_pdf:", width="stretch")
d3.download_button(t("dl_md"), r.markdown().encode("utf-8"), file_name="literature_review.md", mime="text/markdown",
                   icon=":material/download:", width="stretch")
