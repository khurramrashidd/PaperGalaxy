"""MCP tools: try PaperGalaxy's MCP server from the browser, and connect it to an AI app."""

import json

import streamlit as st

from papergalaxy import mcp_bridge, ui

t = ui.t
ui.hero(t("mcp_title"), t("mcp_text"))
tools = {x.name: x for x in mcp_bridge.list_tools()}
g = ui.galaxy()
topic = g.query if g is not None and g.status and "sample" not in g.status and "upload" not in g.status else \
    "retrieval augmented generation"
EXAMPLES = {
    "search_papers": {"topic": topic, "limit": 10},
    "map_topic": {"topic": topic, "size": 100},
    "find_in_topic": {"topic": topic, "query": "evaluation of hallucinations", "size": 100},
    "ask_papers": {"topic": topic, "question": "What are the main open problems?", "size": 100},
    "literature_review": {"topic": topic, "style": "apa", "size": 100},
    "find_gaps": {"topic": topic, "size": 100},
    "compare_topics": {"topic_a": "federated learning", "topic_b": "differential privacy", "size_each": 60},
    "export_citations": {"topic": topic, "style": "bibtex", "limit": 5},
    "read_reference_file": {"file_name": "refs.bib", "file_base64": "QGFydGljbGV7eCwgdGl0bGU9e0EgdGVzdCBwYXBlciBvbiBncmFwaHN9LCB5ZWFyPXsyMDI0fX0="},
}
if st.session_state.get("mcp_tool") not in tools:
    st.session_state["mcp_tool"] = "map_topic"
name = st.selectbox(t("mcp_tool"), list(tools), key="mcp_tool")
info = tools[name]
st.markdown(f"**{info.title}** · `{name}` {'· read-only' if info.read_only else ''}")
st.caption(info.description)
args_text = st.text_area(t("mcp_args"), json.dumps(EXAMPLES.get(name, {}), ensure_ascii=False, indent=1),
                         key=f"mcp_args_{name}", height=150)
if st.button(t("mcp_run"), type="primary", icon=":material/play_arrow:"):
    try:
        args = json.loads(args_text or "{}")
    except ValueError as exc:
        st.error(f"JSON: {exc}")
        st.stop()
    if name != "read_reference_file" and not ui.use("search"):
        st.stop()
    with st.spinner(t("loading")):
        call = mcp_bridge.call(name, args if isinstance(args, dict) else {})
    st.markdown(f"**{t('mcp_result')}** · {call.ms} ms")
    if call.ok:
        st.json(call.data, expanded=2)
    else:
        st.error(call.error)

with st.expander(t("mcp_connect"), expanded=False):
    st.markdown("**Claude Desktop** (`claude_desktop_config.json`), **VS Code** (`.vscode/mcp.json` is included), "
                "**Cursor** or any MCP client:")
    st.code(json.dumps({"mcpServers": {"papergalaxy": {"command": "python",
                                                       "args": ["C:/path/to/PaperGalaxy/mcp_server.py"]}}}, indent=2),
            language="json")
    st.code("python mcp_server.py            # stdio\npython mcp_server.py --http     # http://127.0.0.1:8000/mcp",
            language="bash")
    extras = mcp_bridge.extras()
    st.markdown("**Resources:** " + ", ".join(f"`{x['uri']}`" for x in extras["resources"]))
    st.markdown("**Prompts:** " + ", ".join(f"`{p['name']}`" for p in extras["prompts"]))
