from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.module.setup.summary.clash.clash import SummaryClash
from hscaffold.model.module.setup.summary.enums import SummaryGroupKind, SummaryStep
from hscaffold.model.module.setup.summary.exception import (
    SEInvalidSetupSummaryException,
    SESetupSummaryInvalidAnswers,
    SESetupSummaryInvalidClashes,
    SESetupSummaryInvalidFolder,
    SESetupSummaryInvalidGroups,
    SESetupSummaryInvalidSkipped,
    SESetupSummaryInvalidWarnings,
)
from hscaffold.model.module.setup.summary.file.group.group import SummaryFileGroup
from hscaffold.model.module.setup.summary.summary import SetupSummary


def a_group(source: str, paths: List[str]) -> SummaryFileGroup:
    return SummaryFileGroup(kind=SummaryGroupKind.MODULE, source=source, step=SummaryStep.MODULES, paths=paths)


def a_clash() -> SummaryClash:
    return SummaryClash(path="AGENTS.md", sources=["codex", "gemini"], steps=[SummaryStep.AI_TOOLS])


class TestSetupSummary:
    def test_defaults(self) -> None:
        summary = SetupSummary(folder="demo")
        assert summary.answers == []
        assert summary.groups == []
        assert summary.clashes == []
        assert summary.skipped == []
        assert summary.warnings == []

    def test_full_valid_construction(self) -> None:
        summary = SetupSummary(
            folder=" demo ",
            answers=[TextEntry(key="project", value="demo"), TextEntry(key="languages", value="python")],
            groups=[a_group("a", ["x.md"])],
            clashes=[a_clash()],
            skipped=["docs/a.md"],
            warnings=["Careful."],
        )
        assert summary.folder == "demo"
        assert summary.answers == [
            TextEntry(key="project", value="demo"),
            TextEntry(key="languages", value="python"),
        ]
        assert len(summary.groups) == 1
        assert summary.clashes == [a_clash()]
        assert summary.skipped == ["docs/a.md"]
        assert summary.warnings == ["Careful."]

    def test_none_becomes_the_default(self) -> None:
        summary = SetupSummary.model_validate(
            {"folder": "demo", "answers": None, "groups": None, "clashes": None, "skipped": None, "warnings": None}
        )
        assert summary.answers == []
        assert summary.groups == []
        assert summary.clashes == []
        assert summary.skipped == []
        assert summary.warnings == []

    @pytest.mark.parametrize(
        ("field", "value", "error"),
        [
            ("folder", "", SESetupSummaryInvalidFolder),
            ("folder", "   ", SESetupSummaryInvalidFolder),
            ("folder", 5, SESetupSummaryInvalidFolder),
            ("answers", {"": "x"}, SESetupSummaryInvalidAnswers),
            ("answers", {"project": ""}, SESetupSummaryInvalidAnswers),
            ("answers", ["project"], SESetupSummaryInvalidAnswers),
            ("answers", "project", SESetupSummaryInvalidAnswers),
            ("answers", 5, SESetupSummaryInvalidAnswers),
            ("answers", {"project": 5}, SESetupSummaryInvalidAnswers),
            ("answers", [{"key": "", "value": "x"}], SESetupSummaryInvalidAnswers),
            ("answers", [{"key": "project", "value": ""}], SESetupSummaryInvalidAnswers),
            (
                "answers",
                [{"key": "project", "value": "a"}, {"key": "project", "value": "b"}],
                SESetupSummaryInvalidAnswers,
            ),
            ("groups", "group", SESetupSummaryInvalidGroups),
            ("groups", {"kind": "module"}, SESetupSummaryInvalidGroups),
            ("clashes", "clash", SESetupSummaryInvalidClashes),
            ("clashes", {"path": "a"}, SESetupSummaryInvalidClashes),
            ("skipped", [""], SESetupSummaryInvalidSkipped),
            ("skipped", ["  "], SESetupSummaryInvalidSkipped),
            ("warnings", [""], SESetupSummaryInvalidWarnings),
            ("warnings", ["  "], SESetupSummaryInvalidWarnings),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, error: Type[SEInvalidModelException]) -> None:
        data: Dict[str, JsonValue] = {"folder": "demo"}
        data[field] = value
        with pytest.raises(error):
            SetupSummary.model_validate(data)

    def test_a_bad_value_is_an_invalid_setup_summary_exception(self) -> None:
        with pytest.raises(SEInvalidSetupSummaryException):
            SetupSummary(folder="")

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            SetupSummary.model_validate({"folder": "demo", "extra": 1})

    def test_the_model_is_frozen(self) -> None:
        summary = SetupSummary(folder="demo")
        with pytest.raises(ValidationError):
            summary.folder = "other"

    def test_round_trip(self) -> None:
        summary = SetupSummary(
            folder="demo",
            answers=[TextEntry(key="project", value="demo")],
            groups=[a_group("a", ["x.md", "docs/y.md"])],
            clashes=[a_clash()],
            skipped=["z.md"],
            warnings=["Careful."],
        )
        assert SetupSummary.model_validate(summary.model_dump()) == summary
        assert SetupSummary.model_validate_json(summary.model_dump_json()) == summary

    def test_the_answers_keep_the_file_order(self) -> None:
        summary = SetupSummary.model_validate(
            {"folder": "demo", "answers": {"project": "a", "git": "b", "languages": "c"}}
        )
        assert [entry.key for entry in summary.answers] == ["project", "git", "languages"]
        assert list(summary.model_dump()["answers"]) == ["project", "git", "languages"]

    @pytest.mark.parametrize(
        "answers",
        [
            [TextEntry(key="project", value="demo"), TextEntry(key="git", value="github")],
            [{"key": "project", "value": "demo"}, {"key": "git", "value": "github"}],
        ],
    )
    def test_answers_are_accepted_as_a_list_of_entries(self, answers: List[JsonValue]) -> None:
        summary = SetupSummary.model_validate({"folder": "demo", "answers": answers})

        assert summary == SetupSummary(
            folder="demo", answers=[TextEntry(key="project", value="demo"), TextEntry(key="git", value="github")]
        )

    def test_the_answers_are_dumped_as_the_mapping_of_the_file(self) -> None:
        summary = SetupSummary(
            folder="demo", answers=[TextEntry(key="project", value="demo"), TextEntry(key="git", value="b")]
        )

        assert summary.model_dump()["answers"] == {"project": "demo", "git": "b"}
        assert summary.model_dump(mode="json", by_alias=True)["answers"] == {"project": "demo", "git": "b"}
        assert summary.model_dump_json() == (
            '{"folder":"demo","answers":{"project":"demo","git":"b"},'
            '"groups":[],"clashes":[],"skipped":[],"warnings":[]}'
        )

    def test_file_count_sums_the_paths_of_every_group(self) -> None:
        summary = SetupSummary(folder="demo", groups=[a_group("a", ["x.md", "y.md"]), a_group("b", ["z.md"])])
        assert summary.file_count == 3

    def test_file_count_is_zero_without_groups(self) -> None:
        assert SetupSummary(folder="demo").file_count == 0

    def test_folders_are_the_sorted_distinct_parents_with_a_dot_for_a_root_file(self) -> None:
        summary = SetupSummary(
            folder="demo",
            groups=[
                a_group("a", ["z/one.md", "README.md", "a/b/two.md"]),
                a_group("b", ["z/three.md", "a/b/four.md"]),
            ],
        )
        assert summary.folders == [".", "a/b", "z"]

    def test_folders_are_empty_without_groups(self) -> None:
        assert SetupSummary(folder="demo").folders == []

    def test_is_clashing_is_true_with_a_clash(self) -> None:
        assert SetupSummary(folder="demo", clashes=[a_clash()]).is_clashing is True

    def test_is_clashing_is_false_without_a_clash(self) -> None:
        assert SetupSummary(folder="demo").is_clashing is False
