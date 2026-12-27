import asyncio
import runpy
import shutil
import sys
import tomllib
from pathlib import Path
from types import SimpleNamespace as Obj
from unittest.mock import AsyncMock, Mock

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def bot(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GEMINI_API_KEY", " test-only ")
    app = shutil.copy(ROOT / "app.py", tmp_path)
    session = {}
    ui = Mock()
    ui.on_message = ui.on_chat_start = ui.on_chat_end = lambda handler: handler
    ui.user_session.get = session.get
    ui.user_session.set = session.__setitem__
    ui.Message.return_value.send = AsyncMock()
    ui.Message.return_value.update = AsyncMock()
    provider = AsyncMock(return_value=Obj(choices=[Obj(message=Obj(content="answer"))]))
    monkeypatch.setitem(sys.modules, "chainlit", ui)
    monkeypatch.setitem(sys.modules, "litellm", Obj(acompletion=provider))
    return Obj(
        load=lambda: runpy.run_path(app), session=session, ui=ui, provider=provider
    )


def test_missing_key_fails_before_request(bot, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "  ")
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        bot.load()
    bot.provider.assert_not_called()


def test_history_is_session_only(bot, capsys):
    handlers = bot.load()
    asyncio.run(handlers["start_chat"]())
    asyncio.run(handlers["handle_message"](Obj(content="private input")))
    assert bot.provider.call_args.kwargs["api_key"] == "test-only"
    assert [turn["content"] for turn in bot.session["chat_history"]] == [
        "private input",
        "answer",
    ]
    asyncio.run(handlers["clear_chat_history"]())
    assert bot.session["chat_history"] == []
    assert not Path("chat_history.json").exists()
    assert capsys.readouterr() == ("", "")


def test_failed_turn_is_private(bot, capsys):
    bot.provider.side_effect = RuntimeError("sensitive provider detail")
    handlers = bot.load()
    asyncio.run(handlers["start_chat"]())
    asyncio.run(handlers["handle_message"](Obj(content="private input")))
    assert bot.session["chat_history"] == []
    assert "temporarily unavailable" in bot.ui.Message.return_value.content
    assert "sensitive" not in bot.ui.Message.return_value.content
    assert capsys.readouterr() == ("", "")


def test_browser_origins_are_local():
    config = tomllib.loads((ROOT / ".chainlit/config.toml").read_text(encoding="utf-8"))
    assert set(config["project"]["allow_origins"]) == {
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    }
