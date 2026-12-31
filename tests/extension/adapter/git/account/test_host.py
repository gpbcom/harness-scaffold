from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import Dict, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.enums import GitAccountKind

ACTOR = GitAccount(login="ana", display_name="Ana Martin", kind=GitAccountKind.PERSON)
AUTOMATION = GitAccount(login="ci-bot", display_name="CI Bot", kind=GitAccountKind.AUTOMATION)


class TestHostActor:
    def test_in_a_ci_run_the_answer_is_the_actor(
        self, automation_host: Tuple[GitHostAdapter, Dict[str, str], str], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        adapter, ci, _ = automation_host
        for name, value in ci.items():
            monkeypatch.setenv(name, value)

        assert asyncio.run(adapter.current_account()) == ACTOR

    def test_outside_a_ci_run_the_automation_stays_itself(
        self, automation_host: Tuple[GitHostAdapter, Dict[str, str], str]
    ) -> None:
        adapter, _, _ = automation_host

        assert asyncio.run(adapter.current_account()) == AUTOMATION

    def test_the_actor_alone_makes_no_ci_run(
        self, automation_host: Tuple[GitHostAdapter, Dict[str, str], str], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        adapter, ci, _ = automation_host
        flag = next(iter(ci))
        for name, value in ci.items():
            if name != flag:
                monkeypatch.setenv(name, value)

        assert asyncio.run(adapter.current_account()) == AUTOMATION

    def test_the_token_is_in_no_answer_and_no_log_record(
        self,
        automation_host: Tuple[GitHostAdapter, Dict[str, str], str],
        monkeypatch: pytest.MonkeyPatch,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        adapter, ci, token = automation_host
        caplog.set_level(logging.DEBUG)
        outside = asyncio.run(adapter.current_account())
        for name, value in ci.items():
            monkeypatch.setenv(name, value)
        inside = asyncio.run(adapter.current_account())

        assert token not in repr(outside) + repr(inside)
        assert all(token not in record.getMessage() for record in caplog.records)
