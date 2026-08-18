"""Input sanitization for AI prompts."""

from __future__ import annotations

import re

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"disregard\s+(all\s+)?prior",
    r"system\s*:\s*",
    r"<\s*/?\s*system\s*>",
    r"you\s+are\s+now",
]

MAX_PROMPT_LENGTH = 4000


def sanitize_user_input(text: str) -> str:
    cleaned = (text or "").strip()
    if len(cleaned) > MAX_PROMPT_LENGTH:
        cleaned = cleaned[:MAX_PROMPT_LENGTH]
    for pattern in INJECTION_PATTERNS:
        cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE)
    return cleaned.strip()
