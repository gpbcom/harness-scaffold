from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.model.module.ticket.plan.catalog.catalog import PlanQuestionCatalog
from hscaffold.module.ticket.plan.question.detection.detection import PlanQuestionDetection


def a_detection(root: Path) -> PlanQuestionDetection:
    catalog = PlanQuestionCatalog(
        compose=["/compose.yaml"],
        data_model=["*/data-model.md"],
        image=["*/dockerfile"],
        requirements=["BR", "NFR", "REQ", "UC"],
        storage=["*/migrations/*"],
    )
    return PlanQuestionDetection(root, catalog=catalog)


class TestLeftOutWords:
    @pytest.mark.parametrize(
        "section",
        ["## Out of scope", "## 🚫 Out of scope", "## Assumptions", "## 🧐 Assumptions"],
    )
    def test_a_section_is_left_out_whether_it_carries_an_icon_or_not(self, tmp_path: Path, section: str) -> None:
        text = f"# T1.01 Shop\n\n## Specifications\n\n- UC-F1-01\n\n{section}\n\n- BR-F9-09 is not built.\n"

        assert a_detection(tmp_path).requirements(text) == ["UC-F1-01"]

    def test_a_section_with_an_icon_that_is_not_left_out_is_read(self, tmp_path: Path) -> None:
        text = "# T1.01 Shop\n\n## ☑️ Acceptance criteria\n\n- NFR-PERF-1 holds.\n"

        assert a_detection(tmp_path).requirements(text) == ["NFR-PERF-1"]
