from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.spec.tree.tree import SpecTree


class ContradictionProject:
    """A project in ``tmp_path`` whose specifications folder holds two pages that contradict each other.

    The first page by relative path is the business rule BR-F4-01, which says 5 seconds, and the second is the use case
    UC-F4-01, which says 10 seconds. Each statement cites both IDs.

    Attributes:
        FEATURE (str): The feature folder, below the specifications folder.
        FIRST (str): The relative path of the first page.
        SECOND (str): The relative path of the second page.
        FIRST_LINE (int): The line of the statement of the first page, from 1.
        SECOND_LINE (int): The line of the statement of the second page, from 1.
        CONFIG (Dict[str, JsonValue]): A valid configuration with no AI tool.
        root (Path): The project root.
        specs (Path): The specifications folder.
    """

    FEATURE = "02-functional/f04-specifications"
    FIRST = f"{FEATURE}/business-rules/br-f4-01-first-rule.md"
    SECOND = f"{FEATURE}/use-cases/uc-f4-01-second-case.md"
    FIRST_LINE = 3
    SECOND_LINE = 3
    CONFIG: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [],
    }

    def __init__(self, tmp_path: Path) -> None:
        self.root = tmp_path / "project"
        self.specs = self.root / "docs" / "specs"
        self.write(self.FIRST, self.page("BR-F4-01", "First rule", "5 seconds"))
        self.write(self.SECOND, self.page("UC-F4-01", "Second case", "10 seconds"))

    ############################
    # Publicly Exposed Methods #
    ############################

    def page(self, spec_id: str, name: str, value: str, cited: str = "UC-F4-01 and BR-F4-01") -> str:
        """Build a page with a title and one statement, on its third line.

        Args:
            spec_id (str): The ID of the page.
            name (str): The name of the page.
            value (str): The duration the statement gives.
            cited (str): The IDs the statement cites.

        Returns:
            str: The text of the page.
        """
        return f"# {spec_id} {name}\n\nThe timeout is {value}, see {cited}.\n"

    def write(self, relative: str, text: str) -> Path:
        """Write a page below the specifications folder, with its folders.

        Args:
            relative (str): The path of the page, relative to the specifications folder.
            text (str): The text of the page.

        Returns:
            Path: The file.
        """
        path = self.specs / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def read(self, relative: str) -> str:
        """Read a page.

        Args:
            relative (str): The path of the page, relative to the specifications folder.

        Returns:
            str: The text of the page.
        """
        return (self.specs / relative).read_text(encoding="utf-8")

    def tree(self) -> SpecTree:
        """Read every page of the specifications folder into a tree.

        Returns:
            SpecTree: The tree.
        """
        tree = SpecTree(self.specs)
        for path in tree.paths():
            tree.add(path)
        return tree

    def config(self) -> HarnessConfig:
        """Build a valid configuration with no AI tool.

        Returns:
            HarnessConfig: The configuration.
        """
        return HarnessConfig.model_validate(self.CONFIG)

    def config_with_tool(self) -> HarnessConfig:
        """Build a valid configuration that lists one AI tool, which a given adapter stands for.

        Returns:
            HarnessConfig: The configuration.
        """
        return HarnessConfig.model_validate({**self.CONFIG, "ai-tools": [{"id": "gemini", "scope": "project"}]})

    def snapshot(self) -> Dict[str, bytes]:
        """Read the bytes of every page of the specifications folder.

        Returns:
            Dict[str, bytes]: The bytes of each file by relative path.
        """
        return {
            path.relative_to(self.specs).as_posix(): path.read_bytes()
            for path in sorted(self.specs.rglob("*"))
            if path.is_file()
        }

    def lines(self, relative: str) -> List[str]:
        """Read the lines of a page.

        Args:
            relative (str): The path of the page, relative to the specifications folder.

        Returns:
            List[str]: The lines, without line ends.
        """
        return self.read(relative).split("\n")

    def line_of(self, relative: str, number: int) -> Optional[str]:
        """Read one line of a page.

        Args:
            relative (str): The path of the page, relative to the specifications folder.
            number (int): The line, from 1.

        Returns:
            Optional[str]: The line, ``None`` when the page is shorter.
        """
        lines = self.lines(relative)
        return lines[number - 1] if number <= len(lines) else None
