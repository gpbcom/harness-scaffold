from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.instruction.gap.enums import InstructionGapReason
from hscaffold.model.module.adoption.instruction.gap.exception import (
    SEInstructionGapInvalidLine,
    SEInstructionGapInvalidPath,
    SEInstructionGapInvalidReadBy,
    SEInstructionGapInvalidReason,
    SEInstructionGapInvalidSizeBytes,
    SEInstructionGapInvalidTarget,
    SEInvalidInstructionGapException,
)
from hscaffold.model.module.adoption.instruction.gap.gap import InstructionGap

TOKEN = "ghp_" + "".join(["abcdef", "123456"])


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {"path": "CLAUDE.md", "reason": "unreadable"}
    data.update(changes)
    return data


def a_gap(**changes: JsonValue) -> InstructionGap:
    return InstructionGap.model_validate(a_data(**changes))


class TestInstructionGap:
    def test_defaults(self) -> None:
        gap = a_gap()
        assert gap.path == "CLAUDE.md"
        assert gap.reason is InstructionGapReason.UNREADABLE
        assert gap.read_by is None
        assert gap.line is None
        assert gap.target is None
        assert gap.size_bytes is None
        assert InstructionGap.LINE_MIN == 1
        assert InstructionGap.SIZE_BYTES_MIN == 0

    def test_full_valid_construction(self) -> None:
        gap = InstructionGap(
            path="docs/AGENT.md",
            reason=InstructionGapReason.MISSING_INCLUDE,
            read_by="claude-code",
            line=4,
            target="@docs/missing.md",
            size_bytes=12,
        )
        assert gap.path == "docs/AGENT.md"
        assert gap.reason is InstructionGapReason.MISSING_INCLUDE
        assert gap.read_by == "claude-code"
        assert gap.line == 4
        assert gap.target == "@docs/missing.md"
        assert gap.size_bytes == 12

    @pytest.mark.parametrize("field", ["read_by", "line", "target", "size_bytes"])
    def test_none_becomes_the_default(self, field: str) -> None:
        assert getattr(a_gap(**{field: None}), field) is None

    @pytest.mark.parametrize("field", ["path", "reason"])
    def test_a_missing_required_key_is_located_at_its_key(self, field: str) -> None:
        data = a_data()
        del data[field]
        with pytest.raises(ValidationError) as caught:
            InstructionGap.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (field,)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("path", "", SEInstructionGapInvalidPath),
            ("path", "   ", SEInstructionGapInvalidPath),
            ("path", 3, SEInstructionGapInvalidPath),
            ("path", "/etc/CLAUDE.md", SEInstructionGapInvalidPath),
            ("path", "../CLAUDE.md", SEInstructionGapInvalidPath),
            ("path", ".", SEInstructionGapInvalidPath),
            ("path", TOKEN, SEInstructionGapInvalidPath),
            ("reason", "unknown", SEInstructionGapInvalidReason),
            ("reason", 3, SEInstructionGapInvalidReason),
            ("reason", None, SEInstructionGapInvalidReason),
            ("read_by", "", SEInstructionGapInvalidReadBy),
            ("read_by", "   ", SEInstructionGapInvalidReadBy),
            ("read_by", 3, SEInstructionGapInvalidReadBy),
            ("line", 0, SEInstructionGapInvalidLine),
            ("line", -1, SEInstructionGapInvalidLine),
            ("line", True, SEInstructionGapInvalidLine),
            ("line", "3", SEInstructionGapInvalidLine),
            ("target", "", SEInstructionGapInvalidTarget),
            ("target", "   ", SEInstructionGapInvalidTarget),
            ("target", 3, SEInstructionGapInvalidTarget),
            ("target", TOKEN, SEInstructionGapInvalidTarget),
            ("target", f"@{TOKEN}", SEInstructionGapInvalidTarget),
            ("size_bytes", -1, SEInstructionGapInvalidSizeBytes),
            ("size_bytes", True, SEInstructionGapInvalidSizeBytes),
            ("size_bytes", "3", SEInstructionGapInvalidSizeBytes),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_gap(**{field: bad})

    @pytest.mark.parametrize("reason", ["missing-include", "outside-project"])
    def test_an_include_gap_without_a_line_is_refused(self, reason: str) -> None:
        with pytest.raises(SEInstructionGapInvalidLine):
            a_gap(reason=reason, target="@x.md")

    @pytest.mark.parametrize("reason", ["missing-include", "outside-project"])
    def test_an_include_gap_without_a_target_is_refused(self, reason: str) -> None:
        with pytest.raises(SEInstructionGapInvalidTarget):
            a_gap(reason=reason, line=2)

    @pytest.mark.parametrize("reason", ["missing-include", "outside-project"])
    def test_an_include_gap_with_a_line_and_a_target_is_accepted(self, reason: str) -> None:
        gap = a_gap(reason=reason, line=2, target="@x.md")
        assert gap.reason == InstructionGapReason(reason)

    def test_a_too_large_gap_without_a_size_is_refused(self) -> None:
        with pytest.raises(SEInstructionGapInvalidSizeBytes):
            a_gap(reason="too-large")

    def test_a_too_large_gap_with_a_size_is_accepted(self) -> None:
        assert a_gap(reason="too-large", size_bytes=0).size_bytes == 0

    @pytest.mark.parametrize("reason", ["binary", "encoding", "unclaimed", "unreadable"])
    def test_other_reasons_need_no_line_target_or_size(self, reason: str) -> None:
        assert a_gap(reason=reason).reason == InstructionGapReason(reason)

    def test_an_unparsable_gap_with_only_a_path_and_a_reader_is_valid_and_round_trips(self) -> None:
        gap = InstructionGap.model_validate(
            {"path": ".claude/settings.json", "reason": "unparsable", "read-by": "claude-code"}
        )
        assert gap.reason is InstructionGapReason.UNPARSABLE
        assert gap.read_by == "claude-code"
        assert (gap.line, gap.target, gap.size_bytes) == (None, None, None)
        assert InstructionGap.model_validate(gap.model_dump(by_alias=True)) == gap
        assert InstructionGap.model_validate_json(gap.model_dump_json(by_alias=True)) == gap

    def test_a_reason_is_accepted_as_its_enum_member(self) -> None:
        assert a_gap(reason=InstructionGapReason.BINARY).reason is InstructionGapReason.BINARY

    def test_a_text_is_stripped(self) -> None:
        gap = a_gap(path=" CLAUDE.md ", read_by=" claude-code ", line=1, target=" @a.md ", reason="outside-project")
        assert gap.path == "CLAUDE.md"
        assert gap.read_by == "claude-code"
        assert gap.target == "@a.md"

    def test_the_keys_are_in_kebab_case(self) -> None:
        gap = InstructionGap.model_validate({"path": "a.md", "reason": "too-large", "read-by": "x", "size-bytes": 5})
        assert gap.read_by == "x"
        assert gap.size_bytes == 5
        assert set(gap.model_dump(by_alias=True)) == {"path", "reason", "read-by", "line", "target", "size-bytes"}

    def test_the_message_of_an_exception_names_the_kebab_case_key(self) -> None:
        with pytest.raises(SEInstructionGapInvalidSizeBytes, match="size-bytes"):
            a_gap(size_bytes=-1)

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_gap().path = "other.md"

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_gap(colour="red")

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        for exception in (
            SEInstructionGapInvalidLine,
            SEInstructionGapInvalidPath,
            SEInstructionGapInvalidReadBy,
            SEInstructionGapInvalidReason,
            SEInstructionGapInvalidSizeBytes,
            SEInstructionGapInvalidTarget,
        ):
            assert issubclass(exception, SEInvalidInstructionGapException)
        assert issubclass(SEInvalidInstructionGapException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        gap = a_gap(reason="too-large", read_by="claude-code", line=2, target="@a.md", size_bytes=900)
        assert InstructionGap.model_validate(gap.model_dump(by_alias=True)) == gap
        assert InstructionGap.model_validate_json(gap.model_dump_json(by_alias=True)) == gap
