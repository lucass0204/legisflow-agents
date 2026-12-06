# Skill: Diagnóstico de Mudança de Formato (Layout Drift)

## Gatilhos
- Queda > 40% no volume diário comparado à mediana dos últimos 14 dias úteis.
- Completude de `title`, `published_at` ou `body_text` abaixo de 95%.
- HTTP 403/404/500 persistente por mais de 2 ciclos consecutivos.

## Diagnóstico em 4 etapas
1. Comparar snapshot HTML/JSON atual com o último snapshot aprovado (golden fixture em `tests/fixtures/`).
2. Classificar a causa raiz:
   - `selector_change`: classe CSS ou estrutura DOM alterada.
   - `schema_change`: campo renomeado ou tipo alterado em API JSON.
   - `date_format_change`: alteração de fuso horário ou máscara de data.
   - `anti_bot_or_block`: mudança de cabeçalho, WAF ou redirecionamento.
3. Atualizar o seletor ou mapeamento mantendo compatibilidade retroativa com a fixture anterior quando possível.
4. Adicionar o novo HTML/JSON como caso de regressão em `tests/fixtures/` e abrir PR com o relatório do `verifier.py`.
