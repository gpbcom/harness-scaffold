from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
import pytest
import yaml

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile


class TestScheduleTemplates:
    NAMES: ClassVar[Tuple[str, ...]] = ("board-watch", "board-babysit", "board-schedule")
    FORBIDDEN_WORDS: ClassVar[str] = r"\b(approve|merge|push)\b"
    NEGATIONS: ClassVar[str] = r"\b(never|not|no|nothing)\b"

    def _text(self, name: str) -> str:
        path = AppConfigFile().templates("adapter", "ai", "command") / f"{name}.md"

        assert path.is_file(), f"the template {path.name} is missing"
        return path.read_text(encoding="utf-8")

    def _front_matter(self, name: str) -> Dict[str, str]:
        parts = self._text(name).split("---\n", 2)

        assert len(parts) == 3, f"{name} has no front matter"
        assert parts[0] == "", f"{name} has text before its front matter"
        return yaml.safe_load(parts[1])

    def _code(self, name: str) -> List[str]:
        blocks = re.findall(r"^```[a-z]*\n(.*?)^```", self._text(name), re.MULTILINE | re.DOTALL)
        return [line.strip() for block in blocks for line in block.splitlines()]

    def _sentences(self, name: str) -> List[str]:
        return [part.lower() for part in re.split(r"(?<=[.!?])\s+|\n+", self._text(name)) if part.strip()]

    def _holding(self, name: str, pattern: str) -> List[str]:
        return [sentence for sentence in self._sentences(name) if re.search(pattern, sentence)]

    @pytest.mark.parametrize("name", NAMES)
    def test_the_front_matter_names_the_skill_and_the_project(self, name: str) -> None:
        front = self._front_matter(name)

        assert front["name"] == name
        assert "{{ project.name }}" in front["description"]

    @pytest.mark.parametrize("name", NAMES)
    def test_the_skill_first_checks_that_the_engine_is_on_the_path(self, name: str) -> None:
        assert "command -v hscaffold" in self._text(name)

    def test_board_watch_runs_the_watch_and_shows_the_output_as_it_is(self) -> None:
        assert any(line.startswith("hscaffold board watch") for line in self._code("board-watch"))
        assert self._holding("board-watch", r"\bas it is\b")

    def test_board_babysit_runs_with_the_scheduled_mark_in_both_shells(self) -> None:
        text = self._text("board-babysit")

        assert "HSCAFFOLD_SCHEDULED=1 hscaffold board babysit" in text
        assert re.search(r"\$env:HSCAFFOLD_SCHEDULED\s*=\s*[\"']?1[\"']?\s*;\s*hscaffold board babysit", text)

    def test_board_babysit_shows_the_output_as_it_is(self) -> None:
        assert self._holding("board-babysit", r"\bas it is\b")

    def test_board_babysit_leaves_a_gate_to_the_answer_typed_in_the_session(self) -> None:
        assert self._holding("board-babysit", r"\bgate\b")
        assert self._holding("board-babysit", r"\btyped\b.*\bsession\b")

    def test_board_babysit_holds_no_instruction_to_approve_merge_or_push(self) -> None:
        instructions = [
            sentence
            for sentence in self._holding("board-babysit", self.FORBIDDEN_WORDS)
            if not re.search(self.NEGATIONS, sentence)
        ]

        assert instructions == []

    def test_board_schedule_runs_the_schedule_command(self) -> None:
        assert any(line.startswith("hscaffold board schedule") for line in self._code("board-schedule"))

    def test_board_schedule_creates_nothing_without_the_yes_of_the_person(self) -> None:
        assert self._holding("board-schedule", r"\b(without|only after)\b.*\byes\b")
        assert self._holding("board-schedule", r"\bnothing\b")

    @pytest.mark.parametrize(
        "words",
        ["app's chat", "exactly that task", "local to the project's folder", "app answered"],
    )
    def test_board_schedule_asks_the_app_for_exactly_that_task_and_shows_its_answer(self, words: str) -> None:
        assert words in self._text("board-schedule")

    def test_board_schedule_runs_the_task_in_the_project_folder_not_in_an_app_worktree(self) -> None:
        sentences = self._holding("board-schedule", r"\bapp worktree\b")

        assert sentences
        assert all(re.search(self.NEGATIONS, sentence) for sentence in sentences)
        assert self._holding("board-schedule", r"\bproject's folder\b")

    def test_board_schedule_refuses_a_cloud_task_through_the_command(self) -> None:
        assert "hscaffold board schedule --cloud" in self._text("board-schedule")
        assert self._holding("board-schedule", r"\brefuses\b")

    @pytest.mark.parametrize("words", ["always allow", "hscaffold board watch", "hscaffold doctor"])
    def test_board_schedule_names_what_may_always_be_allowed(self, words: str) -> None:
        assert words in self._text("board-schedule")

    def test_board_schedule_never_recommends_always_allowing_every_command(self) -> None:
        recommended = [
            sentence
            for sentence in self._holding("board-schedule", r"hscaffold \*")
            if not re.search(self.NEGATIONS, sentence)
        ]

        assert recommended == []
