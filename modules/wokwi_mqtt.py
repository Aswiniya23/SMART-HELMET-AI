import json
import threading
import time
import paho.mqtt.client as mqtt

BROKER = "broker.emqx.io"
PORT = 1883
TOPIC = "smarthelmet/demo2026/#"
EXPECTED_TOPIC = "smarthelmet/demo2026/helmet01/sensors"

_latest_data = None
_connected = False
_lock = threading.Lock()
_client = None


def on_connect(client, userdata, flags, reason_code, properties=None):
    global _connected

    print("PYTHON CONNECTED:", reason_code)

    if reason_code == 0:
        _connected = True
        result = client.subscribe(TOPIC)
        print("SUBSCRIBED TO:", TOPIC)
        print("SUBSCRIBE RESULT:", result)
    else:
        _connected = False


def on_subscribe(client, userdata, mid, granted_qos, properties=None):
    print("SUBSCRIPTION CONFIRMED:", granted_qos)


def on_message(client, userdata, message):
    global _latest_data

    print("MESSAGE RECEIVED:", message.topic)

    if message.topic != EXPECTED_TOPIC:
        return

    try:
        data = json.loads(message.payload.decode("utf-8"))

        required = [
            "acceleration_x",
            "acceleration_y",
            "acceleration_z",
            "gyro_x",
            "gyro_y",
            "gyro_z",
            "mq3"
        ]

        if not all(key in data for key in required):
            print("INVALID SENSOR DATA")
            return

        clean_data = {
            key: float(data[key])
            for key in required
        }

        clean_data["received_at"] = time.time()

        with _lock:
            _latest_data = clean_data

        print("SENSOR DATA STORED:", clean_data)

    except Exception as error:
        print("DATA ERROR:", error)


def on_disconnect(client, userdata, *args):
    global _connected
    _connected = False
    print("MQTT DISCONNECTED")


def start_mqtt():
    global _client

    if _client is not None:
        return

    try:
        _client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION1,
            client_id="smarthelmet_debug_aish_9271"
        )

        _client.on_connect = on_connect
        _client.on_subscribe = on_subscribe
        _client.on_message = on_message
        _client.on_disconnect = on_disconnect

        _client.connect(BROKER, PORT, 60)
        _client.loop_start()

    except Exception as error:
        _client = None
        print("MQTT START ERROR:", error)


def get_latest_data():
    with _lock:
        return dict(_latest_data) if _latest_data else None


def is_connected():
    return _connected
