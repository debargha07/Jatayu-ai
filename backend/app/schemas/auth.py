from typing import Optional, List
from pydantic import BaseModel

class UserRegister(BaseModel):
    email: str
    password: str
    full_name: Optional[str] = "Researcher"
    institution: Optional[str] = None
    academic_level: Optional[str] = "graduate_student"
    primary_domain: Optional[str] = "Computer Science & AI"
    research_interests: Optional[List[str]] = []

class UserLogin(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict

class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    institution: Optional[str] = None
    academic_level: Optional[str] = None
    primary_domain: Optional[str] = None
    research_interests: Optional[List[str]] = None
    research_experience: Optional[str] = None
    preferred_citation_style: Optional[str] = None
    publication_year_min: Optional[str] = None
    onboarding_completed: Optional[bool] = None

class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    profile: Optional[dict] = None

