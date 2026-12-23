import streamlit as st
import math
import time
import base64
import textwrap
from pathlib import Path
import tempfile
import importlib.util
from streamlit_webrtc import webrtc_streamer, WebRtcMode
from modules.scenario_simulation import SCENARIOS, get_scenario_data
from modules.wokwi_mqtt import start_mqtt, get_latest_data, is_connected

from modules.sensor_simulation import (
    get_sensor_data,
    detect_accident,
    classify_severity,
    detect_alcohol
)

from modules.xgboost_model import (
    train_xgboost,
    predict_severity
)

from modules.bilstm_model import (
    train_bilstm,
    predict_bilstm
)

from modules.dempster_shafer import combine_evidence

from modules.emergency_alert import (
    emergency_alert,
    rider_confirmation,
    family_alert,
    emergency_108_alert
)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Smart Helmet AI",
    page_icon="🪖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
start_mqtt()


# HTML RENDER FUNCTION
# =====================================================

def render_html(content):
    st.html(textwrap.dedent(content).strip())


# =====================================================
# BACKGROUND IMAGE
# =====================================================

BASE_DIR = Path(__file__).parent

BG_PATH = BASE_DIR / "smart_helmet_bg.png"

background_style = """
background:
linear-gradient(
    110deg,
    rgba(12, 25, 31, 0.93),
    rgba(24, 43, 50, 0.80),
    rgba(10, 22, 29, 0.91)
);
"""

if BG_PATH.exists():

    with open(BG_PATH, "rb") as image_file:

        encoded_image = base64.b64encode(
            image_file.read()
        ).decode()

    background_style = f"""
    background-image:
    linear-gradient(
        110deg,
        rgba(12, 25, 31, 0.91),
        rgba(24, 43, 50, 0.78),
        rgba(10, 22, 29, 0.90)
    ),
    url("data:image/png;base64,{encoded_image}");

    background-size: cover;
    background-position: center;
    background-attachment: fixed;
    background-repeat: no-repeat;
    """


# =====================================================
# PREMIUM GLASSMORPHISM CSS
# =====================================================

