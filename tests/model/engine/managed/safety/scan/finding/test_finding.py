from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.managed.safety.scan.enums import SafetyScanKind
from hscaffold.model.engine.managed.safety.scan.finding.exception import (
    SEInvalidSafetyScanFindingException,
    SESafetyScanFindingInvalidCheck,
    SESafetyScanFindingInvalidKind,
    SESafetyScanFindingInvalidLine,
    SESafetyScanFindingInvalidPath,
    SESafetyScanFindingInvalidWhat,
)
from hscaffold.model.engine.managed.safety.scan.finding.finding import SafetyScanFinding


def valid_data() -> Dict[str, JsonValue]:
    return {
        "path": "skills/a/SKILL.md",
        "line": 3,
        "kind": "network",
        "check": "curl-pipe",
        "what": "Pipes a download.",
    }


class TestSafetyScanFinding:
    def test_defaults(self) -> None:
        finding = SafetyScanFinding.model_validate(valid_data())

        assert finding.path == "skills/a/SKILL.md"
        assert finding.line == 3
        assert finding.kind is SafetyScanKind.NETWORK
        assert finding.check == "curl-pipe"
        assert finding.what == "Pipes a download."
        assert SafetyScanFinding.LINE_MIN == 1

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("path", SESafetyScanFindingInvalidPath),
            ("line", SESafetyScanFindingInvalidLine),
            ("kind", SESafetyScanFindingInvalidKind),
            ("check", SESafetyScanFindingInvalidCheck),
            ("what", SESafetyScanFindingInvalidWhat),
        ],
    )
    def test_a_missing_required_field_is_refused_with_its_own_exception(
        self, field: str, exception: Type[Exception]
    ) -> None:
        data = valid_data()
        del data[field]

        with pytest.raises(exception):
            SafetyScanFinding.model_validate(data)

    def test_full_valid_construction(self) -> None:
        finding = SafetyScanFinding(
            path="  hooks/run.sh\n", line=12, kind=SafetyScanKind.SECRET, check=" token-literal ", what="  A token. "
        )

        assert finding.path == "hooks/run.sh"
        assert finding.line == 12
        assert finding.kind is SafetyScanKind.SECRET
        assert finding.check == "token-literal"
        assert finding.what == "A token."

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("path", SESafetyScanFindingInvalidPath),
            ("line", SESafetyScanFindingInvalidLine),
            ("kind", SESafetyScanFindingInvalidKind),
            ("check", SESafetyScanFindingInvalidCheck),
            ("what", SESafetyScanFindingInvalidWhat),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = None

        with pytest.raises(exception):
            SafetyScanFinding.model_validate(data)

    def test_a_kind_given_as_its_value_becomes_the_member(self) -> None:
        assert SafetyScanFinding.model_validate(valid_data()).kind is SafetyScanKind.NETWORK

    def test_the_location_joins_the_path_and_the_line(self) -> None:
        assert SafetyScanFinding.model_validate(valid_data()).location == "skills/a/SKILL.md:3"

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("path", "", SESafetyScanFindingInvalidPath),
            ("path", "   ", SESafetyScanFindingInvalidPath),
            ("path", 5, SESafetyScanFindingInvalidPath),
            ("path", ["a"], SESafetyScanFindingInvalidPath),
            ("path", "/etc/passwd", SESafetyScanFindingInvalidPath),
            ("path", "a\\b", SESafetyScanFindingInvalidPath),
            ("path", "C:x", SESafetyScanFindingInvalidPath),
            ("path", "../a", SESafetyScanFindingInvalidPath),
            ("path", "a/../b", SESafetyScanFindingInvalidPath),
            ("path", "a/./b", SESafetyScanFindingInvalidPath),
            ("path", "a//b", SESafetyScanFindingInvalidPath),
            ("line", True, SESafetyScanFindingInvalidLine),
            ("line", 0, SESafetyScanFindingInvalidLine),
            ("line", -4, SESafetyScanFindingInvalidLine),
            ("line", "3", SESafetyScanFindingInvalidLine),
            ("line", 1.5, SESafetyScanFindingInvalidLine),
            ("kind", "clean", SESafetyScanFindingInvalidKind),
            ("kind", "", SESafetyScanFindingInvalidKind),
            ("kind", 5, SESafetyScanFindingInvalidKind),
            ("check", "two words", SESafetyScanFindingInvalidCheck),
            ("check", "tab\there", SESafetyScanFindingInvalidCheck),
            ("check", "", SESafetyScanFindingInvalidCheck),
            ("check", "  ", SESafetyScanFindingInvalidCheck),
            ("check", 5, SESafetyScanFindingInvalidCheck),
            ("what", "", SESafetyScanFindingInvalidWhat),
            ("what", "  ", SESafetyScanFindingInvalidWhat),
            ("what", 5, SESafetyScanFindingInvalidWhat),
            ("what", ["a"], SESafetyScanFindingInvalidWhat),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            SafetyScanFinding.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SESafetyScanFindingInvalidCheck,
            SESafetyScanFindingInvalidKind,
            SESafetyScanFindingInvalidLine,
            SESafetyScanFindingInvalidPath,
            SESafetyScanFindingInvalidWhat,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidSafetyScanFindingException)
        assert issubclass(SEInvalidSafetyScanFindingException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            SafetyScanFinding.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        finding = SafetyScanFinding.model_validate(valid_data())

        with pytest.raises(ValidationError):
            finding.line = 4

    def test_the_keys_are_kebab_case_and_read_by_name_or_alias(self) -> None:
        finding = SafetyScanFinding.model_validate(valid_data())

        assert all("_" not in key for key in finding.model_dump())
        assert SafetyScanFinding.model_validate(finding.model_dump(by_alias=True)) == finding

    def test_round_trip(self) -> None:
        finding = SafetyScanFinding.model_validate(valid_data())

        assert SafetyScanFinding.model_validate(finding.model_dump()) == finding
        assert SafetyScanFinding.model_validate(finding.model_dump(mode="json")) == finding
        assert finding.model_dump(mode="json")["kind"] == "network"
