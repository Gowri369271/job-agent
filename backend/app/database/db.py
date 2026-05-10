from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.user import Base

DATABASE_URL = "postgresql://postgres:admin%40123@localhost/job_agent_db"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind=engine)

Base.metadata.create_all(bind=engine)