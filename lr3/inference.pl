% inference.pl
% Пролог-оболочка для объяснимого вывода на основе наблюдений.
% Использует NAF (\+) для закрытого мира: если факт не известен, считаем его ложным.

:- dynamic obs/1.

symptom(battery_voltage_low).
symptom(battery_temp_high).
symptom(charging_current_zero).
symptom(motor_current_left_high).
symptom(motor_current_right_high).
symptom(wheel_speed_left_zero).
symptom(wheel_speed_right_zero).
symptom(imu_vibration_high).
symptom(lidar_dropout).
symptom(pointcloud_sparse).
symptom(packet_loss_high).
symptom(latency_high).
symptom(cpu_temp_high).
symptom(odometry_drift_high).
symptom(gps_signal_lost).
symptom(fan_rpm_low).

action(battery_degradation, stop_and_dock).
action(left_motor_jam, inspect_left_motor).
action(right_motor_jam, inspect_right_motor).
action(lidar_failure, switch_to_backup_lidar).
action(communication_fault, restart_radio_link).
action(cooling_failure, enter_cooldown_mode).
action(localization_fault, recalibrate_localization).

rule(battery_degradation, r_battery_main,
     [battery_voltage_low, charging_current_zero], []).
rule(battery_degradation, r_battery_temp,
     [battery_voltage_low, battery_temp_high], [cpu_temp_high]).

rule(left_motor_jam, r_left_motor_main,
     [motor_current_left_high, wheel_speed_left_zero], [packet_loss_high]).
rule(left_motor_jam, r_left_motor_vibration,
     [motor_current_left_high, imu_vibration_high], []).

rule(right_motor_jam, r_right_motor_main,
     [motor_current_right_high, wheel_speed_right_zero], [packet_loss_high]).
rule(right_motor_jam, r_right_motor_vibration,
     [motor_current_right_high, imu_vibration_high], []).

rule(lidar_failure, r_lidar_main,
     [lidar_dropout, pointcloud_sparse], []).
rule(lidar_failure, r_lidar_localization_link,
     [lidar_dropout, odometry_drift_high], [gps_signal_lost]).

rule(communication_fault, r_comm_main,
     [packet_loss_high, latency_high], []).
rule(communication_fault, r_comm_gps,
     [packet_loss_high, gps_signal_lost], []).

rule(cooling_failure, r_cooling_main,
     [cpu_temp_high, fan_rpm_low], []).
rule(cooling_failure, r_cooling_battery_link,
     [cpu_temp_high, battery_temp_high], [battery_voltage_low]).

rule(localization_fault, r_localization_main,
     [odometry_drift_high, gps_signal_lost], [lidar_dropout]).
rule(localization_fault, r_localization_sparse,
     [odometry_drift_high, pointcloud_sparse], []).

holds(S) :- obs(S).
not_holds(S) :- \+ obs(S).

all_true([]).
all_true([H|T]) :- holds(H), all_true(T).

all_not_true([]).
all_not_true([H|T]) :- not_holds(H), all_not_true(T).

fires(Fault, Rule) :-
    rule(Fault, Rule, Pos, Neg),
    all_true(Pos),
    all_not_true(Neg).

support(Fault, Count) :-
    findall(Rule, fires(Fault, Rule), Rules),
    length(Rules, Count).

diagnosis(Fault, Action, Rules) :-
    action(Fault, Action),
    findall(Rule, fires(Fault, Rule), Rules),
    Rules \= [].

best_diagnosis(Fault, Action, Rules, Score) :-
    diagnosis(Fault, Action, Rules),
    length(Rules, Score),
    \+ (diagnosis(Other, _, OtherRules), Other \= Fault,
        length(OtherRules, OtherScore), OtherScore > Score).

explain(Fault, Explanation) :-
    findall(Rule, fires(Fault, Rule), Rules),
    atomic_list_concat(Rules, ', ', RulesAtom),
    format(atom(Explanation), 'Диагноз ~w подтверждён правилами: ~w', [Fault, RulesAtom]).

reset_observations :- retractall(obs(_)).
load_case(Case) :-
    reset_observations,
    test_case(Case, _, Facts),
    load_facts(Facts).

load_facts([]).
load_facts([H|T]) :- assertz(obs(H)), load_facts(T).
