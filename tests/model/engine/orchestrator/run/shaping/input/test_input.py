from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.shaping.enums import ShapingInputKind
from hscaffold.model.engine.orchestrator.run.shaping.input.exception import (
    SEInvalidShapingInputException,
    SEShapingInputInvalidHash,
    SEShapingInputInvalidKind,
    SEShapingInputInvalidName,
    SEShapingInputInvalidPath,
    SEShapingInputInvalidVersion,
    SEShapingInputMissingName,
)
from hscaffold.model.engine.orchestrator.run.shaping.input.input import ShapingInput

HASH = "sha256:" + "0123456789abcdef" * 4
PACK_KINDS = ("workflow-pack", "agent-pack", "catalogue")
FILE_KINDS = ("override", "personal-variant")
EXCEPTIONS: Dict[str, Type[SEInvalidShapingInputException]] = {
    "kind": SEShapingInputInvalidKind,
    "name": SEShapingInputInvalidName,
    "version": SEShapingInputInvalidVersion,
    "hash": SEShapingInputInvalidHash,
    "path": SEShapingInputInvalidPath,
}


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "kind": "agent-pack",
        "name": "core",
        "version": "1.2.0",
        "hash": HASH,
        "path": "packs/core/pack.yaml",
    }
    data.update(changes)
    return data


class TestShapingInput:
    def test_defaults(self) -> None:
        shaping_input = ShapingInput.model_validate({"kind": "override"})
        assert shaping_input.kind is ShapingInputKind.OVERRIDE
        assert shaping_input.name is None
        assert shaping_input.version is None
        assert shaping_input.hash is None
        assert shaping_input.path is None

    def test_the_kind_is_required(self) -> None:
        with pytest.raises(ValidationError):
            ShapingInput.model_validate({})

    def test_full_valid_construction(self) -> None:
        shaping_input = ShapingInput.model_validate(a_data())
        assert shaping_input.kind is ShapingInputKind.AGENT_PACK
        assert shaping_input.name == "core"
        assert shaping_input.version == "1.2.0"
        assert shaping_input.hash == HASH
        assert shaping_input.path == "packs/core/pack.yaml"

    @pytest.mark.parametrize("kind", list(ShapingInputKind))
    def test_a_kind_is_taken_as_a_member_or_as_its_value(self, kind: ShapingInputKind) -> None:
        assert ShapingInput.model_validate(a_data(kind=kind)).kind is kind
        assert ShapingInput.model_validate(a_data(kind=kind.value)).kind is kind

    @pytest.mark.parametrize("key", ["name", "version", "hash", "path"])
    def test_none_becomes_the_default(self, key: str) -> None:
        shaping_input = ShapingInput.model_validate(a_data(kind="override", **{key: None}))
        assert getattr(shaping_input, key) is None

    def test_a_kind_of_none_is_refused(self) -> None:
        with pytest.raises(SEShapingInputInvalidKind):
            ShapingInput.model_validate(a_data(kind=None))

    @pytest.mark.parametrize("key", ["name", "version", "path"])
    def test_a_value_is_stripped(self, key: str) -> None:
        assert getattr(ShapingInput.model_validate(a_data(**{key: "  value  "})), key) == "value"

    @pytest.mark.parametrize(
        ("key", "bad"),
        [
            ("kind", "pack"),
            ("kind", "agent_pack"),
            ("kind", 3),
            ("name", 3),
            ("name", ""),
            ("name", "   "),
            ("version", 1.2),
            ("version", True),
            ("version", ""),
            ("version", "   "),
            ("hash", 3),
            ("hash", ""),
            ("hash", "a" * 64),
            ("hash", "sha256:" + "a" * 63),
            ("hash", "sha256:" + "a" * 65),
            ("hash", "sha256:" + "A" * 64),
            ("hash", "sha1:" + "a" * 64),
            ("path", 3),
            ("path", ""),
            ("path", "   "),
            ("path", "packs\\core\\pack.yaml"),
        ],
    )
    def test_rejects_bad_values(self, key: str, bad: JsonValue) -> None:
        with pytest.raises(EXCEPTIONS[key]):
            ShapingInput.model_validate(a_data(**{key: bad}))

    @pytest.mark.parametrize("kind", PACK_KINDS)
    def test_a_pack_without_a_name_is_refused(self, kind: str) -> None:
        with pytest.raises(SEShapingInputMissingName):
            ShapingInput.model_validate({"kind": kind, "version": "1.0.0", "hash": HASH})

    @pytest.mark.parametrize("kind", FILE_KINDS)
    def test_a_file_input_needs_no_name(self, kind: str) -> None:
        assert ShapingInput.model_validate({"kind": kind, "path": "a.md", "hash": HASH}).name is None

    @pytest.mark.parametrize("key", ["colour", "content"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(ValidationError):
            ShapingInput.model_validate(a_data(**{key: "red"}))

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            ShapingInput.model_validate(a_data()).name = "other"

    @pytest.mark.parametrize("kind", PACK_KINDS)
    def test_the_key_of_a_pack_names_its_name_version_and_hash(self, kind: str) -> None:
        assert ShapingInput.model_validate(a_data(kind=kind)).key == f"core@1.2.0 {HASH}"

    @pytest.mark.parametrize("kind", FILE_KINDS)
    def test_the_key_of_a_file_input_names_its_path_and_hash(self, kind: str) -> None:
        assert ShapingInput.model_validate(a_data(kind=kind)).key == f"packs/core/pack.yaml {HASH}"

    @pytest.mark.parametrize(
        ("changes", "key"),
        [
            ({"version": None}, f"core@not known {HASH}"),
            ({"hash": None}, "core@1.2.0 not known"),
            ({"version": None, "hash": None}, "core@not known not known"),
            ({"kind": "override", "path": None}, f"not known {HASH}"),
            ({"kind": "override", "hash": None}, "packs/core/pack.yaml not known"),
            ({"kind": "personal-variant", "path": None, "hash": None}, "not known not known"),
        ],
    )
    def test_a_missing_part_of_the_key_reads_not_known(self, changes: Dict[str, JsonValue], key: str) -> None:
        assert ShapingInput.model_validate(a_data(**changes)).key == key

    def test_the_constants_are_declared(self) -> None:
        assert ShapingInput.NOT_KNOWN == "not known"
        assert ShapingInput.HASH_PATTERN == r"^sha256:[0-9a-f]{64}$"
        assert ShapingInput.PACK_KINDS == (
            ShapingInputKind.WORKFLOW_PACK,
            ShapingInputKind.AGENT_PACK,
            ShapingInputKind.CATALOGUE,
        )

    @pytest.mark.parametrize("exception", [*EXCEPTIONS.values(), SEShapingInputMissingName])
    def test_each_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidShapingInputException)
        assert issubclass(SEInvalidShapingInputException, SEInvalidModelException)

    def test_an_exception_exposes_its_cause_and_action(self) -> None:
        with pytest.raises(SEShapingInputInvalidHash) as caught:
            ShapingInput.model_validate(a_data(hash="abc"))
        assert caught.value.cause
        assert caught.value.action

    def test_round_trip(self) -> None:
        shaping_input = ShapingInput.model_validate(a_data())
        dumped = shaping_input.model_dump(mode="json")
        assert dumped == a_data()
        assert ShapingInput.model_validate(dumped) == shaping_input
