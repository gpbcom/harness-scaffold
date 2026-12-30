from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Type, Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.fix.claim.claim import BlockerClaim
from hscaffold.model.engine.orchestrator.fix.claim.exception import (
    SEBlockerClaimInvalidChange,
    SEBlockerClaimInvalidCheck,
    SEBlockerClaimInvalidFile,
    SEBlockerClaimInvalidTask,
    SEInvalidBlockerClaimException,
)


def valid_fields() -> Dict[str, Union[str, int, bool, None]]:
    return {
        "task": "K02",
        "file": "src/hscaffold/core/x.py",
        "change": "Accept an empty list.",
        "check": "tests/core/test_x.py::TestX::test_an_empty_list_is_accepted",
    }


class TestBlockerClaim:
    def test_defaults(self) -> None:
        claim = BlockerClaim.model_validate({"task": "K02", "file": "a.py"})

        assert claim.change == ""
        assert claim.check is None

    def test_full_valid_construction(self) -> None:
        claim = BlockerClaim(
            task="  K02 ",
            file="  src/a/b.py ",
            change="  Accept an empty list.  ",
            check="  tests/test_b.py::test_it  ",
        )

        assert claim.task == "K02"
        assert claim.file == "src/a/b.py"
        assert claim.change == "Accept an empty list."
        assert claim.check == "tests/test_b.py::test_it"

    @pytest.mark.parametrize(("field", "default"), [("change", ""), ("check", None)])
    def test_none_becomes_the_default(self, field: str, default: Union[str, None]) -> None:
        claim = BlockerClaim.model_validate({**valid_fields(), field: None})

        assert getattr(claim, field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("task", None, SEBlockerClaimInvalidTask),
            ("task", "", SEBlockerClaimInvalidTask),
            ("task", "-K", SEBlockerClaimInvalidTask),
            ("task", "K 02", SEBlockerClaimInvalidTask),
            ("task", 2, SEBlockerClaimInvalidTask),
            ("task", True, SEBlockerClaimInvalidTask),
            ("file", None, SEBlockerClaimInvalidFile),
            ("file", "", SEBlockerClaimInvalidFile),
            ("file", "/etc/passwd", SEBlockerClaimInvalidFile),
            ("file", "src\\a.py", SEBlockerClaimInvalidFile),
            ("file", "../a.py", SEBlockerClaimInvalidFile),
            ("file", "src//a.py", SEBlockerClaimInvalidFile),
            ("file", True, SEBlockerClaimInvalidFile),
            ("change", 5, SEBlockerClaimInvalidChange),
            ("change", True, SEBlockerClaimInvalidChange),
            ("check", 5, SEBlockerClaimInvalidCheck),
            ("check", True, SEBlockerClaimInvalidCheck),
            ("check", "/abs/test_x.py", SEBlockerClaimInvalidCheck),
            ("check", "../test_x.py::test_it", SEBlockerClaimInvalidCheck),
            ("check", "::test_it", SEBlockerClaimInvalidCheck),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: Union[str, int, bool, None], exception: Type[SEInvalidBlockerClaimException]
    ) -> None:
        with pytest.raises(exception):
            BlockerClaim.model_validate({**valid_fields(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            BlockerClaim.model_validate({**valid_fields(), "colour": "red"})

    def test_round_trip(self) -> None:
        claim = BlockerClaim.model_validate(valid_fields())

        assert json.loads(claim.model_dump_json()) == valid_fields()
        assert BlockerClaim.model_validate(claim.model_dump()) == claim
        assert BlockerClaim.model_validate_json(claim.model_dump_json()) == claim

    @pytest.mark.parametrize("check", ["", "   "])
    def test_an_empty_check_becomes_none(self, check: str) -> None:
        assert BlockerClaim.model_validate({**valid_fields(), "check": check}).check is None

    def test_a_check_may_be_a_bare_test_path(self) -> None:
        claim = BlockerClaim.model_validate({**valid_fields(), "check": "tests/core/test_x.py"})

        assert claim.check == "tests/core/test_x.py"

    def test_a_claim_is_frozen(self) -> None:
        claim = BlockerClaim.model_validate(valid_fields())

        with pytest.raises(ValidationError):
            claim.change = "Another."

    def test_every_claim_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidBlockerClaimException, SEInvalidModelException)
        for exception in (
            SEBlockerClaimInvalidChange,
            SEBlockerClaimInvalidCheck,
            SEBlockerClaimInvalidFile,
            SEBlockerClaimInvalidTask,
        ):
            assert issubclass(exception, SEInvalidBlockerClaimException)
