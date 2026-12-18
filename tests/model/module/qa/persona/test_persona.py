from __future__ import annotations

# Standard library imports
from typing import Dict, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.enums import Surface
from hscaffold.model.module.qa.persona.device.device import PersonaDevice
from hscaffold.model.module.qa.persona.enums import PersonaKind, PersonaPriority, PersonaSkill, PersonaStatus
from hscaffold.model.module.qa.persona.exception import (
    SEInvalidQaPersonaException,
    SEQaPersonaInvalidDevice,
    SEQaPersonaInvalidHabits,
    SEQaPersonaInvalidId,
    SEQaPersonaInvalidKind,
    SEQaPersonaInvalidLanguage,
    SEQaPersonaInvalidNeverDoes,
    SEQaPersonaInvalidPriority,
    SEQaPersonaInvalidSkill,
    SEQaPersonaInvalidSpecName,
    SEQaPersonaInvalidSpecRefs,
    SEQaPersonaInvalidStatus,
    SEQaPersonaInvalidSurfaces,
    SEQaPersonaInvalidVocabulary,
    SEQaPersonaUnknownSpecRef,
)
from hscaffold.model.module.qa.persona.persona import QaPersona


def persona_data() -> Dict[str, JsonValue]:
    return {
        "id": "field-technician",
        "spec-name": "Field technician",
        "spec-refs": ["U03", "UC-A1-04"],
        "kind": "direct",
        "surfaces": ["gui"],
        "skill": "intermediate",
        "status": "approved",
    }


def a_persona(**changes: JsonValue) -> QaPersona:
    data = persona_data()
    data.update({key.replace("_", "-"): value for key, value in changes.items()})
    return QaPersona.model_validate(data)


REQUIRED = ["id", "spec-name", "spec-refs", "kind", "surfaces", "skill", "status"]
OPTIONAL = ["language", "device", "vocabulary", "never-does", "habits", "priority"]


