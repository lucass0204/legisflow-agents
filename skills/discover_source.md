# Skill: Descoberta e Registro de Fonte Pública

## Objetivo
Receber uma URL pública governamental (diário oficial, casa legislativa, agência reguladora, SEI ou imprensa), identificar o mecanismo de coleta mais estável e produzir:
1. Coletor Python idempotente compatível com `CanonicalDocument`.
2. Script de verificação `pytest` com metas de completude, duplicidade, SLA e qualidade textual.
3. Registro técnico de riscos e estratégia de paginação.

## Passo a passo obrigatório
1. **Preferir dados estruturados**: antes de raspar HTML, verifique se o portal expõe API REST oficial (`/api/v2`, Swagger/OpenAPI), feed RSS/Atom ou JSON embutido em `<script type="application/json">`.
2. **Validar estabilidade de URL e paginação**: documente se a fonte pagina por cursor, número de página ou intervalo de datas em fuso `America/Sao_Paulo`.
3. **Respeitar o contrato canônico**: todo documento deve mapear `external_id`, `title`, `document_type`, `organ`, `published_at` (ISO-8601 UTC), `collected_at`, `source_url`, `body_text` e `content_hash` (SHA-256).
4. **Garantir idempotência**: reexecutar a coleta no mesmo intervalo nunca pode duplicar linhas no banco.
5. **Segurança e cortesia**: definir `timeout <= 15s`, `User-Agent` identificável, backoff exponencial para HTTP 429/5xx e nunca incluir credenciais no código.

## Critérios de bloqueio (não promover para produção)
- Completude dos campos obrigatórios abaixo de 95%.
- Taxa de duplicidade acima de 5% no lote de amostra.
- Atraso p95 superior ao SLA acordado com o cliente (ex.: 30 min Congresso, 60 min DOU).
- Presença de mojibake (`Ã§`, `Ã£`, `ï¿½`) ou tags HTML residuais em `body_text`.
