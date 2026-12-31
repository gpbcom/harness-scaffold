from __future__ import annotations

# Standard library imports
import asyncio
import re
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.backup.backup import BackupFolder
from hscaffold.module.lifecycle.upgrade.upgrade import Upgrade
from hscaffold.module.rule.render.command.command import CommandRender
from tests.module.lifecycle.upgrade.upgrade.helpers import (
    AGENT_PATH,
    AGENT_TEXT,
    HAND_EDITED,
    INSTRUCTIONS_PATH,
    INSTRUCTIONS_TEXT,
    NEWER_AGENT_TEMPLATE,
    NEWER_AGENT_TEXT,
    backup_files,
    build_upgrade,
    install,
    snapshot,
    write_templates,
)


class TestUpgradeConfirmation:
    STAMP_PATTERN = re.compile(r"^\d{8}T\d{6}Z$")

    def _instructions(self, project: Path) -> bytes:
        commands = CommandRender()
        block = commands.block(HarnessConfigFile().load(project / "harness.yaml"))
        return commands.place(INSTRUCTIONS_TEXT.decode("utf-8"), block).encode("utf-8")

    @pytest.mark.parametrize("answer", ["y", "yes", "Y"])
    def test_a_confirming_answer_writes_the_files_after_the_preview(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec], answer: str
    ) -> None:
        upgrade, probe = build_upgrade(roots, templates, specs, answers=f"{answer}\n")

        code = asyncio.run(upgrade.upgrade())

        output = probe.output.getvalue()
        assert code == ExitCode.SUCCESS
        assert output.index(INSTRUCTIONS_PATH) < output.index(Upgrade.WRITE_QUESTION)
        assert (project / INSTRUCTIONS_PATH).read_bytes() == self._instructions(project)
        assert (project / AGENT_PATH).read_bytes() == AGENT_TEXT
        assert ManifestFile().read(project) is not None

    @pytest.mark.parametrize("answer", ["n", "no", ""])
    def test_a_declined_answer_writes_nothing_and_exits_0(
        self, roots: ScopeRoots, project: Path, home: Path, templates: Path, specs: List[FileSpec], answer: str
    ) -> None:
        before = (snapshot(project), snapshot(home))
        upgrade, probe = build_upgrade(roots, templates, specs, answers=f"{answer}\n")

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.SUCCESS
        assert (snapshot(project), snapshot(home)) == before
        assert "Nothing written." in probe.output.getvalue()

    def test_without_a_terminal_and_without_yes_the_output_names_yes_and_nothing_is_written(
        self, roots: ScopeRoots, project: Path, home: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        before = (snapshot(project), snapshot(home))
        upgrade, probe = build_upgrade(roots, templates, specs, interactive=False)

        code = asyncio.run(upgrade.upgrade())

        output = probe.output.getvalue()
        assert code == ExitCode.FAILURE
        assert Upgrade.YES_OPTION in output
        assert INSTRUCTIONS_PATH in output
        assert (snapshot(project), snapshot(home)) == before

    def test_without_a_terminal_a_drifted_file_still_writes_nothing_and_exits_1(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        install(roots, templates, specs)
        (project / INSTRUCTIONS_PATH).write_bytes(HAND_EDITED)
        write_templates(templates, agent=NEWER_AGENT_TEMPLATE)
        before = snapshot(project)
        upgrade, probe = build_upgrade(roots, templates, specs, interactive=False)

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.FAILURE
        assert Upgrade.YES_OPTION in probe.output.getvalue()
        assert snapshot(project) == before

    def test_a_drifted_file_confirmed_for_replacement_is_backed_up_then_written(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        install(roots, templates, specs)
        (project / INSTRUCTIONS_PATH).write_bytes(HAND_EDITED)
        upgrade, probe = build_upgrade(roots, templates, specs, answers="y\ny\n")

        code = asyncio.run(upgrade.upgrade())

        saved = backup_files(project)
        question = Upgrade.REPLACE_QUESTION.format(path=INSTRUCTIONS_PATH)
        assert code == ExitCode.SUCCESS
        assert question in probe.output.getvalue()
        assert (project / INSTRUCTIONS_PATH).read_bytes() == self._instructions(project)
        assert [path.read_bytes() for path in saved] == [HAND_EDITED]
        assert saved[0].relative_to(project / BackupFolder.FOLDER).parts[1:] == (INSTRUCTIONS_PATH,)
        assert self.STAMP_PATTERN.match(saved[0].relative_to(project / BackupFolder.FOLDER).parts[0])

    def test_a_drifted_file_left_in_place_is_kept_while_the_other_changes_are_written(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        install(roots, templates, specs)
        (project / INSTRUCTIONS_PATH).write_bytes(HAND_EDITED)
        write_templates(templates, agent=NEWER_AGENT_TEMPLATE)
        upgrade, _ = build_upgrade(roots, templates, specs, answers="n\ny\n")

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.FAILURE
        assert (project / INSTRUCTIONS_PATH).read_bytes() == HAND_EDITED
        assert (project / AGENT_PATH).read_bytes() == NEWER_AGENT_TEXT
        assert backup_files(project) == []

    def test_a_declined_write_keeps_a_drifted_file_and_makes_no_backup(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        install(roots, templates, specs)
        (project / INSTRUCTIONS_PATH).write_bytes(HAND_EDITED)
        before = snapshot(project)
        upgrade, _ = build_upgrade(roots, templates, specs, answers="y\nn\n")

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.SUCCESS
        assert snapshot(project) == before
        assert backup_files(project) == []

    def test_a_run_after_a_replacement_changes_nothing_more(
        self, roots: ScopeRoots, project: Path, home: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        install(roots, templates, specs)
        (project / INSTRUCTIONS_PATH).write_bytes(HAND_EDITED)
        first, _ = build_upgrade(roots, templates, specs, answers="y\ny\n")
        asyncio.run(first.upgrade())
        before = (snapshot(project), snapshot(home))
        second, _ = build_upgrade(roots, templates, specs, answers="y\ny\n")

        code = asyncio.run(second.upgrade())

        assert code == ExitCode.SUCCESS
        assert (snapshot(project), snapshot(home)) == before
