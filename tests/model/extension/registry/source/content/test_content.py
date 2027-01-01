from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.skill.definition.definition import SkillDefinition
from hscaffold.model.extension.registry.source.content.content import PackContent
from hscaffold.model.extension.registry.source.content.exception import (
    SEInvalidPackContentException,
    SEPackContentInvalidHooks,
    SEPackContentInvalidPin,
    SEPackContentInvalidServers,
    SEPackContentInvalidSkills,
    SEPackContentMixedKinds,
)
from hscaffold.model.extension.registry.source.hook.entry.entry import PackHookEntry
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.server.entry.entry import PackServerEntry

Item = Union[SkillDefinition, PackHookEntry, PackServerEntry]
Value = Union[PackPin, List[Item], JsonValue]


class TestPackContent:
    @pytest.fixture
    def pins(self) -> Dict[str, PackPin]:
        return {
            kind: PackPin.model_validate(
                {
                    "kind": kind,
                    "name": "acme",
                    "source": "https://example.com/team/packs.git",
                    "version": "1.2.0",
                    "engine": ">=0.4,<0.6",
                    "signature": "unsigned",
                    "hash": "sha256:" + "ab" * 32,
                }
            )
            for kind in ("skill", "hook", "mcp-server", "rule")
        }

    @pytest.fixture
    def items(self) -> Dict[str, Item]:
        return {
            "skills": SkillDefinition.model_validate(
                {"name": "deploy", "description": "Deploys. Use when releasing.", "body": "Run the deploy."}
            ),
            "hooks": PackHookEntry.model_validate(
                {"name": "scan", "event": "before-tool", "command": "scan", "timeout-s": 30}
            ),
            "servers": PackServerEntry.model_validate({"name": "sentry", "command": "sentry-mcp"}),
        }

    def test_defaults(self, pins: Dict[str, PackPin], items: Dict[str, Item]) -> None:
        content = PackContent.model_validate({"pin": pins["skill"], "skills": [items["skills"]]})

        assert content.hooks == []
        assert content.servers == []

    @pytest.mark.parametrize(("kind", "field"), [("skill", "skills"), ("hook", "hooks"), ("mcp-server", "servers")])
    def test_full_valid_construction(
        self, pins: Dict[str, PackPin], items: Dict[str, Item], kind: str, field: str
    ) -> None:
        content = PackContent.model_validate({"pin": pins[kind], field: [items[field]]})

        assert content.pin == pins[kind]
        assert getattr(content, field) == [items[field]]

    def test_none_becomes_the_default(self, pins: Dict[str, PackPin], items: Dict[str, Item]) -> None:
        content = PackContent.model_validate(
            {"pin": pins["skill"], "skills": [items["skills"]], "hooks": None, "servers": None}
        )

        assert content.hooks == []
        assert content.servers == []

    @pytest.mark.parametrize(
        ("field", "value", "error"),
        [
            ("pin", None, SEPackContentInvalidPin),
            ("pin", "acme", SEPackContentInvalidPin),
            ("skills", "deploy", SEPackContentInvalidSkills),
            ("hooks", "scan", SEPackContentInvalidHooks),
            ("servers", "sentry", SEPackContentInvalidServers),
        ],
    )
    def test_rejects_bad_values(
        self,
        pins: Dict[str, PackPin],
        items: Dict[str, Item],
        field: str,
        value: JsonValue,
        error: Type[SEInvalidPackContentException],
    ) -> None:
        values: Dict[str, Value] = {"pin": pins["skill"], "skills": [items["skills"]], field: value}

        with pytest.raises(error):
            PackContent.model_validate(values)

    def test_rejects_unknown_keys(self, pins: Dict[str, PackPin], items: Dict[str, Item]) -> None:
        with pytest.raises(ValidationError):
            PackContent.model_validate({"pin": pins["skill"], "skills": [items["skills"]], "agents": []})

    @pytest.mark.parametrize(("kind", "field"), [("skill", "skills"), ("hook", "hooks"), ("mcp-server", "servers")])
    def test_round_trip(self, pins: Dict[str, PackPin], items: Dict[str, Item], kind: str, field: str) -> None:
        content = PackContent.model_validate({"pin": pins[kind], field: [items[field]]})

        assert PackContent.model_validate(content.model_dump(mode="json", by_alias=True)) == content

    def test_a_pin_of_another_kind_is_refused(self, pins: Dict[str, PackPin], items: Dict[str, Item]) -> None:
        with pytest.raises(SEPackContentInvalidPin):
            PackContent.model_validate({"pin": pins["rule"], "skills": [items["skills"]]})

    @pytest.mark.parametrize(
        ("kind", "fields"),
        [
            ("skill", []),
            ("hook", []),
            ("mcp-server", []),
            ("skill", ["hooks"]),
            ("hook", ["servers"]),
            ("mcp-server", ["skills"]),
            ("skill", ["skills", "hooks"]),
            ("hook", ["hooks", "servers"]),
            ("mcp-server", ["servers", "skills"]),
        ],
    )
    def test_only_the_list_of_the_pin_s_kind_holds_items_and_at_least_one(
        self, pins: Dict[str, PackPin], items: Dict[str, Item], kind: str, fields: List[str]
    ) -> None:
        values: Dict[str, Value] = {"pin": pins[kind]}
        for field in fields:
            values[field] = [items[field]]

        with pytest.raises(SEPackContentMixedKinds):
            PackContent.model_validate(values)
