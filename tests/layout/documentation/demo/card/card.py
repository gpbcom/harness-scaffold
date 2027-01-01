from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple
from xml.etree import ElementTree

# First-party imports
from tests.layout.documentation.demo.storyboard.scene import Scene
from tests.layout.documentation.demo.storyboard.storyboard import Storyboard


class TitleCard:
    """The checks of the SVG title cards of the screencast (REQ-T11-09 criteria 1 and 15, D23).

    Attributes:
        FOLDER (ClassVar[str]): The folder of the cards, from the repository root.
        LOGO (ClassVar[str]): The logo, whose texts the opening card shows.
        MARK (ClassVar[str]): The mark, whose paths the opening card draws.
        INSTALL (ClassVar[str]): The install page of the manual.
        SITE (ClassVar[str]): The configuration of the site, which holds the two addresses.
        ADDRESS (ClassVar[re.Pattern[str]]): A line of the configuration that holds an address.
        ADDRESS_KEYS (ClassVar[Tuple[str, ...]]): The keys of the two addresses, in the order they are given.
        DEFAULT_FILL (ClassVar[str]): The fill SVG gives to a text that states none.
        root (Path): The repository root.
    """

    FOLDER: ClassVar[str] = "packaging/demo/card"
    LOGO: ClassVar[str] = "assets/logo.svg"
    MARK: ClassVar[str] = "assets/logo-mark.svg"
    INSTALL: ClassVar[str] = "docs/manual/install.md"
    SITE: ClassVar[str] = "mkdocs.yml"
    ADDRESS: ClassVar[re.Pattern[str]] = re.compile(r"^(site_url|repo_url):\s*(\S+)$")
    ADDRESS_KEYS: ClassVar[Tuple[str, ...]] = ("site_url", "repo_url")
    DEFAULT_FILL: ClassVar[str] = "#000000"

    def __init__(self, root: Path) -> None:
        """Keep the repository whose cards are checked.

        Args:
            root (Path): The repository root.
        """
        self.root = root

    ############################
    # Internal Helpers Methods #
    ############################

    @staticmethod
    def _tag(element: ElementTree.Element) -> str:
        """Give the name of an element without its namespace.

        Args:
            element (ElementTree.Element): The element.

        Returns:
            str: The local name.
        """
        return element.tag.rsplit("}", 1)[-1]

    @staticmethod
    def _elements(svg: str, tag: str) -> List[ElementTree.Element]:
        """List the elements of one name, in document order.

        Args:
            svg (str): The SVG document.
            tag (str): The local name looked for.

        Returns:
            List[ElementTree.Element]: The elements.
        """
        return [element for element in ElementTree.fromstring(svg).iter() if TitleCard._tag(element) == tag]

    @staticmethod
    def _fills(element: ElementTree.Element, inherited: str) -> List[str]:
        """List the fills of the texts at and below an element.

        Args:
            element (ElementTree.Element): The element.
            inherited (str): The fill of the nearest ancestor that has one.

        Returns:
            List[str]: One fill for each text, in document order.
        """
        fill = element.get("fill", inherited)
        if TitleCard._tag(element) == "text":
            return [fill]
        return [found for child in element for found in TitleCard._fills(child, fill)]

    @staticmethod
    def _length(value: str, whole: float) -> Optional[float]:
        """Read a length of a rectangle.

        Args:
            value (str): The attribute, as a number, a number of pixels or a percentage.
            whole (float): The length a percentage is taken of.

        Returns:
            Optional[float]: The length, ``None`` when it cannot be read.
        """
        try:
            if value.endswith("%"):
                return float(value[:-1]) * whole / 100
            return float(value.removesuffix("px"))
        except ValueError:
            return None

    @staticmethod
    def _covers(rectangle: ElementTree.Element, view_box: List[float]) -> bool:
        """Say whether a rectangle covers the whole view box.

        Args:
            rectangle (ElementTree.Element): The ``rect`` element.
            view_box (List[float]): The left, top, width and height of the view box.

        Returns:
            bool: Whether no part of the view box is left out.
        """
        left, top, width, height = view_box
        x = TitleCard._length(rectangle.get("x", "0"), width)
        y = TitleCard._length(rectangle.get("y", "0"), height)
        wide = TitleCard._length(rectangle.get("width", "0"), width)
        high = TitleCard._length(rectangle.get("height", "0"), height)
        if x is None or y is None or wide is None or high is None:
            return False
        return x <= left and y <= top and x + wide >= left + width and y + high >= top + height

    def _read(self, name: str) -> str:
        """Read a file of the repository.

        Args:
            name (str): The path from the repository root.

        Returns:
            str: Its content.
        """
        return (self.root / name).read_text(encoding="utf-8")

    def _frame_problems(self, svg: str, storyboard: Storyboard) -> List[str]:
        """Judge the size and the background of a card.

        Args:
            svg (str): The card.
            storyboard (Storyboard): The script, which holds the style.

        Returns:
            List[str]: The problems.
        """
        problems: List[str] = []
        style = storyboard.style
        view_box = f"0 0 {style.width_px} {style.height_px}"
        if " ".join(ElementTree.fromstring(svg).get("viewBox", "").split()) != view_box:
            problems.append(f"the viewBox is not {view_box!r}.")
        background = TitleCard.background(svg)
        if background is None or background.lower() != style.background.lower():
            problems.append(f"the background is not {style.background}.")
        return problems

    def _opening_problems(self, svg: str) -> List[str]:
        """Judge the logo and its tagline on the opening card.

        Args:
            svg (str): The card.

        Returns:
            List[str]: The problems.
        """
        drawn = {path.get("d") for path in TitleCard._elements(svg, "path")}
        shown = TitleCard.texts(svg)
        problems = [
            f"a path of {self.MARK} is missing: {path.get('d')}."
            for path in TitleCard._elements(self._read(self.MARK), "path")
            if path.get("d") not in drawn
        ]
        problems += [
            f"a text of {self.LOGO} is missing: {text}."
            for text in TitleCard.texts(self._read(self.LOGO))
            if text not in shown
        ]
        return problems

    def _closing_problems(self, svg: str, version: str) -> List[str]:
        """Judge the install command, the addresses and the version on the closing card.

        Args:
            svg (str): The card.
            version (str): The version the storyboard shows.

        Returns:
            List[str]: The problems.
        """
        shown = TitleCard.texts(svg)
        problems: List[str] = []
        if not any(command in text for command in self.install_commands() for text in shown):
            problems.append(f"no install command of {self.INSTALL} is shown.")
        problems += [
            f"the address {address} is missing."
            for address in self.addresses()
            if not any(address in text for text in shown)
        ]
        if not any(version in text for text in shown):
            problems.append(f"the version {version} is missing.")
        return problems

    def _scene_problems(self, scene: Scene, storyboard: Storyboard) -> List[str]:
        """Judge the card of one card scene.

        Args:
            scene (Scene): The card scene.
            storyboard (Storyboard): The script.

        Returns:
            List[str]: The problems, each starting with the card file.
        """
        cards = storyboard.card_scenes()
        path = self.root / self.FOLDER / str(scene.card)
        if not path.is_file():
            return [f"{scene.card}: the file is missing from {self.FOLDER}."]
        svg = path.read_text(encoding="utf-8")
        problems = self._frame_problems(svg, storyboard)
        if scene == cards[0]:
            problems += self._opening_problems(svg)
        if scene == cards[-1]:
            problems += self._closing_problems(svg, storyboard.version)
        return [f"{scene.card}: {problem}" for problem in problems]

    ############################
    # Publicly Exposed Methods #
    ############################

    @staticmethod
    def texts(svg: str) -> List[str]:
        """List the texts of an SVG document.

        Args:
            svg (str): The document.

        Returns:
            List[str]: The text of each ``text`` element, its spans joined by one space and its whitespace collapsed.
        """
        return [" ".join(" ".join(element.itertext()).split()) for element in TitleCard._elements(svg, "text")]

    @staticmethod
    def text_fills(svg: str) -> List[str]:
        """List the fills of the texts of an SVG document.

        Args:
            svg (str): The document.

        Returns:
            List[str]: For each ``text`` element, its fill or that of its nearest ancestor that has one.
        """
        return TitleCard._fills(ElementTree.fromstring(svg), TitleCard.DEFAULT_FILL)

    @staticmethod
    def background(svg: str) -> Optional[str]:
        """Give the background of an SVG document.

        Args:
            svg (str): The document.

        Returns:
            Optional[str]: The fill of the first rectangle that covers the whole view box, ``None`` when there is none.
        """
        view_box = [float(part) for part in ElementTree.fromstring(svg).get("viewBox", "").split()]
        if len(view_box) != 4:
            return None
        for rectangle in TitleCard._elements(svg, "rect"):
            if TitleCard._covers(rectangle, view_box):
                return rectangle.get("fill")
        return None

    def install_commands(self) -> List[str]:
        """List the install commands of the manual.

        Returns:
            List[str]: The non-empty lines of the ``shell`` blocks of the install page, stripped.
        """
        commands: List[str] = []
        shell = False
        for line in (text.strip() for text in self._read(self.INSTALL).splitlines()):
            if line.startswith("```"):
                shell = line == "```shell"
            elif shell and line:
                commands.append(line)
        return commands

    def addresses(self) -> List[str]:
        """Give the addresses of the site and of the repository.

        Returns:
            List[str]: ``site_url`` then ``repo_url``, without their scheme and trailing slash.

        Raises:
            ValueError: If the configuration of the site lacks one of them.
        """
        matches = [self.ADDRESS.match(line) for line in self._read(self.SITE).splitlines()]
        found = {match.group(1): match.group(2) for match in matches if match}
        missing = [key for key in self.ADDRESS_KEYS if key not in found]
        if missing:
            raise ValueError(f"Missing key in {self.SITE}: {', '.join(missing)}.")
        return [found[key].removeprefix("https://").removesuffix("/") for key in self.ADDRESS_KEYS]

    def problems(self, storyboard: Storyboard) -> List[str]:
        """Judge the cards of every card scene.

        Args:
            storyboard (Storyboard): The script.

        Returns:
            List[str]: ``<card file>: <problem>`` for each problem.
        """
        return [problem for scene in storyboard.card_scenes() for problem in self._scene_problems(scene, storyboard)]
