"""Script de verificação pré-produção para coletores gerados por agentes."""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Sequence
from .models import CanonicalDocument
from .normalizer import has_mojibake

REQUIRED_STR_FIELDS = ("external_id", "title", "document_type", "organ", "body_text")
RESIDUAL_HTML_RE = re.compile(r"</?(div|span|p|table|tr|td|script|style|a|h[1-6])[\s>]", re.I)


@dataclass(frozen=True)
class QualityThresholds:
    min_completeness_pct: float = 95.0
    max_duplicate_pct: float = 5.0
    max_sla_delay_minutes: int = 60
    min_text_quality_pct: float = 90.0
    min_body_chars: int = 100


@dataclass
class QualityReport:
    total_documents: int
    completeness_pct: float
    duplicate_count: int
    duplicate_pct: float
    p95_delay_minutes: float
    sla_breach_count: int
    text_quality_pct: float
    mojibake_count: int
    html_residue_count: int
    low_density_count: int
    gate_passed: bool
    failures: list[str] = field(default_factory=list)

    def summary(self) -> str:
        status = "APROVADO" if self.gate_passed else "REPROVADO"
        lines = [
            f"[{status}] {self.total_documents} doc(s) avaliados",
            f"  Completude: {self.completeness_pct:.1f}%",
            f"  Duplicidade: {self.duplicate_pct:.1f}% ({self.duplicate_count})",
            f"  Atraso p95: {self.p95_delay_minutes:.1f} min (violações: {self.sla_breach_count})",
            f"  Qualidade textual: {self.text_quality_pct:.1f}%",
        ]
        if self.failures:
            lines.append("  Motivos: " + " | ".join(self.failures))
        return "\n".join(lines)


def _percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, math.ceil((p / 100.0) * len(ordered)) - 1))
    return ordered[idx]


def evaluate_batch(
    documents: Sequence[CanonicalDocument],
    thresholds: QualityThresholds | None = None,
) -> QualityReport:
    rules = thresholds or QualityThresholds()
    if not documents:
        return QualityReport(
            total_documents=0,
            completeness_pct=0.0,
            duplicate_count=0,
            duplicate_pct=0.0,
            p95_delay_minutes=0.0,
            sla_breach_count=0,
            text_quality_pct=0.0,
            mojibake_count=0,
            html_residue_count=0,
            low_density_count=0,
            gate_passed=False,
            failures=["Lote vazio retornado pelo coletor."],
        )

    total_fields = 0
    filled_fields = 0
    seen_ids: set[str] = set()
    seen_hashes: set[str] = set()
    duplicate_count = 0
    delays: list[float] = []
    sla_breach_count = 0
    mojibake_count = 0
    html_residue_count = 0
    low_density_count = 0
    clean_text_docs = 0

    for doc in documents:
        for field_name in REQUIRED_STR_FIELDS:
            total_fields += 1
            if str(getattr(doc, field_name, "")).strip():
                filled_fields += 1

        ext_key = doc.external_id.strip().lower()
        is_dup = ext_key in seen_ids or doc.content_hash in seen_hashes
        if is_dup:
            duplicate_count += 1
        seen_ids.add(ext_key)
        seen_hashes.add(doc.content_hash)

        delay_min = max(0.0, (doc.collected_at - doc.published_at).total_seconds() / 60.0)
        delays.append(delay_min)
        if delay_min > rules.max_sla_delay_minutes:
            sla_breach_count += 1

        bad_enc = has_mojibake(doc.body_text) or has_mojibake(doc.title)
        bad_html = bool(RESIDUAL_HTML_RE.search(doc.body_text))
        too_short = len(doc.body_text.strip()) < rules.min_body_chars

        mojibake_count += int(bad_enc)
        html_residue_count += int(bad_html)
        low_density_count += int(too_short)
        if not (bad_enc or bad_html or too_short):
            clean_text_docs += 1

    completeness_pct = round((filled_fields / total_fields) * 100.0, 1)
    duplicate_pct = round((duplicate_count / len(documents)) * 100.0, 1)
    p95_delay = round(_percentile(delays, 95.0), 1)
    text_quality_pct = round((clean_text_docs / len(documents)) * 100.0, 1)

    failures: list[str] = []
    if completeness_pct < rules.min_completeness_pct:
        failures.append(f"Completude {completeness_pct}% < {rules.min_completeness_pct}%")
    if duplicate_pct > rules.max_duplicate_pct:
        failures.append(f"Duplicidade {duplicate_pct}% > {rules.max_duplicate_pct}%")
    if sla_breach_count > 0 or p95_delay > rules.max_sla_delay_minutes:
        failures.append(f"SLA p95 {p95_delay}m > {rules.max_sla_delay_minutes}m")
    if text_quality_pct < rules.min_text_quality_pct:
        failures.append(f"Texto limpo {text_quality_pct}% < {rules.min_text_quality_pct}%")

    return QualityReport(
        total_documents=len(documents),
        completeness_pct=completeness_pct,
        duplicate_count=duplicate_count,
        duplicate_pct=duplicate_pct,
        p95_delay_minutes=p95_delay,
        sla_breach_count=sla_breach_count,
        text_quality_pct=text_quality_pct,
        mojibake_count=mojibake_count,
        html_residue_count=html_residue_count,
        low_density_count=low_density_count,
        gate_passed=len(failures) == 0,
        failures=failures,
    )
