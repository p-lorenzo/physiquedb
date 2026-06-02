import asyncio
import sys
import os

sys.path.insert(0, os.path.abspath("backend"))

from app.adapters.database import engine, get_db_session
from app.adapters.db_models import DBImage, DBBfEstimate
from sqlalchemy import select, func

async def check():
    from app.adapters.database import async_session_factory
    async with async_session_factory() as session:
        # Check total images
        res = await session.execute(select(func.count(DBImage.id)))
        print("Total images:", res.scalar())
        
        # Check images with a specific gender and tier
        res = await session.execute(
            select(DBImage, DBBfEstimate)
            .join(DBBfEstimate, DBBfEstimate.image_id == DBImage.id)
            .where(DBImage.gender == "male", DBImage.muscle_tier == "intermediate")
        )
        items = res.all()
        print("Male Intermediate images:", len(items))

        if len(items) > 0:
            print(f"Sample item: {items[0][0].gender}, {items[0][0].muscle_tier}, {items[0][1].bf_value}")

asyncio.run(check())
