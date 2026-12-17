"""PaperGalaxy MCP server (official MCP Python SDK).

Nine tools, two resources and two prompts for Claude Desktop, Claude Code,
VS Code, Cursor or any MCP app:

    python mcp_server.py               # stdio
    python mcp_server.py --http        # Streamable HTTP on http://127.0.0.1:8000/mcp

Maps are cached per (topic, sources, size), so follow-up tools on the same
topic (find, ask, review, gaps) reuse the map instead of searching again."""

from __future__ import annotations

import argparse
import base64
import binascii
from collections import OrderedDict
from typing import Annotated, Literal

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from . import APP_NAME, APP_VERSION, ATTRIBUTION, REPO_URL, ai, review, sources, uploads
from . import galaxy as gx
from .paper import Paper, apa, bibtex, ieee, merge, ris

READ_ONLY = ToolAnnotations(readOnlyHint=True, openWorldHint=True, idempotentHint=True)
OFFLINE = ToolAnnotations(readOnlyHint=True, openWorldHint=False, idempotentHint=True)
Topic = Annotated[str, Field(min_length=3, max_length=200, description="Research topic, e.g. 'graph neural networks'")]
SourceName = Literal["arxiv", "openalex", "s2", "pubmed", "europepmc", "crossref", "doaj", "core"]
Size = Annotated[int, Field(ge=20, le=300, description="How many papers to map")]
INSTRUCTIONS = (
    "PaperGalaxy maps any research field. search_papers finds papers in arXiv, OpenAlex, Semantic Scholar, PubMed, "
    "Europe PMC, Crossref, DOAJ and CORE. map_topic groups them into themes by meaning (MiniLM embeddings, UMAP, "
    "K-means) and names each theme. find_in_topic does semantic search inside a topic, ask_papers answers a question "
    "with citations to the papers, literature_review drafts a review (APA or IEEE), find_gaps lists related themes that "
    "few papers connect, compare_topics measures how two fields overlap, export_citations gives BibTeX / RIS / APA / "
    "IEEE, and read_reference_file reads a .bib, .ris, .csv or PDF. Always show paper links and credit the source. "
    + ATTRIBUTION
)
_maps: OrderedDict[tuple, gx.Galaxy] = OrderedDict()


def _papers(topic: str, srcs: list[str] | None, n: int) -> tuple[list[Paper], dict]:
    res = sources.search(topic, tuple(srcs or sources.DEFAULT), n=n)
    if len(res.papers) < 5:
        raise ToolError(f"Only {len(res.papers)} papers with abstracts were found. Try a broader topic or other sources. "
                        f"Source status: {res.status}")
    return res.papers, res.status


def _map(topic: str, srcs: list[str] | None, n: int, k: int | None = None) -> gx.Galaxy:
    key = (topic.lower().strip(), tuple(sorted(srcs or sources.DEFAULT)), n, k)
    if key in _maps:
        _maps.move_to_end(key)
        return _maps[key]
    papers, status = _papers(topic, srcs, n)
    g = gx.build(topic, papers, k=k, status=status)
    _maps[key] = g
    if len(_maps) > 8:
        _maps.popitem(last=False)
    return g


def _short(p: Paper, n: int | None = None) -> dict:
    d = {"title": p.title, "authors": p.authors[:6], "year": p.year, "venue": p.venue, "doi": p.doi, "url": p.url,
         "pdf_url": p.pdf_url, "citations": p.citations, "sources": p.sources,
         "abstract": (p.abstract or p.tldr)[:600]}
    if n is not None:
        d = {"n": n} | d
    return d


