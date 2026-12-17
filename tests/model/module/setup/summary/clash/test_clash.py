from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.summary.clash.clash import SummaryClash
from hscaffold.model.module.setup.summary.clash.exception import (
    SEInvalidSummaryClashException,
    SESummaryClashInvalidPath,
    SESummaryClashInvalidSources,
    SESummaryClashInvalidSteps,
)
from hscaffold.model.module.setup.summary.enums import SummaryStep


def valid(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "path": "AGENTS.md",
        "sources": ["codex", "gemini"],
        "steps": ["ai-tools", "modules"],
    }
    data.update(changes)
    return data


class TestSummaryClash:
    def test_defaults(self) -> None:
        clash = SummaryClash(path="a.md", sources=["x", "y"], steps=[SummaryStep.GIT])
        assert clash.steps == [SummaryStep.GIT]

    def test_full_valid_construction(self) -> None:
        clash = SummaryClash(
            path=" docs/a.md ",
            sources=[" python ", "claude-code"],
            steps=[SummaryStep.LANGUAGES, SummaryStep.AI_TOOLS],
        )
        assert clash.path == "docs/a.md"
        assert clash.sources == ["python", "claude-code"]
        assert clash.steps == [SummaryStep.LANGUAGES, SummaryStep.AI_TOOLS]

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEInvalidSummaryClashException):
            SummaryClash.model_validate(valid(sources=None))

    @pytest.mark.parametrize(
        ("field", "value", "error"),
        [
            ("path", "", SESummaryClashInvalidPath),
            ("path", "  ", SESummaryClashInvalidPath),
            ("path", "/etc/a.md", SESummaryClashInvalidPath),
            ("path", "../a.md", SESummaryClashInvalidPath),
            ("path", "a\\b.md", SESummaryClashInvalidPath),
            ("path", 5, SESummaryClashInvalidPath),
            ("sources", ["codex"], SESummaryClashInvalidSources),
            ("sources", ["codex", "codex"], SESummaryClashInvalidSources),
            ("sources", ["codex", ""], SESummaryClashInvalidSources),
            ("sources", "codex", SESummaryClashInvalidSources),
            ("steps", [], SESummaryClashInvalidSteps),
            ("steps", ["git", "git"], SESummaryClashInvalidSteps),
            ("steps", ["unknown"], SESummaryClashInvalidSteps),
            ("steps", "git", SESummaryClashInvalidSteps),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, error: Type[SEInvalidModelException]) -> None:
        with pytest.raises(error):
            SummaryClash.model_validate(valid(**{field: value}))

    def test_a_bad_value_is_an_invalid_summary_clash_exception(self) -> None:
        with pytest.raises(SEInvalidSummaryClashException):
            SummaryClash.model_validate(valid(sources=["codex"]))

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            SummaryClash.model_validate(valid(extra=1))

    def test_the_model_is_frozen(self) -> None:
        clash = SummaryClash.model_validate(valid())
        with pytest.raises(ValidationError):
            clash.path = "b.md"

    def test_round_trip(self) -> None:
        clash = SummaryClash.model_validate(valid())
        assert SummaryClash.model_validate(clash.model_dump()) == clash
        assert SummaryClash.model_validate_json(clash.model_dump_json()) == clash
