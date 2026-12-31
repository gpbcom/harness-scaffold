from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.rule.budget.config import RuleBudgetConfig
from hscaffold.model.module.rule.budget.cap.cap import SessionCap
from hscaffold.model.module.rule.budget.file.file import BudgetFile
from hscaffold.model.module.rule.budget.measure.exception import (
    SEBudgetMeasureInvalidCaps,
    SEInvalidBudgetMeasureException,
)
from hscaffold.model.module.rule.budget.measure.measure import BudgetMeasure

INDEX = "docs/index.md"
CODEX_BYTES = 32768


def a_cap(cap_bytes: int = CODEX_BYTES, tool: str = "codex") -> SessionCap:
    return SessionCap(tool=tool, path="AGENTS.md", cap_bytes=cap_bytes)


def a_measure(
    size_bytes: int, caps: Optional[List[SessionCap]] = None, limits: Optional[RuleBudgetConfig] = None
) -> BudgetMeasure:
    return BudgetMeasure(
        files=[BudgetFile(path=INDEX, size_bytes=size_bytes)],
        index_path=INDEX,
        limits=limits or RuleBudgetConfig(),
        caps=caps or [],
    )


class TestBudgetMeasureLimit:
    def test_without_caps_the_limit_is_that_of_the_budget(self) -> None:
        result = BudgetMeasure(index_path=INDEX)

        assert result.caps == []
        assert result.session_limit_bytes == result.limits.session_bytes == 48500
        assert result.binding_cap is None

    @pytest.mark.parametrize(("size_bytes", "exceeded"), [(48499, False), (48500, False), (48501, True)])
    def test_without_caps_the_session_is_exceeded_as_before(self, size_bytes: int, exceeded: bool) -> None:
        assert a_measure(size_bytes).session_exceeded is exceeded

    def test_a_cap_below_the_budget_binds_and_is_exceeded(self) -> None:
        result = a_measure(40000, [a_cap()])

        assert result.session_limit_bytes == CODEX_BYTES
        assert result.binding_cap == a_cap()
        assert result.session_exceeded is True

    def test_the_same_measure_is_not_exceeded_without_the_cap(self) -> None:
        assert a_measure(40000).session_exceeded is False

    @pytest.mark.parametrize(("size_bytes", "exceeded"), [(32767, False), (32768, False), (32769, True)])
    def test_the_session_is_exceeded_one_byte_past_the_cap(self, size_bytes: int, exceeded: bool) -> None:
        assert a_measure(size_bytes, [a_cap()]).session_exceeded is exceeded

    @pytest.mark.parametrize("cap_bytes", [48500, 48501, 65536])
    def test_a_cap_not_below_the_budget_does_not_bind(self, cap_bytes: int) -> None:
        result = a_measure(40000, [a_cap(cap_bytes)])

        assert result.session_limit_bytes == 48500
        assert result.binding_cap is None
        assert result.session_exceeded is False

    def test_a_budget_below_the_cap_stays_the_limit(self) -> None:
        result = a_measure(20000, [a_cap()], RuleBudgetConfig(session_bytes=10000))

        assert result.session_limit_bytes == 10000
        assert result.binding_cap is None
        assert result.session_exceeded is True

    def test_the_smallest_of_several_caps_binds(self) -> None:
        caps = [a_cap(40000, "first"), a_cap(20000, "second"), a_cap(30000, "third")]
        result = a_measure(1, caps)

        assert result.session_limit_bytes == 20000
        assert result.binding_cap == caps[1]

    def test_the_first_cap_in_list_order_wins_a_tie(self) -> None:
        caps = [a_cap(30000, "zed"), a_cap(30000, "abc")]

        assert a_measure(1, caps).binding_cap == caps[0]

    def test_none_gives_no_caps(self) -> None:
        result = BudgetMeasure.model_validate({"index_path": INDEX, "caps": None})

        assert result.caps == []
        assert result.binding_cap is None

    def test_a_mapping_is_read_as_a_cap(self) -> None:
        result = BudgetMeasure.model_validate(
            {"index_path": INDEX, "caps": [{"tool": "codex", "path": "AGENTS.md", "cap_bytes": CODEX_BYTES}]}
        )

        assert result.caps == [a_cap()]

    @pytest.mark.parametrize(
        "value",
        [
            "codex",
            5,
            True,
            {"tool": "codex", "path": "AGENTS.md", "cap_bytes": 1},
            [5],
            ["codex"],
            [{"tool": "codex"}],
            [{"tool": "codex", "path": "AGENTS.md", "cap_bytes": 0}],
        ],
    )
    def test_bad_caps_are_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEBudgetMeasureInvalidCaps):
            BudgetMeasure.model_validate({"index_path": INDEX, "caps": value})

    def test_the_caps_exception_is_an_invalid_budget_measure_exception(self) -> None:
        assert issubclass(SEBudgetMeasureInvalidCaps, SEInvalidBudgetMeasureException)

    def test_the_caps_survive_a_round_trip(self) -> None:
        result = a_measure(40000, [a_cap(), a_cap(65536, "claude")])

        assert BudgetMeasure.model_validate(result.model_dump()) == result
        assert BudgetMeasure.model_validate_json(result.model_dump_json()) == result
