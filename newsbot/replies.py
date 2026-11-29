"""Reply ideas: a ready-to-use reply plus X search links to find the story on X."""
from __future__ import annotations

from typing import Sequence
from urllib.parse import quote_plus

MAX_SEARCH_CHARS = 80
ACCOUNTS_KEYWORDS = 3  # X requires every keyword; big accounts' posts rarely contain more than a few


def _x_search_url(q: str) -> str:
    return f"https://x.com/search?q={quote_plus(q)}&f=top"


def reply_idea(raw, accounts: Sequence[str]) -> dict | None:
    """Turn Claude's {text, x_search} into {text, accounts_url, top_url}. Links are always built here."""
    if not isinstance(raw, dict):
        return None
    text = str(raw.get("text") or "").strip()
    if not text:
        return None
    search = " ".join(str(raw.get("x_search") or "").split())
    if not search or len(search) > MAX_SEARCH_CHARS:
        return {"text": text, "accounts_url": None, "top_url": None}
    accounts_url = None
    if accounts:
        short = " ".join(search.split()[:ACCOUNTS_KEYWORDS])
        accounts_url = _x_search_url(f"{short} ({' OR '.join(f'from:{a}' for a in accounts)})")
    return {"text": text, "accounts_url": accounts_url, "top_url": _x_search_url(search)}
