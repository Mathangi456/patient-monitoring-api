from typing import Annotated, Optional, List

from fastapi import FastAPI, HTTPException, Query, Path, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from database import engine, get_db, Base
from models import PatientDB, DoctorDB, VitalsDB
from auth import hash_password, verify_password, create_access_token, get_current_doctor
import schemas

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Patient Monitoring System API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "https://patient-monitoring-api.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "Patient Monitoring System API"}


@app.get("/about")
def about():
    return {"message": "A fully functional Patient Monitoring System"}


@app.post("/signup", response_model=schemas.DoctorResponse, status_code=201)
def signup(doctor: schemas.DoctorCreate, db: Session = Depends(get_db)):
    existing = db.query(DoctorDB).filter(DoctorDB.username == doctor.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already taken")

    new_doctor = DoctorDB(
        username=doctor.username,
        hashed_password=hash_password(doctor.password),
    )
    db.add(new_doctor)
    db.commit()
    db.refresh(new_doctor)
    return new_doctor


@app.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    doctor = db.query(DoctorDB).filter(DoctorDB.username == form_data.username).first()

    if not doctor or not verify_password(form_data.password, doctor.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect username or password")

    access_token = create_access_token(data={"sub": doctor.username})
    return {"access_token": access_token, "token_type": "bearer"}


# ---------------------- Patients ----------------------

@app.get("/view", response_model=List[schemas.PatientResponse])
def view(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(50, ge=1, le=200, description="Max records to return"),
):
    return db.query(PatientDB).offset(skip).limit(limit).all()


@app.get("/patient/{patient_id}", response_model=schemas.PatientResponse)
def get_patient(
    patient_id: Annotated[str, Path(description="Patient ID")],
    db: Session = Depends(get_db),
):
    patient = db.query(PatientDB).filter(PatientDB.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


@app.post("/create", response_model=schemas.PatientResponse, status_code=201)
def create_patient(
    patient: schemas.PatientCreate,
    db: Session = Depends(get_db),
    current_doctor: DoctorDB = Depends(get_current_doctor),
):
    existing = db.query(PatientDB).filter(PatientDB.id == patient.id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Patient already exists")

    new_patient = PatientDB(**patient.model_dump())
    db.add(new_patient)
    db.commit()
    db.refresh(new_patient)
    return new_patient


@app.patch("/update/{patient_id}", response_model=schemas.PatientResponse)
def update_patient(
    patient_id: str,
    patient: schemas.PatientUpdate,
    db: Session = Depends(get_db),
    current_doctor: DoctorDB = Depends(get_current_doctor),
):
    db_patient = db.query(PatientDB).filter(PatientDB.id == patient_id).first()
    if not db_patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    update_data = patient.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_patient, key, value)

    db.commit()
    db.refresh(db_patient)
    return db_patient


@app.delete("/delete/{patient_id}")
def delete_patient(
    patient_id: str,
    db: Session = Depends(get_db),
    current_doctor: DoctorDB = Depends(get_current_doctor),
):
    db_patient = db.query(PatientDB).filter(PatientDB.id == patient_id).first()
    if not db_patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    db.delete(db_patient)
    db.commit()
    return {"message": "Patient deleted successfully"}


@app.get("/filter", response_model=List[schemas.PatientResponse])
def filter_patients(
    city: Optional[str] = Query(None),
    gender: Optional[str] = Query(None),
    verdict: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(PatientDB)

    if city:
        query = query.filter(PatientDB.city.ilike(city))
    if gender:
        query = query.filter(PatientDB.gender.ilike(gender))

    patients = query.all()

    if verdict:
        patients = [
            p for p in patients
            if schemas.PatientResponse.model_validate(p).verdict.lower() == verdict.lower()
        ]

    return patients


# ---------------------- Vitals ----------------------

@app.post(
    "/patient/{patient_id}/vitals",
    response_model=schemas.VitalsResponse,
    status_code=201,
)
def add_vitals(
    patient_id: str,
    vitals: schemas.VitalsCreate,
    db: Session = Depends(get_db),
    current_doctor: DoctorDB = Depends(get_current_doctor),
):
    patient = db.query(PatientDB).filter(PatientDB.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    new_vitals = VitalsDB(patient_id=patient_id, **vitals.model_dump())
    db.add(new_vitals)
    db.commit()
    db.refresh(new_vitals)
    return new_vitals


@app.get(
    "/patient/{patient_id}/vitals",
    response_model=List[schemas.VitalsResponse],
)
def get_vitals(
    patient_id: str,
    db: Session = Depends(get_db),
):
    patient = db.query(PatientDB).filter(PatientDB.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    return (
        db.query(VitalsDB)
        .filter(VitalsDB.patient_id == patient_id)
        .order_by(VitalsDB.recorded_at.asc())
        .all()
    )


@app.delete("/vitals/{vitals_id}")
def delete_vitals(
    vitals_id: int,
    db: Session = Depends(get_db),
    current_doctor: DoctorDB = Depends(get_current_doctor),
):
    vitals = db.query(VitalsDB).filter(VitalsDB.id == vitals_id).first()
    if not vitals:
        raise HTTPException(status_code=404, detail="Vitals record not found")

    db.delete(vitals)
    db.commit()
    return {"message": "Vitals record deleted successfully"}


# ---------------------- Dashboard ----------------------

@app.get("/dashboard/stats", response_model=schemas.DashboardStats)
def dashboard_stats(db: Session = Depends(get_db)):
    patients = db.query(PatientDB).all()

    if not patients:
        return schemas.DashboardStats(
            total_patients=0,
            average_bmi=0,
            underweight_count=0,
            normal_count=0,
            overweight_count=0,
            obese_count=0,
            city_breakdown={},
        )

    responses = [schemas.PatientResponse.model_validate(p) for p in patients]

    verdict_counts = {"Underweight": 0, "Normal": 0, "Overweight": 0, "Obese": 0}
    city_breakdown: dict[str, int] = {}

    for r in responses:
        verdict_counts[r.verdict] += 1
        city_breakdown[r.city] = city_breakdown.get(r.city, 0) + 1

    avg_bmi = round(sum(r.bmi for r in responses) / len(responses), 2)

    return schemas.DashboardStats(
        total_patients=len(responses),
        average_bmi=avg_bmi,
        underweight_count=verdict_counts["Underweight"],
        normal_count=verdict_counts["Normal"],
        overweight_count=verdict_counts["Overweight"],
        obese_count=verdict_counts["Obese"],
        city_breakdown=city_breakdown,
    )

