from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List

# First-party imports
from tests.layout.documentation.demo.storyboard.scene import Scene
from tests.layout.documentation.demo.storyboard.storyboard import Storyboard


class DemoPage:
    """The checks of the demo page (REQ-T11-09 criterion 20, NFR-ACC-07).

    Attributes:
        PAGE (ClassVar[str]): The page, from the repository root.
        VIDEO (ClassVar[str]): The main cut.
        CAPTIONS (ClassVar[str]): The captions of the main cut.
        POSTER (ClassVar[str]): The poster image.
        PLAYER (ClassVar[re.Pattern[str]]): A ``video`` element: its attributes and its content.
        TAG (ClassVar[re.Pattern[str]]): An opening tag: its name and its attributes.
        ATTRIBUTE (ClassVar[re.Pattern[str]]): One attribute: its name and its value.
        COMMENT (ClassVar[re.Pattern[str]]): An HTML comment.
        ITEM (ClassVar[re.Pattern[str]]): A line of an ordered list, with its content.
    """

    PAGE: ClassVar[str] = "docs/demo/index.md"
    VIDEO: ClassVar[str] = "hscaffold-demo.mp4"
    CAPTIONS: ClassVar[str] = "hscaffold-demo.vtt"
    POSTER: ClassVar[str] = "poster.svg"
    PLAYER: ClassVar[re.Pattern[str]] = re.compile(r"<video\b((?:[^>\"]|\"[^\"]*\")*)>(.*?)</video>", re.DOTALL)
    TAG: ClassVar[re.Pattern[str]] = re.compile(r"<([a-z]+)\b((?:[^>\"]|\"[^\"]*\")*)>")
    ATTRIBUTE: ClassVar[re.Pattern[str]] = re.compile(r"([^\s=\"/]+)(?:=\"([^\"]*)\")?")
    COMMENT: ClassVar[re.Pattern[str]] = re.compile(r"<!--.*?-->", re.DOTALL)
    ITEM: ClassVar[re.Pattern[str]] = re.compile(r"^\d+\. (.*)$", re.MULTILINE)

    ############################
    # Internal Helpers Methods #
    ############################

    def _attributes(self, written: str) -> Dict[str, str]:
        """Read the attributes of a tag.

        Args:
            written (str): The text of the tag after its name.

        Returns:
            Dict[str, str]: The value of each attribute, empty for one written without a value.
        """
        return {name: value for name, value in self.ATTRIBUTE.findall(written)}

    def _player_problems(self, text: str) -> List[str]:
        """Judge the video player of the page.

        Args:
            text (str): The page.

        Returns:
            List[str]: The problems.
        """
        players = [
            (self._attributes(written), content) for written, content in self.PLAYER.findall(self.COMMENT.sub("", text))
        ]
        complete = [player for player in players if "controls" in player[0] and player[0].get("poster") == self.POSTER]
        problems: List[str] = []
        if not complete:
            problems.append(f"No video element has controls and the poster {self.POSTER}.")
        content = (complete or players or [({}, "")])[0][1]
        tags = [(name, self._attributes(written)) for name, written in self.TAG.findall(content)]
        sources = [attributes for name, attributes in tags if name == "source"]
        tracks = [attributes for name, attributes in tags if name == "track"]
        images = [attributes for name, attributes in tags if name == "img"]
        if not any(found.get("src") == self.VIDEO and found.get("type") == "video/mp4" for found in sources):
            problems.append(f"The video has no MP4 source {self.VIDEO}.")
        if not any(
            found.get("kind") == "captions"
            and found.get("src") == self.CAPTIONS
            and found.get("srclang") == "en"
            and found.get("label")
            for found in tracks
        ):
            problems.append(f"The video has no labelled English captions track {self.CAPTIONS}.")
        if not any(found.get("src") == self.POSTER and found.get("alt", "").strip() for found in images):
            problems.append(f"The video has no image {self.POSTER} with a text alternative.")
        return problems

    def _holds(self, item: str, scene: Scene) -> bool:
        """Say whether a list item tells of a scene.

        Args:
            item (str): The content of the item.
            scene (Scene): The scene.

        Returns:
            bool: Whether the item holds the caption and the chapter link of the scene.
        """
        return " ".join(scene.caption) in item and f"](../manual/{scene.chapter})" in item

    def _list_problems(self, text: str, scenes: List[Scene]) -> List[str]:
        """Judge the ordered list of the scenes.

        Args:
            text (str): The page.
            scenes (List[Scene]): The scenes, in storyboard order.

        Returns:
            List[str]: One problem for each missing, misplaced or surplus item.

        Notes:
            The scenes found are the longest run of them that the items hold in order, so that one moved item is one
            problem wherever it went.
        """
        items: List[str] = self.ITEM.findall(self.COMMENT.sub("", text))
        best = [[0] * (len(items) + 1) for _ in range(len(scenes) + 1)]
        for row in reversed(range(len(scenes))):
            for column in reversed(range(len(items))):
                matched = best[row + 1][column + 1] + 1 if self._holds(items[column], scenes[row]) else 0
                best[row][column] = max(matched, best[row + 1][column], best[row][column + 1])
        problems: List[str] = []
        row, column = 0, 0
        while row < len(scenes):
            if (
                column < len(items)
                and self._holds(items[column], scenes[row])
                and best[row][column] == best[row + 1][column + 1] + 1
            ):
                row, column = row + 1, column + 1
                continue
            if column < len(items) and best[row][column] == best[row][column + 1]:
                column += 1
                continue
            problems.append(f"The list has no item in place for the scene {scenes[row].id}.")
            row += 1
        surplus = len(items) - len(scenes)
        problems += ["The list holds an item more than there are scenes."] * max(surplus, 0)
        return problems

    ############################
    # Publicly Exposed Methods #
    ############################

    def problems(self, text: str, storyboard: Storyboard) -> List[str]:
        """Judge the demo page.

        Args:
            text (str): The content of the page.
            storyboard (Storyboard): The script.

        Returns:
            List[str]: One sentence for each problem.
        """
        problems: List[str] = []
        if not text.startswith("# "):
            problems.append("The first line is not a title.")
        return problems + self._player_problems(text) + self._list_problems(text, storyboard.scenes)
