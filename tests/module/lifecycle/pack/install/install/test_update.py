from __future__ import annotations

# Standard library imports
import asyncio
import io
from typing import Callable, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.module.lifecycle.pack.install.install import PackInstall
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.pack.install.install.helpers import (
    HOOK_PACK,
    NETWORK_COMMAND,
    SKILL,
    SKILL_PACK,
    checkouts,
    hook_pack,
    hook_text,
    pin_of,
    skill_pack,
    skill_text,
)
from tests.module.rule.pack.project import RulePackProject


class TestUpdate:
    def test_the_pin_and_the_store_move_to_the_new_tag(
        self,
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
        add: Callable[..., Tuple[ExitCode, str]],
        flow: Callable[..., Tuple[PackInstall, io.StringIO]],
    ) -> None:
        source = skill_pack(pack_source)
        add(project, PackKind.SKILL, source, assume_yes=True)
        source.with_file(f"skills/{SKILL}/SKILL.md", skill_text("Read it twice.")).tag("1.1.0")
        install, stream = flow(project)
        code = asyncio.run(install.update(PackKind.SKILL, SKILL_PACK, assume_yes=True))
        assert code == ExitCode.SUCCESS
        pin = pin_of(project, PackKind.SKILL, SKILL_PACK)
        assert pin is not None
        assert pin.version == "1.1.0"
        folder = PackSource(project.root).store.folder(PackKind.SKILL, SKILL_PACK)
        assert "Read it twice." in (folder / "skills" / SKILL / "SKILL.md").read_text(encoding="utf-8")
        assert "hscaffold upgrade" in stream.getvalue()
        assert checkouts(project) == []

    def test_the_new_version_is_scanned_again_before_it_replaces_the_pin(
        self,
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
        add: Callable[..., Tuple[ExitCode, str]],
        flow: Callable[..., Tuple[PackInstall, io.StringIO]],
    ) -> None:
        source = hook_pack(pack_source)
        add(project, PackKind.HOOK, source, assume_yes=True)
        source.with_file("hooks.yaml", hook_text(NETWORK_COMMAND)).tag("1.1.0")
        before = project.snapshot()
        install, _ = flow(project)
        code = asyncio.run(install.update(PackKind.HOOK, HOOK_PACK, assume_yes=True))
        assert code == ExitCode.FAILURE
        assert project.snapshot() == before
        assert checkouts(project) == []

    def test_a_pack_already_at_the_version_changes_nothing(
        self,
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
        add: Callable[..., Tuple[ExitCode, str]],
        flow: Callable[..., Tuple[PackInstall, io.StringIO]],
    ) -> None:
        add(project, PackKind.SKILL, skill_pack(pack_source), assume_yes=True)
        before = project.snapshot()
        install, _ = flow(project)
        code = asyncio.run(install.update(PackKind.SKILL, SKILL_PACK, assume_yes=True))
        assert code == ExitCode.SUCCESS
        assert project.snapshot() == before
        assert checkouts(project) == []
