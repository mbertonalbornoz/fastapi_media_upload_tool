import uuid

from app import schemas


def test_post_create_schema_fields():
    model = schemas.PostCreate(title="t", content="c")

    assert model.title == "t"
    assert model.content == "c"


def test_post_response_schema_fields():
    model = schemas.PostResponse(title="t", content="c")

    assert model.model_dump() == {"title": "t", "content": "c"}


def test_user_schemas_can_be_constructed():
    user_create = schemas.UserCreate(email="u@example.com", password="password123")
    user_read = schemas.UserRead(id=uuid.uuid4(), email="u@example.com", is_active=True, is_superuser=False, is_verified=False)
    user_update = schemas.UserUpdate(email="next@example.com")

    assert user_create.email == "u@example.com"
    assert user_read.is_active is True
    assert user_update.email == "next@example.com"


