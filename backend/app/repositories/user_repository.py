from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class UserRepository:
    async def get(self, db: AsyncSession, user_id: int) -> User | None:
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_by_email(self, db: AsyncSession, email: str) -> User | None:
        result = await db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def list_all(self, db: AsyncSession) -> list[User]:
        result = await db.execute(select(User).order_by(User.id))
        return list(result.scalars().all())

    async def create(
        self,
        db: AsyncSession,
        *,
        email: str,
        full_name: str | None,
        is_admin: bool,
        hashed_password: str | None,
        password_set: bool,
    ) -> User:
        user = User(
            email=email,
            full_name=full_name,
            is_admin=is_admin,
            hashed_password=hashed_password,
            password_set=password_set,
        )
        db.add(user)
        await db.flush()
        await db.refresh(user)
        return user

    async def delete(self, db: AsyncSession, user: User) -> None:
        await db.delete(user)
        await db.flush()

    async def count_admins(self, db: AsyncSession) -> int:
        result = await db.execute(
            select(func.count(User.id)).where(User.is_admin.is_(True))
        )
        return result.scalar_one()


user_repository = UserRepository()
