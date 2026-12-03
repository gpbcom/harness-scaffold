from __future__ import annotations

import pytest

from tests.harness.lessons.helpers import REPOSITORY


class TestLessonsWiring:
    @pytest.mark.parametrize(
        ("path", "expected"),
        [
            (".claude/skills/issue-run/SKILL.md", "lessons.py add"),
            (".claude/skills/issue-run/SKILL.md", "lessons.py update <ID> --status closed"),
            (".claude/skills/ticket/SKILL.md", "lessons.py add"),
            (".claude/skills/harness-efficiency/SKILL.md", "lessons.py list"),
            (".claude/skills/harness-efficiency/templates/HARNESS-EFFICIENCY.md", "docs/tickets/LESSONS.md"),
            (".claude/agents/efficiency-analyst.md", "lessons.py list"),
            (".claude/rules/tickets.md", "docs/tickets/LESSONS.md"),
        ],
    )
    def test_whoever_meets_or_ranks_a_harness_gap_is_told_to_use_the_lessons(self, path: str, expected: str) -> None:
        assert expected in (REPOSITORY / path).read_text(encoding="utf-8")
