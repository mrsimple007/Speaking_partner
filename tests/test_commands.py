import re
from unittest.mock import AsyncMock

from bot.commands import COMMAND_ORDER, DESCRIPTIONS, build_commands, register_commands
from tests.conftest import run


def test_every_language_describes_every_command_within_telegram_limits():
    for lang, texts in DESCRIPTIONS.items():
        assert set(texts) == set(COMMAND_ORDER), lang
        for cmd, desc in texts.items():
            assert re.fullmatch(r"[a-z0-9_]{1,32}", cmd)
            assert 1 <= len(desc) <= 256


def test_admin_commands_not_listed():
    assert not {"admin", "send"} & set(COMMAND_ORDER)


def test_listed_commands_have_handlers():
    """Every command in the menu must actually be handled somewhere."""
    from pathlib import Path
    src = "".join(p.read_text() for p in Path(__file__).resolve().parent.parent.rglob("*.py")
                  if "tests" not in p.parts)
    handled = set(re.findall(r'CommandHandler\(\s*"(\w+)"', src))
    assert set(COMMAND_ORDER) <= handled, set(COMMAND_ORDER) - handled


def test_register_sets_default_uz_ru():
    bot = AsyncMock()
    assert run(register_commands(bot)) == 3
    calls = {c.kwargs["language_code"]: c.args[0] for c in bot.set_my_commands.await_args_list}
    assert set(calls) == {None, "uz", "ru"}
    assert calls[None][0].description == "Start the bot / sign up"
    assert calls["ru"][1].description == "Главное меню"
    assert [c.command for c in calls["uz"]] == COMMAND_ORDER


def test_register_failure_does_not_raise():
    bot = AsyncMock()
    bot.set_my_commands.side_effect = [Exception("network"), True, True]
    assert run(register_commands(bot)) == 2


def test_build_commands_order():
    assert [c.command for c in build_commands("en")] == COMMAND_ORDER
