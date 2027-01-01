from __future__ import annotations

# Standard library imports
from importlib.metadata import version
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from tests.layout.documentation.demo.caption.caption import CaptionTrack
from tests.layout.documentation.demo.card.card import TitleCard
from tests.layout.documentation.demo.contrast.contrast import ColourContrast
from tests.layout.documentation.demo.page.page import DemoPage
from tests.layout.documentation.demo.record.entry import RecordEntry
from tests.layout.documentation.demo.record.record import TextRecord
from tests.layout.documentation.demo.scan.scan import RecordScan
from tests.layout.documentation.demo.storyboard.scene import Scene
from tests.layout.documentation.demo.storyboard.storyboard import Storyboard
from tests.layout.documentation.demo.tape.tape import RecordingTape
from tests.layout.documentation.manual.mask.mask import OutputMask
from tests.layout.documentation.manual.transcript.command import TranscriptCommand
from tests.layout.documentation.manual.transcript.transcript import ManualTranscript


class DemoCheck:
    """The check of the screencast, every rule of REQ-T11-09 criteria 1 and 5 to 21.

    Attributes:
        STORYBOARD (ClassVar[str]): The script, from the root of the repository.
        TAPE (ClassVar[str]): The committed tape.
        CAPTIONS (ClassVar[str]): The committed captions.
        SITE_CAPTIONS (ClassVar[str]): The copy of the captions the site serves.
        SITE_POSTER (ClassVar[str]): The poster the site serves.
        RECORD (ClassVar[str]): The committed text record.
        MANUAL (ClassVar[str]): The folder of the manual.
        CARDS (ClassVar[str]): The folder of the title cards.
        TOPICS (ClassVar[Tuple[str, ...]]): The topics the terminal scenes must cover.
        FONT_LICENCE (ClassVar[str]): The licence the font must have.
        FONT_SIZE_PX_MIN (ClassVar[int]): The smallest size of the text.
        COLUMNS_MAX (ClassVar[int]): The widest terminal.
        WIDTH_PX (ClassVar[int]): The width of a frame.
        HEIGHT_PX (ClassVar[int]): The height of a frame.
        FRAME_RATE (ClassVar[int]): The number of frames a second.
        PROMPT (ClassVar[str]): The prompt shown before a command.
        TYPING_MS_MIN (ClassVar[int]): The shortest delay between two typed characters.
        TYPING_MS_MAX (ClassVar[int]): The longest delay between two typed characters.
        SCENE_S_MIN (ClassVar[float]): The shortest scene.
        OUTPUT_S_MIN (ClassVar[float]): The shortest time an output stays after its command is typed.
        WORDS_PER_S (ClassVar[float]): The reading speed of a caption.
        MAIN_S_MIN (ClassVar[float]): The shortest main cut.
        MAIN_S_MAX (ClassVar[float]): The longest main cut.
        SHORT_S_MIN (ClassVar[float]): The shortest short cut.
        SHORT_S_MAX (ClassVar[float]): The longest short cut.
        root (Path): The root of the repository.
    """

    STORYBOARD: ClassVar[str] = "packaging/demo/storyboard.yaml"
    TAPE: ClassVar[str] = "packaging/demo/hscaffold-demo.tape"
    CAPTIONS: ClassVar[str] = "packaging/demo/hscaffold-demo.vtt"
    SITE_CAPTIONS: ClassVar[str] = "docs/demo/hscaffold-demo.vtt"
    SITE_POSTER: ClassVar[str] = "docs/demo/poster.svg"
    RECORD: ClassVar[str] = "assets/demo/hscaffold-demo.txt"
    MANUAL: ClassVar[str] = "docs/manual"
    CARDS: ClassVar[str] = "packaging/demo/card"
    TOPICS: ClassVar[Tuple[str, ...]] = (
        "version",
        "health",
        "specification",
        "impact",
        "rule",
        "workflow",
        "ticket",
        "upgrade",
        "adoption",
    )
    FONT_LICENCE: ClassVar[str] = "OFL-1.1"
    FONT_SIZE_PX_MIN: ClassVar[int] = 22
    COLUMNS_MAX: ClassVar[int] = 100
    WIDTH_PX: ClassVar[int] = 1920
    HEIGHT_PX: ClassVar[int] = 1080
    FRAME_RATE: ClassVar[int] = 30
    PROMPT: ClassVar[str] = "$ "
    TYPING_MS_MIN: ClassVar[int] = 40
    TYPING_MS_MAX: ClassVar[int] = 60
    SCENE_S_MIN: ClassVar[float] = 3.0
    OUTPUT_S_MIN: ClassVar[float] = 2.5
    WORDS_PER_S: ClassVar[float] = 3.0
    MAIN_S_MIN: ClassVar[float] = 60.0
    MAIN_S_MAX: ClassVar[float] = 120.0
    SHORT_S_MIN: ClassVar[float] = 10.0
    SHORT_S_MAX: ClassVar[float] = 30.0

    def __init__(self, root: Path) -> None:
        """Keep the root of the repository.

        Args:
            root (Path): The root of the repository.
        """
        self.root = root

    ############################
    # Internal Helpers Methods #
    ############################

    def _text(self, name: str) -> Optional[str]:
        """Read a file of the repository that may be missing.

        Args:
            name (str): The path from the repository root.

        Returns:
            Optional[str]: Its content, ``None`` when there is no such file.
        """
        path = self.root / name
        return path.read_text(encoding="utf-8") if path.is_file() else None

    def _manual(self, chapter: str) -> List[TranscriptCommand]:
        """List the commands of one page of the manual.

        Args:
            chapter (str): The page name.

        Returns:
            List[TranscriptCommand]: The commands, none when the page is missing.
        """
        path = self.root / self.MANUAL / chapter
        return ManualTranscript(path).commands() if path.is_file() else []

    def _entries(self) -> Optional[List[RecordEntry]]:
        """Read the committed record.

        Returns:
            Optional[List[RecordEntry]]: Its entries, ``None`` when it is missing or breaks its format.
        """
        text = self._text(self.RECORD)
        if text is None:
            return None
        try:
            return TextRecord.parse(text)
        except ValueError:
            return None

    def _typed(self) -> Optional[Tuple[List[str], List[str]]]:
        """Read what the committed tape types.

        Returns:
            Optional[Tuple[List[str], List[str]]]: The shown and the hidden commands, ``None`` when the tape is
            missing or cannot be read.
        """
        text = self._text(self.TAPE)
        if text is None:
            return None
        try:
            return RecordingTape.shown_commands(text), RecordingTape.hidden_commands(text)
        except ValueError:
            return None

    def _style(self, storyboard: Storyboard) -> List[str]:
        """List the breaches of the style.

        Args:
            storyboard (Storyboard): The script.

        Returns:
            List[str]: One problem per breach.
        """
        style = storyboard.style
        breaches = (
            (style.font_licence != self.FONT_LICENCE, f"the font licence is not {self.FONT_LICENCE}."),
            (style.font_size_px < self.FONT_SIZE_PX_MIN, f"the font size is under {self.FONT_SIZE_PX_MIN} px."),
            (style.columns > self.COLUMNS_MAX, f"the terminal is wider than {self.COLUMNS_MAX} columns."),
            (style.width_px != self.WIDTH_PX, f"the width is not {self.WIDTH_PX} px."),
            (style.height_px != self.HEIGHT_PX, f"the height is not {self.HEIGHT_PX} px."),
            (style.frame_rate != self.FRAME_RATE, f"the frame rate is not {self.FRAME_RATE}."),
            (style.prompt != self.PROMPT, f"the prompt is not {self.PROMPT!r}."),
        )
        return [f"style: {message}" for broken, message in breaches if broken]

    def _too_short(self, scene: Scene, typing_ms: int) -> bool:
        """Say whether a scene leaves too little time to read it.

        Args:
            scene (Scene): The scene.
            typing_ms (int): The delay between two typed characters.

        Returns:
            bool: Whether the scene, or what is left of it once its command is typed, is too short.
        """
        reading_s = len(" ".join(scene.caption).split()) / self.WORDS_PER_S
        if scene.kind == "card":
            return scene.duration_s < max(self.SCENE_S_MIN, reading_s)
        left_s = scene.duration_s - len(str(scene.command)) * typing_ms / 1000
        return scene.duration_s < self.SCENE_S_MIN or left_s < max(self.OUTPUT_S_MIN, reading_s)

    def _pacing(self, storyboard: Storyboard) -> List[str]:
        """List the breaches of the pacing.

        Args:
            storyboard (Storyboard): The script.

        Returns:
            List[str]: The problems of the scenes, then of the typing, the main cut and the short cut.
        """
        problems = [
            f"pacing: the scene {scene.id} is too short."
            for scene in storyboard.scenes
            if self._too_short(scene, storyboard.typing_ms)
        ]
        if not self.TYPING_MS_MIN <= storyboard.typing_ms <= self.TYPING_MS_MAX:
            problems.append(f"pacing: the typing delay is not {self.TYPING_MS_MIN} to {self.TYPING_MS_MAX} ms.")
        total_s = storyboard.total_s()
        if not self.MAIN_S_MIN <= total_s <= self.MAIN_S_MAX:
            problems.append(f"pacing: the main cut is not {self.MAIN_S_MIN} to {self.MAIN_S_MAX} s long.")
        start_s, end_s = storyboard.short_start_s, storyboard.short_end_s
        if start_s < 0 or end_s > total_s or not self.SHORT_S_MIN <= end_s - start_s <= self.SHORT_S_MAX:
            problems.append(f"pacing: the short cut is not {self.SHORT_S_MIN} to {self.SHORT_S_MAX} s of the main cut.")
        return problems

    def _topics(self, storyboard: Storyboard) -> List[str]:
        """List the topics no terminal scene covers.

        Args:
            storyboard (Storyboard): The script.

        Returns:
            List[str]: One problem per topic.
        """
        covered = {scene.topic for scene in storyboard.terminal_scenes()}
        return [f"topic: {topic}" for topic in self.TOPICS if topic not in covered]

    def _commands(self, storyboard: Storyboard, shown: List[str]) -> List[str]:
        """List the shown commands that the manual does not have.

        Args:
            storyboard (Storyboard): The script.
            shown (List[str]): The commands the tape shows.

        Returns:
            List[str]: One problem per command, then one when the tape and the storyboard differ.

        Notes:
            - A shown command is looked for in the chapter of the scene that has it, or else of the scene at its
              position.
        """
        scenes = storyboard.terminal_scenes()
        problems: List[str] = []
        for index, command in enumerate(shown):
            scene = next((found for found in scenes if found.command == command), None)
            if scene is None and index < len(scenes):
                scene = scenes[index]
            if scene is None or all(found.text != command for found in self._manual(scene.chapter)):
                problems.append(f"command: {command!r} is not a command of the manual chapter of its scene.")
        if shown != [scene.command for scene in scenes]:
            problems.append("command: the shown commands are not those of the storyboard, in order.")
        return problems

    def _outputs(self, storyboard: Storyboard, entries: List[RecordEntry]) -> List[str]:
        """List the recorded outputs that differ from the manual.

        Args:
            storyboard (Storyboard): The script.
            entries (List[RecordEntry]): The entries of the record.

        Returns:
            List[str]: One problem per differing output.
        """
        mask = OutputMask(Path("/demo/project"), Path("/demo/home"), version("harness-scaffold"))
        chapters = {scene.id: scene.chapter for scene in storyboard.terminal_scenes()}
        problems: List[str] = []
        for entry in entries:
            if entry.command is None or entry.scene_id not in chapters:
                continue
            chapter = chapters[entry.scene_id]
            expected = next((found.expected for found in self._manual(chapter) if found.text == entry.command), None)
            if expected is not None and mask.mask(entry.output) != mask.mask(expected):
                problems.append(f"output: the output of the scene {entry.scene_id} differs from {chapter}.")
        return problems

    def _live(self, storyboard: Storyboard, shown: List[str]) -> List[str]:
        """List the breaches of what is only named because it cannot run live.

        Args:
            storyboard (Storyboard): The script.
            shown (List[str]): The commands the tape shows.

        Returns:
            List[str]: The problems.
        """
        named = [scene for scene in storyboard.scenes if scene.not_live is not None]
        if not named:
            return ["live: no scene states what is not shown live."]
        commands = [scene.command for scene in storyboard.scenes]
        problems: List[str] = []
        for scene in named:
            not_live = str(scene.not_live)
            if not_live in commands or any(not_live in command for command in shown):
                problems.append(f"live: the scene {scene.id} runs what it states is not shown live.")
            card = None if scene.card is None else self._text(f"{self.CARDS}/{scene.card}")
            texts = [" ".join(scene.caption), *([] if card is None else TitleCard.texts(card))]
            if all(not_live not in text for text in texts):
                problems.append(f"live: the scene {scene.id} does not name {not_live!r}.")
        return problems

    def _contrast(self, storyboard: Storyboard) -> List[str]:
        """List the colours of the style and of the cards whose contrast is too low.

        Args:
            storyboard (Storyboard): The script.

        Returns:
            List[str]: One problem per pair.
        """
        style = storyboard.style
        pairs = [
            (style.foreground, style.background),
            (style.caption_foreground, style.caption_background),
            (style.accent, style.background),
        ]
        for scene in storyboard.card_scenes():
            card = self._text(f"{self.CARDS}/{scene.card}")
            if card is not None:
                pairs.extend((fill, style.background) for fill in TitleCard.text_fills(card))
        return [f"contrast: {item}" for item in ColourContrast().too_low(pairs)]

    def _scanned(self) -> List[str]:
        """List what the record and the tape must not show.

        Returns:
            List[str]: One problem per finding.
        """
        scan = RecordScan()
        texts = ((name, self._text(name)) for name in (self.RECORD, self.TAPE))
        return [f"scan: {item}" for name, text in texts if text is not None for item in scan.findings(name, text)]

    def _stale(self, storyboard: Storyboard, tape_judged: bool) -> List[str]:
        """List the committed generated files that are missing or out of date.

        Args:
            storyboard (Storyboard): The script.
            tape_judged (bool): Whether a command or hidden problem already tells of the tape.

        Returns:
            List[str]: One problem per file.
        """
        captions = self._text(self.CAPTIONS)
        cards = storyboard.card_scenes()
        poster = self._text(f"{self.CARDS}/{cards[0].card}") if cards else None
        expected = [
            (self.CAPTIONS, captions, CaptionTrack(storyboard).render()),
            (self.SITE_CAPTIONS, self._text(self.SITE_CAPTIONS), captions),
            (self.SITE_POSTER, self._text(self.SITE_POSTER), poster),
        ]
        if not tape_judged:
            expected.insert(0, (self.TAPE, self._text(self.TAPE), RecordingTape(storyboard).render()))
        return [
            f"stale: {name} is missing or out of date."
            for name, committed, wanted in expected
            if committed is None or committed != wanted
        ]

    def _page(self, storyboard: Storyboard) -> List[str]:
        """List the problems of the demo page.

        Args:
            storyboard (Storyboard): The script.

        Returns:
            List[str]: The problems, one alone when the page is missing.
        """
        text = self._text(DemoPage.PAGE)
        if text is None:
            return [f"page: {DemoPage.PAGE} is missing."]
        return [f"page: {item}" for item in DemoPage().problems(text, storyboard)]

    def _record(self, storyboard: Storyboard, entries: Optional[List[RecordEntry]]) -> List[str]:
        """Say whether the record tells the scenes of the storyboard.

        Args:
            storyboard (Storyboard): The script.
            entries (Optional[List[RecordEntry]]): The entries of the record, ``None`` when it cannot be read.

        Returns:
            List[str]: One problem at most.
        """
        if entries is None:
            return [f"record: {self.RECORD} is missing or breaks its format."]
        scenes = [
            (
                scene.id,
                scene.kind,
                scene.command if scene.kind == "terminal" else None,
                scene.card if scene.kind == "card" else None,
            )
            for scene in storyboard.scenes
        ]
        if [(entry.scene_id, entry.kind, entry.command, entry.card) for entry in entries] != scenes:
            return [f"record: the scenes of {self.RECORD} are not those of the storyboard, in order."]
        return []

    ############################
    # Publicly Exposed Methods #
    ############################

    def problems(self) -> List[str]:
        """List every problem of the screencast, its generated files, its page and its record.

        Returns:
            List[str]: Each problem prefixed by its rule, the schema problem alone when the storyboard cannot be read.
        """
        try:
            storyboard = Storyboard.read(self.root / self.STORYBOARD)
        except ValueError as error:
            return [f"schema: {error}"]
        typed = self._typed()
        shown, hidden = typed if typed is not None else ([], [])
        commands = self._commands(storyboard, shown) if typed is not None else []
        prepared = [
            f"hidden: {command!r} does more than prepare."
            for command in hidden
            if command not in RecordingTape.PREPARATION
        ]
        entries = self._entries()
        return [
            *self._style(storyboard),
            *self._pacing(storyboard),
            *self._topics(storyboard),
            *commands,
            *prepared,
            *self._outputs(storyboard, entries or []),
            *self._live(storyboard, shown),
            *(f"caption: {item}" for item in CaptionTrack(storyboard).problems()),
            *self._contrast(storyboard),
            *(f"card: {item}" for item in TitleCard(self.root).problems(storyboard)),
            *self._scanned(),
            *self._stale(storyboard, bool(commands or prepared)),
            *self._page(storyboard),
            *self._record(storyboard, entries),
        ]
