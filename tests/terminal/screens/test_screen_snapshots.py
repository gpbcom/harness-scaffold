from __future__ import annotations

import itertools
import os
import re
from io import StringIO
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Tuple

import pytest

from hscaffold.terminal.consoles.console import TerminalConsole
from hscaffold.terminal.lines.line_wrapper import LineWrapper
from hscaffold.terminal.modes.mode_probe import ModeProbe
from hscaffold.terminal.progress.enums import StepState
from hscaffold.terminal.progress.progress_tracker import ProgressTracker
from hscaffold.terminal.prompts.choices.prompt_choice import ChoicePrompt
from hscaffold.terminal.prompts.choices.prompt_multiple_choice import MultipleChoicePrompt
from hscaffold.terminal.prompts.prompt_confirm import ConfirmPrompt
from hscaffold.terminal.prompts.prompt_text import TextPrompt
from hscaffold.terminal.summaries.summary_table import SummaryTable
from hscaffold.terminal.themes.enums import LineKind
from hscaffold.terminal.themes.theme_icons import ThemeIcons


class TestScreenSnapshots:
    SCREENS: ClassVar[List[str]] = [
        "lines",
        "prompt-text",
        "prompt-choice",
        "prompt-multiple-choice",
        "prompt-confirm",
        "summary",
        "progress",
    ]
    MODES: ClassVar[List[str]] = ["rich", "plain"]
    WIDTHS: ClassVar[List[int]] = [120, 79, 40]
    NARROW_WIDTHS: ClassVar[List[int]] = [79, 40]
    SNAPSHOTS: ClassVar[Path] = Path(__file__).parent / "snapshots"
    UPDATE_VARIABLE: ClassVar[str] = "HSCAFFOLD_UPDATE_SNAPSHOTS"
    PUNCTUATION: ClassVar[str] = ".,:;!?"
    ANSI: ClassVar[str] = r"\x1b\[[0-9;?]*[A-Za-z]"
    KEYS: ClassVar[Dict[str, str]] = {
        "lines": "",
        "prompt-text": "?\n\n",
        "prompt-choice": "svn\ngitlab\n",
        "prompt-multiple-choice": "7\n1,3\n",
        "prompt-confirm": "maybe\nYES\n",
        "summary": "",
        "progress": "",
    }
    FIXED_TEXTS: ClassVar[Dict[str, List[str]]] = {
        "lines": [
            "Set up the harness of this project",
            "Wrote the managed files of the group in the project folder.",
        ],
        "prompt-text": ["What is the name of the project?", "The name shown in the README and on the board."],
        "prompt-choice": ["Which Git host do you use?", "github", "gitlab", "bitbucket"],
        "prompt-multiple-choice": ["Which AI tools do you use?", "claude-code", "codex", "gemini-cli", "cursor"],
        "prompt-confirm": ["Write these files now?"],
        "summary": ["Summary", "project.name", "git.host", "git.main-branch", "ai-tools", "Specifications", "Rules"],
        "progress": ["Specifications", "Board", "12 pages", "no board configured"],
    }

    def _screen_lines(self, console: TerminalConsole) -> None:
        console.header("init", "Set up the harness of this project")
        for kind in LineKind:
            console.line(kind, f"Wrote the managed files of the {kind.value} group in the project folder.")

    def _screen_prompt_text(self, console: TerminalConsole) -> None:
        TextPrompt(
            console,
            "What is the name of the project?",
            "the harness.yaml key project.name",
            default="my-app",
            help_text="The name shown in the README and on the board.",
        ).ask()

    def _screen_prompt_choice(self, console: TerminalConsole) -> None:
        ChoicePrompt(
            console,
            "Which Git host do you use?",
            "the harness.yaml key git.host",
            choices=["github", "gitlab", "bitbucket"],
            default="github",
        ).ask()

    def _screen_prompt_multiple_choice(self, console: TerminalConsole) -> None:
        MultipleChoicePrompt(
            console,
            "Which AI tools do you use?",
            "the harness.yaml key ai-tools",
            choices=["claude-code", "codex", "gemini-cli", "cursor"],
            defaults=["claude-code"],
        ).ask()

    def _screen_prompt_confirm(self, console: TerminalConsole) -> None:
        ConfirmPrompt(console, "Write these files now?", "the option --yes").ask()

    def _screen_summary(self, console: TerminalConsole) -> None:
        table = SummaryTable(console, "Summary")
        table.answer("project.name", "my-app")
        table.answer("git.host", "github")
        table.answer("git.main-branch", "master")
        table.answer("ai-tools", "claude-code, gemini-cli")
        table.file_group("Claude Code (project)", 38)
        table.file_group("Specifications", 12)
        table.file_group("Rules", 1)
        table.show()

    def _screen_progress(self, console: TerminalConsole) -> None:
        tracker = ProgressTracker(console, 3, clock=itertools.count(0.0, 0.25).__next__)
        tracker.begin_step("Claude Code (project)", total=38)
        for _ in range(38):
            tracker.advance()
        tracker.end_step()
        tracker.begin_step("Specifications")
        tracker.end_step(detail="12 pages")
        tracker.begin_step("Board")
        tracker.end_step(StepState.SKIPPED, detail="no board configured")

    def _render(
        self,
        streams: Callable[[str], Tuple[StringIO, StringIO]],
        screen: str,
        mode: str,
        width: int,
    ) -> str:
        out, keys = streams(self.KEYS[screen])
        environment = {"TERM": "xterm-256color", "COLUMNS": str(width)}
        if mode == "plain":
            environment["NO_COLOR"] = "1"
        console = TerminalConsole(ModeProbe(environment=environment, stdout=out, stdin=keys))
        getattr(self, "_screen_" + screen.replace("-", "_"))(console)
        return out.getvalue()

    def _stripped(self, raw: str) -> str:
        return re.sub(self.ANSI, "", raw).replace("\r", "\n")

    def _snapshot_names(self) -> List[str]:
        return [
            f"{screen}-{mode}-{width}.txt" for screen in self.SCREENS for mode in self.MODES for width in self.WIDTHS
        ]

    @pytest.mark.parametrize("width", WIDTHS)
    @pytest.mark.parametrize("mode", MODES)
    @pytest.mark.parametrize("screen", SCREENS)
    def test_the_screen_matches_its_snapshot_byte_for_byte(
        self,
        terminal_streams: Callable[[str], Tuple[StringIO, StringIO]],
        screen: str,
        mode: str,
        width: int,
    ) -> None:
        raw = self._render(terminal_streams, screen, mode, width)
        stored = raw.replace("\x1b", "\\x1b").replace("\r", "\\r")
        path = self.SNAPSHOTS / f"{screen}-{mode}-{width}.txt"
        if os.environ.get(self.UPDATE_VARIABLE) == "1":
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(stored, encoding="utf-8", newline="\n")
        assert path.exists(), f"Missing snapshot {path.name}. Run with {self.UPDATE_VARIABLE}=1 to write it."
        expected = path.read_text(encoding="utf-8")
        assert stored.replace("\r\n", "\n") == expected.replace("\r\n", "\n")

    @pytest.mark.parametrize("width", WIDTHS)
    @pytest.mark.parametrize("screen", SCREENS)
    def test_plain_output_has_no_escape_no_carriage_return_and_only_ascii(
        self,
        terminal_streams: Callable[[str], Tuple[StringIO, StringIO]],
        screen: str,
        width: int,
    ) -> None:
        raw = self._render(terminal_streams, screen, "plain", width)
        assert "\x1b" not in raw
        assert "\r" not in raw
        assert raw.isascii()

    @pytest.mark.parametrize("width", NARROW_WIDTHS)
    @pytest.mark.parametrize("mode", MODES)
    @pytest.mark.parametrize("screen", SCREENS)
    def test_no_line_is_wider_than_the_terminal_and_no_word_is_cut(
        self,
        terminal_streams: Callable[[str], Tuple[StringIO, StringIO]],
        screen: str,
        mode: str,
        width: int,
    ) -> None:
        text = self._stripped(self._render(terminal_streams, screen, mode, width))
        wrapper = LineWrapper()
        for line in text.split("\n"):
            assert wrapper.cell_width(line) <= width, line
        tokens = {token.rstrip(self.PUNCTUATION) for token in text.split()}
        for fixed in self.FIXED_TEXTS[screen]:
            for word in fixed.split():
                assert word.rstrip(self.PUNCTUATION) in tokens, word

    @pytest.mark.parametrize("width", WIDTHS)
    @pytest.mark.parametrize("screen", SCREENS)
    def test_each_icon_in_rich_output_is_followed_by_a_space_and_its_word(
        self,
        terminal_streams: Callable[[str], Tuple[StringIO, StringIO]],
        screen: str,
        width: int,
    ) -> None:
        text = self._stripped(self._render(terminal_streams, screen, "rich", width))
        for kind, icon in ThemeIcons.ICONS.items():
            for after in text.split(icon)[1:]:
                assert after.startswith(" " + ThemeIcons.WORDS[kind]), icon

    @pytest.mark.parametrize("width", WIDTHS)
    @pytest.mark.parametrize("screen", SCREENS)
    def test_each_marker_in_plain_output_is_followed_by_a_space_and_its_word(
        self,
        terminal_streams: Callable[[str], Tuple[StringIO, StringIO]],
        screen: str,
        width: int,
    ) -> None:
        raw = self._render(terminal_streams, screen, "plain", width)
        text = re.sub(r"(?m)^\d+\. \[[x ]\] ", "", raw)
        for kind, marker in ThemeIcons.MARKERS.items():
            for after in text.split(marker)[1:]:
                assert re.match(r" " + re.escape(ThemeIcons.WORDS[kind]), after), marker

    def test_the_snapshot_folder_holds_the_42_snapshots_and_no_other_file(self) -> None:
        names = self._snapshot_names()
        assert len(names) == 42
        found = sorted(path.name for path in self.SNAPSHOTS.iterdir()) if self.SNAPSHOTS.is_dir() else []
        assert found == sorted(names)
