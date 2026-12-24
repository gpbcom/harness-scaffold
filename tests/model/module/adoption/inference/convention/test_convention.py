from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.inference.convention.convention import InferredConvention
from hscaffold.model.module.adoption.inference.convention.evidence.evidence import ConventionEvidence
from hscaffold.model.module.adoption.inference.convention.evidence.exception import SEConventionEvidenceInvalidLine
from hscaffold.model.module.adoption.inference.convention.exception import (
    SEInferredConventionInvalidEvidence,
    SEInferredConventionInvalidReason,
    SEInferredConventionInvalidStatement,
    SEInferredConventionInvalidStatus,
    SEInvalidInferredConventionException,
)

Raw = Union[str, int, float, bool, List[str], Dict[str, str], None]


class TestInferredConvention:
    def test_defaults(self) -> None:
        convention = InferredConvention(statement="Name tests as sentences.")

        assert convention.statement == "Name tests as sentences."
        assert convention.reason is None
        assert convention.evidence == []
        assert convention.status is None

    def test_full_valid_construction(self) -> None:
        convention = InferredConvention.model_validate(
            {
                "statement": " Name tests as sentences. ",
                "reason": " Most tests do. ",
                "evidence": [{"path": "tests/test_a.py", "line": 4}, ConventionEvidence(path="tests/b.py", line=9)],
                "status": " confirmed ",
            }
        )

        assert convention.statement == "Name tests as sentences."
        assert convention.reason == "Most tests do."
        assert convention.evidence == [
            ConventionEvidence(path="tests/test_a.py", line=4),
            ConventionEvidence(path="tests/b.py", line=9),
        ]
        assert convention.status == "confirmed"

    def test_none_becomes_the_default(self) -> None:
        convention = InferredConvention.model_validate(
            {"statement": "Use tabs.", "reason": None, "evidence": None, "status": None}
        )

        assert convention == InferredConvention(statement="Use tabs.")

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("statement", None, SEInferredConventionInvalidStatement),
            ("statement", "", SEInferredConventionInvalidStatement),
            ("statement", "   ", SEInferredConventionInvalidStatement),
            ("statement", 7, SEInferredConventionInvalidStatement),
            ("reason", "", SEInferredConventionInvalidReason),
            ("reason", "  ", SEInferredConventionInvalidReason),
            ("reason", 7, SEInferredConventionInvalidReason),
            ("evidence", "tests/a.py:4", SEInferredConventionInvalidEvidence),
            ("evidence", {"path": "tests/a.py"}, SEInferredConventionInvalidEvidence),
            ("evidence", 4, SEInferredConventionInvalidEvidence),
            ("status", "", SEInferredConventionInvalidStatus),
            ("status", "  ", SEInferredConventionInvalidStatus),
            ("status", True, SEInferredConventionInvalidStatus),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: Raw, exception: Type[SEInvalidInferredConventionException]
    ) -> None:
        with pytest.raises(exception):
            InferredConvention.model_validate({"statement": "Use tabs.", field: value})

    def test_a_bad_evidence_item_is_refused_by_the_evidence_model(self) -> None:
        with pytest.raises(SEConventionEvidenceInvalidLine):
            InferredConvention.model_validate({"statement": "Use tabs.", "evidence": [{"path": "a.py", "line": 0}]})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            InferredConvention.model_validate({"statement": "Use tabs.", "colour": "red"})

    def test_round_trip(self) -> None:
        convention = InferredConvention(
            statement="Use tabs.",
            reason="Every file does.",
            evidence=[ConventionEvidence(path="a.py", line=1)],
            status="proposed",
        )
        dumped = convention.model_dump(by_alias=True)

        assert set(dumped) == {"statement", "reason", "evidence", "status"}
        assert InferredConvention.model_validate(dumped) == convention

    def test_it_cannot_be_changed(self) -> None:
        convention = InferredConvention(statement="Use tabs.")
        field = "statement"

        with pytest.raises(ValidationError):
            setattr(convention, field, "Use spaces.")

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidInferredConventionException, SEInvalidModelException)

    @pytest.mark.parametrize(
        "exception",
        [
            SEInferredConventionInvalidEvidence,
            SEInferredConventionInvalidReason,
            SEInferredConventionInvalidStatement,
            SEInferredConventionInvalidStatus,
        ],
    )
    def test_every_field_exception_is_an_error_of_the_model(
        self, exception: Type[SEInvalidInferredConventionException]
    ) -> None:
        assert isinstance(exception("Invalid field: 'x'.", "Must be valid."), SEInvalidInferredConventionException)
