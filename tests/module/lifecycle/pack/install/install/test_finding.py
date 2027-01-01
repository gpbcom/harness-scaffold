from __future__ import annotations

# Standard library imports
from typing import Callable, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.registry.source.enums import PackKind
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.pack.install.install.helpers import (
    FINDING_PATH,
    HOOK_PACK,
    NETWORK_COMMAND,
    checkouts,
    hook_pack,
    pin_of,
    stored,
)
from tests.module.rule.pack.project import RulePackProject


class TestFinding:
    DECLINE: List[str] = ["skip", "n"]
    ACCEPT: List[str] = ["write", "y"]

    @pytest.mark.parametrize("assume_yes", [False, True])
    def test_a_hook_that_reaches_the_network_is_asked_about_and_a_declined_finding_writes_nothing(
        self,
        assume_yes: bool,
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
        add: Callable[..., Tuple[ExitCode, str]],
    ) -> None:
        source = hook_pack(pack_source, NETWORK_COMMAND)
        before = project.snapshot()
        _, output = add(project, PackKind.HOOK, source, answers=self.DECLINE, attended=True, assume_yes=assume_yes)
        assert FINDING_PATH in output
        assert project.snapshot() == before
        assert checkouts(project) == []

    def test_with_no_terminal_yes_never_answers_a_finding(
        self,
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
        add: Callable[..., Tuple[ExitCode, str]],
    ) -> None:
        source = hook_pack(pack_source, NETWORK_COMMAND)
        before = project.snapshot()
        code, _ = add(project, PackKind.HOOK, source, assume_yes=True)
        assert code == ExitCode.FAILURE
        assert project.snapshot() == before
        assert checkouts(project) == []

    def test_an_accepted_finding_installs_the_hook(
        self,
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
        add: Callable[..., Tuple[ExitCode, str]],
    ) -> None:
        source = hook_pack(pack_source, NETWORK_COMMAND)
        code, _ = add(project, PackKind.HOOK, source, answers=self.ACCEPT, attended=True, assume_yes=True)
        assert code == ExitCode.SUCCESS
        assert pin_of(project, PackKind.HOOK, HOOK_PACK) is not None
        assert stored(project, PackKind.HOOK, HOOK_PACK)
