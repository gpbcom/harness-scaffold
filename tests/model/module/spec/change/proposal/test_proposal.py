from __future__ import annotations

# Standard library imports
from datetime import date
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.module.spec.change.enums import SpecChangeState
from hscaffold.model.module.spec.change.item.item import SpecChangeItem
from hscaffold.model.module.spec.change.proposal.exception import (
    SEInvalidSpecChangeProposalException,
    SESpecChangeProposalDuplicateId,
    SESpecChangeProposalInvalidAdded,
    SESpecChangeProposalInvalidBase,
    SESpecChangeProposalInvalidMergedAt,
    SESpecChangeProposalInvalidModified,
    SESpecChangeProposalInvalidRemoved,
    SESpecChangeProposalInvalidState,
    SESpecChangeProposalInvalidTicket,
    SESpecChangeProposalNoItem,
)
from hscaffold.model.module.spec.change.proposal.proposal import SpecChangeProposal
from hscaffold.module.spec.change.proposal.file import SpecChangeProposalFile

DIGEST = "sha256:" + "a" * 64


def an_item(item_id: str) -> Dict[str, JsonValue]:
    return {"id": item_id, "text": f"# 📏 {item_id} A title\n\nBody."}


def a_proposal(**changes: JsonValue) -> SpecChangeProposal:
    data: Dict[str, JsonValue] = {"ticket": "T3.37", "added": [an_item("BR-F4-12")]}
    data.update(changes)
    return SpecChangeProposal.model_validate(data)


