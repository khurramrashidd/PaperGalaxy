"""Reading list: papers you saved, with BibTeX, RIS, CSV and formatted
citations to paste into Zotero, Mendeley, Word or LaTeX."""

import io

import pandas as pd
import streamlit as st

from papergalaxy import paper as paper_mod
from papergalaxy import ui

t = ui.t
ui.hero(t("lb_title"), t("lb_text"))
lib = ui.library()
if not lib:
    st.info(t("lb_empty"))
    st.page_link(ui.PAGES["explore"], label=t("go_explore"), icon=":material/arrow_forward:")
    st.stop()
papers = list(lib.values())
df = pd.DataFrame([{"keep": True, t("lb_c_title"): p.title, t("lb_c_year"): p.year, t("lb_c_authors"):
                    ", ".join(p.authors[:3]) + (" et al." if len(p.authors) > 3 else ""), t("lb_c_source"):
                    ui.sources_line(p), "id": p.id} for p in papers])
edited = st.data_editor(df, key="lb_editor", hide_index=True, width="stretch", disabled=[c for c in df.columns if c != "keep"],
                        column_order=["keep", t("lb_c_title"), t("lb_c_year"), t("lb_c_authors"), t("lb_c_source")],
                        column_config={"keep": st.column_config.CheckboxColumn(t("lb_keep"))})
drop = [r["id"] for r in edited.to_dict("records") if not r["keep"]]
if drop and st.button(t("lb_remove", n=len(drop)), icon=":material/delete:"):
    for pid in drop:
        lib.pop(pid, None)
    st.rerun()
st.markdown(f"#### {t('lb_export')}")
c = st.columns(4)
c[0].download_button("BibTeX", paper_mod.bibtex(papers).encode("utf-8"), file_name="papergalaxy.bib",
                     mime="application/x-bibtex", icon=":material/download:", width="stretch")
c[1].download_button("RIS", paper_mod.ris(papers).encode("utf-8"), file_name="papergalaxy.ris",
                     mime="application/x-research-info-systems", icon=":material/download:", width="stretch")
buf = io.StringIO()
pd.DataFrame([{"title": p.title, "authors": "; ".join(p.authors), "year": p.year, "venue": p.venue, "doi": p.doi,
               "url": p.url, "citations": p.citations, "abstract": p.abstract} for p in papers]).to_csv(buf, index=False)
c[2].download_button("CSV", buf.getvalue().encode("utf-8"), file_name="papergalaxy.csv", mime="text/csv",
                     icon=":material/download:", width="stretch")
style = st.radio(t("lb_style"), ["apa", "ieee"], horizontal=True, key="lib_style",
                 format_func={"apa": "APA 7", "ieee": "IEEE"}.get)
refs = sorted(paper_mod.apa(p) for p in papers) if style == "apa" else [paper_mod.ieee(p, i)
                                                                         for i, p in enumerate(papers, 1)]
c[3].download_button(t("lb_refs"), "\n\n".join(refs).encode("utf-8"), file_name="references.txt", mime="text/plain",
                     icon=":material/download:", width="stretch")
st.code("\n\n".join(refs), language=None, wrap_lines=True)
st.caption(t("lb_check"))
