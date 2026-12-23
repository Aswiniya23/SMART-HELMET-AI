import math


SCENARIOS = [
    "Normal Riding",
    "Alcohol Detection",
    "Low Impact",
    "Medium Impact",
    "High Impact"
]


def get_scenario_data(scenario):

    # Default normal riding values
    data = {
        "mpu6050": {
            "acceleration_x": 0.5,
            "acceleration_y": 0.8,
            "acceleration_z": 9.5,
            "gyro_x": 3.0,
            "gyro_y": 4.0,
            "gyro_z": 5.0
        },
        "mq3": 200
    }

    if scenario == "Normal Riding":
        data["mq3"] = 200

    elif scenario == "Alcohol Detection":
        data["mq3"] = 750

    elif scenario == "Low Impact":
        data["mpu6050"] = {
            "acceleration_x": 11.0,
            "acceleration_y": 2.0,
            "acceleration_z": 8.0,
            "gyro_x": 30.0,
            "gyro_y": 20.0,
            "gyro_z": 15.0
        }

    elif scenario == "Medium Impact":
        data["mpu6050"] = {
            "acceleration_x": 14.0,
            "acceleration_y": 5.0,
            "acceleration_z": 10.0,
            "gyro_x": 100.0,
            "gyro_y": 80.0,
            "gyro_z": 60.0
        }

    elif scenario == "High Impact":
        data["mpu6050"] = {
            "acceleration_x": 20.0,
            "acceleration_y": 12.0,
            "acceleration_z": 15.0,
            "gyro_x": 250.0,
            "gyro_y": 180.0,
            "gyro_z": 150.0
        }

    else:
        raise ValueError(f"Unknown scenario: {scenario}")

    return data


def calculate_sensor_metrics(sensor_data):

    mpu = sensor_data["mpu6050"]

    acceleration = math.sqrt(
        mpu["acceleration_x"] ** 2
        + mpu["acceleration_y"] ** 2
        + mpu["acceleration_z"] ** 2
    )

    gyroscope = math.sqrt(
        mpu["gyro_x"] ** 2
        + mpu["gyro_y"] ** 2
        + mpu["gyro_z"] ** 2
    )

    return acceleration, gyroscope