class TestSpecChangeProposal:
    def test_defaults(self) -> None:
        assert SpecChangeProposal.TICKET_PATTERN == r"^T\d+\.\d{2}$"
        with pytest.raises(ValidationError):
            SpecChangeProposal.model_validate({"added": [an_item("BR-F4-12")]})
        proposal = a_proposal()
        assert proposal.modified == []
        assert proposal.removed == []
        assert proposal.state is SpecChangeState.OPEN
        assert proposal.merged_at is None
        assert proposal.base == []

    def test_full_valid_construction(self) -> None:
        proposal = a_proposal(
            modified=[an_item("UC-F4-03")],
            removed=["BR-F4-99"],
            state="merged",
            merged_at="2026-12-11",
            base={"UC-F4-03": DIGEST},
        )
        assert proposal.ticket == "T3.37"
        assert proposal.added == [SpecChangeItem.model_validate(an_item("BR-F4-12"))]
        assert [item.id for item in proposal.modified] == ["UC-F4-03"]
        assert proposal.removed == ["BR-F4-99"]
        assert proposal.state is SpecChangeState.MERGED
        assert proposal.merged_at == date(2026, 12, 11)
        assert proposal.base == [TextEntry(key="UC-F4-03", value=DIGEST)]

    def test_none_becomes_the_default(self) -> None:
        proposal = a_proposal(modified=None, removed=None, state=None, merged_at=None, base=None)
        assert proposal.modified == []
        assert proposal.removed == []
        assert proposal.state is SpecChangeState.OPEN
        assert proposal.merged_at is None
        assert proposal.base == []
        assert a_proposal(added=None, removed=["BR-F4-99"]).added == []

    def test_a_none_ticket_is_refused(self) -> None:
        with pytest.raises(SESpecChangeProposalInvalidTicket):
            a_proposal(ticket=None)

    @pytest.mark.parametrize(
        ("changes", "exception"),
        [
            ({"ticket": "T3.7"}, SESpecChangeProposalInvalidTicket),
            ({"ticket": "t3.37"}, SESpecChangeProposalInvalidTicket),
            ({"ticket": "T3.370"}, SESpecChangeProposalInvalidTicket),
            ({"ticket": ""}, SESpecChangeProposalInvalidTicket),
            ({"ticket": 3}, SESpecChangeProposalInvalidTicket),
            ({"added": "BR-F4-12"}, SESpecChangeProposalInvalidAdded),
            ({"added": [5]}, SESpecChangeProposalInvalidAdded),
            ({"modified": "BR-F4-12"}, SESpecChangeProposalInvalidModified),
            ({"modified": [5]}, SESpecChangeProposalInvalidModified),
            ({"removed": "BR-F4-99"}, SESpecChangeProposalInvalidRemoved),
            ({"removed": ["br-f4-99"]}, SESpecChangeProposalInvalidRemoved),
            ({"removed": [""]}, SESpecChangeProposalInvalidRemoved),
            ({"removed": [7]}, SESpecChangeProposalInvalidRemoved),
            ({"state": "closed"}, SESpecChangeProposalInvalidState),
            ({"state": ""}, SESpecChangeProposalInvalidState),
            ({"state": 3}, SESpecChangeProposalInvalidState),
            ({"merged_at": "not a date"}, SESpecChangeProposalInvalidMergedAt),
            ({"merged_at": 5}, SESpecChangeProposalInvalidMergedAt),
            ({"merged_at": True}, SESpecChangeProposalInvalidMergedAt),
            ({"base": {"BR-F4-12": ""}}, SESpecChangeProposalInvalidBase),
            ({"base": {"": DIGEST}}, SESpecChangeProposalInvalidBase),
            ({"base": {"BR-F4-12": 5}}, SESpecChangeProposalInvalidBase),
            ({"base": ["BR-F4-12"]}, SESpecChangeProposalInvalidBase),
            ({"base": 5}, SESpecChangeProposalInvalidBase),
            ({"base": [5]}, SESpecChangeProposalInvalidBase),
            ({"base": [{"key": "", "value": DIGEST}]}, SESpecChangeProposalInvalidBase),
            ({"base": [{"key": "BR-F4-12", "value": ""}]}, SESpecChangeProposalInvalidBase),
            (
                {"base": [{"key": "BR-F4-12", "value": DIGEST}, {"key": "BR-F4-12", "value": DIGEST}]},
                SESpecChangeProposalInvalidBase,
            ),
            ({"added": [], "removed": []}, SESpecChangeProposalNoItem),
            (
                {"added": [], "modified": [an_item("BR-F4-12")], "removed": ["BR-F4-12"]},
                SESpecChangeProposalDuplicateId,
            ),
            ({"modified": [an_item("BR-F4-12")]}, SESpecChangeProposalDuplicateId),
            ({"added": [an_item("BR-F4-12"), an_item("BR-F4-12")]}, SESpecChangeProposalDuplicateId),
            ({"removed": ["BR-F4-99", "BR-F4-99"]}, SESpecChangeProposalDuplicateId),
            ({"removed": ["BR-F4-12"]}, SESpecChangeProposalDuplicateId),
            ({"state": "merged"}, SESpecChangeProposalInvalidMergedAt),
            ({"state": "archived"}, SESpecChangeProposalInvalidMergedAt),
            ({"state": "open", "merged_at": "2026-12-11"}, SESpecChangeProposalInvalidMergedAt),
        ],
    )
    def test_rejects_bad_values(self, changes: Dict[str, JsonValue], exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_proposal(**changes)

    def test_a_proposal_with_no_item_at_all_is_refused(self) -> None:
        with pytest.raises(SESpecChangeProposalNoItem):
            SpecChangeProposal.model_validate({"ticket": "T3.37"})

    @pytest.mark.parametrize(
        "changes",
        [{"removed": ["BR-F4-99"], "added": []}, {"modified": [an_item("UC-F4-03")], "added": []}],
        ids=["removed-only", "modified-only"],
    )
    def test_one_list_alone_is_enough(self, changes: Dict[str, JsonValue]) -> None:
        assert a_proposal(**changes).state is SpecChangeState.OPEN

    @pytest.mark.parametrize("state", ["merged", "archived"])
    def test_a_merged_or_archived_proposal_with_its_date_is_accepted(self, state: str) -> None:
        proposal = a_proposal(state=state, merged_at="2026-12-11")
        assert proposal.state == state
        assert proposal.merged_at == date(2026, 12, 11)

    def test_the_base_of_a_mapping_is_stripped_and_kept_in_its_order(self) -> None:
        proposal = a_proposal(base={" UC-F4-03 ": f" {DIGEST} ", "BR-F4-99": DIGEST})

        assert proposal.base == [TextEntry(key="UC-F4-03", value=DIGEST), TextEntry(key="BR-F4-99", value=DIGEST)]

    def test_the_base_is_accepted_as_entries_or_their_mappings(self) -> None:
        entry = TextEntry(key="UC-F4-03", value=DIGEST)
        data = {
            "ticket": "T3.37",
            "removed": ["BR-F4-99"],
            "base": [entry, {"key": "BR-F4-99", "value": DIGEST}],
        }

        proposal = SpecChangeProposal.model_validate(data)

        assert proposal.base == [entry, TextEntry(key="BR-F4-99", value=DIGEST)]
        assert proposal.model_dump()["base"] == {"UC-F4-03": DIGEST, "BR-F4-99": DIGEST}

    def test_a_proposal_file_is_read_and_dumped_back_unchanged(self) -> None:
        text = (
            "# Change proposal T3.37\n\n- ticket: T3.37\n- state: open\n\n"
            "## Added\n\n| ID | Text |\n| --- | --- |\n\n"
            "## Modified\n\n| ID | Text |\n| --- | --- |\n\n"
            "## Removed\n\n| ID | Reason |\n| --- | --- |\n| BR-F4-99 | Withdrawn. |\n\n"
            f"## Base\n\n| ID | Digest |\n| --- | --- |\n| UC-F4-03 | {DIGEST} |\n| BR-F4-99 | {DIGEST} |\n"
        )

        proposal = SpecChangeProposalFile().parse(text, "proposal.md")
        dumped = proposal.model_dump(mode="json", by_alias=True)

        assert [entry.key for entry in proposal.base] == ["UC-F4-03", "BR-F4-99"]
        assert list(dumped["base"].items()) == [("UC-F4-03", DIGEST), ("BR-F4-99", DIGEST)]
        assert dumped["removed"] == ["BR-F4-99"]
        assert SpecChangeProposal.model_validate(dumped) == proposal
        assert SpecChangeProposal.model_validate_json(proposal.model_dump_json()).model_dump_json() == (
            proposal.model_dump_json()
        )

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_proposal(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_proposal().state = SpecChangeState.MERGED

    @pytest.mark.parametrize(
        "exception",
        [
            SESpecChangeProposalDuplicateId,
            SESpecChangeProposalInvalidAdded,
            SESpecChangeProposalInvalidBase,
            SESpecChangeProposalInvalidMergedAt,
            SESpecChangeProposalInvalidModified,
            SESpecChangeProposalInvalidRemoved,
            SESpecChangeProposalInvalidState,
            SESpecChangeProposalInvalidTicket,
            SESpecChangeProposalNoItem,
        ],
    )
    def test_each_proposal_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidSpecChangeProposalException)
        assert issubclass(SEInvalidSpecChangeProposalException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        proposal = a_proposal(
            modified=[an_item("UC-F4-03")],
            removed=["BR-F4-99"],
            state="merged",
            merged_at="2026-12-11",
            base={"UC-F4-03": DIGEST},
        )
        assert SpecChangeProposal.model_validate(proposal.model_dump()) == proposal
        assert SpecChangeProposal.model_validate_json(proposal.model_dump_json()) == proposal
