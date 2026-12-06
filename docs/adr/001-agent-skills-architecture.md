# ADR 001 — Coleta Orientada a Skills de Agentes com Quality Gate Determinístico

- **Status:** Aceito
- **Data:** 2026-12-06

## Contexto
Fontes governamentais (diários oficiais, casas legislativas, agências e SEI) possuem formatos heterogêneos e mudam de estrutura sem aviso. Manter centenas de robôs escritos manualmente gera alto custo operacional e risco de quebra de SLA.

## Decisão
Separar claramente duas responsabilidades:
1. **Conhecimento declarativo (`skills/*.md`):** descreve como descobrir endpoints, normalizar datas, tratar PDFs e diagnosticar *layout drift*. Evolui como código sob revisão em Git.
2. **Verificação determinística (`legisflow/verifier.py`):** agentes propõem código, mas a aprovação depende de métricas objetivas (completude, duplicidade, atraso p95 e integridade textual) somadas à revisão humana de segurança e idempotência.

## Consequências
- **Positivas:** onboarding de novas fontes mais rápido, menos regressões silenciosas, rastreabilidade de decisões e base limpa para classificação/resumo por IA.
- **Trade-offs:** exige disciplina para manter *golden fixtures* atualizadas sempre que uma fonte alterar o layout.
