"""Report & card: a PDF of the map with themes, trends, gaps and most cited
papers, and a card to share."""

from urllib.parse import quote

import streamlit as st

from papergalaxy import report, ui

t = ui.t
ui.hero(t("rp_title"), t("rp_text"))
g = ui.need_galaxy()
lang = ui.lang()
with st.spinner(t("loading")):
    pdf = report.pdf(g, lang)
    png = report.share_card(g, lang)
c1, c2 = st.columns(2)
c1.download_button(t("dl_pdf"), pdf, file_name="papergalaxy_report.pdf", mime="application/pdf",
                   icon=":material/picture_as_pdf:", type="primary", width="stretch")
c2.download_button(t("rp_png"), png, file_name="papergalaxy_card.png", mime="image/png", icon=":material/image:",
                   width="stretch")
st.image(png, width=380)
text = report.share_text(g, lang)
st.text_area(t("rp_share"), text, height=110, key=f"rp_share_{lang}_{g.query}")
st.link_button(t("rp_whatsapp"), "https://wa.me/?text=" + quote(text), icon=":material/share:")
