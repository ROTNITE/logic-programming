from __future__ import annotations

from typing import Dict, Optional

from diagnosis_engine import asp_diagnose, probabilistic_diagnose


TEST_CASES = [
    (
        'case_1_battery',
        'battery_degradation',
        {
            'battery_voltage_low': True,
            'battery_temp_high': True,
            'charging_current_zero': True,
            'cpu_temp_high': False,
            'fan_rpm_low': False,
            'packet_loss_high': False,
            'latency_high': False,
            'gps_signal_lost': False,
            'motor_current_left_high': False,
            'wheel_speed_left_zero': False,
            'motor_current_right_high': False,
            'wheel_speed_right_zero': False,
            'imu_vibration_high': False,
            'lidar_dropout': False,
            'pointcloud_sparse': False,
            'odometry_drift_high': False,
        },
    ),
    (
        'case_2_left_motor',
        'left_motor_jam',
        {
            'motor_current_left_high': True,
            'wheel_speed_left_zero': True,
            'imu_vibration_high': True,
            'odometry_drift_high': True,
            'packet_loss_high': False,
            'latency_high': False,
            'battery_voltage_low': False,
            'battery_temp_high': False,
            'charging_current_zero': False,
            'motor_current_right_high': False,
            'wheel_speed_right_zero': False,
            'lidar_dropout': False,
            'pointcloud_sparse': False,
            'gps_signal_lost': False,
            'cpu_temp_high': False,
            'fan_rpm_low': False,
        },
    ),
    (
        'case_3_lidar',
        'lidar_failure',
        {
            'lidar_dropout': True,
            'pointcloud_sparse': True,
            'odometry_drift_high': True,
            'gps_signal_lost': False,
            'packet_loss_high': False,
            'latency_high': False,
            'battery_voltage_low': False,
            'battery_temp_high': False,
            'charging_current_zero': False,
            'motor_current_left_high': False,
            'wheel_speed_left_zero': False,
            'motor_current_right_high': False,
            'wheel_speed_right_zero': False,
            'imu_vibration_high': False,
            'cpu_temp_high': False,
            'fan_rpm_low': False,
        },
    ),
    (
        'case_4_comm',
        'communication_fault',
        {
            'packet_loss_high': True,
            'latency_high': True,
            'gps_signal_lost': True,
            'pointcloud_sparse': False,
            'lidar_dropout': False,
            'battery_voltage_low': False,
            'battery_temp_high': False,
            'charging_current_zero': False,
            'motor_current_left_high': False,
            'wheel_speed_left_zero': False,
            'motor_current_right_high': False,
            'wheel_speed_right_zero': False,
            'imu_vibration_high': False,
            'cpu_temp_high': False,
            'fan_rpm_low': False,
            'odometry_drift_high': False,
        },
    ),
    (
        'case_5_cooling',
        'cooling_failure',
        {
            'cpu_temp_high': True,
            'fan_rpm_low': True,
            'battery_temp_high': True,
            'battery_voltage_low': False,
            'charging_current_zero': False,
            'motor_current_left_high': False,
            'wheel_speed_left_zero': False,
            'motor_current_right_high': False,
            'wheel_speed_right_zero': False,
            'imu_vibration_high': False,
            'lidar_dropout': False,
            'pointcloud_sparse': False,
            'packet_loss_high': False,
            'latency_high': False,
            'odometry_drift_high': False,
            'gps_signal_lost': False,
        },
    ),
    (
        'case_6_localization_conflict',
        'localization_fault',
        {
            'odometry_drift_high': True,
            'gps_signal_lost': True,
            'pointcloud_sparse': True,
            'lidar_dropout': False,
            'packet_loss_high': False,
            'latency_high': False,
            'battery_voltage_low': False,
            'battery_temp_high': False,
            'charging_current_zero': False,
            'motor_current_left_high': False,
            'wheel_speed_left_zero': False,
            'motor_current_right_high': False,
            'wheel_speed_right_zero': False,
            'imu_vibration_high': False,
            'cpu_temp_high': False,
            'fan_rpm_low': False,
        },
    ),
]


def normalize(obs: Dict[str, Optional[bool]]) -> Dict[str, Optional[bool]]:
    return {k: obs.get(k, False) for k in sorted(obs)}


def main() -> None:
    print('=== Deterministic test suite ===')
    for case_name, expected_fault, observations in TEST_CASES:
        prob = probabilistic_diagnose(observations)
        asp = asp_diagnose(observations)
        ok_prob = prob.selected[0] == expected_fault
        ok_asp = asp.selected[0] == expected_fault
        print(f'{case_name}: expected={expected_fault}')
        print(f'  Prob -> {prob.selected[0]:22s} | ok={ok_prob}')
        print(f'  ASP  -> {asp.selected[0]:22s} | ok={ok_asp}')
        print('  Prob explanation: ' + ' '.join(prob.explanation))
        print('  ASP  explanation: ' + ' '.join(asp.explanation))
        print('-' * 90)


if __name__ == '__main__':
    main()
