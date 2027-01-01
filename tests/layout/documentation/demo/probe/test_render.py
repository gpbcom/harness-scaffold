from __future__ import annotations

# Standard library imports
import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import ClassVar, Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.layout.documentation.demo.probe.probe import CutProbe


@pytest.mark.skipif(
    not os.environ.get("HSCAFFOLD_DEMO_RENDER")
    or not (Path(__file__).resolve().parents[5] / os.environ["HSCAFFOLD_DEMO_RENDER"]).is_dir()
    or shutil.which("ffprobe") is None,
    reason="needs HSCAFFOLD_DEMO_RENDER to name a render folder and ffprobe on the PATH",
)
class TestCutRender:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[5]
    PNG_SIGNATURE: ClassVar[bytes] = b"\x89PNG\r\n\x1a\n"

    def _folder(self) -> Path:
        return self.ROOT / os.environ["HSCAFFOLD_DEMO_RENDER"]

    def _probe(self, path: Path) -> Dict[str, JsonValue]:
        command = ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)]
        result = subprocess.run(command, capture_output=True, text=True, check=True)
        probe: Dict[str, JsonValue] = json.loads(result.stdout)
        return probe

    def test_the_rendered_main_cut_has_no_problem(self) -> None:
        path = self._folder() / "hscaffold-demo.mp4"
        data = path.read_bytes()

        assert CutProbe().main_problems(self._probe(path), len(data), CutProbe.faststart(data)) == []

    def test_the_rendered_short_cut_has_no_problem(self) -> None:
        path = self._folder() / "hscaffold-demo.gif"
        data = path.read_bytes()

        assert CutProbe().short_problems(self._probe(path), len(data), CutProbe.loops(data)) == []

    def test_the_rendered_poster_is_a_full_size_png(self) -> None:
        with open(self._folder() / "poster.png", "rb") as handle:
            header = handle.read(24)

        assert header[:8] == self.PNG_SIGNATURE
        assert header[12:16] == b"IHDR"
        assert int.from_bytes(header[16:20], "big") == CutProbe.MAIN_WIDTH_PX
        assert int.from_bytes(header[20:24], "big") == CutProbe.MAIN_HEIGHT_PX
