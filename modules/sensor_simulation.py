import random
import math


# MPU6050 Virtual Sensor

def simulate_mpu6050(mode="normal"):

    if mode == "normal":

        acceleration_x = round(random.uniform(-2, 2), 2)
        acceleration_y = round(random.uniform(-2, 2), 2)
        acceleration_z = round(random.uniform(8, 10), 2)

        gyro_x = round(random.uniform(-10, 10), 2)
        gyro_y = round(random.uniform(-10, 10), 2)
        gyro_z = round(random.uniform(-10, 10), 2)

    elif mode == "accident":

        acceleration_x = round(random.uniform(12, 20), 2)
        acceleration_y = round(random.uniform(12, 20), 2)
        acceleration_z = round(random.uniform(15, 25), 2)

        gyro_x = round(random.uniform(100, 250), 2)
        gyro_y = round(random.uniform(100, 250), 2)
        gyro_z = round(random.uniform(100, 250), 2)

    else:
        raise ValueError("Invalid sensor mode")

    return {
        "acceleration_x": acceleration_x,
        "acceleration_y": acceleration_y,
        "acceleration_z": acceleration_z,
        "gyro_x": gyro_x,
        "gyro_y": gyro_y,
        "gyro_z": gyro_z
    }


# MQ-3 Virtual Alcohol Sensor

def simulate_mq3():

    alcohol_value = random.randint(100, 900)

    return alcohol_value


# Alcohol Detection Logic

def detect_alcohol(alcohol_value, threshold=500):

    if alcohol_value > threshold:

        return "ALCOHOL DETECTED"

    else:

        return "NORMAL"


# Combined Sensor Simulation

def get_sensor_data(mode="normal"):

    mpu_data = simulate_mpu6050(mode)

    alcohol_data = simulate_mq3()

    return {
        "mpu6050": mpu_data,
        "mq3": alcohol_data
    }


# Accident Detection Logic

def detect_accident(mpu_data):

    acceleration = math.sqrt(
        mpu_data["acceleration_x"] ** 2 +
        mpu_data["acceleration_y"] ** 2 +
        mpu_data["acceleration_z"] ** 2
    )

    gyroscope = math.sqrt(
        mpu_data["gyro_x"] ** 2 +
        mpu_data["gyro_y"] ** 2 +
        mpu_data["gyro_z"] ** 2
    )

    if acceleration > 18 and gyroscope > 80:

        return "ACCIDENT DETECTED"

    else:

        return "NORMAL"


# Accident Severity Classification

def classify_severity(mpu_data):

    acceleration = math.sqrt(
        mpu_data["acceleration_x"] ** 2 +
        mpu_data["acceleration_y"] ** 2 +
        mpu_data["acceleration_z"] ** 2
    )

    gyroscope = math.sqrt(
        mpu_data["gyro_x"] ** 2 +
        mpu_data["gyro_y"] ** 2 +
        mpu_data["gyro_z"] ** 2
    )

    if acceleration > 18 and gyroscope > 200:

        return "HIGH"

    elif acceleration > 12 and gyroscope > 80:

        return "MEDIUM"

    elif acceleration > 10:

        return "LOW"

    else:

        return "NORMAL"