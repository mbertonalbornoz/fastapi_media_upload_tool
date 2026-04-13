
import importlib
from types import SimpleNamespace

import dotenv
import imagekitio

import app.images as images_module


def test_images_module_reads_env_and_builds_imagekit(monkeypatch):
    captured = {}

    class FakeImageKit:
        def __init__(self, **kwargs):
            captured.update(kwargs)

    monkeypatch.setenv("IMAGEKIT_PRIVATE_KEY", "private-key")
    monkeypatch.setattr(dotenv, "load_dotenv", lambda: None)
    monkeypatch.setattr(imagekitio, "ImageKit", FakeImageKit)

    reloaded = importlib.reload(images_module)

    assert reloaded.IMAGEKIT_PRIVATE_KEY == "private-key"
    assert captured["private_key"] == "private-key"


