"""Core tests: sources, merging, uploads, embeddings (fallback and model),
map building, search, gaps, trends, authors, compare, AI checks, review,
citations, reports and the MCP server. All offline."""

from __future__ import annotations

import base64
import os

import numpy as np
import pytest
from conftest import CALLS, ROOT, SAMPLE

from papergalaxy import ai, embed, mcp_bridge, report, review, sources, uploads
from papergalaxy import galaxy as gx
from papergalaxy.i18n import S, translate
from papergalaxy.paper import Paper, apa, bibtex, ieee, merge, norm_doi, ris

PAPERS = [Paper(**p) for p in SAMPLE]
TRUTH = [p["keywords"][0] for p in SAMPLE]


@pytest.fixture(scope="module")
def galaxy():
    return gx.build("AI for agriculture", [Paper(**p) for p in SAMPLE])


# ------------------------------------------------------------------ sources
def test_every_source_parses_and_duplicates_merge():
    res = sources.search("AI for crop farming", tuple(sources.SOURCES), n=200)
    ok = {k for k, v in res.status.items() if v["ok"]}
    assert ok == set(sources.SOURCES) - {"core"} and res.status["core"]["error"] == "no key"
    assert len(res.papers) == len({p.key() for p in res.papers}) == 80  # 150 hits, 80 unique papers
    multi = [p for p in res.papers if len(p.sources) > 1]
    assert multi and all(p.abstract for p in res.papers)
    oa = next(p for p in res.papers if "openalex" in p.sources)
    assert oa.citations and oa.doi.startswith("10.5555/")
    pm = next(p for p in res.papers if "pubmed" in p.sources)
    assert pm.url.startswith("https://pubmed.ncbi.nlm.nih.gov/") or len(pm.sources) > 1


def test_openalex_abstract_rebuilt_from_inverted_index():
    assert sources._openalex_abstract({"world": [1], "Hello": [0], "again": [2]}) == "Hello world again"


def test_core_needs_key(monkeypatch):
    assert sources.search("crop", ("core",)).status["core"]["error"] == "no key"
    monkeypatch.setenv("CORE_API_KEY", "core-test")
    res = sources.search("crop", ("core",), n=20)
    assert res.status["core"]["ok"] and res.papers[0].pdf_url.startswith("https://core.ac.uk/")
    monkeypatch.setenv("CORE_API_KEY", "wrong")
    assert "key" in sources.search("crop", ("core",), n=20).status["core"]["error"]


def test_results_are_cached_for_everyone():
    before = len(CALLS)
    sources.search("crop yield", ("arxiv", "s2"), n=50)
    mid = len(CALLS)
    sources.search("crop yield", ("arxiv", "s2"), n=50)
    assert mid - before == 2 and len(CALLS) == mid


def test_budget_can_skip_a_source():
    res = sources.search("crop", ("openalex", "arxiv"), budget=lambda name: name != "openalex")
    assert res.status["openalex"]["error"] == "daily cap" and res.status["arxiv"]["ok"]


def test_year_filter():
    res = sources.search("crop", ("arxiv",), n=50, years=(2023, 2026))
    assert res.papers and all(p.year >= 2023 for p in res.papers)


def test_doi_normalising_and_merge_keeps_best_fields():
    assert norm_doi("https://doi.org/10.1/ABC") == "10.1/abc" and norm_doi("not a doi") == ""
    a = Paper(title="A study of crop yield prediction", abstract="short", source="arxiv")
    b = Paper(title="A Study of Crop-Yield Prediction", abstract="a much longer abstract " * 5, doi="10.1/x",
              citations=7, source="openalex")
    (m,) = merge([a, b])
    assert m.doi == "10.1/x" and m.citations == 7 and len(m.abstract) > 50 and m.sources == ["arxiv", "openalex"]


