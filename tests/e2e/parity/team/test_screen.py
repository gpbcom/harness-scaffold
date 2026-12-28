from __future__ import annotations

from pathlib import Path
from typing import List

import pytest
from pydantic import JsonValue

import hscaffold
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphError, SEGraphTestsMissing
from hscaffold.engine.orchestrator.run.graph.graph import TaskGraph
from hscaffold.model.core.config.git.pipeline.config import PipelineConfig
from hscaffold.model.core.config.git.pipeline.exception import (
    SEInvalidPipelineConfigException,
    SEPipelineConfigNoPlaywright,
)
from hscaffold.model.engine.orchestrator.run.graph.enums import AgentRole
from hscaffold.model.module.spec.freshness.enums import FreshnessReportFormat
from hscaffold.module.ticket.opening.check.check import TicketCheck
from tests.module.spec.freshness.freshness.helpers import FreshnessProject
from tests.module.ticket.run.helpers import a_task

AGENT_ROLES = {"frontend-implementer": AgentRole.CODE, "test-writer": AgentRole.TESTS}


def a_ticket(where: str, delivers: str = "A screen of the board.") -> str:
    return "\n\n".join(
        [
            "# T1.01: The board",
            f"## Roadmap\n\n- Where: {where}",
            f"## What it delivers\n\n{delivers}",
            "## Specifications\n\nNone.",
            "## Acceptance criteria\n\n- The board shows.",
            "## Out of scope\n\nNothing.",
        ]
    )


def problems_of(tmp_path: Path, text: str) -> List[str]:
    folder = tmp_path / "docs" / "tickets" / "T1.01"
    folder.mkdir(parents=True, exist_ok=True)
    return TicketCheck(tmp_path / "docs" / "specs").problems(text, folder, specs=False)


class TestScreenParity:
    def test_a_screen_state_with_no_mock_up_is_refused(self, tmp_path: Path) -> None:
        """Proves the parity row of ``TKT-21``."""
        project = FreshnessProject(tmp_path)
        project.path(project.FIRST, "error", "desktop").unlink()

        code = project.check(FreshnessReportFormat.JSON)

        assert code == ExitCode.FAILURE
        assert any(item["check"] == "mock-up" and item["state"] == "error" for item in project.findings())

    def test_a_screen_link_that_does_not_resolve_is_a_problem(self, tmp_path: Path) -> None:
        """Proves the parity row of ``TKT-21``."""
        link = "[S-F6-01](../../specs/screens/s-f6-01-board.md)"

        problems = problems_of(tmp_path, a_ticket("frontend/app", delivers=link))

        assert any("s-f6-01-board.md" in problem for problem in problems)

    @pytest.mark.xfail(strict=True, reason="The engine lacks the screens a front-end ticket must list.")
    def test_a_front_end_ticket_with_no_screen_and_no_reason_is_a_problem(self, tmp_path: Path) -> None:
        """Proves the parity row of ``TKT-21``."""
        problems = problems_of(tmp_path, a_ticket("frontend/app"))

        assert any("screen" in problem.lower() for problem in problems)

    def test_the_front_end_code_waits_for_its_tests(self) -> None:
        """Proves the parity row of ``TKT-21``."""
        task = a_task("K01", agent="frontend-implementer", files=["frontend/app/src/Board.vue"])

        with pytest.raises(SEGraphTestsMissing):
            TaskGraph([task], AGENT_ROLES).validate()

    @pytest.mark.xfail(strict=True, reason="The engine lacks a required Playwright test task for a front-end ticket.")
    def test_a_front_end_plan_with_no_playwright_test_task_is_refused(self) -> None:
        """Proves the parity row of ``TKT-21``."""
        tasks = [
            a_task("K01", agent="test-writer", files=["frontend/app/tests/board.spec.ts"]),
            a_task("K02", agent="frontend-implementer", depends_on=["K01"], files=["frontend/app/src/Board.vue"]),
        ]

        with pytest.raises(SEGraphError):
            TaskGraph(tasks, AGENT_ROLES).validate()

    def test_a_front_end_without_a_playwright_command_is_refused(self) -> None:
        """Proves the parity row of ``TKT-21``."""
        with pytest.raises(SEPipelineConfigNoPlaywright):
            PipelineConfig.model_validate({"front-ends": ["frontend/app"]})

    @pytest.mark.xfail(strict=True, reason="The engine lacks a base URL the pipeline gives to Playwright.")
    def test_the_playwright_configuration_takes_its_base_url_from_the_environment(self) -> None:
        """Proves the parity row of ``TKT-21``."""
        templates = Path(hscaffold.__file__).parent / "conf" / "templates" / "pack" / "typescript" / "common"

        text = (templates / "playwright.config.ts.tpl").read_text(encoding="utf-8")

        assert "baseURL: process.env." in text

    @pytest.mark.xfail(strict=True, reason="The engine lacks a check that each image has its own name.")
    def test_two_images_with_one_name_are_refused(self) -> None:
        """Proves the parity row of ``TKT-21``."""
        images: List[JsonValue] = [
            {"name": "registry.example.com/acme/app", "file": "frontend/app/Dockerfile"},
            {"name": "registry.example.com/acme/app", "file": "backend/api/Dockerfile"},
        ]

        with pytest.raises(SEInvalidPipelineConfigException):
            PipelineConfig.model_validate({"images": images})