st.html(
    f"""
    <style>

    .stApp {{
        {background_style}
        color: #D5E4E7;
    }}

    [data-testid="stAppViewContainer"] {{
        background: transparent;
    }}

    [data-testid="stHeader"] {{
        background: rgba(15, 30, 38, 0.35);
    }}

    .block-container {{
        max-width: 1500px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }}

    [data-testid="stSidebar"] {{
        background: rgba(20, 38, 46, 0.91);
        backdrop-filter: blur(25px);
        border-right: 1px solid rgba(155, 184, 191, 0.20);
    }}

    [data-testid="stSidebar"] * {{
        color: #D5E4E7 !important;
    }}

    h1, h2, h3, h4 {{
        color: #D5E4E7 !important;
        font-weight: 750 !important;
    }}

    h1 {{
        letter-spacing: 1.5px;
    }}

    h2 {{
        font-size: 25px !important;
    }}

    h3 {{
        font-size: 19px !important;
    }}

    [data-testid="stMetric"] {{
        background: linear-gradient(
            145deg,
            rgba(82, 111, 120, 0.43),
            rgba(28, 49, 57, 0.75)
        );

        border: 1px solid rgba(155, 184, 191, 0.32);
        border-radius: 20px;
        padding: 20px;
        backdrop-filter: blur(20px);

        box-shadow:
            0 10px 35px rgba(0, 0, 0, 0.20),
            inset 0 1px 1px rgba(255,255,255,0.08);

        transition: all 0.3s ease;
    }}

    [data-testid="stMetric"]:hover {{
        transform: translateY(-5px);
        border-color: #35A5B3;
        box-shadow: 0 12px 35px rgba(53, 165, 179, 0.18);
    }}

    [data-testid="stMetricLabel"] {{
        color: #AFC7CC !important;
        font-size: 14px !important;
    }}

    [data-testid="stMetricValue"] {{
        color: #55C5D0 !important;
        font-weight: 800 !important;
    }}

    .stButton > button {{
        background: linear-gradient(110deg, #267F8B, #35A5B3);
        color: white !important;
        border: 1px solid rgba(155, 220, 225, 0.45);
        border-radius: 14px;
        padding: 12px 23px;
        font-weight: 750;
        transition: all 0.3s ease;
        box-shadow: 0 5px 18px rgba(53, 165, 179, 0.20);
    }}

    .stButton > button:hover {{
        background: linear-gradient(110deg, #35A5B3, #57C7D1);
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(53, 165, 179, 0.35);
    }}

    [data-baseweb="select"] > div {{
        background: rgba(30, 52, 61, 0.85);
        border: 1px solid rgba(155, 184, 191, 0.40);
        border-radius: 12px;
    }}

    [data-testid="stAlert"] {{
        background: rgba(35, 57, 65, 0.80);
        border-radius: 15px;
        border: 1px solid rgba(155, 184, 191, 0.30);
        backdrop-filter: blur(15px);
    }}

    [data-testid="stExpander"] {{
        background: rgba(31, 52, 60, 0.70);
        border: 1px solid rgba(155, 184, 191, 0.25);
        border-radius: 15px;
    }}

    hr {{
        border-color: rgba(155, 184, 191, 0.22);
        margin-top: 25px;
        margin-bottom: 25px;
    }}

    .hero-card {{
        background: linear-gradient(
            120deg,
            rgba(25, 48, 57, 0.82),
            rgba(63, 95, 103, 0.47),
            rgba(25, 48, 57, 0.83)
        );

        border: 1px solid rgba(155, 184, 191, 0.35);
        border-radius: 28px;
        padding: 42px 35px;
        text-align: center;
        backdrop-filter: blur(22px);

        box-shadow:
            0 15px 45px rgba(0, 0, 0, 0.30),
            inset 0 1px 1px rgba(255,255,255,0.08);

        animation: fadeIn 1s ease;
    }}

    .hero-icon {{
        font-size: 65px;
        margin-bottom: 8px;
        filter: drop-shadow(0 0 15px rgba(53,165,179,0.6));
    }}

    .hero-title {{
        font-size: 43px;
        font-weight: 900;
        letter-spacing: 3px;

        background: linear-gradient(
            90deg,
            #D5E4E7,
            #55C5D0,
            #D99B62
        );

        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 10px;
    }}

    .hero-subtitle {{
        color: #D5E4E7;
        font-size: 17px;
        letter-spacing: 1px;
    }}

    .hero-description {{
        color: #AFC7CC;
        font-size: 13px;
        margin-top: 12px;
    }}

    .live-badge {{
        display: inline-block;
        margin-top: 22px;
        padding: 9px 19px;
        border-radius: 30px;
        background: rgba(53, 165, 179, 0.15);
        border: 1px solid rgba(53, 165, 179, 0.65);
        color: #72D9E0;
        font-size: 12px;
        font-weight: bold;
        letter-spacing: 1px;
    }}

    .section-label {{
        color: #55C5D0;
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 2px;
        margin-bottom: 5px;
    }}

    .section-description {{
        color: #AFC7CC;
        font-size: 13px;
        margin-bottom: 18px;
    }}

    .glass-card {{
        background: linear-gradient(
            145deg,
            rgba(82, 111, 120, 0.40),
            rgba(25, 45, 54, 0.78)
        );

        border: 1px solid rgba(155, 184, 191, 0.30);
        border-radius: 20px;
        padding: 22px;
        min-height: 145px;
        backdrop-filter: blur(18px);
        box-shadow: 0 10px 30px rgba(0,0,0,0.18);
        transition: all 0.3s ease;
    }}

    .glass-card:hover {{
        transform: translateY(-5px);
        border-color: #35A5B3;
        box-shadow: 0 12px 30px rgba(53,165,179,0.15);
    }}

    .glass-icon {{
        font-size: 32px;
        margin-bottom: 10px;
    }}

    .glass-title {{
        color: #D5E4E7;
        font-size: 17px;
        font-weight: 750;
    }}

    .glass-description {{
        color: #AFC7CC;
        font-size: 12px;
        margin-top: 7px;
    }}

    video {{
        border-radius: 18px;
    }}

    footer {{
        visibility: hidden;
    }}

    #MainMenu {{
        visibility: hidden;
    }}

    @keyframes fadeIn {{
        from {{
            opacity: 0;
            transform: translateY(20px);
        }}

        to {{
            opacity: 1;
            transform: translateY(0);
        }}
    }}

    </style>
    """
)


# =====================================================
# SESSION STATE
# =====================================================

