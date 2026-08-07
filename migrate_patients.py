"""
One-time migration script: imports patients.json into the MySQL `patients` table.

Usage:
    python migrate_patients.py

Place this file in your project root (same folder as main.py, models.py,
database.py, patients.json) before running.
"""

import json
from pydantic import ValidationError

from database import SessionLocal, engine, Base
from models import PatientDB
import schemas

JSON_FILE = "patients.json"


def load_json_patients(path: str) -> dict:
    with open(path, "r") as f:
        return json.load(f)


def migrate():
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)

    raw_data = load_json_patients(JSON_FILE)
    db = SessionLocal()

    inserted = []
    skipped_existing = []
    skipped_invalid = []

    try:
        for pid, record in raw_data.items():
            # Drop computed fields (bmi, verdict) - PatientCreate doesn't accept them
            clean_record = {
                k: v for k, v in record.items()
                if k not in ("bmi", "verdict")
            }

            # Validate against your existing PatientCreate schema
            try:
                validated = schemas.PatientCreate(**clean_record)
            except ValidationError as e:
                skipped_invalid.append((pid, str(e)))
                continue

            # Skip if already in DB
            existing = db.query(PatientDB).filter(PatientDB.id == validated.id).first()
            if existing:
                skipped_existing.append(pid)
                continue

            db_patient = PatientDB(**validated.model_dump())
            db.add(db_patient)
            inserted.append(pid)

        db.commit()
    finally:
        db.close()

    # Report
    print(f"\n{'='*50}")
    print(f"Migration complete")
    print(f"{'='*50}")
    print(f"Inserted:        {len(inserted)} -> {inserted}")
    print(f"Skipped (exists): {len(skipped_existing)} -> {skipped_existing}")
    print(f"Skipped (invalid): {len(skipped_invalid)}")
    for pid, err in skipped_invalid:
        print(f"  - {pid}: {err}")
    print(f"{'='*50}\n")


if __name__ == "__main__":
    migrate()
