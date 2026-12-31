from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.managed.layer.enums import LayerOperation
from hscaffold.model.engine.managed.layer.policy.exception import (
    SEInvalidLayerPolicyException,
    SELayerPolicyInvalidAppendable,
    SELayerPolicyInvalidOperations,
    SELayerPolicyInvalidProtected,
    SELayerPolicyInvalidSettings,
)
from hscaffold.model.engine.managed.layer.policy.policy import LayerPolicy


class TestLayerPolicy:
    def test_defaults(self) -> None:
        policy = LayerPolicy(operations=[LayerOperation.ADD])

        assert policy.settings == []
        assert policy.appendable == []
        assert policy.protected == []
        assert LayerPolicy.model_fields["operations"].is_required()

    def test_full_valid_construction(self) -> None:
        policy = LayerPolicy(
            operations=[LayerOperation.ADD, LayerOperation.CHANGE],
            settings=["tier", "limits"],
            appendable=["instructions"],
            protected=["approve-plan"],
        )

        assert policy.operations == [LayerOperation.ADD, LayerOperation.CHANGE]
        assert policy.settings == ["tier", "limits"]
        assert policy.appendable == ["instructions"]
        assert policy.protected == ["approve-plan"]

    def test_the_operations_may_be_given_as_their_values(self) -> None:
        policy = LayerPolicy.model_validate({"operations": ["add", "append", "change", "off", "remove", "replace"]})

        assert policy.operations == [
            LayerOperation.ADD,
            LayerOperation.APPEND,
            LayerOperation.CHANGE,
            LayerOperation.OFF,
            LayerOperation.REMOVE,
            LayerOperation.REPLACE,
        ]

    def test_none_becomes_the_default(self) -> None:
        policy = LayerPolicy.model_validate(
            {"operations": ["add"], "settings": None, "appendable": None, "protected": None}
        )

        assert policy == LayerPolicy(operations=[LayerOperation.ADD])

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("operations", None, SELayerPolicyInvalidOperations),
            ("operations", [], SELayerPolicyInvalidOperations),
            ("operations", "add", SELayerPolicyInvalidOperations),
            ("operations", 5, SELayerPolicyInvalidOperations),
            ("operations", ["rename"], SELayerPolicyInvalidOperations),
            ("operations", [5], SELayerPolicyInvalidOperations),
            ("settings", "tier", SELayerPolicyInvalidSettings),
            ("settings", 5, SELayerPolicyInvalidSettings),
            ("settings", [5], SELayerPolicyInvalidSettings),
            ("settings", [""], SELayerPolicyInvalidSettings),
            ("settings", ["   "], SELayerPolicyInvalidSettings),
            ("appendable", "instructions", SELayerPolicyInvalidAppendable),
            ("appendable", 5, SELayerPolicyInvalidAppendable),
            ("appendable", [5], SELayerPolicyInvalidAppendable),
            ("protected", "approve-plan", SELayerPolicyInvalidProtected),
            ("protected", 5, SELayerPolicyInvalidProtected),
            ("protected", [5], SELayerPolicyInvalidProtected),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"operations": ["add"]}
        data[field] = value

        with pytest.raises(exception):
            LayerPolicy.model_validate(data)

    @pytest.mark.parametrize(
        ("operations", "asked", "expected"),
        [
            ([LayerOperation.ADD], LayerOperation.ADD, True),
            ([LayerOperation.ADD], LayerOperation.REMOVE, False),
            ([LayerOperation.ADD, LayerOperation.OFF], LayerOperation.OFF, True),
            ([LayerOperation.ADD, LayerOperation.OFF], LayerOperation.REPLACE, False),
        ],
    )
    def test_allows_only_the_operations_it_holds(
        self, operations: List[LayerOperation], asked: LayerOperation, expected: bool
    ) -> None:
        assert LayerPolicy(operations=operations).allows(asked) is expected

    @pytest.mark.parametrize(
        "exception",
        [
            SELayerPolicyInvalidAppendable,
            SELayerPolicyInvalidOperations,
            SELayerPolicyInvalidProtected,
            SELayerPolicyInvalidSettings,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidLayerPolicyException)
        assert issubclass(SEInvalidLayerPolicyException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            LayerPolicy.model_validate({"operations": ["add"], "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        policy = LayerPolicy(operations=[LayerOperation.ADD])

        with pytest.raises(ValidationError):
            policy.settings = ["tier"]

    def test_round_trip(self) -> None:
        policy = LayerPolicy(
            operations=[LayerOperation.CHANGE, LayerOperation.APPEND],
            settings=["tier"],
            appendable=["instructions"],
            protected=["approve-plan"],
        )

        assert LayerPolicy.model_validate(policy.model_dump()) == policy
        assert LayerPolicy.model_validate_json(policy.model_dump_json()) == policy
