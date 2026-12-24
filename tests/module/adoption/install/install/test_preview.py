from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
from pathlib import Path

from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.adapter.ai.claude.rule.layout import ClaudeCodeRuleLayout
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.module.adoption.step.option.option import AdoptOptions
from hscaffold.model.module.lifecycle.change.enums import ChangeKind
from hscaffold.module.adoption.install.backup.backup import InstallBackup
from hscaffold.module.adoption.install.config.config import AdoptedConfig
from hscaffold.module.adoption.install.install import AdoptionInstall
from tests.module.adoption.install.install.helpers import (
    BACKUPS,
    CLAUDE_MD,
    MOMENT,
    RUN_ID,
    TYPED,
    a_state,
    an_install,
    folder_hash,
)


class TestInstallPreview:
    def _managed(self, path: str) -> ManagedFile:
        return ManagedFile(path=path, tool="claude-code", kind=ManagedFileKind("rule"), template=f"rule/{path}.j2")

    def test_the_run_id_is_the_moment_in_utc(self, project: Path, home: Path) -> None:
        install, _ = an_install(a_state(project), home)
        local = datetime(2026, 12, 3, 12, 15, 2, tzinfo=timezone(timedelta(hours=2)))
        assert install.run_id(local) == RUN_ID
        assert install.run_id(MOMENT) == RUN_ID

    def test_a_new_file_is_added_an_other_one_changed_with_its_backup_and_an_equal_one_unchanged(
        self, project: Path, home: Path
    ) -> None:
        (project / "same.md").write_bytes(b"same\n")
        install, _ = an_install(a_state(project), home)
        files = [
            (self._managed("new.md"), b"new\n"),
            (self._managed("CLAUDE.md"), b"replacement\n"),
            (self._managed("same.md"), b"same\n"),
        ]
        backup = InstallBackup(project, RUN_ID)
        before = folder_hash(project)
        preview = install.preview(files, "project:\n  name: demo\n", backup)
        changes = {change.path: change for change in preview.changes}
        assert changes["new.md"].kind is ChangeKind.ADDED
        assert changes["new.md"].reason == AdoptionInstall.NEW_REASON
        assert changes["CLAUDE.md"].kind is ChangeKind.CHANGED
        assert changes["CLAUDE.md"].reason == AdoptionInstall.REPLACED_REASON.format(backup=f"{BACKUPS}/CLAUDE.md")
        assert changes["same.md"].kind is ChangeKind.UNCHANGED
        assert changes["harness.yaml"].kind is ChangeKind.ADDED
        assert folder_hash(project) == before

    def test_an_existing_harness_file_with_other_text_is_changed(self, project: Path, home: Path) -> None:
        (project / "harness.yaml").write_text("old\n", encoding="utf-8")
        install, _ = an_install(a_state(project), home)
        preview = install.preview([], "new\n", InstallBackup(project, RUN_ID))
        changes = {change.path: change for change in preview.changes}
        assert changes["harness.yaml"].kind is ChangeKind.CHANGED
        assert f"{BACKUPS}/harness.yaml" in str(changes["harness.yaml"].reason)

    def test_the_rendered_files_hold_the_adopted_rules_and_nothing_is_written(self, project: Path, home: Path) -> None:
        state = a_state(project)
        install, _ = an_install(state, home)
        config = AdoptedConfig(Registry()).build(state)
        before = folder_hash(project)
        files = install.render(config)
        paths = [managed.path for managed, _ in files]
        assert paths == sorted(paths)
        assert len(paths) == len(set(paths))
        contents = {managed.path: content for managed, content in files}
        for path in (ClaudeCodeRuleLayout.PATH, ".harness/rules/index.md"):
            assert TYPED.encode("utf-8") in contents[path]
        assert TYPED.encode("utf-8") in contents[".harness/rules/pages/AR-1.md"]
        assert folder_hash(project) == before

    def test_a_dry_run_prints_the_new_files_and_the_replaced_ones_and_writes_nothing(
        self, project: Path, home: Path
    ) -> None:
        install, probe = an_install(a_state(project), home, options=AdoptOptions(dry_run=True))
        before = folder_hash(project)
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        assert folder_hash(project) == before
        assert install.report is None
        text = probe.output.getvalue()
        assert "harness.yaml" in text
        assert ".claude/agents/planner.md" in text
        assert f"{BACKUPS}/CLAUDE.md" in text
        assert (project / "CLAUDE.md").read_bytes() == CLAUDE_MD
