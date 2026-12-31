from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.managed.exception import SETemplateVariableMissing
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.exception import SELifecycleConfigRefused, SELifecycleManifestUnreadable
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
    OVERRIDE_TEXT,
    agent_spec,
    build_upgrade,
    install,
    snapshot,
    write_templates,
)

RULES_PATH = ".claude/rules/index.md"


class TestUpgradeWrite:
    def _instructions(self, project: Path) -> bytes:
        commands = CommandRender()
        block = commands.block(HarnessConfigFile().load(project / "harness.yaml"))
        return commands.place(INSTRUCTIONS_TEXT.decode("utf-8"), block).encode("utf-8")

    def test_yes_writes_every_file_and_the_manifest_and_exits_0(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        upgrade, _ = build_upgrade(roots, templates, specs, assume_yes=True)

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.SUCCESS
        assert (project / INSTRUCTIONS_PATH).read_bytes() == self._instructions(project)
        assert (project / AGENT_PATH).read_bytes() == AGENT_TEXT
        manifest = ManifestFile().read(project)
        assert manifest is not None
        assert sorted(entry.path for entry in manifest.files) == sorted([AGENT_PATH, INSTRUCTIONS_PATH, RULES_PATH])
        assert (project / RULES_PATH).read_text(encoding="utf-8").startswith("<!-- hscaffold:rules:start -->")

    def test_yes_asks_no_question_even_with_a_terminal(
        self, roots: ScopeRoots, templates: Path, specs: List[FileSpec]
    ) -> None:
        upgrade, probe = build_upgrade(roots, templates, specs, answers="n\n", assume_yes=True)

        asyncio.run(upgrade.upgrade())

        assert Upgrade.WRITE_QUESTION not in probe.output.getvalue()
        assert probe.in_stream().read() == "n\n"

    def test_yes_asks_no_question_without_a_terminal(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        upgrade, probe = build_upgrade(roots, templates, specs, interactive=False, assume_yes=True)

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.SUCCESS
        assert Upgrade.WRITE_QUESTION not in probe.output.getvalue()
        assert (project / INSTRUCTIONS_PATH).read_bytes() == self._instructions(project)

    def test_yes_prints_what_it_wrote(self, roots: ScopeRoots, templates: Path, specs: List[FileSpec]) -> None:
        upgrade, probe = build_upgrade(roots, templates, specs, assume_yes=True)

        asyncio.run(upgrade.upgrade())

        assert "Written: 3 files." in probe.output.getvalue()

    def test_a_newer_template_rewrites_only_the_file_it_changes(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        install(roots, templates, specs)
        write_templates(templates, agent=NEWER_AGENT_TEMPLATE)
        instructions_before = snapshot(project)[INSTRUCTIONS_PATH]
        upgrade, _ = build_upgrade(roots, templates, specs, assume_yes=True)

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.SUCCESS
        assert (project / AGENT_PATH).read_bytes() == NEWER_AGENT_TEXT
        assert snapshot(project)[INSTRUCTIONS_PATH] == instructions_before

    def test_an_override_stays_byte_for_byte_unchanged_and_stays_in_force(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        override = project / ".hscaffold" / "overrides" / INSTRUCTIONS_PATH
        override.parent.mkdir(parents=True)
        override.write_bytes(OVERRIDE_TEXT)
        before = snapshot(project)[".hscaffold/overrides/" + INSTRUCTIONS_PATH]
        upgrade, _ = build_upgrade(roots, templates, specs, assume_yes=True)

        asyncio.run(upgrade.upgrade())

        assert (project / INSTRUCTIONS_PATH).read_bytes() == OVERRIDE_TEXT
        assert snapshot(project)[".hscaffold/overrides/" + INSTRUCTIONS_PATH] == before

    def test_an_override_is_still_in_force_after_the_template_changes(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        override = project / ".hscaffold" / "overrides" / AGENT_PATH
        override.parent.mkdir(parents=True)
        override.write_bytes(OVERRIDE_TEXT)
        install(roots, templates, specs)
        write_templates(templates, agent=NEWER_AGENT_TEMPLATE)
        upgrade, _ = build_upgrade(roots, templates, specs, assume_yes=True)

        asyncio.run(upgrade.upgrade())

        assert (project / AGENT_PATH).read_bytes() == OVERRIDE_TEXT
        assert override.read_bytes() == OVERRIDE_TEXT

    def test_a_file_edited_by_hand_is_skipped_with_yes_and_the_exit_is_1(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        install(roots, templates, specs)
        (project / INSTRUCTIONS_PATH).write_bytes(HAND_EDITED)
        before = ManifestFile().read(project)
        upgrade, probe = build_upgrade(roots, templates, specs, assume_yes=True)

        code = asyncio.run(upgrade.upgrade())

        after = ManifestFile().read(project)
        assert code == ExitCode.FAILURE
        assert (project / INSTRUCTIONS_PATH).read_bytes() == HAND_EDITED
        assert before is not None
        assert after is not None
        assert after.entry(INSTRUCTIONS_PATH) == before.entry(INSTRUCTIONS_PATH)
        assert "Skipped: 1" in probe.output.getvalue()

    def test_a_file_no_longer_generated_is_removed_with_its_empty_folders_and_its_manifest_entry(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        install(roots, templates, specs)
        (project / "notes.txt").write_bytes(b"mine\n")
        upgrade, _ = build_upgrade(roots, templates, [specs[0]], assume_yes=True)

        code = asyncio.run(upgrade.upgrade())

        manifest = ManifestFile().read(project)
        assert code == ExitCode.SUCCESS
        assert not (project / AGENT_PATH).exists()
        assert not (project / AGENT_PATH).parent.exists()
        assert (project / RULES_PATH).is_file()
        assert (project / INSTRUCTIONS_PATH).read_bytes() == self._instructions(project)
        assert (project / "notes.txt").read_bytes() == b"mine\n"
        assert manifest is not None
        assert sorted(entry.path for entry in manifest.files) == sorted([INSTRUCTIONS_PATH, RULES_PATH])

    def test_a_file_that_is_not_in_the_manifest_is_never_overwritten(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        (project / INSTRUCTIONS_PATH).write_bytes(HAND_EDITED)
        upgrade, _ = build_upgrade(roots, templates, specs, assume_yes=True)

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.FAILURE
        assert (project / INSTRUCTIONS_PATH).read_bytes() == HAND_EDITED
        assert (project / AGENT_PATH).read_bytes() == AGENT_TEXT

    def test_the_global_scope_changes_only_the_home_folder(
        self, roots: ScopeRoots, project: Path, home: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        before = snapshot(project)
        upgrade, _ = build_upgrade(roots, templates, specs, scope=AiToolScope.GLOBAL, assume_yes=True)

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.SUCCESS
        assert snapshot(project) == before
        assert (home / INSTRUCTIONS_PATH).read_bytes() == INSTRUCTIONS_TEXT
        assert ManifestFile().read(home) is not None

    def test_a_second_run_with_yes_changes_nothing(
        self, roots: ScopeRoots, project: Path, home: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        install(roots, templates, specs)
        before = (snapshot(project), snapshot(home))
        upgrade, _ = build_upgrade(roots, templates, specs, assume_yes=True)

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.SUCCESS
        assert (snapshot(project), snapshot(home)) == before

    def test_a_project_without_a_tool_at_the_chosen_scope_says_so_and_exits_0(
        self, roots: ScopeRoots, project: Path, home: Path, templates: Path
    ) -> None:
        (project / "harness.yaml").write_text(
            (project / "harness.yaml")
            .read_text(encoding="utf-8")
            .replace("ai-tools:\n- id: claude-code\n  scope: project\n", "ai-tools: []\n"),
            encoding="utf-8",
        )
        upgrade, probe = build_upgrade(roots, templates, [agent_spec()], assume_yes=True)

        code = asyncio.run(upgrade.upgrade())

        assert code == ExitCode.SUCCESS
        assert Upgrade.NO_TOOL in probe.output.getvalue()
        assert snapshot(home) == {}

    @pytest.mark.parametrize("text", [None, "project: [unclosed\n", "project:\n  name: demo\nunknown-key: 1\n"])
    def test_a_missing_or_invalid_harness_yaml_is_refused_and_nothing_is_written(
        self, roots: ScopeRoots, project: Path, home: Path, templates: Path, specs: List[FileSpec], text: Optional[str]
    ) -> None:
        if text is None:
            (project / "harness.yaml").unlink()
        else:
            (project / "harness.yaml").write_text(text, encoding="utf-8")
        before = (snapshot(project), snapshot(home))
        upgrade, _ = build_upgrade(roots, templates, specs, assume_yes=True)

        with pytest.raises(SELifecycleConfigRefused) as raised:
            asyncio.run(upgrade.upgrade())

        assert raised.value.exit_code == ExitCode.USAGE
        assert "harness.yaml" in raised.value.cause
        assert (snapshot(project), snapshot(home)) == before

    def test_an_unreadable_manifest_is_refused_with_the_doctor_as_the_action_and_nothing_is_written(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        manifest = ManifestFile().location(project)
        manifest.parent.mkdir(parents=True)
        manifest.write_text("{not json", encoding="utf-8")
        before = snapshot(project)
        upgrade, _ = build_upgrade(roots, templates, specs, assume_yes=True)

        with pytest.raises(SELifecycleManifestUnreadable) as raised:
            asyncio.run(upgrade.upgrade())

        assert "hscaffold doctor" in raised.value.action
        assert snapshot(project) == before

    def test_a_template_with_an_unknown_variable_raises_and_writes_nothing(
        self, roots: ScopeRoots, project: Path, home: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        write_templates(templates, agent="Planner of {{project.unknown}}.\n")
        before = (snapshot(project), snapshot(home))
        upgrade, _ = build_upgrade(roots, templates, specs, assume_yes=True)

        with pytest.raises(SETemplateVariableMissing):
            asyncio.run(upgrade.upgrade())

        assert (snapshot(project), snapshot(home)) == before
