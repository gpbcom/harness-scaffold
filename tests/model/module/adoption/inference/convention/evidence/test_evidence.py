from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.inference.convention.evidence.evidence import ConventionEvidence
from hscaffold.model.module.adoption.inference.convention.evidence.exception import (
    SEConventionEvidenceInvalidLine,
    SEConventionEvidenceInvalidPath,
    SEInvalidConventionEvidenceException,
)

Raw = Union[str, int, float, bool, List[str], Dict[str, str], None]


class TestConventionEvidence:
    @pytest.fixture
    def values(self) -> Dict[str, Union[str, int]]:
        return {"path": "src/main.py", "line": 12}

    def test_defaults(self, values: Dict[str, Union[str, int]]) -> None:
        evidence = ConventionEvidence.model_validate(values)

        assert (evidence.path, evidence.line) == ("src/main.py", 12)
        assert ConventionEvidence.LINE_MIN == 1

    def test_full_valid_construction(self) -> None:
        evidence = ConventionEvidence.model_validate({"path": " docs/a.md ", "line": ConventionEvidence.LINE_MIN})

        assert (evidence.path, evidence.line) == ("docs/a.md", 1)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("path", SEConventionEvidenceInvalidPath), ("line", SEConventionEvidenceInvalidLine)],
    )
    def test_none_becomes_the_default(
        self,
        values: Dict[str, Union[str, int]],
        field: str,
        exception: Type[SEInvalidConventionEvidenceException],
    ) -> None:
        """Both fields are required and have no default, so ``None`` is refused."""
        with pytest.raises(exception):
            ConventionEvidence.model_validate({**values, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("path", "", SEConventionEvidenceInvalidPath),
            ("path", "   ", SEConventionEvidenceInvalidPath),
            ("path", 7, SEConventionEvidenceInvalidPath),
            ("path", True, SEConventionEvidenceInvalidPath),
            ("path", ".", SEConventionEvidenceInvalidPath),
            ("path", "/etc/passwd", SEConventionEvidenceInvalidPath),
            ("path", "~/notes.md", SEConventionEvidenceInvalidPath),
            ("path", "C:/notes.md", SEConventionEvidenceInvalidPath),
            ("path", "src\\main.py", SEConventionEvidenceInvalidPath),
            ("path", "../secret.md", SEConventionEvidenceInvalidPath),
            ("path", "a/../../b", SEConventionEvidenceInvalidPath),
            ("line", 0, SEConventionEvidenceInvalidLine),
            ("line", -4, SEConventionEvidenceInvalidLine),
            ("line", True, SEConventionEvidenceInvalidLine),
            ("line", "4", SEConventionEvidenceInvalidLine),
            ("line", 1.5, SEConventionEvidenceInvalidLine),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, Union[str, int]],
        field: str,
        value: Raw,
        exception: Type[SEInvalidConventionEvidenceException],
    ) -> None:
        with pytest.raises(exception):
            ConventionEvidence.model_validate({**values, field: value})

    def test_rejects_unknown_keys(self, values: Dict[str, Union[str, int]]) -> None:
        with pytest.raises(ValidationError):
            ConventionEvidence.model_validate({**values, "colour": "red"})

    def test_round_trip(self) -> None:
        evidence = ConventionEvidence(path="src/main.py", line=3)
        dumped = evidence.model_dump(by_alias=True)

        assert dumped == {"path": "src/main.py", "line": 3}
        assert ConventionEvidence.model_validate(dumped) == evidence

    def test_it_cannot_be_changed(self) -> None:
        evidence = ConventionEvidence(path="src/main.py", line=3)
        field = "line"

        with pytest.raises(ValidationError):
            setattr(evidence, field, 4)

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidConventionEvidenceException, SEInvalidModelException)

    @pytest.mark.parametrize("exception", [SEConventionEvidenceInvalidLine, SEConventionEvidenceInvalidPath])
    def test_every_field_exception_is_an_error_of_the_model(
        self, exception: Type[SEInvalidConventionEvidenceException]
    ) -> None:
        assert isinstance(exception("Invalid field: 'x'.", "Must be valid."), SEInvalidConventionEvidenceException)
