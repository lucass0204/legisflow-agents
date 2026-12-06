"""Coletor gerado por agente para Consultas Públicas da ANVISA."""
from bs4 import BeautifulSoup
from legisflow.normalizer import clean_text, parse_br_datetime


class AnvisaConsultasCollector:
    source_slug = "anvisa_consultas_publicas"
    base_url = "https://antigo.anvisa.gov.br/consultas-publicas"
    sla_minutes = 120

    def parse_listing(self, html: str) -> list[dict]:
        soup = BeautifulSoup(html, "html.parser")
        rows = []
        for row in soup.select("table.consultas tbody tr"):
            cols = [c.get_text(" ", strip=True) for c in row.select("td")]
            if len(cols) >= 4:
                rows.append({
                    "external_id": f"anvisa-cp:{cols[0]}",
                    "title": clean_text(cols[1]),
                    "published_at": parse_br_datetime(cols[2]).isoformat(),
                    "deadline": cols[3],
                })
        return rows