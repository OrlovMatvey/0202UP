from sqlalchemy import select

from src.auth import UserData, UserTokenData, create_new_user


def test_signup_endpoint_success(client, db_session):
    response = client.post(
        "/Auth/SignUp",
        data={
            "username": "new_user",
            "email": "new@example.com",
            "password": "MySecretPassword1!",
        },
        follow_redirects=False,
    )

    assert response.status_code == 303
    assert response.headers["location"] == "/"

    assert "access_token" in response.cookies
    assert "refresh_token" in response.cookies

    user = db_session.scalar(
        select(UserData).where(UserData.email == "new@example.com")
    )
    assert user is not None


def test_signin_endpoint_success(client, db_session):
    create_new_user("anna", "anna@example.com", "AnnaPass123!", db_session)

    response = client.post(
        "/Auth/SignIn",
        data={"email": "anna@example.com", "password": "AnnaPass123!"},
        follow_redirects=False,
    )

    # Assert
    assert response.status_code == 303
    assert response.headers["location"] == "/"
    assert "access_token" in response.cookies
    assert "refresh_token" in response.cookies


def test_get_login_page_redirects_if_already_authorized(client, db_session):
    tokens = create_new_user(
        "anna",
        "anna@example.com",
        "AnnaPass123!",
        db_session
    )

    response = client.get(
        "/Auth/SignIn",
        cookies={"access_token": tokens.access_token},
        follow_redirects=False,
    )

    # Assert: уже авторизованного пользователя должно редиректить на главную
    assert response.status_code == 303
    assert response.headers["location"] == "/"


def test_get_login_page_renders_html_for_guest(client):
    response = client.get("/Auth/SignIn", follow_redirects=False)

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_logout_endpoint_deletes_token_and_cookies(client, db_session):
    tokens = create_new_user(
        "anna",
        "anna@example.com",
        "AnnaPass123!",
        db_session
    )

    response = client.get(
        "/Auth/Logout",
        cookies={
            "access_token": tokens.access_token,
            "refresh_token": tokens.refresh_token,
        },
        follow_redirects=False,
    )

    assert response.status_code == 303
    assert response.headers["location"] == "/"

    db_session.expire_all()
    token_in_db = db_session.scalar(
        select(UserTokenData).where(UserTokenData.token == tokens.refresh_token)
    )
    assert token_in_db is None
