from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Union

import pytest

from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.lesson.enums import LessonStatus
from hscaffold.model.module.rule.lesson.lesson import Lesson
from hscaffold.module.rule.exception import SERuleRegistryUnreadableError
from hscaffold.module.rule.lesson.proof.proof import LessonProof


class TestProof:
    @staticmethod
    def project(root: Path, registry: bool = True) -> None:
        (root / "tests").mkdir()
        (root / "tests/test_a.py").write_text("x\n", encoding="utf-8")
        (root / "tests/test_b.py").write_text("x\n", encoding="utf-8")
        (root / "tests/test_c.py").write_text("x\n", encoding="utf-8")
        if not registry:
            return
        rules = {
            "RULE-1": [
                {"kind": "test", "path": "tests/test_a.py", "what": "Proves it."},
                {"kind": "agent", "path": "tests/test_c.py", "what": "Reads it."},
            ],
            "RULE-2": [{"kind": "test", "path": "tests/test_b.py", "what": "Proves it."}],
        }
        folder = root / ".harness/rules"
        folder.mkdir(parents=True)
        (folder / "enforcement.json").write_text(json.dumps({"rules": rules}), encoding="utf-8")

    @staticmethod
    def lesson(**changes: Union[str, List[str]]) -> Lesson:
        data: Dict[str, Union[int, str, List[str]]] = {
            "number": 1,
            "title": "A gap",
            "date": "2026-12-29",
            "status": "closed",
            "seen": "It was seen.",
            "what": "It happened.",
            "cause": "A cause.",
            "fix": "A fix.",
            "tests": ["tests/test_a.py"],
            "rules": ["RULE-1"],
        }
        data.update(changes)
        return Lesson.model_validate(data)

    @staticmethod
    def problems(root: Path, lesson: Lesson) -> List[RuleFinding]:
        return LessonProof(root).problems(lesson, RulesConfig())

    @pytest.mark.parametrize("status", [LessonStatus.OPEN, LessonStatus.WORKED_AROUND, LessonStatus.BY_DESIGN])
    def test_a_lesson_that_is_not_closed_has_no_problems(self, tmp_path: Path, status: LessonStatus) -> None:
        self.project(tmp_path)
        lesson = self.lesson(status=status.value, fix="", tests=[], rules=[])
        assert self.problems(tmp_path, lesson) == []

    def test_a_closed_lesson_with_its_fix_test_and_rule_has_none(self, tmp_path: Path) -> None:
        self.project(tmp_path)
        assert self.problems(tmp_path, self.lesson()) == []

    def test_a_test_listed_by_one_of_the_lesson_rules_is_enough(self, tmp_path: Path) -> None:
        self.project(tmp_path)
        lesson = self.lesson(tests=["tests/test_b.py"], rules=["RULE-1", "RULE-2"])
        assert self.problems(tmp_path, lesson) == []

    @pytest.mark.parametrize(
        ("changes", "count"),
        [
            ({"fix": ""}, 1),
            ({"tests": []}, 1),
            ({"rules": []}, 2),
            ({"tests": ["tests/test_gone.py"]}, 1),
            ({"tests": ["tests/test_b.py"]}, 1),
            ({"tests": ["tests/test_c.py"]}, 1),
            ({"fix": "", "tests": [], "rules": []}, 3),
        ],
        ids=[
            "no-fix",
            "no-test",
            "no-rule",
            "test-does-not-exist",
            "test-listed-under-another-rule",
            "test-listed-as-another-kind",
            "nothing",
        ],
    )
    def test_each_gap_of_a_closed_lesson_is_a_finding(
        self, tmp_path: Path, changes: Dict[str, Union[str, List[str]]], count: int
    ) -> None:
        self.project(tmp_path)
        findings = self.problems(tmp_path, self.lesson(**changes))
        assert len(findings) == count
        for finding in findings:
            assert finding.kind is FindingKind.LESSON_PROOF_MISSING
            assert finding.file == RulesConfig().lessons_file
            assert "L-01" in str(finding.subject)

    def test_a_missing_registry_lists_no_test(self, tmp_path: Path) -> None:
        self.project(tmp_path, registry=False)
        findings = self.problems(tmp_path, self.lesson())
        assert [finding.kind for finding in findings] == [FindingKind.LESSON_PROOF_MISSING]
        assert "L-01" in str(findings[0].subject)

    def test_an_unreadable_registry_is_refused(self, tmp_path: Path) -> None:
        self.project(tmp_path)
        (tmp_path / ".harness/rules/enforcement.json").write_text("{", encoding="utf-8")
        with pytest.raises(SERuleRegistryUnreadableError):
            self.problems(tmp_path, self.lesson())
