import pytest
from decimal import Decimal
from datetime import datetime, timezone, timedelta

from app.repositories.transaction_repository import (
    create_transaction,
    get_single_transaction,
    list_transactions,
    update_transaction,
    delete_transaction,
    calculate_balance,
    get_transaction_by_category,
    get_recent_transactions,
)

from app.repositories.user_repository import create_user
from app.repositories.categories_repository import create_category


@pytest.fixture
def test_user(db_connection):
    return create_user("transaction_test@example.com", "hashed_password")


@pytest.fixture
def test_category(db_connection, test_user):
    return create_category("Food", test_user.id)


# ==========================================================================
# CREATE
# ==========================================================================

def test_create_transaction(db_connection, test_user, test_category):
    transaction_id = create_transaction(
        user_id=test_user.id,
        amount=Decimal("150.00"),
        transaction_type="expense",
        description="Groceries",
        category_id=test_category,
        account="Cash",
    )

    assert transaction_id is not None


# ==========================================================================
# READ
# ==========================================================================

def test_get_single_transaction(db_connection, test_user, test_category):
    transaction_id = create_transaction(
        user_id=test_user.id,
        amount=Decimal("150.00"),
        transaction_type="expense",
        description="Groceries",
        category_id=test_category,
        account="Cash",
    )

    transaction = get_single_transaction(
        transaction_id,
        test_user.id
    )

    assert transaction is not None
    assert transaction["id"] == transaction_id
    assert transaction["amount"] == Decimal("150.00")
    assert transaction["description"] == "Groceries"


def test_get_single_transaction_not_found(db_connection, test_user):
    transaction = get_single_transaction(999999, test_user.id)

    assert transaction is None


def test_list_transactions(db_connection, test_user, test_category):
    create_transaction(
        user_id=test_user.id,
        amount=Decimal("100.00"),
        transaction_type="expense",
        description="Groceries",
        category_id=test_category,
        account="Cash",
    )

    create_transaction(
        user_id=test_user.id,
        amount=Decimal("200.00"),
        transaction_type="income",
        description="Salary",
        category_id=None,
        account="Bank",
    )

    transactions = list_transactions(test_user.id)

    assert len(transactions) == 2


def test_user_cannot_access_another_users_transaction(
    db_connection,
    test_user,
    test_category,
):
    another_user = create_user(
        "another_transaction_test@example.com",
        "hashed_password"
    )

    transaction_id = create_transaction(
        user_id=test_user.id,
        amount=Decimal("100.00"),
        transaction_type="expense",
        description="Groceries",
        category_id=test_category,
        account="Cash",
    )

    transaction = get_single_transaction(
        transaction_id,
        another_user.id
    )

    assert transaction is None


# ==========================================================================
# UPDATE
# ==========================================================================

def test_update_transaction(db_connection, test_user, test_category):
    transaction_id = create_transaction(
        user_id=test_user.id,
        amount=Decimal("100.00"),
        transaction_type="expense",
        description="Groceries",
        category_id=test_category,
        account="Cash",
    )

    updated_transaction = update_transaction(
        transaction_id=transaction_id,
        user_id=test_user.id,
        amount=Decimal("200.00"),
        transaction_type="expense",
        description="Updated groceries",
        category_id=test_category,
        account="Credit Card",
    )

    assert updated_transaction is not None
    assert updated_transaction["amount"] == Decimal("200.00")
    assert updated_transaction["description"] == "Updated groceries"


# ==========================================================================
# DELETE
# ==========================================================================

def test_delete_transaction(db_connection, test_user, test_category):
    transaction_id = create_transaction(
        user_id=test_user.id,
        amount=Decimal("100.00"),
        transaction_type="expense",
        description="Groceries",
        category_id=test_category,
        account="Cash",
    )

    result = delete_transaction(transaction_id, test_user.id)

    assert result is True

    transaction = get_single_transaction(
        transaction_id,
        test_user.id
    )

    assert transaction is None


def test_delete_transaction_not_found(db_connection, test_user):
    result = delete_transaction(999999, test_user.id)

    assert result is False


# ==========================================================================
# BALANCE
# ==========================================================================

def test_calculate_balance(db_connection, test_user):
    create_transaction(
        user_id=test_user.id,
        amount=Decimal("1000.00"),
        transaction_type="income",
        description="Salary",
        category_id=None,
        account="Bank",
    )

    create_transaction(
        user_id=test_user.id,
        amount=Decimal("300.00"),
        transaction_type="expense",
        description="Rent",
        category_id=None,
        account="Bank",
    )

    balance = calculate_balance(test_user.id)

    assert balance == Decimal("700.00")


def test_calculate_balance_without_transactions(db_connection, test_user):
    balance = calculate_balance(test_user.id)

    assert balance == Decimal("0")


# ==========================================================================
# FILTERS
# ==========================================================================

def test_get_transaction_by_category(
    db_connection,
    test_user,
    test_category,
):
    create_transaction(
        user_id=test_user.id,
        amount=Decimal("100.00"),
        transaction_type="expense",
        description="Groceries",
        category_id=test_category,
        account="Cash",
    )

    transactions = get_transaction_by_category(
        test_category,
        test_user.id
    )

    assert len(transactions) == 1
    assert transactions[0]["category_id"] == test_category


# ==========================================================================
# RECENT TRANSACTIONS
# ==========================================================================

def test_get_recent_transactions(
    db_connection,
    test_user,
    test_category,
):
    create_transaction(
        user_id=test_user.id,
        amount=Decimal("100.00"),
        transaction_type="expense",
        description="Recent transaction",
        category_id=test_category,
        account="Cash",
    )

    transactions = get_recent_transactions(test_user.id)

    assert len(transactions) >= 1
    assert transactions[0]["description"] == "Recent transaction"