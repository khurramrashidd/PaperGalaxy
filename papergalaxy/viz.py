"""Plotly figures: the 3D and 2D maps, trends by year and the co-author
network. One fixed colour per theme (never cycled) plus a different marker
shape per theme, so themes stay apart for colour-blind readers too; a
legend names every theme."""

from __future__ import annotations

import textwrap

import numpy as np
import plotly.graph_objects as go

from . import galaxy as gx
from .card import GROUP_COLOURS, PALETTE

SYMBOLS_2D = ["circle", "square", "diamond", "triangle-up", "cross", "x", "triangle-down", "star"]
SYMBOLS_3D = ["circle", "square", "diamond", "circle", "square", "diamond", "circle", "square"]  # filled only
FONT = dict(family="Noto Sans, Segoe UI, sans-serif", color="#14231F", size=12)
GRID = "#EEF2F7"


def _hover(p, name: str) -> str:
    t = "<br>".join(textwrap.wrap(p.title, 70)[:3])
    who = (p.first_author + (" et al." if len(p.authors) > 1 else "")) if p.authors else ""
    return f"<b>{t}</b><br>{who} {p.year or ''}<br><span style='color:#5B6B7A'>{name}</span>"


def _layout(fig: go.Figure, height: int) -> go.Figure:
    fig.update_layout(height=height, margin=dict(l=0, r=0, t=10, b=0), paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
                      font=FONT, hoverlabel=dict(bgcolor="#FFFFFF", font=FONT, bordercolor="#E3E8F0"),
                      legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, bgcolor="rgba(255,255,255,0.85)",
                                  itemsizing="constant"))
    return fig


def map_figure(g: gx.Galaxy, dims: int = 3, highlight: list[int] | None = None, picked: int | None = None,
               by_group: bool = False, height: int = 620,
               both_label: str = "both") -> go.Figure:
    """Traces in theme order. customdata holds the paper index for clicks."""
    fig = go.Figure()
    hi = set(highlight or [])
    P = g.xyz if dims == 3 else g.xy
    groups = []
    if by_group and g.group:
        topics = [x for x in dict.fromkeys(g.group) if x != "both"]
        for j, name in enumerate(topics + ["both"]):
            idx = [i for i, x in enumerate(g.group) if x == name]
            key = "both" if name == "both" else ("a" if j == 0 else "b")
            groups.append((both_label if name == "both" else name, idx, GROUP_COLOURS[key], j))
    else:
        for c in g.clusters:
            idx = [int(i) for i in np.where(g.labels == c.id)[0]]
            groups.append((f"{c.id + 1}. {c.name}", idx, PALETTE[c.id % len(PALETTE)], c.id))
    for name, idx, col, j in groups:
        if not idx:
            continue
        size = [11 if i in hi or i == picked else 6 for i in idx] if dims == 3 else \
            [15 if i in hi or i == picked else 9 for i in idx]
        opacity = 0.25 if hi and not any(i in hi for i in idx) else 0.9
        common = dict(name=name, customdata=idx, hovertext=[_hover(g.papers[i], name) for i in idx], hoverinfo="text",
                      opacity=opacity)
        if dims == 3:
            fig.add_trace(go.Scatter3d(x=P[idx, 0], y=P[idx, 1], z=P[idx, 2], mode="markers",
                                       marker=dict(size=size, color=col, symbol=SYMBOLS_3D[j % 8],
                                                   line=dict(color="#FFFFFF", width=1)), **common))
        else:
            fig.add_trace(go.Scattergl(x=P[idx, 0], y=P[idx, 1], mode="markers",
                                       marker=dict(size=size, color=col, symbol=SYMBOLS_2D[j % 8],
                                                   line=dict(color="#FFFFFF", width=1.5)), **common))
    if dims == 3:
        axis = dict(showgrid=True, gridcolor=GRID, zeroline=False, showticklabels=False, title="",
                    backgroundcolor="#FFFFFF", showbackground=True)
        fig.update_layout(scene=dict(xaxis=axis, yaxis=axis, zaxis=axis, aspectmode="cube"))
    else:
        axis = dict(showgrid=True, gridcolor=GRID, zeroline=False, showticklabels=False, title="")
        fig.update_layout(xaxis=axis, yaxis=dict(axis, scaleanchor="x"), dragmode="pan", clickmode="event+select")
        # theme names at their centres (direct labels)
        if not by_group:
            for c in g.clusters:
                idx = np.where(g.labels == c.id)[0]
                if len(idx):
                    cx, cy = np.median(P[idx], axis=0)
                    fig.add_annotation(x=float(cx), y=float(cy), text=f"<b>{c.id + 1}</b>", showarrow=False,
                                       font=dict(size=13, color="#14231F"), bgcolor="rgba(255,255,255,0.8)",
                                       bordercolor="#E3E8F0", borderpad=2)
    return _layout(fig, height)


def trends_figure(g: gx.Galaxy, height: int = 380) -> go.Figure:
    rows = gx.trends(g)
    years = sorted({r["year"] for r in rows})
    fig = go.Figure()
    for c in g.clusters:
        counts = {r["year"]: r["count"] for r in rows if r["cluster"] == c.id}
        ys = [counts.get(y, 0) for y in years]
        col = PALETTE[c.id % len(PALETTE)]
        fig.add_trace(go.Scatter(x=years, y=ys, name=f"{c.id + 1}. {c.name}", mode="lines+markers",
                                 line=dict(color=col, width=2), marker=dict(size=8, color=col,
                                                                            symbol=SYMBOLS_2D[c.id % 8],
                                                                            line=dict(color="#FFFFFF", width=1.5)),
                                 hovertemplate="%{x}: %{y} papers<extra>" + f"{c.id + 1}. {c.name}" + "</extra>"))
    fig.update_layout(xaxis=dict(showgrid=False, dtick=1, title=""), hovermode="x unified",
                      yaxis=dict(gridcolor=GRID, zeroline=False, title="Papers", rangemode="tozero"))
    return _layout(fig, height)


def network_figure(rows: list[dict], pairs: list[tuple[str, str, int]], height: int = 480) -> go.Figure:
    import networkx as nx

    G = nx.Graph()
    for r in rows:
        G.add_node(r["author"], **r)
    for a, b, n in pairs:
        if a in G and b in G:
            G.add_edge(a, b, weight=n)
    pos = nx.spring_layout(G, seed=7, k=1.2 / max(1, len(G) ** 0.5))
    fig = go.Figure()
    for a, b, d in G.edges(data=True):
        fig.add_trace(go.Scatter(x=[pos[a][0], pos[b][0]], y=[pos[a][1], pos[b][1]], mode="lines", hoverinfo="skip",
                                 line=dict(color="#B8C4D4", width=1 + d["weight"]), showlegend=False))
    names = list(G.nodes)
    fig.add_trace(go.Scatter(
        x=[pos[n][0] for n in names], y=[pos[n][1] for n in names], mode="markers+text", text=names,
        textposition="top center", textfont=dict(size=11), showlegend=False,
        marker=dict(size=[10 + 4 * G.nodes[n]["papers"] for n in names],
                    color=[PALETTE[G.nodes[n]["cluster"] % 8] for n in names], line=dict(color="#FFFFFF", width=2)),
        hovertext=[f"<b>{n}</b><br>{G.nodes[n]['papers']} papers · {G.nodes[n]['citations']} citations" for n in names],
        hoverinfo="text"))
    axis = dict(showgrid=False, zeroline=False, showticklabels=False, title="")
    fig.update_layout(xaxis=axis, yaxis=axis)
    return _layout(fig, height)
