from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.issue.enums import CustomerIssueKind
from hscaffold.model.module.board.issue.label.exception import (
    SEInvalidIssueLabelsException,
    SEIssueLabelsDuplicateLabel,
    SEIssueLabelsInvalidColour,
    SEIssueLabelsInvalidLabel,
)
from hscaffold.model.module.board.issue.label.label import IssueLabels

DEFAULTS = {
    "approval_label": "needs-maintainer-approval",
    "approval_colour": "b60205",
    "bug_label": "USER-REPORTED-BUG",
    "bug_colour": "d73a4a",
    "feature_label": "USER-FEATURE-REQUEST",
    "feature_colour": "a2eeef",
}
FULL = {
    "approval-label": " waiting ",
    "approval-colour": "#B60205",
    "bug-label": "bug-report",
    "bug-colour": "#D73A4A",
    "feature-label": "feature-request",
    "feature-colour": "A2EEEF",
}


class TestIssueLabels:
    def test_defaults(self) -> None:
        labels = IssueLabels()
        assert {field: getattr(labels, field) for field in DEFAULTS} == DEFAULTS

    def test_full_valid_construction(self) -> None:
        labels = IssueLabels.model_validate(FULL)
        assert labels.approval_label == "waiting"
        assert labels.approval_colour == "b60205"
        assert labels.bug_label == "bug-report"
        assert labels.bug_colour == "d73a4a"
        assert labels.feature_label == "feature-request"
        assert labels.feature_colour == "a2eeef"

    def test_the_fields_are_also_set_by_their_python_names(self) -> None:
        assert IssueLabels.model_validate({"bug_label": "broken"}).bug_label == "broken"

    @pytest.mark.parametrize("field", list(DEFAULTS))
    def test_none_becomes_the_default(self, field: str) -> None:
        labels = IssueLabels.model_validate({field.replace("_", "-"): None})
        assert getattr(labels, field) == DEFAULTS[field]

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("approval-label", "", SEIssueLabelsInvalidLabel),
            ("approval-label", "  ", SEIssueLabelsInvalidLabel),
            ("approval-label", 3, SEIssueLabelsInvalidLabel),
            ("bug-label", "", SEIssueLabelsInvalidLabel),
            ("bug-label", True, SEIssueLabelsInvalidLabel),
            ("feature-label", " ", SEIssueLabelsInvalidLabel),
            ("feature-label", ["a"], SEIssueLabelsInvalidLabel),
            ("approval-colour", "", SEIssueLabelsInvalidColour),
            ("approval-colour", "b6020", SEIssueLabelsInvalidColour),
            ("bug-colour", "d73a4a0", SEIssueLabelsInvalidColour),
            ("bug-colour", "##d73a4a", SEIssueLabelsInvalidColour),
            ("feature-colour", "gggggg", SEIssueLabelsInvalidColour),
            ("feature-colour", 123456, SEIssueLabelsInvalidColour),
            ("feature-colour", True, SEIssueLabelsInvalidColour),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            IssueLabels.model_validate({field: value})
        assert isinstance(raised.value, SEInvalidIssueLabelsException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidIssueLabelsException, ValidationError)):
            IssueLabels.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        labels = IssueLabels.model_validate(FULL)
        dumped = labels.model_dump(mode="json", by_alias=True)
        assert list(dumped) == list(FULL)
        assert dumped["approval-colour"] == "b60205"
        assert IssueLabels.model_validate(dumped) == labels
        assert IssueLabels.model_validate_json(labels.model_dump_json(by_alias=True)) == labels

    @pytest.mark.parametrize(("raw", "colour"), [("#B60205", "b60205"), ("B60205", "b60205"), ("#a2eeef", "a2eeef")])
    def test_a_colour_is_normalised(self, raw: str, colour: str) -> None:
        assert IssueLabels.model_validate({"approval-colour": raw}).approval_colour == colour

    @pytest.mark.parametrize("other", ["bug-label", "feature-label"])
    def test_an_approval_label_equal_to_a_kind_label_is_refused(self, other: str) -> None:
        with pytest.raises(SEIssueLabelsDuplicateLabel) as raised:
            IssueLabels.model_validate({"approval-label": "same", other: "same"})
        assert isinstance(raised.value, SEInvalidIssueLabelsException)

    def test_label_of_gives_the_label_of_each_kind(self) -> None:
        labels = IssueLabels.model_validate(FULL)
        assert labels.label_of(CustomerIssueKind.BUG) == "bug-report"
        assert labels.label_of(CustomerIssueKind.FEATURE) == "feature-request"

    def test_colour_of_gives_the_colour_of_each_kind(self) -> None:
        labels = IssueLabels.model_validate(FULL)
        assert labels.colour_of(CustomerIssueKind.BUG) == "d73a4a"
        assert labels.colour_of(CustomerIssueKind.FEATURE) == "a2eeef"

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            IssueLabels().bug_label = "other"  # type: ignore[misc]
