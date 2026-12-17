from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.spec.page.creation import SpecPageCreation


class CreationProject:
    """A project in ``tmp_path`` with a specifications folder holding seven business rules of F4."""

    CONFIG_TEXT = (
        "project:\n"
        "  name: demo\n"
        "languages:\n"
        "- python\n"
        "git:\n"
        "  host: github\n"
        "project-management:\n"
        "  tool: none\n"
        "ai-tools:\n"
        "- id: claude-code\n"
        "  scope: project\n"
    )
    RULE_NAMES = ("Rule one", "Rule two", "Rule three", "Rule four", "Rule five", "Rule six", "Rule seven")
    OWNER_FOLDER = "docs/specs/02-functional/f04-specifications/business-rules"
    DECISIONS_FOLDER = "docs/specs/06-decisions"
    OVERRIDE = ".hscaffold/overrides/docs/specs/_templates/business-rule.md"
    UP = "⬆️ [Up](README.md)"

    def __init__(self, tmp_path: Path, specs: bool = True, with_config: bool = True) -> None:
        self.root = tmp_path / "project"
        self.home = tmp_path / "home"
        self.root.mkdir()
        self.home.mkdir()
        if with_config:
            config = self.CONFIG_TEXT + f"modules:\n  specs: {'true' if specs else 'false'}\n"
            (self.root / "harness.yaml").write_text(config, encoding="utf-8")
        self._write_skeleton()

    @property
    def docs(self) -> Path:
        """Return the specifications folder."""
        return self.root / "docs" / "specs"

    @property
    def rules(self) -> Path:
        """Return the business rules folder of F4."""
        return self.root / self.OWNER_FOLDER

    @property
    def decisions(self) -> Path:
        """Return the decisions folder."""
        return self.root / self.DECISIONS_FOLDER

    def roots(self) -> ScopeRoots:
        """Return the roots of the project."""
        return ScopeRoots(project=self.root, home=self.home)

    def flow(self, lock_timeout_s: Optional[float] = None, folder: Optional[str] = None) -> SpecPageCreation:
        """Return a page creation flow on the project."""
        return SpecPageCreation(self.roots(), folder=folder, lock_timeout_s=lock_timeout_s)

    def rule_file(self, number: int) -> Path:
        """Return the file of the seeded business rule ``number``."""
        return self.rules / f"br-f4-{number:02d}-{self.RULE_NAMES[number - 1].lower().replace(' ', '-')}.md"

    def snapshot(self) -> Dict[str, Optional[bytes]]:
        """Return the bytes of every file of the project, and ``None`` for every folder."""
        result: Dict[str, Optional[bytes]] = {}
        for path in sorted(self.root.rglob("*")):
            result[path.relative_to(self.root).as_posix()] = path.read_bytes() if path.is_file() else None
        return result

    def headings(self, text: str) -> List[str]:
        """Return the ``##`` headings of a page, in order."""
        return [line for line in text.splitlines() if line.startswith("## ")]

    def table_rows(self, text: str) -> List[str]:
        """Return the lines of a text that belong to a table, in order."""
        return [line for line in text.splitlines() if line.startswith("|")]

    def write(self, relative: str, text: str) -> Path:
        """Write a file of the project, with its folders, and return it."""
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def _footer(self, number: int) -> str:
        previous = number - 1
        following = number + 1
        parts: List[str] = []
        if previous >= 1:
            parts.append(f"⬅️ [BR-F4-{previous:02d} {self.RULE_NAMES[previous - 1]}]({self.rule_file(previous).name})")
        parts.append(self.UP)
        if following <= len(self.RULE_NAMES):
            parts.append(
                f"➡️ [BR-F4-{following:02d} {self.RULE_NAMES[following - 1]}]({self.rule_file(following).name})"
            )
        return " · ".join(parts)

    def _write_skeleton(self) -> None:
        self.write("docs/specs/README.md", "# 🏠 Demo specifications\n")
        self.write("docs/specs/02-functional/README.md", "# 🧩 Functional capabilities\n")
        self.write("docs/specs/02-functional/f04-specifications/README.md", "# 📚 F4 Specifications\n")
        rows = [
            f"| 📏 | BR-F4-{number:02d} | [{name}]({self.rule_file(number).name}) | ✅ |"
            for number, name in enumerate(self.RULE_NAMES, start=1)
        ]
        contents = "\n".join(["| | ID | Page | Status |", "| --- | --- | --- | --- |", *rows])
        self.write(f"{self.OWNER_FOLDER}/README.md", f"# 📏 Business rules\n\n## Contents\n\n{contents}\n")
        for number, name in enumerate(self.RULE_NAMES, start=1):
            page = (
                f"# 📏 BR-F4-{number:02d} {name}\n\n**Status:** ✅ specified\n\n## Statement\n\n{name} holds.\n\n"
                f"---\n\n{self._footer(number)}\n"
            )
            self.rule_file(number).write_text(page, encoding="utf-8")
        self.write(f"{self.DECISIONS_FOLDER}/README.md", "# 📜 Decisions\n\n## Contents\n\n_None yet._\n")
