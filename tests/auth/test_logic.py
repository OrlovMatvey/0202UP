import pytest
from sqlalchemy import select

from src.auth.models import UserData, UserTokenData
from src.auth.service import authenticate_user, create_new_user
from src.exceptions import ConflictError, IncorrectInput
from src.security import verify_password


def test_create_new_user_success(db_session):
    tokens = create_new_user(
        username="chef_ivan",
        email="ivan@example.com",
        password="StrongPassword123",
        db=db_session,
    )

    assert tokens.access_token
    assert tokens.refresh_token
    assert tokens.access_expires_in > 0

    user = db_session.scalar(
        select(UserData).where(UserData.email == "ivan@example.com")
    )
    assert user is not None
    assert user.username == "chef_ivan"
    assert verify_password("StrongPassword123", user.hash_password)

    user_token = db_session.scalar(
        select(UserTokenData).where(UserTokenData.user_id == user.id)
    )
    assert user_token is not None
    assert user_token.token == tokens.refresh_token


def test_create_new_user_duplicate_email(db_session):
    create_new_user("user1", "duplicate@example.com", "Pass123", db_session)

    with pytest.raises(ConflictError):
        create_new_user(
            "user2",
            "duplicate@example.com",
            "Pass456",
            db_session
        )


def test_authenticate_user_success_and_token_update(db_session):
    first_tokens = create_new_user(  # noqa: F841
        "ivan",
        "ivan@example.com",
        "Pass123",
        db_session
    )

    new_tokens = authenticate_user("ivan@example.com", "Pass123", db_session)

    assert new_tokens.access_token
    user = db_session.scalar(
        select(UserData).where(UserData.email == "ivan@example.com")
    )
    tokens_in_db = db_session.scalar(
        select(UserTokenData).where(UserTokenData.user_id == user.id)
    )

    assert tokens_in_db
    assert tokens_in_db.token == new_tokens.refresh_token


@pytest.mark.parametrize("email, password", [
    ("wrong@example.com", "Pass123"),
    ("ivan@example.com", "WrongPassword"),
])
def test_authenticate_user_invalid_credentials(db_session, email, password):
    create_new_user("ivan", "ivan@example.com", "Pass123", db_session)

    with pytest.raises(IncorrectInput):
        authenticate_user(email, password, db_session)
