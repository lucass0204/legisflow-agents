"""Coletor da API REST Dados Abertos da Câmara dos Deputados."""
import httpx


class CamaraProposicoesCollector:
    source_slug = "camara_proposicoes_api"
    base_url = "https://dadosabertos.camara.leg.br/api/v2/proposicoes"
    sla_minutes = 30

    def fetch_page(self, start_date: str, page: int = 1) -> list[dict]:
        resp = httpx.get(
            self.base_url,
            params={
                "dataInicio": start_date,
                "siglaTipo": ["PL", "PLP", "PEC", "MPV"],
                "itens": 100,
                "pagina": page,
                "ordem": "DESC",
                "ordenarPor": "id",
            },
            headers={"Accept": "application/json", "User-Agent": "LegisFlowBot/1.0"},
            timeout=15.0,
        )
        resp.raise_for_status()
        return resp.json().get("dados", [])