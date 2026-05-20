#!/usr/bin/env python3
"""
AI Hospital Assistant - Complete Project Generator
Run this script once to create ALL project files
"""

import os
import sys

# ============================================================
# CREATE PROJECT STRUCTURE
# ============================================================

def create_project():
    # Create directories
    os.makedirs("ai-hospital-assistant/static/images", exist_ok=True)
    os.makedirs("ai-hospital-assistant/static/css", exist_ok=True)
    os.makedirs("ai-hospital-assistant/static/js", exist_ok=True)
    os.makedirs("ai-hospital-assistant/templates", exist_ok=True)
    
    os.chdir("ai-hospital-assistant")
    
    # ============================================================
    # FILE 1: app.py
    # ============================================================
    with open("app.py", "w", encoding="utf-8") as f:
        f.write('''from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from supabase import create_client, Client
from dotenv import load_dotenv
import os
from datetime import datetime

load_dotenv()

app = Flask(__name__)
CORS(app)

# Supabase setup
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY) if SUPABASE_URL and SUPABASE_KEY else None


# ========== FRONTEND ==========
@app.route("/")
def index():
    return render_template("index.html")


# ========== DOCTORS ==========
@app.route("/api/doctors", methods=["GET"])
def get_doctors():
    try:
        if supabase:
            response = supabase.table("doctors").select("*").execute()
            return jsonify(response.data)
        return jsonify(MOCK_DOCTORS)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/doctors/<int:doctor_id>", methods=["GET"])
def get_doctor(doctor_id):
    try:
        if supabase:
            response = supabase.table("doctors").select("*").eq("id", doctor_id).single().execute()
            return jsonify(response.data)
        doctor = next((d for d in MOCK_DOCTORS if d["id"] == doctor_id), None)
        return jsonify(doctor) if doctor else (jsonify({"error": "Not found"}), 404)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ========== HOSPITALS ==========
@app.route("/api/hospitals/<code>", methods=["GET"])
def get_hospital(code):
    try:
        if supabase:
            response = supabase.table("hospitals").select("*").eq("code", code.upper()).single().execute()
            return jsonify(response.data)
        hospital = MOCK_HOSPITALS.get(code.upper())
        return jsonify(hospital) if hospital else (jsonify({"error": "Hospital not found"}), 404)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/hospitals/register", methods=["POST"])
def register_hospital():
    try:
        data = request.json
        required = ["name", "city", "type", "address", "contact", "phone", "email"]
        if not all(data.get(f) for f in required):
            return jsonify({"error": "Missing required fields"}), 400
        if supabase:
            response = supabase.table("hospital_registrations").insert(data).execute()
            return jsonify({"success": True, "data": response.data})
        return jsonify({"success": True, "message": "Registration received (mock)"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ========== APPOINTMENTS ==========
@app.route("/api/appointments", methods=["POST"])
def create_appointment():
    try:
        data = request.json
        appointment = {
            "doctor_id": data.get("doctor_id"),
            "patient_name": data.get("patient_name", "Guest"),
            "appointment_date": data.get("date"),
            "appointment_time": data.get("time"),
            "status": "pending",
            "created_at": datetime.utcnow().isoformat()
        }
        if supabase:
            response = supabase.table("appointments").insert(appointment).execute()
            return jsonify({"success": True, "data": response.data})
        return jsonify({"success": True, "data": appointment})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/appointments/<patient_id>", methods=["GET"])
def get_appointments(patient_id):
    try:
        if supabase:
            response = supabase.table("appointments").select("*").eq("patient_id", patient_id).execute()
            return jsonify(response.data)
        return jsonify([])
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ========== AI CHAT ==========
@app.route("/api/chat", methods=["POST"])
def chat():
    try:
        data = request.json
        message = data.get("message", "").lower()
        response = analyze_symptoms(message)
        if supabase:
            supabase.table("chat_logs").insert({
                "user_message": data.get("message"),
                "ai_response": response["response"],
                "risk_level": response["risk"],
                "specialist": response["spec"],
                "created_at": datetime.utcnow().isoformat()
            }).execute()
        return jsonify(response)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def analyze_symptoms(message):
    rules = [
        {"triggers": ["chest", "heart", "cardiac"], "risk": "high", "spec": "Cardiologist", "specIcon": "❤️‍🩹", "response": "⚠️ Chest pain requires urgent attention. Call 1122 immediately if severe. I strongly recommend seeing a Cardiologist right away.", "docs": [0, 7]},
        {"triggers": ["fever", "headache", "temperature", "flu"], "risk": "medium", "spec": "General Physician", "specIcon": "👨‍⚕️", "response": "Based on your symptoms, this could be viral fever or flu. Rest and stay well hydrated. Monitor your temperature. Consult a General Physician if symptoms persist beyond 3 days.", "docs": [1, 2]},
        {"triggers": ["skin", "rash", "itch", "allergy"], "risk": "low", "spec": "Dermatologist", "specIcon": "🔬", "response": "Skin issues like rashes or itching can have many causes. Avoid scratching, keep area clean and dry. See a Dermatologist for proper diagnosis.", "docs": [5]},
        {"triggers": ["child", "baby", "kid", "pediatric"], "risk": "low", "spec": "Pediatrician", "specIcon": "👶", "response": "For children''s health concerns, monitor temperature, breathing, and hydration. Keep the child calm. See a Pediatrician promptly.", "docs": [3]},
        {"triggers": ["migraine", "head pain", "head"], "risk": "low", "spec": "Neurologist", "specIcon": "🧠", "response": "Headaches can range from tension to migraines. Rest in a quiet dark room, stay hydrated. If frequent or severe, see a Neurologist.", "docs": [4]},
        {"triggers": ["bone", "joint", "fracture", "ortho"], "risk": "medium", "spec": "Orthopedist", "specIcon": "🦴", "response": "Bone or joint issues need proper evaluation. Immobilize the area and avoid putting weight on it. See an Orthopedist soon.", "docs": [6]},
    ]
    for rule in rules:
        if any(trigger in message for trigger in rule["triggers"]):
            return rule
    return {"risk": "low", "spec": "General Physician", "specIcon": "👨‍⚕️", "response": "Please describe your symptoms in more detail — location of pain, duration, severity (1–10), and any other changes you''ve noticed.", "docs": [1, 2]}


MOCK_DOCTORS = [
    {"id": 1, "name": "Dr. Ali Khan", "init": "AK", "spec": "Cardiologist", "rating": 4.8, "reviews": 120, "dist": "2.1 km", "avail": "Today", "degree": "MBBS, FCPS – Cardiology"},
    {"id": 2, "name": "Dr. Sara Ahmed", "init": "SA", "spec": "General Physician", "rating": 4.7, "reviews": 98, "dist": "2.8 km", "avail": "Today", "degree": "MBBS, FCPS – General Medicine"},
    {"id": 3, "name": "Dr. Usman Tariq", "init": "UT", "spec": "General Physician", "rating": 4.6, "reviews": 75, "dist": "3.4 km", "avail": "Tomorrow", "degree": "MBBS, FCPS – Medicine"},
    {"id": 4, "name": "Dr. Hina Fatima", "init": "HF", "spec": "Pediatrician", "rating": 4.9, "reviews": 150, "dist": "3.8 km", "avail": "Today", "degree": "MBBS, FCPS – Pediatrics"},
    {"id": 5, "name": "Dr. Kamran Shah", "init": "KS", "spec": "Neurologist", "rating": 4.5, "reviews": 60, "dist": "4.2 km", "avail": "Tomorrow", "degree": "MBBS, FCPS – Neurology"},
    {"id": 6, "name": "Dr. Farah Naz", "init": "FN", "spec": "Dermatologist", "rating": 4.8, "reviews": 110, "dist": "1.9 km", "avail": "Today", "degree": "MBBS, FCPS – Dermatology"},
    {"id": 7, "name": "Dr. Bilal Ahmed", "init": "BA", "spec": "Orthopedist", "rating": 4.4, "reviews": 45, "dist": "5.1 km", "avail": "Today", "degree": "MBBS, FCPS – Orthopedics"},
    {"id": 8, "name": "Dr. Nadia Malik", "init": "NM", "spec": "Cardiologist", "rating": 4.7, "reviews": 88, "dist": "3.0 km", "avail": "Tomorrow", "degree": "MBBS, FCPS – Cardiology"},
]

MOCK_HOSPITALS = {
    "PKHI001": {"code": "PKHI001", "name": "Aga Khan University Hospital", "address": "Stadium Road, Karachi, Sindh", "services": ["Cardiology","Neurology","Pediatrics","Oncology","Emergency","ICU","Lab","Pharmacy"]},
    "PKLH002": {"code": "PKLH002", "name": "Shaukat Khanum Memorial Cancer Hospital", "address": "Johar Town, Lahore, Punjab", "services": ["Oncology","Radiation Therapy","Radiology","Pharmacy","Lab","ICU","Surgery"]},
    "PKIS003": {"code": "PKIS003", "name": "Pakistan Institute of Medical Sciences", "address": "G-8/3, Islamabad, ICT", "services": ["General Medicine","Surgery","Gynecology","Pediatrics","Emergency","Cardiology","Neurology"]},
}


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
''')
    
    # ============================================================
    # FILE 2: requirements.txt
    # ============================================================
    with open("requirements.txt", "w") as f:
        f.write("flask==3.0.0\nflask-cors==4.0.0\nsupabase==2.3.0\npython-dotenv==1.0.0\ngunicorn==21.2.0\n")
    
    # ============================================================
    # FILE 3: .env.example
    # ============================================================
    with open(".env.example", "w") as f:
        f.write("SUPABASE_URL=https://your-project-ref.supabase.co\nSUPABASE_KEY=your-anon-public-key-here\nPORT=5000\n")
    
    # ============================================================
    # FILE 4: .gitignore
    # ============================================================
    with open(".gitignore", "w") as f:
        f.write(".env\n__pycache__/\n*.pyc\n*.pyo\nvenv/\n.venv/\nenv/\n.DS_Store\n*.log\n.idea/\n.vscode/\ndist/\nbuild/\n*.egg-info/\n")
    
    # ============================================================
    # FILE 5: Procfile
    # ============================================================
    with open("Procfile", "w") as f:
        f.write("web: gunicorn app:app\n")
    
    # ============================================================
    # FILE 6: runtime.txt
    # ============================================================
    with open("runtime.txt", "w") as f:
        f.write("python-3.11.0\n")
    
    # ============================================================
    # FILE 7: supabase_schema.sql
    # ============================================================
    with open("supabase_schema.sql", "w", encoding="utf-8") as f:
        f.write("""-- =============================================
-- AI HOSPITAL ASSISTANT - SUPABASE SCHEMA
-- =============================================

CREATE TABLE IF NOT EXISTS doctors (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    init TEXT,
    spec TEXT NOT NULL,
    rating DECIMAL(2,1) DEFAULT 4.5,
    reviews INTEGER DEFAULT 0,
    dist TEXT,
    avail TEXT DEFAULT 'Today',
    degree TEXT,
    hospital TEXT,
    city TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS hospitals (
    id SERIAL PRIMARY KEY,
    code TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    address TEXT,
    city TEXT,
    services JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS hospital_registrations (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    reg_no TEXT,
    city TEXT,
    type TEXT,
    address TEXT,
    beds INTEGER,
    emergency TEXT,
    contact TEXT,
    designation TEXT,
    phone TEXT,
    email TEXT,
    website TEXT,
    services JSONB,
    status TEXT DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS appointments (
    id SERIAL PRIMARY KEY,
    doctor_id INTEGER REFERENCES doctors(id),
    patient_id TEXT,
    patient_name TEXT,
    appointment_date DATE,
    appointment_time TEXT,
    status TEXT DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS chat_logs (
    id SERIAL PRIMARY KEY,
    user_id TEXT,
    user_message TEXT,
    ai_response TEXT,
    risk_level TEXT,
    specialist TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

INSERT INTO doctors (name, init, spec, rating, reviews, dist, avail, degree, hospital, city) VALUES
('Dr. Ali Khan', 'AK', 'Cardiologist', 4.8, 120, '2.1 km', 'Today', 'MBBS, FCPS – Cardiology', 'Aga Khan Hospital', 'Karachi'),
('Dr. Sara Ahmed', 'SA', 'General Physician', 4.7, 98, '2.8 km', 'Today', 'MBBS, FCPS – General Medicine', 'City Medical Center', 'Karachi'),
('Dr. Usman Tariq', 'UT', 'General Physician', 4.6, 75, '3.4 km', 'Tomorrow', 'MBBS, FCPS – Medicine', 'Health Care Plus', 'Lahore'),
('Dr. Hina Fatima', 'HF', 'Pediatrician', 4.9, 150, '3.8 km', 'Today', 'MBBS, FCPS – Pediatrics', 'Children Clinic', 'Karachi'),
('Dr. Kamran Shah', 'KS', 'Neurologist', 4.5, 60, '4.2 km', 'Tomorrow', 'MBBS, FCPS – Neurology', 'Neuro Care', 'Islamabad'),
('Dr. Farah Naz', 'FN', 'Dermatologist', 4.8, 110, '1.9 km', 'Today', 'MBBS, FCPS – Dermatology', 'Skin Care Clinic', 'Lahore'),
('Dr. Bilal Ahmed', 'BA', 'Orthopedist', 4.4, 45, '5.1 km', 'Today', 'MBBS, FCPS – Orthopedics', 'Bone & Joint Clinic', 'Karachi'),
('Dr. Nadia Malik', 'NM', 'Cardiologist', 4.7, 88, '3.0 km', 'Tomorrow', 'MBBS, FCPS – Cardiology', 'Heart Care Center', 'Rawalpindi');

INSERT INTO hospitals (code, name, address, city, services) VALUES
('PKHI001', 'Aga Khan University Hospital', 'Stadium Road, Karachi', 'Karachi', '["Cardiology","Neurology","Pediatrics","Oncology","Emergency","ICU","Lab","Pharmacy"]'),
('PKLH002', 'Shaukat Khanum Memorial Cancer Hospital', 'Johar Town, Lahore', 'Lahore', '["Oncology","Radiation Therapy","Radiology","Pharmacy","Lab","ICU","Surgery"]'),
('PKIS003', 'Pakistan Institute of Medical Sciences', 'G-8/3, Islamabad', 'Islamabad', '["General Medicine","Surgery","Gynecology","Pediatrics","Emergency","Cardiology","Neurology"]');
""")
    
 