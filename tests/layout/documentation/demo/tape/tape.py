from __future__ import annotations

# Standard library imports
import json
from typing import ClassVar, Dict, List, Tuple

# First-party imports
from tests.layout.documentation.demo.storyboard.scene import Scene
from tests.layout.documentation.demo.storyboard.storyboard import Storyboard


class RecordingTape:
    """The VHS tape that records the screencast (REQ-T11-09, D64).

    Attributes:
        PREPARATION (ClassVar[Tuple[str, ...]]): The only commands typed while hidden.
        SHELL (ClassVar[str]): The shell that VHS runs.
        HEADER (ClassVar[str]): The first line of the tape.
        storyboard (Storyboard): The script the tape is written from.
    """

    PREPARATION: ClassVar[Tuple[str, ...]] = ("export PS1='$ '", "clear")
    SHELL: ClassVar[str] = "bash"
    HEADER: ClassVar[str] = "# Written from packaging/demo/storyboard.yaml by RecordingTape: do not edit it by hand."

    def __init__(self, storyboard: Storyboard) -> None:
        """Keep the storyboard to write the tape from.

        Args:
            storyboard (Storyboard): The script of the screencast.
        """
        self.storyboard = storyboard

    ############################
    # Internal Helpers Methods #
    ############################

    @staticmethod
    def _type(command: str) -> List[str]:
        """Write the lines that type one command and run it.

        Args:
            command (str): The command.

        Returns:
            List[str]: The ``Type`` line, between backticks when the command holds a double quote, then ``Enter``.
        """
        quote = "`" if '"' in command else '"'
        return [f"Type {quote}{command}{quote}", "Enter"]

    def _settings(self) -> List[str]:
        """Write the ``Set`` lines of the style.

        Returns:
            List[str]: The lines, in their order.
        """
        style = self.storyboard.style
        theme = {"background": style.background, "foreground": style.foreground}
        return [
            f'Set Shell "{self.SHELL}"',
            f'Set FontFamily "{style.font}"',
            f"Set FontSize {style.font_size_px}",
            f"Set Width {style.width_px}",
            f"Set Height {style.height_px}",
            f"Set Framerate {style.frame_rate}",
            f"Set TypingSpeed {self.storyboard.typing_ms}ms",
            f"Set Theme {json.dumps(theme, sort_keys=True)}",
        ]

    def _scene(self, scene: Scene) -> List[str]:
        """Write the lines of one terminal scene.

        Args:
            scene (Scene): The terminal scene.

        Returns:
            List[str]: The command typed, the wait for the rest of the scene, then the screen cleared unseen.
        """
        command = str(scene.command)
        sleep_s = scene.duration_s - len(command) * self.storyboard.typing_ms / 1000
        return [*self._type(command), f"Sleep {sleep_s:.1f}s", "Hide", *self._type("clear"), "Show"]

    ############################
    # Publicly Exposed Methods #
    ############################

    def render(self) -> str:
        """Write the VHS tape of the storyboard.

        Returns:
            str: The tape, ending with a newline.

        Notes:
            - The tape has no ``Output`` line: ``render.sh`` gives the output file.
        """
        lines = [self.HEADER, *self._settings(), "Hide"]
        for command in self.PREPARATION:
            lines.extend(self._type(command))
        lines.append("Show")
        for scene in self.storyboard.terminal_scenes():
            lines.extend(self._scene(scene))
        return "\n".join(lines) + "\n"

    @staticmethod
    def typed(text: str) -> List[Tuple[bool, str]]:
        """Read every ``Type`` line of a tape.

        Args:
            text (str): The tape.

        Returns:
            List[Tuple[bool, str]]: For each line in order, whether it is shown and the text typed.

        Raises:
            ValueError: If the text of a ``Type`` line is not between double quotes or backticks.

        Notes:
            - A line that sets its own speed, such as ``Type@50ms``, is a ``Type`` line too.
        """
        shown = True
        found: List[Tuple[bool, str]] = []
        for line in (raw.strip() for raw in text.splitlines()):
            name, _, argument = line.partition(" ")
            if name in ("Hide", "Show"):
                shown = name == "Show"
            elif name.partition("@")[0] == "Type":
                value = argument.strip()
                if len(value) < 2 or value[0] not in '"`' or value[-1] != value[0]:
                    raise ValueError(f"Unquoted Type line: {line!r}.")
                found.append((shown, value[1:-1]))
        return found

    @staticmethod
    def shown_commands(text: str) -> List[str]:
        """List what a tape types on screen.

        Args:
            text (str): The tape.

        Returns:
            List[str]: The texts of the shown ``Type`` lines, in order.

        Raises:
            ValueError: If the text of a ``Type`` line is not quoted.
        """
        return [command for shown, command in RecordingTape.typed(text) if shown]

    @staticmethod
    def hidden_commands(text: str) -> List[str]:
        """List what a tape types off screen.

        Args:
            text (str): The tape.

        Returns:
            List[str]: The texts of the hidden ``Type`` lines, in order.

        Raises:
            ValueError: If the text of a ``Type`` line is not quoted.
        """
        return [command for shown, command in RecordingTape.typed(text) if not shown]

    @staticmethod
    def settings(text: str) -> Dict[str, str]:
        """Read the ``Set`` lines of a tape.

        Args:
            text (str): The tape.

        Returns:
            Dict[str, str]: Each name with its value, the surrounding double quotes removed.
        """
        found: Dict[str, str] = {}
        for line in text.splitlines():
            words = line.strip().split(" ", 2)
            if len(words) == 3 and words[0] == "Set":
                value = words[2].strip()
                quoted = len(value) >= 2 and value.startswith('"') and value.endswith('"')
                found[words[1]] = value[1:-1] if quoted else value
        return found
