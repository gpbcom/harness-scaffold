from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import ClassVar, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.app.exception import SEAppConfigSectionMissing, SEAppConfigUnreadable
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.skill.catalog.catalog import HarnessCommandCatalogFile
from hscaffold.core.skill.exception import SESkillCatalogInvalid
from hscaffold.model.core.skill.catalog.catalog import HarnessCommandCatalog
from hscaffold.model.core.skill.command.enums import CommandKind


class TestHarnessCommandCatalogFile:
    PERSON: ClassVar[List[Tuple[str, List[str], str, bool]]] = [
        ("tickets-open", ["ticket", "open"], "", False),
        ("tickets-plan", ["ticket", "plan"], "", True),
        ("tickets-approve", ["ticket", "approve"], "<refs>", True),
        ("tickets-run", ["ticket", "run"], "", True),
        ("board-show", ["board"], "", False),
        ("board-create", ["board", "create"], "", False),
        ("board-publish", ["board", "publish"], "", False),
        ("board-branches", ["board", "branches"], "", False),
        ("board-prune", ["board", "prune"], "", False),
        ("board-release", ["release"], "[<version>]", True),
        ("board-watch", ["board", "watch"], "[--json]", False),
        ("board-babysit", ["board", "babysit"], "", True),
        ("board-schedule", ["board", "schedule"], "[--tool <id>] [--cloud]", True),
        ("claim-take", ["claim", "take"], "<tickets>", False),
        ("claim-handover", ["claim", "handover"], "<ticket> --to <person>", False),
        ("claim-release", ["claim", "release"], "<ticket>", False),
        ("claim-idle", ["claim", "idle"], "", False),
    ]
    TERMINAL: ClassVar[List[Tuple[str, List[str], str, bool]]] = [
        ("init", ["init"], "", False),
        ("adopt", ["adopt"], "", False),
        ("install", [], "", False),
        ("rule-lesson-add", ["rule", "lesson", "add"], "<title> --seen <text> --what <text> --cause <text>", False),
        (
            "rule-lesson-update",
            ["rule", "lesson", "update"],
            "<id> [--status <status>] [--fix <text>] [--test <path>] [--rule <id>]",
            False,
        ),
        ("rule-lesson-list", ["rule", "lesson", "list"], "[--open]", False),
    ]
    LOGGER_NAME: ClassVar[str] = "hscaffold.core.skill.catalog.catalog"

    def test_the_section_is_named_harness_commands(self) -> None:
        assert HarnessCommandCatalogFile.SECTION == "harness-commands"

    def test_the_packaged_catalogue_reads_into_a_catalogue_model(self) -> None:
        assert isinstance(HarnessCommandCatalogFile().read(), HarnessCommandCatalog)

    def test_the_person_commands_are_exactly_the_listed_ones_in_order(self) -> None:
        commands = HarnessCommandCatalogFile().read().person_commands()

        found = [(command.name, command.words, command.arguments, command.confirms) for command in commands]

        assert found == self.PERSON
        assert all(command.kind is CommandKind.PERSON for command in commands)

    @pytest.mark.parametrize(
        ("name", "needs_scheduler", "side_effects"),
        [("board-watch", False, False), ("board-babysit", False, True), ("board-schedule", True, True)],
    )
    def test_each_scheduled_task_command_says_whether_it_needs_a_scheduler_and_has_side_effects(
        self, name: str, needs_scheduler: bool, side_effects: bool
    ) -> None:
        commands = HarnessCommandCatalogFile().read().person_commands()

        found = [(command.needs_scheduler, command.side_effects) for command in commands if command.name == name]

        assert found == [(needs_scheduler, side_effects)]

    def test_the_terminal_commands_are_exactly_the_listed_ones_in_order(self) -> None:
        commands = HarnessCommandCatalogFile().read().terminal_commands()

        found = [(command.name, command.words, command.arguments, command.confirms) for command in commands]

        assert found == self.TERMINAL
        assert all(command.kind is CommandKind.TERMINAL for command in commands)

    def test_the_catalogue_lists_the_person_commands_before_the_terminal_ones(self) -> None:
        names = [command.name for command in HarnessCommandCatalogFile().read().commands]

        assert names == [entry[0] for entry in [*self.PERSON, *self.TERMINAL]]

    def test_every_command_has_a_one_sentence_summary(self) -> None:
        commands = HarnessCommandCatalogFile().read().commands

        wrong = [
            command.name for command in commands if not command.summary.endswith(".") or ". " in command.summary.strip()
        ]

        assert wrong == []

    def test_a_file_without_the_section_is_refused(self, tmp_path: Path) -> None:
        path = tmp_path / "app.yaml"
        path.write_text("comment-styles: {}\n", encoding="utf-8")

        with pytest.raises(SESkillCatalogInvalid) as caught:
            HarnessCommandCatalogFile(AppConfigFile(path)).read()

        assert isinstance(caught.value.__cause__, SEAppConfigSectionMissing)

    def test_an_unreadable_file_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SESkillCatalogInvalid) as caught:
            HarnessCommandCatalogFile(AppConfigFile(tmp_path / "absent.yaml")).read()

        assert isinstance(caught.value.__cause__, SEAppConfigUnreadable)

    @pytest.mark.parametrize(
        "text",
        [
            "harness-commands: nothing\n",
            "harness-commands: 3\n",
            "harness-commands: {name: init}\n",
            "harness-commands:\n",
        ],
        ids=["text", "number", "mapping", "empty"],
    )
    def test_a_section_that_is_not_a_list_is_refused(self, tmp_path: Path, text: str) -> None:
        path = tmp_path / "app.yaml"
        path.write_text(text, encoding="utf-8")

        with pytest.raises(SESkillCatalogInvalid):
            HarnessCommandCatalogFile(AppConfigFile(path)).read()

    @pytest.mark.parametrize(
        "command",
        [
            "{words: [init], kind: terminal, summary: Create a harness.}",
            "{name: init, words: [init], kind: robot, summary: Create a harness.}",
            "{name: init, words: [init], kind: terminal, summary: Create a harness., extra: 1}",
            "just-text",
        ],
        ids=["no-name", "unknown-kind", "unknown-key", "not-a-mapping"],
    )
    def test_an_invalid_command_is_refused_with_its_cause(self, tmp_path: Path, command: str) -> None:
        path = tmp_path / "app.yaml"
        path.write_text(f"harness-commands:\n  - {command}\n", encoding="utf-8")

        with pytest.raises(SESkillCatalogInvalid) as caught:
            HarnessCommandCatalogFile(AppConfigFile(path)).read()

        assert caught.value.__cause__ is not None

    def test_a_refusal_is_logged_at_error(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        path = tmp_path / "app.yaml"
        path.write_text("harness-commands: nothing\n", encoding="utf-8")

        with pytest.raises(SESkillCatalogInvalid):
            HarnessCommandCatalogFile(AppConfigFile(path)).read()

        assert (self.LOGGER_NAME, logging.ERROR) in [(record.name, record.levelno) for record in caplog.records]
