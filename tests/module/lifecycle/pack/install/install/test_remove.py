from __future__ import annotations

# Standard library imports
import io
from typing import Callable, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.module.lifecycle.pack.install.install import PackInstall
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.pack.install.install.helpers import SKILL_PACK, pin_of, skill_pack, stored
from tests.module.rule.pack.project import RulePackProject


class TestRemove:
    def _added(
        self,
        add: Callable[..., Tuple[ExitCode, str]],
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
    ) -> None:
        add(project, PackKind.SKILL, skill_pack(pack_source), assume_yes=True)

    def test_the_pin_and_the_folder_go_after_the_confirmation(
        self,
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
        add: Callable[..., Tuple[ExitCode, str]],
        flow: Callable[..., Tuple[PackInstall, io.StringIO]],
    ) -> None:
        self._added(add, project, pack_source)
        install, _ = flow(project, answers=["y"], attended=True)
        assert install.remove(PackKind.SKILL, SKILL_PACK) == ExitCode.SUCCESS
        assert pin_of(project, PackKind.SKILL, SKILL_PACK) is None
        assert not stored(project, PackKind.SKILL, SKILL_PACK)

    def test_yes_removes_without_a_question(
        self,
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
        add: Callable[..., Tuple[ExitCode, str]],
        flow: Callable[..., Tuple[PackInstall, io.StringIO]],
    ) -> None:
        self._added(add, project, pack_source)
        install, _ = flow(project)
        assert install.remove(PackKind.SKILL, SKILL_PACK, assume_yes=True) == ExitCode.SUCCESS
        assert pin_of(project, PackKind.SKILL, SKILL_PACK) is None

    def test_a_declined_removal_keeps_the_pack(
        self,
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
        add: Callable[..., Tuple[ExitCode, str]],
        flow: Callable[..., Tuple[PackInstall, io.StringIO]],
    ) -> None:
        self._added(add, project, pack_source)
        before = project.snapshot()
        install, _ = flow(project, answers=["n"], attended=True)
        install.remove(PackKind.SKILL, SKILL_PACK)
        assert project.snapshot() == before

    def test_a_kind_outside_the_three_is_refused(
        self,
        project: RulePackProject,
        pack_source: Callable[[str], LocalSource],
        add: Callable[..., Tuple[ExitCode, str]],
        flow: Callable[..., Tuple[PackInstall, io.StringIO]],
    ) -> None:
        self._added(add, project, pack_source)
        before = project.snapshot()
        install, _ = flow(project)
        assert install.remove(PackKind.RULE, SKILL_PACK, assume_yes=True) == ExitCode.FAILURE
        assert project.snapshot() == before
