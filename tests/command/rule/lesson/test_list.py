from __future__ import annotations

from typing import Callable

from typer.testing import Result


class TestList:
    def test_list_open_prints_the_lessons_not_closed_and_leaves_out_the_closed_one(
        self, invoke: Callable[..., Result]
    ) -> None:
        for title in ("First", "Second"):
            added = invoke("rule", "lesson", "add", title, "--seen", "s", "--what", "w", "--cause", "c")
            assert added.exit_code == 0, added.output
        closed = invoke(
            "rule",
            "lesson",
            "update",
            "L-01",
            "--status",
            "closed",
            "--fix",
            "f",
            "--test",
            "tests/test_gap.py",
            "--rule",
            "RULE-1",
        )
        assert closed.exit_code == 0, closed.output

        result = invoke("rule", "lesson", "list", "--open")

        assert result.exit_code == 0, result.output
        assert "L-02  open  Second" in result.output
        assert "L-01" not in result.output
