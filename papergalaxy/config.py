"""Settings. Every value can come from an environment variable or from
Streamlit secrets (.streamlit/secrets.toml locally, App settings > Secrets on
Streamlit Community Cloud). With no keys at all, PaperGalaxy still works:
the remote job boards need no key, the matching runs
on the server, and the AI starts with a free no-key service."""

from __future__ import annotations

import os


def get_secret(name: str, default: str = "") -> str:
    value = os.environ.get(name, "").strip()
    if value:
        return value
    try:
        import streamlit as st

        value = str(st.secrets.get(name, "")).strip()
    except Exception:  # noqa: BLE001 - no secrets file, or not running under Streamlit
        value = ""
    return value or default


def _int(name: str, default: int) -> int:
    try:
        return int(get_secret(name, str(default)))
    except ValueError:
        return default


def ai_offline() -> bool:
    """PAPERGALAXY_AI_OFFLINE=1 skips every AI service (the built-in rules answer)."""
    return get_secret("PAPERGALAXY_AI_OFFLINE", "").lower() in ("1", "true", "yes")


def net_offline() -> bool:
    """PAPERGALAXY_NET_OFFLINE=1 skips every web lookup. Used by the tests."""
    return get_secret("PAPERGALAXY_NET_OFFLINE", "").lower() in ("1", "true", "yes")


# ------------------------------------------------------------------ keys
def pollinations_key() -> str:
    return get_secret("POLLINATIONS_API_KEY")


def cloudflare() -> tuple[str, str]:
    return get_secret("CLOUDFLARE_ACCOUNT_ID"), get_secret("CLOUDFLARE_API_TOKEN")


def groq_key() -> str:
    return get_secret("GROQ_API_KEY")


def gemini_key() -> str:
    return get_secret("GEMINI_API_KEY")


# ---------------------------------------------------------------- models
GEMINI_MODEL = lambda: get_secret("GEMINI_MODEL", "gemini-3.6-flash")  # noqa: E731
GROQ_MODEL = lambda: get_secret("GROQ_MODEL", "openai/gpt-oss-20b")  # noqa: E731
CF_TEXT_MODEL = lambda: get_secret("CLOUDFLARE_TEXT_MODEL", "@cf/meta/llama-3.1-8b-instruct-fp8")  # noqa: E731
POLLINATIONS_MODEL = lambda: get_secret("POLLINATIONS_TEXT_MODEL", "openai")  # noqa: E731

# Seconds between keyless Pollinations calls from this server (their anonymous
# limit is about one request every 15 seconds per IP address).
POLLINATIONS_GAP_KEYLESS = 15.5
POLLINATIONS_GAP_KEY = 1.0
POLLINATIONS_MAX_WAIT = _int("PAPERGALAXY_POLLINATIONS_MAX_WAIT", 40)

# ---------------------------------------------------------------- limits
AI_PER_HOUR = _int("PAPERGALAXY_AI_PER_HOUR", 40)  # AI answers per visitor per hour
SEARCHES_PER_HOUR = _int("PAPERGALAXY_SEARCHES_PER_HOUR", 30)  # paper searches per visitor per hour
UPLOADS_PER_HOUR = _int("PAPERGALAXY_UPLOADS_PER_HOUR", 60)  # uploaded files read per visitor per hour
MAX_PAPERS = _int("PAPERGALAXY_MAX_PAPERS", 400)  # most papers on one map
MAX_UPLOADS = _int("PAPERGALAXY_MAX_UPLOADS", 30)  # files in one upload
MAX_FILE_MB = _int("PAPERGALAXY_MAX_FILE_MB", 15)
CLOUD_TEXT_PER_DAY = _int("PAPERGALAXY_CLOUD_TEXT_PER_DAY", 800)  # keyed AI calls per day, whole app
OPENALEX_PER_DAY = _int("PAPERGALAXY_OPENALEX_PER_DAY", 300)  # OpenAlex calls per day, whole app (free key budget)
TIMEZONE = "Asia/Kolkata"


def contact_email() -> str:
    """Sent as 'mailto' to Crossref, OpenAlex and NCBI, as their polite-use rules ask."""
    return get_secret("CONTACT_EMAIL", "ibtidaatech@gmail.com")


def openalex_key() -> str:
    return get_secret("OPENALEX_API_KEY")


def s2_key() -> str:
    return get_secret("SEMANTIC_SCHOLAR_API_KEY")


def core_key() -> str:
    return get_secret("CORE_API_KEY")


def ncbi_key() -> str:
    return get_secret("NCBI_API_KEY")


def embed_model() -> str:
    return get_secret("PAPERGALAXY_EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")


def embed_offline() -> bool:
    """Skip the MiniLM model and use TF-IDF (tests, or a machine without internet)."""
    return get_secret("PAPERGALAXY_EMBED_OFFLINE", "") == "1"
