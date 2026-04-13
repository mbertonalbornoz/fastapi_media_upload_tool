import os
import uuid
from types import SimpleNamespace

import pytest

# Ensure module-level env assertions/configuration pass during imports.
os.environ.setdefault("SECRET", "test-secret")
os.environ.setdefault("IMAGEKIT_PRIVATE_KEY", "test-private-key")
os.environ.setdefault("IMAGEKIT_URL", "https://example.test")


@pytest.fixture
def fake_user() -> SimpleNamespace:
    return SimpleNamespace(id=uuid.uuid4(), email="user@example.com")

