# Skill: Portão de Verificação Pré-Produção

## Princípio
Nenhum código gerado por agente vai para produção sem:
1. Passar integralmente pelo `legisflow.verifier` com dados reais ou fixture validada.
2. Passar pela revisão humana de 5 itens (idempotência, rate limit, deduplicação, UTF-8 e segredos).

## Métricas avaliadas
| Dimensão | Métrica | Meta padrão |
| --- | --- | --- |
| Completude | Campos obrigatórios preenchidos | >= 95% |
| Duplicidade | Repetições por `external_id` ou `content_hash` | <= 5% |
| Atraso / SLA | Percentil 95 de `collected_at - published_at` | <= SLA da fonte |
| Texto extraído | Sem mojibake, sem HTML residual, >= 100 chars | >= 90% |

## Preparação para o time de IA
Confirmar que `body_text` preserva títulos de artigos, parágrafos e referências normativas (ex.: "Lei nº 14.133/2021") para indexação semântica, classificação setorial e resumo executivo.
