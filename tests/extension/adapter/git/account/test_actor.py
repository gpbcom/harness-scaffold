from __future__ import annotations

# Standard library imports
import asyncio
from typing import Callable, Dict, Optional, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.enums import GitAccountKind
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostError,
    SEGitHostRefusedError,
    SEGitHostUnauthorizedError,
    SEGitHostUnreachableError,
)
from tests.extension.adapter.git.account.ci_host import CiHost

ANA = GitAccount(login="ana", display_name="Ana Martin", kind=GitAccountKind.PERSON)
BOT = GitAccount(login="ci-bot", display_name="CI Bot", kind=GitAccountKind.AUTOMATION)
OTHER_BOT = GitAccount(login="other-bot", kind=GitAccountKind.AUTOMATION)


class TestCiActor:
    @pytest.mark.parametrize("in_ci", [False, True])
    def test_a_persons_account_is_returned_with_no_look_up(
        self, ci_host: Callable[..., CiHost], monkeypatch: pytest.MonkeyPatch, in_ci: bool
    ) -> None:
        if in_ci:
            monkeypatch.setenv(CiHost.CI_FLAG, "true")
            monkeypatch.setenv(CiHost.CI_ACTOR, "someone")
        host = ci_host(ANA, {"someone": OTHER_BOT})

        assert asyncio.run(host.current_account()) == ANA
        assert host.lookups == []

    def test_an_automations_account_becomes_the_actor_in_ci(
        self, ci_host: Callable[..., CiHost], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(CiHost.CI_FLAG, "true")
        monkeypatch.setenv(CiHost.CI_ACTOR, "ana")
        host = ci_host(BOT, {"ana": ANA})

        assert asyncio.run(host.current_account()) == ANA
        assert host.lookups == ["ana"]

    def test_an_automations_account_stays_itself_outside_ci(
        self, ci_host: Callable[..., CiHost], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(CiHost.CI_ACTOR, "ana")
        host = ci_host(BOT, {"ana": ANA})

        assert asyncio.run(host.current_account()) == BOT
        assert host.lookups == []

    @pytest.mark.parametrize("flag", ["", "   "])
    def test_an_empty_ci_flag_is_no_ci_run(
        self, ci_host: Callable[..., CiHost], monkeypatch: pytest.MonkeyPatch, flag: str
    ) -> None:
        monkeypatch.setenv(CiHost.CI_FLAG, flag)
        monkeypatch.setenv(CiHost.CI_ACTOR, "ana")
        host = ci_host(BOT, {"ana": ANA})

        assert asyncio.run(host.current_account()) == BOT

    def test_a_ci_run_with_no_actor_keeps_the_automation(
        self, ci_host: Callable[..., CiHost], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(CiHost.CI_FLAG, "true")
        host = ci_host(BOT, {"ana": ANA})

        assert asyncio.run(host.current_account()) == BOT
        assert host.lookups == []

    @pytest.mark.parametrize("refusal", [SEGitHostRefusedError, SEGitHostUnauthorizedError])
    def test_a_refused_credential_gives_the_actor_in_ci(
        self, ci_host: Callable[..., CiHost], monkeypatch: pytest.MonkeyPatch, refusal: Type[SEGitHostError]
    ) -> None:
        monkeypatch.setenv(CiHost.CI_FLAG, "true")
        monkeypatch.setenv(CiHost.CI_ACTOR, "ana")
        host = ci_host(refusal("github", "current_account", "The token is refused.", "Give a token."), {"ana": ANA})

        assert asyncio.run(host.current_account()) == ANA

    @pytest.mark.parametrize("refusal", [SEGitHostRefusedError, SEGitHostUnauthorizedError])
    def test_a_refused_credential_propagates_outside_ci(
        self, ci_host: Callable[..., CiHost], monkeypatch: pytest.MonkeyPatch, refusal: Type[SEGitHostError]
    ) -> None:
        monkeypatch.setenv(CiHost.CI_ACTOR, "ana")
        host = ci_host(refusal("github", "current_account", "The token is refused.", "Give a token."), {"ana": ANA})

        with pytest.raises(refusal):
            asyncio.run(host.current_account())

    @pytest.mark.parametrize("known", [{}, {"ana": OTHER_BOT}])
    def test_an_actor_the_host_does_not_know_or_that_is_an_automation_is_never_returned(
        self, ci_host: Callable[..., CiHost], monkeypatch: pytest.MonkeyPatch, known: Dict[str, GitAccount]
    ) -> None:
        monkeypatch.setenv(CiHost.CI_FLAG, "true")
        monkeypatch.setenv(CiHost.CI_ACTOR, "ana")
        host = ci_host(BOT, known)

        assert asyncio.run(host.current_account()) == BOT

    @pytest.mark.parametrize("known", [{}, {"ana": OTHER_BOT}])
    def test_a_refused_credential_with_no_usable_actor_propagates(
        self, ci_host: Callable[..., CiHost], monkeypatch: pytest.MonkeyPatch, known: Dict[str, GitAccount]
    ) -> None:
        monkeypatch.setenv(CiHost.CI_FLAG, "true")
        monkeypatch.setenv(CiHost.CI_ACTOR, "ana")
        host = ci_host(SEGitHostUnauthorizedError("github", "current_account", "Refused.", "Give a token."), known)

        with pytest.raises(SEGitHostUnauthorizedError):
            asyncio.run(host.current_account())

    @pytest.mark.parametrize("in_ci", [False, True])
    def test_an_unreachable_host_propagates(
        self, ci_host: Callable[..., CiHost], monkeypatch: pytest.MonkeyPatch, in_ci: bool
    ) -> None:
        if in_ci:
            monkeypatch.setenv(CiHost.CI_FLAG, "true")
            monkeypatch.setenv(CiHost.CI_ACTOR, "ana")
        host = ci_host(
            SEGitHostUnreachableError("github", "current_account", "Unreachable.", "Check the network."), {"ana": ANA}
        )

        with pytest.raises(SEGitHostUnreachableError):
            asyncio.run(host.current_account())

    def test_the_actor_is_the_stripped_value_read_at_each_call(
        self, ci_host: Callable[..., CiHost], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        host = ci_host(BOT)
        monkeypatch.setenv(CiHost.CI_FLAG, "true")
        monkeypatch.setenv(CiHost.CI_ACTOR, "  ana  ")
        first = host.ci_actor()
        monkeypatch.setenv(CiHost.CI_ACTOR, "bob")

        assert first == "ana"
        assert host.ci_actor() == "bob"

    @pytest.mark.parametrize("flag", [None, ""])
    def test_there_is_no_actor_outside_ci(
        self, ci_host: Callable[..., CiHost], monkeypatch: pytest.MonkeyPatch, flag: Optional[str]
    ) -> None:
        if flag is not None:
            monkeypatch.setenv(CiHost.CI_FLAG, flag)
        monkeypatch.setenv(CiHost.CI_ACTOR, "ana")

        assert ci_host(BOT).ci_actor() is None
