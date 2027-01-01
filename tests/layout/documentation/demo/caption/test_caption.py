from __future__ import annotations

from typing import List

import pytest

from tests.layout.documentation.demo.caption.caption import CaptionTrack
from tests.layout.documentation.demo.caption.cue import Cue
from tests.layout.documentation.demo.storyboard.scene import Scene
from tests.layout.documentation.demo.storyboard.storyboard import Storyboard
from tests.layout.documentation.demo.storyboard.style import Style


class TestCaptionTrack:
    def _scene(self, identifier: str, duration_s: float, caption: List[str]) -> Scene:
        return Scene(
            id=identifier,
            kind="card",
            duration_s=duration_s,
            caption=caption,
            chapter="f04-specifications.md",
            command=None,
            card="opening.svg",
            topic=None,
            not_live=None,
        )

    def _storyboard(self, scenes: List[Scene]) -> Storyboard:
        style = Style(
            font="JetBrains Mono",
            font_version="2.304",
            font_licence="OFL-1.1",
            font_size_px=28,
            columns=90,
            width_px=1920,
            height_px=1080,
            frame_rate=30,
            background="#000000",
            foreground="#FFFFFF",
            accent="#FFAA00",
            caption_foreground="#FFFFFF",
            caption_background="#000000",
            prompt="$ ",
        )
        return Storyboard(
            version="1.0.0", typing_ms=50, short_start_s=0.0, short_end_s=20.0, style=style, scenes=scenes
        )

    def _three_scenes(self) -> Storyboard:
        return self._storyboard(
            [
                self._scene("opening", 5.0, ["First line"]),
                self._scene("health", 4.5, ["Second", "on two lines"]),
                self._scene("closing", 3.25, ["Third"]),
            ]
        )

    def test_the_track_of_three_scenes_is_written_cue_by_cue(self) -> None:
        assert CaptionTrack(self._three_scenes()).render() == (
            "WEBVTT\n"
            "\n"
            "1\n"
            "00:00:00.000 --> 00:00:05.000\n"
            "First line\n"
            "\n"
            "2\n"
            "00:00:05.000 --> 00:00:09.500\n"
            "Second\n"
            "on two lines\n"
            "\n"
            "3\n"
            "00:00:09.500 --> 00:00:12.750\n"
            "Third\n"
        )

    def test_a_scene_without_a_caption_has_no_cue_and_keeps_its_time(self) -> None:
        storyboard = self._storyboard(
            [
                self._scene("opening", 5.0, ["First"]),
                self._scene("silent", 4.0, []),
                self._scene("closing", 3.0, ["Last"]),
            ]
        )
        assert CaptionTrack(storyboard).render() == (
            "WEBVTT\n\n1\n00:00:00.000 --> 00:00:05.000\nFirst\n\n2\n00:00:09.000 --> 00:00:12.000\nLast\n"
        )

    def test_a_cue_past_one_hour_counts_the_hours_and_minutes(self) -> None:
        storyboard = self._storyboard([self._scene("long", 3723.5, ["First"]), self._scene("closing", 3.0, ["Last"])])
        assert "01:02:03.500 --> 01:02:06.500\nLast\n" in CaptionTrack(storyboard).render()

    def test_the_cues_of_a_rendered_track_give_back_the_times_and_lines(self) -> None:
        track = CaptionTrack(self._three_scenes())
        assert CaptionTrack.cues(track.render()) == [
            Cue(start_s=0.0, end_s=5.0, lines=["First line"]),
            Cue(start_s=5.0, end_s=9.5, lines=["Second", "on two lines"]),
            Cue(start_s=9.5, end_s=12.75, lines=["Third"]),
        ]

    @pytest.mark.parametrize(
        "text",
        ["", "WEBVT\n", "1\n00:00:00.000 --> 00:00:05.000\nFirst\n", "\nWEBVTT\n"],
        ids=["empty", "misspelt", "no-header", "header-on-the-second-line"],
    )
    def test_a_text_that_does_not_start_with_webvtt_is_refused(self, text: str) -> None:
        with pytest.raises(ValueError):  # noqa: PT011
            CaptionTrack.cues(text)

    @pytest.mark.parametrize(
        "timing",
        [
            "00:00:00.000 -> 00:00:05.000",
            "00:00:00.000 --> ",
            "00:00:00 --> 00:00:05",
            "soon --> later",
        ],
        ids=["short-arrow", "no-end", "no-milliseconds", "words"],
    )
    def test_a_malformed_timing_line_is_refused(self, timing: str) -> None:
        with pytest.raises(ValueError):  # noqa: PT011
            CaptionTrack.cues(f"WEBVTT\n\n1\n{timing}\nFirst\n")

    def test_the_limits_are_two_lines_of_forty_two_characters(self) -> None:
        assert (CaptionTrack.CUE_LINES_MAX, CaptionTrack.LINE_CHARS_MAX) == (2, 42)

    @pytest.mark.parametrize(
        "caption",
        [
            [],
            ["One", "Two", "Three"],
            ["a" * 43],
            ["Short", "a" * 43],
            ["One \u2014 two"],
            ["Choose a color"],
            ["The Behavior of the tool"],
            ["CATALOG of rules"],
        ],
        ids=[
            "empty",
            "three-lines",
            "long-line",
            "long-second-line",
            "em-dash",
            "american",
            "american-capitalised",
            "american-upper-case",
        ],
    )
    def test_a_caption_that_breaks_a_rule_is_reported_with_its_scene(self, caption: List[str]) -> None:
        storyboard = self._storyboard([self._scene("opening", 5.0, ["First"]), self._scene("broken", 5.0, caption)])
        problems = CaptionTrack(storyboard).problems()
        assert len(problems) == 1
        assert problems[0].startswith("broken: ")

    def test_every_broken_scene_is_reported_in_storyboard_order(self) -> None:
        storyboard = self._storyboard([self._scene("first", 5.0, []), self._scene("second", 5.0, ["a" * 43])])
        problems = CaptionTrack(storyboard).problems()
        assert [problem.split(": ")[0] for problem in problems] == ["first", "second"]

    @pytest.mark.parametrize(
        "caption",
        [
            ["Check the specifications"],
            ["a" * 42, "b" * 42],
            ["Pick a colour and initialise the catalogue"],
            ["A colorful grayscale picture"],
            ["Well-known - with a hyphen"],
        ],
        ids=["one-line", "at-both-limits", "british", "longer-words", "hyphen"],
    )
    def test_a_caption_within_the_rules_is_not_reported(self, caption: List[str]) -> None:
        assert CaptionTrack(self._storyboard([self._scene("clean", 5.0, caption)])).problems() == []
