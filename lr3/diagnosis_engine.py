from __future__ import annotations

import math
import random
import statistics
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

SYMPTOMS: List[str] = [
    'battery_voltage_low',
    'battery_temp_high',
    'charging_current_zero',
    'motor_current_left_high',
    'motor_current_right_high',
    'wheel_speed_left_zero',
    'wheel_speed_right_zero',
    'imu_vibration_high',
    'lidar_dropout',
    'pointcloud_sparse',
    'packet_loss_high',
    'latency_high',
    'cpu_temp_high',
    'odometry_drift_high',
    'gps_signal_lost',
    'fan_rpm_low',
]

ACTIONS: Dict[str, str] = {
    'battery_degradation': 'stop_and_dock',
    'left_motor_jam': 'inspect_left_motor',
    'right_motor_jam': 'inspect_right_motor',
    'lidar_failure': 'switch_to_backup_lidar',
    'communication_fault': 'restart_radio_link',
    'cooling_failure': 'enter_cooldown_mode',
    'localization_fault': 'recalibrate_localization',
}

PRIORS: Dict[str, float] = {
    'battery_degradation': 0.15,
    'left_motor_jam': 0.14,
    'right_motor_jam': 0.14,
    'lidar_failure': 0.13,
    'communication_fault': 0.14,
    'cooling_failure': 0.14,
    'localization_fault': 0.16,
}

# P(symptom=True | fault)
LIKELIHOODS: Dict[str, Dict[str, float]] = {
    'battery_degradation': {
        'battery_voltage_low': 0.92,
        'battery_temp_high': 0.56,
        'charging_current_zero': 0.77,
    },
    'left_motor_jam': {
        'motor_current_left_high': 0.93,
        'wheel_speed_left_zero': 0.89,
        'imu_vibration_high': 0.62,
        'odometry_drift_high': 0.66,
    },
    'right_motor_jam': {
        'motor_current_right_high': 0.93,
        'wheel_speed_right_zero': 0.89,
        'imu_vibration_high': 0.61,
        'odometry_drift_high': 0.66,
    },
    'lidar_failure': {
        'lidar_dropout': 0.94,
        'pointcloud_sparse': 0.87,
        'odometry_drift_high': 0.52,
    },
    'communication_fault': {
        'packet_loss_high': 0.90,
        'latency_high': 0.86,
        'gps_signal_lost': 0.41,
    },
    'cooling_failure': {
        'cpu_temp_high': 0.92,
        'fan_rpm_low': 0.88,
        'battery_temp_high': 0.49,
    },
    'localization_fault': {
        'odometry_drift_high': 0.92,
        'gps_signal_lost': 0.74,
        'pointcloud_sparse': 0.35,
    },
}

FALSE_POSITIVE_BASE = 0.04
MISSING_RATE_DEFAULT = 0.14
NOISE_SCALE_DEFAULT = 0.07

CONFLICT_GROUPS: List[Tuple[str, ...]] = [
    ('left_motor_jam', 'right_motor_jam'),
    ('lidar_failure', 'localization_fault'),
    ('battery_degradation', 'cooling_failure'),
]

DESCRIPTION: Dict[str, str] = {
    'battery_degradation': 'деградация или глубокий разряд аккумулятора',
    'left_motor_jam': 'заклинивание левого привода',
    'right_motor_jam': 'заклинивание правого привода',
    'lidar_failure': 'отказ лидара',
    'communication_fault': 'сбой радиоканала или бортовой связи',
    'cooling_failure': 'неисправность системы охлаждения',
    'localization_fault': 'сбой локализации и одометрии',
}


@dataclass
class DiagnosisResult:
    method: str
    ranking: List[Tuple[str, float]]
    selected: List[str]
    action: str
    explanation: List[str] = field(default_factory=list)
    raw_scores: Dict[str, float] = field(default_factory=dict)
    elapsed_ms: float = 0.0


