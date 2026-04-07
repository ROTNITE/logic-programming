from __future__ import annotations

import csv
import json
from pathlib import Path

from diagnosis_engine import run_batch_experiment


def main() -> None:
    result = run_batch_experiment(n_cases=300, seed=27)
    root = Path(__file__).resolve().parent
    artifacts = root / 'artifacts'
    artifacts.mkdir(exist_ok=True)

    with open(artifacts / 'experiment_summary.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    with open(artifacts / 'comparison_metrics.csv', 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['metric', 'Probabilistic', 'ASP-like'])
        writer.writerow(['accuracy', result['accuracy']['Probabilistic'], result['accuracy']['ASP-like']])
        writer.writerow(['avg_time_ms', result['avg_time_ms']['Probabilistic'], result['avg_time_ms']['ASP-like']])
        writer.writerow([
            'avg_explanation_length_chars',
            result['avg_explanation_length_chars']['Probabilistic'],
            result['avg_explanation_length_chars']['ASP-like'],
        ])

    print('=== Comparison summary ===')
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"Saved artifacts to: {artifacts}")


if __name__ == '__main__':
    main()
