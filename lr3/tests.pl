% tests.pl - сценарии для демонстрации и защиты.

test_case(case1_battery, battery_degradation,
    [battery_voltage_low, battery_temp_high, charging_current_zero]).

test_case(case2_left_motor, left_motor_jam,
    [motor_current_left_high, wheel_speed_left_zero, imu_vibration_high, odometry_drift_high]).

test_case(case3_lidar, lidar_failure,
    [lidar_dropout, pointcloud_sparse, odometry_drift_high]).

test_case(case4_comm, communication_fault,
    [packet_loss_high, latency_high, gps_signal_lost]).

test_case(case5_cooling, cooling_failure,
    [cpu_temp_high, fan_rpm_low, battery_temp_high]).

test_case(case6_localization, localization_fault,
    [odometry_drift_high, gps_signal_lost, pointcloud_sparse]).

% Пример запросов для SWI-Prolog/ProbLog:
% ?- [tests, inference].
% ?- load_case(case2_left_motor), best_diagnosis(F, A, Rules, Score).
% ?- explain(left_motor_jam, E).
