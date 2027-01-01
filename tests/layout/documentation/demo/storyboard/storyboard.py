from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from tests.layout.documentation.demo.storyboard.scene import Scene
from tests.layout.documentation.demo.storyboard.style import Style


class Storyboard(NamedTuple):
    """The script of the screencast, as ``packaging/demo/storyboard.yaml`` states it (REQ-T11-09).

    Attributes:
        version (str): The version of the engine shown.
        typing_ms (int): The delay between two typed characters.
        short_start_s (float): Where the short cut starts.
        short_end_s (float): Where the short cut ends.
        style (Style): The look of the screencast.
        scenes (List[Scene]): The scenes, in file order.
    """

    version: str
    typing_ms: int
    short_start_s: float
    short_end_s: float
    style: Style
    scenes: List[Scene]

    ############################
    # Internal Helpers Methods #
    ############################

    @staticmethod
    def _mapping(
        value: JsonValue, name: str, required: Tuple[str, ...], optional: Tuple[str, ...] = ()
    ) -> Dict[str, JsonValue]:
        """Check that a value is a mapping holding the expected keys.

        Args:
            value (JsonValue): The value read.
            name (str): The key that holds the value, for the message.
            required (Tuple[str, ...]): The keys that must be there.
            optional (Tuple[str, ...]): The keys that may be there.

        Returns:
            Dict[str, JsonValue]: The mapping.

        Raises:
            ValueError: If the value is not a mapping, a key is unknown or a required key is missing.
        """
        if not isinstance(value, dict):
            raise ValueError(f"{name} must be a mapping.")
        unknown = [str(key) for key in value if key not in required + optional]
        if unknown:
            raise ValueError(f"Unknown key in {name}: {', '.join(unknown)}.")
        missing = [key for key in required if key not in value]
        if missing:
            raise ValueError(f"Missing key in {name}: {', '.join(missing)}.")
        return value

    @staticmethod
    def _text(values: Dict[str, JsonValue], key: str) -> str:
        """Give the string held by a key.

        Args:
            values (Dict[str, JsonValue]): The mapping read.
            key (str): The key.

        Returns:
            str: The string.

        Raises:
            ValueError: If the value is not a string.
        """
        value = values[key]
        if not isinstance(value, str):
            raise ValueError(f"{key} must be a string.")
        return value

    @staticmethod
    def _optional_text(values: Dict[str, JsonValue], key: str) -> Optional[str]:
        """Give the string held by a key that may be absent.

        Args:
            values (Dict[str, JsonValue]): The mapping read.
            key (str): The key.

        Returns:
            Optional[str]: The string, ``None`` when the key is absent.

        Raises:
            ValueError: If the key is there and its value is not a string.
        """
        return Storyboard._text(values, key) if key in values else None

    @staticmethod
    def _integer(values: Dict[str, JsonValue], key: str) -> int:
        """Give the integer held by a key.

        Args:
            values (Dict[str, JsonValue]): The mapping read.
            key (str): The key.

        Returns:
            int: The integer.

        Raises:
            ValueError: If the value is not an integer.
        """
        value = values[key]
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{key} must be an integer.")
        return value

    @staticmethod
    def _number(values: Dict[str, JsonValue], key: str) -> float:
        """Give the number held by a key.

        Args:
            values (Dict[str, JsonValue]): The mapping read.
            key (str): The key.

        Returns:
            float: The number.

        Raises:
            ValueError: If the value is not a number.
        """
        value = values[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{key} must be a number.")
        return float(value)

    @staticmethod
    def _style(value: JsonValue) -> Style:
        """Read the style of the storyboard.

        Args:
            value (JsonValue): The value of the key ``style``.

        Returns:
            Style: The style.

        Raises:
            ValueError: If the style is not as expected.
        """
        texts: Tuple[str, ...] = ("font", "font-version", "font-licence", "background", "foreground", "accent")
        texts += ("caption-foreground", "caption-background", "prompt")
        integers = ("font-size-px", "columns", "width-px", "height-px", "frame-rate")
        values = Storyboard._mapping(value, "style", texts + integers)
        return Style(
            font=Storyboard._text(values, "font"),
            font_version=Storyboard._text(values, "font-version"),
            font_licence=Storyboard._text(values, "font-licence"),
            font_size_px=Storyboard._integer(values, "font-size-px"),
            columns=Storyboard._integer(values, "columns"),
            width_px=Storyboard._integer(values, "width-px"),
            height_px=Storyboard._integer(values, "height-px"),
            frame_rate=Storyboard._integer(values, "frame-rate"),
            background=Storyboard._text(values, "background"),
            foreground=Storyboard._text(values, "foreground"),
            accent=Storyboard._text(values, "accent"),
            caption_foreground=Storyboard._text(values, "caption-foreground"),
            caption_background=Storyboard._text(values, "caption-background"),
            prompt=Storyboard._text(values, "prompt"),
        )

    @staticmethod
    def _scene(value: JsonValue) -> Scene:
        """Read one scene of the storyboard.

        Args:
            value (JsonValue): One item of the key ``scenes``.

        Returns:
            Scene: The scene.

        Raises:
            ValueError: If the scene is not as expected.
        """
        required = ("id", "kind", "duration-s", "caption", "chapter")
        values = Storyboard._mapping(value, "scenes", required, ("command", "card", "topic", "not-live"))
        caption = values["caption"]
        if not isinstance(caption, list) or not all(isinstance(line, str) for line in caption):
            raise ValueError("caption must be a list of strings.")
        scene = Scene(
            id=Storyboard._text(values, "id"),
            kind=Storyboard._text(values, "kind"),
            duration_s=Storyboard._number(values, "duration-s"),
            caption=[str(line) for line in caption],
            chapter=Storyboard._text(values, "chapter"),
            command=Storyboard._optional_text(values, "command"),
            card=Storyboard._optional_text(values, "card"),
            topic=Storyboard._optional_text(values, "topic"),
            not_live=Storyboard._optional_text(values, "not-live"),
        )
        if scene.kind not in ("card", "terminal"):
            raise ValueError(f"Invalid kind: {scene.kind!r}. Must be card or terminal.")
        if scene.kind == "terminal" and scene.command is None:
            raise ValueError(f"Missing key in the terminal scene {scene.id}: command.")
        if scene.kind == "card" and scene.card is None:
            raise ValueError(f"Missing key in the card scene {scene.id}: card.")
        return scene

    ############################
    # Publicly Exposed Methods #
    ############################

    @staticmethod
    def read(path: Path) -> Storyboard:
        """Read a storyboard file, judging the types of its values but not their bounds.

        Args:
            path (Path): The YAML file.

        Returns:
            Storyboard: The storyboard.

        Raises:
            ValueError: If the file is not a storyboard, with the key at fault named.
        """
        document: JsonValue = yaml.safe_load(path.read_text(encoding="utf-8"))
        required = ("version", "typing-ms", "short-cut", "style", "scenes")
        values = Storyboard._mapping(document, "the storyboard", required)
        short_cut = Storyboard._mapping(values["short-cut"], "short-cut", ("start-s", "end-s"))
        listed = values["scenes"]
        if not isinstance(listed, list):
            raise ValueError("scenes must be a list.")
        scenes = [Storyboard._scene(item) for item in listed]
        ids = [scene.id for scene in scenes]
        repeated = sorted({identifier for identifier in ids if ids.count(identifier) > 1})
        if repeated:
            raise ValueError(f"Two scenes share an id: {', '.join(repeated)}.")
        return Storyboard(
            version=Storyboard._text(values, "version"),
            typing_ms=Storyboard._integer(values, "typing-ms"),
            short_start_s=Storyboard._number(short_cut, "start-s"),
            short_end_s=Storyboard._number(short_cut, "end-s"),
            style=Storyboard._style(values["style"]),
            scenes=scenes,
        )

    def total_s(self) -> float:
        """Add up the durations of the scenes.

        Returns:
            float: The length of the screencast.
        """
        return sum(scene.duration_s for scene in self.scenes)

    def start_s(self, index: int) -> float:
        """Give the time at which a scene starts.

        Args:
            index (int): The position of the scene in ``scenes``.

        Returns:
            float: The sum of the durations of the scenes before it.
        """
        return sum(scene.duration_s for scene in self.scenes[:index])

    def terminal_scenes(self) -> List[Scene]:
        """List the terminal scenes.

        Returns:
            List[Scene]: The terminal scenes, in storyboard order.
        """
        return [scene for scene in self.scenes if scene.kind == "terminal"]

    def card_scenes(self) -> List[Scene]:
        """List the card scenes.

        Returns:
            List[Scene]: The card scenes, in storyboard order.
        """
        return [scene for scene in self.scenes if scene.kind == "card"]
