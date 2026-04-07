from __future__ import annotations

from diagnosis_engine import run_react_cycle


def main() -> None:
    scenario = [
        'battery_degradation',
        'battery_degradation',
        'left_motor_jam',
        'left_motor_jam',
        'lidar_failure',
        'communication_fault',
        'cooling_failure',
        'localization_fault',
    ]
    records = run_react_cycle(scenario, seed=11)
    print('=== ReAct cycle for autonomous warehouse robot ===')
    print('Columns: iter | true_fault | probabilistic | asp | action')
    for record in records:
        print(
            f"{record.iteration:02d} | {record.true_fault:20s} | "
            f"{record.probabilistic.selected[0]:20s} | "
            f"{record.asp.selected[0]:20s} | {record.selected_action}"
        )
        print('  Prob explanation: ' + ' '.join(record.probabilistic.explanation))
        print('  ASP  explanation: ' + ' '.join(record.asp.explanation))
        positives = [k for k, v in record.observations.items() if v is True]
        missing = [k for k, v in record.observations.items() if v is None]
        print('  Observed true : ' + ', '.join(positives[:8]))
        print('  Missing       : ' + ', '.join(missing[:5]))
        print('-' * 100)


if __name__ == '__main__':
    main()
