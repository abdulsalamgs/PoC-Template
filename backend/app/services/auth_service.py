from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash, verify_password
from app.models.user import User
from app.repositories.user_repository import user_repository


class AuthService:
    async def login_or_claim(self, db: AsyncSession, *, email: str, password: str) -> User:
        """
        Returns User on success. Raises ValueError("invalid_credentials") on failure.
        Email must already be normalized by caller.
        """
        if not password or not password.strip():
            raise ValueError("invalid_credentials")
        user = await user_repository.get_by_email(db, email)
        if user is None:
            raise ValueError("invalid_credentials")
        if not user.password_set or user.hashed_password is None:
            # CLAIM PATH
            if len(password) < 8:
                raise ValueError("password_too_short")
            user.hashed_password = get_password_hash(password)
            user.password_set = True
            await db.flush()
            return user
        # VERIFY PATH
        if not verify_password(password, user.hashed_password):
            raise ValueError("invalid_credentials")
        return user

    async def change_password(
        self,
        db: AsyncSession,
        *,
        user: User,
        current_password: str,
        new_password: str,
    ) -> None:
        if not user.password_set or user.hashed_password is None:
            raise ValueError("password_not_set")
        if not verify_password(current_password, user.hashed_password):
            raise ValueError("invalid_current_password")
        user.hashed_password = get_password_hash(new_password)
        await db.flush()


auth_service = AuthService()
