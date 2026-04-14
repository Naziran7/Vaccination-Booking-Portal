"""
Vaccination Booking Portal - Flask Backend
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = "vacc_portal_secret_key"

# In-memory database
appointments = []
appointment_counter = 1

# Vaccines
VACCINES = [
    {"id": 1, "name": "COVID-19 (Covishield)",  "doses": 2, "gap_days": 84},
    {"id": 2, "name": "COVID-19 (Covaxin)",     "doses": 2, "gap_days": 28},
    {"id": 3, "name": "Hepatitis B",            "doses": 3, "gap_days": 30},
    {"id": 4, "name": "Influenza (Flu Shot)",   "doses": 1, "gap_days": 0},
    {"id": 5, "name": "MMR",                    "doses": 2, "gap_days": 28},
    {"id": 6, "name": "Typhoid",                "doses": 1, "gap_days": 0},
]

# Time slots
TIME_SLOTS = [
    "09:00 AM", "09:30 AM", "10:00 AM", "10:30 AM",
    "11:00 AM", "11:30 AM", "12:00 PM", "02:00 PM",
    "02:30 PM", "03:00 PM", "03:30 PM", "04:00 PM",
]

# Home
@app.route("/")
def home():
    stats = {
        "total_appointments": len(appointments),
        "vaccines_available": len(VACCINES),
        "slots_daily": len(TIME_SLOTS),
    }
    return render_template("index.html", stats=stats)

# Book
@app.route("/book", methods=["GET", "POST"])
def book():
    global appointment_counter

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        age = request.form.get("age", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        vaccine_id = request.form.get("vaccine_id", "")
        appt_date = request.form.get("appt_date", "")
        time_slot = request.form.get("time_slot", "")
        dose_number = request.form.get("dose_number", "1")

        if not all([name, age, phone, vaccine_id, appt_date, time_slot]):
            flash("Please fill all required fields", "danger")
            return redirect(url_for("book"))

        vaccine = next((v for v in VACCINES if str(v["id"]) == vaccine_id), None)
        if not vaccine:
            flash("Invalid vaccine selected", "danger")
            return redirect(url_for("book"))

        appt = {
            "id": appointment_counter,
            "name": name,
            "age": age,
            "phone": phone,
            "email": email,
            "vaccine": vaccine["name"],
            "date": appt_date,
            "time": time_slot,
            "dose": dose_number,
            "status": "Confirmed",
            "booked_at": datetime.now().strftime("%d %b %Y, %I:%M %p"),
        }

        appointments.append(appt)
        appointment_counter += 1

        flash(f"Appointment booked! ID #{appt['id']}", "success")
        return redirect(url_for("confirmation", appt_id=appt["id"]))

    return render_template("book.html", vaccines=VACCINES, time_slots=TIME_SLOTS)

# Confirmation
@app.route("/confirmation/<int:appt_id>")
def confirmation(appt_id):
    appt = next((a for a in appointments if a["id"] == appt_id), None)
    if not appt:
        flash("Appointment not found", "danger")
        return redirect(url_for("home"))
    return render_template("confirmation.html", appt=appt)

# View appointments
@app.route("/my-appointments", methods=["GET", "POST"])
def my_appointments():
    found = []
    searched = False
    phone = ""

    if request.method == "POST":
        phone = request.form.get("phone", "").strip()
        searched = True
        if phone:
            found = [a for a in appointments if a["phone"] == phone]
            if not found:
                flash("No appointments found", "warning")

    return render_template("my_appointments.html",
                           found=found, searched=searched, phone=phone)

# Cancel
@app.route("/cancel/<int:appt_id>", methods=["POST"])
def cancel(appt_id):
    appt = next((a for a in appointments if a["id"] == appt_id), None)
    if appt:
        appt["status"] = "Cancelled"
        flash(f"Appointment #{appt_id} cancelled", "info")
    return redirect(url_for("my_appointments"))

# Admin
@app.route("/admin")
def admin():
    total = len(appointments)
    confirmed = sum(1 for a in appointments if a["status"] == "Confirmed")
    cancelled = sum(1 for a in appointments if a["status"] == "Cancelled")

    return render_template("admin.html",
                           appointments=appointments,
                           total=total,
                           confirmed=confirmed,
                           cancelled=cancelled)

# API
@app.route("/api/slots")
def api_slots():
    date = request.args.get("date", "")
    booked = [a["time"] for a in appointments
              if a["date"] == date and a["status"] == "Confirmed"]
    available = [s for s in TIME_SLOTS if s not in booked]
    return jsonify({"date": date, "available": available, "booked": booked})

# Run (for local + Railway compatibility)
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)