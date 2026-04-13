import importlib
import sys
from types import SimpleNamespace
from unittest.mock import Mock


class _SessionState(dict):
    def __getattr__(self, item):
        return self[item]

    def __setattr__(self, key, value):
        self[key] = value


class _Context:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class _FakeStreamlit:
    def __init__(self):
        self.session_state = _SessionState()
        self.sidebar = _Context()

    def set_page_config(self, **kwargs):
        return None

    def markdown(self, *args, **kwargs):
        return None

    def text_input(self, *args, **kwargs):
        return ""

    def columns(self, spec):
        return (_Context(), _Context()) if len(spec) == 2 else tuple(_Context() for _ in spec)

    def button(self, *args, **kwargs):
        return False

    def error(self, *args, **kwargs):
        return None

    def success(self, *args, **kwargs):
        return None

    def info(self, *args, **kwargs):
        return None

    def warning(self, *args, **kwargs):
        return None

    def rerun(self):
        return None

    def container(self):
        return _Context()

    def image(self, *args, **kwargs):
        return None

    def video(self, *args, **kwargs):
        return None

    def file_uploader(self, *args, **kwargs):
        return None

    def text_area(self, *args, **kwargs):
        return ""

    def spinner(self, *args, **kwargs):
        return _Context()

    def balloons(self):
        return None


class _FakeCookieController:
    def __init__(self):
        self._data = {}

    def get(self, key):
        return self._data.get(key)

    def set(self, key, value):
        self._data[key] = value

    def remove(self, key):
        self._data.pop(key, None)


def _load_frontend_with_fakes(monkeypatch):
    fake_st = _FakeStreamlit()
    fake_cookie_module = SimpleNamespace(CookieController=_FakeCookieController)

    monkeypatch.setitem(sys.modules, "streamlit", fake_st)
    monkeypatch.setitem(sys.modules, "streamlit_cookies_controller", fake_cookie_module)
    sys.modules.pop("app.frontend", None)

    return importlib.import_module("app.frontend")


def test_auth_headers_uses_session_token(monkeypatch):
    frontend = _load_frontend_with_fakes(monkeypatch)
    frontend.st.session_state.token = "abc"

    assert frontend.auth_headers() == {"Authorization": "Bearer abc"}


def test_api_helpers_call_requests_with_expected_arguments(monkeypatch):
    frontend = _load_frontend_with_fakes(monkeypatch)
    frontend.st.session_state.token = "jwt-token"

    post = Mock(return_value="ok-post")
    get = Mock(return_value="ok-get")
    delete = Mock(return_value="ok-delete")

    monkeypatch.setattr(frontend.requests, "post", post)
    monkeypatch.setattr(frontend.requests, "get", get)
    monkeypatch.setattr(frontend.requests, "delete", delete)

    assert frontend.api_post("/x", json={"a": 1}) == "ok-post"
    assert frontend.api_get("/y", timeout=3) == "ok-get"
    assert frontend.api_delete("/z") == "ok-delete"

    post.assert_called_once_with("http://localhost:8000/x", json={"a": 1})
    get.assert_called_once_with(
        "http://localhost:8000/y",
        headers={"Authorization": "Bearer jwt-token"},
        timeout=3,
    )
    delete.assert_called_once_with(
        "http://localhost:8000/z",
        headers={"Authorization": "Bearer jwt-token"},
    )


