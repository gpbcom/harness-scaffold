from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.module.lifecycle.own.clash.clash import NameClash
from hscaffold.model.module.lifecycle.own.clash.enums import ClashChoice
from hscaffold.module.lifecycle.own.clash.clash import NameClashResolver
from hscaffold.module.lifecycle.own.exception import SEOwnClashUnmovable
from tests.module.lifecycle.tty import TtyProbe


class TestNameClashResolver:
    BOARD: ClassVar[str] = ".claude/skills/board/SKILL.md"
    PLANNER: ClassVar[str] = ".claude/agents/planner.md"
    FOLDERS: ClassVar[List[str]] = [".claude"]

    def _put(self, root: Path, path: str, content: bytes = b"team\n") -> Path:
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        return target

    def _render(self, path: str, kind: ManagedFileKind, content: bytes = b"harness\n") -> Tuple[ManagedFile, bytes]:
        return (ManagedFile(path=path, tool="claude-code", kind=kind, template="skills/any"), content)

    def _manifest(self, path: str, owner: Optional[str]) -> Manifest:
        entry: Dict[str, JsonValue] = {
            "path": path,
            "tool": "team" if owner == "team" else "claude-code",
            "kind": "skill",
            "template": "none" if owner == "team" else "skills/board",
            "hash": "sha256:" + "0" * 64,
        }
        if owner is not None:
            entry["owner"] = owner
        return Manifest.model_validate(
            {"manifest-version": 1, "engine-version": "1.0.0", "scope": "project", "root": ".", "files": [entry]}
        )

    def _clash(self, path: str, renamed_to: str, choice: ClashChoice = ClashChoice.RENAME) -> NameClash:
        return NameClash(path=path, renamed_to=renamed_to, choice=choice)

    def _board_clash(self, choice: ClashChoice = ClashChoice.RENAME) -> NameClash:
        return self._clash(self.BOARD, ".claude/skills/board-team/SKILL.md", choice)

    def _planner_clash(self, choice: ClashChoice = ClashChoice.RENAME) -> NameClash:
        return self._clash(self.PLANNER, ".claude/agents/planner-team.md", choice)

    def _resolver(self, root: Path, probe: Optional[TtyProbe] = None) -> NameClashResolver:
        return NameClashResolver(root, console=TerminalConsole(probe=probe if probe else TtyProbe()))

    @pytest.mark.parametrize("owner", [None, "team"])
    def test_a_team_skill_with_the_name_of_a_harness_one_is_a_clash(self, tmp_path: Path, owner: Optional[str]) -> None:
        self._put(tmp_path, self.BOARD)
        manifest = self._manifest(self.BOARD, owner) if owner else None

        clashes = self._resolver(tmp_path).find(
            [self._render(self.BOARD, ManagedFileKind.SKILL)], manifest, self.FOLDERS
        )

        assert [clash.path for clash in clashes] == [self.BOARD]
        assert clashes[0].renamed_to == ".claude/skills/board-team/SKILL.md"
        assert clashes[0].choice is ClashChoice.RENAME
        assert clashes[0].hidden_command == "board"

    @pytest.mark.parametrize(
        ("path", "kind", "hidden"),
        [
            (".claude/commands/deploy.md", ManagedFileKind.COMMAND, "deploy"),
            (".claude/agents/planner.md", ManagedFileKind.AGENT, None),
        ],
    )
    def test_only_a_skill_or_a_command_names_a_hidden_command(
        self, tmp_path: Path, path: str, kind: ManagedFileKind, hidden: Optional[str]
    ) -> None:
        self._put(tmp_path, path)

        clashes = self._resolver(tmp_path).find([self._render(path, kind)], None, self.FOLDERS)

        assert [clash.hidden_command for clash in clashes] == [hidden]

    def test_a_byte_for_byte_identical_file_is_no_clash(self, tmp_path: Path) -> None:
        self._put(tmp_path, self.BOARD, b"harness\n")

        assert (
            self._resolver(tmp_path).find([self._render(self.BOARD, ManagedFileKind.SKILL)], None, self.FOLDERS) == []
        )

    def test_a_file_the_team_does_not_have_is_no_clash(self, tmp_path: Path) -> None:
        assert (
            self._resolver(tmp_path).find([self._render(self.BOARD, ManagedFileKind.SKILL)], None, self.FOLDERS) == []
        )

    def test_a_file_outside_the_tool_folders_is_no_clash(self, tmp_path: Path) -> None:
        self._put(tmp_path, "docs/guide.md")

        assert (
            self._resolver(tmp_path).find([self._render("docs/guide.md", ManagedFileKind.SKELETON)], None, self.FOLDERS)
            == []
        )

    def test_a_file_the_engine_already_manages_is_no_clash(self, tmp_path: Path) -> None:
        self._put(tmp_path, self.BOARD)
        manifest = self._manifest(self.BOARD, None)

        assert (
            self._resolver(tmp_path).find([self._render(self.BOARD, ManagedFileKind.SKILL)], manifest, self.FOLDERS)
            == []
        )

    def test_clashes_are_sorted_by_path_and_finding_them_writes_nothing(self, tmp_path: Path) -> None:
        board = self._put(tmp_path, self.BOARD)
        planner = self._put(tmp_path, self.PLANNER)
        rendered = [self._render(self.BOARD, ManagedFileKind.SKILL), self._render(self.PLANNER, ManagedFileKind.AGENT)]

        clashes = self._resolver(tmp_path).find(rendered, None, self.FOLDERS)

        assert [clash.path for clash in clashes] == [self.PLANNER, self.BOARD]
        assert board.read_bytes() == b"team\n"
        assert planner.read_bytes() == b"team\n"
        assert sorted(path for path in tmp_path.rglob("*") if path.is_file()) == sorted([board, planner])

    @pytest.mark.parametrize(
        ("path", "expected"),
        [
            (".claude/skills/board/SKILL.md", ".claude/skills/board-team/SKILL.md"),
            (".claude/agents/planner.md", ".claude/agents/planner-team.md"),
        ],
    )
    def test_the_suffix_goes_to_the_entity_folder_or_to_the_file_name(
        self, tmp_path: Path, path: str, expected: str
    ) -> None:
        self._put(tmp_path, path)

        assert self._resolver(tmp_path).renamed(path, []) == expected

    @pytest.mark.parametrize(
        ("on_disk", "taken", "expected"),
        [
            ([".claude/skills/board-team/SKILL.md"], [], ".claude/skills/board-team-2/SKILL.md"),
            ([], [".claude/skills/board-team/notes.md"], ".claude/skills/board-team-2/SKILL.md"),
            (
                [".claude/skills/board-team/SKILL.md"],
                [".claude/skills/board-team-2/SKILL.md"],
                ".claude/skills/board-team-3/SKILL.md",
            ),
        ],
    )
    def test_a_taken_folder_name_gets_a_number(
        self, tmp_path: Path, on_disk: List[str], taken: List[str], expected: str
    ) -> None:
        for path in [self.BOARD, *on_disk]:
            self._put(tmp_path, path)

        assert self._resolver(tmp_path).renamed(self.BOARD, taken) == expected

    def test_a_taken_file_name_gets_a_number(self, tmp_path: Path) -> None:
        self._put(tmp_path, self.PLANNER)
        self._put(tmp_path, ".claude/agents/planner-team.md")

        assert self._resolver(tmp_path).renamed(self.PLANNER, []) == ".claude/agents/planner-team-2.md"

    @pytest.mark.parametrize(
        ("document", "suffix"),
        [
            ("adoption:\n  rename-suffix: -ours\n", "-ours"),
            ("adoption: {}\n", "-team"),
            ("pack: {}\n", "-team"),
        ],
    )
    def test_the_suffix_comes_from_app_yaml_and_defaults_to_team(
        self, tmp_path: Path, document: str, suffix: str
    ) -> None:
        config = tmp_path / "app.yaml"
        config.write_text(document, encoding="utf-8")

        resolver = NameClashResolver(tmp_path, app_config=AppConfigFile(config))

        assert resolver.suffix == suffix
        assert resolver.renamed(self.PLANNER, []) == f".claude/agents/planner{suffix}.md"

    def test_the_shipped_suffix_is_team(self, tmp_path: Path) -> None:
        assert NameClashResolver(tmp_path).suffix == "-team"

    def test_yes_chooses_rename_without_a_question(self, tmp_path: Path) -> None:
        probe = TtyProbe(interactive=False)
        clashes = [self._board_clash(ClashChoice.REPLACE), self._planner_clash()]

        answered = self._resolver(tmp_path, probe).ask(clashes, assume_yes=True)

        assert answered is not None
        assert [clash.choice for clash in answered] == [ClashChoice.RENAME, ClashChoice.RENAME]
        assert probe.output.getvalue() == ""

    def test_the_question_offers_rename_first_then_override_then_replace(self, tmp_path: Path) -> None:
        probe = TtyProbe(answers="\n")

        answered = self._resolver(tmp_path, probe).ask([self._board_clash()], assume_yes=False)

        assert answered is not None
        assert [clash.choice for clash in answered] == [ClashChoice.RENAME]
        asked = " ".join(probe.output.getvalue().split())
        assert f"{self.BOARD} has the name of a harness file." in asked
        assert "(rename/override/replace) [rename]" in asked

    def test_each_clash_is_asked_and_takes_its_own_answer(self, tmp_path: Path) -> None:
        probe = TtyProbe(answers="override\nreplace\n")

        answered = self._resolver(tmp_path, probe).ask([self._board_clash(), self._planner_clash()], assume_yes=False)

        assert answered is not None
        assert [(clash.path, clash.choice) for clash in answered] == [
            (self.BOARD, ClashChoice.OVERRIDE),
            (self.PLANNER, ClashChoice.REPLACE),
        ]

    def test_without_a_terminal_and_without_yes_there_is_no_answer(self, tmp_path: Path) -> None:
        probe = TtyProbe(interactive=False)

        assert self._resolver(tmp_path, probe).ask([self._board_clash()], assume_yes=False) is None

    def test_rename_moves_the_whole_folder_and_lists_the_moved_files(self, tmp_path: Path) -> None:
        self._put(tmp_path, self.BOARD)
        self._put(tmp_path, ".claude/skills/board/scripts/run.py", b"print()\n")

        moved = self._resolver(tmp_path).move([self._board_clash()])

        assert moved == [".claude/skills/board-team/SKILL.md", ".claude/skills/board-team/scripts/run.py"]
        assert not (tmp_path / ".claude/skills/board").exists()
        assert (tmp_path / ".claude/skills/board-team/SKILL.md").read_bytes() == b"team\n"
        assert (tmp_path / ".claude/skills/board-team/scripts/run.py").read_bytes() == b"print()\n"

    def test_rename_moves_a_single_file(self, tmp_path: Path) -> None:
        self._put(tmp_path, self.PLANNER)

        moved = self._resolver(tmp_path).move([self._planner_clash()])

        assert moved == [".claude/agents/planner-team.md"]
        assert not (tmp_path / self.PLANNER).exists()
        assert (tmp_path / ".claude/agents/planner-team.md").read_bytes() == b"team\n"

    def test_override_copies_the_file_into_the_overrides_folder(self, tmp_path: Path) -> None:
        board = self._put(tmp_path, self.BOARD)

        moved = self._resolver(tmp_path).move([self._board_clash(ClashChoice.OVERRIDE)])

        assert moved == []
        assert board.read_bytes() == b"team\n"
        assert (tmp_path / ".hscaffold/overrides" / self.BOARD).read_bytes() == b"team\n"

    def test_replace_moves_nothing(self, tmp_path: Path) -> None:
        board = self._put(tmp_path, self.BOARD)

        moved = self._resolver(tmp_path).move([self._board_clash(ClashChoice.REPLACE)])

        assert moved == []
        assert board.read_bytes() == b"team\n"
        assert [path for path in tmp_path.rglob("*") if path.is_file()] == [board]

    def test_a_file_that_cannot_be_copied_is_reported(self, tmp_path: Path) -> None:
        self._put(tmp_path, self.BOARD)
        self._put(tmp_path, ".hscaffold", b"a file where the folder should be\n")

        with pytest.raises(SEOwnClashUnmovable) as raised:
            self._resolver(tmp_path).move([self._board_clash(ClashChoice.OVERRIDE)])

        assert raised.value.exit_code == ExitCode.FAILURE

    def test_an_override_clash_gives_the_harness_file_the_team_bytes(self, tmp_path: Path) -> None:
        self._put(tmp_path, self.BOARD)
        self._put(tmp_path, self.PLANNER)
        board = self._render(self.BOARD, ManagedFileKind.SKILL)
        planner = self._render(self.PLANNER, ManagedFileKind.AGENT)
        clashes = [self._board_clash(ClashChoice.OVERRIDE), self._planner_clash(ClashChoice.REPLACE)]
        resolver = self._resolver(tmp_path)
        resolver.move(clashes)

        batch = resolver.batch([board, planner], clashes)

        assert batch[0][0].path == self.BOARD
        assert batch[0][0].override == f".hscaffold/overrides/{self.BOARD}"
        assert batch[0][1] == b"team\n"
        assert batch[1] == planner
