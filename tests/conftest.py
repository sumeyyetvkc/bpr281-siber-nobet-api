import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    db_yolu = tmp_path / "test.db"
    app = create_app(db_yolu)
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client
