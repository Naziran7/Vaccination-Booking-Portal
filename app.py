"""
Vaccination Booking Portal - Flask Backend
==========================================
Simple and clean backend with routes for:
- Home page
- Book appointment
- View appointments
- Admin dashboard
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from datetime import datetime
import json
import os

app = Flask(__name__)
app.secret_key = "vacc_portal_secret_key"  # Used for flash messages

# ─────────────────────────────────────────
# In-memory "database" (list of dicts)
# Replace with SQLite/MySQL in production
# ─────────────────────────────────────────
appointments = []
appointment_counter = 1  # Auto-increment ID

# Available vaccines
VACCINES = [
    {"id": 1, "name": "COVID-19 (Covishield)",  "doses": 2, "gap_days": 84},
    {"id": 2, "name": "COVID-19 (Covaxin)",     "doses": 2, "gap_days": 28},
    {"id": 3, "name": "Hepatitis B",             "doses": 3, "gap_days": 30},
    {"id": 4, "name": "Influenza (Flu Shot)",    "doses": 1, "gap_days": 0},
    {"id": 5, "name": "MMR (Measles-Mumps-Rubella)", "doses": 2, "gap_days": 28},
    {"id": 6, "name": "Typhoid",                 "doses": 1, "gap_days": 0},
]

# Available time slots
TIME_SLOTS = [
    "09:00 AM", "09:30 AM", "10:00 AM", "10:30 AM",
    "11:00 AM", "11:30 AM", "12:00 PM", "02:00 PM",
    "02:30 PM", "03:00 PM", "03:30 PM", "04:00 PM",
]

# ─────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────

@app.route("/")
def home():
    """Landing page with stats and info"""
    stats = {
        "total_appointments": len(appointments),
        "vaccines_available": len(VACCINES),
        "slots_daily": len(TIME_SLOTS),
    }
    return render_template("index.html", stats=stats)


@app.route("/book", methods=["GET", "POST"])
def book():
    """Book a new appointment"""
    global appointment_counter

    if request.method == "POST":
        # Get form data
        name        = request.form.get("name", "").strip()
        age         = request.form.get("age", "").strip()
        phone       = request.form.get("phone", "").strip()
        email       = request.form.get("email", "").strip()
        vaccine_id  = request.form.get("vaccine_id", "")
        appt_date   = request.form.get("appt_date", "")
        time_slot   = request.form.get("time_slot", "")
        dose_number = request.form.get("dose_number", "1")

        # Basic validation
        if not all([name, age, phone, vaccine_id, appt_date, time_slot]):
            flash("❌ Please fill in all required fields.", "danger")
            return redirect(url_for("book"))

        # Find vaccine
        vaccine = next((v for v in VACCINES if str(v["id"]) == vaccine_id), None)
        if not vaccine:
            flash("❌ Invalid vaccine selected.", "danger")
            return redirect(url_for("book"))

        # Create appointment record
        appt = {
            "id":           appointment_counter,
            "name":         name,
            "age":          age,
            "phone":        phone,
            "email":        email,
            "vaccine":      vaccine["name"],
            "vaccine_id":   vaccine_id,
            "date":         appt_date,
            "time":         time_slot,
            "dose":         dose_number,
            "status":       "Confirmed",
            "booked_at":    datetime.now().strftime("%d %b %Y, %I:%M %p"),
        }

        appointments.append(appt)
        appointment_counter += 1

        flash(f"✅ Appointment booked successfully! Your ID is #{appt['id']}", "success")
        return redirect(url_for("confirmation", appt_id=appt["id"]))

    # GET — show the booking form
    return render_template("book.html", vaccines=VACCINES, time_slots=TIME_SLOTS)


@app.route("/confirmation/<int:appt_id>")
def confirmation(appt_id):
    """Show booking confirmation"""
    appt = next((a for a in appointments if a["id"] == appt_id), None)
    if not appt:
        flash("❌ Appointment not found.", "danger")
        return redirect(url_for("home"))
    return render_template("confirmation.html", appt=appt)


@app.route("/my-appointments", methods=["GET", "POST"])
def my_appointments():
    """Search appointments by phone number"""
    found = []
    searched = False
    phone = ""

    if request.method == "POST":
        phone = request.form.get("phone", "").strip()
        searched = True
        if phone:
            found = [a for a in appointments if a["phone"] == phone]
            if not found:
                flash("No appointments found for this phone number.", "warning")

    return render_template("my_appointments.html",
                           found=found, searched=searched, phone=phone)


@app.route("/cancel/<int:appt_id>", methods=["POST"])
def cancel(appt_id):
    """Cancel an appointment"""
    appt = next((a for a in appointments if a["id"] == appt_id), None)
    if appt:
        appt["status"] = "Cancelled"
        flash(f"Appointment #{appt_id} has been cancelled.", "info")
    return redirect(url_for("my_appointments"))


@app.route("/admin")
def admin():
    """Admin dashboard — view all appointments"""
    total      = len(appointments)
    confirmed  = sum(1 for a in appointments if a["status"] == "Confirmed")
    cancelled  = sum(1 for a in appointments if a["status"] == "Cancelled")
    return render_template("admin.html",
                           appointments=appointments,
                           total=total,
                           confirmed=confirmed,
                           cancelled=cancelled)


@app.route("/api/slots")
def api_slots():
    """API: return available slots for a date (simple demo)"""
    date = request.args.get("date", "")
    booked = [a["time"] for a in appointments
              if a["date"] == date and a["status"] == "Confirmed"]
    available = [s for s in TIME_SLOTS if s not in booked]
    return jsonify({"date": date, "available": available, "booked": booked})


# ─────────────────────────────────────────
# Run the app
# ─────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True, port=5000)
