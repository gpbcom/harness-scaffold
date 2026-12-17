from __future__ import annotations

from pathlib import Path

from hscaffold.command.lifecycle.uninstall import UninstallCommand
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from tests.module.lifecycle.command.helpers import MANAGED_PATHS, install, run_script, snapshot


class TestUninstallCommand:
    def installed(self, project: Path) -> None:
        install(project, AiToolScope.PROJECT, {path: b"managed\n" for path in MANAGED_PATHS})

    def test_the_command_is_named_uninstall(self) -> None:
        assert UninstallCommand.NAME == "uninstall"

    def test_the_manifest_files_are_removed_and_a_file_outside_the_manifest_is_kept(
        self, project: Path, home: Path
    ) -> None:
        self.installed(project)
        mine = project / ".claude" / "settings.local.json"
        mine.write_bytes(b"{}\n")
        code, _, _ = run_script(["uninstall", "--scope", "project", "--yes"], project, home)
        assert code == 0
        for path in MANAGED_PATHS:
            assert not (project / path).exists()
        assert not (project / ".hscaffold" / "manifest.json").exists()
        assert mine.read_bytes() == b"{}\n"

    def test_a_successful_run_writes_no_error_line_to_stderr(self, project: Path, home: Path) -> None:
        self.installed(project)
        code, _, stderr = run_script(["uninstall", "--scope", "project", "--yes"], project, home)
        assert code == 0
        assert "ERROR" not in stderr

    def test_without_a_scope_it_exits_2_and_removes_nothing(self, project: Path, home: Path) -> None:
        self.installed(project)
        before = snapshot(project)
        code, _, _ = run_script(["uninstall", "--yes"], project, home)
        assert code == 2
        assert snapshot(project) == before

    def test_a_manifest_entry_escaping_through_a_symbolic_link_removes_nothing(
        self, project: Path, home: Path, tmp_path: Path
    ) -> None:
        install(project, AiToolScope.PROJECT, {"linked/evil.md": b"evil\n"})
        outside = tmp_path / "outside"
        outside.mkdir()
        (outside / "evil.md").write_bytes(b"evil\n")
        (project / "linked" / "evil.md").unlink()
        (project / "linked").rmdir()
        (project / "linked").symlink_to(outside, target_is_directory=True)
        code, _, _ = run_script(["uninstall", "--scope", "project", "--yes"], project, home)
        assert code != 0
        assert (outside / "evil.md").read_bytes() == b"evil\n"
        assert (project / ".hscaffold" / "manifest.json").is_file()

    def test_a_second_uninstall_changes_nothing(self, project: Path, home: Path) -> None:
        self.installed(project)
        run_script(["uninstall", "--scope", "project", "--yes"], project, home)
        before = snapshot(project)
        code, _, _ = run_script(["uninstall", "--scope", "project", "--yes"], project, home)
        assert code == 0
        assert snapshot(project) == before

    def test_a_dry_run_removes_nothing(self, project: Path, home: Path) -> None:
        self.installed(project)
        before = snapshot(project)
        code, _, _ = run_script(["uninstall", "--scope", "project", "--dry-run"], project, home)
        assert code == 0
        assert snapshot(project) == before
