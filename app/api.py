from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
import datetime
import requests

app = FastAPI()

# Dummy patient data (replace with DB in production)
patients = [
    {
        "name": "Ramesh Kumar",
        "phone": "+91 85910 25231",
        "appointment_date": "2026-01-18",
        "appointment_time": "10:30 AM",
        "doctor": "Dr. Sharma"
    },
    {
        "name": "Anita Deshmukh",
        "phone": "+91 83559 27151",
        "appointment_date": "2026-01-18",
        "appointment_time": "02:00 PM",
        "doctor": "Dr. Mehta"
    },
    {
        "name": "Suresh Patil",
        "phone": "+91 85910 25231",
        "appointment_date": "2026-01-19",
        "appointment_time": "11:00 AM",
        "doctor": "Dr. Rao"
    }
]

class Patient(BaseModel):
    name: str
    phone: str
    appointment_date: str
    appointment_time: str
    doctor: str

@app.get("/patients", response_model=List[Patient])
def get_patients():
    return patients

@app.get("/patients/{phone}", response_model=Patient)
def get_patient_by_phone(phone: str):
    for patient in patients:
        if patient["phone"] == phone:
            return patient
    return {"error": "Patient not found"}

