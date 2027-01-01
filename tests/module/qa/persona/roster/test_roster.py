from __future__ import annotations

from typing import Dict, List, Sequence, Union

import pytest
from pydantic import JsonValue

from hscaffold.model.module.qa.enums import Surface
from hscaffold.model.module.qa.persona.answer.record.record import PersonaRecord
from hscaffold.model.module.qa.persona.enums import PersonaKind, PersonaSkill, PersonaStatus
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.module.qa.persona.roster.roster import PersonaRoster


class TestPersonaRoster:
    KNOWN_IDS = ["U03", "UC-F8-01", "F08"]

    @staticmethod
    def _record(**changes: Union[str, Sequence[str], None]) -> PersonaRecord:
        record: Dict[str, JsonValue] = {
            "id": "field-technician",
            "spec-name": "Field technician",
            "spec-refs": ["U03"],
            "kind": "direct",
            "surfaces": ["gui"],
            "skill": "intermediate",
            "status": "draft",
        }
        for key, change in changes.items():
            if change is None or isinstance(change, str):
                record[key] = change
            else:
                record[key] = list(change)
        return PersonaRecord.model_validate({key: value for key, value in record.items() if value is not None})

    @staticmethod
    def _persona(
        persona_id: str = "field-technician",
        spec_name: str = "Field technician",
        status: PersonaStatus = PersonaStatus.DRAFT,
    ) -> QaPersona:
        return QaPersona(
            id=persona_id,
            spec_name=spec_name,
            spec_refs=["U03"],
            kind=PersonaKind.DIRECT,
            surfaces=[Surface.GUI],
            skill=PersonaSkill.INTERMEDIATE,
            status=status,
        )

    def _roster(self) -> PersonaRoster:
        return PersonaRoster(self.KNOWN_IDS)

    def test_a_valid_record_passes(self) -> None:
        personas, refusals = self._roster().validate([self._record()])

        assert [persona.id for persona in personas] == ["field-technician"]
        assert refusals == []

    def test_a_record_citing_an_unknown_id_is_refused_and_the_others_are_kept(self) -> None:
        records = [
            self._record(),
            self._record(id="ghost", **{"spec-name": "Ghost", "spec-refs": ["UC-X9-99"]}),
            self._record(id="clerk", **{"spec-name": "Clerk"}),
        ]

        personas, refusals = self._roster().validate(records)

        assert [persona.id for persona in personas] == ["field-technician", "clerk"]
        assert len(refusals) == 1
        assert "ghost" in refusals[0]
        assert "UC-X9-99" in refusals[0]

    def test_a_record_with_no_spec_refs_is_refused(self) -> None:
        personas, refusals = self._roster().validate([self._record(**{"spec-refs": []})])

        assert personas == []
        assert len(refusals) == 1
        assert "field-technician" in refusals[0]

    def test_a_record_with_no_id_is_named_by_its_spec_name(self) -> None:
        personas, refusals = self._roster().validate([self._record(id=None, **{"spec-refs": []})])

        assert personas == []
        assert "Field technician" in refusals[0]

    def test_a_record_with_neither_id_nor_spec_name_is_named_by_its_position(self) -> None:
        records = [self._record(), self._record(id=None, **{"spec-name": None, "spec-refs": []})]

        personas, refusals = self._roster().validate(records)

        assert len(personas) == 1
        assert len(refusals) == 1
        assert "#2" in refusals[0]

    @pytest.mark.parametrize("record", ["a persona", 3, None, ["id"]])
    def test_a_record_that_is_not_a_mapping_is_refused(self, record: JsonValue) -> None:
        personas, refusals = self._roster().validate([record])  # type: ignore[list-item]

        assert personas == []
        assert len(refusals) == 1

    def test_a_record_with_an_unknown_key_is_refused_and_the_key_is_named(self) -> None:
        records = [self._record(colour="blue"), self._record(id="clerk", **{"spec-name": "Clerk"})]

        personas, refusals = self._roster().validate(records)

        assert [persona.id for persona in personas] == ["clerk"]
        assert len(refusals) == 1
        assert "colour: Extra inputs are not permitted" in refusals[0]

    def test_a_duplicate_id_is_refused(self) -> None:
        records = [self._record(), self._record(**{"spec-name": "Another technician"})]

        personas, refusals = self._roster().validate(records)

        assert [persona.spec_name for persona in personas] == ["Field technician"]
        assert len(refusals) == 1
        assert "field-technician" in refusals[0]

    def test_validate_never_raises_on_a_batch_of_bad_records(self) -> None:
        records: List[Union[int, PersonaRecord, None]] = [
            None,
            1,
            PersonaRecord(),
            PersonaRecord.model_validate({"id": 4}),
            self._record(kind="alien"),
            self._record(),
        ]

        personas, refusals = self._roster().validate(records)  # type: ignore[arg-type]

        assert len(personas) == 1
        assert len(refusals) == 5

    def test_new_personas_are_added_and_written_as_draft_even_if_approved(self) -> None:
        drawn = [self._persona(status=PersonaStatus.APPROVED)]

        written, added, retired = self._roster().merge(drawn, [])

        assert [persona.status for persona in written] == [PersonaStatus.DRAFT]
        assert added == ["field-technician"]
        assert retired == []

    def test_a_drawn_persona_with_the_same_spec_name_keeps_the_previous_id(self) -> None:
        previous = [self._persona("old-technician", "Field technician")]
        drawn = [self._persona("new-technician", "  FIELD technician ")]

        written, added, retired = self._roster().merge(drawn, previous)

        assert [persona.id for persona in written] == ["old-technician"]
        assert added == []
        assert retired == []

    def test_a_previous_approved_persona_stays_approved(self) -> None:
        previous = [self._persona(status=PersonaStatus.APPROVED)]
        drawn = [self._persona(status=PersonaStatus.DRAFT)]

        written, _, _ = self._roster().merge(drawn, previous)

        assert [persona.status for persona in written] == [PersonaStatus.APPROVED]

    def test_a_previous_persona_no_longer_drawn_is_retired_and_listed(self) -> None:
        previous = [self._persona("clerk", "Clerk", PersonaStatus.APPROVED), self._persona()]
        drawn = [self._persona()]

        written, added, retired = self._roster().merge(drawn, previous)

        statuses = {persona.id: persona.status for persona in written}
        assert statuses == {"clerk": PersonaStatus.RETIRED, "field-technician": PersonaStatus.DRAFT}
        assert added == []
        assert retired == ["clerk"]

    def test_an_already_retired_persona_is_not_listed_again(self) -> None:
        previous = [self._persona("clerk", "Clerk", PersonaStatus.RETIRED)]

        written, _, retired = self._roster().merge([], previous)

        assert [persona.status for persona in written] == [PersonaStatus.RETIRED]
        assert retired == []

    def test_the_personas_are_sorted_by_id_and_added_and_retired_are_sorted(self) -> None:
        previous = [self._persona("zed", "Zed"), self._persona("amy", "Amy"), self._persona("kim", "Kim")]
        drawn = [self._persona("yan", "Yan"), self._persona("bob", "Bob"), self._persona("kim", "Kim")]

        written, added, retired = self._roster().merge(drawn, previous)

        assert [persona.id for persona in written] == ["amy", "bob", "kim", "yan", "zed"]
        assert added == ["bob", "yan"]
        assert retired == ["amy", "zed"]

    def test_merge_does_not_mutate_its_inputs(self) -> None:
        drawn = [self._persona(status=PersonaStatus.APPROVED)]

        self._roster().merge(drawn, [])

        assert drawn[0].status == PersonaStatus.APPROVED
