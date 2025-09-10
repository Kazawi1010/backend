from fastapi import FastAPI, Form, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, List
from sqlalchemy import create_engine, Column, Integer, String, Date, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from .schemas import UniversityDB

# -----------------------------
# Database setup
# -----------------------------
DATABASE_URL = "postgresql://backend_user:password@postgres:5432/university_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

# -----------------------------
# Models
# -----------------------------
class University(Base):
    __tablename__ = "universities"

    id = Column(Integer, primary_key=True, index=True)
    university_name = Column(String, nullable=False)
    official_email = Column(String, nullable=False)
    website = Column(String, nullable=False)
    country = Column(String, nullable=False)
    city = Column(String, nullable=False)
    contact_person_name = Column(String, nullable=False)
    contact_person_title = Column(String, nullable=False)
    contact_person_phone = Column(String, nullable=True)
    description = Column(String, nullable=False)
    student_count = Column(Integer, nullable=True)
    established = Column(Integer, nullable=True)
    type = Column(String, nullable=False)
    accreditation = Column(String, nullable=True)
    status = Column(String, default="pending", nullable=False)
    projects = Column(Integer, nullable=False, default=0)
    created_at = Column(Date, server_default=func.current_date(), nullable=False)
Base.metadata.create_all(bind=engine)

# -----------------------------
# FastAPI setup
# -----------------------------
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# -----------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# -----------------------------
# Endpoint
# -----------------------------
@app.post("/universities/")
async def create_university(
    university_name: str = Form(...),
    official_email: str = Form(...),
    website: str = Form(...),
    country: str = Form(...),
    city: str = Form(...),
    contact_person_name: str = Form(...),
    contact_person_title: str = Form(...),
    contact_person_phone: Optional[str] = Form(None),
    description: str = Form(...),
    student_count: Optional[int] = Form(None),
    established: Optional[int] = Form(None),
    type: str = Form(...),
    accreditation: Optional[str] = Form(None),
):
    db = SessionLocal()

    # Create university record
    university = University(
        university_name=university_name,
        official_email=official_email,
        website=website,
        country=country,
        city=city,
        contact_person_name=contact_person_name,
        contact_person_title=contact_person_title,
        contact_person_phone=contact_person_phone,
        description=description,
        student_count=student_count,
        established=established,
        type=type,
        accreditation=accreditation,
    )

    db.add(university)
    db.commit()
    db.refresh(university)
    db.close()

    return {
        "id": university.id,
        "university_name": university.university_name,
    }


@app.get("/universities/", response_model=List[UniversityDB])
def get_universities(db: Session = Depends(get_db)):
    return db.query(University).all()

@app.post("/universities/{university_id}/approve")
def approve_university(university_id: int, db: Session = Depends(get_db)):
    university = db.query(University).filter(University.id == university_id).first()
    if not university:
        raise HTTPException(status_code=404, detail="University not found")

    # Update status to approved
    university.status = "approved"
    db.commit()
    db.refresh(university)
    return {"message": "University approved successfully", "university": university}


@app.delete("/universities/{university_id}")
def delete_university(university_id: int, db: Session = Depends(get_db)):
    university = db.query(University).filter(University.id == university_id).first()
    if not university:
        raise HTTPException(status_code=404, detail="University not found")

    db.delete(university)
    db.commit()
    return {"message": "University deleted successfully"}


@app.get("/dashboard/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    total_universities = db.query(func.count(University.id)).filter(University.status == "approved").scalar()
    pending_requests = db.query(func.count(University.id)).filter(University.status == "pending").scalar()

    total_students = db.query(func.coalesce(func.sum(University.student_count), 0)).filter(University.status == "approved").scalar()
    total_projects = db.query(func.coalesce(func.sum(University.projects), 0)).scalar()

    return {
        "universities": total_universities,
        "students": total_students,
        "projects": total_projects,
        "pending_requests": pending_requests
    }

@app.get("/universities/requests", response_model=List[UniversityDB])
def get_pending_requests(db: Session = Depends(get_db)):
    return db.query(University).filter(University.status == "pending").all()
