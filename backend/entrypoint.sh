#!/usr/bin/env bash
set -e
.venv/bin/alembic upgrade head
.venv/bin/python - <<'PY'
import asyncio

from app.db.session import AsyncSessionLocal
from app.seed.seed_runner import seed_all


async def main() -> None:
    async with AsyncSessionLocal() as session:
        await seed_all(session)


asyncio.run(main())
PY
exec .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
