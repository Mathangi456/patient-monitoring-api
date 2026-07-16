import enum
from sqlalchemy import Column, String, Integer, Float, Enum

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
    
