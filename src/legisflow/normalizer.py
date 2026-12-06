"""Funções puras de padronização textual e temporal para documentos públicos."""
from __future__ import annotations

import hashlib
import re
import unicodedata
from datetime import datetime, timezone, timedelta
from typing import Any

BRT = timezone(timedelta(hours=-3))
HTML_TAG_RE = re.compile(r"<[^>]+>")
MULTI_SPACE_RE = re.compile(r"[ \t]+")
MULTI_NEWLINE_RE = re.compile(r"\n{3,}")
MOJIBAKE_RE = re.compile(r"(Ã[¡-¿]|Â[ -¿]|ï¿½|\uFFFD|Ã§|Ã£|Ãµ|Ã©|Ãª|Ã³|Ãº)")


def clean_text(raw: str) -> str:
    """Remove tags HTML residuais, normaliza Unicode NFC e colapsa espaços."""
    if not raw:
        return ""
    without_tags = HTML_TAG_RE.sub(" ", raw)
    normalized = unicodedata.normalize("NFC", without_tags).replace("\r\n", "\n")
    normalized = MULTI_SPACE_RE.sub(" ", normalized)
    normalized = MULTI_NEWLINE_RE.sub("\n\n", normalized)
    return normalized.strip()


def dehyphenate(text: str) -> str:
    """Recompõe palavras partidas por hífen no fim de linhas de PDF."""
    return re.sub(r"([A-Za-zÀ-ÿ])-\n([a-zà-ÿ])", r"\1\2", text)


def has_mojibake(text: str) -> bool:
    """Detecta sinais clássicos de erro de encoding Latin-1/UTF-8."""
    return bool(MOJIBAKE_RE.search(text or ""))


def fix_encoding(text: str) -> str:
    """Tenta reparar mojibake comum sem corromper texto UTF-8 válido."""
    if not has_mojibake(text):
        return text
    try:
        repaired = text.encode("latin-1").decode("utf-8")
        return repaired if not has_mojibake(repaired) else text
    except (UnicodeEncodeError, UnicodeDecodeError):
        return text


def compute_content_hash(title: str, published_at: datetime, body_text: str) -> str:
    payload = f"{clean_text(title).lower()}|{published_at.isoformat()}|{clean_text(body_text).lower()}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def parse_br_datetime(raw: str) -> datetime:
    """Converte datas pt-BR ou ISO-8601 para datetime timezone-aware em UTC."""
    text = (raw or "").strip()
    for fmt in ("%d/%m/%Y %H:%M", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y"):
        try:
            dt = datetime.strptime(text, fmt).replace(tzinfo=BRT)
            return dt.astimezone(timezone.utc)
        except ValueError:
            continue
    iso_dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if iso_dt.tzinfo is None:
        iso_dt = iso_dt.replace(tzinfo=BRT)
    return iso_dt.astimezone(timezone.utc)


def ensure_list(value: Any) -> list[Any]:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]
