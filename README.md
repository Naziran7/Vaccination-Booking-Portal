# 💉 VacciBook – Vaccination Booking Portal

A clean, full-stack vaccination appointment booking system built with **Flask** (Python) and **Bootstrap 5**.

---

## 📁 Project Structure

```
vacc_portal/
├── app.py                  ← Flask backend (all routes & logic)
├── requirements.txt        ← Python dependencies
└── templates/
    ├── base.html           ← Shared layout (navbar, footer)
    ├── index.html          ← Home / landing page
    ├── book.html           ← Booking form
    ├── confirmation.html   ← Booking confirmation
    ├── my_appointments.html← User's appointment lookup
    └── admin.html          ← Admin dashboard
```

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
python app.py
```

### 3. Open in browser
```
http://localhost:5000
```

---

## 🌐 Pages & Routes

| Route                  | Page                    | Description                        |
|------------------------|-------------------------|------------------------------------|
| `/`                    | Home                    | Landing page with stats & vaccines |
| `/book`                | Book Appointment        | Booking form (GET + POST)          |
| `/confirmation/<id>`   | Confirmation            | Success screen after booking       |
| `/my-appointments`     | My Appointments         | Search by phone number             |
| `/cancel/<id>`         | Cancel (POST)           | Cancel an appointment              |
| `/admin`               | Admin Dashboard         | View all appointments + filter     |
| `/api/slots?date=...`  | API                     | JSON: available time slots         |

---

## 🔧 Technologies Used

| Layer      | Technology               |
|------------|--------------------------|
| Backend    | Python, Flask            |
| Frontend   | HTML5, CSS3, Bootstrap 5 |
| Icons      | Bootstrap Icons          |
| Fonts      | Google Fonts (Nunito + Playfair Display) |
| Data Store | In-memory list (demo)    |

> **Note**: For production, replace the in-memory list in `app.py` with a database like SQLite or PostgreSQL using Flask-SQLAlchemy.

---

## ✨ Features

- ✅ Book vaccination appointments with vaccine, date & time selection
- ✅ View & cancel appointments using phone number
- ✅ Admin dashboard with live search and filter
- ✅ Booking confirmation page with all details
- ✅ Responsive design (mobile-friendly)
- ✅ Flash messages for user feedback
- ✅ REST API endpoint for available slots
