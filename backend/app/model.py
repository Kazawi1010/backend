from sqlalchemy import Column, Integer, String,Date,func
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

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
    status = Column(String, server_default="pending", nullable=False)

    created_at = Column(Date, server_default=func.current_date(), nullable=False)
