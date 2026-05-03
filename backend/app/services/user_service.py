from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.user_repository import user_repository


def normalize_email(email: str) -> str:
    return email.strip().lower()


class UserService:
    async def create_user(
        self,
        db: AsyncSession,
        *,
        email: str,
        full_name: str | None,
        is_admin: bool,
    ) -> User:
        norm = normalize_email(email)
        existing = await user_repository.get_by_email(db, norm)
        if existing is not None:
            raise ValueError("email_already_exists")
        return await user_repository.create(
            db,
            email=norm,
            full_name=full_name,
            is_admin=is_admin,
            hashed_password=None,
            password_set=False,
        )

    async def delete_user(self, db: AsyncSession, *, target: User, actor: User) -> None:
        if target.id == actor.id:
            raise ValueError("cannot_delete_self")
        if target.is_admin:
            admin_count = await user_repository.count_admins(db)
            if admin_count <= 1:
                raise ValueError("cannot_delete_last_admin")
        await user_repository.delete(db, target)


user_service = UserService()
