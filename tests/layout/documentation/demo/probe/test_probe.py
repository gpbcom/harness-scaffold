from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.layout.documentation.demo.probe.probe import CutProbe


class TestCutProbe:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[5]
    GIF: ClassVar[Path] = ROOT / "assets" / "demo" / "hscaffold-demo.gif"
    AUDIO: ClassVar[Dict[str, JsonValue]] = {"codec_type": "audio", "codec_name": "aac"}
    SCREEN: ClassVar[bytes] = b"\x00\x00\x00"

    def _video(
        self,
        width: int = 1920,
        height: int = 1080,
        frame_rate: str = "30/1",
        codec: str = "h264",
    ) -> Dict[str, JsonValue]:
        return {
            "codec_type": "video",
            "codec_name": codec,
            "width": width,
            "height": height,
            "r_frame_rate": frame_rate,
        }

    def _probe(self, duration_s: float, *streams: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        return {"streams": list(streams), "format": {"duration": f"{duration_s:.6f}"}}

    def _box(self, kind: bytes, payload: bytes = b"") -> bytes:
        return (len(payload) + 8).to_bytes(4, "big") + kind + payload

    def _gif(self, width: int = 1200, header: bytes = b"GIF89a", extension: bytes = b"") -> bytes:
        size = width.to_bytes(2, "little") + (675).to_bytes(2, "little")
        return header + size + self.SCREEN + extension + b";"

    def _netscape(self, count: int) -> bytes:
        return b"\x21\xff\x0bNETSCAPE2.0\x03\x01" + count.to_bytes(2, "little") + b"\x00"

    def _words(self, problems: List[str]) -> List[str]:
        measures = ["duration", "width", "height", "frame rate", "codec", "audio", "weight", "index", "loop"]
        return sorted(word for problem in problems for word in measures if problem.lower().startswith(word))

    @pytest.mark.parametrize("duration_s", [60.0, 90.0, 120.0])
    def test_a_good_main_cut_has_no_problem(self, duration_s: float) -> None:
        probe = self._probe(duration_s, self._video())

        assert CutProbe().main_problems(probe, 25_000_000, True) == []

    @pytest.mark.parametrize("duration_s", [59.0, 121.0])
    def test_a_main_cut_of_a_wrong_duration_is_reported_once(self, duration_s: float) -> None:
        problems = CutProbe().main_problems(self._probe(duration_s, self._video()), 1_000, True)

        assert len(problems) == 1, problems
        assert self._words(problems) == ["duration"]

    @pytest.mark.parametrize(
        ("word", "changes"),
        [
            ("width", {"width": 1280}),
            ("width", {"width": 3840}),
            ("height", {"height": 720}),
            ("height", {"height": 1200}),
            ("frame rate", {"r_frame_rate": "25/1"}),
            ("codec", {"codec_name": "hevc"}),
        ],
    )
    def test_a_main_cut_with_a_wrong_video_stream_is_reported_once(
        self, word: str, changes: Dict[str, JsonValue]
    ) -> None:
        probe = self._probe(90.0, {**self._video(), **changes})

        problems = CutProbe().main_problems(probe, 1_000, True)

        assert len(problems) == 1, problems
        assert self._words(problems) == [word]

    def test_a_main_cut_with_an_audio_stream_is_reported_once(self) -> None:
        probe = self._probe(90.0, self.AUDIO, self._video())

        problems = CutProbe().main_problems(probe, 1_000, True)

        assert len(problems) == 1, problems
        assert self._words(problems) == ["audio"]

    def test_a_main_cut_over_25_mb_is_reported_once(self) -> None:
        problems = CutProbe().main_problems(self._probe(90.0, self._video()), 25_000_001, True)

        assert len(problems) == 1, problems
        assert self._words(problems) == ["weight"]

    def test_a_main_cut_without_fast_start_is_reported_once(self) -> None:
        problems = CutProbe().main_problems(self._probe(90.0, self._video()), 1_000, False)

        assert len(problems) == 1, problems
        assert self._words(problems) == ["index"]

    def test_every_breach_of_a_main_cut_is_reported_once(self) -> None:
        probe = self._probe(5.0, self._video(640, 480, "25/1", "hevc"), self.AUDIO, self.AUDIO)

        problems = CutProbe().main_problems(probe, 25_000_001, False)

        assert len(problems) == 8, problems
        assert self._words(problems) == sorted(
            ["duration", "width", "height", "frame rate", "codec", "audio", "weight", "index"]
        )

    @pytest.mark.parametrize(("duration_s", "width"), [(10.0, 1200), (20.0, 800), (30.0, 1200)])
    def test_a_good_short_cut_has_no_problem(self, duration_s: float, width: int) -> None:
        probe = self._probe(duration_s, self._video(width, 450, "10/1", "gif"))

        assert CutProbe().short_problems(probe, 5_000_000, True) == []

    @pytest.mark.parametrize(
        ("word", "duration_s", "width", "size_bytes", "loops"),
        [
            ("duration", 9.0, 1200, 1_000, True),
            ("duration", 31.0, 1200, 1_000, True),
            ("width", 20.0, 1201, 1_000, True),
            ("weight", 20.0, 1200, 5_000_001, True),
            ("loop", 20.0, 1200, 1_000, False),
        ],
    )
    def test_each_breach_of_a_short_cut_is_reported_once(
        self, word: str, duration_s: float, width: int, size_bytes: int, loops: bool
    ) -> None:
        probe = self._probe(duration_s, self._video(width, 675, "10/1", "gif"))

        problems = CutProbe().short_problems(probe, size_bytes, loops)

        assert len(problems) == 1, problems
        assert self._words(problems) == [word]

    def test_an_index_before_the_media_is_a_fast_start(self) -> None:
        data = self._box(b"ftyp", b"isom") + self._box(b"moov", b"\x00" * 16) + self._box(b"mdat", b"\x01" * 32)

        assert CutProbe.faststart(data) is True

    def test_an_index_after_the_media_is_no_fast_start(self) -> None:
        data = self._box(b"ftyp", b"isom") + self._box(b"mdat", b"\x01" * 32) + self._box(b"moov", b"\x00" * 16)

        assert CutProbe.faststart(data) is False

    def test_the_fast_start_reads_only_the_top_level_boxes(self) -> None:
        named_in_media = self._box(b"mdat", self._box(b"moov")) + self._box(b"moov")
        named_in_padding = self._box(b"free", self._box(b"mdat")) + self._box(b"moov") + self._box(b"mdat")

        assert CutProbe.faststart(named_in_media) is False
        assert CutProbe.faststart(named_in_padding) is True

    def test_a_gif_with_a_loop_count_of_zero_loops(self) -> None:
        assert CutProbe.loops(self._gif(extension=self._netscape(0))) is True

    @pytest.mark.parametrize("count", [None, 1, 256])
    def test_a_gif_that_stops_does_not_loop(self, count: Optional[int]) -> None:
        extension = b"" if count is None else self._netscape(count)

        assert CutProbe.loops(self._gif(extension=extension)) is False

    @pytest.mark.parametrize(("header", "width"), [(b"GIF89a", 1200), (b"GIF87a", 640), (b"GIF89a", 258)])
    def test_the_width_of_a_gif_is_read_from_its_logical_screen(self, header: bytes, width: int) -> None:
        assert CutProbe.gif_width_px(self._gif(width, header)) == width

    @pytest.mark.parametrize("data", [b"", b"\x89PNG\r\n\x1a\n\x00\x00", b"GIF88a\xb0\x04\xa3\x02"])
    def test_the_width_of_what_is_no_gif_is_refused(self, data: bytes) -> None:
        with pytest.raises(ValueError, match=r"."):
            CutProbe.gif_width_px(data)

    def test_the_committed_gif_loops_is_at_most_1200_pixels_wide_and_5_mb(self) -> None:
        data = self.GIF.read_bytes()

        assert CutProbe.loops(data)
        assert CutProbe.gif_width_px(data) <= CutProbe.SHORT_WIDTH_PX_MAX
        assert len(data) <= CutProbe.SHORT_SIZE_BYTES_MAX
