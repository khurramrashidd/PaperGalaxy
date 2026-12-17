"""PaperGalaxy - see the shape of any research field. By Ibtidaa Tech."""

from pathlib import Path

APP_NAME = "PaperGalaxy"
APP_VERSION = "1.0.0"
REPO_URL = "https://github.com/khurramrashidd/PaperGalaxy"
APP_URL = "https://papergalaxy.streamlit.app"
PREVIOUS_REPO_URL = "https://github.com/khurramrashidd/nlp-semantic-research-engine"

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONTS = ASSETS / "fonts"
DATA = ROOT / "data"

COMPANY = {
    "name": "Ibtidaa Tech",
    "tagline": "From Beginning to Impact",
    "mission": "Ibtidaa Tech builds sustainable, AI-powered products as a service, "
    "turning meaningful ideas into real-world impact.",
    "website": "https://ibtidaatech.com",
    "email": "ibtidaatech@gmail.com",
    "linkedin": "https://www.linkedin.com/company/ibtidaatech/",
    "youtube": "https://www.youtube.com/@IbtidaaTech",
    "instagram": "https://www.instagram.com/ibtidaatech/",
    "whatsapp": "https://whatsapp.com/channel/0029Vb6R2Pq0wajovObeUw1d",
}

AUTHOR = {
    "name": "Khurram Rashid",
    "github": "https://github.com/khurramrashidd",
    "linkedin": "https://www.linkedin.com/in/khurramrashidd",
}
ATTRIBUTION = ("Paper data from arXiv, OpenAlex, Semantic Scholar, PubMed (NCBI), Europe PMC, Crossref, DOAJ and CORE. "
               "Each paper links back to its source. Thank you to arXiv for use of its open access interoperability.")
