from datetime import datetime
from typing import Annotated, Literal, Optional
from pydantic import BaseModel, Field, computed_field


class PatientBase(BaseModel):
    name: Annotated[str, Field(..., description="Patient Name")]
    city: Annotated[str, Field(..., description="City")]
    age: Annotated[int, Field(..., ge=0, le=120, description="Age")]
    gender: Annotated[Literal["Male", "Female", "Other"], Field(...)]
    height: Annotated[float, Field(..., gt=0, description="Height in meters")]
    weight: Annotated[float, Field(..., gt=0, description="Weight in kg")]


class PatientCreate(PatientBase):
    id: Annotated[str, Field(..., description="Patient ID", examples=["P001"])]


class PatientUpdate(BaseModel):
    name: Optional[str] = None
    city: Optional[str] = None
    age: Optional[Annotated[int, Field(ge=0, le=120)]] = None
    gender: Optional[Literal["Male", "Female", "Other"]] = None
    height: Optional[Annotated[float, Field(gt=0)]] = None
    weight: Optional[Annotated[float, Field(gt=0)]] = None


class PatientResponse(PatientBase):
    id: str
    model_config = {"from_attributes": True}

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


class DoctorCreate(BaseModel):
    username: Annotated[str, Field(..., min_length=3, max_length=50)]
    password: Annotated[str, Field(..., min_length=6)]


class DoctorResponse(BaseModel):
    id: int
    username: str
    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------------------- Vitals ----------------------

class VitalsCreate(BaseModel):
    systolic: Annotated[int, Field(..., ge=50, le=250, description="Systolic BP (mmHg)")]
    diastolic: Annotated[int, Field(..., ge=30, le=150, description="Diastolic BP (mmHg)")]
    heart_rate: Annotated[int, Field(..., ge=20, le=250, description="Heart rate (bpm)")]
    temperature: Annotated[float, Field(..., ge=30, le=45, description="Temperature (Celsius)")]
    spo2: Annotated[int, Field(..., ge=50, le=100, description="Oxygen saturation (%)")]


class VitalsResponse(BaseModel):
    id: int
    patient_id: str
    systolic: int
    diastolic: int
    heart_rate: int
    temperature: float
    spo2: int
    recorded_at: datetime
    model_config = {"from_attributes": True}


# ---------------------- Dashboard ----------------------

class DashboardStats(BaseModel):
    total_patients: int
    average_bmi: float
    underweight_count: int
    normal_count: int
    overweight_count: int
    obese_count: int
    city_breakdown: dict[str, int]
