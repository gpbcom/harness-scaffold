from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest
import yaml
from typer.testing import CliRunner, Result

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.terminal.error.report import ErrorReport
from hscaffold.model.module.qa.persona.inventory.inventory import PersonaInventory
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.module.qa.persona.bundle.bundle import SpecBundle
from hscaffold.module.qa.persona.store.store import PersonaStore

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}


class TestQaPersonasCommand:
    def _project(self, tmp_path: Path, qa: bool = True) -> Path:
        project = tmp_path / "project"
        project.mkdir()
        data = {
            "project": {"name": "demo-project", "description": "A project for the qa personas command tests"},
            "languages": ["python"],
            "git": {"host": "github", "main-branch": "main", "development-branch": "develop"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "modules": {"tickets": True, "specs": True, "board": True, "rules": True, "qa": qa},
        }
        (project / "harness.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
        page = project / "docs" / "specs" / "02-functional" / "f01-orders" / "use-cases"
        page.mkdir(parents=True)
        (page / "uc-f1-01-place-an-order.md").write_text(
            "# UC-F1-01 Place an order\r\n\r\nA customer orders.\r\n", encoding="utf-8"
        )
        return project

    def _persona(self, persona_id: str, name: str) -> QaPersona:
        return QaPersona.model_validate(
            {
                "id": persona_id,
                "spec-name": name,
                "spec-refs": ["UC-F1-01"],
                "kind": "direct",
                "surfaces": ["gui"],
                "skill": "intermediate",
                "priority": "pilot",
                "status": "approved",
            }
        )

    def _drawn(self, project: Path) -> Path:
        personas = [self._persona("buyer", "Buyer"), self._persona("clerk", "Order clerk")]
        checksum = SpecBundle(project / "docs" / "specs").checksum()
        folder = project / "qa" / "personas"
        PersonaStore(folder).write(personas, PersonaInventory(checksum=checksum, personas=["buyer", "clerk"]))
        return folder

    def _snapshot(self, folder: Path) -> Dict[str, bytes]:
        return {
            str(path.relative_to(folder)): path.read_bytes() for path in sorted(folder.rglob("*")) if path.is_file()
        }

    def _run(self, project: Path, monkeypatch: pytest.MonkeyPatch, arguments: Optional[List[str]] = None) -> Result:
        monkeypatch.chdir(project)
        return CliRunner().invoke(
            HscaffoldCommand().application(),
            ["qa", "personas", *(arguments or [])],
            prog_name="hscaffold",
            env=ENVIRONMENT,
        )

    def _guarded(
        self, project: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> Tuple[int, str]:
        for key, value in ENVIRONMENT.items():
            monkeypatch.setenv(key, value)
        monkeypatch.chdir(project)
        app = HscaffoldCommand().application()

        def application(prog_name: str) -> None:
            app(["qa", "personas"], prog_name=prog_name)

        try:
            code = int(ErrorReport().guard(application, "hscaffold"))
        except SystemExit as error:
            code = int(error.code) if isinstance(error.code, int) else 0
        captured = capsys.readouterr()
        return code, captured.out + captured.err

    def test_personas_help_lists_the_dry_run_option(self) -> None:
        result = CliRunner().invoke(
            HscaffoldCommand().application(), ["qa", "personas", "--help"], prog_name="hscaffold", env=ENVIRONMENT
        )
        assert result.exit_code == 0
        assert "--dry-run" in result.output

    def test_a_project_with_the_qa_module_off_is_refused_and_writes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, qa=False)
        code, output = self._guarded(project, monkeypatch, capsys)
        assert code == 1
        assert "qa: true" in output
        assert not (project / "qa" / "personas").exists()

    def test_unchanged_specifications_print_the_table_and_leave_every_file_byte_identical(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path)
        self._drawn(project)
        before = self._snapshot(project)
        result = self._run(project, monkeypatch)
        assert result.exit_code == 0
        assert "buyer" in result.output
        assert "Order clerk" in result.output
        assert self._snapshot(project) == before

    def test_a_dry_run_prints_the_inventory_and_writes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path)
        self._drawn(project)
        before = self._snapshot(project)
        result = self._run(project, monkeypatch, ["--dry-run"])
        assert result.exit_code == 0
        assert "buyer" in result.output
        assert "clerk" in result.output
        assert self._snapshot(project) == before
