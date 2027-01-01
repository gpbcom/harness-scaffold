from __future__ import annotations

# Standard library imports
import os
import shlex
from importlib.metadata import version
from pathlib import Path
from typing import ClassVar, List, Optional

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.demo.record.entry import RecordEntry
from tests.layout.documentation.demo.record.record import TextRecord
from tests.layout.documentation.demo.storyboard.scene import Scene
from tests.layout.documentation.demo.storyboard.storyboard import Storyboard
from tests.layout.documentation.demo.storyboard.style import Style
from tests.layout.documentation.manual.sandbox.sandbox import ManualSandbox


class TestTextRecord:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[5]
    RECORD_TEXT: ClassVar[str] = (
        "== 01 opening card ==\n"
        "caption: Harness-Scaffold\n"
        "caption: A harness in your project\n"
        "card: opening.svg\n"
        "\n"
        "== 02 version terminal ==\n"
        "caption: Check the version\n"
        "$ hscaffold --version\n"
        "first line\n"
        "\n"
        "last line\n"
        "\n"
        "== 03 help terminal ==\n"
        "caption: Read the help\n"
        "$ hscaffold --help\n"
        "Usage\n"
    )

    def _scene(
        self,
        scene_id: str,
        caption: List[str],
        command: Optional[str] = None,
        card: Optional[str] = None,
    ) -> Scene:
        return Scene(
            id=scene_id,
            kind="card" if command is None else "terminal",
            duration_s=4.0,
            caption=caption,
            chapter="f04-specifications.md",
            command=command,
            card=card,
            topic=None,
            not_live=None,
        )

    def _record(self, scenes: List[Scene]) -> TextRecord:
        style = Style(
            font="JetBrains Mono",
            font_version="2.304",
            font_licence="OFL-1.1",
            font_size_px=22,
            columns=100,
            width_px=1280,
            height_px=720,
            frame_rate=30,
            background="#000000",
            foreground="#ffffff",
            accent="#ffcc00",
            caption_foreground="#ffffff",
            caption_background="#000000",
            prompt="$ ",
        )
        return TextRecord(
            Storyboard(version="1", typing_ms=50, short_start_s=0.0, short_end_s=4.0, style=style, scenes=scenes)
        )

    def _three_scenes(self) -> TextRecord:
        return self._record(
            [
                self._scene("opening", ["Harness-Scaffold", "A harness in your project"], card="opening.svg"),
                self._scene("version", ["Check the version"], command="hscaffold --version"),
                self._scene("help", ["Read the help"], command="hscaffold --help"),
            ]
        )

    def _version_scene(self) -> TextRecord:
        return self._record([self._scene("version", ["Check the version"], command="hscaffold --version")])

    def test_the_text_gives_each_scene_in_the_pinned_format(self) -> None:
        outputs = {"version": "first line\n\nlast line", "help": "Usage"}
        assert self._three_scenes().text(outputs) == self.RECORD_TEXT

    def test_an_empty_output_gives_no_line_after_the_command(self) -> None:
        text = self._version_scene().text({"version": ""})
        assert text == "== 01 version terminal ==\ncaption: Check the version\n$ hscaffold --version\n"

    def test_parsing_the_text_gives_back_the_entries(self) -> None:
        outputs = {"version": "first line\n\nlast line", "help": "Usage"}
        assert TextRecord.parse(self._three_scenes().text(outputs)) == [
            RecordEntry(
                scene_id="opening",
                kind="card",
                caption=["Harness-Scaffold", "A harness in your project"],
                command=None,
                card="opening.svg",
                output="",
            ),
            RecordEntry(
                scene_id="version",
                kind="terminal",
                caption=["Check the version"],
                command="hscaffold --version",
                card=None,
                output="first line\n\nlast line",
            ),
            RecordEntry(
                scene_id="help",
                kind="terminal",
                caption=["Read the help"],
                command="hscaffold --help",
                card=None,
                output="Usage",
            ),
        ]

    @pytest.mark.parametrize("header", ["== 01 opening picture ==", "== opening card ==", "== 01 card =="])
    def test_a_malformed_header_is_refused(self, header: str) -> None:
        with pytest.raises(ValueError):  # noqa: PT011
            TextRecord.parse(f"{header}\ncaption: Harness-Scaffold\ncard: opening.svg\n")

    def test_two_runs_from_two_folders_give_the_same_masked_text(self, tmp_path: Path) -> None:
        record = self._version_scene()
        first = record.record(tmp_path / "one")
        assert first == record.record(tmp_path / "two")
        assert "<version>" in first
        assert version("harness-scaffold") not in first

    def test_the_environment_file_exports_the_variables_of_the_sandbox(self, tmp_path: Path) -> None:
        sandbox = ManualSandbox(tmp_path)
        text = self._version_scene().environment_file(sandbox)
        tokens = shlex.split(text)
        assert set(tokens[0::2]) == {"export"}
        variables = dict(token.split("=", 1) for token in tokens[1::2])
        environment = sandbox.environment()
        assert list(variables) == sorted(environment)
        folder = str(Path(sandbox.script()).parent)
        assert variables["PATH"] == f"{folder}{os.pathsep}{environment['PATH']}"
        assert "export GIT_AUTHOR_EMAIL=manual@example.invalid" in text.splitlines()
        assert "export NO_COLOR=1" in text.splitlines()
        assert text.endswith("\n")

    def test_the_committed_record_is_the_one_the_sample_gives(self, tmp_path: Path) -> None:
        record = TextRecord(Storyboard.read(self.ROOT / "packaging" / "demo" / "storyboard.yaml"))
        render = os.environ.get(TextRecord.RENDER_VARIABLE)
        base = Path(render) / TextRecord.SAMPLE_FOLDER if render else tmp_path
        text = record.record(base)
        if render:
            written = Path(render) / Path(TextRecord.RECORD).name
            written.write_text(text, encoding="utf-8", newline="\n")
            environment = record.environment_file(ManualSandbox(base))
            (Path(render) / TextRecord.ENVIRONMENT_FILE).write_text(environment, encoding="utf-8", newline="\n")
        assert text == (self.ROOT / TextRecord.RECORD).read_text(encoding="utf-8"), TextRecord.AGAIN