@dataclass
class CycleRecord:
    iteration: int
    true_fault: str
    observations: Dict[str, Optional[bool]]
    probabilistic: DiagnosisResult
    asp: DiagnosisResult
    selected_action: str


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def simulate_observations(
    true_fault: str,
    rng: random.Random,
    *,
    missing_rate: float = MISSING_RATE_DEFAULT,
    noise_scale: float = NOISE_SCALE_DEFAULT,
) -> Dict[str, Optional[bool]]:
    obs: Dict[str, Optional[bool]] = {}
    fault_profile = LIKELIHOODS[true_fault]
    for symptom in SYMPTOMS:
        if rng.random() < missing_rate:
            obs[symptom] = None
            continue
        base = fault_profile.get(symptom, FALSE_POSITIVE_BASE)
        noisy = _clamp(base + rng.uniform(-noise_scale, noise_scale), 0.01, 0.99)
        obs[symptom] = rng.random() < noisy

    # Add structured contradictions to stress ASP conflict resolution.
    if true_fault == 'localization_fault' and obs.get('lidar_dropout') is None:
        obs['lidar_dropout'] = False
    if true_fault == 'communication_fault' and obs.get('pointcloud_sparse') is None:
        obs['pointcloud_sparse'] = False
    if true_fault == 'battery_degradation' and obs.get('cpu_temp_high') is None:
        obs['cpu_temp_high'] = False
    return obs


def probabilistic_diagnose(observations: Dict[str, Optional[bool]]) -> DiagnosisResult:
    start = time.perf_counter()
    raw: Dict[str, float] = {}
    traces: Dict[str, List[Tuple[str, float, bool]]] = {}
    for fault, prior in PRIORS.items():
        score = math.log(prior)
        local_trace: List[Tuple[str, float, bool]] = []
        for symptom in SYMPTOMS:
            obs = observations[symptom]
            if obs is None:
                continue
            p = LIKELIHOODS[fault].get(symptom, FALSE_POSITIVE_BASE)
            term = math.log(p if obs else (1.0 - p))
            score += term
            if obs:
                local_trace.append((symptom, term, True))
            elif symptom in LIKELIHOODS[fault]:
                local_trace.append((symptom, term, False))
        raw[fault] = score
        traces[fault] = local_trace

    m = max(raw.values())
    exp_scores = {fault: math.exp(score - m) for fault, score in raw.items()}
    z = sum(exp_scores.values())
    posterior = {fault: val / z for fault, val in exp_scores.items()}
    ranking = sorted(posterior.items(), key=lambda x: x[1], reverse=True)
    best_fault, best_prob = ranking[0]

    positive_causes = sorted(
        [
            (symptom, LIKELIHOODS[best_fault].get(symptom, FALSE_POSITIVE_BASE))
            for symptom, _, is_positive in traces[best_fault]
            if is_positive
        ],
        key=lambda x: x[1],
        reverse=True,
    )[:4]
    negative_causes = sorted(
        [
            (symptom, LIKELIHOODS[best_fault].get(symptom, FALSE_POSITIVE_BASE))
            for symptom, _, is_positive in traces[best_fault]
            if not is_positive
        ],
        key=lambda x: x[1],
        reverse=True,
    )[:2]
    explanation: List[str] = [
        f'Наиболее вероятный диагноз: {best_fault} (P={best_prob:.3f}).',
        'Ключевые подтверждающие признаки: ' + ', '.join(
            f'{symptom} (p={likelihood:.2f})' for symptom, likelihood in positive_causes
        )
        if positive_causes
        else 'Подтверждающие признаки отсутствуют.',
    ]
    if negative_causes:
        explanation.append(
            'Ослабляющие признаки: ' + ', '.join(
                f'{symptom} ожидался с p={likelihood:.2f}, но не наблюдался'
                for symptom, likelihood in negative_causes
            )
        )

    elapsed = (time.perf_counter() - start) * 1000.0
    return DiagnosisResult(
        method='Probabilistic',
        ranking=ranking,
        selected=[best_fault],
        action=ACTIONS[best_fault],
        explanation=explanation,
        raw_scores=posterior,
        elapsed_ms=elapsed,
    )


