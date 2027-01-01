from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.agent.pack.pack import AgentPackFile
from hscaffold.engine.managed.layer.agent.agent import AgentPackLayering
from hscaffold.engine.managed.layer.exception import SEPackLayerChangeError, SEPackLayerControlError
from hscaffold.model.core.agent.definition.definition import AgentDefinition
from hscaffold.model.core.agent.pack.pack import AgentPack
from hscaffold.model.engine.managed.layer.base.base import PackBase
from hscaffold.model.engine.managed.layer.change.change import LayerChange
from hscaffold.model.engine.managed.layer.enums import LayerOperation
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool


class TestAgentPackLayering:
    def shipped(self) -> AgentPack:
        return AgentPackFile().read()

    def agent_of(self, pack: AgentPack, kind: AgentKind) -> AgentDefinition:
        definition = pack.agent(kind)
        assert definition is not None
        return definition

    def without_kind(self, pack: AgentPack, kind: AgentKind) -> AgentPack:
        return AgentPack(name=pack.name, agents=[agent for agent in pack.agents if agent.kind != kind])

    def revised(self, pack: AgentPack, kind: AgentKind, updates: Dict[str, JsonValue]) -> AgentPack:
        agents = [
            AgentDefinition.model_validate({**agent.model_dump(mode="json", by_alias=True), **updates})
            if agent.kind == kind
            else agent
            for agent in pack.agents
        ]
        return AgentPack(name=pack.name, agents=agents)

    def definition(self, kind: str, tools: List[JsonValue]) -> Dict[str, JsonValue]:
        return {
            "kind": kind,
            "description": "Brings the work together. Use when the tasks of a ticket are done.",
            "tier": "mid",
            "tools": tools,
            "handoff": "The integrated change.",
            "instructions": "Integrate the hand-offs.",
        }

    def change(
        self,
        operation: LayerOperation,
        key: str,
        fields: Optional[Dict[str, JsonValue]] = None,
        reason: Optional[str] = None,
    ) -> LayerChange:
        return LayerChange.model_validate(
            {"operation": operation, "key": key, "fields": fields or {}, "reason": reason}
        )

    def extension(self, changes: List[LayerChange], name: str = "team") -> PackExtension:
        return PackExtension(
            name=name,
            version="1.0.0",
            engine=">=0.1",
            extends=PackBase.model_validate("default@>=1,<2"),
            changes=changes,
        )

    def extended(self, base: AgentPack, changes: List[LayerChange]) -> AgentPack:
        return AgentPackLayering().apply(base, "default", [self.extension(changes)])

    def origins(self, base: AgentPack, changes: List[LayerChange]) -> Dict[str, str]:
        layering = AgentPackLayering()
        items = layering.layered(layering.items(base, "default"), [self.extension(changes)])
        return {item.key: item.origin for item in items}

    def test_items_are_keyed_by_kind_in_pack_order(self) -> None:
        base = self.shipped()

        items = AgentPackLayering().items(base, "default")

        assert [item.key for item in items] == [agent.kind.value for agent in base.agents]
        assert [item.serialize_fields(item.fields) for item in items] == [
            agent.model_dump(mode="json", by_alias=True) for agent in base.agents
        ]
        assert {item.origin for item in items} == {"default"}

    def test_the_policy_allows_add_change_and_append_and_protects_no_kind(self) -> None:
        layering = AgentPackLayering()

        policy = layering.policy(layering.items(self.shipped(), "default"))

        assert policy.operations == [LayerOperation.ADD, LayerOperation.CHANGE, LayerOperation.APPEND]
        assert policy.settings == ["description", "tools", "tier", "instructions"]
        assert policy.appendable == ["instructions"]
        assert policy.protected == []

    def test_an_added_kind_comes_last_and_is_set_by_the_extension(self) -> None:
        base = self.shipped()
        changes = [self.change(LayerOperation.ADD, "integrator", self.definition("integrator", ["read", "edit"]))]

        pack = self.extended(base, changes)
        origins = self.origins(base, changes)

        assert pack.name == "team"
        assert pack.kinds == [*base.kinds, AgentKind.INTEGRATOR]
        assert self.agent_of(pack, AgentKind.INTEGRATOR).tools == [AgentTool.READ, AgentTool.EDIT]
        assert origins["integrator"] == "team"
        assert origins["planner"] == "default"

    @pytest.mark.parametrize(
        ("setting", "value", "expected"),
        [
            (
                "description",
                "Writes the code. Use when a task needs code.",
                "Writes the code. Use when a task needs code.",
            ),
            ("tools", ["read", "edit"], [AgentTool.READ, AgentTool.EDIT]),
            ("tier", "strong", AgentTier.STRONG),
            ("instructions", "Follow the rules of the team.", "Follow the rules of the team."),
        ],
    )
    def test_a_setting_of_a_kind_is_changed_by_the_extension(
        self, setting: str, value: JsonValue, expected: JsonValue
    ) -> None:
        base = self.shipped()
        changes = [self.change(LayerOperation.CHANGE, "implementer", {setting: value})]

        pack = self.extended(base, changes)
        origins = self.origins(base, changes)

        assert getattr(self.agent_of(pack, AgentKind.IMPLEMENTER), setting) == expected
        assert self.agent_of(pack, AgentKind.PLANNER) == self.agent_of(base, AgentKind.PLANNER)
        assert origins["implementer"] == "team"
        assert origins["planner"] == "default"

    def test_appended_instructions_follow_the_base_after_a_blank_line(self) -> None:
        base = self.shipped()
        changes = [self.change(LayerOperation.APPEND, "planner", {"instructions": "Name the tests first."})]

        pack = self.extended(base, changes)
        origins = self.origins(base, changes)

        expected = f"{self.agent_of(base, AgentKind.PLANNER).instructions}\n\nName the tests first."
        assert self.agent_of(pack, AgentKind.PLANNER).instructions == expected
        assert origins["planner"] == "team"

    def test_the_read_only_tools_of_the_planner_can_be_narrowed(self) -> None:
        pack = self.extended(self.shipped(), [self.change(LayerOperation.CHANGE, "planner", {"tools": ["read"]})])

        assert self.agent_of(pack, AgentKind.PLANNER).tools == [AgentTool.READ]

    @pytest.mark.parametrize(
        ("operation", "key", "fields", "reason"),
        [
            (LayerOperation.APPEND, "implementer", {"description": "More. Use when asked."}, None),
            (LayerOperation.REPLACE, "implementer", {"tier": "light"}, None),
            (LayerOperation.REMOVE, "implementer", None, None),
            (LayerOperation.OFF, "implementer", None, "The team writes no code."),
            (LayerOperation.CHANGE, "implementer", {"handoff": "Nothing."}, None),
            (LayerOperation.CHANGE, "implementer", {"kind": "integrator"}, None),
            (LayerOperation.CHANGE, "implementer", {"tier": "huge"}, None),
            (LayerOperation.CHANGE, "integrator", {"tier": "light"}, None),
        ],
    )
    def test_a_change_an_agent_pack_does_not_allow_is_refused(
        self,
        operation: LayerOperation,
        key: str,
        fields: Optional[Dict[str, JsonValue]],
        reason: Optional[str],
    ) -> None:
        with pytest.raises(SEPackLayerChangeError):
            self.extended(self.shipped(), [self.change(operation, key, fields, reason)])

    def test_an_apply_with_no_extension_is_refused(self) -> None:
        with pytest.raises(SEPackLayerChangeError):
            AgentPackLayering().apply(self.shipped(), "default", [])

    @pytest.mark.parametrize("kind", ["planner", "reviewer"])
    @pytest.mark.parametrize("tool", ["edit", "write", "shell"])
    def test_a_writing_tool_given_to_a_read_only_kind_is_refused(self, kind: str, tool: str) -> None:
        changes = [self.change(LayerOperation.CHANGE, kind, {"tools": ["read", tool]})]

        with pytest.raises(SEPackLayerControlError):
            self.extended(self.shipped(), changes)

    @pytest.mark.parametrize("kind", [AgentKind.PLANNER, AgentKind.REVIEWER])
    def test_an_added_read_only_kind_with_a_writing_tool_is_refused(self, kind: AgentKind) -> None:
        base = self.without_kind(self.shipped(), kind)
        changes = [self.change(LayerOperation.ADD, kind.value, self.definition(kind.value, ["read", "write"]))]

        with pytest.raises(SEPackLayerControlError):
            self.extended(base, changes)

    def test_changes_of_the_base_and_of_the_extension_that_do_not_overlap_both_survive(self) -> None:
        ancestor = self.shipped()
        offered = self.revised(ancestor, AgentKind.IMPLEMENTER, {"handoff": "The change and its checks."})
        extension = self.extension([self.change(LayerOperation.CHANGE, "implementer", {"tier": "light"})])

        merge = AgentPackLayering().merge(ancestor, extension, offered, "default")

        implementer = next(item for item in merge.items if item.key == "implementer")
        assert merge.clean
        assert implementer.serialize_fields(implementer.fields)["tier"] == "light"
        assert implementer.serialize_fields(implementer.fields)["handoff"] == "The change and its checks."

    @pytest.mark.parametrize(
        ("operation", "setting", "value", "offered_value"),
        [
            (LayerOperation.CHANGE, "tier", "light", "strong"),
            (LayerOperation.APPEND, "instructions", "Name the tests first.", "Keep each task small."),
        ],
    )
    def test_a_setting_changed_by_both_the_base_and_the_extension_is_reported(
        self, operation: LayerOperation, setting: str, value: str, offered_value: str
    ) -> None:
        ancestor = self.shipped()
        offered = self.revised(ancestor, AgentKind.IMPLEMENTER, {setting: offered_value})
        extension = self.extension([self.change(operation, "implementer", {setting: value})])

        merge = AgentPackLayering().merge(ancestor, extension, offered, "default")

        assert not merge.clean
        assert [(overlap.key, overlap.setting) for overlap in merge.overlaps] == [("implementer", setting)]
        overlap = merge.overlaps[0]
        assert overlap.base == self.agent_of(ancestor, AgentKind.IMPLEMENTER).model_dump(mode="json")[setting]
        assert overlap.extension == value
        assert overlap.offered == offered_value
