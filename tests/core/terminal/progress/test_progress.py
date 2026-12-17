from __future__ import annotations

import re
from typing import Callable, List

import pytest

from hscaffold.core.terminal.exception import SETerminalProgressError
from hscaffold.core.terminal.progress.enums import StepState
from hscaffold.core.terminal.progress.progress import ProgressTracker

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
NAME = "Claude Code (project)"


def lines_of(text: str) -> List[str]:
    return [line for line in text.split("\n") if line.strip()]


class TestProgressTracker:
    def test_plain_output_is_a_start_line_and_an_end_line(self, make_console: Callable) -> None:
        kit = make_console()
        tracker = ProgressTracker(kit.console, total_steps=2)
        tracker.begin_step(NAME, total=38)
        for _ in range(38):
            tracker.advance()
        tracker.end_step()
        lines = lines_of(kit.out.getvalue())
        assert len(lines) == 2
        assert lines[0].strip() == f"step 1/2 {NAME}: [>] running"
        assert lines[1].strip().startswith(f"step 1/2 {NAME}: [ok] done, 38 files, ")
        assert re.search(r"\d+\.\d s$", lines[1].strip())

    def test_plain_output_holds_no_escape_and_no_carriage_return(self, make_console: Callable) -> None:
        kit = make_console()
        tracker = ProgressTracker(kit.console, total_steps=2)
        tracker.begin_step(NAME, total=38)
        tracker.advance(38)
        tracker.end_step()
        assert "\x1b" not in kit.out.getvalue()
        assert "\r" not in kit.out.getvalue()

    def test_advance_writes_nothing_in_plain_mode(self, make_console: Callable) -> None:
        kit = make_console()
        tracker = ProgressTracker(kit.console, total_steps=2)
        tracker.begin_step(NAME, total=38)
        before = kit.out.getvalue()
        tracker.advance(5)
        assert kit.out.getvalue() == before

    def test_a_failed_step_shows_its_detail(self, make_console: Callable) -> None:
        kit = make_console()
        tracker = ProgressTracker(kit.console, total_steps=2)
        tracker.begin_step(NAME)
        tracker.end_step(StepState.FAILED, detail="disk full")
        last = lines_of(kit.out.getvalue())[-1]
        assert "[x] failed" in last
        assert "disk full" in last

    def test_a_skipped_step_shows_the_skip_badge(self, make_console: Callable) -> None:
        kit = make_console()
        tracker = ProgressTracker(kit.console, total_steps=2)
        tracker.begin_step(NAME)
        tracker.end_step(StepState.SKIPPED)
        assert "[skip] skipped" in lines_of(kit.out.getvalue())[-1]

    def test_a_step_with_no_advance_has_no_count(self, make_console: Callable) -> None:
        kit = make_console()
        tracker = ProgressTracker(kit.console, total_steps=2)
        tracker.begin_step(NAME, total=38)
        tracker.end_step()
        assert "files" not in lines_of(kit.out.getvalue())[-1]

    def test_the_time_is_the_clock_difference(self, make_console: Callable, listed_clock: Callable) -> None:
        kit = make_console()
        tracker = ProgressTracker(kit.console, total_steps=2, clock=listed_clock([0.0, 0.5]))
        tracker.begin_step(NAME)
        tracker.end_step()
        assert lines_of(kit.out.getvalue())[-1].endswith("0.5 s")

    def test_no_color_in_a_terminal_behaves_as_plain(self, make_console: Callable) -> None:
        kit = make_console(tty=True, columns=120, no_color=True)
        tracker = ProgressTracker(kit.console, total_steps=2)
        tracker.begin_step(NAME, total=38)
        tracker.advance(38)
        tracker.end_step()
        text = kit.out.getvalue()
        lines = lines_of(text)
        assert len(lines) == 2
        assert "\x1b" not in text
        assert "\r" not in text
        assert "[ok] done, 38 files, " in lines[1]

    def test_rich_mode_at_120_columns_writes_escape_codes_and_the_final_line(self, make_console: Callable) -> None:
        kit = make_console(tty=True, columns=120)
        tracker = ProgressTracker(kit.console, total_steps=2)
        tracker.begin_step(NAME, total=38)
        tracker.advance(38)
        tracker.end_step()
        text = kit.out.getvalue()
        assert "\x1b[" in text
        done_lines = [line for line in ANSI.sub("", text).split("\n") if "done" in line]
        assert "✅ done" in done_lines[-1]
        assert "38 files" in done_lines[-1]

    @pytest.mark.parametrize("columns", [79, 40])
    def test_rich_mode_under_80_columns_shows_the_count(self, make_console: Callable, columns: int) -> None:
        kit = make_console(tty=True, columns=columns)
        tracker = ProgressTracker(kit.console, total_steps=2)
        tracker.begin_step(NAME, total=38)
        tracker.advance(7)
        assert "7/38 files" in ANSI.sub("", kit.out.getvalue())

    def test_the_final_line_fits_40_columns(self, make_console: Callable) -> None:
        kit = make_console(tty=True, columns=40)
        tracker = ProgressTracker(kit.console, total_steps=2)
        tracker.begin_step(NAME, total=38)
        tracker.advance(38)
        tracker.end_step()
        text = ANSI.sub("", kit.out.getvalue())
        done_lines = [line for line in text.split("\n") if "done" in line or "38 files" in line]
        assert done_lines
        assert all(kit.console.renderer().measure(line).maximum <= 40 for line in done_lines)

    @pytest.mark.parametrize(
        ("state", "icon", "word"),
        [
            (StepState.DONE, "✅", "done"),
            (StepState.FAILED, "❌", "failed"),
            (StepState.SKIPPED, "⏭", "skipped"),
        ],
    )
    def test_every_rich_line_holding_an_icon_holds_its_word(
        self, make_console: Callable, state: StepState, icon: str, word: str
    ) -> None:
        kit = make_console(tty=True, columns=120)
        tracker = ProgressTracker(kit.console, total_steps=2)
        tracker.begin_step(NAME)
        tracker.end_step(state)
        text = ANSI.sub("", kit.out.getvalue())
        icon_lines = [line for line in text.split("\n") if icon in line]
        assert icon_lines
        assert all(word in line for line in icon_lines)

    def test_end_step_without_a_step_is_refused(self, make_console: Callable) -> None:
        tracker = ProgressTracker(make_console().console, total_steps=2)
        with pytest.raises(SETerminalProgressError):
            tracker.end_step()

    def test_advance_without_a_step_is_refused(self, make_console: Callable) -> None:
        tracker = ProgressTracker(make_console().console, total_steps=2)
        with pytest.raises(SETerminalProgressError):
            tracker.advance()

    def test_begin_step_twice_without_an_end_is_refused(self, make_console: Callable) -> None:
        tracker = ProgressTracker(make_console().console, total_steps=2)
        tracker.begin_step("one")
        with pytest.raises(SETerminalProgressError):
            tracker.begin_step("two")

    def test_more_steps_than_announced_are_refused(self, make_console: Callable) -> None:
        tracker = ProgressTracker(make_console().console, total_steps=2)
        for name in ("one", "two"):
            tracker.begin_step(name)
            tracker.end_step()
        with pytest.raises(SETerminalProgressError):
            tracker.begin_step("three")

    @pytest.mark.parametrize("state", [StepState.RUNNING, StepState.PENDING])
    def test_ending_a_step_as_running_or_pending_is_refused(self, make_console: Callable, state: StepState) -> None:
        tracker = ProgressTracker(make_console().console, total_steps=2)
        tracker.begin_step("one")
        with pytest.raises(SETerminalProgressError):
            tracker.end_step(state)

    @pytest.mark.parametrize("tty", [False, True])
    @pytest.mark.parametrize("extra", range(0, 8))
    def test_a_badge_and_its_word_stay_on_one_line_at_40_columns(
        self, make_console: Callable, tty: bool, extra: int
    ) -> None:
        kit = make_console(tty=tty, columns=40)
        tracker = ProgressTracker(kit.console, total_steps=1)
        tracker.begin_step(NAME + "x" * extra, total=3)
        tracker.advance(3)
        tracker.end_step()
        text = ANSI.sub("", kit.out.getvalue())
        pairs = [("✅", "done"), ("[ok]", "done"), ("▶️", "running"), ("[>]", "running")]
        for marker, word in pairs:
            for after in text.split(marker)[1:]:
                assert after.startswith(" " + word), (marker, text)
