from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import hashlib
import json
import os
from blockchain import Blockchain
from datetime import datetime

app = Flask(__name__)
app.secret_key = "medchain_vtu_secret_2024"

# In-memory storage (for demo; use SQLite/DB in production)
blockchain = Blockchain()

users = {}       # { username: { password_hash, role, name } }
access_grants = {}  # { patient_id: [doctor_id, ...] }


# ─── Helpers ────────────────────────────────────────────────────────────────

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def current_user():
    return session.get("user")

def require_login(role=None):
    user = current_user()
    if not user:
        return False
    if role and users.get(user, {}).get("role") != role:
        return False
    return True


# ─── Auth Routes ────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        name     = request.form["name"].strip()
        role     = request.form["role"]  # 'patient' or 'doctor'

        if username in users:
            flash("Username already exists.", "error")
            return redirect(url_for("register"))

        users[username] = {
            "password_hash": hash_password(password),
            "role": role,
            "name": name,
            "registered_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        flash(f"Registered successfully as {role}! Please login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        user = users.get(username)
        if user and user["password_hash"] == hash_password(password):
            session["user"] = username
            flash(f"Welcome, {user['name']}!", "success")
            role = user["role"]
            return redirect(url_for("patient_dashboard") if role == "patient" else url_for("doctor_dashboard"))

        flash("Invalid credentials.", "error")

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect(url_for("index"))


# ─── Patient Routes ──────────────────────────────────────────────────────────

@app.route("/patient/dashboard")
def patient_dashboard():
    if not require_login("patient"):
        return redirect(url_for("login"))

    username = current_user()
    records = blockchain.get_records_for_patient(username)
    doctors = [u for u, d in users.items() if d["role"] == "doctor"]
    granted = access_grants.get(username, [])

    return render_template("patient_dashboard.html",
                           user=users[username],
                           username=username,
                           records=records,
                           doctors=doctors,
                           granted=granted,
                           users=users)

@app.route("/patient/grant_access", methods=["POST"])
def grant_access():
    if not require_login("patient"):
        return redirect(url_for("login"))

    patient_id = current_user()
    doctor_id  = request.form["doctor_id"]

    if patient_id not in access_grants:
        access_grants[patient_id] = []

    if doctor_id not in access_grants[patient_id]:
        access_grants[patient_id].append(doctor_id)
        flash(f"Access granted to Dr. {users[doctor_id]['name']}.", "success")
    else:
        flash("Access already granted.", "info")

    return redirect(url_for("patient_dashboard"))

@app.route("/patient/revoke_access", methods=["POST"])
def revoke_access():
    if not require_login("patient"):
        return redirect(url_for("login"))

    patient_id = current_user()
    doctor_id  = request.form["doctor_id"]

    if patient_id in access_grants and doctor_id in access_grants[patient_id]:
        access_grants[patient_id].remove(doctor_id)
        flash(f"Access revoked from Dr. {users[doctor_id]['name']}.", "success")

    return redirect(url_for("patient_dashboard"))


# ─── Doctor Routes ───────────────────────────────────────────────────────────

@app.route("/doctor/dashboard")
def doctor_dashboard():
    if not require_login("doctor"):
        return redirect(url_for("login"))

    username = current_user()
    # Patients who granted access to this doctor
    accessible_patients = [
        pid for pid, doctors in access_grants.items()
        if username in doctors
    ]

    return render_template("doctor_dashboard.html",
                           user=users[username],
                           username=username,
                           accessible_patients=accessible_patients,
                           users=users)

@app.route("/doctor/add_record", methods=["GET", "POST"])
def add_record():
    if not require_login("doctor"):
        return redirect(url_for("login"))

    doctor_id = current_user()
    accessible_patients = [
        pid for pid, doctors in access_grants.items()
        if doctor_id in doctors
    ]

    if request.method == "POST":
        patient_id  = request.form["patient_id"]
        diagnosis   = request.form["diagnosis"].strip()
        prescription= request.form["prescription"].strip()
        notes       = request.form["notes"].strip()

        if patient_id not in accessible_patients:
            flash("You don't have access to this patient's records.", "error")
            return redirect(url_for("add_record"))

        record_data = {
            "type": "medical_record",
            "patient_id": patient_id,
            "patient_name": users[patient_id]["name"],
            "doctor_id": doctor_id,
            "doctor_name": users[doctor_id]["name"],
            "diagnosis": diagnosis,
            "prescription": prescription,
            "notes": notes,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        block = blockchain.add_block(record_data)
        flash(f"Medical record added! Block #{block.index} | Hash: {block.hash[:20]}...", "success")
        return redirect(url_for("doctor_dashboard"))

    return render_template("add_record.html",
                           user=users[doctor_id],
                           accessible_patients=accessible_patients,
                           users=users)

@app.route("/doctor/view_records/<patient_id>")
def view_patient_records(patient_id):
    if not require_login("doctor"):
        return redirect(url_for("login"))

    doctor_id = current_user()
    if patient_id not in access_grants.get(patient_id, []) and \
       doctor_id not in access_grants.get(patient_id, []):
        flash("Access denied.", "error")
        return redirect(url_for("doctor_dashboard"))

    records = blockchain.get_records_for_patient(patient_id)
    return render_template("view_records.html",
                           records=records,
                           patient_name=users[patient_id]["name"],
                           user=users[doctor_id])


# ─── Blockchain Explorer ─────────────────────────────────────────────────────

@app.route("/explorer")
def explorer():
    if not current_user():
        return redirect(url_for("login"))

    chain = blockchain.get_all_records()
    is_valid, message = blockchain.is_chain_valid()
    return render_template("explorer.html",
                           chain=chain,
                           is_valid=is_valid,
                           message=message,
                           user=users.get(current_user(), {}))

@app.route("/api/chain")
def api_chain():
    return jsonify(blockchain.to_dict())

@app.route("/api/validate")
def api_validate():
    valid, msg = blockchain.is_chain_valid()
    return jsonify({"valid": valid, "message": msg})


# ─── Tamper Simulation ───────────────────────────────────────────────────────

@app.route("/tamper", methods=["GET"])
def tamper_page():
    if not current_user():
        return redirect(url_for("login"))

    # Only show medical record blocks (skip genesis)
    medical_blocks = [b for b in blockchain.chain if b.index > 0]
    is_valid, message = blockchain.is_chain_valid()

    return render_template("tamper.html",
                           blocks=medical_blocks,
                           is_valid=is_valid,
                           validation_message=message,
                           user=users.get(current_user(), {}),
                           full_chain=blockchain.get_all_records())

@app.route("/tamper/apply", methods=["POST"])
def tamper_apply():
    if not current_user():
        return redirect(url_for("login"))

    block_index  = int(request.form["block_index"])
    field        = request.form["field"]
    new_value    = request.form["new_value"]

    # Directly mutate the block data WITHOUT recalculating the hash
    # This simulates a real attacker editing the database directly
    if 0 < block_index < len(blockchain.chain):
        blockchain.chain[block_index].data[field] = new_value
        # Intentionally do NOT update the hash — that's the whole point

    flash(f"⚠️ Block #{block_index} data tampered! Field '{field}' changed to '{new_value}'. Hash NOT updated.", "error")
    return redirect(url_for("tamper_page"))

@app.route("/tamper/reset", methods=["POST"])
def tamper_reset():
    if not current_user():
        return redirect(url_for("login"))

    global blockchain
    blockchain = Blockchain()
    seed_demo()
    flash("✅ Blockchain reset to original state. All blocks restored.", "success")
    return redirect(url_for("tamper_page"))


# ─── Seed demo data ──────────────────────────────────────────────────────────

def seed_demo():
    users["patient1"] = {"password_hash": hash_password("pass123"), "role": "patient",
                         "name": "Ravi Kumar", "registered_at": "2024-01-01 10:00:00"}
    users["doctor1"]  = {"password_hash": hash_password("pass123"), "role": "doctor",
                         "name": "Dr. Priya Sharma", "registered_at": "2024-01-01 10:00:00"}
    users["patient2"] = {"password_hash": hash_password("pass123"), "role": "patient",
                         "name": "Anjali Reddy", "registered_at": "2024-01-01 10:00:00"}

    access_grants["patient1"] = ["doctor1"]
    access_grants["patient2"] = ["doctor1"]

    blockchain.add_block({
        "type": "medical_record", "patient_id": "patient1",
        "patient_name": "Ravi Kumar", "doctor_id": "doctor1",
        "doctor_name": "Dr. Priya Sharma", "diagnosis": "Hypertension",
        "prescription": "Amlodipine 5mg", "notes": "Check BP weekly",
        "date": "2024-03-15 09:30:00"
    })
    blockchain.add_block({
        "type": "medical_record", "patient_id": "patient1",
        "patient_name": "Ravi Kumar", "doctor_id": "doctor1",
        "doctor_name": "Dr. Priya Sharma", "diagnosis": "Follow-up: BP stable",
        "prescription": "Continue Amlodipine", "notes": "BP 120/80",
        "date": "2024-04-10 10:00:00"
    })
    blockchain.add_block({
        "type": "medical_record", "patient_id": "patient2",
        "patient_name": "Anjali Reddy", "doctor_id": "doctor1",
        "doctor_name": "Dr. Priya Sharma", "diagnosis": "Type 2 Diabetes",
        "prescription": "Metformin 500mg", "notes": "Low-carb diet advised",
        "date": "2024-04-20 11:00:00"
    })

seed_demo()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
