from __future__ import annotations

from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from hscaffold.extension.adapter.pm.none.none import NoToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.qa.report.run.factory.factory import QaReportRunFactory
from hscaffold.module.qa.report.run.run import QaReportRun
from tests.module.qa.bug.stand_in_tool import StandInTool


class TestQaReportRunFactory:
    def _config(self, tool: str = "none") -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": tool},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        return HarnessConfig.model_validate(data)

    def test_create_returns_a_run_holding_the_inputs(self, tmp_path: Path) -> None:
        findings: List[Dict[str, JsonValue]] = []
        factory = QaReportRunFactory(
            self._config(),
            tmp_path,
            tmp_path / "ledger",
            findings,
            dry_run=True,
            new_items_max=5,
            known_ids=["UC-A1-04"],
        )

        run = factory.create()

        assert isinstance(run, QaReportRun)
        assert run.folder == tmp_path
        assert run.ledger_folder == tmp_path / "ledger"
        assert run.findings == findings
        assert run.dry_run is True
        assert run.new_items_max == 5
        assert run.known_ids == ["UC-A1-04"]
        assert run.summary is None

    def test_a_given_adapter_is_kept(self, tmp_path: Path) -> None:
        tool = StandInTool()
        factory = QaReportRunFactory(self._config(), tmp_path, tmp_path / "ledger", [], adapter=tool)

        assert factory.create().adapter is tool

    def test_a_given_no_tool_adapter_is_kept(self, tmp_path: Path) -> None:
        tool = NoToolAdapter()
        factory = QaReportRunFactory(self._config(), tmp_path, tmp_path / "ledger", [], adapter=tool)

        assert factory.create().adapter is tool

    def test_with_the_none_tool_configured_the_run_has_no_adapter(self, tmp_path: Path) -> None:
        factory = QaReportRunFactory(self._config("none"), tmp_path, tmp_path / "ledger", [])

        assert factory.create().adapter is None

    def test_a_dry_run_never_looks_an_adapter_up(self, tmp_path: Path) -> None:
        factory = QaReportRunFactory(self._config("github-projects"), tmp_path, tmp_path / "ledger", [], dry_run=True)

        assert factory.create().adapter is None
