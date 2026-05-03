from app.core.config import get_settings
from app.core.security import get_password_hash
from app.db.session import AsyncSessionLocal
from app.repositories.user_repository import user_repository


async def seed_admin_if_needed() -> None:
    settings = get_settings()
    async with AsyncSessionLocal() as db:
        admin_count = await user_repository.count_admins(db)
        if admin_count > 0:
            return
        email = settings.ADMIN_EMAIL.strip().lower()
        existing = await user_repository.get_by_email(db, email)
        if existing is not None:
            existing.is_admin = True
            existing.hashed_password = get_password_hash(settings.ADMIN_PASSWORD)
            existing.password_set = True
        else:
            await user_repository.create(
                db,
                email=email,
                full_name="Admin",
                is_admin=True,
                hashed_password=get_password_hash(settings.ADMIN_PASSWORD),
                password_set=True,
            )
        await db.commit()