class TestQaPersona:
    def test_defaults(self) -> None:
        persona = a_persona()
        assert persona.language is None
        assert persona.device is None
        assert persona.vocabulary == []
        assert persona.never_does == []
        assert persona.habits == []
        assert persona.priority is None

    def test_full_valid_construction(self) -> None:
        persona = a_persona(
            language="en-GB",
            device={"viewport": [1366, 768]},
            vocabulary=["work order"],
            never_does=["use the console"],
            habits=["keyboard first"],
            priority="pilot",
        )
        assert persona.id == "field-technician"
        assert persona.spec_name == "Field technician"
        assert persona.spec_refs == ["U03", "UC-A1-04"]
        assert persona.kind is PersonaKind.DIRECT
        assert persona.surfaces == [Surface.GUI]
        assert persona.skill is PersonaSkill.INTERMEDIATE
        assert persona.language == "en-GB"
        assert persona.device == PersonaDevice(viewport=(1366, 768))
        assert persona.vocabulary == ["work order"]
        assert persona.never_does == ["use the console"]
        assert persona.habits == ["keyboard first"]
        assert persona.priority is PersonaPriority.PILOT
        assert persona.status is PersonaStatus.APPROVED

    def test_a_key_is_read_by_field_name_too(self) -> None:
        data = persona_data()
        data["spec_name"] = data.pop("spec-name")
        assert QaPersona.model_validate(data).spec_name == "Field technician"

    @pytest.mark.parametrize("field", OPTIONAL)
    def test_none_becomes_the_default(self, field: str) -> None:
        default = QaPersona.model_validate(persona_data())
        persona = a_persona(**{field: None})
        assert getattr(persona, field.replace("-", "_")) == getattr(default, field.replace("-", "_"))

    @pytest.mark.parametrize("field", REQUIRED)
    def test_a_missing_required_key_is_located_at_its_key(self, field: str) -> None:
        data = persona_data()
        del data[field]
        with pytest.raises(ValidationError) as caught:
            QaPersona.model_validate(data)
        assert field in [error["loc"][0] for error in caught.value.errors()]

    @pytest.mark.parametrize("field", REQUIRED)
    def test_none_for_a_required_field_is_refused(self, field: str) -> None:
        with pytest.raises(SEInvalidQaPersonaException):
            a_persona(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("id", "", SEQaPersonaInvalidId),
            ("id", "Field Technician", SEQaPersonaInvalidId),
            ("id", "Field-Technician", SEQaPersonaInvalidId),
            ("id", "field_technician", SEQaPersonaInvalidId),
            ("id", "-field", SEQaPersonaInvalidId),
            ("id", 3, SEQaPersonaInvalidId),
            ("spec-name", "", SEQaPersonaInvalidSpecName),
            ("spec-name", "   ", SEQaPersonaInvalidSpecName),
            ("spec-name", 3, SEQaPersonaInvalidSpecName),
            ("spec-refs", [], SEQaPersonaInvalidSpecRefs),
            ("spec-refs", ["U03", "U03"], SEQaPersonaInvalidSpecRefs),
            ("spec-refs", ["u 03"], SEQaPersonaInvalidSpecRefs),
            ("spec-refs", [""], SEQaPersonaInvalidSpecRefs),
            ("spec-refs", [3], SEQaPersonaInvalidSpecRefs),
            ("spec-refs", "U03", SEQaPersonaInvalidSpecRefs),
            ("kind", "both", SEQaPersonaInvalidKind),
            ("kind", 3, SEQaPersonaInvalidKind),
            ("surfaces", [], SEQaPersonaInvalidSurfaces),
            ("surfaces", ["gui", "gui"], SEQaPersonaInvalidSurfaces),
            ("surfaces", ["tui"], SEQaPersonaInvalidSurfaces),
            ("surfaces", "gui", SEQaPersonaInvalidSurfaces),
            ("skill", "master", SEQaPersonaInvalidSkill),
            ("skill", 3, SEQaPersonaInvalidSkill),
            ("language", "", SEQaPersonaInvalidLanguage),
            ("language", "english", SEQaPersonaInvalidLanguage),
            ("language", "en_GB", SEQaPersonaInvalidLanguage),
            ("language", 3, SEQaPersonaInvalidLanguage),
            ("device", "tablet", SEQaPersonaInvalidDevice),
            ("device", 3, SEQaPersonaInvalidDevice),
            ("vocabulary", [""], SEQaPersonaInvalidVocabulary),
            ("vocabulary", ["  "], SEQaPersonaInvalidVocabulary),
            ("vocabulary", [3], SEQaPersonaInvalidVocabulary),
            ("vocabulary", "word", SEQaPersonaInvalidVocabulary),
            ("never-does", [""], SEQaPersonaInvalidNeverDoes),
            ("never-does", [3], SEQaPersonaInvalidNeverDoes),
            ("never-does", "read code", SEQaPersonaInvalidNeverDoes),
            ("habits", [""], SEQaPersonaInvalidHabits),
            ("habits", [3], SEQaPersonaInvalidHabits),
            ("habits", "keyboard", SEQaPersonaInvalidHabits),
            ("priority", "first", SEQaPersonaInvalidPriority),
            ("priority", 3, SEQaPersonaInvalidPriority),
            ("status", "done", SEQaPersonaInvalidStatus),
            ("status", 3, SEQaPersonaInvalidStatus),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_persona(**{field: bad})

    def test_a_bad_device_mapping_raises_the_exception_of_the_device(self) -> None:
        with pytest.raises(SEInvalidModelException) as caught:
            a_persona(device={"viewport": [0, 0]})
        assert not isinstance(caught.value, SEQaPersonaInvalidDevice)

    def test_a_device_instance_is_accepted(self) -> None:
        device = PersonaDevice(terminal=(80, 24))
        data: Dict[str, Union[JsonValue, PersonaDevice]] = {**persona_data(), "device": device}
        assert QaPersona.model_validate(data).device == device

    def test_the_message_names_the_kebab_case_key(self) -> None:
        with pytest.raises(SEQaPersonaInvalidSpecName, match="spec-name"):
            a_persona(spec_name="")

    def test_a_persona_with_empty_spec_refs_is_refused_and_names_spec_refs(self) -> None:
        with pytest.raises(SEQaPersonaInvalidSpecRefs, match="spec-refs"):
            a_persona(spec_refs=[])

    def test_a_persona_with_no_spec_refs_key_is_located_at_spec_refs(self) -> None:
        data = persona_data()
        del data["spec-refs"]
        with pytest.raises(ValidationError) as caught:
            QaPersona.model_validate(data)
        assert [error["loc"] for error in caught.value.errors()] == [("spec-refs",)]

    def test_a_cited_id_missing_from_the_known_ids_is_refused_and_named(self) -> None:
        with pytest.raises(SEQaPersonaUnknownSpecRef, match="UC-A1-04"):
            QaPersona.model_validate(persona_data(), context={"known-ids": ["U03"]})

    def test_the_known_ids_accept_a_persona_citing_only_them(self) -> None:
        persona = QaPersona.model_validate(persona_data(), context={"known-ids": ["U03", "UC-A1-04"]})
        assert persona.spec_refs == ["U03", "UC-A1-04"]

    def test_without_a_context_the_persona_loads(self) -> None:
        assert QaPersona.model_validate(persona_data()).spec_refs == ["U03", "UC-A1-04"]

    def test_the_unknown_ref_exception_derives_from_the_model_base(self) -> None:
        assert issubclass(SEQaPersonaUnknownSpecRef, SEInvalidQaPersonaException)

    def test_the_strings_are_stripped(self) -> None:
        persona = a_persona(spec_name="  Field technician  ", vocabulary=["  work order "])
        assert persona.spec_name == "Field technician"
        assert persona.vocabulary == ["work order"]

    @pytest.mark.parametrize("language", ["en", "en-GB", "fil", "zh-Hant-TW"])
    def test_a_language_tag_is_accepted(self, language: str) -> None:
        assert a_persona(language=language).language == language

    def test_the_language_pattern_is_pinned(self) -> None:
        assert QaPersona.LANGUAGE_PATTERN == r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$"

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_persona(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_persona().id = "other"

    @pytest.mark.parametrize(
        "exception",
        [
            SEQaPersonaInvalidDevice,
            SEQaPersonaInvalidHabits,
            SEQaPersonaInvalidId,
            SEQaPersonaInvalidKind,
            SEQaPersonaInvalidLanguage,
            SEQaPersonaInvalidNeverDoes,
            SEQaPersonaInvalidPriority,
            SEQaPersonaInvalidSkill,
            SEQaPersonaInvalidSpecName,
            SEQaPersonaInvalidSpecRefs,
            SEQaPersonaInvalidStatus,
            SEQaPersonaInvalidSurfaces,
            SEQaPersonaInvalidVocabulary,
        ],
    )
    def test_each_persona_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidQaPersonaException)
        assert issubclass(SEInvalidQaPersonaException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        persona = a_persona(
            device={"terminal": [80, 24]}, priority="pilot", language="en-GB", habits=["keyboard first"]
        )
        dumped = persona.model_dump(by_alias=True)
        assert "spec-refs" in dumped
        assert QaPersona.model_validate(dumped) == persona
        assert QaPersona.model_validate_json(persona.model_dump_json(by_alias=True)) == persona