ASP_RULES: Dict[str, List[Dict[str, object]]] = {
    'battery_degradation': [
        {
            'name': 'r_battery_main',
            'if_true': ['battery_voltage_low', 'charging_current_zero'],
            'if_false': [],
            'support': 4,
        },
        {
            'name': 'r_battery_temp',
            'if_true': ['battery_voltage_low', 'battery_temp_high'],
            'if_false': ['cpu_temp_high'],
            'support': 2,
        },
    ],
    'left_motor_jam': [
        {
            'name': 'r_left_motor_main',
            'if_true': ['motor_current_left_high', 'wheel_speed_left_zero'],
            'if_false': ['packet_loss_high'],
            'support': 4,
        },
        {
            'name': 'r_left_motor_vibration',
            'if_true': ['motor_current_left_high', 'imu_vibration_high'],
            'if_false': [],
            'support': 2,
        },
    ],
    'right_motor_jam': [
        {
            'name': 'r_right_motor_main',
            'if_true': ['motor_current_right_high', 'wheel_speed_right_zero'],
            'if_false': ['packet_loss_high'],
            'support': 4,
        },
        {
            'name': 'r_right_motor_vibration',
            'if_true': ['motor_current_right_high', 'imu_vibration_high'],
            'if_false': [],
            'support': 2,
        },
    ],
    'lidar_failure': [
        {
            'name': 'r_lidar_main',
            'if_true': ['lidar_dropout', 'pointcloud_sparse'],
            'if_false': [],
            'support': 4,
        },
        {
            'name': 'r_lidar_localization_link',
            'if_true': ['lidar_dropout', 'odometry_drift_high'],
            'if_false': ['gps_signal_lost'],
            'support': 1,
        },
    ],
    'communication_fault': [
        {
            'name': 'r_comm_main',
            'if_true': ['packet_loss_high', 'latency_high'],
            'if_false': [],
            'support': 4,
        },
        {
            'name': 'r_comm_gps',
            'if_true': ['packet_loss_high', 'gps_signal_lost'],
            'if_false': [],
            'support': 1,
        },
    ],
    'cooling_failure': [
        {
            'name': 'r_cooling_main',
            'if_true': ['cpu_temp_high', 'fan_rpm_low'],
            'if_false': [],
            'support': 4,
        },
        {
            'name': 'r_cooling_battery_link',
            'if_true': ['cpu_temp_high', 'battery_temp_high'],
            'if_false': ['battery_voltage_low'],
            'support': 1,
        },
    ],
    'localization_fault': [
        {
            'name': 'r_localization_main',
            'if_true': ['odometry_drift_high', 'gps_signal_lost'],
            'if_false': ['lidar_dropout'],
            'support': 4,
        },
        {
            'name': 'r_localization_sparse',
            'if_true': ['odometry_drift_high', 'pointcloud_sparse'],
            'if_false': [],
            'support': 1,
        },
    ],
}


def _holds(observations: Dict[str, Optional[bool]], atom: str) -> bool:
    return observations.get(atom) is True


def _blocked(observations: Dict[str, Optional[bool]], atom: str) -> bool:
    return observations.get(atom) is True


def asp_diagnose(observations: Dict[str, Optional[bool]]) -> DiagnosisResult:
    start = time.perf_counter()
    scores: Dict[str, float] = {fault: 0.0 for fault in PRIORS}
    reasons: Dict[str, List[str]] = {fault: [] for fault in PRIORS}

    for fault, rules in ASP_RULES.items():
        for rule in rules:
            if_true = rule['if_true']
            if_false = rule['if_false']
            if all(_holds(observations, atom) for atom in if_true) and not any(
                _blocked(observations, atom) for atom in if_false
            ):
                scores[fault] += float(rule['support'])
                reasons[fault].append(
                    f"{rule['name']}: true={list(if_true)}, not={list(if_false)}, support={rule['support']}"
                )

    # Default closed world: a completely unsupported hypothesis is weakly penalized.
    for fault, score in list(scores.items()):
        if score == 0.0:
            scores[fault] = -0.5
            reasons[fault].append('default_negation: нет подтверждающих правил, гипотеза ослаблена')

    # Conflict resolution similar to ASP optimization by preferences.
    for left, right in CONFLICT_GROUPS:
        if scores[left] > scores[right] + 1.0:
            scores[right] -= 1.0
            reasons[right].append(f'conflict_penalty: проигрыш в конфликте с {left}')
        elif scores[right] > scores[left] + 1.0:
            scores[left] -= 1.0
            reasons[left].append(f'conflict_penalty: проигрыш в конфликте с {right}')

    ranking = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    best_fault, best_score = ranking[0]
    if best_score < 1.0:
        selected = ['undetermined']
        action = 'request_more_observations'
        explanation = [
            'ASP не выбрал конкретный диагноз: недостаточно подтверждающих правил.',
            'Сработал механизм закрытого мира и гипотезы остались с низкой поддержкой.',
        ]
        if len(ranking) > 0:
            explanation.append(
                'Наиболее близкие гипотезы: ' + ', '.join(
                    f'{fault} (support={score:.1f})' for fault, score in ranking[:3]
                )
            )
    else:
        selected = [best_fault]
        action = ACTIONS[best_fault]
        explanation = [
            f'Выбран диагноз {best_fault} (support={best_score:.1f}).',
            'Сработавшие правила: ' + '; '.join(reasons[best_fault][:4]),
        ]
        if len(ranking) > 1:
            explanation.append(
                f'Ближайшая альтернатива: {ranking[1][0]} (support={ranking[1][1]:.1f}).'
            )
    elapsed = (time.perf_counter() - start) * 1000.0
    return DiagnosisResult(
        method='ASP-like',
        ranking=ranking,
        selected=selected,
        action=action,
        explanation=explanation,
        raw_scores=scores,
        elapsed_ms=elapsed,
    )