session_defaults = {
    "sensor_sequence": [],
    "last_sensor_mode": None,
    "high_alert_start": None,
    "rider_safe": False,
    "family_alert_time": None,
    "108_alert_sent": False,
    "yolo_detection_done": False,
    "yolo_detected_objects": [],
    "yolo_video_path": None,
    "rider_response": "No Response"
}

for key, value in session_defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# LOAD AI MODELS
# =====================================================

@st.cache_resource
def load_ai_models():

    xgb_model, xgb_accuracy = train_xgboost()

    bilstm_model, bilstm_accuracy = train_bilstm()

    return (
        xgb_model,
        xgb_accuracy,
        bilstm_model,
        bilstm_accuracy
    )


# =====================================================
# REUSABLE YOLO VIDEO DETECTION
# =====================================================

def run_yolo_detection():

    from modules.yolo_detection import detect_objects

    video_file = BASE_DIR / "videos" / "road_video_compressed.mp4"

    if not video_file.exists():

        st.error(
            f"Road video not found: {video_file}"
        )

        return

    try:

        with st.spinner(
            "YOLOv12 is analyzing the road video..."
        ):

            output_path, detected_objects = detect_objects(
                str(video_file)
            )

            st.session_state.yolo_video_path = str(
                Path(output_path).resolve()
            )

            st.session_state.yolo_detected_objects = sorted(
                list(detected_objects)
            )

            st.session_state.yolo_detection_done = True

        st.success("YOLOv12 Detection Completed Successfully!")

    except Exception as e:

        st.error(f"YOLO Detection Error: {e}")
  # =====================================================
# WEBCAM YOLO DETECTION
# =====================================================

@st.cache_resource
def load_webcam_model():
    from ultralytics import YOLO
    return YOLO("yolo12n.pt")


def webcam_detection(frame):
    import av

    model = load_webcam_model()

    image = frame.to_ndarray(format="bgr24")

    results = model(image, verbose=False)

    annotated_frame = results[0].plot()

    return av.VideoFrame.from_ndarray(
        annotated_frame,
        format="bgr24"
    )
# =====================================================
# REUSABLE VIDEO DISPLAY
# =====================================================

