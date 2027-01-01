from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.agent.kind.entry.entry import AgentKindEntry
from hscaffold.model.engine.orchestrator.run.agent.kind.entry.exception import SEAgentKindEntryInvalidTier
from hscaffold.model.engine.orchestrator.run.agent.kind.enums import AgentToolSet
from hscaffold.model.engine.orchestrator.run.agent.kind.table.exception import (
    SEAgentKindTableInvalidEntry,
    SEAgentKindTableMissingEntry,
    SEInvalidAgentKindTableException,
)
from hscaffold.model.engine.orchestrator.run.agent.kind.table.table import AgentKindTable
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier


def an_entry() -> Dict[str, JsonValue]:
    return {"tier": "mid", "tools": "read-only", "timeout-s": 1800}


def every_kind() -> Dict[str, JsonValue]:
    return {kind.value: an_entry() for kind in AgentKind}


class TestAgentKindTable:
    def test_defaults(self) -> None:
        table = AgentKindTable()

        assert table.listed() == []
        assert all(getattr(table, name) is None for name in AgentKindTable.model_fields)

    def test_full_valid_construction(self) -> None:
        entry = AgentKindEntry(tier=AgentTier.MID, tools=AgentToolSet.READ_ONLY, timeout_s=1800)
        mappings = AgentKindTable.model_validate(every_kind())
        instances = AgentKindTable.model_validate({kind.value: entry for kind in AgentKind})
        named = AgentKindTable.model_validate({kind.name.lower(): entry for kind in AgentKind})

        assert mappings == instances == named
        assert mappings.listed() == list(AgentKind)
        assert all(mappings.entry(kind) == entry for kind in AgentKind)

    def test_none_becomes_the_default(self) -> None:
        table = AgentKindTable.model_validate({kind.value: None for kind in AgentKind})

        assert table == AgentKindTable()

    @pytest.mark.parametrize(
        ("value", "exception"),
        [
            pytest.param([an_entry()], SEAgentKindTableInvalidEntry, id="a-list"),
            pytest.param("mid", SEAgentKindTableInvalidEntry, id="a-string"),
            pytest.param(1800, SEAgentKindTableInvalidEntry, id="a-number"),
            pytest.param(True, SEAgentKindTableInvalidEntry, id="a-boolean"),
            pytest.param({**an_entry(), "tier": "huge"}, SEAgentKindEntryInvalidTier, id="a-bad-tier"),
        ],
    )
    def test_rejects_bad_values(self, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as raised:
            AgentKindTable.model_validate({"planner": value})

        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            AgentKindTable.model_validate({"wizard": an_entry()})

    def test_round_trip(self) -> None:
        table = AgentKindTable.model_validate(every_kind())
        dumped = table.model_dump(mode="json")

        assert dumped == every_kind()
        assert AgentKindTable.model_validate(dumped) == table
        assert AgentKindTable.model_validate_json(table.model_dump_json()) == table

    @pytest.mark.parametrize("kind", list(AgentKind))
    def test_each_field_is_aliased_to_the_value_of_its_kind(self, kind: AgentKind) -> None:
        assert AgentKindTable.model_fields[kind.name.lower()].alias == kind.value

    def test_there_is_one_field_per_kind(self) -> None:
        assert list(AgentKindTable.model_fields) == [kind.name.lower() for kind in AgentKind]

    @pytest.mark.parametrize("kind", list(AgentKind))
    def test_the_entry_of_an_unset_kind_is_refused(self, kind: AgentKind) -> None:
        with pytest.raises(SEAgentKindTableMissingEntry) as raised:
            AgentKindTable().entry(kind)

        assert isinstance(raised.value, SEInvalidAgentKindTableException)

    def test_the_kinds_listed_follow_the_order_of_the_kinds(self) -> None:
        table = AgentKindTable.model_validate({"spec-judge": an_entry(), "planner": an_entry()})

        assert table.listed() == [AgentKind.PLANNER, AgentKind.SPEC_JUDGE]

    def test_the_model_is_frozen(self) -> None:
        table = AgentKindTable()

        with pytest.raises(ValidationError):
            table.planner = None
