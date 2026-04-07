from __future__ import annotations

from diagnosis_engine import SYMPTOMS, asp_diagnose, probabilistic_diagnose, choose_action


def ask_bool(name: str):
    raw = input(f'{name} [y/n/missing]: ').strip().lower()
    if raw in {'y', 'yes', '1', 'true'}:
        return True
    if raw in {'n', 'no', '0', 'false'}:
        return False
    return None


def main() -> None:
    print('Interactive robot diagnosis CLI')
    print('Enter sensor values. Use y=yes, n=no, missing=unknown.')
    observations = {symptom: ask_bool(symptom) for symptom in SYMPTOMS}

    prob = probabilistic_diagnose(observations)
    asp = asp_diagnose(observations)
    action = choose_action(prob, asp)

    print('\n--- Result ---')
    print(f'Probabilistic diagnosis: {prob.selected[0]} -> {prob.action}')
    for line in prob.explanation:
        print('  ' + line)
    print(f'ASP diagnosis         : {asp.selected[0]} -> {asp.action}')
    for line in asp.explanation:
        print('  ' + line)
    print(f'Chosen action         : {action}')


if __name__ == '__main__':
    main()
