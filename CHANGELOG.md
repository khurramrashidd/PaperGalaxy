# Changelog

## 1.0.0 – 2026-12-16

First release of PaperGalaxy, the upgrade of the nlp-semantic-research-engine Colab notebook.

- Streamlit app with Ibtidaa Tech branding; interface in English, Hindi and Urdu (right-to-left); new logo
- Sources: arXiv, OpenAlex (free key), PubMed, Europe PMC, Crossref and DOAJ;
  per-source pacing, shared 6-hour cache, merging by DOI or title, round-robin mix
- Uploads: PDFs (title and abstract from the first pages), BibTeX, RIS and CSV
- all-MiniLM-L6-v2 via fastembed (ONNX, no PyTorch), cached per paper; TF-IDF + SVD fallback, shown in the app
- UMAP 3D and 2D layouts (PCA for tiny sets), K-means with silhouette-chosen number of themes, size-ordered colours
- Class-based TF-IDF key terms, AI theme names and summaries
- 3D map to rotate, 2D map with click-to-read, semantic search with highlights, similar papers
- Trends by year and growing themes; research gaps with bridge papers and AI study ideas
- Authors, most cited papers and co-author network; compare two topics on one map
- Ask the papers (RAG) with checked [n] citations and an extractive fallback
- Literature review in APA 7 or IEEE, rules or AI, Word / PDF / Markdown export
- Reading list with BibTeX, RIS, CSV and formatted references
- PDF report, share card, WhatsApp text
- MCP server: 9 tools, 2 resources, 2 prompts, tried in the browser on the MCP tools page
- Per-visitor hourly limits and a daily OpenAlex cap
- 80 fictional sample papers for the demo; offline tests with fake sources, fake model and scripted AI

### Licence update, December 2026

- Semantic Scholar and CORE stay off until there is written permission for company use; Crossref joins the default sources.
