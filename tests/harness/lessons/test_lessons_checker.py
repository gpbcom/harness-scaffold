from __future__ import annotations

import dataclasses
from pathlib import Path

from bootstrap_harness.reports.lessons.lessons_checker import LessonsChecker
from bootstrap_harness.reports.lessons.lessons_page import LessonsPage
from bootstrap_harness.reports.lessons.models.enums import LessonStatus
from tests.harness.lessons.helpers import CLOSED, OPEN, PAGE, REPOSITORY, TEST, a_tree, track


class TestLessonsChecker:
    def test_the_repository_s_lessons_page_passes(self) -> None:
        assert LessonsChecker(REPOSITORY).check() == []

    def test_a_missing_page_is_reported(self, tmp_path: Path) -> None:
        assert LessonsChecker(a_tree(tmp_path / "root")).check() == [
            f"{PAGE} is missing. Record the first lesson with lessons.py add."
        ]

    def test_a_page_edited_out_of_its_shape_is_reported(self, tmp_path: Path) -> None:
        root = a_tree(tmp_path / "root")
        LessonsPage().write(root / PAGE, [OPEN])
        edited = (root / PAGE).read_text(encoding="utf-8").replace("| A check ran twice |", "| A check ran 2 times |")
        (root / PAGE).write_text(edited, encoding="utf-8")
        assert LessonsChecker(root).check()[0].endswith("Run lessons.py format.")

    def test_a_closed_lesson_is_proven_by_its_fix_its_test_and_the_rule_that_lists_it(self, tmp_path: Path) -> None:
        root = a_tree(tmp_path / "root")
        assert LessonsChecker(root).proof_problems(CLOSED) == []
        assert LessonsChecker(root).proof_problems(dataclasses.replace(CLOSED, status=LessonStatus.OPEN, fix="")) == []

    def test_a_closed_lesson_without_its_proof_is_reported(self, tmp_path: Path) -> None:
        bare = dataclasses.replace(CLOSED, fix="", tests=(), rules=())
        assert len(LessonsChecker(a_tree(tmp_path / "one")).proof_problems(bare)) == 3
        unlisted = LessonsChecker(a_tree(tmp_path / "two", enforced=False)).proof_problems(CLOSED)
        assert unlisted == [
            f"L-01: no rule of TKT-7 lists {TEST} in .claude/rules/enforcement.json. "
            "Add it to the rule's enforcers (TKT-22)."
        ]
        missing = LessonsChecker(a_tree(tmp_path / "three")).proof_problems(
            dataclasses.replace(CLOSED, tests=("tests/none.py",), rules=("TKT-99",))
        )
        assert missing == [
            "L-01 names TKT-99, which has no page.",
            "L-01 names the test tests/none.py, which does not exist.",
        ]

    def test_a_lesson_the_harness_cites_must_be_on_the_page(self, tmp_path: Path) -> None:
        root = a_tree(tmp_path / "root")
        LessonsPage().write(root / PAGE, [OPEN])
        agent = root / ".claude/agents/runner.md"
        agent.parent.mkdir(parents=True)
        agent.write_text("Decide from the exit code (L-01, L-31).\n", encoding="utf-8")
        track(root, [".claude/agents/runner.md"])
        assert LessonsChecker(root).check() == [
            ".claude/agents/runner.md cites L-31, which docs/tickets/LESSONS.md does not hold. "
            "Record it with lessons.py add, or cite the lesson that holds it."
        ]
