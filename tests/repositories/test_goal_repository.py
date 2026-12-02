from decimal import Decimal

import pytest

from app.repositories.goal_repository import (
    create_goal,
    get_goal_by_id,
    get_goals_by_user,
    update_goal,
    delete_goal,
    get_goal_progress,
    get_completed_goals,
    get_ongoing_goals,
)

from app.repositories.user_repository import create_user


@pytest.fixture
def test_user(db_connection):
    return create_user(
        "goal_test@example.com",
        "hashed_password"
    )


# ==========================================================================
# CREATE
# ==========================================================================

def test_create_goal(db_connection, test_user):
    goal_id = create_goal(
        user_id=test_user.id,
        goal_name="Emergency Fund",
        target_amount=Decimal("10000.00"),
        current_amount=Decimal("2000.00"),
        deadline=None,
    )

    assert goal_id is not None


# ==========================================================================
# READ
# ==========================================================================

def test_get_goal_by_id(db_connection, test_user):
    goal_id = create_goal(
        user_id=test_user.id,
        goal_name="Emergency Fund",
        target_amount=Decimal("10000.00"),
        current_amount=Decimal("2000.00"),
        deadline=None,
    )

    goal = get_goal_by_id(goal_id, test_user.id)

    assert goal is not None
    assert goal["id"] == goal_id
    assert goal["goal_name"] == "Emergency Fund"
    assert goal["target_amount"] == Decimal("10000.00")


def test_get_goal_by_id_not_found(db_connection, test_user):
    goal = get_goal_by_id(999999, test_user.id)

    assert goal is None


def test_get_goals_by_user(db_connection, test_user):
    create_goal(
        test_user.id,
        "Emergency Fund",
        Decimal("10000.00"),
        Decimal("2000.00"),
        None,
    )

    create_goal(
        test_user.id,
        "New Car",
        Decimal("30000.00"),
        Decimal("5000.00"),
        None,
    )

    goals = get_goals_by_user(test_user.id)

    assert len(goals) == 2
    assert {goal["goal_name"] for goal in goals} == {
        "Emergency Fund",
        "New Car",
    }


def test_user_cannot_access_another_users_goal(
    db_connection,
    test_user,
):
    another_user = create_user(
        "another_goal_test@example.com",
        "hashed_password"
    )

    goal_id = create_goal(
        test_user.id,
        "Emergency Fund",
        Decimal("10000.00"),
        Decimal("2000.00"),
        None,
    )

    goal = get_goal_by_id(goal_id, another_user.id)

    assert goal is None


# ==========================================================================
# UPDATE
# ==========================================================================

def test_update_goal(db_connection, test_user):
    goal_id = create_goal(
        test_user.id,
        "Emergency Fund",
        Decimal("10000.00"),
        Decimal("2000.00"),
        None,
    )

    updated_goal = update_goal(
        goal_id=goal_id,
        user_id=test_user.id,
        goal_name="Updated Emergency Fund",
        target_amount=Decimal("15000.00"),
        current_amount=Decimal("3000.00"),
        deadline=None,
    )

    assert updated_goal is not None
    assert updated_goal["goal_name"] == "Updated Emergency Fund"
    assert updated_goal["target_amount"] == Decimal("15000.00")
    assert updated_goal["current_amount"] == Decimal("3000.00")


# ==========================================================================
# DELETE
# ==========================================================================

def test_delete_goal(db_connection, test_user):
    goal_id = create_goal(
        test_user.id,
        "Emergency Fund",
        Decimal("10000.00"),
        Decimal("2000.00"),
        None,
    )

    result = delete_goal(goal_id, test_user.id)

    assert result is True
    assert get_goal_by_id(goal_id, test_user.id) is None


def test_delete_goal_not_found(db_connection, test_user):
    result = delete_goal(999999, test_user.id)

    assert result is False


# ==========================================================================
# PROGRESS
# ==========================================================================

def test_goal_progress(db_connection, test_user):
    goal_id = create_goal(
        test_user.id,
        "Emergency Fund",
        Decimal("10000.00"),
        Decimal("2500.00"),
        None,
    )

    progress = get_goal_progress(goal_id, test_user.id)

    assert progress == Decimal("25.00")


# ==========================================================================
# COMPLETED AND ONGOING GOALS
# ==========================================================================

def test_get_completed_goals(db_connection, test_user):
    create_goal(
        test_user.id,
        "Emergency Fund",
        Decimal("10000.00"),
        Decimal("10000.00"),
        None,
    )

    completed_goals = get_completed_goals(test_user.id)

    assert len(completed_goals) == 1
    assert completed_goals[0]["goal_name"] == "Emergency Fund"


def test_get_ongoing_goals(db_connection, test_user):
    create_goal(
        test_user.id,
        "Emergency Fund",
        Decimal("10000.00"),
        Decimal("2500.00"),
        None,
    )

    ongoing_goals = get_ongoing_goals(test_user.id)

    assert len(ongoing_goals) == 1
    assert ongoing_goals[0]["goal_name"] == "Emergency Fund"