from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.module.lifecycle.change.enums import ChangeKind
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.upgrade.preview.preview import UpgradePreview
from hscaffold.module.lifecycle.upgrade.upgrade import Upgrade
from tests.module.lifecycle.upgrade.upgrade.helpers import (
    AGENT_PATH,
    HAND_EDITED,
    INSTRUCTIONS_PATH,
    NEWER_AGENT_TEMPLATE,
    build_upgrade,
    install,
    snapshot,
    write_templates,
)


class TestUpgradePreview:
    def test_a_dry_run_on_a_new_project_writes_nothing_and_exits_0(
        self, roots: ScopeRoots, project: Path, home: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        before = (snapshot(project), snapshot(home))
        upgrade, probe = build_upgrade(roots, templates, specs, dry_run=True)

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.SUCCESS
        assert (snapshot(project), snapshot(home)) == before
        assert not (project / INSTRUCTIONS_PATH).exists()
        assert INSTRUCTIONS_PATH in probe.output.getvalue()

    def test_a_dry_run_changes_no_file_and_no_manifest_byte_when_a_template_is_newer(
        self, roots: ScopeRoots, project: Path, home: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        install(roots, templates, specs)
        write_templates(templates, agent=NEWER_AGENT_TEMPLATE)
        before = (snapshot(project), snapshot(home))
        upgrade, probe = build_upgrade(roots, templates, specs, dry_run=True)

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.SUCCESS
        assert (snapshot(project), snapshot(home)) == before
        assert AGENT_PATH in probe.output.getvalue()

    def test_a_dry_run_exits_0_even_when_a_file_was_edited_by_hand(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        install(roots, templates, specs)
        (project / INSTRUCTIONS_PATH).write_bytes(HAND_EDITED)
        before = snapshot(project)
        upgrade, _ = build_upgrade(roots, templates, specs, dry_run=True)

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.SUCCESS
        assert snapshot(project) == before

    def test_the_preview_names_each_change_before_the_question(
        self, roots: ScopeRoots, templates: Path, specs: List[FileSpec]
    ) -> None:
        upgrade, probe = build_upgrade(roots, templates, specs, answers="n\n")

        asyncio.run(upgrade.upgrade())

        output = probe.output.getvalue()
        assert output.index(INSTRUCTIONS_PATH) < output.index(Upgrade.WRITE_QUESTION)
        assert output.index(AGENT_PATH) < output.index(Upgrade.WRITE_QUESTION)

    def test_the_preview_marks_a_new_file_as_added(
        self, roots: ScopeRoots, templates: Path, specs: List[FileSpec]
    ) -> None:
        upgrade, probe = build_upgrade(roots, templates, specs, dry_run=True)

        asyncio.run(upgrade.upgrade())

        assert UpgradePreview.WORDS[ChangeKind.ADDED] in probe.output.getvalue()

    def test_a_second_run_prints_already_up_to_date_and_changes_nothing(
        self, roots: ScopeRoots, project: Path, home: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        install(roots, templates, specs)
        before = (snapshot(project), snapshot(home))
        upgrade, probe = build_upgrade(roots, templates, specs, assume_yes=True)

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.SUCCESS
        assert UpgradePreview.UP_TO_DATE in probe.output.getvalue()
        assert (snapshot(project), snapshot(home)) == before

    def test_an_up_to_date_run_asks_no_question(
        self, roots: ScopeRoots, templates: Path, specs: List[FileSpec]
    ) -> None:
        install(roots, templates, specs)
        upgrade, probe = build_upgrade(roots, templates, specs, answers="y\n")

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.SUCCESS
        assert Upgrade.WRITE_QUESTION not in probe.output.getvalue()

    @pytest.mark.parametrize("dry_run", [False, True])
    def test_the_same_input_gives_the_same_output_twice(
        self, roots: ScopeRoots, templates: Path, specs: List[FileSpec], dry_run: bool
    ) -> None:
        install(roots, templates, specs)
        first, first_probe = build_upgrade(roots, templates, specs, dry_run=dry_run, assume_yes=True)
        second, second_probe = build_upgrade(roots, templates, specs, dry_run=dry_run, assume_yes=True)

        asyncio.run(first.upgrade())
        asyncio.run(second.upgrade())

        assert first_probe.output.getvalue() == second_probe.output.getvalue()
