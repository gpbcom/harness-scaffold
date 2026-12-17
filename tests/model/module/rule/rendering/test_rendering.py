from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.rendering.exception import (
    SEInvalidRuleRenderingException,
    SERuleRenderingInvalidBytesMax,
    SERuleRenderingInvalidCut,
    SERuleRenderingInvalidPath,
    SERuleRenderingInvalidText,
    SERuleRenderingInvalidTool,
)
from hscaffold.model.module.rule.rendering.rendering import RuleRendering


class TestRuleRendering:
    def test_defaults(self) -> None:
        rendering = RuleRendering(tool="claude-code", path="CLAUDE.md", text="Rules.")

        assert rendering.cut == []
        assert rendering.bytes_max is None

    def test_full_valid_construction(self) -> None:
        rendering = RuleRendering(
            tool=" claude-code ",
            path=" docs/CLAUDE.md ",
            text="Rules.\n",
            cut=[" TKT-3 ", "TKT-4"],
            bytes_max=2048,
        )

        assert rendering.tool == "claude-code"
        assert rendering.path == "docs/CLAUDE.md"
        assert rendering.text == "Rules.\n"
        assert rendering.cut == ["TKT-3", "TKT-4"]
        assert rendering.bytes_max == 2048

    def test_none_becomes_the_default(self) -> None:
        rendering = RuleRendering.model_validate(
            {"tool": "claude-code", "path": "CLAUDE.md", "text": "A", "cut": None, "bytes_max": None}
        )

        assert rendering.cut == []
        assert rendering.bytes_max is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("tool", "", SERuleRenderingInvalidTool),
            ("tool", "   ", SERuleRenderingInvalidTool),
            ("tool", 5, SERuleRenderingInvalidTool),
            ("tool", True, SERuleRenderingInvalidTool),
            ("tool", None, SERuleRenderingInvalidTool),
            ("path", "", SERuleRenderingInvalidPath),
            ("path", "   ", SERuleRenderingInvalidPath),
            ("path", 5, SERuleRenderingInvalidPath),
            ("path", None, SERuleRenderingInvalidPath),
            ("path", "/etc/rules.md", SERuleRenderingInvalidPath),
            ("path", "docs\\rules.md", SERuleRenderingInvalidPath),
            ("path", "../rules.md", SERuleRenderingInvalidPath),
            ("path", "docs/../rules.md", SERuleRenderingInvalidPath),
            ("path", "C:rules.md", SERuleRenderingInvalidPath),
            ("path", "C:/rules.md", SERuleRenderingInvalidPath),
            ("text", 5, SERuleRenderingInvalidText),
            ("text", None, SERuleRenderingInvalidText),
            ("text", ["a"], SERuleRenderingInvalidText),
            ("cut", "TKT-1", SERuleRenderingInvalidCut),
            ("cut", 5, SERuleRenderingInvalidCut),
            ("cut", [5], SERuleRenderingInvalidCut),
            ("cut", [""], SERuleRenderingInvalidCut),
            ("cut", ["   "], SERuleRenderingInvalidCut),
            ("cut", ["TKT-1", None], SERuleRenderingInvalidCut),
            ("bytes_max", True, SERuleRenderingInvalidBytesMax),
            ("bytes_max", 0, SERuleRenderingInvalidBytesMax),
            ("bytes_max", -5, SERuleRenderingInvalidBytesMax),
            ("bytes_max", "10", SERuleRenderingInvalidBytesMax),
            ("bytes_max", 1.5, SERuleRenderingInvalidBytesMax),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"tool": "claude-code", "path": "CLAUDE.md", "text": "A"}
        data[field] = value

        with pytest.raises(exception):
            RuleRendering.model_validate(data)

    @pytest.mark.parametrize(
        "path",
        ["/abs/rules.md", "a\\b.md", "..", "a/../b.md", "C:/x.md", ""],
    )
    def test_each_bad_path_kind_raises_the_path_exception(self, path: str) -> None:
        with pytest.raises(SERuleRenderingInvalidPath):
            RuleRendering(tool="claude-code", path=path, text="A")

    @pytest.mark.parametrize(
        "exception",
        [
            SERuleRenderingInvalidBytesMax,
            SERuleRenderingInvalidCut,
            SERuleRenderingInvalidPath,
            SERuleRenderingInvalidText,
            SERuleRenderingInvalidTool,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRuleRenderingException)
        assert issubclass(SEInvalidRuleRenderingException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RuleRendering.model_validate({"tool": "claude-code", "path": "CLAUDE.md", "text": "A", "colour": "red"})

    def test_a_missing_required_field_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            RuleRendering.model_validate({"tool": "claude-code", "path": "CLAUDE.md"})

    def test_a_field_cannot_be_assigned_after_construction(self) -> None:
        rendering = RuleRendering(tool="claude-code", path="CLAUDE.md", text="A")

        with pytest.raises(ValidationError):
            rendering.text = "B"

    @pytest.mark.parametrize("text", ["  lead", "trail  ", "\n\nbody\n\n", "a\r\nb\r\n", "   ", ""])
    def test_the_text_is_kept_byte_for_byte(self, text: str) -> None:
        assert RuleRendering(tool="claude-code", path="CLAUDE.md", text=text).text == text

    def test_the_cut_keys_keep_their_order(self) -> None:
        rendering = RuleRendering(tool="claude-code", path="CLAUDE.md", text="A", cut=["TKT-9", "TKT-2"])

        assert rendering.cut == ["TKT-9", "TKT-2"]

    def test_a_bytes_max_of_one_is_accepted(self) -> None:
        rendering = RuleRendering(tool="claude-code", path="CLAUDE.md", text="A", bytes_max=RuleRendering.BYTES_MAX_MIN)

        assert rendering.bytes_max == 1

    def test_the_bytes_max_minimum_is_pinned(self) -> None:
        assert RuleRendering.BYTES_MAX_MIN == 1

    def test_round_trip(self) -> None:
        rendering = RuleRendering(
            tool="claude-code", path="docs/CLAUDE.md", text=" Rules.\n", cut=["TKT-3"], bytes_max=100
        )

        assert RuleRendering.model_validate(rendering.model_dump()) == rendering
        assert RuleRendering.model_validate_json(rendering.model_dump_json()) == rendering
