from modules.sensor_simulation import get_sensor_data
import time

print("SMART HELMET SENSOR MONITORING")

try:
    while True:

        sensor_data = get_sensor_data()

        mpu = sensor_data["mpu6050"]
        mq3 = sensor_data["mq3"]

        print("\n========== MPU6050 ==========")

        print("Acceleration X:", mpu["acceleration_x"])
        print("Acceleration Y:", mpu["acceleration_y"])
        print("Acceleration Z:", mpu["acceleration_z"])

        print("Gyroscope X:", mpu["gyro_x"])
        print("Gyroscope Y:", mpu["gyro_y"])
        print("Gyroscope Z:", mpu["gyro_z"])

        print("\n========== MQ-3 =============")

        print("Alcohol Value:", mq3)

        print("=============================")

        time.sleep(2)

except KeyboardInterrupt:
    print("\nSensor Monitoring Stopped!")