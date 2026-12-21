from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.lifecycle.exception import SELifecycleConfigRefused
from hscaffold.module.lifecycle.upgrade.preview.preview import UpgradePreview
from hscaffold.module.spec.exception import (
    SESpecFolderForeignFile,
    SESpecFolderInvalid,
    SESpecModuleOff,
    SESpecTemplateSectionRemoved,
)
from hscaffold.module.spec.folder.folder import SpecFolder
from tests.module.lifecycle.tty import TtyProbe


class TestFolderInit:
    ENGINE_VERSION = "1.0.0"
    CONFIG_TEXT = (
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
    SPECS_OFF_TEXT = CONFIG_TEXT + "modules:\n  specs: false\n"
    SECTION_COUNT = 6
    TEMPLATE_COUNT = 10
    USE_CASE = "docs/specs/_templates/use-case.md"
    OVERRIDE = ".hscaffold/overrides/docs/specs/_templates/use-case.md"
    MANIFEST = ".hscaffold/manifest.json"

    ############################
    # Internal Helpers Methods #
    ############################

    def _project(self, tmp_path: Path, name: str = "project", config: Optional[str] = None) -> Path:
        folder = tmp_path / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "harness.yaml").write_text(self.CONFIG_TEXT if config is None else config, encoding="utf-8")
        return folder

    def _build(
        self,
        project: Path,
        home: Path,
        answers: str = "",
        interactive: bool = True,
        folder: Optional[str] = None,
        assume_yes: bool = False,
    ) -> Tuple[SpecFolder, TtyProbe]:
        probe = TtyProbe(answers=answers, interactive=interactive)
        flow = SpecFolder(
            ScopeRoots(project=project, home=home),
            self.ENGINE_VERSION,
            folder=folder,
            assume_yes=assume_yes,
            console=TerminalConsole(probe=probe),
        )
        return flow, probe

    def _run(self, project: Path, assume_yes: bool = True, folder: Optional[str] = None) -> Tuple[ExitCode, str]:
        flow, probe = self._build(project, project.parent / "home", assume_yes=assume_yes, folder=folder)
        code = flow.init()
        return code, probe.output.getvalue()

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

    def _written(self, project: Path) -> List[str]:
        return sorted(
            path.relative_to(project).as_posix()
            for path in project.rglob("*")
            if path.is_file() and path.name != "harness.yaml"
        )

    def _use_case_text(self, tmp_path: Path) -> str:
        scratch = self._project(tmp_path, "scratch")
        self._run(scratch)
        return (scratch / self.USE_CASE).read_text(encoding="utf-8")

    ############################
    # Publicly Exposed Methods #
    ############################

    def test_yes_on_an_empty_project_writes_the_folder_and_records_each_file(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)

        code, _ = self._run(project)

        specs = project / "docs" / "specs"
        sections = [path for path in specs.glob("*/README.md") if path.parent.name != "_templates"]
        templates = [path for path in (specs / "_templates").glob("*.md") if path.name != "README.md"]
        assert code == ExitCode.SUCCESS
        assert (specs / "README.md").is_file()
        assert (specs / "_templates" / "README.md").is_file()
        assert len(sections) == self.SECTION_COUNT
        assert len(templates) == self.TEMPLATE_COUNT
        assert (project / self.USE_CASE).is_file()
        manifest = ManifestFile().read(project)
        assert manifest is not None
        recorded = {entry.path: entry.hash for entry in manifest.files}
        expected = [path.relative_to(project).as_posix() for path in specs.rglob("*") if path.is_file()]
        assert sorted(recorded) == sorted(expected)
        assert all(value.startswith("sha256:") for value in recorded.values())

    def test_a_second_run_changes_no_file_and_says_it_is_up_to_date(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._run(project)
        before = self._snapshot(project)

        code, output = self._run(project)

        assert code == ExitCode.SUCCESS
        assert self._snapshot(project) == before
        assert UpgradePreview.UP_TO_DATE in output

    def test_an_override_replaces_the_template_and_the_preview_marks_it(self, tmp_path: Path) -> None:
        override_text = self._use_case_text(tmp_path) + "\nOur own footer.\n"
        project = self._project(tmp_path)
        (project / self.OVERRIDE).parent.mkdir(parents=True)
        (project / self.OVERRIDE).write_text(override_text, encoding="utf-8")

        code, output = self._run(project)

        assert code == ExitCode.SUCCESS
        assert (project / self.USE_CASE).read_text(encoding="utf-8") == override_text
        manifest = ManifestFile().read(project)
        assert manifest is not None
        entry = next(entry for entry in manifest.files if entry.path == self.USE_CASE)
        assert entry.override is not None
        assert "use-case.md" in entry.override
        marked = [line for line in output.splitlines() if self.USE_CASE in line and "override" in line]
        assert marked

    @pytest.mark.parametrize("heading", ["## Flowchart", "## Sequence diagram"])
    def test_an_override_that_drops_a_diagram_section_is_refused(self, tmp_path: Path, heading: str) -> None:
        text = self._use_case_text(tmp_path)
        lines = [line for line in text.splitlines(keepends=True) if DocumentHeading().words(line.strip()) != heading]
        project = self._project(tmp_path)
        (project / self.OVERRIDE).parent.mkdir(parents=True)
        (project / self.OVERRIDE).write_text("".join(lines), encoding="utf-8")
        before = self._snapshot(project)
        flow, _ = self._build(project, tmp_path / "home", assume_yes=True)

        with pytest.raises(SESpecTemplateSectionRemoved) as raised:
            flow.init()

        assert heading in raised.value.cause
        assert self._snapshot(project) == before

    def test_a_project_with_the_specs_module_off_is_refused_and_nothing_is_written(self, tmp_path: Path) -> None:
        project = self._project(tmp_path, config=self.SPECS_OFF_TEXT)
        before = self._snapshot(project)
        flow, _ = self._build(project, tmp_path / "home", assume_yes=True)

        with pytest.raises(SESpecModuleOff) as raised:
            flow.init()

        assert "modules.specs" in raised.value.cause
        assert self._snapshot(project) == before

    def test_a_foreign_file_in_the_folder_stops_the_run_before_writing(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        (project / "docs" / "specs").mkdir(parents=True)
        (project / "docs" / "specs" / "notes.txt").write_text("loose notes\n", encoding="utf-8")
        before = self._snapshot(project)
        flow, _ = self._build(project, tmp_path / "home", assume_yes=True)

        with pytest.raises(SESpecFolderForeignFile) as raised:
            flow.init()

        assert "docs/specs/notes.txt" in raised.value.cause
        assert self._snapshot(project) == before

    def test_a_template_edited_by_hand_is_shown_as_drift_and_kept_with_yes(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._run(project)
        (project / self.USE_CASE).write_text("edited by hand\n", encoding="utf-8")

        code, output = self._run(project)

        assert code == ExitCode.FAILURE
        assert (project / self.USE_CASE).read_text(encoding="utf-8") == "edited by hand\n"
        assert [line for line in output.splitlines() if self.USE_CASE in line and "drifted" in line]

    def test_a_drifted_template_is_replaced_and_backed_up_when_the_person_agrees(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._run(project)
        original = (project / self.USE_CASE).read_bytes()
        (project / self.USE_CASE).write_bytes(b"edited by hand\n")
        flow, probe = self._build(project, tmp_path / "home", answers="y\ny\n")

        code = flow.init()

        output = probe.output.getvalue()
        backups = [path for path in (project / ".hscaffold" / "backups").rglob("use-case.md")]
        assert code == ExitCode.SUCCESS
        assert SpecFolder.REPLACE_QUESTION.format(path=self.USE_CASE) in output
        assert (project / self.USE_CASE).read_bytes() == original
        assert [path.read_bytes() for path in backups] == [b"edited by hand\n"]

    def test_yes_asks_no_question_and_exits_0(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        flow, probe = self._build(project, tmp_path / "home", answers="n\n", assume_yes=True)

        code = flow.init()

        assert code == ExitCode.SUCCESS
        assert SpecFolder.WRITE_QUESTION not in probe.output.getvalue()
        assert (project / "docs" / "specs" / "README.md").is_file()

    def test_without_a_terminal_and_without_yes_the_folder_is_written_with_no_question(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        flow, probe = self._build(project, tmp_path / "home", interactive=False)

        code = flow.init()

        assert code == ExitCode.SUCCESS
        assert SpecFolder.WRITE_QUESTION not in probe.output.getvalue()
        assert (project / "docs" / "specs" / "README.md").is_file()

    @pytest.mark.parametrize("config", [None, "project: 3\n"], ids=["missing", "invalid"])
    def test_a_missing_or_invalid_harness_yaml_is_refused_with_exit_code_2(
        self, tmp_path: Path, config: Optional[str]
    ) -> None:
        project = tmp_path / "project"
        project.mkdir()
        if config is not None:
            (project / "harness.yaml").write_text(config, encoding="utf-8")
        before = self._snapshot(project)
        flow, _ = self._build(project, tmp_path / "home", assume_yes=True)

        with pytest.raises(SELifecycleConfigRefused) as raised:
            flow.init()

        assert SELifecycleConfigRefused.EXIT_CODE == ExitCode.USAGE
        assert "harness.yaml" in raised.value.cause
        assert raised.value.action
        assert self._snapshot(project) == before

    @pytest.mark.parametrize(("given", "used"), [("specs", "specs"), ("specs/", "specs"), ("my\\specs", "my/specs")])
    def test_a_folder_option_writes_there(self, tmp_path: Path, given: str, used: str) -> None:
        project = self._project(tmp_path)

        code, _ = self._run(project, folder=given)

        assert code == ExitCode.SUCCESS
        assert (project / used / "README.md").is_file()
        assert not (project / "docs").exists()
        assert all(path.startswith(f"{used}/") for path in self._manifest_paths(project))

    @pytest.mark.parametrize("given", ["../out", "a/../b", "./x", "", "C:/specs", "ABSOLUTE"])
    def test_a_folder_outside_the_project_is_refused(self, tmp_path: Path, given: str) -> None:
        project = self._project(tmp_path)
        folder = str(tmp_path / "out") if given == "ABSOLUTE" else given
        flow, _ = self._build(project, tmp_path / "home", folder=folder, assume_yes=True)
        before = self._snapshot(tmp_path)

        with pytest.raises(SESpecFolderInvalid):
            flow.init()

        assert self._snapshot(tmp_path) == before

    def test_answering_no_to_the_write_question_writes_nothing_and_exits_0(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        before = self._snapshot(project)
        flow, probe = self._build(project, tmp_path / "home", answers="n\n")

        code = flow.init()

        assert code == ExitCode.SUCCESS
        assert SpecFolder.WRITE_QUESTION in probe.output.getvalue()
        assert SpecFolder.DECLINED in probe.output.getvalue()
        assert self._snapshot(project) == before

    def test_the_manifest_entries_of_other_files_are_kept_and_never_shown_as_removed(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        other = ManagedFile.model_validate(
            {"path": "CLAUDE.md", "tool": "claude-code", "kind": ManagedFileKind.INSTRUCTIONS, "template": "x.md"}
        )
        Generation(project, AiToolScope.PROJECT, self.ENGINE_VERSION).generate([(other, b"# Rules\n")])

        code, output = self._run(project)

        assert code == ExitCode.SUCCESS
        assert "CLAUDE.md" in self._manifest_paths(project)
        assert not [line for line in output.splitlines() if "removed" in line]
        assert (project / "CLAUDE.md").read_bytes() == b"# Rules\n"
