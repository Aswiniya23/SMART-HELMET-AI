import time


# Emergency Alert Simulation

def emergency_alert(severity):

    alert_data = {
        "buzzer": False,
        "rider_sms": False,
        "family_sms": False,
        "emergency_108": False,
        "message": "No Emergency"
    }

    if severity == "NORMAL":

        alert_data["message"] = "Rider is Safe"

    elif severity == "LOW":

        alert_data["buzzer"] = True

        alert_data["message"] = "Low Severity - Buzzer Activated"

    elif severity == "MEDIUM":

        alert_data["buzzer"] = True

        alert_data["rider_sms"] = True

        alert_data["message"] = "Medium Severity - Rider SMS Alert"

    elif severity == "HIGH":

        alert_data["buzzer"] = True

        alert_data["rider_sms"] = True

        alert_data["message"] = "High Severity - Rider Confirmation Required"

    return alert_data


# Rider Confirmation

def rider_confirmation(response):

    if response == "YES":

        return "RIDER CONFIRMED SAFE"

    else:

        return "NO RESPONSE - FAMILY ALERT REQUIRED"


# Family Alert

def family_alert():

    return {
        "contact_1": "Family SMS Sent (Simulation)",
        "contact_2": "Family SMS Sent (Simulation)",
        "contact_3": "Family SMS Sent (Simulation)"
    }


# Emergency 108 Alert

def emergency_108_alert():

    return "108 EMERGENCY ALERT SENT (SIMULATION)"