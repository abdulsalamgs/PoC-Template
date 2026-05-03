from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_admin
from app.db.session import get_db
from app.models.user import User
from app.repositories.user_repository import user_repository
from app.schemas.user import UserCreate, UserOut
from app.services.user_service import user_service

router = APIRouter(
    prefix="/admin/users",
    tags=["admin"],
    dependencies=[Depends(get_current_admin)],
)


@router.post("", response_model=UserOut, status_code=201)
async def create_user(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    try:
        user = await user_service.create_user(
            db,
            email=payload.email,
            full_name=payload.full_name,
            is_admin=payload.is_admin,
        )
    except ValueError:
        raise HTTPException(status_code=409, detail="Email already exists")
    return user


@router.get("", response_model=list[UserOut])
async def list_users(db: AsyncSession = Depends(get_db)):
    return await user_repository.list_all(db)


@router.delete("/{user_id}", status_code=204)
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):
    target = await user_repository.get(db, user_id)
    if target is None:
        raise HTTPException(status_code=404, detail="User not found")
    try:
        await user_service.delete_user(db, target=target, actor=current_user)
    except ValueError as e:
        msg = {
            "cannot_delete_self": "Cannot delete yourself",
            "cannot_delete_last_admin": "Cannot delete the last admin",
        }[str(e)]
        raise HTTPException(status_code=400, detail=msg)
