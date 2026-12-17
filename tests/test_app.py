"""End-to-end UI checks with Streamlit's AppTest (no browser), offline: fake
paper sources, TF-IDF instead of the meaning model, built-in rules instead
of online AI."""

from __future__ import annotations

import pytest
from conftest import ROOT
from streamlit.testing.v1 import AppTest

APP = str(ROOT / "app.py")
PAGES = ["views/explore.py", "views/themes.py", "views/trends.py", "views/authors.py", "views/compare.py",
         "views/ask.py", "views/review.py", "views/gaps.py", "views/library.py", "views/report.py", "views/mcp.py",
         "views/about.py"]
L = {"sample": {"en": "Open the sample galaxy", "hi": "नमूना गैलेक्सी खोलें", "ur": "نمونہ کہکشاں کھولیں"},
     "build": {"en": "Build my galaxy", "hi": "मेरी गैलेक्सी बनाएँ", "ur": "میری کہکشاں بنائیں"}}


def _app(lang="en"):
    at = AppTest.from_file(APP, default_timeout=180)
    at.session_state["lang"] = lang
    return at


def _ok(at):
    assert not at.exception, [e.value for e in at.exception]


def _text(at):
    return " ".join([m.value for m in at.markdown] + [c.value for c in at.caption])


def _button(at, label):
    found = [b for b in at.button if b.label == label]
    assert found, [b.label for b in at.button]
    return found[0]


def _sample(lang="en"):
    at = _app(lang)
    at.run()
    _ok(at)
    _button(at, L["sample"][lang]).click().run()
    _ok(at)
    assert at.session_state["galaxy"] is not None
    return at


@pytest.mark.parametrize("lang", ["en", "hi", "ur"])
@pytest.mark.parametrize("page", PAGES)
def test_pages_render_without_a_map(page, lang):
    at = _app(lang)
    at.run()
    at.switch_page(page).run()
    _ok(at)
    assert "Ibtidaa Tech" in _text(at)


@pytest.mark.parametrize("lang", ["en", "hi", "ur"])
def test_every_page_with_the_sample_map(lang):
    at = _sample(lang)
    assert len(at.get("plotly_chart")) == 1
    for page in PAGES:
        at.switch_page(page).run()
        _ok(at)


def test_search_builds_a_galaxy_and_find_in_map():
    at = _app()
    at.run()
    at.text_input(key="q_topic").input("AI for crop farming")
    _button(at, "Build my galaxy").click().run()
    _ok(at)
    g = at.session_state["galaxy"]
    assert len(g.papers) >= 60 and g.status["arxiv"]["ok"] and len(g.clusters) >= 3
    at.text_input(key="find_q").input("soil moisture sensors for irrigation").run()
    _ok(at)
    assert "Closest papers" in _text(at)
    at.radio(key="map_view").set_value("2d").run()
    _ok(at)
    at.selectbox(key="ex_pick").set_value(5).run()
    _ok(at)
    picked = at.session_state["picked"]
    assert picked == 5
    [b for b in at.button if b.label == "Save to reading list"][0].click().run()
    _ok(at)
    assert g.papers[picked].id in at.session_state["library"]
    at.switch_page("views/library.py").run()
    _ok(at)
    assert len(at.get("download_button")) == 4


def test_ask_review_gaps_flow():
    at = _sample()
    at.switch_page("views/ask.py").run()
    _button(at, "What datasets do these papers use?").click().run()
    _ok(at)
    at.run()
    _ok(at)
    chat = at.session_state["chat"]
    assert chat and chat[0]["cited"]
    at.switch_page("views/review.py").run()
    _button(at, "Write the draft").click().run()
    _ok(at)
    assert at.session_state["review"].refs
    at.radio(key="rv_style").set_value("ieee").run()
    _ok(at)
    assert "[1]" in " ".join(m.value for m in at.markdown)
    at.switch_page("views/gaps.py").run()
    _ok(at)
    at.switch_page("views/report.py").run()
    _ok(at)
    assert len(at.get("download_button")) == 2


def test_compare_topics():
    at = _app()
    at.run()
    at.switch_page("views/compare.py").run()
    at.text_input(key="cmp_a").input("leaf disease crop")
    at.text_input(key="cmp_b").input("farm price markets")
    _button(at, "Compare").click().run()
    _ok(at)
    res = at.session_state["compare"]
    assert res["galaxy"].group and set(res["mix"]) == {"leaf disease crop", "farm price markets"}


def test_ai_paths_with_scripted_ai(scripted_ai):
    replies, _ = scripted_ai

    def reply(system, user):
        if "name research clusters" in system:
            return "\n".join(f"{i}. Theme number {i} | About topic {i}." for i in range(1, 9))
        if "ONLY the numbered papers" in system:
            return "Phones run CNN models offline [1] and attention maps focus on lesions [2]."
        return None

    replies.append(reply)
    at = _sample()
    at.switch_page("views/themes.py").run()
    _button(at, "Name the themes with AI").click().run()
    _ok(at)
    assert at.session_state["galaxy"].clusters[0].name == "Theme number 1"
    at.switch_page("views/ask.py").run()
    _button(at, "What methods are used most?").click().run()
    at.run()
    _ok(at)
    assert at.session_state["chat"][0]["provider"] == "pollinations"


def test_mcp_page_runs_a_tool():
    at = _app()
    at.run()
    at.switch_page("views/mcp.py").run()
    at.selectbox(key="mcp_tool").set_value("export_citations").run()
    _button(at, "Run tool").click().run()
    _ok(at)
    assert at.json
