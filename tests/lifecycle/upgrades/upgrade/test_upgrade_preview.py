from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.exceptions.enums import ExitCode
from hscaffold.models.ai_adapters.file_specs.file_spec import FileSpec
from hscaffold.models.lifecycle.changes.enums import ChangeKind
from hscaffold.models.lifecycle.roots.roots import ScopeRoots
from hscaffold.modules.lifecycle.previews.preview_screen import PreviewScreen
from hscaffold.modules.lifecycle.upgrades.upgrade import Upgrade
from tests.lifecycle.upgrades.upgrade.helpers import (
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

        code = upgrade.upgrade()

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

        code = upgrade.upgrade()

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

        code = upgrade.upgrade()

        assert code == ExitCode.SUCCESS
        assert snapshot(project) == before

    def test_the_preview_names_each_change_before_the_question(
        self, roots: ScopeRoots, templates: Path, specs: List[FileSpec]
    ) -> None:
        upgrade, probe = build_upgrade(roots, templates, specs, answers="n\n")

        upgrade.upgrade()

        output = probe.output.getvalue()
        assert output.index(INSTRUCTIONS_PATH) < output.index(Upgrade.WRITE_QUESTION)
        assert output.index(AGENT_PATH) < output.index(Upgrade.WRITE_QUESTION)

    def test_the_preview_marks_a_new_file_as_added(
        self, roots: ScopeRoots, templates: Path, specs: List[FileSpec]
    ) -> None:
        upgrade, probe = build_upgrade(roots, templates, specs, dry_run=True)

        upgrade.upgrade()

        assert PreviewScreen.WORDS[ChangeKind.ADDED] in probe.output.getvalue()

    def test_a_second_run_prints_already_up_to_date_and_changes_nothing(
        self, roots: ScopeRoots, project: Path, home: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        install(roots, templates, specs)
        before = (snapshot(project), snapshot(home))
        upgrade, probe = build_upgrade(roots, templates, specs, assume_yes=True)

        code = upgrade.upgrade()

        assert code == ExitCode.SUCCESS
        assert PreviewScreen.UP_TO_DATE in probe.output.getvalue()
        assert (snapshot(project), snapshot(home)) == before

    def test_an_up_to_date_run_asks_no_question(
        self, roots: ScopeRoots, templates: Path, specs: List[FileSpec]
    ) -> None:
        install(roots, templates, specs)
        upgrade, probe = build_upgrade(roots, templates, specs, answers="y\n")

        code = upgrade.upgrade()

        assert code == ExitCode.SUCCESS
        assert Upgrade.WRITE_QUESTION not in probe.output.getvalue()

    @pytest.mark.parametrize("dry_run", [False, True])
    def test_the_same_input_gives_the_same_output_twice(
        self, roots: ScopeRoots, templates: Path, specs: List[FileSpec], dry_run: bool
    ) -> None:
        install(roots, templates, specs)
        first, first_probe = build_upgrade(roots, templates, specs, dry_run=dry_run, assume_yes=True)
        second, second_probe = build_upgrade(roots, templates, specs, dry_run=dry_run, assume_yes=True)

        first.upgrade()
        second.upgrade()

        assert first_probe.output.getvalue() == second_probe.output.getvalue()
