"""CLI de verificação de lotes coletados."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from .models import CanonicalDocument
from .verifier import QualityThresholds, evaluate_batch


def main() -> None:
    parser = argparse.ArgumentParser(description="Executa o quality gate LegisFlow em um lote JSON.")
    parser.add_argument("--sample", required=True, help="Caminho para arquivo JSON com documentos.")
    parser.add_argument("--sla", type=int, default=60, help="SLA alvo da fonte em minutos.")
    args = parser.parse_args()

    raw_items = json.loads(Path(args.sample).read_text(encoding="utf-8"))
    docs = [CanonicalDocument.model_validate(item) for item in raw_items]
    report = evaluate_batch(docs, QualityThresholds(max_sla_delay_minutes=args.sla))
    print(report.summary())
    sys.exit(0 if report.gate_passed else 1)


if __name__ == "__main__":
    main()
