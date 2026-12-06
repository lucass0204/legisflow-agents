"""Coletor do Diário Oficial da União — Seção 1."""
from datetime import datetime, timezone
import hashlib
from bs4 import BeautifulSoup
from legisflow.models import CanonicalDocument
from legisflow.normalizer import clean_text, parse_br_datetime


class DouSecao1Collector:
    source_slug = "dou_secao_1"
    base_url = "https://www.in.gov.br/leiturajornal"
    sla_minutes = 60

    def parse_article(self, html: str, url: str) -> CanonicalDocument:
        soup = BeautifulSoup(html, "html.parser")
        title = clean_text(soup.select_one("p.identifica, h1").get_text(" ", strip=True))
        organ = clean_text(soup.select_one("span.orgao-dou-data").get_text(" ", strip=True))
        pub_raw = soup.select_one("span.publicado-dou-data").get_text(strip=True)
        paragraphs = [p.get_text(" ", strip=True) for p in soup.select("div.texto-dou p")]
        body = clean_text("\n".join(paragraphs))
        published_at = parse_br_datetime(pub_raw)
        digest = hashlib.sha256(f"{title}|{published_at.isoformat()}|{body}".encode("utf-8")).hexdigest()[:16]
        return CanonicalDocument(
            source_slug=self.source_slug,
            external_id=f"dou:{digest}",
            title=title,
            document_type="Ato Normativo",
            organ=organ,
            published_at=published_at,
            collected_at=datetime.now(timezone.utc),
            source_url=url,
            body_text=body,
            content_hash=digest,
        )