# ------------------------------------------------------------------ uploads
def test_read_bibtex_ris_csv_and_pdf():
    bib = b"""@article{a1, title={Deep learning for {Rice} disease}, author={Sharma, Asha and Khan, Imran},
    year={2023}, journal={Plant Journal}, doi={10.1/rice}, abstract={We train CNNs on rice leaves.}}
    @inproceedings{b2, title = "Soil sensors and irrigation", author = "Ravi Iyer", year = 2021, booktitle = "IoT Conf"}"""
    ps = uploads.read("refs.bib", bib)
    assert [p.title for p in ps] == ["Deep learning for Rice disease", "Soil sensors and irrigation"]
    assert ps[0].authors == ["Sharma, Asha", "Khan, Imran"] and ps[0].year == 2023 and ps[1].venue == "IoT Conf"
    r = uploads.read("refs.ris", b"TY  - JOUR\nTI  - Price forecasting\nAU  - Das, Ravi\nPY  - 2022\nAB  - We forecast.\n"
                                 b"ER  - \n")
    assert r[0].title == "Price forecasting" and r[0].year == 2022
    c = uploads.read("list.csv", b"Title,Authors,Year,Abstract,DOI\nYield maps,A. Rao; B. Sen,2020,We map yield.,10.1/y\n")
    assert c[0].authors == ["A. Rao", "B. Sen"] and c[0].doi == "10.1/y"
    from fpdf import FPDF

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    for line in ["Smart irrigation with reinforcement learning", "Asha Sharma, Ravi Iyer", "Abstract",
                 "We deploy soil moisture sensors over LoRaWAN and train a reinforcement learning agent " * 4,
                 "1 Introduction", "Water is scarce."]:
        pdf.multi_cell(0, 6, line, new_x="LMARGIN", new_y="NEXT")
    p = uploads.read("paper.pdf", bytes(pdf.output()))[0]
    assert p.title == "Smart irrigation with reinforcement learning" and "LoRaWAN" in p.abstract
    assert "Water is scarce" not in p.abstract
    with pytest.raises(ValueError):
        uploads.read("x.docx", b"")


# ------------------------------------------------------------------ map
def test_galaxy_finds_the_five_planted_themes(galaxy):
    assert len(galaxy.clusters) == 5 and galaxy.reducer == "UMAP" and galaxy.space.method == embed.LSA
    for c in galaxy.clusters:
        idx = np.where(galaxy.labels == c.id)[0]
        purity = max(sum(TRUTH[i] == t for i in idx) for t in set(TRUTH)) / len(idx)
        assert purity >= 0.9 and c.terms and c.name
    assert galaxy.xyz.shape == (80, 3) and galaxy.xy.shape == (80, 2)
    sizes = [c.size for c in galaxy.clusters]
    assert sizes == sorted(sizes, reverse=True)  # stable colour order


def test_semantic_search_and_similar(galaxy):
    top = [i for i, _ in gx.search(galaxy, "chatbot that answers farmers in Hindi", 5)]
    assert all(TRUTH[i] == "llm" for i in top)
    top = [i for i, _ in gx.search(galaxy, "saving water with soil sensors", 5)]
    assert all(TRUTH[i] == "irrigation" for i in top)
    sim = [j for j, _ in gx.similar(galaxy, 0, 5)]
    assert 0 not in sim and all(TRUTH[j] == TRUTH[0] for j in sim)


def test_trends_gaps_authors(galaxy):
    rows = gx.trends(galaxy)
    assert sum(r["count"] for r in rows) == 80
    llm_c = galaxy.labels[[i for i, t in enumerate(TRUTH) if t == "llm"][0]]
    assert gx.emerging(galaxy)[0].id == llm_c  # the LLM theme is the newest
    gaps = gx.gaps(galaxy)
    assert gaps and all(0 <= x["score"] <= 1 for x in gaps) and gaps == sorted(gaps, key=lambda x: -x["score"])
    authors, pairs = gx.authors(galaxy)
    assert authors[0]["papers"] >= authors[-1]["papers"] and all(n >= 1 for _, _, n in pairs)


def test_choose_k_and_small_inputs():
    with pytest.raises(ValueError):
        gx.build("x", PAPERS[:2])
    g = gx.build("tiny", PAPERS[:6])
    assert g.reducer == "PCA" and 1 <= len(g.clusters) <= 3
    g2 = gx.build("fixed", PAPERS, k=3)
    assert len(g2.clusters) == 3


def test_compare_two_topics():
    a = [p for p in PAPERS if p.keywords == ["disease"]] + [p for p in PAPERS if p.keywords == ["llm"]][:4]
    b = [p for p in PAPERS if p.keywords == ["llm"]]
    res = gx.compare("leaf disease", a, "farm chatbots", b)
    assert res["both"] == 4 and set(res["mix"]) == {"leaf disease", "farm chatbots"}
    assert len(res["galaxy"].papers) == 32 and res["galaxy"].group.count("both") == 4


