from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.adapters.database import get_db_session
from app.adapters.db_models import DBImage, DBBfEstimate, DBUser
from app.routers.auth import get_current_user
from typing import Annotated
from pydantic import BaseModel
import subprocess
import os
import sys

router = APIRouter(prefix="/api/admin", tags=["admin"])

async def get_admin_user(current_user: Annotated[DBUser, Depends(get_current_user)]):
    admin_emails_str = os.getenv("ADMIN_EMAILS", "")
    admin_emails = [email.strip() for email in admin_emails_str.split(",") if email.strip()]
    if current_user.email not in admin_emails:
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return current_user

class AdminImage(BaseModel):
    image_id: str
    storage_key: str
    age: int
    gender: str
    height: float
    weight: float
    muscle_tier: str
    bf_value: float

@router.get("/ai-images", response_model=list[AdminImage])
async def list_ai_images(
    admin: Annotated[DBUser, Depends(get_admin_user)],
    db: Annotated[AsyncSession, Depends(get_db_session)]
):
    stmt = (
        select(DBImage, DBBfEstimate)
        .join(DBBfEstimate, DBBfEstimate.image_id == DBImage.id)
        .where(DBImage.is_ai_generated == True)
        .order_by(DBImage.uploaded_at.desc())
    )
    result = await db.execute(stmt)
    rows = result.all()
    
    out = []
    # get image url from storage adapter
    from app.adapters.storage import get_storage_adapter
    storage = get_storage_adapter()
    
    for img, est in rows:
        # Use storage adapter to get full URL if needed, but storage_key might already be full for AI.
        url = await storage.get_image_url(img.storage_key)
        
        gender_str = img.gender.value if hasattr(img.gender, "value") else str(img.gender)
        tier_str = img.muscle_tier.value if hasattr(img.muscle_tier, "value") else str(img.muscle_tier)
        
        out.append(AdminImage(
            image_id=str(img.id),
            storage_key=url,
            age=img.age,
            gender=gender_str.lower(),
            height=img.height,
            weight=img.weight,
            muscle_tier=tier_str.lower(),
            bf_value=est.bf_value
        ))
    return out

def run_seeder_task(age: int, bf: float, h: float, w: float, gender: str, tier: str):
    script_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../scripts/seed_fixtures_flux.py"))
    env = os.environ.copy()
    g = "m" if gender == "male" else "f"
    cmd = [
        sys.executable, script_path,
        "--age", str(age),
        "--bf", str(bf),
        "--height", str(h),
        "--weight", str(w),
        "--gender", g,
        "--muscle-tier", tier,
        "--overwrite-existing"
    ]
    subprocess.run(cmd, env=env)

@router.post("/ai-images/{image_id}/regenerate")
async def regenerate_ai_image(
    image_id: str,
    background_tasks: BackgroundTasks,
    admin: Annotated[DBUser, Depends(get_admin_user)],
    db: Annotated[AsyncSession, Depends(get_db_session)]
):
    stmt = select(DBImage).where(DBImage.id == image_id, DBImage.is_ai_generated == True)
    res = await db.execute(stmt)
    img = res.scalar_one_or_none()
    
    if not img:
        raise HTTPException(status_code=404, detail="AI image not found")
        
    stmt_est = select(DBBfEstimate).where(DBBfEstimate.image_id == img.id)
    res_est = await db.execute(stmt_est)
    est = res_est.scalar_one_or_none()
    if not est:
        raise HTTPException(status_code=404, detail="Estimate not found")
        
    age = img.age
    bf = est.bf_value
    h = img.height
    w = img.weight
    gender = (img.gender.value if hasattr(img.gender, "value") else str(img.gender)).lower()
    tier = (img.muscle_tier.value if hasattr(img.muscle_tier, "value") else str(img.muscle_tier)).lower()

    # Cascade deletes estimate
    await db.delete(img)
    await db.commit()

    background_tasks.add_task(run_seeder_task, age, bf, h, w, gender, tier)
    
    return {"message": "Image deleted and regeneration started in background"}
