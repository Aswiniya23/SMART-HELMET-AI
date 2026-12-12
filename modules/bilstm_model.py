import numpy as np
import tensorflow as tf

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import (
    Input,
    Bidirectional,
    LSTM,
    Dense,
    Dropout
)

from sklearn.model_selection import train_test_split


# Set Random Seed

np.random.seed(42)
tf.random.set_seed(42)


# Generate Simulated Time-Series Dataset

def generate_bilstm_dataset():

    X = []
    y = []

    for i in range(2000):

        sequence = []

        for t in range(10):

            acceleration = np.random.uniform(8, 30)
            gyroscope = np.random.uniform(5, 300)

            sequence.append([
                acceleration,
                gyroscope
            ])

        # Use the final sensor reading for classification

        acceleration = sequence[-1][0]
        gyroscope = sequence[-1][1]

        if acceleration > 18 and gyroscope > 200:

            severity = 3

        elif acceleration > 12 and gyroscope > 80:

            severity = 2

        elif acceleration > 10:

            severity = 1

        else:

            severity = 0

        X.append(sequence)
        y.append(severity)

    return np.array(X), np.array(y)


# Train BiLSTM Model

def train_bilstm():

    X, y = generate_bilstm_dataset()

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    model = Sequential([

        Input(shape=(10, 2)),

        Bidirectional(
            LSTM(32)
        ),

        Dropout(0.2),

        Dense(16, activation="relu"),

        Dense(4, activation="softmax")

    ])

    model.compile(
        optimizer="adam",
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"]
    )

    model.fit(
        X_train,
        y_train,
        epochs=10,
        batch_size=32,
        verbose=0
    )

    loss, accuracy = model.evaluate(
        X_test,
        y_test,
        verbose=0
    )

    return model, accuracy


# Predict Accident Severity

def predict_bilstm(model, sensor_sequence):

    input_data = np.array(
        sensor_sequence,
        dtype=np.float32
    ).reshape(1, 10, 2)

    prediction = model.predict(
        input_data,
        verbose=0
    )

    predicted_class = np.argmax(
        prediction[0]
    )

    severity_labels = {
        0: "NORMAL",
        1: "LOW",
        2: "MEDIUM",
        3: "HIGH"
    }

    return severity_labels[int(predicted_class)]