def build_server(log_level: str = "INFO") -> MCPServer:
    server = MCPServer(APP_NAME, title="PaperGalaxy: map any research field", instructions=INSTRUCTIONS,
                       website_url=REPO_URL, version=APP_VERSION, log_level=log_level)

    @server.tool(annotations=READ_ONLY)
    def search_papers(topic: Topic, sources_to_use: list[SourceName] | None = None,
                      limit: Annotated[int, Field(ge=1, le=200)] = 30,
                      from_year: int | None = None, to_year: int | None = None) -> dict:
        """Search papers (with abstracts) across free scholarly sources and merge duplicates."""
        years = (from_year or 1900, to_year or 2100) if (from_year or to_year) else None
        res = sources.search(topic, tuple(sources_to_use or sources.DEFAULT), n=limit, years=years)
        return {"papers": [_short(p) for p in res.papers], "sources": res.status, "attribution": ATTRIBUTION}

    @server.tool(annotations=READ_ONLY)
    def map_topic(topic: Topic, sources_to_use: list[SourceName] | None = None, size: Size = 150,
                  themes: Annotated[int | None, Field(ge=2, le=8)] = None, ai_names: bool = True) -> dict:
        """Map a topic: themes (clusters) with names, key terms, size, growth and their most central papers."""
        g = _map(topic, sources_to_use, size, themes)
        if ai_names and not any(c.ai for c in g.clusters):
            ai.name_clusters(g)
        return {"topic": g.query, "papers": len(g.papers), "embedding": g.space.model_name, "layout": g.reducer,
                "themes": [{"n": c.id + 1, "name": c.name, "summary": c.summary or ai.rule_summary(g, c),
                            "terms": c.terms, "size": c.size, "recent_share": round(c.growth, 2),
                            "papers": [_short(g.papers[i]) for i in c.top[:4]]} for c in g.clusters],
                "sources": g.status}

    @server.tool(annotations=READ_ONLY)
    def find_in_topic(topic: Topic, query: Annotated[str, Field(min_length=3, max_length=300)],
                      sources_to_use: list[SourceName] | None = None, size: Size = 150,
                      limit: Annotated[int, Field(ge=1, le=30)] = 10) -> dict:
        """Semantic search inside a topic's map: the papers closest in meaning to the query."""
        g = _map(topic, sources_to_use, size)
        return {"results": [_short(g.papers[i]) | {"similarity": round(s, 3), "theme": g.cluster_of(i).name}
                            for i, s in gx.search(g, query, limit)]}

    @server.tool(annotations=READ_ONLY)
    def ask_papers(topic: Topic, question: Annotated[str, Field(min_length=5, max_length=500)],
                   sources_to_use: list[SourceName] | None = None, size: Size = 150) -> dict:
        """Answer a question from the topic's papers only, citing them as [n]."""
        g = _map(topic, sources_to_use, size)
        res = ai.ask(g, question)
        return {"answer": res["answer"], "written_by": res["provider"],
                "papers": [_short(g.papers[i], n) for n, i in enumerate(res["papers"], 1)]}

    @server.tool(annotations=READ_ONLY)
    def literature_review(topic: Topic, style: Literal["apa", "ieee"] = "apa",
                          sources_to_use: list[SourceName] | None = None, size: Size = 150, use_ai: bool = True) -> dict:
        """Draft a literature review (one section per theme, trends, gaps, references) in Markdown."""
        g = _map(topic, sources_to_use, size)
        r = (review.ai_review(g, style) if use_ai else None) or review.rules_review(g, style)
        return {"markdown": r.markdown(), "written_by": r.provider, "references": len(r.refs)}

    @server.tool(annotations=READ_ONLY)
    def find_gaps(topic: Topic, sources_to_use: list[SourceName] | None = None, size: Size = 150) -> dict:
        """Pairs of related themes that few papers connect: possible research gaps."""
        g = _map(topic, sources_to_use, size)
        return {"gaps": [{"theme_a": g.clusters[x["a"]].name, "theme_b": g.clusters[x["b"]].name,
                          "closeness": x["closeness"], "bridging_papers": len(x["bridge"]), "score": x["score"],
                          "examples": [_short(g.papers[i]) for i in g.clusters[x["a"]].top[:2] + g.clusters[x["b"]].top[:2]]}
                         for x in gx.gaps(g, 5) if x["score"] > 0],
                "note": "Few papers in this sample is a hint, not proof: search more widely before claiming a gap."}

    @server.tool(annotations=READ_ONLY)
    def compare_topics(topic_a: Topic, topic_b: Topic, sources_to_use: list[SourceName] | None = None,
                       size_each: Annotated[int, Field(ge=20, le=200)] = 100) -> dict:
        """Put two topics on one map: how much they mix, shared themes and the closest cross-topic paper pairs."""
        pa, _ = _papers(topic_a, sources_to_use, size_each)
        pb, _ = _papers(topic_b, sources_to_use, size_each)
        res = gx.compare(topic_a, pa, topic_b, pb)
        g = res["galaxy"]
        return {"mix": {k: round(v, 3) for k, v in res["mix"].items()}, "papers_in_both": res["both"],
                "themes": [{"name": g.clusters[r["cluster"]].name, topic_a: r["a"], topic_b: r["b"],
                            "shared": r["cluster"] in res["shared"]} for r in res["per_cluster"]],
                "bridges": [{"a": _short(g.papers[i]), "b": _short(g.papers[j]), "similarity": round(s, 3)}
                            for i, j, s in res["bridge"][:3]]}

    @server.tool(annotations=READ_ONLY)
    def export_citations(topic: Topic, style: Literal["bibtex", "ris", "apa", "ieee"] = "bibtex",
                         sources_to_use: list[SourceName] | None = None, limit: Annotated[int, Field(ge=1, le=200)] = 30,
                         theme: Annotated[int | None, Field(ge=1, le=8, description="Only this theme number")] = None) -> dict:
        """Citations for a topic's papers (or one theme of its map) as BibTeX, RIS, APA 7 or IEEE."""
        if theme:
            g = _map(topic, sources_to_use, 150)
            if theme > len(g.clusters):
                raise ToolError(f"The map has {len(g.clusters)} themes.")
            papers = [g.papers[i] for i in ai.centroid_order(g, g.clusters[theme - 1])][:limit]
        else:
            papers = sources.search(topic, tuple(sources_to_use or sources.DEFAULT), n=limit).papers
        text = {"bibtex": lambda: bibtex(papers), "ris": lambda: ris(papers),
                "apa": lambda: "\n\n".join(sorted(apa(p) for p in papers)),
                "ieee": lambda: "\n\n".join(ieee(p, i) for i, p in enumerate(papers, 1))}[style]()
        return {"style": style, "count": len(papers), "text": text}

    @server.tool(annotations=OFFLINE)
    def read_reference_file(file_base64: str, file_name: Annotated[str, Field(max_length=200)]) -> dict:
        """Read a .bib, .ris, .csv or PDF (base64) into paper records, ready to map or cite."""
        try:
            raw = base64.b64decode(file_base64.split(",", 1)[-1], validate=False)
        except (binascii.Error, ValueError) as exc:
            raise ToolError("file_base64 is not valid base64.") from exc
        if len(raw) > 15 * 1024 * 1024:
            raise ToolError("File too large (max 15 MB).")
        try:
            papers = merge(uploads.read(file_name, raw))
        except ValueError as exc:
            raise ToolError("Send a .bib, .ris, .csv or .pdf file.") from exc
        except Exception as exc:  # noqa: BLE001
            raise ToolError("Could not read the file.") from exc
        return {"count": len(papers), "papers": [_short(p) for p in papers[:200]]}

    @server.resource("papergalaxy://sources", name="sources", title="Paper sources",
                     description="The scholarly sources PaperGalaxy searches, what they cover and whether a key is needed",
                     mime_type="application/json")
    def source_list() -> dict:
        return {k: {"label": v["label"], "site": v["site"], "covers": v["fields"], "key": v["key"] or None}
                for k, v in sources.SOURCES.items()}

    @server.resource("papergalaxy://method", name="method", title="How the map is made",
                     description="Embeddings, layout, clustering, theme names and gap scores", mime_type="text/markdown")
    def method() -> str:
        return "\n\n".join(x for x in (gx.__doc__, gx.gaps.__doc__, ai.__doc__) if x)

    @server.prompt(title="Map a research field")
    def map_field(topic: str, lang: str = "en") -> str:
        return (f"Call map_topic for '{topic}'. Then explain the themes in language '{lang}': what each studies, which "
                "is growing, and 2 papers to read first per theme (with links). Finish with find_gaps.")

    @server.prompt(title="Start my literature review")
    def start_review(topic: str, style: str = "apa") -> str:
        return (f"Call literature_review for '{topic}' with style '{style}'. Improve the wording, keep every citation, "
                "and list which papers I must read in full before using the draft.")

    return server


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="PaperGalaxy MCP server (research mapping tools).")
    parser.add_argument("--http", action="store_true", help="serve Streamable HTTP instead of stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)
    server = build_server()
    if args.http:
        print(f"PaperGalaxy MCP server on http://{args.host}:{args.port}/mcp  (Ctrl+C to stop)", flush=True)
        server.run("streamable-http", host=args.host, port=args.port)
    else:
        server.run("stdio")


if __name__ == "__main__":
    main()
