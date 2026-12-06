-- 1. Aderência ao SLA p95 nos últimos 7 dias
SELECT
  s.slug,
  s.sla_minutes,
  COUNT(d.id) AS total_docs,
  ROUND(
    PERCENTILE_CONT(0.95) WITHIN GROUP (
      ORDER BY EXTRACT(EPOCH FROM (d.collected_at - d.published_at)) / 60.0
    )::numeric, 1
  ) AS p95_delay_min
FROM sources s
JOIN documents d ON d.source_id = s.id
WHERE d.published_at >= NOW() - INTERVAL '7 days'
GROUP BY s.slug, s.sla_minutes
ORDER BY p95_delay_min DESC;

-- 2. Duplicidade por content_hash nas últimas 48h
SELECT
  s.slug,
  d.content_hash,
  COUNT(*) AS occurrences,
  ARRAY_AGG(d.external_id ORDER BY d.collected_at) AS ids
FROM documents d
JOIN sources s ON s.id = d.source_id
WHERE d.collected_at >= NOW() - INTERVAL '48 hours'
GROUP BY s.slug, d.content_hash
HAVING COUNT(*) > 1;
