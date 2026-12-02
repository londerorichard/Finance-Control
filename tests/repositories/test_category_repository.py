import pytest

from app.repositories.categories_repository import (
    create_category,
    get_category_by_id,
    get_category_by_name,
    get_category_for_user,
    update_category,
    delete_category,
)

from app.repositories.user_repository import create_user
from app.schemas import UpdateCategory


@pytest.fixture
def test_user(db_connection):
    return create_user("category_test@example.com", "hashed_password")


def test_create_category(db_connection, test_user):
    category_id = create_category(
        "Food",
        test_user.id
    )

    assert category_id is not None


def test_get_category_by_id(db_connection, test_user):
    category_id = create_category("Food", test_user.id)

    category = get_category_by_id(category_id, test_user.id)

    assert category is not None
    assert category["id"] == category_id
    assert category["name"] == "Food"


def test_get_category_by_name(db_connection, test_user):
    create_category("Food", test_user.id)

    category = get_category_by_name("Food", test_user.id)

    assert category is not None
    assert category["name"] == "Food"


def test_get_category_for_user(db_connection, test_user):
    category_id = create_category("Food", test_user.id)

    category = get_category_for_user(category_id, test_user.id)

    assert category is not None
    assert category["id"] == category_id
    assert category["name"] == "Food"
    assert category["user_id"] == test_user.id


def test_update_category(db_connection, test_user):
    category_id = create_category("Food", test_user.id)

    category_data = UpdateCategory(name="Restaurants")

    result = update_category(
        category_id,
        category_data,
        test_user.id
    )

    assert result is True

    updated_category = get_category_for_user(
        category_id,
        test_user.id
    )

    assert updated_category["name"] == "Restaurants"


def test_delete_category(db_connection, test_user):
    category_id = create_category("Food", test_user.id)

    result = delete_category(category_id, test_user.id)

    assert result is True

    category = get_category_by_id(category_id, test_user.id)

    assert category is None


def test_delete_category_not_found(db_connection, test_user):
    result = delete_category(999999, test_user.id)

    assert result is False


def test_category_name_unique_per_user(db_connection, test_user):
    create_category("Food", test_user.id)

    with pytest.raises(Exception):
        create_category("Food", test_user.id)


def test_category_names_can_repeat_between_users(db_connection, test_user):
    another_user = create_user(
        "another_category_test@example.com",
        "hashed_password"
    )

    first_category = create_category("Food", test_user.id)
    second_category = create_category("Food", another_user.id)

    assert first_category is not None
    assert second_category is not None


def test_user_cannot_access_another_users_category(
    db_connection,
    test_user
):
    another_user = create_user(
        "another_user@example.com",
        "hashed_password"
    )

    category_id = create_category("Food", test_user.id)

    category = get_category_by_id(category_id, another_user.id)

    assert category is None