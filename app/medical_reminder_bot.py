import requests
import datetime
import time
import json
import os

# ----------------------------------
# CONFIG
# ----------------------------------
BAILEYS_URL = "http://localhost:3000/send"
DRY_RUN = False
#True   # ← set to False when you actually want to send

# ----------------------------------
# FETCH PATIENT DATA FROM API
# ----------------------------------
def fetch_patients():
    try:
        r = requests.get("http://localhost:8001/patients", timeout=5)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        print(f"❌ Failed to fetch patients from API: {e}")
        return []

# ----------------------------------
# SEND WHATSAPP MESSAGE
# ----------------------------------
def send_whatsapp(phone, message):
    if DRY_RUN:
        print(f"🧪 DRY RUN → would send to {phone}")
        return

    try:
        r = requests.post(
            BAILEYS_URL,
            json={"to": phone, "message": message},
            timeout=5
        )
        print(f"📨 Sent to {phone} → {r.json()}")
    except Exception as e:
        print(f"❌ Failed to send to {phone}:", e)


# ----------------------------------
# CHECK & NOTIFY TODAY'S APPOINTMENTS
# ----------------------------------
def get_alarm_time():
    alarm_file = os.path.join(os.path.dirname(__file__), "alarm_time.json")
    if os.path.exists(alarm_file):
        with open(alarm_file) as f:
            return json.load(f).get("alarm_time", "09:00")
    return "09:00"

def notify_today_appointments():
    today = datetime.date.today().isoformat()
    now = datetime.datetime.now().strftime("%H:%M")
    alarm_time = get_alarm_time()
    print(f"\n🔍 Checking appointments for {today} at {now} (alarm: {alarm_time})\n")

    if now != alarm_time:
        print(f"⏰ Not alarm time ({alarm_time}), skipping notification.")
        return

    patients = fetch_patients()
    for patient in patients:
        # If appointment_date and appointment_time are present, filter for today
        if patient.get("appointment_date") == today:
            message = (
                f"🩺 Appointment Reminder\n\n"
                f"Hello {patient['name']},\n"
                f"This is a reminder for your appointment.\n\n"
                f"👨‍⚕️ Doctor: {patient.get('doctor', '-') }\n"
                f"🕒 Time: {patient.get('appointment_time', '-') }\n"
                f"📅 Date: {patient.get('appointment_date', '-') }\n\n"
                f"Please arrive 10 minutes early.\n"
                f"- Medical Assistant Bot"
            )
            send_whatsapp(patient["phone"], message)
            time.sleep(2)  # anti-ban delay

# ----------------------------------
# RUN ONCE (for testing)
# ----------------------------------
if __name__ == "__main__":
    notify_today_appointments()
