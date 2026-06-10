from __future__ import annotations

import math
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import and_, func, select, desc, asc, case
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.adapters.database import get_db_session
from app.adapters.db_models import DBBfEstimate, DBImage
from app.adapters.storage import ImageStoragePort, get_storage_adapter
from app.domain.models import EstimateSource, Gender, MuscleTier
from app.routers.auth import get_current_user
from app.adapters.db_models import DBUser

router = APIRouter(prefix="/api/gallery", tags=["gallery"])

# ── Schemas ─────────────────────────────────────────────────────────────

class EstimateResponse(BaseModel):
    id: UUID
    bf_value: float
    source: EstimateSource
    created_at: str
    is_mine: bool | None = None

class GalleryImage(BaseModel):
    image_id: UUID
    storage_key: str
    age: int
    gender: Gender
    height: float
    weight: float
    muscle_tier: MuscleTier
    vote_count: int
    has_voted: bool
    average_bf: float | None = None  # None if user hasn't voted
    uploaded_at: str
    is_ai_generated: bool

class GalleryResponse(BaseModel):
    items: list[GalleryImage]
    total: int
    page: int
    pages: int

class ImageDetailResponse(BaseModel):
    image_id: UUID
    storage_key: str
    age: int
    gender: Gender
    height: float
    weight: float
    muscle_tier: MuscleTier
    vote_count: int
    has_voted: bool
    average_bf: float | None = None
    uploaded_at: str
    is_ai_generated: bool
    estimates: list[EstimateResponse] | None = None # Only populated if has_voted is true or it's user's own image

class VoteRequest(BaseModel):
    bf_value: float = Field(..., ge=2.0, le=60.0)

# ── Endpoints ───────────────────────────────────────────────────────────

@router.get("", response_model=GalleryResponse)
async def get_gallery(
    current_user: Annotated[DBUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db_session)],
    storage: Annotated[ImageStoragePort, Depends(get_storage_adapter)],
    page: int = Query(1, ge=1),
    limit: int = Query(12, ge=1, le=50),
    gender: Gender | None = None,
    min_age: int | None = None,
    max_age: int | None = None,
    min_weight: float | None = None,
    max_weight: float | None = None,
    min_height: float | None = None,
    max_height: float | None = None,
    muscle_tiers: list[MuscleTier] | None = Query(None),
    sort_by: str = Query("uploaded_at", pattern="^(uploaded_at|age|weight|height|vote_count)$"),
    sort_desc: bool = Query(True),
):
    """Fetch paginated gallery images with filters and sorting."""
    # Build conditions
    conditions = []
    if gender:
        conditions.append(DBImage.gender == gender)
    if min_age is not None:
        conditions.append(DBImage.age >= min_age)
    if max_age is not None:
        conditions.append(DBImage.age <= max_age)
    if min_weight is not None:
        conditions.append(DBImage.weight >= min_weight)
    if max_weight is not None:
        conditions.append(DBImage.weight <= max_weight)
    if min_height is not None:
        conditions.append(DBImage.height >= min_height)
    if max_height is not None:
        conditions.append(DBImage.height <= max_height)
    if muscle_tiers:
        conditions.append(DBImage.muscle_tier.in_(muscle_tiers))

    # We need to compute vote count, average bf, and whether current user has voted.
    # Because of the complexity, we'll use a subquery or join and group by.
    # To keep it performant and simple for SQLite/Postgres:
    stmt = select(
        DBImage,
        func.count(DBBfEstimate.id).label("vote_count"),
        func.avg(DBBfEstimate.bf_value).label("average_bf"),
        func.sum(
            case((DBBfEstimate.user_id == current_user.id, 1), else_=0)
        ).label("user_voted_count")
    ).outerjoin(DBBfEstimate, DBBfEstimate.image_id == DBImage.id)

    if conditions:
        stmt = stmt.where(and_(*conditions))

    stmt = stmt.group_by(DBImage.id)

    # Sorting
    sort_column = None
    if sort_by == "age":
        sort_column = DBImage.age
    elif sort_by == "weight":
        sort_column = DBImage.weight
    elif sort_by == "height":
        sort_column = DBImage.height
    elif sort_by == "vote_count":
        sort_column = func.count(DBBfEstimate.id)
    else:
        sort_column = DBImage.uploaded_at

    if sort_desc:
        stmt = stmt.order_by(desc(sort_column), desc(DBImage.id))
    else:
        stmt = stmt.order_by(asc(sort_column), asc(DBImage.id))

    # Pagination
    offset = (page - 1) * limit
    stmt_paginated = stmt.offset(offset).limit(limit)

    # Count total
    count_stmt = select(func.count(DBImage.id))
    if conditions:
        count_stmt = count_stmt.where(and_(*conditions))
    total_result = await db.execute(count_stmt)
    total = total_result.scalar_one()

    # Fetch paginated results
    results = await db.execute(stmt_paginated)
    rows = results.all()

    items = []
    for db_img, vote_count, average_bf, user_voted_count in rows:
        url = await storage.get_image_url(db_img.storage_key)
        has_voted = user_voted_count is not None and user_voted_count > 0
        is_owner = db_img.user_id == current_user.id
        
        # Determine if we should show average bf
        # Show if the user has voted or is the owner
        show_bf = has_voted or is_owner

        items.append(
            GalleryImage(
                image_id=db_img.id,
                storage_key=url,
                age=db_img.age,
                gender=db_img.gender,
                height=db_img.height,
                weight=db_img.weight,
                muscle_tier=db_img.muscle_tier,
                vote_count=vote_count,
                has_voted=has_voted,
                average_bf=average_bf if show_bf else None,
                uploaded_at=db_img.uploaded_at.isoformat(),
                is_ai_generated=db_img.is_ai_generated,
            )
        )

    return GalleryResponse(
        items=items,
        total=total,
        page=page,
        pages=math.ceil(total / limit) if total > 0 else 1
    )


