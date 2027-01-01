from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List

# Third-party imports
from pydantic import JsonValue


class CutProbe:
    """The judge of the two cuts of the screencast, from their ffprobe JSON and their bytes.

    Attributes:
        MAIN_DURATION_S_MIN (ClassVar[float]): Shortest main cut.
        MAIN_DURATION_S_MAX (ClassVar[float]): Longest main cut.
        MAIN_WIDTH_PX (ClassVar[int]): Width of the main cut.
        MAIN_HEIGHT_PX (ClassVar[int]): Height of the main cut.
        MAIN_FRAME_RATE (ClassVar[int]): Frames a second of the main cut.
        MAIN_CODEC (ClassVar[str]): Video codec of the main cut.
        MAIN_SIZE_BYTES_MAX (ClassVar[int]): Heaviest main cut.
        SHORT_DURATION_S_MIN (ClassVar[float]): Shortest GIF.
        SHORT_DURATION_S_MAX (ClassVar[float]): Longest GIF.
        SHORT_WIDTH_PX_MAX (ClassVar[int]): Widest GIF.
        SHORT_SIZE_BYTES_MAX (ClassVar[int]): Heaviest GIF.
        BOX_HEADER_SIZE_BYTES (ClassVar[int]): Size of an MP4 box header with a 32-bit size.
        LONG_BOX_HEADER_SIZE_BYTES (ClassVar[int]): Size of an MP4 box header with a 64-bit size.
        GIF_SIGNATURES (ClassVar[List[bytes]]): The first six bytes of a GIF.
        GIF_LOOP_EXTENSION (ClassVar[bytes]): Start of the NETSCAPE2.0 application extension.
        GIF_LOOP_FOREVER (ClassVar[bytes]): Sub-block of that extension with a loop count of 0.
    """

    MAIN_DURATION_S_MIN: ClassVar[float] = 60.0
    MAIN_DURATION_S_MAX: ClassVar[float] = 120.0
    MAIN_WIDTH_PX: ClassVar[int] = 1920
    MAIN_HEIGHT_PX: ClassVar[int] = 1080
    MAIN_FRAME_RATE: ClassVar[int] = 30
    MAIN_CODEC: ClassVar[str] = "h264"
    MAIN_SIZE_BYTES_MAX: ClassVar[int] = 25_000_000
    SHORT_DURATION_S_MIN: ClassVar[float] = 10.0
    SHORT_DURATION_S_MAX: ClassVar[float] = 30.0
    SHORT_WIDTH_PX_MAX: ClassVar[int] = 1200
    SHORT_SIZE_BYTES_MAX: ClassVar[int] = 5_000_000
    BOX_HEADER_SIZE_BYTES: ClassVar[int] = 8
    LONG_BOX_HEADER_SIZE_BYTES: ClassVar[int] = 16
    GIF_SIGNATURES: ClassVar[List[bytes]] = [b"GIF87a", b"GIF89a"]
    GIF_LOOP_EXTENSION: ClassVar[bytes] = b"\x21\xff\x0bNETSCAPE2.0"
    GIF_LOOP_FOREVER: ClassVar[bytes] = b"\x03\x01\x00\x00"

    ############################
    # Internal Helpers Methods #
    ############################

    def _duration_s(self, probe: Dict[str, JsonValue]) -> float:
        """Read the duration of a probed file.

        Args:
            probe (Dict[str, JsonValue]): The ffprobe JSON.

        Returns:
            float: ``format.duration`` in seconds, 0 when the probe states none.
        """
        section = probe.get("format")
        duration = section.get("duration") if isinstance(section, dict) else None
        return float(duration) if isinstance(duration, str) else 0.0

    def _streams(self, probe: Dict[str, JsonValue], kind: str) -> List[Dict[str, JsonValue]]:
        """List the streams of one type.

        Args:
            probe (Dict[str, JsonValue]): The ffprobe JSON.
            kind (str): The ``codec_type`` wanted.

        Returns:
            List[Dict[str, JsonValue]]: The streams of that type, in the order of the file.
        """
        streams = probe.get("streams")
        if not isinstance(streams, list):
            return []
        return [stream for stream in streams if isinstance(stream, dict) and stream.get("codec_type") == kind]

    def _video(self, probe: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Pick the first video stream.

        Args:
            probe (Dict[str, JsonValue]): The ffprobe JSON.

        Returns:
            Dict[str, JsonValue]: The stream, empty when the file has no video.
        """
        videos = self._streams(probe, "video")
        return videos[0] if videos else {}

    ############################
    # Publicly Exposed Methods #
    ############################

    def main_problems(self, probe: Dict[str, JsonValue], size_bytes: int, faststart: bool) -> List[str]:
        """List the breaches of the main cut.

        Args:
            probe (Dict[str, JsonValue]): The ffprobe JSON, with its format and its streams.
            size_bytes (int): Size of the file.
            faststart (bool): Whether the index comes before the media.

        Returns:
            List[str]: One sentence per breach, each starting with its measure word.
        """
        problems: List[str] = []
        duration_s = self._duration_s(probe)
        video = self._video(probe)
        if not self.MAIN_DURATION_S_MIN <= duration_s <= self.MAIN_DURATION_S_MAX:
            problems.append(
                f"Duration is {duration_s} s, not {self.MAIN_DURATION_S_MIN} to {self.MAIN_DURATION_S_MAX} s."
            )
        if video.get("width") != self.MAIN_WIDTH_PX:
            problems.append(f"Width is {video.get('width')!r} pixels, not {self.MAIN_WIDTH_PX}.")
        if video.get("height") != self.MAIN_HEIGHT_PX:
            problems.append(f"Height is {video.get('height')!r} pixels, not {self.MAIN_HEIGHT_PX}.")
        if video.get("r_frame_rate") != f"{self.MAIN_FRAME_RATE}/1":
            problems.append(f"Frame rate is {video.get('r_frame_rate')!r}, not {self.MAIN_FRAME_RATE}.")
        if video.get("codec_name") != self.MAIN_CODEC:
            problems.append(f"Codec is {video.get('codec_name')!r}, not {self.MAIN_CODEC}.")
        if self._streams(probe, "audio"):
            problems.append("Audio track found, and the cut must have none.")
        if size_bytes > self.MAIN_SIZE_BYTES_MAX:
            problems.append(f"Weight is {size_bytes} bytes, over {self.MAIN_SIZE_BYTES_MAX}.")
        if not faststart:
            problems.append("Index comes after the media, so the cut cannot play while it loads.")
        return problems

    def short_problems(self, probe: Dict[str, JsonValue], size_bytes: int, loops: bool) -> List[str]:
        """List the breaches of the GIF.

        Args:
            probe (Dict[str, JsonValue]): The ffprobe JSON, with its format and its streams.
            size_bytes (int): Size of the file.
            loops (bool): Whether the GIF plays again for ever.

        Returns:
            List[str]: One sentence per breach, each starting with its measure word.
        """
        problems: List[str] = []
        duration_s = self._duration_s(probe)
        width = self._video(probe).get("width")
        if not self.SHORT_DURATION_S_MIN <= duration_s <= self.SHORT_DURATION_S_MAX:
            problems.append(
                f"Duration is {duration_s} s, not {self.SHORT_DURATION_S_MIN} to {self.SHORT_DURATION_S_MAX} s."
            )
        if not isinstance(width, int) or width > self.SHORT_WIDTH_PX_MAX:
            problems.append(f"Width is {width!r} pixels, not at most {self.SHORT_WIDTH_PX_MAX}.")
        if size_bytes > self.SHORT_SIZE_BYTES_MAX:
            problems.append(f"Weight is {size_bytes} bytes, over {self.SHORT_SIZE_BYTES_MAX}.")
        if not loops:
            problems.append("Loop is missing, so the GIF stops after it has played.")
        return problems

    @staticmethod
    def faststart(data: bytes) -> bool:
        """Tell whether an MP4 file holds its index before its media.

        Args:
            data (bytes): The content of the file.

        Returns:
            bool: True when the top-level ``moov`` box comes before the top-level ``mdat`` box.
        """
        offset = 0
        indexed = False
        while offset + CutProbe.BOX_HEADER_SIZE_BYTES <= len(data):
            size_bytes = int.from_bytes(data[offset : offset + 4], "big")
            kind = data[offset + 4 : offset + CutProbe.BOX_HEADER_SIZE_BYTES]
            header_size_bytes = CutProbe.BOX_HEADER_SIZE_BYTES
            if size_bytes == 1:
                header_size_bytes = CutProbe.LONG_BOX_HEADER_SIZE_BYTES
                size_bytes = int.from_bytes(data[offset + CutProbe.BOX_HEADER_SIZE_BYTES : offset + 16], "big")
            if kind == b"mdat":
                return indexed
            indexed = indexed or kind == b"moov"
            if size_bytes < header_size_bytes:
                break
            offset += size_bytes
        return False

    @staticmethod
    def loops(data: bytes) -> bool:
        """Tell whether a GIF plays again for ever.

        Args:
            data (bytes): The content of the file.

        Returns:
            bool: True when a ``NETSCAPE2.0`` application extension has a loop count of 0.
        """
        start = data.find(CutProbe.GIF_LOOP_EXTENSION)
        if start < 0:
            return False
        return data[start + len(CutProbe.GIF_LOOP_EXTENSION) :].startswith(CutProbe.GIF_LOOP_FOREVER)

    @staticmethod
    def gif_width_px(data: bytes) -> int:
        """Read the logical screen width of a GIF.

        Args:
            data (bytes): The content of the file.

        Returns:
            int: The width in pixels.

        Raises:
            ValueError: If the data does not start with a GIF signature and its screen width.
        """
        if data[:6] not in CutProbe.GIF_SIGNATURES or len(data) < 8:
            raise ValueError("The data is no GIF.")
        return int.from_bytes(data[6:8], "little")
