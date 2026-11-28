import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.database.connection import get_connection
from app.database.setup import create_tables

# Import repositories that access the database
import app.repositories.user_repository as auth_repository
import app.repositories.transaction_repository as transaction_repository
import app.repositories.categories_repository as category_repository
import app.repositories.goal_repository as goal_repository


# ==========================================================================
# DATABASE FIXTURES
# ==========================================================================

@pytest.fixture(scope="session")
def test_db():
    """
    Prepare the PostgreSQL test database.

    The database must already exist.
    """
    create_tables()

    yield


@pytest.fixture
def db_connection(test_db):
    """
    Provide a database connection for individual tests.
    """
    connection = get_connection()

    yield connection

    connection.close()


# ==========================================================================
# REPOSITORY CONNECTION FIXTURES
# ==========================================================================

@pytest.fixture
def test_repository_db(monkeypatch):
    """
    Ensure repositories use the test database connection.
    """

    def get_test_connection():
        return get_connection()

    repositories = [
        auth_repository,
        transaction_repository,
        category_repository,
        goal_repository,
    ]

    for repository in repositories:
        monkeypatch.setattr(
            repository,
            "get_connection",
            get_test_connection
        )


# ==========================================================================
# FASTAPI CLIENT FIXTURE
# ==========================================================================

@pytest.fixture
def client(test_db, test_repository_db):
    """
    Provide a TestClient for API integration tests.
    """
    with TestClient(app) as test_client:
        yield test_client