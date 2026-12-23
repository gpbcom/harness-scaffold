from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Type, Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.model.engine.orchestrator.fix.blocker.blocker import FixBlocker
from hscaffold.model.engine.orchestrator.fix.blocker.exception import (
    SEFixBlockerInvalidCheck,
    SEFixBlockerInvalidFile,
    SEFixBlockerInvalidLine,
    SEFixBlockerInvalidSource,
    SEFixBlockerInvalidText,
    SEFixBlockerLineWithoutFile,
    SEInvalidFixBlockerException,
)


def valid_fields() -> Dict[str, Union[str, int, float, bool, None]]:
    return {
        "source": "review",
        "check": "ruff",
        "file": "src/hscaffold/core/x.py",
        "line": 12,
        "text": "The import is unused.",
    }


class TestFixBlocker:
    def test_defaults(self) -> None:
        blocker = FixBlocker.model_validate({"source": "review", "text": "A problem."})

        assert blocker.check is None
        assert blocker.file is None
        assert blocker.line is None
        assert FixBlocker.LINE_MIN == 1

    def test_full_valid_construction(self) -> None:
        blocker = FixBlocker(
            source="  review  ",
            check="  ruff ",
            file="  src/a/b.py ",
            line=1,
            text="  The import is unused.  ",
        )

        assert blocker.source == "review"
        assert blocker.check == "ruff"
        assert blocker.file == "src/a/b.py"
        assert blocker.line == 1
        assert blocker.text == "The import is unused."

    @pytest.mark.parametrize("field", ["check", "file", "line"])
    def test_none_becomes_the_default(self, field: str) -> None:
        fields = {"source": "review", "text": "A problem.", field: None}

        blocker = FixBlocker.model_validate(fields)

        assert getattr(blocker, field) is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("source", None, SEFixBlockerInvalidSource),
            ("source", "", SEFixBlockerInvalidSource),
            ("source", "   ", SEFixBlockerInvalidSource),
            ("source", 5, SEFixBlockerInvalidSource),
            ("source", True, SEFixBlockerInvalidSource),
            ("check", "", SEFixBlockerInvalidCheck),
            ("check", "  ", SEFixBlockerInvalidCheck),
            ("check", 5, SEFixBlockerInvalidCheck),
            ("check", True, SEFixBlockerInvalidCheck),
            ("file", "", SEFixBlockerInvalidFile),
            ("file", "/etc/passwd", SEFixBlockerInvalidFile),
            ("file", "src\\a.py", SEFixBlockerInvalidFile),
            ("file", "../a.py", SEFixBlockerInvalidFile),
            ("file", "src/../a.py", SEFixBlockerInvalidFile),
            ("file", "src//a.py", SEFixBlockerInvalidFile),
            ("file", "src/a.py/", SEFixBlockerInvalidFile),
            ("file", 5, SEFixBlockerInvalidFile),
            ("file", True, SEFixBlockerInvalidFile),
            ("line", 0, SEFixBlockerInvalidLine),
            ("line", -3, SEFixBlockerInvalidLine),
            ("line", True, SEFixBlockerInvalidLine),
            ("line", False, SEFixBlockerInvalidLine),
            ("line", "12", SEFixBlockerInvalidLine),
            ("line", 1.5, SEFixBlockerInvalidLine),
            ("text", None, SEFixBlockerInvalidText),
            ("text", "", SEFixBlockerInvalidText),
            ("text", "   ", SEFixBlockerInvalidText),
            ("text", 5, SEFixBlockerInvalidText),
            ("text", True, SEFixBlockerInvalidText),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: Union[str, int, float, bool, None], exception: Type[SEInvalidFixBlockerException]
    ) -> None:
        fields = valid_fields()
        fields[field] = value

        with pytest.raises(exception):
            FixBlocker.model_validate(fields)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            FixBlocker.model_validate({**valid_fields(), "severity": "high"})

    def test_round_trip(self) -> None:
        blocker = FixBlocker.model_validate(valid_fields())

        assert FixBlocker.model_validate(blocker.model_dump(by_alias=True)) == blocker
        assert FixBlocker.model_validate_json(blocker.model_dump_json()) == blocker

    def test_a_line_without_a_file_is_refused(self) -> None:
        with pytest.raises(SEFixBlockerLineWithoutFile):
            FixBlocker.model_validate({"source": "review", "text": "A problem.", "line": 4})

    def test_a_line_with_a_file_is_accepted(self) -> None:
        blocker = FixBlocker.model_validate({"source": "review", "text": "A problem.", "file": "a.py", "line": 4})

        assert blocker.line == 4

    def test_a_file_without_a_line_is_accepted(self) -> None:
        blocker = FixBlocker.model_validate({"source": "review", "text": "A problem.", "file": "a.py"})

        assert blocker.line is None

    def test_the_specific_exceptions_share_the_model_base(self) -> None:
        assert issubclass(SEFixBlockerLineWithoutFile, SEInvalidFixBlockerException)

    def test_the_dump_by_alias_uses_the_plain_keys(self) -> None:
        dumped = json.loads(FixBlocker.model_validate(valid_fields()).model_dump_json())

        assert dumped["source"] == "review"
        assert dumped["file"] == "src/hscaffold/core/x.py"

    def test_a_blocker_is_frozen(self) -> None:
        blocker = FixBlocker.model_validate(valid_fields())

        with pytest.raises(ValidationError):
            blocker.text = "Another."
