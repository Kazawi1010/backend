from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import date
class UniversityBase(BaseModel):
    university_name: str
    official_email: EmailStr
    website: str
    country: str
    city: str
    contact_person_name: str
    contact_person_title: str
    contact_person_phone: Optional[str] = None
    description: str
    student_count: Optional[int] = None
    established: Optional[int] = None
    type: str
    accreditation: Optional[str] = None
    status: str
    created_at: date

class UniversityCreate(UniversityBase):
    pass

class UniversityDB(UniversityBase):
    id: int

    class Config:
        orm_mode = True
