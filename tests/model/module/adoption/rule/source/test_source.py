from __future__ import annotations

# Standard library imports
from typing import Dict, Type, Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.exception import (
    SEInvalidRuleSourceException,
    SERuleSourceInvalidExcerpt,
    SERuleSourceInvalidKind,
    SERuleSourceInvalidLineEnd,
    SERuleSourceInvalidLineStart,
    SERuleSourceInvalidPath,
    SERuleSourceInvalidReadBy,
    SERuleSourceInvalidSetting,
    SERuleSourceInvalidTool,
)
from hscaffold.model.module.adoption.rule.source.source import RuleSource

Raw = Dict[str, Union[str, int, float, bool, None]]
TOKEN = "ghp_" + "".join(["Zq81", "Lm45", "Xy90"])


class TestRuleSource:
    @pytest.fixture
    def values(self) -> Raw:
        return {"kind": "ai-instruction", "path": "CLAUDE.md", "read-by": "claude-code"}

    def test_defaults(self, values: Raw) -> None:
        source = RuleSource.model_validate(values)

        assert source.kind == RuleSourceKind.AI_INSTRUCTION
        assert source.path == "CLAUDE.md"
        assert source.read_by == "claude-code"
        assert source.line_start is None
        assert source.line_end is None
        assert source.setting is None
        assert source.excerpt is None
        assert source.tool is None
        assert RuleSource.EXCERPT_LENGTH_MAX == 200
        assert RuleSource.LINE_MIN == 1

    def test_full_valid_construction(self) -> None:
        source = RuleSource.model_validate(
            {
                "kind": "linter-config",
                "path": " pyproject.toml ",
                "line-start": 42,
                "line-end": 44,
                "setting": " tool.ruff.line-length ",
                "excerpt": " Lines are at most 120 characters ",
                "read-by": " ruff ",
                "tool": " ruff ",
            }
        )

        assert source.path == "pyproject.toml"
        assert (source.line_start, source.line_end) == (42, 44)
        assert source.setting == "tool.ruff.line-length"
        assert source.excerpt == "Lines are at most 120 characters"
        assert source.read_by == "ruff"
        assert source.tool == "ruff"

    def test_the_python_names_are_accepted_too(self) -> None:
        source = RuleSource(kind=RuleSourceKind.CI, path="ci.yml", line_start=3, line_end=3, read_by="github")

        assert source.line_start == 3

    @pytest.mark.parametrize("field", ["line-start", "line-end", "setting", "excerpt", "tool"])
    def test_none_becomes_the_default(self, values: Raw, field: str) -> None:
        values.update({"line-start": 2, "line-end": 3})
        values[field] = None
        if field == "line-start":
            values["line-end"] = None

        source = RuleSource.model_validate(values)

        assert getattr(source, field.replace("-", "_")) is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "no-such-kind", SERuleSourceInvalidKind),
            ("kind", None, SERuleSourceInvalidKind),
            ("kind", 7, SERuleSourceInvalidKind),
            ("path", None, SERuleSourceInvalidPath),
            ("path", "", SERuleSourceInvalidPath),
            ("path", "   ", SERuleSourceInvalidPath),
            ("path", 7, SERuleSourceInvalidPath),
            ("path", True, SERuleSourceInvalidPath),
            ("path", "/etc/ruff.toml", SERuleSourceInvalidPath),
            ("path", "src\\main.py", SERuleSourceInvalidPath),
            ("path", "../CLAUDE.md", SERuleSourceInvalidPath),
            ("path", "a/../../b", SERuleSourceInvalidPath),
            ("line-start", 0, SERuleSourceInvalidLineStart),
            ("line-start", -3, SERuleSourceInvalidLineStart),
            ("line-start", True, SERuleSourceInvalidLineStart),
            ("line-start", "4", SERuleSourceInvalidLineStart),
            ("line-start", 1.5, SERuleSourceInvalidLineStart),
            ("line-end", True, SERuleSourceInvalidLineEnd),
            ("line-end", 0, SERuleSourceInvalidLineEnd),
            ("line-end", "4", SERuleSourceInvalidLineEnd),
            ("setting", "", SERuleSourceInvalidSetting),
            ("setting", "   ", SERuleSourceInvalidSetting),
            ("setting", 7, SERuleSourceInvalidSetting),
            ("excerpt", "", SERuleSourceInvalidExcerpt),
            ("excerpt", "   ", SERuleSourceInvalidExcerpt),
            ("excerpt", 7, SERuleSourceInvalidExcerpt),
            ("excerpt", "x" * 201, SERuleSourceInvalidExcerpt),
            ("read-by", None, SERuleSourceInvalidReadBy),
            ("read-by", "", SERuleSourceInvalidReadBy),
            ("read-by", "  ", SERuleSourceInvalidReadBy),
            ("read-by", 7, SERuleSourceInvalidReadBy),
            ("tool", "", SERuleSourceInvalidTool),
            ("tool", "  ", SERuleSourceInvalidTool),
            ("tool", 7, SERuleSourceInvalidTool),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Raw,
        field: str,
        value: Union[str, int, float, bool, None],
        exception: Type[SEInvalidRuleSourceException],
    ) -> None:
        values[field] = value
        if field == "line-end":
            values["line-start"] = 1

        with pytest.raises(exception):
            RuleSource.model_validate(values)

    def test_rejects_unknown_keys(self, values: Raw) -> None:
        values["colour"] = "red"

        with pytest.raises(ValidationError):
            RuleSource.model_validate(values)

    def test_round_trip(self, values: Raw) -> None:
        values.update({"line-start": 4, "line-end": 6, "tool": "ruff"})
        source = RuleSource.model_validate(values)

        written = source.model_dump(by_alias=True)

        assert written["line-start"] == 4
        assert written["read-by"] == "claude-code"
        assert RuleSource.model_validate(written) == source

    def test_a_dump_is_written_in_kebab_case_keys(self, values: Raw) -> None:
        written = RuleSource.model_validate(values).model_dump()

        assert {"kind", "path", "line-start", "line-end", "read-by"} <= set(written)
        assert "read_by" not in written

    def test_the_model_is_frozen(self, values: Raw) -> None:
        source = RuleSource.model_validate(values)

        with pytest.raises(ValidationError):
            source.path = "other.md"

    @pytest.mark.parametrize("value", [None, ""])
    def test_a_none_or_empty_path_is_refused_with_the_word_path(self, values: Raw, value: Union[str, None]) -> None:
        values["path"] = value

        with pytest.raises(SERuleSourceInvalidPath, match="path"):
            RuleSource.model_validate(values)

    def test_a_missing_path_key_is_a_validation_error_naming_path(self, values: Raw) -> None:
        del values["path"]

        with pytest.raises(ValidationError, match="path"):
            RuleSource.model_validate(values)

    @pytest.mark.parametrize("missing", ["kind", "read-by"])
    def test_a_missing_required_key_is_a_validation_error(self, values: Raw, missing: str) -> None:
        del values[missing]

        with pytest.raises(ValidationError):
            RuleSource.model_validate(values)

    def test_a_branch_protection_source_accepts_a_host_resource(self) -> None:
        source = RuleSource.model_validate(
            {"kind": "branch-protection", "path": "/repos/acme/app/branches/main/protection", "read-by": "github"}
        )

        assert source.path == "/repos/acme/app/branches/main/protection"

    def test_another_kind_still_refuses_an_absolute_path(self, values: Raw) -> None:
        values["path"] = "/repos/acme/app/branches/main/protection"

        with pytest.raises(SERuleSourceInvalidPath):
            RuleSource.model_validate(values)

    def test_a_line_end_before_the_line_start_is_refused(self, values: Raw) -> None:
        values.update({"line-start": 5, "line-end": 4})

        with pytest.raises(SERuleSourceInvalidLineEnd):
            RuleSource.model_validate(values)

    def test_a_line_end_without_a_line_start_is_refused(self, values: Raw) -> None:
        values["line-end"] = 4

        with pytest.raises(SERuleSourceInvalidLineEnd):
            RuleSource.model_validate(values)

    def test_a_line_end_equal_to_the_line_start_is_accepted(self, values: Raw) -> None:
        values.update({"line-start": 5, "line-end": 5})

        assert RuleSource.model_validate(values).line_end == 5

    def test_an_excerpt_of_the_maximum_length_is_accepted(self, values: Raw) -> None:
        values["excerpt"] = "x" * RuleSource.EXCERPT_LENGTH_MAX

        assert RuleSource.model_validate(values).excerpt == "x" * 200

    def test_an_excerpt_that_holds_a_token_is_refused_without_quoting_it(self, values: Raw) -> None:
        values["excerpt"] = "Set the token " + TOKEN + " in the file"

        with pytest.raises(SERuleSourceInvalidExcerpt) as caught:
            RuleSource.model_validate(values)

        assert TOKEN not in str(caught.value)
        assert TOKEN not in caught.value.cause
        assert caught.value.cause.startswith("Invalid excerpt")

    @pytest.mark.parametrize("field", ["setting", "tool", "path"])
    def test_another_text_that_holds_a_token_is_refused_without_quoting_it(self, values: Raw, field: str) -> None:
        values[field] = TOKEN

        with pytest.raises(SEInvalidRuleSourceException) as caught:
            RuleSource.model_validate(values)

        assert TOKEN not in str(caught.value)

    @pytest.mark.parametrize(
        ("field", "word"),
        [
            ("kind", "kind"),
            ("path", "path"),
            ("line-start", "line-start"),
            ("read-by", "read-by"),
            ("setting", "setting"),
            ("excerpt", "excerpt"),
            ("tool", "tool"),
        ],
    )
    def test_the_cause_names_the_kebab_case_field(self, values: Raw, field: str, word: str) -> None:
        values[field] = 0.5

        with pytest.raises(SEInvalidRuleSourceException) as caught:
            RuleSource.model_validate(values)

        assert caught.value.cause.startswith("Invalid " + word)

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidRuleSourceException, SEInvalidModelException)
        assert issubclass(SERuleSourceInvalidPath, SEInvalidRuleSourceException)
