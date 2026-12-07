import os
import re
from urllib.parse import parse_qsl, urlsplit

KEY_NAMES = ("OPENROUTER_API_KEY", "FIRECRAWL_API_KEY")
REDACTED = b"[REDACTED]"
_AUTH_QUERY = re.compile(
    r"(?:[a-z0-9]+[-_])*(?:access[-_]?token|refresh[-_]?token|api[-_]?key|"
    r"authorization|auth|token|key|password|passwd|secret|signature|credential|session[-_]?id|sid)",
    re.I,
)
_QUERY_VALUE = re.compile(rb"([?&](?:amp;)?([a-z0-9_-]+)=)[^\s&#<>\"']+", re.I)
_USER_INFO = re.compile(rb"(https?://)[^/@\s<>\"']+@", re.I)
_AUTH_HEADER = re.compile(
    rb"(\bauthorization[\"']?\s*:\s*[\"']?(?:bearer|basic)\s+)[a-zA-Z0-9._~+/-]+=*",
    re.I,
)
_AUTH_VALUE = re.compile(
    rb"""(["'](?:api[-_]?key|access[-_]?token|refresh[-_]?token|password|client[-_]?secret)["']\s*:\s*["'])[^"']+""",
    re.I,
)


def has_url_credentials(reference: str) -> bool:
    parts = urlsplit(reference)
    return parts.username is not None or any(
        _AUTH_QUERY.fullmatch(key)
        for key, _ in parse_qsl(parts.query, keep_blank_values=True)
    )


def _redact_query(match: re.Match[bytes]) -> bytes:
    return (
        match[1] + REDACTED
        if _AUTH_QUERY.fullmatch(match[2].decode("ascii"))
        else match[0]
    )


def redact_bytes(value: bytes) -> bytes:
    for name in KEY_NAMES:
        if secret := os.environ.get(name):
            value = value.replace(secret.encode(), REDACTED)
    value = _USER_INFO.sub(rb"\1", value)
    value = _QUERY_VALUE.sub(_redact_query, value)
    value = _AUTH_HEADER.sub(rb"\1" + REDACTED, value)
    return _AUTH_VALUE.sub(rb"\1" + REDACTED, value)


def redact_text(value: str) -> str:
    return redact_bytes(value.encode("utf-8", errors="replace")).decode("utf-8")
