import pytest

from app.repositories.user_repository import (
    create_user,
    get_user_by_email,
    get_user_by_id,
    get_user_by_google_id,
    create_google_user,
    email_exists,
    update_user_profile,
    change_password,
    delete_user_account,
)


def test_create_user(db_connection):
    user = create_user("test@example.com", "hashed_password")

    assert user.id is not None
    assert user.email == "test@example.com"


def test_get_user_by_email(db_connection):
    create_user("test@example.com", "hashed_password")

    user = get_user_by_email("test@example.com")

    assert user is not None
    assert user["email"] == "test@example.com"


def test_get_user_by_email_not_found(db_connection):
    user = get_user_by_email("unknown@example.com")

    assert user is None


def test_get_user_by_id(db_connection):
    created_user = create_user("test@example.com", "hashed_password")

    user = get_user_by_id(created_user.id)

    assert user is not None
    assert user["id"] == created_user.id


def test_get_user_by_google_id(db_connection):
    created_user = create_google_user(
        "google@example.com",
        "google_123"
    )

    user = get_user_by_google_id("google_123")

    assert user is not None
    assert user["id"] == created_user["id"]


def test_email_exists(db_connection):
    create_user("test@example.com", "hashed_password")

    assert email_exists("test@example.com") is True


def test_email_does_not_exist(db_connection):
    assert email_exists("unknown@example.com") is False


def test_create_google_user(db_connection):
    user = create_google_user(
        "google@example.com",
        "google_123"
    )

    assert user["id"] is not None
    assert user["email"] == "google@example.com"
    assert user["google_id"] == "google_123"


def test_update_user_profile(db_connection):
    user = create_user("old@example.com", "hashed_password")

    updated_user = update_user_profile(
        user.id,
        "new@example.com"
    )

    assert updated_user is not None
    assert updated_user["email"] == "new@example.com"


def test_change_password(db_connection):
    user = create_user("test@example.com", "old_hash")

    result = change_password(user.id, "new_hash")

    assert result is True

    updated_user = get_user_by_id(user.id)

    assert updated_user["password_hash"] == "new_hash"


def test_delete_user_account(db_connection):
    user = create_user("test@example.com", "hashed_password")

    result = delete_user_account(user.id)

    assert result is True
    assert get_user_by_id(user.id) is None


def test_delete_user_account_not_found(db_connection):
    result = delete_user_account(999999)

    assert result is False