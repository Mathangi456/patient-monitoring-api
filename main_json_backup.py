from fastapi import FastAPI, HTTPException, Query, Path
from typing import Annotated, Literal
from pydantic import BaseModel, Field, computed_field
import json

app = FastAPI()


# ---------------------- Patient Model ----------------------
class Patient(BaseModel):
    id: Annotated[str, Field(..., description="Patient ID", examples=["P001"])]
    name: Annotated[str, Field(..., description="Patient Name")]
    city: Annotated[str, Field(..., description="City")]
    age: Annotated[int, Field(..., ge=0, description="Age")]
    gender: Annotated[Literal["Male", "Female", "Other"], Field(...)]
    height: Annotated[float, Field(..., gt=0, description="Height in meters")]
    weight: Annotated[float, Field(..., gt=0, description="Weight in kg")]

    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.weight / (self.height ** 2), 2)

    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return "Underweight"
        elif self.bmi < 25:
            return "Normal"
        elif self.bmi < 30:
            return "Overweight"
        else:
            return "Obese"



def load_data():
    try:
        with open("patients.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def save_data(data):
    with open("patients.json", "w") as f:
        json.dump(data, f, indent=4)



@app.get("/")
def home():
    return {"message": "Patient Monitoring System API"}


@app.get("/about")
def about():
    return {"message": "A fully functional Patient Monitoring System"}


@app.get("/view")
def view():
    return load_data()



@app.get("/patient/{patient_id}")
def get_patient(
    patient_id: Annotated[str, Path(description="Patient ID")]
):
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")

    return data[patient_id]


@app.post("/create")
def create_patient(patient: Patient):
    data = load_data()

    if patient.id in data:
        raise HTTPException(status_code=400, detail="Patient already exists")

    data[patient.id] = patient.model_dump()

    save_data(data)

    return {
        "message": "Patient added successfully",
        "patient": patient
    }



@app.put("/update/{patient_id}")
def update_patient(patient_id: str, patient: Patient):
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")

    patient_dict = patient.model_dump()
    patient_dict["id"] = patient_id  # keep URL id and body id consistent

    data[patient_id] = patient_dict

    save_data(data)

    return {
        "message": "Patient updated successfully"
    }


@app.delete("/delete/{patient_id}")
def delete_patient(patient_id: str):
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")

    del data[patient_id]

    save_data(data)

    return {
        "message": "Patient deleted successfully"
    }



@app.get("/filter")
def filter_patients(
    city: str = Query(None),
    gender: str = Query(None),
    verdict: str = Query(None)
):
    data = load_data()
    result = {}

    for pid, patient_dict in data.items():
        patient = Patient(id=pid, **{k: v for k, v in patient_dict.items() if k not in ("id","bmi", "verdict")})

        if city and patient.city.lower() != city.lower():
            continue
        if gender and patient.gender.lower() != gender.lower():
            continue
        if verdict and patient.verdict.lower() != verdict.lower():
            continue

        result[pid] = patient.model_dump()

    return result









    
