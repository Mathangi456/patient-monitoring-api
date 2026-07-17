from typing import Annotated, Optional, List

from fastapi import FastAPI, HTTPException, Query, Path, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from database import engine, get_db, Base
from models import PatientDB, DoctorDB
from auth import hash_password, verify_password, create_access_token, get_current_doctor
import schemas

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Patient Monitoring System API")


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


@app.get("/view", response_model=List[schemas.PatientResponse])
def view(db: Session = Depends(get_db)):
    return db.query(PatientDB).all()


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