"""HTML view for the public VoloBot privacy policy."""

from html import escape
from pathlib import Path

from core.config import settings


_TEMPLATE = Path(__file__).resolve().parents[1] / "templates" / "privacy.html"


def get_privacy_policy_html() -> str:
    email = (settings.PRIVACY_CONTACT_EMAIL or "").strip()
    if email and "@" in email and not any(char.isspace() for char in email):
        contact = f'<a href="mailto:{escape(email, quote=True)}">{escape(email)}</a>'
    else:
        contact = "Administrador del sistema VoloBot, mediante el responsable del establecimiento donde se utiliza la aplicación."
    return _TEMPLATE.read_text(encoding="utf-8").replace("__PRIVACY_CONTACT__", contact)
