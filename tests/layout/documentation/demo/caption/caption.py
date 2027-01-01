from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Pattern, Tuple

# First-party imports
from tests.layout.documentation.demo.caption.cue import Cue
from tests.layout.documentation.demo.storyboard.storyboard import Storyboard


class CaptionTrack:
    """The captions of the screencast as a WebVTT track, with their text rules (REQ-T11-09).

    Attributes:
        CUE_LINES_MAX (ClassVar[int]): The most lines one caption may hold.
        LINE_CHARS_MAX (ClassVar[int]): The most characters one caption line may hold.
        AMERICAN (ClassVar[Tuple[str, ...]]): The American spellings a caption may not hold.
        HEADER (ClassVar[str]): The first line of a WebVTT text.
        EM_DASH (ClassVar[str]): The dash a caption may not hold.
        TIMING (ClassVar[Pattern[str]]): A timing line, with the hours, minutes, seconds and milliseconds of both ends.
        storyboard (Storyboard): The script the captions come from.
    """

    CUE_LINES_MAX: ClassVar[int] = 2
    LINE_CHARS_MAX: ClassVar[int] = 42
    AMERICAN: ClassVar[Tuple[str, ...]] = (
        "color",
        "behavior",
        "center",
        "initialize",
        "organize",
        "analyze",
        "favorite",
        "catalog",
        "canceled",
        "gray",
    )
    HEADER: ClassVar[str] = "WEBVTT"
    EM_DASH: ClassVar[str] = "\u2014"
    TIMING: ClassVar[Pattern[str]] = re.compile(
        r"(\d{2,}):([0-5]\d):([0-5]\d)\.(\d{3}) --> (\d{2,}):([0-5]\d):([0-5]\d)\.(\d{3})", re.ASCII
    )

    def __init__(self, storyboard: Storyboard) -> None:
        """Keep the storyboard whose captions make the track.

        Args:
            storyboard (Storyboard): The script of the screencast.
        """
        self.storyboard = storyboard

    ############################
    # Internal Helpers Methods #
    ############################

    @staticmethod
    def _timestamp(seconds: float) -> str:
        """Write a time the WebVTT way.

        Args:
            seconds (float): The time from the start of the screencast.

        Returns:
            str: The time as ``HH:MM:SS.mmm``, to the nearest millisecond.
        """
        whole_s, milliseconds = divmod(round(seconds * 1000), 1000)
        minutes, rest_s = divmod(whole_s, 60)
        hours, rest_minutes = divmod(minutes, 60)
        return f"{hours:02d}:{rest_minutes:02d}:{rest_s:02d}.{milliseconds:03d}"

    @staticmethod
    def _seconds(parts: Tuple[str, ...]) -> float:
        """Turn the four parts of a time into seconds.

        Args:
            parts (Tuple[str, ...]): The hours, minutes, seconds and milliseconds.

        Returns:
            float: The time in seconds.
        """
        hours, minutes, seconds, milliseconds = (int(part) for part in parts)
        return (hours * 3_600_000 + minutes * 60_000 + seconds * 1000 + milliseconds) / 1000

    @staticmethod
    def _cue(block: List[str]) -> Cue:
        """Read one cue: its number line, its timing line and its caption lines.

        Args:
            block (List[str]): The lines of the cue, none of them empty.

        Returns:
            Cue: The cue.

        Raises:
            ValueError: If the second line is missing or is not a timing line.
        """
        timing = CaptionTrack.TIMING.fullmatch(block[1]) if len(block) > 1 else None
        if timing is None:
            raise ValueError(f"Invalid timing line in the cue: {block!r}.")
        parts = timing.groups()
        return Cue(
            start_s=CaptionTrack._seconds(parts[:4]), end_s=CaptionTrack._seconds(parts[4:]), lines=list(block[2:])
        )

    def _broken_rules(self, lines: List[str]) -> List[str]:
        """List the text rules one caption breaks.

        Args:
            lines (List[str]): The lines of the caption.

        Returns:
            List[str]: One sentence per broken rule, none when the caption is clean.
        """
        if not any(line.strip() for line in lines):
            return ["the caption is empty."]
        broken: List[str] = []
        if len(lines) > self.CUE_LINES_MAX:
            broken.append(f"the caption holds more than {self.CUE_LINES_MAX} lines.")
        if any(len(line) > self.LINE_CHARS_MAX for line in lines):
            broken.append(f"a caption line is longer than {self.LINE_CHARS_MAX} characters.")
        if any(self.EM_DASH in line for line in lines):
            broken.append("the caption holds an em dash.")
        text = "\n".join(lines)
        american = [word for word in self.AMERICAN if re.search(rf"\b{word}\b", text, re.IGNORECASE)]
        if american:
            broken.append(f"the caption holds American spelling: {', '.join(american)}.")
        return broken

    ############################
    # Publicly Exposed Methods #
    ############################

    def render(self) -> str:
        """Write the captions as a WebVTT text, one numbered cue per captioned scene.

        Returns:
            str: The track, ending with a line break.
        """
        blocks = [self.HEADER]
        for index, scene in enumerate(self.storyboard.scenes):
            if not scene.caption:
                continue
            start_s = self.storyboard.start_s(index)
            timing = f"{self._timestamp(start_s)} --> {self._timestamp(start_s + scene.duration_s)}"
            blocks.append("\n".join([str(len(blocks)), timing, *scene.caption]))
        return "\n\n".join(blocks) + "\n"

    @staticmethod
    def cues(text: str) -> List[Cue]:
        """Read the cues of a WebVTT text.

        Args:
            text (str): The track, as ``render`` writes it.

        Returns:
            List[Cue]: The cues, in file order.

        Raises:
            ValueError: If the first line is not ``WEBVTT`` or a timing line is malformed.
        """
        lines = text.splitlines()
        if not lines or lines[0] != CaptionTrack.HEADER:
            raise ValueError(f"The first line must be {CaptionTrack.HEADER}.")
        blocks: List[List[str]] = [[]]
        for line in lines[1:]:
            if line:
                blocks[-1].append(line)
            else:
                blocks.append([])
        return [CaptionTrack._cue(block) for block in blocks if block]

    def problems(self) -> List[str]:
        """List what is wrong with the text of the captions, not with their reading time.

        Returns:
            List[str]: ``<scene id>: <problem>`` for each broken rule, in storyboard order.
        """
        return [f"{scene.id}: {rule}" for scene in self.storyboard.scenes for rule in self._broken_rules(scene.caption)]
