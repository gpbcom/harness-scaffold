from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.spec.exception import SESpecTemplateSectionRemoved
from hscaffold.module.spec.folder.folder import SpecFolder
from tests.module.lifecycle.tty import TtyProbe


class TestScreenFolder:
    ENGINE_VERSION: ClassVar[str] = "1.0.0"
    BASE: ClassVar[str] = (
        "project:\n"
        "  name: demo\n"
        "languages:\n"
        "- python\n"
        "git:\n"
        "  host: github\n"
        "project-management:\n"
        "  tool: none\n"
        "ai-tools:\n"
        "- id: claude-code\n"
        "  scope: project\n"
    )
    WEB: ClassVar[str] = BASE + (
        "gui:\n  interfaces:\n  - name: backoffice\n    kind: web\n    devices: [desktop, mobile]\n"
    )
    EMPTY: ClassVar[str] = BASE + "gui:\n  interfaces: []\n"
    SCREEN: ClassVar[str] = "docs/specs/_templates/gui-screen.md"
    LIST: ClassVar[str] = "docs/specs/_templates/gui-list.md"
    OVERRIDE: ClassVar[str] = ".hscaffold/overrides/docs/specs/_templates/gui-screen.md"
    OFF: ClassVar[str] = "Graphical interfaces: off, none is declared in harness.yaml."
    TODAY_COUNT: ClassVar[int] = 18

    ############################
    # Internal Helpers Methods #
    ############################

    def _project(self, tmp_path: Path, config: str, name: str = "project") -> Path:
        folder = tmp_path / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "harness.yaml").write_text(config, encoding="utf-8")
        return folder

    def _run(self, project: Path) -> Tuple[ExitCode, str]:
        probe = TtyProbe(answers="", interactive=True)
        flow = SpecFolder(
            ScopeRoots(project=project, home=project.parent / "home"),
            self.ENGINE_VERSION,
            assume_yes=True,
            console=TerminalConsole(probe=probe),
        )
        return flow.init(), probe.output.getvalue()

    def _snapshot(self, root: Path) -> Dict[str, Tuple[Optional[bytes], int]]:
        result: Dict[str, Tuple[Optional[bytes], int]] = {}
        for path in sorted(root.rglob("*")):
            key = path.relative_to(root).as_posix()
            result[key] = (path.read_bytes(), path.stat().st_mtime_ns) if path.is_file() else (None, 0)
        return result

    def _manifest_paths(self, project: Path) -> List[str]:
        manifest = ManifestFile().read(project)
        assert manifest is not None
        return [entry.path for entry in manifest.files]

    def _specs_files(self, project: Path) -> List[str]:
        return sorted(
            path.relative_to(project).as_posix() for path in (project / "docs" / "specs").rglob("*") if path.is_file()
        )

    def _shipped_screen(self, tmp_path: Path) -> str:
        scratch = self._project(tmp_path, self.WEB, "scratch")
        self._run(scratch)
        return (scratch / self.SCREEN).read_text(encoding="utf-8")

    def _override(self, project: Path, text: str) -> None:
        (project / self.OVERRIDE).parent.mkdir(parents=True, exist_ok=True)
        (project / self.OVERRIDE).write_text(text, encoding="utf-8")

    ############################
    # Publicly Exposed Methods #
    ############################

    def test_an_interface_writes_both_templates_and_records_them_in_the_manifest(self, tmp_path: Path) -> None:
        project = self._project(tmp_path, self.WEB)

        code, output = self._run(project)

        assert code == ExitCode.SUCCESS
        assert (project / self.SCREEN).is_file()
        assert (project / self.LIST).is_file()
        recorded = self._manifest_paths(project)
        assert self.SCREEN in recorded
        assert self.LIST in recorded
        assert sorted(recorded) == self._specs_files(project)
        assert "Graphical interfaces: backoffice (web)." in output

    @pytest.mark.parametrize("config", [BASE, EMPTY])
    def test_without_an_interface_neither_template_is_written_and_the_output_says_it_is_off(
        self, tmp_path: Path, config: str
    ) -> None:
        project = self._project(tmp_path, config)

        code, output = self._run(project)

        assert code == ExitCode.SUCCESS
        assert not (project / self.SCREEN).exists()
        assert not (project / self.LIST).exists()
        assert len(self._specs_files(project)) == self.TODAY_COUNT
        assert self.OFF in output

    def test_an_override_that_keeps_the_states_section_is_written_and_kept(self, tmp_path: Path) -> None:
        text = self._shipped_screen(tmp_path) + "\nOur own footer.\n"
        project = self._project(tmp_path, self.WEB)
        self._override(project, text)

        code, _ = self._run(project)
        second, _ = self._run(project)

        assert code == ExitCode.SUCCESS
        assert second == ExitCode.SUCCESS
        assert (project / self.SCREEN).read_text(encoding="utf-8") == text

    def test_an_override_that_drops_the_states_section_is_refused_and_nothing_is_written(self, tmp_path: Path) -> None:
        lines = [
            line
            for line in self._shipped_screen(tmp_path).splitlines(keepends=True)
            if DocumentHeading().words(line.strip()) != "## States"
        ]
        project = self._project(tmp_path, self.WEB)
        self._override(project, "".join(lines))
        before = self._snapshot(project)

        with pytest.raises(SESpecTemplateSectionRemoved) as raised:
            self._run(project)

        assert "## States" in raised.value.cause
        assert self._snapshot(project) == before

    def test_a_second_run_changes_no_file(self, tmp_path: Path) -> None:
        project = self._project(tmp_path, self.WEB)
        self._run(project)
        before = self._snapshot(project)

        code, _ = self._run(project)

        assert code == ExitCode.SUCCESS
        assert self._snapshot(project) == before

    def test_removing_the_interface_then_running_again_deletes_no_template_file(self, tmp_path: Path) -> None:
        project = self._project(tmp_path, self.WEB)
        self._run(project)
        (project / "harness.yaml").write_text(self.BASE, encoding="utf-8")

        code, _ = self._run(project)

        assert code == ExitCode.SUCCESS
        assert (project / self.SCREEN).is_file()
        assert (project / self.LIST).is_file()
