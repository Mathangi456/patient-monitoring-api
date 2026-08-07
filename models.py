import enum
from datetime import datetime

from sqlalchemy import Column, String, Integer, Float, Enum, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship

from database import Base


class GenderEnum(str, enum.Enum):
    Male = "Male"
    Female = "Female"
    Other = "Other"


class PatientDB(Base):
    __tablename__ = "patients"

    id = Column(String(10), primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    city = Column(String(100), nullable=False, index=True)
    age = Column(Integer, nullable=False)
    gender = Column(Enum(GenderEnum), nullable=False)
    height = Column(Float, nullable=False)
    weight = Column(Float, nullable=False)

    vitals = relationship(
        "VitalsDB", back_populates="patient", cascade="all, delete-orphan"
    )


class DoctorDB(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)


class VitalsDB(Base):
    __tablename__ = "vitals"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    patient_id = Column(String(10), ForeignKey("patients.id"), nullable=False, index=True)

    systolic = Column(Integer, nullable=False)      # mmHg
    diastolic = Column(Integer, nullable=False)      # mmHg
    heart_rate = Column(Integer, nullable=False)      # bpm
    temperature = Column(Float, nullable=False)      # Celsius
    spo2 = Column(Integer, nullable=False)      # % oxygen saturation

    recorded_at = Column(DateTime, server_default=func.now(), nullable=False)

    patient = relationship("PatientDB", back_populates="vitals")
