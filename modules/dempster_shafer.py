# Dempster-Shafer Evidence Fusion

def combine_evidence(xgboost_prediction, bilstm_prediction):

    severity_values = {
        "NORMAL": 0,
        "LOW": 1,
        "MEDIUM": 2,
        "HIGH": 3
    }

    xgb_value = severity_values[xgboost_prediction]

    bilstm_value = severity_values[bilstm_prediction]

    # Combine predictions

    final_value = round(
        (xgb_value * 0.5) + (bilstm_value * 0.5)
    )

    severity_labels = {
        0: "NORMAL",
        1: "LOW",
        2: "MEDIUM",
        3: "HIGH"
    }

    return severity_labels[final_value]