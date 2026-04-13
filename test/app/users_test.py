import asyncio
from types import SimpleNamespace

from app import users as users_module


def test_get_jwt_strategy_uses_configured_secret():
    strategy = users_module.get_jwt_strategy()

    assert strategy.lifetime_seconds == 3600
    assert strategy.secret == users_module.SECRET


def test_get_user_manager_yields_user_manager_instance():
    fake_user_db = SimpleNamespace()

    async def _run():
        gen = users_module.get_user_manager(fake_user_db)
        manager = await anext(gen)
        await gen.aclose()
        return manager

    manager = asyncio.run(_run())

    assert isinstance(manager, users_module.UserManager)


def test_user_manager_callbacks_print_messages(capsys):
    manager = users_module.UserManager(SimpleNamespace())
    user = SimpleNamespace(id="abc")

    async def _run():
        await manager.on_after_register(user)
        await manager.on_after_forgot_password(user, token="token")
        await manager.on_after_request_verify(user, token="verify")

    asyncio.run(_run())

    out = capsys.readouterr().out
    assert "User abc has registered." in out
    assert "Reset token: token" in out
    assert "Verification token: verify" in out


def test_auth_backend_configuration():
    assert users_module.auth_backend.name == "jwt"
    assert users_module.bearer_transport.scheme.model.flows.password.tokenUrl == "auth/jwt/login"


