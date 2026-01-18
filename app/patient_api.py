from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import requests

from fastapi import Body
import threading
import json
import os

app = FastAPI(title="Medical Reminder API", description="API for accessing patient names and phone numbers.")

# In-memory alarm time (default: 09:00)
ALARM_FILE = "alarm_time.json"
alarm_time = "09:00"
if os.path.exists(ALARM_FILE):
    with open(ALARM_FILE) as f:
        alarm_time = json.load(f).get("alarm_time", "09:00")

@app.get("/alarm", summary="Get current alarm time", tags=["Admin"])
def get_alarm():
    return {"alarm_time": alarm_time}

@app.post("/alarm", summary="Set daily alarm time (HH:MM, 24h)", tags=["Admin"])
def set_alarm(time: str = Body(..., embed=True, example="08:30")):
    global alarm_time
    alarm_time = time
    with open(ALARM_FILE, "w") as f:
        json.dump({"alarm_time": alarm_time}, f)
    return {"alarm_time": alarm_time}

# Dummy patient data (replace with DB in production)
patients = [
    {
        "name": "Ramesh Kumar",
        "phone": "+91 85910 25231"
    },
    {
        "name": "Anita Deshmukh",
        "phone": "+91 83559 27151"
    },
    {
        "name": "Suresh Patil",
        "phone": "+91 85910 25231"
    }
]

class Patient(BaseModel):
    name: str
    phone: str
    appointment_date: str = None
    appointment_time: str = None
    doctor: str = None
@app.post("/patients", response_model=Patient, summary="Add a new patient", tags=["Patients"])
def add_patient(patient: Patient):
    # Prevent duplicate phone numbers
    for p in patients:
        if p["phone"] == patient.phone:
            raise HTTPException(status_code=400, detail="Patient with this phone already exists")
    patients.append(patient.dict())
    return patient

@app.delete("/patients/{phone}", summary="Delete a patient by phone", tags=["Patients"])
def delete_patient(phone: str):
    for i, p in enumerate(patients):
        if p["phone"] == phone:
            patients.pop(i)
            return {"status": "deleted"}
    raise HTTPException(status_code=404, detail="Patient not found")

@app.get("/patients", response_model=List[Patient], summary="Get all patients", tags=["Patients"])
def get_patients():
    """Returns a list of all patients with their names and phone numbers."""
    return patients


class MessageRequest(BaseModel):
    message: str


# New endpoint: send notifications to all users with a given appointment_date
from fastapi import Query

@app.post("/send_notifications", summary="Send WhatsApp notifications for a specific appointment date", tags=["Patients"])
def send_notifications_for_date(appointment_date: str = Query(..., example="2026-01-18"), req: MessageRequest = None):
    """Send WhatsApp messages to all patients with the given appointment_date."""
    notified = []
    for patient in patients:
        if patient.get("appointment_date") == appointment_date:
            BAILEYS_URL = "http://localhost:3000/send"
            try:
                r = requests.post(
                    BAILEYS_URL,
                    json={"to": patient["phone"], "message": req.message},
                    timeout=5
                )
                notified.append({"phone": patient["phone"], "status": "sent", "response": r.json()})
            except Exception as e:
                notified.append({"phone": patient["phone"], "status": "error", "error": str(e)})
    return {"notified": notified}
