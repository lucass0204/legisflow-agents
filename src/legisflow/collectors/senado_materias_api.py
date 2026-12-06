"""Coletor de matérias atualizadas do Senado Federal."""
import httpx
from legisflow.normalizer import ensure_list


class SenadoMateriasCollector:
    source_slug = "senado_materias_api"
    base_url = "https://legis.senado.leg.br/dadosabertos/materia/atualizadas"
    sla_minutes = 30

    def fetch_updates(self, num_dias: int = 1) -> list[dict]:
        resp = httpx.get(
            self.base_url,
            params={"numdias": num_dias},
            headers={"Accept": "application/json"},
            timeout=15.0,
        )
        resp.raise_for_status()
        root = resp.json().get("ListaMateriasAtualizadas", {})
        return ensure_list(root.get("Materias", {}).get("Materia"))