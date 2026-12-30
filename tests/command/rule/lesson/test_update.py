from __future__ import annotations

from pathlib import Path
from typing import Callable

from typer.testing import Result

LESSONS = Path("docs") / "tickets" / "LESSONS.md"
ADD = ["rule", "lesson", "add", "Title", "--seen", "s", "--what", "w", "--cause", "c"]
CLOSE = ["rule", "lesson", "update", "L-01", "--status", "closed", "--fix", "f", "--rule", "RULE-1"]


class TestUpdate:
    def test_a_lesson_with_its_proof_is_closed(self, project: Path, invoke: Callable[..., Result]) -> None:
        assert invoke(*ADD).exit_code == 0

        result = invoke(*CLOSE, "--test", "tests/test_gap.py")

        assert result.exit_code == 0, result.output
        assert "Closed" in (project / LESSONS).read_text(encoding="utf-8").split("### ")[1]

    def test_closing_with_a_missing_test_fails_and_leaves_the_page_unchanged(
        self, project: Path, invoke: Callable[..., Result]
    ) -> None:
        assert invoke(*ADD).exit_code == 0
        before = (project / LESSONS).read_bytes()

        result = invoke(*CLOSE, "--test", "tests/test_missing.py")

        assert result.exit_code == 1, result.output
        assert (project / LESSONS).read_bytes() == before

    def test_a_lesson_can_be_worked_around_without_a_test(self, project: Path, invoke: Callable[..., Result]) -> None:
        assert invoke(*ADD).exit_code == 0

        result = invoke("rule", "lesson", "update", "L-01", "--status", "worked-around")

        assert result.exit_code == 0, result.output
        assert "Worked around" in (project / LESSONS).read_text(encoding="utf-8").split("### ")[1]
