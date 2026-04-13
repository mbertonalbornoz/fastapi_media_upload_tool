import asyncio
import datetime
import io
import uuid
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

from fastapi import HTTPException

from app import app as app_module


def test_upload_file_creates_post_and_persists(fake_user, monkeypatch):
    upload_response = SimpleNamespace(url="https://cdn.example/img.jpg", name="img.jpg")
    fake_imagekit = SimpleNamespace(files=SimpleNamespace(upload=Mock(return_value=upload_response)))
    monkeypatch.setattr(app_module, "imagekit", fake_imagekit)

    session = SimpleNamespace(add=Mock(), commit=AsyncMock(), refresh=AsyncMock())
    file = SimpleNamespace(
        filename="photo.jpg",
        file=io.BytesIO(b"data"),
        content_type="image/jpeg",
    )

    post = asyncio.run(
        app_module.upload_file(
            file=file,
            caption="hello",
            session=session,
            user=fake_user,
        )
    )

    assert post.caption == "hello"
    assert post.url == "https://cdn.example/img.jpg"
    assert post.file_type == "image"
    assert post.user_id == fake_user.id
    session.add.assert_called_once()
    session.commit.assert_awaited_once()
    session.refresh.assert_awaited_once()


def test_upload_file_wraps_errors(fake_user, monkeypatch):
    fake_imagekit = SimpleNamespace(files=SimpleNamespace(upload=Mock(side_effect=RuntimeError("boom"))))
    monkeypatch.setattr(app_module, "imagekit", fake_imagekit)

    session = SimpleNamespace(add=Mock(), commit=AsyncMock(), refresh=AsyncMock())
    file = SimpleNamespace(
        filename="photo.jpg",
        file=io.BytesIO(b"data"),
        content_type="image/jpeg",
    )

    try:
        asyncio.run(app_module.upload_file(file=file, caption="x", session=session, user=fake_user))
        assert False, "Expected HTTPException"
    except HTTPException as exc_info:
        assert exc_info.status_code == 500
        assert "boom" in exc_info.detail


def test_get_feed_serializes_posts(fake_user):
    post = SimpleNamespace(
        id=uuid.uuid4(),
        user_id=fake_user.id,
        caption="caption",
        url="https://cdn.example/post.jpg",
        file_type="image",
        file_name="post.jpg",
        created_at=datetime.datetime(2024, 1, 1, tzinfo=datetime.UTC),
        email=fake_user.email,
    )
    result = SimpleNamespace(scalars=Mock(return_value=SimpleNamespace(all=lambda: [post])))
    session = SimpleNamespace(execute=AsyncMock(return_value=result))

    payload = asyncio.run(app_module.get_feed(session=session, user=fake_user))

    assert len(payload["posts"]) == 1
    assert payload["posts"][0]["id"] == str(post.id)
    assert payload["posts"][0]["is_owner"] is True


def test_delete_post_success(fake_user):
    post = SimpleNamespace(id=uuid.uuid4(), user_id=fake_user.id)
    result = SimpleNamespace(scalars=Mock(return_value=SimpleNamespace(first=lambda: post)))
    session = SimpleNamespace(execute=AsyncMock(return_value=result), delete=AsyncMock(), commit=AsyncMock())

    payload = asyncio.run(app_module.delete_post(str(post.id), session=session, user=fake_user))

    assert payload["success"] is True
    session.delete.assert_awaited_once_with(post)
    session.commit.assert_awaited_once()


def test_delete_post_invalid_uuid_returns_500(fake_user):
    session = SimpleNamespace(execute=AsyncMock(), delete=AsyncMock(), commit=AsyncMock())

    try:
        asyncio.run(app_module.delete_post("not-a-uuid", session=session, user=fake_user))
        assert False, "Expected HTTPException"
    except HTTPException as exc_info:
        assert exc_info.status_code == 500


