from contextlib import asynccontextmanager
from datetime import datetime
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select, update

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.db.session import AsyncSessionLocal
from app.models.inspection import Inspection, InspectionStatus
from app.services.audit.audit_writer import AUDIT, write as write_audit
from app.startup.seed_admin import seed_admin_if_needed

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await seed_admin_if_needed()
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Inspection).where(
                Inspection.status.in_(
                    [InspectionStatus.running.value, InspectionStatus.queued.value]
                )
            )
        )
        interrupted = result.scalars().all()
        for insp in interrupted:
            await session.execute(
                update(Inspection)
                .where(Inspection.id == insp.id)
                .values(
                    status=InspectionStatus.failed.value,
                    error="interrupted_by_restart",
                    finished_at=datetime.utcnow(),
                )
            )
            await write_audit(
                session,
                actor_user_id=None,
                action=AUDIT.INSPECTION_INTERRUPTED,
                target_type="inspection",
                target_id=insp.id,
                payload={"reason": "interrupted_by_restart"},
            )
        if interrupted:
            await session.commit()
    yield


app = FastAPI(title="Kickstarter API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_STR)

os.makedirs("/tmp/hls", exist_ok=True)
app.mount("/hls", StaticFiles(directory="/tmp/hls"), name="hls")
