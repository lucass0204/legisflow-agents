"""Modelos canônicos padronizados para HTML, PDF e APIs REST públicas."""
from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, Field, HttpUrl


class CanonicalDocument(BaseModel):
    source_slug: str = Field(..., min_length=2, max_length=64)
    external_id: str = Field(..., min_length=1, max_length=160)
    title: str = Field(..., description="Título ou ementa do ato oficial")
    document_type: str = Field(..., description="Tipo normativo (PL, RDC, Portaria, etc.)")
    organ: str = Field(..., description="Órgão ou casa legislativa emissora")
    published_at: datetime = Field(..., description="Data/hora de publicação em UTC")
    collected_at: datetime = Field(..., description="Data/hora de captura em UTC")
    source_url: HttpUrl | str
    body_text: str = Field(..., description="Texto integral normalizado em UTF-8 NFC")
    content_hash: str = Field(..., min_length=8, max_length=64)
    sector_tags: list[str] = Field(default_factory=list)
    needs_ocr: bool = False
