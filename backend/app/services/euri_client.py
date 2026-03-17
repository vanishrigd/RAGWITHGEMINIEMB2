from openai import OpenAI
from app.config import settings


def get_euri_client() -> OpenAI:
    """Returns a shared OpenAI-compatible client pointed at the Euri API."""
    return OpenAI(
        api_key=settings.euri_api_key,
        base_url=settings.euri_base_url,
    )


# Module-level singleton
euri_client = get_euri_client()