def choose_action(prob_result: DiagnosisResult, asp_result: DiagnosisResult) -> str:
    prob_fault = prob_result.selected[0]
    asp_fault = asp_result.selected[0]
    if asp_fault == 'undetermined':
        return ACTIONS[prob_fault]
    if prob_fault == asp_fault:
        return ACTIONS[prob_fault]

    prob_conf = prob_result.raw_scores[prob_fault]
    asp_support = asp_result.raw_scores[asp_fault]
    alt_support = asp_result.raw_scores.get(prob_fault, -999.0)
    if prob_conf > 0.70 or alt_support >= asp_support - 0.5:
        return ACTIONS[prob_fault]
    return ACTIONS[asp_fault]


def format_observations(observations: Dict[str, Optional[bool]]) -> str:
    parts = []
    for symptom in SYMPTOMS:
        value = observations[symptom]
        rendered = 'true' if value is True else 'false' if value is False else 'missing'
        parts.append(f'{symptom}={rendered}')
    return ', '.join(parts)


def run_react_cycle(
    scenario: Sequence[str],
    *,
    seed: int = 7,
    missing_rate: float = MISSING_RATE_DEFAULT,
    noise_scale: float = NOISE_SCALE_DEFAULT,
) -> List[CycleRecord]:
    rng = random.Random(seed)
    records: List[CycleRecord] = []
    for idx, true_fault in enumerate(scenario, start=1):
        observations = simulate_observations(
            true_fault,
            rng,
            missing_rate=missing_rate,
            noise_scale=noise_scale,
        )
        prob_result = probabilistic_diagnose(observations)
        asp_result = asp_diagnose(observations)
        selected_action = choose_action(prob_result, asp_result)
        records.append(
            CycleRecord(
                iteration=idx,
                true_fault=true_fault,
                observations=observations,
                probabilistic=prob_result,
                asp=asp_result,
                selected_action=selected_action,
            )
        )
    return records


def run_batch_experiment(
    *,
    n_cases: int = 200,
    seed: int = 21,
    missing_rate: float = MISSING_RATE_DEFAULT,
    noise_scale: float = NOISE_SCALE_DEFAULT,
) -> Dict[str, object]:
    rng = random.Random(seed)
    faults = list(PRIORS.keys())
    prob_correct = 0
    asp_correct = 0
    prob_times: List[float] = []
    asp_times: List[float] = []
    prob_expl: List[int] = []
    asp_expl: List[int] = []
    confusion: Dict[str, Dict[str, int]] = {
        method: {fault: 0 for fault in faults} for method in ['Probabilistic', 'ASP-like']
    }

    for _ in range(n_cases):
        true_fault = rng.choice(faults)
        observations = simulate_observations(
            true_fault,
            rng,
            missing_rate=missing_rate,
            noise_scale=noise_scale,
        )
        prob_result = probabilistic_diagnose(observations)
        asp_result = asp_diagnose(observations)
        prob_pred = prob_result.selected[0]
        asp_pred = asp_result.selected[0]

        prob_correct += int(prob_pred == true_fault)
        asp_correct += int(asp_pred == true_fault)
        prob_times.append(prob_result.elapsed_ms)
        asp_times.append(asp_result.elapsed_ms)
        prob_expl.append(sum(len(x) for x in prob_result.explanation))
        asp_expl.append(sum(len(x) for x in asp_result.explanation))
        confusion['Probabilistic'][true_fault] += int(prob_pred == true_fault)
        confusion['ASP-like'][true_fault] += int(asp_pred == true_fault)

    return {
        'n_cases': n_cases,
        'accuracy': {
            'Probabilistic': prob_correct / n_cases,
            'ASP-like': asp_correct / n_cases,
        },
        'avg_time_ms': {
            'Probabilistic': statistics.mean(prob_times),
            'ASP-like': statistics.mean(asp_times),
        },
        'avg_explanation_length_chars': {
            'Probabilistic': statistics.mean(prob_expl),
            'ASP-like': statistics.mean(asp_expl),
        },
        'per_fault_hits': confusion,
    }
