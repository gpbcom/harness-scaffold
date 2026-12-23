from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.spec.tree.tree import SpecTree


class UsageProject:
    """A small specifications folder in ``tmp_path``, written page by page.

    Every page written has an ID, a title holding it and the folder of its kind, so the IDs check passes unless a test
    breaks a page on purpose.

    Attributes:
        FEATURE (str): The feature folder, below the specifications folder.
        CONFIG (Dict[str, JsonValue]): A valid configuration with no AI tool.
        specs (Path): The specifications folder.
    """

    FEATURE = "02-functional/f04-specifications"
    CONFIG: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [],
    }

    def __init__(self, tmp_path: Path) -> None:
        self.specs = tmp_path / "project" / "docs" / "specs"
        self.specs.mkdir(parents=True)

    ############################
    # Publicly Exposed Methods #
    ############################

    def write(self, relative: str, text: str) -> str:
        """Write a page below the specifications folder, with its folders.

        Args:
            relative (str): The path of the page, relative to the specifications folder.
            text (str): The text of the page.

        Returns:
            str: The relative path.
        """
        path = self.specs / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return relative

    def page(self, relative: str, title: str, body: str) -> str:
        """Write a page with a breadcrumb, its title on the third line and a body.

        Args:
            relative (str): The path of the page, relative to the specifications folder.
            title (str): The title, without its ``# ``.
            body (str): The text below the title.

        Returns:
            str: The relative path.
        """
        return self.write(relative, f"🏠 [Specifications](README.md)\n\n# {title}\n\n{body}\n")

    def persona(self, number: int = 1, name: str = "Buyer", body: str = "Someone who buys.") -> str:
        """Write the persona page ``U<number>``.

        Args:
            number (int): The number of the ID.
            name (str): The name of the persona.
            body (str): The text below the title.

        Returns:
            str: The relative path.
        """
        relative = f"01-users/personas/u{number:02d}-{name.lower()}.md"
        return self.page(relative, f"🧑 U{number:02d} {name}", body)

    def entity(self, number: int = 1, name: str = "Invoice", body: str = "## Fields\n\nNone yet.") -> str:
        """Write the entity page ``E-F4-<number>``.

        Args:
            number (int): The number of the ID.
            name (str): The name of the entity.
            body (str): The text below the title.

        Returns:
            str: The relative path.
        """
        relative = f"{self.FEATURE}/data/e-f4-{number:02d}-{name.lower()}.md"
        return self.page(relative, f"🗃️ E-F4-{number:02d} {name}", body)

    def use_case(self, cites: str = "Nothing.", number: int = 1) -> str:
        """Write the use case page ``UC-F4-<number>``.

        Args:
            cites (str): The text that holds the citations.
            number (int): The number of the ID.

        Returns:
            str: The relative path.
        """
        relative = f"{self.FEATURE}/use-cases/uc-f4-{number:02d}-case.md"
        return self.page(relative, f"📝 UC-F4-{number:02d} A case", cites)

    def business_rule(self, cites: str = "Nothing.") -> str:
        """Write the business rule page ``BR-F4-01``.

        Args:
            cites (str): The text that holds the citations.

        Returns:
            str: The relative path.
        """
        return self.page(f"{self.FEATURE}/business-rules/br-f4-01-rule.md", "📏 BR-F4-01 A rule", cites)

    def screen(self, cites: str = "Nothing.") -> str:
        """Write the screen page ``S-F4-01``.

        Args:
            cites (str): The text that holds the citations.

        Returns:
            str: The relative path.
        """
        return self.page(f"{self.FEATURE}/screens/s-f4-01-screen.md", "🖥️ S-F4-01 A screen", cites)

    def flow(self, cites: str = "Nothing.") -> str:
        """Write the flow page ``FL-F4-01``.

        Args:
            cites (str): The text that holds the citations.

        Returns:
            str: The relative path.
        """
        return self.page(f"{self.FEATURE}/flows/fl-f4-01-flow.md", "🔀 FL-F4-01 A flow", cites)

    def readme(self, body: str) -> str:
        """Write the README of the capability.

        Args:
            body (str): The text below the title.

        Returns:
            str: The relative path.
        """
        return self.write(f"{self.FEATURE}/README.md", f"# 📚 F4 Specifications\n\n{body}\n")

    def tree(self) -> SpecTree:
        """Read every page into a tree, the last path first so that nothing relies on the order of reading.

        Returns:
            SpecTree: The tree.
        """
        tree = SpecTree(self.specs)
        for path in reversed(tree.paths()):
            tree.add(path)
        return tree

    def config(self) -> HarnessConfig:
        """Build a valid configuration with no AI tool.

        Returns:
            HarnessConfig: The configuration.
        """
        return HarnessConfig.model_validate(self.CONFIG)

    def snapshot(self) -> Dict[str, bytes]:
        """Read the bytes of every file of the specifications folder.

        Returns:
            Dict[str, bytes]: The bytes of each file by relative path.
        """
        return {
            path.relative_to(self.specs).as_posix(): path.read_bytes()
            for path in sorted(self.specs.rglob("*"))
            if path.is_file()
        }
