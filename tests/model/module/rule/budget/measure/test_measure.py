from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.rule.budget.config import RuleBudgetConfig
from hscaffold.model.module.rule.budget.file.file import BudgetFile
from hscaffold.model.module.rule.budget.measure.exception import (
    SEBudgetMeasureInvalidFiles,
    SEBudgetMeasureInvalidFindings,
    SEBudgetMeasureInvalidIndexPath,
    SEBudgetMeasureInvalidLimits,
    SEInvalidBudgetMeasureException,
)
from hscaffold.model.module.rule.budget.measure.measure import BudgetMeasure
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding

INDEX = "docs/index.md"


def measure(index_bytes: int, other_bytes: int = 0, findings: Optional[List[RuleFinding]] = None) -> BudgetMeasure:
    files: List[BudgetFile] = [BudgetFile(path=INDEX, size_bytes=index_bytes)]
    if other_bytes:
        files.append(BudgetFile(path="docs/other.md", size_bytes=other_bytes))
    return BudgetMeasure(files=files, index_path=INDEX, findings=findings or [])


class TestBudgetMeasure:
    def test_defaults(self) -> None:
        result = BudgetMeasure(index_path=INDEX)

        assert result.files == []
        assert result.index_path == INDEX
        assert result.limits == RuleBudgetConfig()
        assert result.findings == []
        assert result.limits.session_bytes == 48500
        assert result.limits.index_bytes == 12000

    def test_the_index_path_must_be_given(self) -> None:
        with pytest.raises(SEBudgetMeasureInvalidIndexPath):
            BudgetMeasure()

    def test_full_valid_construction(self) -> None:
        result = BudgetMeasure.model_validate(
            {
                "files": [{"path": "a.md", "size_bytes": 5}, {"path": "b.md", "size_bytes": 7}],
                "index_path": " a.md ",
                "limits": {"session_bytes": 100, "index_bytes": 50, "reason": "bigger"},
                "findings": [{"kind": "budget-index-exceeded"}],
            }
        )

        assert [file.path for file in result.files] == ["a.md", "b.md"]
        assert result.index_path == "a.md"
        assert result.limits.session_bytes == 100
        assert result.limits.reason == "bigger"
        assert result.findings[0].kind == FindingKind.BUDGET_INDEX_EXCEEDED

    def test_none_becomes_the_default(self) -> None:
        result = BudgetMeasure.model_validate({"files": None, "index_path": INDEX, "limits": None, "findings": None})

        assert result.files == []
        assert result.limits == RuleBudgetConfig()
        assert result.findings == []

    def test_a_none_index_path_is_refused(self) -> None:
        with pytest.raises(SEBudgetMeasureInvalidIndexPath):
            BudgetMeasure.model_validate({"index_path": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("files", "a.md", SEBudgetMeasureInvalidFiles),
            ("files", 5, SEBudgetMeasureInvalidFiles),
            ("files", True, SEBudgetMeasureInvalidFiles),
            ("index_path", 5, SEBudgetMeasureInvalidIndexPath),
            ("index_path", True, SEBudgetMeasureInvalidIndexPath),
            ("index_path", "", SEBudgetMeasureInvalidIndexPath),
            ("index_path", "   ", SEBudgetMeasureInvalidIndexPath),
            ("limits", 5, SEBudgetMeasureInvalidLimits),
            ("limits", "big", SEBudgetMeasureInvalidLimits),
            ("limits", True, SEBudgetMeasureInvalidLimits),
            ("findings", "x", SEBudgetMeasureInvalidFindings),
            ("findings", 5, SEBudgetMeasureInvalidFindings),
            ("findings", True, SEBudgetMeasureInvalidFindings),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"index_path": INDEX}
        data[field] = value

        with pytest.raises(exception):
            BudgetMeasure.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEBudgetMeasureInvalidFiles,
            SEBudgetMeasureInvalidFindings,
            SEBudgetMeasureInvalidIndexPath,
            SEBudgetMeasureInvalidLimits,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidBudgetMeasureException)
        assert issubclass(SEInvalidBudgetMeasureException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            BudgetMeasure.model_validate({"index_path": INDEX, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            measure(1).index_path = "x.md"

    def test_round_trip(self) -> None:
        result = measure(9000, 31000, findings=[RuleFinding(kind=FindingKind.BUDGET_SESSION_EXCEEDED)])

        assert BudgetMeasure.model_validate(result.model_dump()) == result
        assert BudgetMeasure.model_validate_json(result.model_dump_json()) == result

    def test_the_session_bytes_are_the_sum_of_the_files(self) -> None:
        assert measure(9000, 31000).session_bytes == 40000

    def test_the_index_bytes_are_those_of_the_index_file(self) -> None:
        assert measure(9000, 31000).index_bytes == 9000

    def test_the_index_bytes_are_zero_when_the_index_is_not_listed(self) -> None:
        result = BudgetMeasure(files=[BudgetFile(path="a.md", size_bytes=10)], index_path=INDEX)

        assert result.index_bytes == 0

    def test_an_index_of_9000_and_a_total_of_40000_are_under_both_limits(self) -> None:
        result = measure(9000, 31000)

        assert result.index_exceeded is False
        assert result.session_exceeded is False

    def test_an_index_of_13000_is_over_the_index_limit(self) -> None:
        result = measure(13000)

        assert result.index_exceeded is True
        assert result.session_exceeded is False

    def test_a_total_of_49000_is_over_the_session_limit(self) -> None:
        result = measure(9000, 40000)

        assert result.index_exceeded is False
        assert result.session_exceeded is True

    @pytest.mark.parametrize(("size", "exceeded"), [(11999, False), (12000, False), (12001, True)])
    def test_the_index_is_exceeded_one_byte_past_its_limit(self, size: int, exceeded: bool) -> None:
        assert measure(size).index_exceeded is exceeded

    @pytest.mark.parametrize(("size", "exceeded"), [(48499, False), (48500, False), (48501, True)])
    def test_the_session_is_exceeded_one_byte_past_its_limit(self, size: int, exceeded: bool) -> None:
        assert measure(1000, size - 1000).session_exceeded is exceeded

    def test_it_passes_without_findings(self) -> None:
        assert measure(9000).passed is True

    def test_it_fails_with_a_finding(self) -> None:
        assert measure(9000, findings=[RuleFinding(kind=FindingKind.BUDGET_FILE_MISSING)]).passed is False

    def test_the_largest_files_are_sorted_by_size_then_by_path(self) -> None:
        files = [
            BudgetFile(path="c.md", size_bytes=10),
            BudgetFile(path="b.md", size_bytes=50),
            BudgetFile(path="a.md", size_bytes=50),
            BudgetFile(path="d.md", size_bytes=5),
        ]
        result = BudgetMeasure(files=files, index_path="a.md")

        assert [file.path for file in result.largest(3)] == ["a.md", "b.md", "c.md"]

    def test_the_largest_gives_fewer_when_there_are_fewer(self) -> None:
        assert len(measure(10, 20).largest(3)) == 2
