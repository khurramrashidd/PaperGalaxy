# PaperGalaxy

**See the shape of any research field.** Type a topic and PaperGalaxy gathers papers from free scholarly sources,
reads each abstract for its meaning and draws the field as a rotatable 3D galaxy: papers about similar ideas sit
together, and every colour is a theme. Then ask the papers questions, write a literature review, spot research gaps,
see who works on what and compare two fields.

A product of [Ibtidaa Tech](https://ibtidaatech.com) · *From Beginning to Impact* · English, Hindi and Urdu

**Live app:** https://papergalaxy.streamlit.app

> PaperGalaxy is the upgraded version of
> [nlp-semantic-research-engine](https://github.com/khurramrashidd/nlp-semantic-research-engine), a Colab notebook
> that fetched 400 arXiv abstracts on one fixed topic, embedded them with MiniLM, reduced them with UMAP and grouped
> them with K-means.

---

## What changed from the notebook

| Notebook | PaperGalaxy 1.0 |
|---|---|
| Colab only, one hard-coded topic ("quantum machine learning") | A web app: any topic, any year range, 50-400 papers, or your own PDFs / .bib / .ris / .csv |
| arXiv only | arXiv, OpenAlex, PubMed, Europe PMC, Crossref and DOAJ, with duplicates merged by DOI or title |
| sentence-transformers + PyTorch | The same all-MiniLM-L6-v2 through fastembed (ONNX, no PyTorch), cached per paper; TF-IDF + SVD fallback |
| Fixed 5 clusters | K-means with the number chosen by silhouette score (or set it), clusters ordered by size so colours are stable |
| TF-IDF labels | Class-based TF-IDF key terms plus optional AI names and one-line summaries |
| Hover-only 3D plot | 3D map to rotate, 2D map to click a paper and read it, semantic search that lights up the closest papers, similar papers |
| Nothing after the plot | Trends by year, research gaps, top authors, most cited papers, co-author network, compare two topics, Q&A with citations, literature review (APA / IEEE, Word / PDF), reading list (BibTeX / RIS / CSV), PDF report, share card, MCP server |

## Features

**Map**
- **Explore**: search up to eight sources at once (each paced to its rate limit and cached for 6 hours), or upload
  your own papers, or open an 80-paper sample (fictional, for trying the app). The galaxy appears as a 3D map to
  rotate and a 2D map where a click opens the paper (title, authors, year, venue, sources, citations, abstract,
  links to the paper, PDF and DOI). "Find in the map" ranks papers by meaning (cosine similarity plus a small word
  bonus) and highlights them. Every paper has five similar papers and a "save to reading list" button.
- **Themes**: each cluster's key terms, size, summary and its most central papers; one click asks the AI to name
  and summarise all themes from their key terms and example titles.
- **Trends**: papers per theme per year (one fixed colour and marker per theme) and the fastest growing themes.
- **Authors & citations**: top authors with papers, citations and main theme; the most cited papers; a co-author
  network.
- **Compare topics**: two searches on one map, coloured by topic, with how much they mix, shared themes and the
  closest paper pairs across the two.

**Read & write**
- **Ask the papers**: retrieval-augmented answers built only from the map's papers. Every claim cites `[n]`, the
  cited papers are shown, and an AI reply that cites a paper it was not given is rejected. Without AI, the answer
  is the abstract sentences that best match the question, each cited.
- **Literature review**: introduction, one section per theme, trends, research gaps, conclusion and references in
  APA 7 (author, year) or IEEE `[n]`; rules draft or AI draft; download as Word, PDF or Markdown.
- **Research gaps**: pairs of themes that are close in meaning but joined by few papers, with examples, the papers
  that already bridge them and AI study ideas.
- **Reading list**: saved papers as BibTeX, RIS, CSV and formatted APA / IEEE references.

**More**: a PDF report (map picture, themes, trends, gaps, most cited), a 1080×1350 share card, WhatsApp text, and
an MCP server.

## How the map is made

1. **Fetch**: each source returns papers with abstracts; the same paper from two sources is merged (longest
   abstract, highest citation count, every source kept).
2. **Embed**: title + abstract become 384 numbers with `sentence-transformers/all-MiniLM-L6-v2` (fastembed, ONNX
   runtime, about 90 MB, downloaded once). Vectors are cached per paper, so a repeat or overlapping search is
   instant. If the model cannot load, a TF-IDF + truncated SVD space is built from the papers and the app says so.
3. **Lay out**: UMAP (cosine, 15 neighbours) gives 3D and 2D positions; PCA is used for tiny sets.
4. **Group**: K-means on the vectors, with the number of themes (3-8) chosen by silhouette score.
5. **Name**: class-based TF-IDF finds words frequent in one theme and rare in the others; the AI can turn them into
   short names.
6. **Gaps**: for each pair of themes, closeness of their centres × how few papers sit between them.

## UN Sustainable Development Goals

- **SDG 4 · Quality Education**: a free way for any student to understand a research field and start a literature
  review with correct references.
- **SDG 9 · Industry, Innovation and Infrastructure**: shows where a field is growing and where gaps may be, which
  speeds up research and innovation.
- **SDG 17 · Partnerships for the Goals**: built on open-science infrastructure (arXiv, OpenAlex, Europe PMC, DOAJ,
  Crossref) and shares its own tools openly, including an MCP server for other AI apps.
- **SDG 10 · Reduced Inequalities**: works in Hindi and Urdu, on a phone and with no paid tools, so researchers
  outside big institutions get the same view of the literature.

## The MCP server

```
python mcp_server.py            # stdio
python mcp_server.py --http     # Streamable HTTP on http://127.0.0.1:8000/mcp
```

Tools: `search_papers`, `map_topic`, `find_in_topic`, `ask_papers`, `literature_review`, `find_gaps`,
`compare_topics`, `export_citations`, `read_reference_file`. Resources: `papergalaxy://sources`,
`papergalaxy://method`. Prompts: `map_field`, `start_review`. Maps are cached per topic, so follow-up tools reuse
them.

Claude Desktop (`claude_desktop_config.json`):

```json
{"mcpServers": {"papergalaxy": {"command": "python", "args": ["C:/path/to/PaperGalaxy/mcp_server.py"]}}}
```

VS Code: `.vscode/mcp.json` is included. The **MCP tools** page in the app runs every tool in the browser.

## Free services

| Service | Used for | Key |
|---|---|---|
| [arXiv API](https://info.arxiv.org/help/api/index.html) | Preprints (one call every 3 s) | No |
| [OpenAlex](https://openalex.org) | 250M+ works, citations, open-access links | **Free key, required since Feb 2026** |
| [PubMed E-utilities](https://www.ncbi.nlm.nih.gov/books/NBK25501/) | Medicine and life sciences | Optional |
| [Europe PMC](https://europepmc.org/RestfulWebService) | Medicine and life sciences, citations | No |
| [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/) | Publisher records with abstracts | No |
| [DOAJ](https://doaj.org/api/docs) | Open-access journals | No |
| all-MiniLM-L6-v2 via fastembed | Meaning vectors | No |
| Pollinations → Cloudflare Workers AI → Groq → Gemini | Theme names, answers, reviews, gap ideas | First one needs none |

Every paper shows its source and links back. Thank you to arXiv for use of its open access interoperability.

## Project structure

```
PaperGalaxy/
├── app.py                  Streamlit entry (navigation, sidebar, header, footer)
├── mcp_server.py           MCP server launcher
├── views/                  12 pages: explore, themes, trends, authors, compare, ask, review, gaps, library,
│                           report, mcp, about
├── papergalaxy/
│   ├── sources.py          8 sources, pacing, shared 6-hour cache, merging, round-robin mix
│   ├── paper.py            Paper record, merging, APA / IEEE / BibTeX / RIS
│   ├── uploads.py          PDF, BibTeX, RIS, CSV readers
│   ├── embed.py            MiniLM (fastembed) with per-paper cache; TF-IDF + SVD fallback
│   ├── galaxy.py           UMAP / PCA, K-means, c-TF-IDF names, search, trends, gaps, authors, compare
│   ├── ai.py · llm.py      Theme names, RAG answers with citation checks, gap ideas; free AI chain
│   ├── review.py           Literature review (rules / AI), Word and PDF export
│   ├── viz.py              Plotly 3D / 2D maps, trends, co-author network
│   ├── report.py · card.py PDF report and share card (HarfBuzz shaping for Hindi and Urdu)
│   ├── i18n.py · langs.py  English, Hindi, Urdu
│   ├── ui.py               Shared Streamlit pieces
│   ├── branding.py         Ibtidaa Tech look and SDG colours
│   └── mcp_server.py · mcp_bridge.py
├── data/sample_papers.json 80 fictional papers for the demo and tests
├── scripts/make_sample.py  makes the sample file
├── assets/                 logo, Ibtidaa Tech card, Noto fonts (SIL OFL)
├── tests/                  offline tests (fake sources, fake model, scripted AI)
└── .streamlit/             theme, secrets example
```

## Run locally (Windows CMD)

```
cd PaperGalaxy
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
python -m pytest -q
streamlit run app.py
```

The first map downloads the MiniLM model (about 90 MB) and compiles UMAP, so it takes longer; later maps are fast.

## Deploy on Streamlit Community Cloud

1. Push this folder to a new GitHub repository named `PaperGalaxy`.
2. On https://share.streamlit.io choose **Create app → Deploy a public app from GitHub**, pick the repository,
   branch `main`, file `app.py`, Python 3.12, and the URL `papergalaxy`.
3. Add at least `OPENALEX_API_KEY` under **App settings → Secrets** (see `.streamlit/secrets.toml.example`).

## Optional keys

- **OpenAlex** (strongly recommended): create a free account at https://openalex.org and copy the key from
  https://openalex.org/settings/api into `OPENALEX_API_KEY`.
- **Semantic Scholar** and **CORE** are switched off. Part of Semantic Scholar's data is CC BY-NC, and CORE asks for a licence when its
  data is used in a product. The code is ready: after you have their permission in writing, set `SEMANTIC_SCHOLAR_LICENSED = "1"` or
  `CORE_LICENSED = "1"` together with `SEMANTIC_SCHOLAR_API_KEY` or `CORE_API_KEY`.
- **NCBI**: https://account.ncbi.nlm.nih.gov/settings/ → API Key Management → `NCBI_API_KEY`.

## Settings

All optional, as environment variables or secrets: `CONTACT_EMAIL`, `PAPERGALAXY_EMBED_MODEL`,
`PAPERGALAXY_MAX_PAPERS` (400), `PAPERGALAXY_SEARCHES_PER_HOUR` (30), `PAPERGALAXY_AI_PER_HOUR` (40),
`PAPERGALAXY_UPLOADS_PER_HOUR` (60), `PAPERGALAXY_MAX_UPLOADS` (30), `PAPERGALAXY_MAX_FILE_MB` (15),
`PAPERGALAXY_OPENALEX_PER_DAY` (300), `PAPERGALAXY_CLOUD_TEXT_PER_DAY` (800), `PAPERGALAXY_EMBED_OFFLINE=1`,
`PAPERGALAXY_AI_OFFLINE=1`, `PAPERGALAXY_NET_OFFLINE=1`.

## Honest limits

PaperGalaxy reads titles and abstracts, not full papers. Counts, trends and gaps describe the papers found, not the
whole literature. Reviews and answers are drafts: read the cited papers and check every reference before you use
them.

## Credits

Paper data: arXiv, OpenAlex, NCBI PubMed, Europe PMC, Crossref, DOAJ. Model:
all-MiniLM-L6-v2 (Apache 2.0) via fastembed. UMAP (McInnes et al.), scikit-learn, Plotly, networkx. Fonts: Noto
Sans, Noto Sans Devanagari, Noto Naskh Arabic (SIL Open Font License).

Built by [Khurram Rashid](https://github.com/khurramrashidd) · [Ibtidaa Tech](https://ibtidaatech.com) ·
[LinkedIn](https://www.linkedin.com/company/ibtidaatech/) · [YouTube](https://www.youtube.com/@IbtidaaTech)

## Licence

© 2026 Ibtidaa Tech. All rights reserved. The code is here to read. To use, copy or change it, ask ibtidaatech@gmail.com
first. Parts made by others keep their own licences. See [LICENSE](LICENSE).
