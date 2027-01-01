from __future__ import annotations

# Standard library imports
from typing import Callable, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.registry.source.exception import SEPackSourceClashError, SEPackSourceLayoutError
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.module.lifecycle.pack.install.install import PackInstall
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.pack.install.install.helpers import (
    HOOK,
    HOOK_PACK,
    SERVER_PACK,
    SKILL,
    SKILL_PACK,
    checkouts,
    hook_pack,
    pin_of,
    server_pack,
    skill_pack,
    stored,
)
from tests.module.rule.pack.project import RulePackProject


class TestAdd:
    def test_the_command_name_and_the_kinds_it_installs(self) -> None:
        assert PackInstall.COMMAND == "pack"
        assert PackInstall.KINDS == (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)

    @pytest.mark.parametrize(
        ("kind", "build", "name"),
        [
            (PackKind.SKILL, skill_pack, SKILL_PACK),
            (PackKind.HOOK, hook_pack, HOOK_PACK),
            (PackKind.MCP_SERVER, server_pack, SERVER_PACK),
        ],
    )
    def test_each_kind_is_pinned_and_stored_after_the_preview_and_the_confirmation(
        self,
        kind: PackKind,
        build: Callable[[Callable[[str], LocalSource]], LocalSource],
        name: str,
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
        add: Callable[..., Tuple[ExitCode, str]],
    ) -> None:
        source = build(pack_source)
        code, output = add(project, kind, source, answers=["y"], attended=True)
        assert code == ExitCode.SUCCESS
        pin = pin_of(project, kind, name)
        assert pin is not None
        assert pin.version == "1.0.0"
        assert pin.source == source.url
        assert pin.signed
        assert stored(project, kind, name)
        assert name in output
        assert "1.0.0" in output
        assert checkouts(project) == []

    def test_the_preview_names_the_files_of_the_pack(
        self,
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
        add: Callable[..., Tuple[ExitCode, str]],
    ) -> None:
        _, output = add(project, PackKind.SKILL, skill_pack(pack_source), assume_yes=True)
        assert f"skills/{SKILL}/SKILL.md" in output

    def test_the_next_step_names_the_upgrade_command(
        self,
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
        add: Callable[..., Tuple[ExitCode, str]],
    ) -> None:
        _, output = add(project, PackKind.SKILL, skill_pack(pack_source), assume_yes=True)
        assert "hscaffold upgrade" in output

    def test_a_declined_preview_writes_nothing(
        self,
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
        add: Callable[..., Tuple[ExitCode, str]],
    ) -> None:
        source = skill_pack(pack_source)
        before = project.snapshot()
        code, _ = add(project, PackKind.SKILL, source, answers=["n"], attended=True)
        assert code == ExitCode.SUCCESS
        assert project.snapshot() == before
        assert checkouts(project) == []

    def test_nobody_to_confirm_writes_nothing_and_fails(
        self,
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
        add: Callable[..., Tuple[ExitCode, str]],
    ) -> None:
        source = skill_pack(pack_source)
        before = project.snapshot()
        code, _ = add(project, PackKind.SKILL, source)
        assert code == ExitCode.FAILURE
        assert project.snapshot() == before
        assert checkouts(project) == []

    def test_a_hook_whose_command_is_not_installed_is_refused(
        self,
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
        add: Callable[..., Tuple[ExitCode, str]],
    ) -> None:
        source = hook_pack(pack_source, "wombat-not-installed --quiet")
        before = project.snapshot()
        code, output = add(project, PackKind.HOOK, source, assume_yes=True)
        assert code == ExitCode.FAILURE
        assert HOOK in output
        assert project.snapshot() == before
        assert checkouts(project) == []

    def test_a_kind_outside_the_three_is_refused(
        self,
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
        add: Callable[..., Tuple[ExitCode, str]],
    ) -> None:
        source = RulePackProject.fill(pack_source("rules"), {"TEAM-1": "wombat"}).tag("1.0.0")
        before = project.snapshot()
        code, _ = add(project, PackKind.RULE, source, assume_yes=True)
        assert code == ExitCode.FAILURE
        assert project.snapshot() == before
        assert checkouts(project) == []

    def test_a_pack_with_a_script_is_refused_with_its_error(
        self,
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
        add: Callable[..., Tuple[ExitCode, str]],
    ) -> None:
        source = skill_pack(pack_source).with_file(f"skills/{SKILL}/run.sh", "#!/bin/sh\nexit 0\n").tag("1.1.0")
        before = project.snapshot()
        with pytest.raises(SEPackSourceLayoutError):
            add(project, PackKind.SKILL, source, assume_yes=True)
        assert project.snapshot() == before
        assert checkouts(project) == []

    def test_a_hook_that_calls_the_engine_is_refused_with_its_error(
        self,
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
        add: Callable[..., Tuple[ExitCode, str]],
    ) -> None:
        source = hook_pack(pack_source, "hscaffold hook guard-git")
        before = project.snapshot()
        with pytest.raises(SEPackSourceClashError):
            add(project, PackKind.HOOK, source, assume_yes=True)
        assert project.snapshot() == before
        assert checkouts(project) == []
