import pytest

from app.core.security import get_password_hash
from app.repositories.user_repository import user_repository
from tests.conftest import auth_headers


@pytest.mark.asyncio
async def test_non_admin_forbidden(client, admin_token):
    # Create a non-admin user
    resp = await client.post(
        "/api/v1/admin/users",
        json={"email": "nonadmin@test.com"},
        headers=auth_headers(admin_token),
    )
    assert resp.status_code == 201

    # Claim password
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "nonadmin@test.com", "password": "nonadminpw1"},
    )
    non_admin_token = resp.json()["access_token"]

    # Try to access admin endpoint
    resp = await client.get("/api/v1/admin/users", headers=auth_headers(non_admin_token))
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_self_delete_blocked(client, admin_user, admin_token):
    resp = await client.delete(
        f"/api/v1/admin/users/{admin_user.id}",
        headers=auth_headers(admin_token),
    )
    assert resp.status_code == 400
    assert resp.json()["detail"] == "Cannot delete yourself"


@pytest.mark.asyncio
async def test_last_admin_delete_blocked(db_session):
    """
    Test the last-admin guard at the service layer in isolation.
    Uses a fresh session with no pre-existing admins from other tests.
    """
    import pytest as _pytest

    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
    from sqlalchemy.pool import StaticPool

    from app.db.base import Base
    from app.services.user_service import user_service

    # Isolated engine with no existing data
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        # Create the only admin
        target_admin = await user_repository.create(
            session,
            email="sole_admin@svctest.com",
            full_name="Sole Admin",
            is_admin=True,
            hashed_password=get_password_hash("solepw1"),
            password_set=True,
        )
        # Create a non-admin actor (different id, self-delete check won't fire)
        actor = await user_repository.create(
            session,
            email="actor@svctest.com",
            full_name="Actor",
            is_admin=False,
            hashed_password=get_password_hash("actorpw1"),
            password_set=True,
        )
        await session.flush()

        with _pytest.raises(ValueError, match="cannot_delete_last_admin"):
            await user_service.delete_user(session, target=target_admin, actor=actor)

    await engine.dispose()


@pytest.mark.asyncio
async def test_delete_nonexistent(client, admin_token):
    resp = await client.delete(
        "/api/v1/admin/users/99999",
        headers=auth_headers(admin_token),
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_two_admins_delete_one_token_revoked(client, admin_token):
    # Create second admin
    resp = await client.post(
        "/api/v1/admin/users",
        json={"email": "admin3@test.com", "is_admin": True},
        headers=auth_headers(admin_token),
    )
    admin3_id = resp.json()["id"]

    # Claim password for admin3
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "admin3@test.com", "password": "admin3password"},
    )
    admin3_token = resp.json()["access_token"]

    # Delete admin3 using admin_token
    resp = await client.delete(
        f"/api/v1/admin/users/{admin3_id}",
        headers=auth_headers(admin_token),
    )
    assert resp.status_code == 204

    # admin3's token should now return 401
    resp = await client.get("/api/v1/auth/me", headers=auth_headers(admin3_token))
    assert resp.status_code == 401