def test_model_path_and_cache(fake_model):
    g1 = gx.build("agri", PAPERS)
    assert g1.space.method == embed.MINILM and g1.vectors.shape == (80, 384)
    calls = fake_model[0].calls
    g2 = gx.build("agri again", PAPERS[:40])  # every paper already embedded
    assert fake_model[0].calls == calls and g2.vectors.shape == (40, 384)
    assert np.allclose(np.linalg.norm(g2.vectors, axis=1), 1, atol=1e-5)
    q = g1.space.query("leaf disease")
    assert q.shape == (384,)


def test_model_failure_falls_back():
    def broken(name):
        raise OSError("download blocked")

    embed.set_factory(broken)
    try:
        g = gx.build("agri", PAPERS)
        assert g.space.method == embed.LSA and "download blocked" in embed.model_status()[1]
    finally:
        embed.set_factory(None)


# ------------------------------------------------------------------ AI
def test_citation_checks():
    assert ai.cited("as shown [1], [2, 4] and [3-5]") == {1, 2, 3, 4, 5}
    assert ai.citations_ok("good [1][2]", 3) and not ai.citations_ok("bad [9]", 3) and not ai.citations_ok("none", 3)


def test_ask_rules_and_ai(galaxy, scripted_ai):
    replies, seen = scripted_ai
    res = ai.ask(galaxy, "How accurate are smartphone models for leaf disease?")
    assert res["provider"] == "rules" and res["cited"] and all(1 <= n <= 8 for n in res["cited"])
    assert all(TRUTH[i] == "disease" for i in res["papers"][:4])
    replies.append(lambda s, u: "Models reach high accuracy [12] on phones." if "ONLY the numbered" in s else None)
    assert ai.ask(galaxy, "accuracy on phones?")["provider"] == "rules"  # [12] was never given: rejected
    replies.clear()
    replies.append(lambda s, u: "Lightweight CNNs run offline on Android phones in under 200 ms [1], and Grad-CAM shows "
                                "they look at lesions [2]." if "ONLY the numbered" in s else None)
    out = ai.ask(galaxy, "accuracy on phones?")
    assert out["provider"] == "pollinations" and out["cited"] == [1, 2]


def test_ai_cluster_names(galaxy, scripted_ai):
    replies, _ = scripted_ai
    k = len(galaxy.clusters)
    replies.append(lambda s, u: "\n".join(f"{i + 1}. Theme {i + 1} | Papers about topic {i + 1}." for i in range(k)))
    g = gx.build("agri", PAPERS)
    assert ai.name_clusters(g) and g.clusters[0].name == "Theme 1" and g.clusters[0].ai == "pollinations"


# ------------------------------------------------------------------ review + citations
def test_rules_review_apa_and_ieee(galaxy):
    r = review.rules_review(galaxy, "apa")
    md = r.markdown()
    assert md.startswith("# Literature review") and "## References" in md and "<<" not in md
    assert "[1]" not in md.split("## References")[0]  # APA uses (Author, year)
    assert len(r.refs) >= len(galaxy.clusters) * 3
    r.style = "ieee"
    md2 = r.markdown()
    assert "[1]" in md2 and md2.count("\n[") >= len(r.refs)
    assert review.to_docx(r)[:2] == b"PK" and review.to_pdf(r)[:5] == b"%PDF-"


def test_ai_review_rejects_unknown_citations(galaxy, scripted_ai):
    replies, _ = scripted_ai
    replies.append(lambda s, u: "THEME: A\nText [999]." * 6)
    assert review.ai_review(galaxy) is None
    replies.clear()
    replies.append(lambda s, u: "\n".join(f"THEME: {c.name}\nThese papers compare methods [1] and [2]."
                                          for c in galaxy.clusters))
    r = review.ai_review(galaxy, "ieee")
    assert r is not None and r.provider == "pollinations" and len(r.sections) >= len(galaxy.clusters) + 2


