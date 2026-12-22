from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token
from app.models.user import User, UserProfile
from app.schemas.auth import UserRegister, UserLogin, TokenResponse, UserProfileUpdate
from app.api.deps import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=TokenResponse)
async def register(req: UserRegister, db: AsyncSession = Depends(get_db)):
    clean_email = req.email.strip().lower()
    clean_name = req.full_name.strip() if req.full_name else ""

    if not clean_email or "@" not in clean_email or "." not in clean_email.split("@")[-1]:
        raise HTTPException(status_code=400, detail="Please provide a valid email address.")

    if not req.password or len(req.password.strip()) < 4:
        raise HTTPException(status_code=400, detail="Password must be at least 4 characters long.")

    if not clean_name:
        clean_name = clean_email.split("@")[0].capitalize()

    # Check if user already exists
    res = await db.execute(select(User).where(User.email == clean_email))
    if res.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="An account with this email already exists. Please log in instead.")

    new_user = User(
        email=clean_email,
        full_name=clean_name,
        hashed_password=hash_password(req.password)
    )
    db.add(new_user)
    await db.flush()

    profile = UserProfile(
        user_id=new_user.id,
        institution=req.institution,
        academic_level=req.academic_level or "graduate_student",
        primary_domain=req.primary_domain or "Computer Science & AI",
        research_interests=req.research_interests or []
    )
    db.add(profile)
    await db.commit()

    token = create_access_token({"sub": new_user.id, "email": new_user.email})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": new_user.id,
            "email": new_user.email,
            "full_name": new_user.full_name,
            "academic_level": profile.academic_level,
            "primary_domain": profile.primary_domain
        }
    }

@router.post("/login", response_model=TokenResponse)
async def login(req: UserLogin, db: AsyncSession = Depends(get_db)):
    clean_email = req.email.strip().lower()
    res = await db.execute(select(User).where(User.email == clean_email))
    user = res.scalar_one_or_none()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    # Fetch profile
    prof_res = await db.execute(select(UserProfile).where(UserProfile.user_id == user.id))
    profile = prof_res.scalar_one_or_none()

    token = create_access_token({"sub": user.id, "email": user.email})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "academic_level": profile.academic_level if profile else "graduate_student",
            "primary_domain": profile.primary_domain if profile else "Computer Science & AI"
        }
    }

@router.get("/me")
async def get_me(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    prof_res = await db.execute(select(UserProfile).where(UserProfile.user_id == user.id))
    profile = prof_res.scalar_one_or_none()

    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "profile": {
            "institution": profile.institution if profile else None,
            "academic_level": profile.academic_level if profile else "graduate_student",
            "primary_domain": profile.primary_domain if profile else "Computer Science & AI",
            "research_interests": profile.research_interests if profile else [],
            "research_experience": profile.research_experience if profile else "intermediate",
            "preferred_citation_style": profile.preferred_citation_style if profile else "IEEE",
            "publication_year_min": profile.publication_year_min if profile else "2018",
            "onboarding_completed": profile.onboarding_completed if profile else False
        }
    }

@router.patch("/profile")
async def update_profile(
    req: UserProfileUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if req.full_name is not None and req.full_name.strip():
        user.full_name = req.full_name.strip()

    prof_res = await db.execute(select(UserProfile).where(UserProfile.user_id == user.id))
    profile = prof_res.scalar_one_or_none()
    if not profile:
        profile = UserProfile(user_id=user.id)
        db.add(profile)

    if req.institution is not None:
        profile.institution = req.institution
    if req.academic_level is not None:
        profile.academic_level = req.academic_level
    if req.primary_domain is not None:
        profile.primary_domain = req.primary_domain
    if req.research_interests is not None:
        profile.research_interests = req.research_interests
    if req.research_experience is not None:
        profile.research_experience = req.research_experience
    if req.preferred_citation_style is not None:
        profile.preferred_citation_style = req.preferred_citation_style
    if req.publication_year_min is not None:
        profile.publication_year_min = req.publication_year_min
    if req.onboarding_completed is not None:
        profile.onboarding_completed = req.onboarding_completed

    await db.commit()
    return {
        "status": "success",
        "message": "Profile updated successfully",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
        },
    }

@router.post("/logout")
async def logout():
    return {"status": "success", "message": "Logged out successfully"}

