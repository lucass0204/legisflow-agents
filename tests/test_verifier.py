from datetime import datetime, timedelta, timezone
from legisflow.models import CanonicalDocument
from legisflow.normalizer import compute_content_hash
from legisflow.verifier import QualityThresholds, evaluate_batch


def _make_doc(**overrides) -> CanonicalDocument:
    now = datetime(2026, 12, 6, 13, 0, tzinfo=timezone.utc)
    pub = overrides.pop("published_at", now - timedelta(minutes=15))
    title = overrides.pop("title", "Resolução RDC nº 914/2026")
    body = overrides.pop(
        "body_text",
        "Dispõe sobre critérios atualizados de rastreabilidade e rotulagem eletrônica "
        "para dispositivos médicos comercializados em território nacional.",
    )
    return CanonicalDocument(
        source_slug="dou_secao_1",
        external_id=overrides.pop("external_id", "DOU-001"),
        title=title,
        document_type="Resolução",
        organ="ANVISA",
        published_at=pub,
        collected_at=overrides.pop("collected_at", now),
        source_url="https://www.in.gov.br/web/dou/-/rdc-914",
        body_text=body,
        content_hash=overrides.pop("content_hash", compute_content_hash(title, pub, body)),
    )


def test_clean_batch_passes_gate():
    report = evaluate_batch([_make_doc()], QualityThresholds(max_sla_delay_minutes=30))
    assert report.gate_passed is True
    assert report.completeness_pct == 100.0
    assert report.duplicate_count == 0


def test_duplicate_hash_fails_gate():
    doc_a = _make_doc(external_id="DOU-001")
    doc_b = _make_doc(external_id="DOU-002")  # mesmo texto -> mesmo hash
    report = evaluate_batch([doc_a, doc_b], QualityThresholds(max_duplicate_pct=5.0))
    assert report.gate_passed is False
    assert report.duplicate_count == 1


def test_sla_breach_fails_gate():
    now = datetime(2026, 12, 6, 13, 0, tzinfo=timezone.utc)
    late_doc = _make_doc(published_at=now - timedelta(minutes=95), collected_at=now)
    report = evaluate_batch([late_doc], QualityThresholds(max_sla_delay_minutes=60))
    assert report.gate_passed is False
    assert report.sla_breach_count == 1


def test_mojibake_fails_text_quality():
    broken = _make_doc(title="ResoluÃ§Ã£o Normativa ï¿½")
    report = evaluate_batch([broken])
    assert report.gate_passed is False
    assert report.mojibake_count == 1
