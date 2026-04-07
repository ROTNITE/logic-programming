% Лабораторная работа №3. Уровень 3.
% ASP-модель для разрешения противоречий и вывода объяснимых диагнозов.
% Факты obs/1 для конкретного сценария подаются отдельно.

fault(battery_degradation; left_motor_jam; right_motor_jam; lidar_failure;
      communication_fault; cooling_failure; localization_fault).

action(battery_degradation, stop_and_dock).
action(left_motor_jam, inspect_left_motor).
action(right_motor_jam, inspect_right_motor).
action(lidar_failure, switch_to_backup_lidar).
action(communication_fault, restart_radio_link).
action(cooling_failure, enter_cooldown_mode).
action(localization_fault, recalibrate_localization).

rule(r_battery_main, battery_degradation, 4).
rule(r_battery_temp, battery_degradation, 2).
rule(r_left_motor_main, left_motor_jam, 4).
rule(r_left_motor_vibration, left_motor_jam, 2).
rule(r_right_motor_main, right_motor_jam, 4).
rule(r_right_motor_vibration, right_motor_jam, 2).
rule(r_lidar_main, lidar_failure, 4).
rule(r_lidar_localization_link, lidar_failure, 1).
rule(r_comm_main, communication_fault, 4).
rule(r_comm_gps, communication_fault, 1).
rule(r_cooling_main, cooling_failure, 4).
rule(r_cooling_battery_link, cooling_failure, 1).
rule(r_localization_main, localization_fault, 4).
rule(r_localization_sparse, localization_fault, 1).

fires(r_battery_main) :- obs(battery_voltage_low), obs(charging_current_zero).
fires(r_battery_temp) :- obs(battery_voltage_low), obs(battery_temp_high), not obs(cpu_temp_high).

fires(r_left_motor_main) :- obs(motor_current_left_high), obs(wheel_speed_left_zero), not obs(packet_loss_high).
fires(r_left_motor_vibration) :- obs(motor_current_left_high), obs(imu_vibration_high).

fires(r_right_motor_main) :- obs(motor_current_right_high), obs(wheel_speed_right_zero), not obs(packet_loss_high).
fires(r_right_motor_vibration) :- obs(motor_current_right_high), obs(imu_vibration_high).

fires(r_lidar_main) :- obs(lidar_dropout), obs(pointcloud_sparse).
fires(r_lidar_localization_link) :- obs(lidar_dropout), obs(odometry_drift_high), not obs(gps_signal_lost).

fires(r_comm_main) :- obs(packet_loss_high), obs(latency_high).
fires(r_comm_gps) :- obs(packet_loss_high), obs(gps_signal_lost).

fires(r_cooling_main) :- obs(cpu_temp_high), obs(fan_rpm_low).
fires(r_cooling_battery_link) :- obs(cpu_temp_high), obs(battery_temp_high), not obs(battery_voltage_low).

fires(r_localization_main) :- obs(odometry_drift_high), obs(gps_signal_lost), not obs(lidar_dropout).
fires(r_localization_sparse) :- obs(odometry_drift_high), obs(pointcloud_sparse).

support(F, S) :- S = #sum { W,R : fires(R), rule(R,F,W) }, fault(F).
unsupported(F) :- fault(F), not fires(R) : rule(R,F,_).
score(F, S) :- support(F, S), not unsupported(F).
score(F, -1) :- unsupported(F).

conflict(left_motor_jam, right_motor_jam).
conflict(lidar_failure, localization_fault).
conflict(battery_degradation, cooling_failure).

better(F1,F2) :- score(F1,S1), score(F2,S2), S1 > S2.
best(F) :- fault(F), score(F,_), not better(_,F).
selected(F) :- best(F).

diagnosis(F, A) :- selected(F), action(F, A).

#show selected/1.
#show diagnosis/2.
#show fires/1.
#show score/2.
