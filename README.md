# legisflow-agents

Framework enxuto e reproduzível de **artefatos para agentes de IA (Skills)**, **scripts de verificação pré-produção** e **monitoramento de SLA** para coleta de dados públicos governamentais brasileiros (DOU, Câmara dos Deputados, Senado Federal, Assembleias, Agências Reguladoras e SEI).

> **Ideia central:** em vez de escrever cada robô de coleta manualmente do zero, mantemos *skills* versionadas em Markdown que ensinam agentes de IA a inspecionar uma URL, gerar um coletor Python idempotente, padronizar documentos (HTML, PDF e API REST) para um contrato canônico e provar via `pytest` que a coleta atende aos critérios de qualidade antes da revisão humana e ida para produção.

## Arquitetura do fluxo

```text
URL pública + skills/*.md
        │
        ▼
 [Descoberta por Agente] ──► Gera coletor Python + mapeamento de campos
        │
        ▼
 [Normalização Canônica] ──► CanonicalDocument (UTF-8 NFC, ISO-8601 UTC, SHA-256)
        │
        ▼
 [Quality Gate (verifier)] ──► Completude >= 95% | Duplicidade <= 5% | SLA p95 | Texto limpo
        │
        ▼
 [Revisão Humana / PR] ────► Checklist de idempotência, rate limit e segredos
        │
        ▼
 [PostgreSQL / Fila IA] ───► Base pronta para classificação, resumo e conexão entre atos
```

## Fontes configuradas (6)

| Fonte | Categoria | Formato | SLA | Status |
| --- | --- | --- | ---: | --- |
| Diário Oficial da União (Seção 1) | Diário Oficial | HTML | 60 min | Em produção |
| Câmara dos Deputados — Proposições | Casa Legislativa | API REST | 30 min | Em produção |
| Senado Federal — Matérias Legislativas | Casa Legislativa | API REST | 30 min | Em produção |
| ANVISA — Consultas Públicas | Agência Reguladora | HTML | 120 min | Em revisão |
| SEI — Despachos Públicos (Fazenda) | SEI / Processo | PDF | 180 min | Atenção |
| ALESP — Proposições Estaduais (SP) | Casa Legislativa | HTML | 90 min | Em produção |

## Estrutura do repositório

- `skills/` — instruções passo a passo versionadas consumidas por agentes de IA.
- `src/legisflow/models.py` — contrato canônico com Pydantic v2.
- `src/legisflow/normalizer.py` — limpeza de HTML, datas pt-BR, deshifenização de PDF e detecção de mojibake.
- `src/legisflow/verifier.py` — portão de qualidade (completude, duplicidade por ID/hash, SLA p95 e qualidade textual).
- `src/legisflow/collectors/` — coletores gerados e revisados para API REST, HTML e PDF.
- `src/legisflow/cli.py` — CLI local para rodar verificação e emitir relatório em JSON.
- `sql/schema.sql` e `sql/quality_checks.sql` — modelagem relacional e consultas de SLA, duplicidade e *layout drift*.
- `tests/` — suíte `pytest` com testes de regressão e injeção de falhas.
- `docs/adr/` — registros de decisões técnicas (*Architecture Decision Records*).

## Como executar localmente

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Rodar a suíte de verificação
pytest -v

# Validar um lote de exemplo via CLI
legisflow-verify --sla 30 --sample data/sample_camara.json
```

## Docker

```bash
docker build -t legisflow-agents .
docker run --rm legisflow-agents
```

## Decisões técnicas e boas práticas
- **Idempotência garantida por banco e código:** `UNIQUE (source_id, external_id)` + índice em `content_hash`.
- **Segurança em requisições HTTP:** validação de esquema `http/https`, timeout explícito, `follow_redirects=False` e bloqueio de endereços privados.
- **Qualidade antes de IA:** somente documentos com `gate_passed = TRUE` entram na fila de classificação e resumo por LLM.
