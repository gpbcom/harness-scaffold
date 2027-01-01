from __future__ import annotations

import json
from typing import List

import pytest

from tests.layout.documentation.demo.storyboard.scene import Scene
from tests.layout.documentation.demo.storyboard.storyboard import Storyboard
from tests.layout.documentation.demo.storyboard.style import Style
from tests.layout.documentation.demo.tape.tape import RecordingTape


class TestRecordingTape:
    HELP = "hscaffold --help"
    QUOTED = 'hscaffold ticket new "A title"'
    HAND_WRITTEN = "\n".join(
        [
            "# A comment",
            'Set Shell "bash"',
            'Set FontFamily "JetBrains Mono"',
            "Set FontSize 20",
            "",
            "Hide",
            "Type \"export PS1='$ '\"",
            "Enter",
            "Show",
            '# Type "a commented command"',
            'Type "hscaffold --help"',
            "Enter",
            "Sleep 2.0s",
            "Hide",
            'Type "clear"',
            "Enter",
            "Show",
            "",
            'Type `hscaffold ticket new "A title"`',
            "Enter",
            "",
        ]
    )

    def _scene(self, identifier: str, duration_s: float, command: str) -> Scene:
        return Scene(
            id=identifier,
            kind="terminal",
            duration_s=duration_s,
            caption=["A caption"],
            chapter="start",
            command=command,
            card=None,
            topic=None,
            not_live=None,
        )

    def _card(self, identifier: str) -> Scene:
        return Scene(
            id=identifier,
            kind="card",
            duration_s=3.0,
            caption=["A caption"],
            chapter="start",
            command=None,
            card="title",
            topic=None,
            not_live=None,
        )

    def _storyboard(self) -> Storyboard:
        style = Style(
            font="JetBrains Mono",
            font_version="2.304",
            font_licence="OFL-1.1",
            font_size_px=22,
            columns=80,
            width_px=1280,
            height_px=720,
            frame_rate=30,
            background="#101418",
            foreground="#e6edf3",
            accent="#58a6ff",
            caption_foreground="#ffffff",
            caption_background="#000000",
            prompt="$ ",
        )
        scenes = [
            self._card("opening"),
            self._scene("help", 4.0, self.HELP),
            self._scene("ticket", 5.0, self.QUOTED),
            self._card("closing"),
        ]
        return Storyboard(
            version="1.0.0", typing_ms=30, short_start_s=0.0, short_end_s=10.0, style=style, scenes=scenes
        )

    def _rendered_lines(self) -> List[str]:
        return RecordingTape(self._storyboard()).render().rstrip("\n").split("\n")

    def test_the_settings_come_first_in_their_order_with_their_values(self) -> None:
        lines = self._rendered_lines()

        assert lines[:8] == [
            RecordingTape.HEADER,
            f'Set Shell "{RecordingTape.SHELL}"',
            'Set FontFamily "JetBrains Mono"',
            "Set FontSize 22",
            "Set Width 1280",
            "Set Height 720",
            "Set Framerate 30",
            "Set TypingSpeed 30ms",
        ]

    def test_the_theme_follows_the_settings_as_json_with_sorted_keys(self) -> None:
        line = self._rendered_lines()[8]

        assert line.startswith("Set Theme ")
        theme = json.loads(line[len("Set Theme ") :])
        assert theme["background"] == "#101418"
        assert theme["foreground"] == "#e6edf3"
        assert line == f"Set Theme {json.dumps(theme, sort_keys=True)}"

    def test_the_hidden_part_types_exactly_the_preparation(self) -> None:
        lines = self._rendered_lines()

        assert RecordingTape.PREPARATION == ("export PS1='$ '", "clear")
        assert lines[9:15] == ["Hide", "Type \"export PS1='$ '\"", "Enter", 'Type "clear"', "Enter", "Show"]

    def test_only_preparation_commands_are_ever_typed_while_hidden(self) -> None:
        text = RecordingTape(self._storyboard()).render()

        assert RecordingTape.hidden_commands(text) == [*RecordingTape.PREPARATION, "clear", "clear"]

    def test_each_terminal_scene_types_waits_for_the_rest_of_its_time_and_clears_unseen(self) -> None:
        lines = self._rendered_lines()

        assert lines[15:] == [
            'Type "hscaffold --help"',
            "Enter",
            "Sleep 3.5s",
            "Hide",
            'Type "clear"',
            "Enter",
            "Show",
            'Type `hscaffold ticket new "A title"`',
            "Enter",
            "Sleep 4.1s",
            "Hide",
            'Type "clear"',
            "Enter",
            "Show",
        ]

    def test_a_command_holding_a_double_quote_is_written_between_backticks(self) -> None:
        lines = self._rendered_lines()

        assert f"Type `{self.QUOTED}`" in lines
        assert f'Type "{self.QUOTED}"' not in lines

    def test_no_output_line_is_written(self) -> None:
        assert not [line for line in self._rendered_lines() if line.startswith("Output")]

    def test_the_text_starts_with_the_header_and_ends_with_a_newline(self) -> None:
        text = RecordingTape(self._storyboard()).render()

        assert text.startswith(f"{RecordingTape.HEADER}\n")
        assert text.endswith("\n")
        assert not text.endswith("\n\n")

    def test_every_type_line_is_read_with_whether_it_is_shown(self) -> None:
        assert RecordingTape.typed(self.HAND_WRITTEN) == [
            (False, "export PS1='$ '"),
            (True, self.HELP),
            (False, "clear"),
            (True, self.QUOTED),
        ]

    def test_the_shown_commands_leave_out_comments_blank_lines_and_hidden_ones(self) -> None:
        assert RecordingTape.shown_commands(self.HAND_WRITTEN) == [self.HELP, self.QUOTED]

    def test_the_hidden_commands_are_those_between_hide_and_show(self) -> None:
        assert RecordingTape.hidden_commands(self.HAND_WRITTEN) == ["export PS1='$ '", "clear"]

    @pytest.mark.parametrize("line", ["Type hscaffold --help", "Type clear"])
    def test_an_unquoted_type_line_is_refused(self, line: str) -> None:
        with pytest.raises(ValueError, match=r"."):
            RecordingTape.typed(f"{line}\n")

    def test_the_settings_are_read_without_their_double_quotes(self) -> None:
        assert RecordingTape.settings(self.HAND_WRITTEN) == {
            "Shell": "bash",
            "FontFamily": "JetBrains Mono",
            "FontSize": "20",
        }

    def test_the_shown_commands_of_the_rendered_tape_are_those_of_the_storyboard(self) -> None:
        storyboard = self._storyboard()
        text = RecordingTape(storyboard).render()

        assert RecordingTape.shown_commands(text) == [scene.command for scene in storyboard.terminal_scenes()]
