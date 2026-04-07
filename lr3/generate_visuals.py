from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import networkx as nx

from diagnosis_engine import asp_diagnose, probabilistic_diagnose, run_batch_experiment
from tests import TEST_CASES

plt.rcParams['font.family'] = 'DejaVu Sans'


def save_accuracy_chart(result: dict, out: Path) -> None:
    methods = list(result['accuracy'].keys())
    values = [result['accuracy'][m] for m in methods]
    fig, ax = plt.subplots(figsize=(6.5, 4.0))
    ax.bar(methods, values)
    ax.set_ylim(0, 1.0)
    ax.set_title('Точность диагностики на 300 сценариях')
    ax.set_ylabel('Accuracy')
    for i, v in enumerate(values):
        ax.text(i, v + 0.02, f'{v:.3f}', ha='center', va='bottom')
    fig.tight_layout()
    fig.savefig(out, dpi=180)
    plt.close(fig)


def save_runtime_chart(result: dict, out: Path) -> None:
    methods = list(result['avg_time_ms'].keys())
    values = [result['avg_time_ms'][m] for m in methods]
    fig, ax = plt.subplots(figsize=(6.5, 4.0))
    ax.bar(methods, values)
    ax.set_title('Среднее время вывода')
    ax.set_ylabel('ms')
    for i, v in enumerate(values):
        ax.text(i, v + max(values) * 0.05, f'{v:.4f}', ha='center', va='bottom')
    fig.tight_layout()
    fig.savefig(out, dpi=180)
    plt.close(fig)


def save_explanation_chart(result: dict, out: Path) -> None:
    methods = list(result['avg_explanation_length_chars'].keys())
    values = [result['avg_explanation_length_chars'][m] for m in methods]
    fig, ax = plt.subplots(figsize=(6.5, 4.0))
    ax.bar(methods, values)
    ax.set_title('Средняя длина объяснения')
    ax.set_ylabel('символы')
    for i, v in enumerate(values):
        ax.text(i, v + max(values) * 0.03, f'{v:.1f}', ha='center', va='bottom')
    fig.tight_layout()
    fig.savefig(out, dpi=180)
    plt.close(fig)


def save_inference_graph(out: Path) -> None:
    _, _, observations = TEST_CASES[2]  # lidar case
    prob = probabilistic_diagnose(observations)
    asp = asp_diagnose(observations)

    g = nx.DiGraph()
    g.add_node('case', label='Сценарий\ncase_3_lidar')
    observed = [k for k, v in observations.items() if v]
    for symptom in observed:
        g.add_node(symptom, label=symptom)
        g.add_edge('case', symptom)

    best_prob = prob.selected[0]
    prob_node = 'prob_result'
    asp_fault = asp.selected[0]
    asp_node = 'asp_result'
    g.add_node(prob_node, label=f'ProbLog-like\n{best_prob}\nP={prob.raw_scores[best_prob]:.3f}')
    for symptom in observed[:3]:
        g.add_edge(symptom, prob_node)

    g.add_node(asp_node, label=f'ASP\n{asp_fault}\nsupport={asp.raw_scores[asp_fault]:.1f}')
    for symptom in observed:
        g.add_edge(symptom, asp_node)

    g.add_node('action', label='Действие\nswitch_to_backup_lidar')
    g.add_edge(prob_node, 'action')
    g.add_edge(asp_node, 'action')

    pos = {
        'case': (0.0, 1.0),
        observed[0]: (-1.3, 0.25),
        observed[1]: (0.0, 0.25),
        observed[2]: (1.3, 0.25),
        prob_node: (-0.8, -0.55),
        asp_node: (0.8, -0.55),
        'action': (0.0, -1.3),
    }

    fig, ax = plt.subplots(figsize=(8.5, 6.0))
    nx.draw_networkx_nodes(g, pos, ax=ax, node_size=2800)
    nx.draw_networkx_edges(g, pos, ax=ax, arrows=True, arrowstyle='-|>', arrowsize=18)
    labels = {n: g.nodes[n]['label'] for n in g.nodes}
    nx.draw_networkx_labels(g, pos, labels=labels, font_size=9, ax=ax)
    ax.set_title('Граф вывода для сценария отказа лидара')
    ax.axis('off')
    fig.tight_layout()
    fig.savefig(out, dpi=180)
    plt.close(fig)


def save_decision_tree(out: Path) -> None:
    fig, ax = plt.subplots(figsize=(9.0, 6.0))
    ax.axis('off')

    nodes = {
        'root': (0.5, 0.92, 'Есть ли packet_loss_high и latency_high?'),
        'comm': (0.17, 0.62, 'Да -> communication_fault'),
        'q1': (0.5, 0.62, 'Есть ли battery_voltage_low\nи charging_current_zero?'),
        'battery': (0.12, 0.28, 'Да -> battery_degradation'),
        'q2': (0.5, 0.28, 'Есть ли lidar_dropout\nи pointcloud_sparse?'),
        'lidar': (0.82, 0.62, 'Да -> lidar_failure'),
        'q3': (0.82, 0.28, 'Есть ли odometry_drift_high\nи gps_signal_lost?'),
        'loc': (0.62, 0.06, 'Да -> localization_fault'),
        'motor': (0.90, 0.06, 'Иначе -> motor/cooling branch'),
    }

    for key, (x, y, text) in nodes.items():
        ax.text(x, y, text, ha='center', va='center', bbox=dict(boxstyle='round,pad=0.4', fc='white'))

    edges = [
        ('root', 'comm', 'да'),
        ('root', 'q1', 'нет'),
        ('q1', 'battery', 'да'),
        ('q1', 'q2', 'нет'),
        ('q2', 'lidar', 'да'),
        ('q2', 'q3', 'нет'),
        ('q3', 'loc', 'да'),
        ('q3', 'motor', 'нет'),
    ]

    for src, dst, label in edges:
        x1, y1, _ = nodes[src]
        x2, y2, _ = nodes[dst]
        ax.annotate('', xy=(x2, y2 + 0.04), xytext=(x1, y1 - 0.04), arrowprops=dict(arrowstyle='->'))
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.03, label, ha='center', va='center')

    ax.set_title('Упрощённое дерево решений для быстрой диагностики')
    fig.tight_layout()
    fig.savefig(out, dpi=180)
    plt.close(fig)


def main() -> None:
    root = Path(__file__).resolve().parent
    artifacts = root / 'artifacts'
    artifacts.mkdir(exist_ok=True)
    result = run_batch_experiment(n_cases=300, seed=27)
    with open(artifacts / 'experiment_summary.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    save_accuracy_chart(result, artifacts / 'accuracy_chart.png')
    save_runtime_chart(result, artifacts / 'runtime_chart.png')
    save_explanation_chart(result, artifacts / 'explanation_chart.png')
    save_inference_graph(artifacts / 'inference_graph_case3.png')
    save_decision_tree(artifacts / 'decision_tree.png')
    print(f'Generated visual artifacts in {artifacts}')


if __name__ == '__main__':
    main()
