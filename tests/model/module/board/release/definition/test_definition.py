from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.release.definition.definition import ReleaseDefinition
from hscaffold.model.module.board.release.definition.enums import ReleaseStepKind
from hscaffold.model.module.board.release.definition.exception import (
    SEInvalidReleaseDefinitionException,
    SEReleaseDefinitionInvalidArtefacts,
    SEReleaseDefinitionInvalidLine,
    SEReleaseDefinitionInvalidName,
    SEReleaseDefinitionInvalidStep,
    SEReleaseDefinitionInvalidStepKind,
    SEReleaseDefinitionInvalidVersion,
    SEReleaseDefinitionMixedStep,
)

REQUIRED = ["version", "name", "step_kind", "step", "line"]


def the_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "version": "1.0.0",
        "name": "First release",
        "step_kind": "phase",
        "step": ["P1"],
        "line": 4,
    }
    data.update(changes)
    return data


def a_definition(**changes: JsonValue) -> ReleaseDefinition:
    return ReleaseDefinition.model_validate(the_data(**changes))


class TestReleaseDefinition:
    def test_defaults(self) -> None:
        assert a_definition().artefacts == []
        assert ReleaseDefinition.VERSION_PATTERN == r"^\d+\.\d+\.\d+$"
        assert ReleaseDefinition.ID_PATTERN == r"^(P\d+|E\d+\.\d+|T\d+\.\d{2})$"
        assert ReleaseDefinition.LINE_MIN == 1
        assert ReleaseDefinition.ALL == "all"
        assert ReleaseDefinition.NONE == "none"

    @pytest.mark.parametrize("field", REQUIRED)
    def test_a_missing_required_field_is_refused(self, field: str) -> None:
        data = the_data()
        del data[field]
        with pytest.raises((SEInvalidReleaseDefinitionException, ValidationError)):
            ReleaseDefinition.model_validate(data)

    def test_full_valid_construction(self) -> None:
        definition = ReleaseDefinition(
            version=" 1.2.3 ",
            name=" First release ",
            step_kind=ReleaseStepKind.TICKETS,
            step=["T10.01", "T2.01"],
            artefacts=[" wheel ", "image"],
            line=7,
        )
        assert definition.version == "1.2.3"
        assert definition.name == "First release"
        assert definition.step_kind is ReleaseStepKind.TICKETS
        assert definition.step == ["T10.01", "T2.01"]
        assert definition.artefacts == ["wheel", "image"]
        assert definition.line == 7

    def test_none_becomes_the_default(self) -> None:
        assert a_definition(artefacts=None).artefacts == []

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("version", SEReleaseDefinitionInvalidVersion),
            ("name", SEReleaseDefinitionInvalidName),
            ("step_kind", SEReleaseDefinitionInvalidStepKind),
            ("step", SEReleaseDefinitionInvalidStep),
            ("line", SEReleaseDefinitionInvalidLine),
        ],
    )
    def test_a_required_field_set_to_none_is_refused(
        self, field: str, exception: Type[SEInvalidModelException]
    ) -> None:
        with pytest.raises(exception):
            a_definition(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("version", "", SEReleaseDefinitionInvalidVersion),
            ("version", "   ", SEReleaseDefinitionInvalidVersion),
            ("version", "1.0", SEReleaseDefinitionInvalidVersion),
            ("version", "v1.0.0", SEReleaseDefinitionInvalidVersion),
            ("version", "1.0.0.0", SEReleaseDefinitionInvalidVersion),
            ("version", "1.0.0-rc1", SEReleaseDefinitionInvalidVersion),
            ("version", 1, SEReleaseDefinitionInvalidVersion),
            ("version", True, SEReleaseDefinitionInvalidVersion),
            ("name", "", SEReleaseDefinitionInvalidName),
            ("name", "   ", SEReleaseDefinitionInvalidName),
            ("name", 3, SEReleaseDefinitionInvalidName),
            ("name", True, SEReleaseDefinitionInvalidName),
            ("step_kind", "sprint", SEReleaseDefinitionInvalidStepKind),
            ("step_kind", "", SEReleaseDefinitionInvalidStepKind),
            ("step_kind", 3, SEReleaseDefinitionInvalidStepKind),
            ("step", [], SEReleaseDefinitionInvalidStep),
            ("step", "P1", SEReleaseDefinitionInvalidStep),
            ("step", [""], SEReleaseDefinitionInvalidStep),
            ("step", ["X1"], SEReleaseDefinitionInvalidStep),
            ("step", ["T1.1"], SEReleaseDefinitionInvalidStep),
            ("step", ["E1"], SEReleaseDefinitionInvalidStep),
            ("step", [1], SEReleaseDefinitionInvalidStep),
            ("step", [True], SEReleaseDefinitionInvalidStep),
            ("step", ["P1", "P1"], SEReleaseDefinitionInvalidStep),
            ("artefacts", "all", SEReleaseDefinitionInvalidArtefacts),
            ("artefacts", [""], SEReleaseDefinitionInvalidArtefacts),
            ("artefacts", ["  "], SEReleaseDefinitionInvalidArtefacts),
            ("artefacts", [3], SEReleaseDefinitionInvalidArtefacts),
            ("artefacts", [True], SEReleaseDefinitionInvalidArtefacts),
            ("artefacts", ["wheel", "wheel"], SEReleaseDefinitionInvalidArtefacts),
            ("line", 0, SEReleaseDefinitionInvalidLine),
            ("line", -1, SEReleaseDefinitionInvalidLine),
            ("line", True, SEReleaseDefinitionInvalidLine),
            ("line", "4", SEReleaseDefinitionInvalidLine),
            ("line", 1.5, SEReleaseDefinitionInvalidLine),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_definition(**{field: bad})

    @pytest.mark.parametrize("artefacts", [["all"], ["none"]])
    def test_all_and_none_are_kept_as_written(self, artefacts: List[JsonValue]) -> None:
        assert a_definition(artefacts=artefacts).artefacts == artefacts

    @pytest.mark.parametrize(
        ("step_kind", "step"),
        [
            ("phase", ["P1"]),
            ("phase", ["P10"]),
            ("epic", ["E9.1"]),
            ("tickets", ["T9.64"]),
            ("tickets", ["T9.64", "T10.01"]),
        ],
    )
    def test_a_step_that_matches_its_kind_is_accepted(self, step_kind: str, step: List[JsonValue]) -> None:
        definition = a_definition(step_kind=step_kind, step=step)
        assert definition.step_kind is ReleaseStepKind(step_kind)
        assert definition.step == step

    @pytest.mark.parametrize(
        ("step_kind", "step"),
        [
            ("phase", ["P1", "P2"]),
            ("phase", ["E1.1"]),
            ("phase", ["T1.01"]),
            ("epic", ["E1.1", "E1.2"]),
            ("epic", ["P1"]),
            ("epic", ["T1.01"]),
            ("tickets", ["P1"]),
            ("tickets", ["E1.1"]),
            ("tickets", ["T1.01", "P1"]),
        ],
    )
    def test_a_step_that_mixes_kinds_is_refused(self, step_kind: str, step: List[JsonValue]) -> None:
        with pytest.raises(SEReleaseDefinitionMixedStep):
            a_definition(step_kind=step_kind, step=step)

    def test_the_tag_is_the_version_after_a_v(self) -> None:
        assert a_definition().tag == "v1.0.0"

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_definition(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_definition().line = 5

    @pytest.mark.parametrize(
        "exception",
        [
            SEReleaseDefinitionInvalidArtefacts,
            SEReleaseDefinitionInvalidLine,
            SEReleaseDefinitionInvalidName,
            SEReleaseDefinitionInvalidStep,
            SEReleaseDefinitionInvalidStepKind,
            SEReleaseDefinitionInvalidVersion,
            SEReleaseDefinitionMixedStep,
        ],
    )
    def test_each_definition_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidReleaseDefinitionException)
        assert issubclass(SEInvalidReleaseDefinitionException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        definition = a_definition(artefacts=["wheel"])
        assert ReleaseDefinition.model_validate(definition.model_dump(mode="json")) == definition
        assert ReleaseDefinition.model_validate_json(definition.model_dump_json()) == definition
