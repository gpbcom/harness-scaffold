from __future__ import annotations

from pathlib import Path
from typing import Callable, Tuple

from typer.testing import Result

LESSONS = Path("docs") / "tickets" / "LESSONS.md"


class TestAdd:
    def test_adding_a_lesson_writes_the_page_with_the_first_id(
        self, project: Path, invoke: Callable[..., Result]
    ) -> None:
        result = invoke("rule", "lesson", "add", "Title", "--seen", "s", "--what", "w", "--cause", "c")

        assert result.exit_code == 0, result.output
        assert "L-01" in (project / LESSONS).read_text(encoding="utf-8")

    def test_a_missing_cause_is_a_usage_error_and_writes_nothing(
        self, project: Path, guarded: Callable[..., Tuple[int, str]]
    ) -> None:
        help_code, help_output = guarded("rule", "lesson", "add", "--help")
        assert help_code == 0, help_output

        code, output = guarded("rule", "lesson", "add", "Title", "--seen", "s", "--what", "w")

        assert code == 2, output
        assert not (project / LESSONS).exists()
