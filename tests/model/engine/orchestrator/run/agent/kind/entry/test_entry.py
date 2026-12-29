from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.agent.kind.entry.entry import AgentKindEntry
from hscaffold.model.engine.orchestrator.run.agent.kind.entry.exception import (
    SEAgentKindEntryInvalidTier,
    SEAgentKindEntryInvalidTimeout,
    SEAgentKindEntryInvalidTools,
    SEInvalidAgentKindEntryException,
)
from hscaffold.model.engine.orchestrator.run.agent.kind.enums import AgentToolSet
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier

VALID: Dict[str, JsonValue] = {"tier": "mid", "tools": "read-only", "timeout-s": 1800}


def an_entry(**changes: JsonValue) -> AgentKindEntry:
    data: Dict[str, JsonValue] = dict(VALID)
    data.update(changes)
    return AgentKindEntry.model_validate(data)


class TestAgentKindEntry:
    @pytest.mark.parametrize("key", ["tier", "tools", "timeout-s"])
    def test_defaults(self, key: str) -> None:
        values = {name: value for name, value in VALID.items() if name != key}
        with pytest.raises(ValidationError):
            AgentKindEntry.model_validate(values)

    def test_full_valid_construction(self) -> None:
        entry = an_entry()
        assert entry.tier is AgentTier.MID
        assert entry.tools is AgentToolSet.READ_ONLY
        assert entry.timeout_s == 1800

    def test_an_entry_is_built_from_the_field_names(self) -> None:
        entry = AgentKindEntry(tier=AgentTier.LIGHT, tools=AgentToolSet.NONE, timeout_s=300)
        assert (entry.tier, entry.tools, entry.timeout_s) == (AgentTier.LIGHT, AgentToolSet.NONE, 300)

    def test_a_string_value_is_stripped(self) -> None:
        entry = an_entry(tier=" strong ", tools=" editing\n")
        assert (entry.tier, entry.tools) == (AgentTier.STRONG, AgentToolSet.EDITING)

    def test_the_smallest_timeout_is_accepted(self) -> None:
        assert an_entry(**{"timeout-s": 1}).timeout_s == AgentKindEntry.TIMEOUT_S_MIN

    @pytest.mark.parametrize(
        ("key", "exception"),
        [
            ("tier", SEAgentKindEntryInvalidTier),
            ("tools", SEAgentKindEntryInvalidTools),
            ("timeout-s", SEAgentKindEntryInvalidTimeout),
        ],
    )
    def test_none_becomes_the_default(self, key: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_entry(**{key: None})

    @pytest.mark.parametrize(
        ("key", "bad", "exception"),
        [
            ("tier", "huge", SEAgentKindEntryInvalidTier),
            ("tier", "", SEAgentKindEntryInvalidTier),
            ("tier", 3, SEAgentKindEntryInvalidTier),
            ("tools", "write", SEAgentKindEntryInvalidTools),
            ("tools", "read_only", SEAgentKindEntryInvalidTools),
            ("tools", 3, SEAgentKindEntryInvalidTools),
            ("timeout-s", 0, SEAgentKindEntryInvalidTimeout),
            ("timeout-s", -5, SEAgentKindEntryInvalidTimeout),
            ("timeout-s", True, SEAgentKindEntryInvalidTimeout),
            ("timeout-s", "60", SEAgentKindEntryInvalidTimeout),
            ("timeout-s", 1.5, SEAgentKindEntryInvalidTimeout),
        ],
    )
    def test_rejects_bad_values(self, key: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_entry(**{key: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            an_entry(model="opus")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            an_entry().tier = AgentTier.LIGHT

    @pytest.mark.parametrize(
        "exception",
        [SEAgentKindEntryInvalidTier, SEAgentKindEntryInvalidTimeout, SEAgentKindEntryInvalidTools],
    )
    def test_each_exception_derives_from_the_model_base(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidAgentKindEntryException)
        assert issubclass(SEInvalidAgentKindEntryException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        entry = an_entry()
        dumped = entry.model_dump(mode="json")
        assert dumped == VALID
        assert AgentKindEntry.model_validate(dumped) == entry
