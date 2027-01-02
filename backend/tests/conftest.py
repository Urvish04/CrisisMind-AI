import os
import pytest
from fastapi.testclient import TestClient

# Force cloud mode for tests so no local Qdrant/embedding model is needed
os.environ.setdefault("CLOUD_MODE", "true")

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c