def display_yolo_video():

    if not st.session_state.yolo_detection_done:
        return

    video_path = st.session_state.yolo_video_path

    if not video_path or not Path(video_path).exists():

        st.warning("Processed video file not found.")

        return

    st.markdown("### 🎬 YOLOv12 Processed Road Video")

    st.video(video_path)

    objects = st.session_state.yolo_detected_objects

    st.markdown("### 🚦 Detected Road Objects")

    st.write(objects)

    vehicle_classes = [
        "car",
        "bus",
        "truck",
        "train",
        "motorcycle",
        "bicycle"
    ]

    road_user_classes = ["person"]

    traffic_classes = [
        "traffic light",
        "stop sign"
    ]

    vehicle_types = [
        obj for obj in objects
        if obj in vehicle_classes
    ]

    road_users = [
        obj for obj in objects
        if obj in road_user_classes
    ]

    traffic_objects = [
        obj for obj in objects
        if obj in traffic_classes
    ]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Object Classes", len(objects))
    col2.metric("Vehicle Types", len(vehicle_types))
    col3.metric("Road Users", len(road_users))
    col4.metric("Traffic Objects", len(traffic_objects))

    st.info(
        "YOLO object detection alone does not confirm an accident."
    )


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    render_html(
        """
        <div style="text-align:center;padding:20px 5px;">

            <div style="font-size:48px;">🪖</div>

            <h2 style="color:#55C5D0 !important;">
                SMART HELMET AI
            </h2>

            <p style="font-size:12px;">
                ROAD SAFETY INTELLIGENCE
            </p>

        </div>
        """
    )

    st.divider()

    st.markdown("### 🛣️ Navigation")

    page = st.radio(
        "Navigate",
        [
            "Live Dashboard",
            "AI Analysis",
            "Road Vision",
            "Emergency Center"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### 🌧️ System Information")

    st.success("Simulation System Ready")

    st.caption("YOLOv12 Road Detection")
    st.caption("MPU6050 Motion Monitoring")
    st.caption("MQ-3 Alcohol Monitoring")
    st.caption("XGBoost + BiLSTM AI")

    st.divider()

    st.caption("SMART HELMET AI")
    st.caption("Software Simulation Prototype")


# =====================================================
# HERO HEADER
# =====================================================

render_html(
    """
    <div class="hero-card">

        <div class="hero-icon">🪖</div>

        <div class="hero-title">
            SMART HELMET AI
        </div>

        <div class="hero-subtitle">
            Intelligent Road Safety Monitoring System
        </div>

        <div class="hero-description">
            AI-Powered Accident Detection | Smart Sensors |
            Emergency Response | Road Vision
        </div>

        <div class="live-badge">
            ● ROAD SAFETY SIMULATION ACTIVE
        </div>

    </div>
    """
)

st.write("")


# =====================================================
# HELMET AND MOBILE MONITORING
# =====================================================

render_html(
    """
    <div class="section-label">
        01 / DEVICE CONNECTIVITY
    </div>

    <h2>Helmet Monitoring Center</h2>

    <div class="section-description">
        Check rider helmet status and mobile connectivity.
    </div>
    """
)

col1, col2 = st.columns(2)

with col1:

    render_html(
        """
        <div class="glass-card">
            <div class="glass-icon">🪖</div>
            <div class="glass-title">Helmet Status</div>
            <div class="glass-description">
                Rider helmet wearing condition
            </div>
        </div>
        """
    )

    helmet = st.selectbox(
        "Helmet Connection",
        ["Worn", "Not Worn"],
        key="helmet_status"
    )


with col2:

    render_html(
        """
        <div class="glass-card">
            <div class="glass-icon">📱</div>
            <div class="glass-title">Mobile Connection</div>
            <div class="glass-description">
                Smartphone connectivity status
            </div>
        </div>
        """
    )

    mobile = st.selectbox(
        "Mobile Connection",
        ["Connected", "Disconnected"],
        key="mobile_connection"
    )


monitoring = helmet == "Worn" and mobile == "Connected"

if monitoring:

    st.success(
        "🟢 Helmet Worn - Mobile Connected - Monitoring Active"
    )

else:

    st.error(
        "🔴 Monitoring Inactive - Check Helmet and Mobile Connection"
    )


st.divider()


# =====================================================
# LIVE DASHBOARD PAGE
# =====================================================

if page == "Live Dashboard":

    render_html(
        """
        <div class="section-label">
            02 / LIVE SENSOR NETWORK
        </div>

        <h2>Live Road Safety Dashboard</h2>

        <div class="section-description">
            Real-time virtual sensor readings and accident monitoring.
        </div>
        """
    )
    if monitoring:

        sensor_mode = st.selectbox(
            "Select Simulation Mode",
            ["Normal Mode", "Accident Mode", "Wokwi Live Mode"] + SCENARIOS,
            key="simulation_mode"
        )

        if sensor_mode == "Normal Mode":
            mode = "normal"
        elif sensor_mode == "Accident Mode":
            mode = "accident"
        elif sensor_mode == "Wokwi Live Mode":
            mode = "wokwi"
        else:
            mode = sensor_mode

        if st.session_state.last_sensor_mode != mode:
            st.session_state.sensor_sequence = []
            st.session_state.last_sensor_mode = mode
            st.session_state.high_alert_start = None
            st.session_state.rider_safe = False
            st.session_state.family_alert_time = None
            st.session_state["108_alert_sent"] = False
            st.session_state.rider_response = "No Response"

        # ==============================================
        # SENSOR DASHBOARD FRAGMENT
        # ==============================================

        @st.fragment(run_every=2)
        def sensor_dashboard(mode):

            if mode == "wokwi":
                data = get_latest_data()

                if data is None or time.time() - data["received_at"] > 10:
                    st.warning("Waiting for Wokwi MQTT sensor data...")
                    st.stop()

                sensor_data = {
                    "mpu6050": {
                        "acceleration_x": data["acceleration_x"],
                        "acceleration_y": data["acceleration_y"],
                        "acceleration_z": data["acceleration_z"],
                        "gyro_x": data["gyro_x"],
                        "gyro_y": data["gyro_y"],
                        "gyro_z": data["gyro_z"]
                    },
                    "mq3": data["mq3"]
                }

                st.success("WOKWI MQTT - LIVE SENSOR DATA RECEIVED")

            elif mode in SCENARIOS:
                sensor_data = get_scenario_data(mode)
            else:
                sensor_data = get_sensor_data(mode)

            mpu = sensor_data["mpu6050"]
            alcohol = sensor_data["mq3"]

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

            accident_status = detect_accident(mpu)
            severity = classify_severity(mpu)

            # ==========================================
            # MPU6050
            # ==========================================

            st.markdown("### 📡 MPU6050 - Motion Sensor")

            col1, col2, col3 = st.columns(3)

            col1.metric("Acceleration X", mpu["acceleration_x"])
            col2.metric("Acceleration Y", mpu["acceleration_y"])
            col3.metric("Acceleration Z", mpu["acceleration_z"])

            col1, col2, col3 = st.columns(3)

            col1.metric("Gyroscope X", mpu["gyro_x"])
            col2.metric("Gyroscope Y", mpu["gyro_y"])
            col3.metric("Gyroscope Z", mpu["gyro_z"])

            st.divider()

            # ==========================================
            # MQ3 ALCOHOL SENSOR
            # ==========================================

            st.markdown("### 🍷 MQ-3 - Alcohol Sensor")

            threshold = 500

            alcohol_status = detect_alcohol(
                alcohol,
                threshold
            )

            col1, col2 = st.columns(2)

            col1.metric("Alcohol Sensor Reading", alcohol)
            col2.metric("Detection Threshold", threshold)

            if alcohol_status == "ALCOHOL DETECTED":
                st.error("⚠️ Alcohol Detected")
            else:
                st.success("✅ Alcohol Sensor Normal")

            st.caption("Illustrative simulation threshold: 500")

            st.divider()
            # ==========================================
            # ACCIDENT DETECTION
            # ==========================================

            st.markdown("### 🚨 Accident Monitoring")

            col1, col2 = st.columns(2)

            col1.metric(
                "Acceleration Magnitude",
                round(acceleration, 2)
            )

            col2.metric(
                "Gyroscope Magnitude",
                round(gyroscope, 2)
            )

            if accident_status == "ACCIDENT DETECTED":

                st.error("🚨 ACCIDENT DETECTED")

                st.warning(
                    "Abnormal motion and rotation detected."
                )

            else:

                st.success(
                    "🟢 NORMAL - No Accident Detected"
                )

            st.metric(
                "Accident Status",
                accident_status
            )

            st.divider()


            # ==========================================
            # RULE BASED SEVERITY
            # ==========================================

            st.markdown(
                "### 📊 Accident Severity Classification"
            )

            st.metric(
                "Rule-Based Severity",
                severity
            )

            if severity == "HIGH":

                st.error("🔴 HIGH SEVERITY")

            elif severity == "MEDIUM":

                st.warning("🟡 MEDIUM SEVERITY")

            elif severity == "LOW":

                st.info("🟢 LOW SEVERITY")

            else:

                st.success("NORMAL CONDITION")

            st.divider()


            # ==========================================
            # AI MODELS
            # ==========================================

            st.markdown(
                "### 🤖 AI-Based Severity Analysis"
            )

            try:

                with st.spinner(
                    "AI Models Analysing Sensor Data..."
                ):

                    (
                        xgb_model,
                        xgb_accuracy,
                        bilstm_model,
                        bilstm_accuracy
                    ) = load_ai_models()

                    xgb_prediction = predict_severity(
                        xgb_model,
                        acceleration,
                        gyroscope
                    )

                    st.session_state.sensor_sequence.append(
                        [acceleration, gyroscope]
                    )

                    if len(
                        st.session_state.sensor_sequence
                    ) > 10:

                        st.session_state.sensor_sequence.pop(0)

                    prediction_sequence = list(
                        st.session_state.sensor_sequence
                    )

                    

                    while len(prediction_sequence) < 10:

                        prediction_sequence.insert(
                            0,
                            prediction_sequence[0]
                        )

                    bilstm_prediction = predict_bilstm(
                        bilstm_model,
                        prediction_sequence
                    )

                    final_prediction = combine_evidence(
                        xgb_prediction,
                        bilstm_prediction
                    )

                st.success("AI Analysis Completed")

                col1, col2 = st.columns(2)

                with col1:

                    st.markdown("#### XGBoost")

                    st.metric(
                        "Predicted Severity",
                        xgb_prediction
                    )

                    st.metric(
                        "Model Accuracy",
                        f"{xgb_accuracy * 100:.2f}%"
                    )

                with col2:

                    st.markdown("#### BiLSTM")

                    st.metric(
                        "Predicted Severity",
                        bilstm_prediction
                    )

                    st.metric(
                        "Model Accuracy",
                        f"{bilstm_accuracy * 100:.2f}%"
                    )

                st.divider()


                # ======================================
                # EVIDENCE FUSION
                # ======================================

                st.markdown(
                    "### 🔗 Dempster-Shafer Inspired Evidence Fusion"
                )

                st.metric(
                    "Final Combined Severity",
                    final_prediction
                )

                if final_prediction == "HIGH":

                    st.error("🔴 HIGH SEVERITY ALERT")

                elif final_prediction == "MEDIUM":

                    st.warning("🟡 MEDIUM SEVERITY ALERT")

                elif final_prediction == "LOW":

                    st.info("🟢 LOW SEVERITY ALERT")

                else:

                    st.success("🟢 NORMAL CONDITION")

                st.caption(
                    "Fusion uses simplified weighted prediction averaging, "
                    "not a complete mathematical Dempster-Shafer implementation."
                )

                st.caption(
                    "AI models use synthetic simulation training data. "
                    "Displayed accuracy is not real-world accident prediction accuracy."
                )

                st.divider()


                # ======================================
                # EMERGENCY RESPONSE
                # ======================================

                st.markdown(
                    "### 🚑 Emergency Response Center"
                )

                alert = emergency_alert(final_prediction)

                st.info(alert["message"])

                if alert["buzzer"]:

                    st.error("🔔 BUZZER: ON")

                else:

                    st.success("🔔 BUZZER: OFF")

                if alert["rider_sms"]:

                    st.warning(
                        "📩 Rider SMS Sent (Simulation)"
                    )


                # ======================================
                # HIGH SEVERITY RESPONSE
                # ======================================

                if final_prediction == "HIGH":

                    if st.session_state.high_alert_start is None:

                        st.session_state.high_alert_start = time.time()

                        st.session_state.rider_safe = False

                        st.session_state.family_alert_time = None

                        st.session_state["108_alert_sent"] = False

                    st.markdown(
                        "#### 🧍 Rider Confirmation"
                    )

                    response = st.selectbox(
                        "Rider Response",
                        ["No Response", "I am Safe"],
                        key="rider_response"
                    )

                    if response == "I am Safe":

                        st.session_state.rider_safe = True

                    if st.session_state.rider_safe:

                        st.success(
                            rider_confirmation("YES")
                        )

                        st.success(
                            "Further Emergency Alerts Stopped"
                        )

                    else:

                        elapsed = (
                            time.time()
                            - st.session_state.high_alert_start
                        )

                        remaining = max(
                            0,
                            60 - int(elapsed)
                        )

                        if elapsed < 60:

                            st.warning(
                                f"Waiting for rider confirmation: "
                                f"{remaining} seconds"
                            )

                        else:

                            st.error(
                                "No Rider Response Received"
                            )

                            if st.session_state.family_alert_time is None:

                                st.session_state.family_alert_time = time.time()

                                st.warning(
                                    rider_confirmation("NO")
                                )

                            st.markdown(
                                "#### 👨‍👩‍👧 Family Emergency Alert"
                            )

                            st.write(family_alert())

                            family_elapsed = (
                                time.time()
                                - st.session_state.family_alert_time
                            )

                            family_remaining = max(
                                0,
                                60 - int(family_elapsed)
                            )

                            if family_elapsed < 60:

                                st.warning(
                                    f"Waiting after family alert: "
                                    f"{family_remaining} seconds"
                                )

                            else:

                                if not st.session_state["108_alert_sent"]:

                                    st.error(
                                        emergency_108_alert()
                                    )

                                    st.session_state["108_alert_sent"] = True

                                else:

                                    st.error(
                                        "108 Emergency Alert Already Sent (Simulation)"
                                    )

                else:

                    st.info(
                        "Waiting for HIGH severity condition..."
                    )

                    st.session_state.high_alert_start = None

                    st.session_state.rider_safe = False

                    st.session_state.family_alert_time = None

                    st.session_state["108_alert_sent"] = False

                    st.session_state.rider_response = "No Response"

                st.caption(
                    "All SMS and emergency alerts are simulated. "
                    "No real messages or calls are sent."
                )

            except Exception as e:

                st.error(f"AI Model Error: {e}")


            # ==========================================
            # CAMERA DETECTION INFORMATION
            # ==========================================

            st.divider()

            st.markdown(
                "### 📷 Camera and Sensor Integration"
            )

            if st.session_state.yolo_detection_done:

                st.success(
                    "YOLOv12 Camera Data Available"
                )

                st.write(
                    "Detected Road Objects:",
                    st.session_state.yolo_detected_objects
                )

                st.info(
                    "YOLO object detection alone does not confirm an accident."
                )

            else:

                st.warning(
                    "Camera Detection Not Started Yet"
                )


            # ==========================================
            # BUZZER
            # ==========================================

            st.divider()

            st.markdown("### 🔔 Buzzer Monitoring")

            if accident_status == "ACCIDENT DETECTED":

                st.error("ACCIDENT BUZZER: ON")

            else:

                st.success("ACCIDENT BUZZER: OFF")

            if alcohol_status == "ALCOHOL DETECTED":

                st.warning("Separate Alcohol Warning Active")

            st.caption(
                "Alcohol warning and accident buzzer are separate. "
                "All sensor readings are simulated."
            )


        # ==============================================
        # RUN SENSOR DASHBOARD
        # ==============================================

        sensor_dashboard(mode)


        # ==============================================
        # LIVE DASHBOARD VIDEO MONITORING
        # ==============================================

        st.divider()

        render_html(
            """
            <div class="section-label">
                06 / LIVE ROAD VISION
            </div>

            <h2>Live Road Video Monitoring</h2>

            <div class="section-description">
                YOLOv12-based road object detection and video analysis.
            </div>
            """
        )

        if st.button(
            "▶ Start Live Road Video Detection",
            key="live_dashboard_video"
        ):

            run_yolo_detection()

        if st.session_state.yolo_detection_done:

            display_yolo_video()

        else:

            st.info(
                "Click Start Live Road Video Detection to process and display the road video."
            )

    else:

        st.info(
            "Wear Helmet and Connect Mobile to Activate Sensor Monitoring."
        )

# =====================================================
# AI ANALYSIS PAGE
# =====================================================

elif page == "AI Analysis":

    render_html(
        """
        <div class="section-label">
            03 / INTELLIGENCE ENGINE
        </div>

        <h2>AI Prediction Center</h2>

        <div class="section-description">
            Machine learning models for simulated accident severity classification.
        </div>
        """
    )

    col1, col2 = st.columns(2)

    with col1:

        render_html(
            """
            <div class="glass-card">
                <div class="glass-icon">🌳</div>
                <div class="glass-title">XGBoost Classifier</div>
                <div class="glass-description">
                    Analyses motion sensor features to predict accident severity.
                </div>
            </div>
            """
        )

    with col2:

        render_html(
            """
            <div class="glass-card">
                <div class="glass-icon">🧠</div>
                <div class="glass-title">Bidirectional LSTM</div>
                <div class="glass-description">
                    Analyses a sequence of sensor readings for severity prediction.
                </div>
            </div>
            """
        )

    st.write("")

    if st.button("Load AI Models"):

        try:

            with st.spinner("Training AI Models..."):

                (
                    xgb_model,
                    xgb_accuracy,
                    bilstm_model,
                    bilstm_accuracy
                ) = load_ai_models()

            st.success("AI Models Loaded Successfully")

            col1, col2 = st.columns(2)

            col1.metric(
                "XGBoost Accuracy",
                f"{xgb_accuracy * 100:.2f}%"
            )

            col2.metric(
                "BiLSTM Accuracy",
                f"{bilstm_accuracy * 100:.2f}%"
            )

            st.caption(
                "These values are measured on synthetic test data only."
            )

        except Exception as e:

            st.error(f"AI Model Error: {e}")


# =====================================================
# ROAD VISION PAGE
# =====================================================

elif page == "Road Vision":

    render_html(
        """
        <div class="section-label">
            04 / COMPUTER VISION
        </div>

        <h2>YOLOv12 Road Vision Center</h2>

        <div class="section-description">
            Road object detection using the supplied road video.
        </div>
        """
    )

    render_html(
        """
        <div class="glass-card">
            <div class="glass-icon">🚦</div>
            <div class="glass-title">
                Intelligent Road Object Detection
            </div>
            <div class="glass-description">
                Detect vehicles, road users and traffic objects using YOLOv12.
            </div>
        </div>
        """
    )

    st.write("")

    # EXISTING ROAD VIDEO

    st.markdown("### 🎬 Existing Road Video Detection")

    if st.button(
        "▶ Start Road Video Detection",
        key="road_vision_start"
    ):

        run_yolo_detection()

    if st.session_state.yolo_detection_done:

        display_yolo_video()

    st.divider()

    # UPLOAD VIDEO

    st.markdown("### 📁 Upload Your Own Road Video")

    uploaded_video = st.file_uploader(
        "Choose a video",
        type=["mp4", "avi", "mov", "mkv"],
        key="customer_road_video"
    )

    if uploaded_video is not None:

        st.video(uploaded_video)

        if st.button(
            "▶ Start Uploaded Video Detection",
            key="upload_video_detection"
        ):

            try:

                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=Path(uploaded_video.name).suffix
                ) as temp_file:

                    temp_file.write(
                        uploaded_video.getbuffer()
                    )

                    input_path = temp_file.name

                with st.spinner(
                    "YOLOv12 analysing uploaded video..."
                ):

                    output_path, detected_objects = detect_objects(
                        input_path
                    )

                    st.session_state.yolo_video_path = str(
                        Path(output_path).resolve()
                    )

                    st.session_state.yolo_detected_objects = sorted(
                        list(detected_objects)
                    )

                    st.session_state.yolo_detection_done = True

                st.success(
                    "Uploaded Video Detection Completed!"
                )

            except Exception as e:

                st.error(
                    f"Uploaded Video Detection Error: {e}"
                )

        if st.session_state.yolo_detection_done:

            display_yolo_video()

    st.divider()

    # WEBCAM DETECTION

    st.markdown("### 📷 Live Webcam Detection")

    st.info(
        "Allow camera permission when your browser asks for access."
    )

    webrtc_streamer(
        key="smart-helmet-webcam",
        mode=WebRtcMode.SENDRECV,
        video_frame_callback=webcam_detection,
        media_stream_constraints={
            "video": True,
            "audio": False
        },
        async_processing=True
    )

    st.caption(
        "Use the webcam Start/Stop control to turn camera detection ON or OFF."
    )


# =====================================================
# EMERGENCY CENTER PAGE
# =====================================================

elif page == "Emergency Center":

    render_html(
        """
        <div class="section-label">
            05 / EMERGENCY RESPONSE
        </div>

        <h2>Emergency Response Center</h2>

        <div class="section-description">
            Simulated rider, family and emergency response workflow.
        </div>
        """
    )

    col1, col2 = st.columns(2)

    with col1:

        render_html(
            """
            <div class="glass-card">
                <div class="glass-icon">🔔</div>
                <div class="glass-title">Smart Buzzer</div>
                <div class="glass-description">
                    Simulated buzzer activation during accident alerts.
                </div>
            </div>
            """
        )

    with col2:

        render_html(
            """
            <div class="glass-card">
                <div class="glass-icon">📩</div>
                <div class="glass-title">Emergency Notifications</div>
                <div class="glass-description">
                    Simulated rider and family notification workflow.
                </div>
            </div>
            """
        )

    st.write("")

    st.info(
        "Emergency response is activated through the Live Dashboard "
        "when the AI prediction reaches HIGH severity."
    )

    st.warning(
        "The SMS, family alerts and 108 notifications are simulation outputs. "
        "No real messages or calls are sent."
    )


# =====================================================
# FOOTER
# =====================================================

st.divider()

render_html(
    """
    <div style="
        text-align:center;
        padding:25px 10px;
        background:rgba(25,45,54,0.65);
        border:1px solid rgba(155,184,191,0.20);
        border-radius:20px;
        backdrop-filter:blur(15px);
    ">

        <div style="
            font-size:24px;
            font-weight:850;
            color:#55C5D0;
        ">
            🪖 SMART HELMET AI
        </div>

        <p style="
            color:#AFC7CC;
            font-size:13px;
        ">
            Intelligent Road Safety Monitoring System
        </p>

        <p style="
            color:#829DA4;
            font-size:11px;
        ">
            AI | IoT Simulation | Computer Vision | Emergency Response
        </p>

        <p style="
            color:#829DA4;
            font-size:10px;
        ">
            Software Simulation Prototype - Not a certified real-world safety system.
        </p>

    </div>
    """
)