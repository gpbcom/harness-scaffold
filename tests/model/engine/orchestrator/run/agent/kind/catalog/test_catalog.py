from __future__ import annotations

# Standard library imports
from typing import Callable, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.agent.kind.catalog.catalog import AgentKindCatalog
from hscaffold.model.engine.orchestrator.run.agent.kind.catalog.exception import (
    SEAgentKindCatalogInvalidKinds,
    SEAgentKindCatalogMissingKind,
    SEAgentKindCatalogUnknownKind,
    SEInvalidAgentKindCatalogException,
)
from hscaffold.model.engine.orchestrator.run.agent.kind.entry.entry import AgentKindEntry
from hscaffold.model.engine.orchestrator.run.agent.kind.entry.exception import SEAgentKindEntryInvalidTier
from hscaffold.model.engine.orchestrator.run.agent.kind.enums import AgentToolSet
from hscaffold.model.engine.orchestrator.run.agent.kind.table.table import AgentKindTable
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier


def an_entry() -> Dict[str, JsonValue]:
    return {"tier": "mid", "tools": "read-only", "timeout-s": 1800}


def every_kind() -> Dict[str, JsonValue]:
    return {kind.value: an_entry() for kind in AgentKind}


def without(kind: AgentKind) -> Dict[str, JsonValue]:
    return {name: entry for name, entry in every_kind().items() if name != kind.value}


class TestAgentKindCatalog:
    def test_defaults(self) -> None:
        assert AgentKindCatalog.model_fields["kinds"].is_required()
        with pytest.raises(ValidationError):
            AgentKindCatalog.model_validate({})

    def test_full_valid_construction(self) -> None:
        mappings = AgentKindCatalog.model_validate({"kinds": every_kind()})
        entry = AgentKindEntry(tier=AgentTier.MID, tools=AgentToolSet.READ_ONLY, timeout_s=1800)
        instances = AgentKindCatalog.model_validate({"kinds": {kind.value: entry for kind in AgentKind}})

        assert mappings == instances
        assert mappings.kinds.listed() == list(AgentKind)
        assert all(mappings.kinds.entry(kind) == entry for kind in AgentKind)

    def test_a_table_and_its_mapping_are_taken(self) -> None:
        table = AgentKindTable.model_validate(every_kind())
        catalog = AgentKindCatalog.model_validate({"kinds": every_kind()})

        assert AgentKindCatalog(kinds=table) == catalog
        assert AgentKindCatalog.model_validate({"kinds": table.model_dump(mode="json")}) == catalog

    def test_a_table_with_a_kind_missing_is_refused_by_name(self) -> None:
        table = AgentKindTable.model_validate(without(AgentKind.SPEC_JUDGE))

        with pytest.raises(SEAgentKindCatalogMissingKind) as raised:
            AgentKindCatalog(kinds=table)

        assert AgentKind.SPEC_JUDGE.value in str(raised.value)

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEAgentKindCatalogInvalidKinds):
            AgentKindCatalog.model_validate({"kinds": None})

    @pytest.mark.parametrize(
        ("kinds", "exception"),
        [
            pytest.param(lambda: [an_entry()], SEAgentKindCatalogInvalidKinds, id="a-list"),
            pytest.param(lambda: "planner", SEAgentKindCatalogInvalidKinds, id="a-string"),
            pytest.param(
                lambda: {**every_kind(), "wizard": an_entry()},
                SEAgentKindCatalogUnknownKind,
                id="a-kind-nobody-knows",
            ),
            pytest.param(
                lambda: without(AgentKind("spec-judge")),
                SEAgentKindCatalogMissingKind,
                id="a-kind-with-no-entry",
            ),
            pytest.param(
                lambda: {**every_kind(), "planner": {**an_entry(), "tier": "huge"}},
                SEAgentKindEntryInvalidTier,
                id="an-entry-with-a-bad-tier",
            ),
        ],
    )
    def test_rejects_bad_values(self, kinds: Callable[[], JsonValue], exception: Type[Exception]) -> None:
        with pytest.raises(exception) as raised:
            AgentKindCatalog.model_validate({"kinds": kinds()})

        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize("kind", list(AgentKind))
    def test_a_kind_with_no_entry_is_refused_by_name(self, kind: AgentKind) -> None:
        with pytest.raises(SEAgentKindCatalogMissingKind) as raised:
            AgentKindCatalog.model_validate({"kinds": without(kind)})

        assert isinstance(raised.value, SEInvalidAgentKindCatalogException)
        assert kind.value in str(raised.value)

    def test_the_mapping_is_written_back_in_the_kinds_order(self) -> None:
        backwards = dict(reversed(list(every_kind().items())))
        catalog = AgentKindCatalog.model_validate({"kinds": backwards})

        dumped = catalog.model_dump(mode="json", by_alias=True)

        assert dumped == {"kinds": every_kind()}
        assert list(dumped["kinds"]) == [kind.value for kind in AgentKind]

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            AgentKindCatalog.model_validate({"kinds": every_kind(), "colour": "red"})

    def test_round_trip(self) -> None:
        catalog = AgentKindCatalog.model_validate({"kinds": every_kind()})
        dumped = catalog.model_dump(mode="json", by_alias=True)

        assert dumped == {"kinds": every_kind()}
        assert AgentKindCatalog.model_validate(dumped) == catalog
        assert AgentKindCatalog.model_validate_json(catalog.model_dump_json()) == catalog

    def test_the_model_is_frozen(self) -> None:
        catalog = AgentKindCatalog.model_validate({"kinds": every_kind()})

        with pytest.raises(ValidationError):
            catalog.kinds = AgentKindTable()
