from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Sequence

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.spec.tree.tree import SpecTree


class DuplicateProject:
    """A project in ``tmp_path`` whose specifications folder is filled page by page.

    Every page has a line above its title, so its title is on the third line and its body starts on the fifth.

    Attributes:
        FEATURE (str): The feature folder, below the specifications folder.
        GLOSSARY (str): The relative path of the glossary page.
        TITLE_LINE (int): The line of the title of every page, from 1.
        BODY_LINE (int): The line of the first line of a body, from 1.
        FIELDS (Sequence[str]): Field names that two entities can share.
        CONFIG (Dict[str, JsonValue]): A valid configuration with no AI tool.
        root (Path): The project root.
        specs (Path): The specifications folder.
    """

    FEATURE = "02-functional/f04-specifications"
    GLOSSARY = "00-vision/glossary.md"
    TITLE_LINE = 3
    BODY_LINE = 5
    FIELDS: Sequence[str] = ("id", "name", "email")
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
        self.specs.mkdir(parents=True)

    ############################
    # Internal Helpers Methods #
    ############################

    def _page(self, relative: str, title: str, body: str) -> str:
        path = self.specs / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"Specifications\n\n# {title}\n\n{body}\n", encoding="utf-8")
        return relative

    def _slug(self, name: str) -> str:
        return name.lower().replace(" ", "-")

    ############################
    # Publicly Exposed Methods #
    ############################

    def persona(self, number: int, name: str, body: str = "A person.") -> str:
        """Write a persona page.

        Args:
            number (int): The number of the ID.
            name (str): The name of the persona.
            body (str): The text below the title.

        Returns:
            str: The path of the page, relative to the specifications folder.
        """
        relative = f"01-users/personas/u{number:02d}-{self._slug(name)}.md"
        return self._page(relative, f"👤 U{number:02d} {name}", body)

    def entity(self, number: int, name: str, fields: Sequence[str] = (), body: str = "A record.") -> str:
        """Write an entity page, with a table of fields when some are given.

        Args:
            number (int): The number of the ID.
            name (str): The name of the entity.
            fields (Sequence[str]): The names of its fields.
            body (str): The text below the title.

        Returns:
            str: The path of the page, relative to the specifications folder.
        """
        if fields:
            rows = "".join(f"| `{field}` | text |\n" for field in fields)
            body = f"{body}\n\n## 🏷️ Fields\n\n| Field | Type |\n|---|---|\n{rows}"
        relative = f"{self.FEATURE}/data/e-f4-{number:02d}-{self._slug(name)}.md"
        return self._page(relative, f"🗃️ E-F4-{number:02d} {name}", body)

    def use_case(self, number: int, body: str) -> str:
        """Write a use case page.

        Args:
            number (int): The number of the ID.
            body (str): The text below the title.

        Returns:
            str: The path of the page, relative to the specifications folder.
        """
        relative = f"{self.FEATURE}/use-cases/uc-f4-{number:02d}-case.md"
        return self._page(relative, f"📝 UC-F4-{number:02d} Case", body)

    def rule(self, number: int, body: str) -> str:
        """Write a business rule page.

        Args:
            number (int): The number of the ID.
            body (str): The text below the title.

        Returns:
            str: The path of the page, relative to the specifications folder.
        """
        relative = f"{self.FEATURE}/business-rules/br-f4-{number:02d}-rule.md"
        return self._page(relative, f"📏 BR-F4-{number:02d} Rule", body)

    def glossary(self, rows: Sequence[str], header: str = "| Term | Definition | Also called |") -> str:
        """Write the glossary page.

        Args:
            rows (Sequence[str]): The rows of the table, from the seventh line on.
            header (str): The header row of the table.

        Returns:
            str: The path of the page, relative to the specifications folder.
        """
        rule = "|---" * (header.count("|") - 1) + "|"
        return self._page(self.GLOSSARY, "Glossary", "\n".join([header, rule, *rows]))

    def read(self, relative: str) -> str:
        """Read a page.

        Args:
            relative (str): The path of the page, relative to the specifications folder.

        Returns:
            str: The text of the page.
        """
        return (self.specs / relative).read_text(encoding="utf-8")

    def lines(self, relative: str) -> List[str]:
        """Read the lines of a page.

        Args:
            relative (str): The path of the page, relative to the specifications folder.

        Returns:
            List[str]: The lines, without line ends.
        """
        return self.read(relative).split("\n")

    def tree(self) -> SpecTree:
        """Read every page of the specifications folder into a tree.

        Returns:
            SpecTree: The tree.
        """
        tree = SpecTree(self.specs)
        for path in tree.paths():
            tree.add(path)
        return tree

    def config(self, with_tool: bool = False) -> HarnessConfig:
        """Build a valid configuration.

        Args:
            with_tool (bool): Whether the configuration lists one AI tool.

        Returns:
            HarnessConfig: The configuration, with no AI tool by default.
        """
        tools: List[JsonValue] = [{"id": "claude-code", "scope": "project"}] if with_tool else []
        return HarnessConfig.model_validate({**self.CONFIG, "ai-tools": tools})

    def snapshot(self) -> Dict[str, bytes]:
        """Read the bytes of every file of the project.

        Returns:
            Dict[str, bytes]: The bytes of each file by path relative to the project root.
        """
        return {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for path in sorted(self.root.rglob("*"))
            if path.is_file()
        }
