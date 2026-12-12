import numpy as np
import pandas as pd

from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score


# Generate Simulation Dataset

def generate_dataset():

    data = []

    for i in range(2000):

        acceleration = np.random.uniform(8, 35)
        gyroscope = np.random.uniform(5, 450)

        if acceleration > 18 and gyroscope > 200:

            severity = 3

        elif acceleration > 12 and gyroscope > 80:

            severity = 2

        elif acceleration > 10:

            severity = 1

        else:

            severity = 0

        data.append([
            acceleration,
            gyroscope,
            severity
        ])

    return pd.DataFrame(
        data,
        columns=[
            "acceleration",
            "gyroscope",
            "severity"
        ]
    )


# Train XGBoost Model

def train_xgboost():

    df = generate_dataset()

    X = df[
        ["acceleration", "gyroscope"]
    ]

    y = df["severity"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    model = XGBClassifier(
        n_estimators=100,
        max_depth=4,
        learning_rate=0.1,
        objective="multi:softmax",
        num_class=4,
        eval_metric="mlogloss",
        random_state=42
    )

    model.fit(
        X_train,
        y_train
    )

    predictions = model.predict(X_test)

    accuracy = accuracy_score(
        y_test,
        predictions
    )

    return model, accuracy


# Predict Accident Severity

def predict_severity(model, acceleration, gyroscope):

    input_data = pd.DataFrame(
        [[acceleration, gyroscope]],
        columns=[
            "acceleration",
            "gyroscope"
        ]
    )

    prediction = model.predict(input_data)[0]

    severity_labels = {
        0: "NORMAL",
        1: "LOW",
        2: "MEDIUM",
        3: "HIGH"
    }

    return severity_labels[int(prediction)]