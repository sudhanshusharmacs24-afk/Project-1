from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class InquiryCreate(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    phone_number: str = Field(..., min_length=6, max_length=20)
    college_name: str = Field(..., min_length=2, max_length=150)
    current_year: str = Field(..., min_length=1, max_length=50)
    target_company: Optional[str] = Field(None, max_length=100)
    message: str = Field(..., min_length=5, max_length=2000)


class InquiryInDB(InquiryCreate):
    created_at: datetime = Field(default_factory=datetime.utcnow)
    status: str = "new"


class InquiryResponse(BaseModel):
    id: str
    full_name: str
    email: str
    phone_number: str
    college_name: str
    current_year: str
    target_company: Optional[str] = None
    message: str
    created_at: datetime
    status: str
