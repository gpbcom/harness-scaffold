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
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.upgrade.preview.preview import UpgradePreview
from hscaffold.module.lifecycle.upgrade.upgrade import Upgrade
from tests.module.lifecycle.upgrade.upgrade.helpers import AGENT_PATH, build_upgrade, install, snapshot, write_templates


class TestUpgradeMerge:
    HEADER = "<!-- hscaffold-override: three-way -->\n"
    BASE_TEMPLATE = "# Planner of {{project.name}}\nIntro line.\nMiddle line one.\nMiddle line two.\nTail line.\n"
    TEAM_BODY = "# Planner of demo\nIntro line, by the team.\nMiddle line one.\nMiddle line two.\nTail line.\n"
    ENGINE_TAIL_TEMPLATE = (
        "# Planner of {{project.name}}\nIntro line.\nMiddle line one.\nMiddle line two.\nTail line, by the engine.\n"
    )
    ENGINE_INTRO_TEMPLATE = (
        "# Planner of {{project.name}}\nIntro line, by the engine.\nMiddle line one.\nMiddle line two.\nTail line.\n"
    )
    BOTH_BODY = (
        "# Planner of demo\nIntro line, by the team.\nMiddle line one.\nMiddle line two.\nTail line, by the engine.\n"
    )
    TEAM_KEPT_BODY = (
        "# Planner of demo\nIntro line, by the team.\nMiddle line one.\nMiddle line two.\nTail line, by the engine.\n"
    )
    ENGINE_TAKEN_BODY = (
        "# Planner of demo\nIntro line, by the engine.\nMiddle line one.\nMiddle line two.\nTail line.\n"
    )
    PLAIN_OVERRIDE = "Our own planner.\n"
    TAIL_LINE = 5
    INTRO_LINE = 2

    ############################
    # Internal Helpers Methods #
    ############################

    def _override_file(self, project: Path) -> Path:
        return project / ".hscaffold" / "overrides" / AGENT_PATH

    def _prepare(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec], newer: str, header: bool = True
    ) -> bytes:
        """Install with a team override and a new engine template, and return the override's bytes."""
        write_templates(templates, agent=self.BASE_TEMPLATE)
        override = self._override_file(project)
        override.parent.mkdir(parents=True, exist_ok=True)
        text = (self.HEADER + self.TEAM_BODY) if header else self.PLAIN_OVERRIDE
        override.write_text(text, encoding="utf-8", newline="\n")
        install(roots, templates, specs)
        write_templates(templates, agent=newer)
        return override.read_bytes()

    ############################
    # Publicly Exposed Methods #
    ############################

    def test_a_merge_confirmed_then_a_write_holds_both_changes(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        self._prepare(roots, project, templates, specs, self.ENGINE_TAIL_TEMPLATE)
        upgrade, probe = build_upgrade(roots, templates, specs, answers="y\ny\n")

        code = asyncio.run(upgrade.upgrade())

        output = probe.output.getvalue()
        assert code == ExitCode.SUCCESS
        assert (project / AGENT_PATH).read_text(encoding="utf-8") == self.BOTH_BODY
        assert UpgradePreview.MERGE_TITLE in output
        assert UpgradePreview.MERGED_LINE.format(path=AGENT_PATH, line=self.TAIL_LINE) in output
        assert Upgrade.MERGE_QUESTION.format(path=AGENT_PATH) in output

    @pytest.mark.parametrize(
        ("choice", "expected"),
        [("team", TEAM_BODY), ("engine", ENGINE_TAKEN_BODY)],
    )
    def test_an_overlap_prints_both_sides_and_follows_the_answer(
        self,
        roots: ScopeRoots,
        project: Path,
        templates: Path,
        specs: List[FileSpec],
        choice: str,
        expected: str,
    ) -> None:
        self._prepare(roots, project, templates, specs, self.ENGINE_INTRO_TEMPLATE)
        upgrade, probe = build_upgrade(roots, templates, specs, answers=f"y\n{choice}\ny\n")

        code = asyncio.run(upgrade.upgrade())

        output = probe.output.getvalue()
        team_side = UpgradePreview.TEAM_SIDE.format(line=self.INTRO_LINE)
        engine_side = UpgradePreview.ENGINE_SIDE.format(line=self.INTRO_LINE)
        question = Upgrade.OVERLAP_QUESTION.format(line=self.INTRO_LINE, path=AGENT_PATH)
        assert code == ExitCode.SUCCESS
        assert output.index(team_side) < output.index(engine_side) < output.index(question)
        assert (project / AGENT_PATH).read_text(encoding="utf-8") == expected

    def test_nothing_is_written_before_the_final_confirmation(
        self, roots: ScopeRoots, project: Path, home: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        self._prepare(roots, project, templates, specs, self.ENGINE_INTRO_TEMPLATE)
        before = (snapshot(project), snapshot(home))
        upgrade, probe = build_upgrade(roots, templates, specs, answers="y\nengine\nn\n")

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.SUCCESS
        assert Upgrade.OVERLAP_QUESTION.format(line=self.INTRO_LINE, path=AGENT_PATH) in probe.output.getvalue()
        assert (snapshot(project), snapshot(home)) == before

    def test_yes_with_an_overlap_merges_the_rest_keeps_the_team_text_and_exits_1(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        newer = (
            "# Planner of {{project.name}}\nIntro line, by the engine.\nMiddle line one.\n"
            "Middle line two.\nTail line, by the engine.\n"
        )
        self._prepare(roots, project, templates, specs, newer)
        upgrade, probe = build_upgrade(roots, templates, specs, assume_yes=True)

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.FAILURE
        assert (project / AGENT_PATH).read_text(encoding="utf-8") == self.TEAM_KEPT_BODY
        assert Upgrade.OVERLAP_KEPT.format(path=AGENT_PATH) in probe.output.getvalue()

    def test_yes_without_an_overlap_merges_and_exits_0(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        self._prepare(roots, project, templates, specs, self.ENGINE_TAIL_TEMPLATE)
        upgrade, probe = build_upgrade(roots, templates, specs, assume_yes=True)

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.SUCCESS
        assert (project / AGENT_PATH).read_text(encoding="utf-8") == self.BOTH_BODY
        assert Upgrade.OVERLAP_KEPT.format(path=AGENT_PATH) not in probe.output.getvalue()

    @pytest.mark.parametrize(
        ("answers", "assume_yes", "interactive"),
        [
            ("y\nteam\ny\n", False, True),
            ("y\nengine\ny\n", False, True),
            ("n\ny\n", False, True),
            ("y\nengine\nn\n", False, True),
            ("", True, True),
            ("", False, False),
        ],
    )
    def test_the_override_file_is_byte_identical_after_every_run(
        self,
        roots: ScopeRoots,
        project: Path,
        templates: Path,
        specs: List[FileSpec],
        answers: str,
        assume_yes: bool,
        interactive: bool,
    ) -> None:
        newer = self.ENGINE_INTRO_TEMPLATE
        override_bytes = self._prepare(roots, project, templates, specs, newer)
        upgrade, _ = build_upgrade(
            roots, templates, specs, answers=answers, assume_yes=assume_yes, interactive=interactive
        )

        asyncio.run(upgrade.upgrade())

        assert self._override_file(project).read_bytes() == override_bytes

    def test_a_declined_merge_keeps_the_override_and_lists_the_unmerged_change(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        self._prepare(roots, project, templates, specs, self.ENGINE_TAIL_TEMPLATE)
        managed_before = (project / AGENT_PATH).read_bytes()
        upgrade, probe = build_upgrade(roots, templates, specs, answers="n\ny\n")

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.SUCCESS
        assert (project / AGENT_PATH).read_bytes() == managed_before
        assert UpgradePreview.UNMERGED_LINE.format(path=AGENT_PATH, line=self.TAIL_LINE) in probe.output.getvalue()

    def test_without_a_terminal_and_without_yes_nothing_is_written_bases_included(
        self, roots: ScopeRoots, project: Path, home: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        self._prepare(roots, project, templates, specs, self.ENGINE_TAIL_TEMPLATE)
        before = (snapshot(project), snapshot(home))
        upgrade, _ = build_upgrade(roots, templates, specs, interactive=False)

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.FAILURE
        assert (snapshot(project), snapshot(home)) == before

    def test_a_dry_run_writes_nothing_and_exits_0(
        self, roots: ScopeRoots, project: Path, home: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        self._prepare(roots, project, templates, specs, self.ENGINE_TAIL_TEMPLATE)
        before = (snapshot(project), snapshot(home))
        upgrade, _ = build_upgrade(roots, templates, specs, dry_run=True)

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.SUCCESS
        assert (snapshot(project), snapshot(home)) == before

    def test_a_second_run_after_an_accepted_merge_changes_nothing_and_asks_no_merge_question(
        self, roots: ScopeRoots, project: Path, home: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        self._prepare(roots, project, templates, specs, self.ENGINE_TAIL_TEMPLATE)
        first, _ = build_upgrade(roots, templates, specs, answers="y\ny\n")
        asyncio.run(first.upgrade())
        before = (snapshot(project), snapshot(home))
        second, probe = build_upgrade(roots, templates, specs, answers="y\ny\n")

        code = asyncio.run(second.upgrade())

        assert code == ExitCode.SUCCESS
        assert (snapshot(project), snapshot(home)) == before
        assert Upgrade.MERGE_QUESTION.format(path=AGENT_PATH) not in probe.output.getvalue()

    def test_an_override_without_the_header_replaces_and_offers_no_merge(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        override_bytes = self._prepare(roots, project, templates, specs, self.ENGINE_TAIL_TEMPLATE, header=False)
        upgrade, probe = build_upgrade(roots, templates, specs, answers="y\ny\n")

        code = asyncio.run(upgrade.upgrade())

        output = probe.output.getvalue()
        assert code == ExitCode.SUCCESS
        assert (project / AGENT_PATH).read_bytes() == override_bytes
        assert UpgradePreview.MERGE_TITLE not in output
        assert Upgrade.MERGE_QUESTION.format(path=AGENT_PATH) not in output
