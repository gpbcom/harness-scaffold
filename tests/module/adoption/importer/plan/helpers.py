from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, Optional

# First-party imports
from hscaffold.model.module.adoption.importer.item.item import ImportItem


class PlanProject:
    """A project in ``tmp_path`` with ``harness.yaml`` and a specifications folder with one owner folder per section."""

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
        "modules:\n"
        "  specs: true\n"
    )
    FUNCTIONAL = "docs/specs/02-functional/f1-demo"
    TECHNICAL = "docs/specs/03-technical/t01-core"
    PAGE = "docs/specs/02-functional/f1-demo/business-rules/br-f1-01-login.md"
    PAGE_TEXT = (
        "# 📏 BR-F1-01 Login\n\n**Status:** ✅ specified\n\n## Statement\n\nOld statement.\n\n## Notes\n\nNone.\n"
    )
    CONTENTS = "## Contents\n\n| | ID | Page | Status |\n| --- | --- | --- | --- |\n"

    def __init__(self, tmp_path: Path, functional: bool = True, technical: bool = True) -> None:
        self.root = tmp_path / "project"
        self.root.mkdir()
        self.write("harness.yaml", self.CONFIG_TEXT)
        self.write("docs/specs/README.md", "# 🏠 Demo specifications\n")
        if functional:
            self.owner(self.FUNCTIONAL, "business-rules")
        if technical:
            self.owner(self.TECHNICAL, "requirements")

    def write(self, relative: str, text: str) -> Path:
        """Write a file of the project and return its path."""
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def owner(self, folder: str, below: str) -> None:
        """Add an owner folder with its README and a folder of pages."""
        self.write(f"{folder}/README.md", f"# Owner\n\n{self.CONTENTS}")
        self.write(f"{folder}/{below}/README.md", f"# Pages\n\n{self.CONTENTS}")

    def item(self, source_id: str = "FR1", kind: Optional[str] = "br", text: str = "Users log in.") -> ImportItem:
        """Return an item of the source, with a reason when it has no kind."""
        return ImportItem(
            source_id=source_id,
            kind=kind,
            title="Login",
            text=text,
            file="docs/prd.md",
            line=3,
            reason=None if kind else "A roadmap row is not a page of the specifications.",
        )

    def snapshot(self) -> Dict[str, Optional[bytes]]:
        """Return the bytes of every file of the project, and ``None`` for every folder."""
        result: Dict[str, Optional[bytes]] = {}
        for path in sorted(self.root.rglob("*")):
            result[path.relative_to(self.root).as_posix()] = path.read_bytes() if path.is_file() else None
        return result
