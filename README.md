# Patient Monitoring System — FastAPI + React

## 🚀 Live Demo

**Try it here → [patient-monitoring-api.vercel.app](https://patient-monitoring-api.vercel.app)**

> **Note:** the backend is hosted on Render's free tier, which spins down after periods of inactivity. If it's been a while since the last visit, the first request may take **30–50 seconds** to wake the server up — this is expected, not a bug.

A full-stack patient monitoring system with doctor authentication (JWT-based), patient CRUD, BMI/verdict calculation, vitals tracking with historical trend charts, and a live analytics dashboard.

---

## 🩺 Features

- **Real authentication** — doctor signup/login with bcrypt-hashed passwords and JWT session tokens
- **Patient management** — add, edit, delete, and search/filter patients by city, gender, or BMI verdict
- **Automatic BMI & verdict calculation** — computed live from height/weight, no manual entry
- **Vitals tracking** — log blood pressure, heart rate, temperature, and SpO2 per patient over time, visualized as trend charts
- **Analytics dashboard** — total patients, average BMI, verdict breakdown (pie chart), patients by city (bar chart)
- **Public read / doctor-only write** — patient data is publicly viewable, but creating, editing, or deleting requires login

## 🛠️ Tech Stack

**Backend:** FastAPI, SQLAlchemy, Pydantic, PyMySQL, python-jose (JWT), passlib (bcrypt)
**Frontend:** React, Vite, Tailwind CSS, Recharts, Axios, React Router
**Database:** MySQL (hosted on Aiven)
**Deployment:** Render (backend), Vercel (frontend), Aiven (database)

## 📁 Files

- `main.py` — API routes: auth, patients, vitals, dashboard stats
- `models.py` — SQLAlchemy ORM models (Patient, Doctor, Vitals)
- `schemas.py` — Pydantic request/response schemas, including computed BMI/verdict fields
- `auth.py` — password hashing and JWT token handling
- `database.py` — database connection setup (with SSL support for cloud hosting)
- `frontend/` — React + Vite + Tailwind single-page application

## ⚙️ Running Locally

**Backend:**
```bash
pip install -r requirements.txt
# create a .env file with SECRET_KEY, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME
uvicorn main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```