def test_citation_formats():
    p = Paper(title="Deep learning for rice disease", authors=["Asha Sharma", "Imran Khan", "Ravi Iyer"], year=2023,
              venue="Plant Journal", doi="10.1/rice")
    assert apa(p) == "Sharma, A., Khan, I., & Iyer, R. (2023). Deep learning for rice disease. Plant Journal. " \
                     "https://doi.org/10.1/rice"
    assert ieee(p, 1).startswith('[1] A. Sharma, I. Khan, and R. Iyer, "Deep learning for rice disease,"')
    b = bibtex([p, p])
    assert "@article{sharma2023deep," in b and "@article{sharma2023deepa," in b
    assert "TI  - Deep learning for rice disease" in ris([p])


# ------------------------------------------------------------------ outputs
@pytest.mark.parametrize("lang", ["en", "hi", "ur"])
def test_report_and_card(galaxy, lang):
    assert report.pdf(galaxy, lang)[:5] == b"%PDF-"
    assert report.share_card(galaxy, lang)[:8] == b"\x89PNG\r\n\x1a\n"
    assert galaxy.query in report.share_text(galaxy, lang)


def test_every_language_has_every_string():
    import string

    f = string.Formatter()
    for key, v in S.items():
        assert set(v) == {"en", "hi", "ur"} and all(v.values()), key
        names = [{x[1] for x in f.parse(s) if x[1]} for s in v.values()]
        assert names[0] == names[1] == names[2], key
    assert translate("missing_key") == "missing_key"


def test_every_translation_key_used_in_code_exists():
    import ast

    missing = []
    for f in list((ROOT / "views").glob("*.py")) + list((ROOT / "papergalaxy").glob("*.py")) + [ROOT / "app.py"]:
        for node in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and node.args and getattr(node.func, "id", getattr(node.func, "attr", "")) in (
                    "t", "T", "translate"):
                a = node.args[0]
                if isinstance(a, ast.Constant) and isinstance(a.value, str) and a.value not in S:
                    missing.append((f.name, a.value))
    assert not missing


# ------------------------------------------------------------------ MCP
def test_mcp_tools():
    assert set(mcp_bridge.tool_names()) == {"search_papers", "map_topic", "find_in_topic", "ask_papers",
                                            "literature_review", "find_gaps", "compare_topics", "export_citations",
                                            "read_reference_file"}
    calls = mcp_bridge.call_many([
        ("map_topic", {"topic": "crop farming AI", "size": 100, "ai_names": False}),
        ("find_in_topic", {"topic": "crop farming AI", "query": "soil moisture sensors", "size": 100}),
        ("ask_papers", {"topic": "crop farming AI", "question": "How is irrigation scheduled?", "size": 100}),
        ("export_citations", {"topic": "crop farming AI", "style": "apa", "limit": 3}),
        ("read_reference_file", {"file_base64": base64.b64encode(b"@article{x, title={A test paper on crops}, "
                                                                  b"year={2024}}").decode(), "file_name": "r.bib"}),
        ("search_papers", {"topic": "zz"}),
    ])
    assert calls[0].ok and len(calls[0].data["themes"]) >= 3
    assert calls[1].ok and "Irrigation" in calls[1].data["results"][0]["theme"] or "Sensor" in calls[1].data["results"][0]["theme"]
    assert calls[2].ok and calls[2].data["answer"]
    assert calls[3].ok and calls[3].data["count"] == 3
    assert calls[4].ok and calls[4].data["papers"][0]["title"] == "A test paper on crops"
    assert not calls[5].ok
    assert {r["uri"] for r in mcp_bridge.extras()["resources"]} == {"papergalaxy://sources", "papergalaxy://method"}


def test_files_exist():
    for f in ("app.py", "mcp_server.py", "requirements.txt", "README.md", ".streamlit/config.toml", "assets/logo.png",
              "assets/logo.svg", "data/sample_papers.json"):
        assert (ROOT / f).exists(), f
    assert os.environ["PAPERGALAXY_EMBED_OFFLINE"] == "1"


def test_unlicensed_sources_stay_off(monkeypatch):
    monkeypatch.setenv("SEMANTIC_SCHOLAR_LICENSED", "")
    monkeypatch.setenv("CORE_LICENSED", "")
    assert not {"s2", "core"} & set(sources.available()) and not {"s2", "core"} & set(sources.DEFAULT)
    res = sources.search("crop", ("s2", "core"), n=20)
    assert {v["error"] for v in res.status.values()} == {"needs a licence"} and not res.papers
