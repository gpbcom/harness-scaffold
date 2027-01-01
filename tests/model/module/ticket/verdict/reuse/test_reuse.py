from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.verdict.reuse.exception import (
    SEInvalidVerdictReuseException,
    SEVerdictReuseInvalidMergeCommit,
    SEVerdictReuseInvalidRun,
)
from hscaffold.model.module.ticket.verdict.reuse.reuse import VerdictReuse

RUN = "20270101T120000123456Z"
SHA1_COMMIT = "0123456789" * 4
SHA256_COMMIT = "fedcba9876543210" * 4


def valid_data() -> Dict[str, JsonValue]:
    return {"run": RUN, "merge-commit": SHA1_COMMIT}


class TestVerdictReuse:
    @pytest.mark.parametrize(("field", "key"), [("run", "run"), ("merge_commit", "merge-commit")])
    def test_defaults(self, field: str, key: str) -> None:
        data = valid_data()
        del data[key]

        assert VerdictReuse.model_fields[field].is_required()
        assert VerdictReuse.RUN_PATTERN == r"^\d{8}T\d{12}Z$"
        assert VerdictReuse.COMMIT_PATTERN == r"^[0-9a-f]{40}([0-9a-f]{24})?$"
        with pytest.raises(ValidationError) as raised:
            VerdictReuse.model_validate(data)
        assert [(error["type"], error["loc"]) for error in raised.value.errors()] == [("missing", (key,))]

    @pytest.mark.parametrize("commit", [SHA1_COMMIT, SHA256_COMMIT])
    def test_full_valid_construction(self, commit: str) -> None:
        reuse = VerdictReuse.model_validate({"run": f" {RUN} ", "merge-commit": f" {commit} "})

        assert reuse.run == RUN
        assert reuse.merge_commit == commit
        assert VerdictReuse(run=RUN, merge_commit=commit) == reuse

    @pytest.mark.parametrize(
        ("key", "exception"),
        [
            ("run", SEVerdictReuseInvalidRun),
            ("merge-commit", SEVerdictReuseInvalidMergeCommit),
        ],
    )
    def test_none_becomes_the_default(self, key: str, exception: Type[Exception]) -> None:
        data = valid_data()
        data[key] = None

        with pytest.raises(exception):
            VerdictReuse.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("run", 5, SEVerdictReuseInvalidRun),
            ("run", True, SEVerdictReuseInvalidRun),
            ("run", "", SEVerdictReuseInvalidRun),
            ("run", "   ", SEVerdictReuseInvalidRun),
            ("run", "yesterday", SEVerdictReuseInvalidRun),
            ("run", "20270101T120000Z", SEVerdictReuseInvalidRun),
            ("run", "20270101T120000123456", SEVerdictReuseInvalidRun),
            ("run", "2027-01-01T12:00:00Z", SEVerdictReuseInvalidRun),
            ("merge-commit", 5, SEVerdictReuseInvalidMergeCommit),
            ("merge-commit", True, SEVerdictReuseInvalidMergeCommit),
            ("merge-commit", "", SEVerdictReuseInvalidMergeCommit),
            ("merge-commit", SHA1_COMMIT[:-1], SEVerdictReuseInvalidMergeCommit),
            ("merge-commit", f"{SHA1_COMMIT}0", SEVerdictReuseInvalidMergeCommit),
            ("merge-commit", SHA256_COMMIT[:-1], SEVerdictReuseInvalidMergeCommit),
            ("merge-commit", f"{SHA256_COMMIT}0", SEVerdictReuseInvalidMergeCommit),
            ("merge-commit", SHA256_COMMIT.upper(), SEVerdictReuseInvalidMergeCommit),
            ("merge-commit", "g" * 40, SEVerdictReuseInvalidMergeCommit),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            VerdictReuse.model_validate(data)

        assert issubclass(exception, SEInvalidVerdictReuseException)
        assert issubclass(SEInvalidVerdictReuseException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            VerdictReuse.model_validate(data)

    def test_round_trip(self) -> None:
        reuse = VerdictReuse.model_validate(valid_data())

        dumped = reuse.model_dump(mode="json")

        assert dumped == {"run": RUN, "merge-commit": SHA1_COMMIT}
        assert VerdictReuse.model_validate(dumped) == reuse
        with pytest.raises(ValidationError):
            reuse.run = RUN