@router.get("/{image_id}", response_model=ImageDetailResponse)
async def get_gallery_image_detail(
    image_id: UUID,
    current_user: Annotated[DBUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db_session)],
    storage: Annotated[ImageStoragePort, Depends(get_storage_adapter)],
):
    stmt = (
        select(DBImage)
        .options(selectinload(DBImage.estimates))
        .where(DBImage.id == image_id)
    )
    result = await db.execute(stmt)
    db_img = result.scalar_one_or_none()

    if not db_img:
        raise HTTPException(status_code=404, detail="ERR_IMAGE_NOT_FOUND")

    has_voted = any(est.user_id == current_user.id for est in db_img.estimates)
    is_owner = db_img.user_id == current_user.id
    
    vote_count = len(db_img.estimates)
    average_bf = sum(est.bf_value for est in db_img.estimates) / vote_count if vote_count > 0 else 0.0

    url = await storage.get_image_url(db_img.storage_key)

    show_data = has_voted or is_owner

    return ImageDetailResponse(
        image_id=db_img.id,
        storage_key=url,
        age=db_img.age,
        gender=db_img.gender,
        height=db_img.height,
        weight=db_img.weight,
        muscle_tier=db_img.muscle_tier,
        vote_count=vote_count,
        has_voted=has_voted,
        average_bf=average_bf if show_data else None,
        uploaded_at=db_img.uploaded_at.isoformat(),
        is_ai_generated=db_img.is_ai_generated,
        estimates=[
            EstimateResponse(
                id=est.id,
                bf_value=est.bf_value,
                source=est.source,
                created_at=est.created_at.isoformat(),
                is_mine=(est.user_id == current_user.id)
            ) for est in db_img.estimates
        ] if show_data else None
    )


@router.post("/{image_id}/vote", status_code=201)
async def submit_vote(
    image_id: UUID,
    payload: VoteRequest,
    current_user: Annotated[DBUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db_session)],
):
    # 1. Check if image exists
    result = await db.execute(select(DBImage).where(DBImage.id == image_id))
    db_img = result.scalar_one_or_none()

    if not db_img:
        raise HTTPException(status_code=404, detail="ERR_IMAGE_NOT_FOUND")

    # 2. Check if user is owner
    if db_img.user_id == current_user.id:
        raise HTTPException(status_code=403, detail="ERR_VOTE_OWN_IMAGE")

    # 3. Check if already voted
    existing_vote = await db.execute(
        select(DBBfEstimate).where(
            DBBfEstimate.image_id == image_id,
            DBBfEstimate.user_id == current_user.id
        )
    )
    if existing_vote.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="ERR_ALREADY_VOTED")

    # 4. Save vote
    new_estimate = DBBfEstimate(
        image_id=image_id,
        user_id=current_user.id,
        bf_value=payload.bf_value,
        source=EstimateSource.COMMUNITY_VOTE
    )
    db.add(new_estimate)
    await db.commit()

    return {"message": "MSG_VOTE_SAVED", "estimate_id": new_estimate.id}
