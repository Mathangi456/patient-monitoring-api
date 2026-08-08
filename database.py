import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv()

DB_USER = os.environ["DB_USER"]
DB_PASSWORD = os.environ["DB_PASSWORD"]
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", "3306")
DB_NAME = os.environ["DB_NAME"]

# Aiven (and most cloud MySQL providers) require SSL. Local MySQL doesn't need it,
# so we only enable it when connecting to a non-local host.
USE_SSL = DB_HOST != "localhost"

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{quote_plus(DB_PASSWORD)}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

connect_args = {"ssl": {"ssl_mode": "REQUIRED"}} if USE_SSL else {}

DEBUG_SQL = os.environ.get("DEBUG_SQL", "false").lower() == "true"

engine = create_engine(DATABASE_URL, echo=DEBUG_SQL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



