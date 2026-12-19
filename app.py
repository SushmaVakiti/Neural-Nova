
import sqlite3
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

DATABASE = "triageassist.db"


# DATABASE CONNECTION
def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


# DATABASE INITIALIZATION
def init_db():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            complaint TEXT NOT NULL,
            heart_rate TEXT,
            oxygen TEXT,
            temperature TEXT,
            blood_pressure TEXT,
            respiratory_rate TEXT,
            status TEXT DEFAULT 'Awaiting review',
            registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS vitals_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT NOT NULL,
            heart_rate REAL,
            oxygen REAL,
            temperature REAL,
            blood_pressure REAL,
            respiratory_rate REAL,
            recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
        )
    """)

    connection.commit()
    connection.close()


# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# REGISTER PATIENT
@app.route("/register", methods=["POST"])
def register_patient():

    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Invalid data"
        }), 400

    name = str(data.get("name", "")).strip()
    complaint = str(data.get("complaint", "")).strip()

    try:
        age = int(data.get("age"))

        if not name or not complaint or not 1 <= age <= 120:
            raise ValueError()

    except (TypeError, ValueError):
        return jsonify({
            "success": False,
            "message": "Invalid patient details"
        }), 400

    # PRIORITY VALIDATION
    priority = str(
        data.get("priority", "Awaiting review")
    ).strip()

    if priority not in [
        "Awaiting review",
        "Urgent",
        "Critical"
    ]:
        return jsonify({
            "success": False,
            "message": "Invalid patient priority"
        }), 400

    # VITAL SIGNS
    vitals = data.get("vitals") or {}

    if not isinstance(vitals, dict):
        return jsonify({
            "success": False,
            "message": "Invalid vital signs"
        }), 400

    connection = get_db_connection()

    try:
        next_id = connection.execute(
            "SELECT COALESCE(MAX(id), 0) + 1 FROM patients"
        ).fetchone()[0]

        patient_id = "PT-" + str(next_id).zfill(3)

        # SAVE PATIENT
        connection.execute("""
            INSERT INTO patients (
                patient_id,
                name,
                age,
                complaint,
                heart_rate,
                oxygen,
                temperature,
                blood_pressure,
                respiratory_rate,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            patient_id,
            name,
            age,
            complaint,
            vitals.get("heartRate"),
            vitals.get("oxygen"),
            vitals.get("temperature"),
            vitals.get("bloodPressure"),
            vitals.get("respiratoryRate"),
            priority
        ))

        # SAVE INITIAL VITAL HISTORY
        vital_keys = [
            "heartRate",
            "oxygen",
            "temperature",
            "bloodPressure",
            "respiratoryRate"
        ]

        if any(
            vitals.get(key) not in (None, "")
            for key in vital_keys
        ):

            connection.execute("""
                INSERT INTO vitals_history (
                    patient_id,
                    heart_rate,
                    oxygen,
                    temperature,
                    blood_pressure,
                    respiratory_rate
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                patient_id,
                vitals.get("heartRate") or None,
                vitals.get("oxygen") or None,
                vitals.get("temperature") or None,
                vitals.get("bloodPressure") or None,
                vitals.get("respiratoryRate") or None
            ))

        connection.commit()

    except sqlite3.Error as error:
        connection.rollback()

        return jsonify({
            "success": False,
            "message": "Database error: " + str(error)
        }), 500

    finally:
        connection.close()

    return jsonify({
        "success": True,
        "patient_id": patient_id,
        "message": "Patient saved successfully!"
    })


# GET ALL PATIENTS
@app.route("/patients", methods=["GET"])
def get_patients():

    connection = get_db_connection()

    rows = connection.execute(
        "SELECT * FROM patients ORDER BY id DESC"
    ).fetchall()

    connection.close()

    patients = [dict(row) for row in rows]

    return jsonify({
        "success": True,
        "patients": patients
    })


# COMPLAINT ANALYSIS - DEMO SIMULATION
@app.route("/analyze-complaint", methods=["POST"])
def analyze_complaint():

    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Invalid request"
        }), 400

    complaint = str(data.get("complaint", "")).strip()

    if not complaint:
        return jsonify({
            "success": False,
            "message": "Please enter a complaint."
        }), 400

    words = complaint.split()

    summary = " ".join(words[:25])

    if len(words) > 25:
        summary += "..."

    return jsonify({
        "success": True,
        "mode": "DEMO SIMULATION",
        "summary": summary,
        "reported_complaint": complaint,
        "missing_information": [
            "When did the symptoms begin?",
            "Are the symptoms getting better or worse?",
            "Are there any other symptoms?"
        ],
        "notice": (
            "This is simulated output. "
            "It is not a medical diagnosis or triage decision."
        )
    })


# EMERGENCY WARNING FLAGS - DEMO RULES
@app.route("/classify-priority", methods=["POST"])
def classify_priority():

    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Invalid request"
        }), 400

    complaint = str(data.get("complaint", "")).lower()

    try:
        oxygen = (
            float(data.get("oxygen"))
            if data.get("oxygen") not in (None, "")
            else None
        )

        heart_rate = (
            float(data.get("heartRate"))
            if data.get("heartRate") not in (None, "")
            else None
        )

        respiratory_rate = (
            float(data.get("respiratoryRate"))
            if data.get("respiratoryRate") not in (None, "")
            else None
        )

    except (TypeError, ValueError):
        return jsonify({
            "success": False,
            "message": "Invalid vital sign value"
        }), 400

    flags = []

    if any(term in complaint for term in [
        "chest pain",
        "chest discomfort",
        "difficulty breathing",
        "shortness of breath"
    ]):
        flags.append(
            "Potential warning symptom reported — immediate staff assessment required."
        )

    if oxygen is not None and oxygen < 90:
        flags.append(
            "Low oxygen reading entered — urgent clinical review required."
        )

    if heart_rate is not None and (
        heart_rate < 40 or heart_rate > 130
    ):
        flags.append(
            "Heart rate outside configured demo limits — clinical review required."
        )

    if respiratory_rate is not None and (
        respiratory_rate < 8 or respiratory_rate > 30
    ):
        flags.append(
            "Respiratory rate outside configured demo limits — clinical review required."
        )

    status = (
        "REQUIRES IMMEDIATE STAFF REVIEW"
        if flags
        else "NO DEMO WARNING TRIGGERED"
    )

    return jsonify({
        "success": True,
        "mode": "DEMO RULE-BASED FLAGGING",
        "status": status,
        "flags": flags,
        "notice": (
            "Prototype demonstration only. These rules are not "
            "validated clinical triage criteria. Staff must assess every patient."
        )
    })


# RUN APPLICATION
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
