"""Coletor de proposições da ALESP."""
from bs4 import BeautifulSoup
from legisflow.normalizer import clean_text


class AlespCollector:
    source_slug = "alesp_diario_legislativo"
    base_url = "https://www.al.sp.gov.br/alesp/pesquisa-proposicoes/"
    sla_minutes = 90

    def extract_cards(self, html: str) -> list[dict]:
        soup = BeautifulSoup(html, "html.parser")
        return [
            {"title": clean_text(el.get_text(" ", strip=True))}
            for el in soup.select("table.tabela tbody tr td a")
        ]