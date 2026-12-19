from __future__ import annotations

# Standard library imports
import tomllib
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from tests.extension.registry.throw_away_package import ThrowAwayPackage


class GuideScript:
    """Follows a guide step by step: reads its sample files, installs them and declares their entry points."""

    FILE_MARKER: ClassVar[str] = "<!-- file: "
    SOURCE_FOLDER: ClassVar[str] = "src/"
    FENCE: ClassVar[str] = "```"
    HEADING: ClassVar[str] = "## "

    def __init__(self, page: Path) -> None:
        self.page = page
        self.lines: List[str] = page.read_text(encoding="utf-8").splitlines()

    ############################
    # Internal Helpers Methods #
    ############################

    def _blocks(self) -> List[Tuple[str, Optional[str], str]]:
        """Return each fenced block as (language, marked path, content), in page order."""
        blocks: List[Tuple[str, Optional[str], str]] = []
        pending: Optional[str] = None
        language: Optional[str] = None
        path: Optional[str] = None
        body: List[str] = []
        for line in self.lines:
            if language is not None:
                if line.startswith(self.FENCE):
                    blocks.append((language, path, "".join(f"{text}\n" for text in body)))
                    language, path, body = None, None, []
                else:
                    body.append(line)
            elif line.startswith(self.FENCE):
                language, path, pending = line[len(self.FENCE) :].strip(), pending, None
            elif line.startswith(self.FILE_MARKER) and line.rstrip().endswith("-->"):
                pending = line.rstrip()[len(self.FILE_MARKER) : -len("-->")].strip()
            elif line.strip():
                pending = None
        return blocks

    ############################
    # Publicly Exposed Methods #
    ############################

    def headings(self) -> List[str]:
        """Return the text of each second-level heading outside fenced blocks."""
        found: List[str] = []
        inside = False
        for line in self.lines:
            if line.startswith(self.FENCE):
                inside = not inside
            elif not inside and line.startswith(self.HEADING):
                found.append(line[len(self.HEADING) :].strip())
        return found

    def section(self, heading: str) -> str:
        """Return the text from a heading to the next second-level heading."""
        taken: List[str] = []
        inside = False
        found = False
        fenced = False
        for line in self.lines:
            if line.startswith(self.FENCE):
                fenced = not fenced
            is_heading = not fenced and line.startswith(self.HEADING)
            if is_heading and line[len(self.HEADING) :].strip() == heading and not found:
                found = True
                inside = True
            elif is_heading:
                inside = False
            if inside:
                taken.append(line)
        assert found, f"The guide has no section {heading!r}."
        return "\n".join(taken) + "\n"

    def files(self) -> Dict[str, str]:
        """Return each marked block by its path, in page order."""
        found: Dict[str, str] = {}
        for _language, path, content in self._blocks():
            if path is None:
                continue
            assert path not in found, f"The guide gives the path {path!r} twice."
            found[path] = content
        return found

    def commands(self) -> List[str]:
        """Return each non-empty line of the bash blocks."""
        return [
            line.strip()
            for language, _path, content in self._blocks()
            if language == "bash"
            for line in content.splitlines()
            if line.strip()
        ]

    def entry_points(self) -> List[Tuple[str, str, str]]:
        """Return (group, name, target) of each entry point of the guide's pyproject.toml."""
        files = self.files()
        assert "pyproject.toml" in files, "The guide has no pyproject.toml file."
        data = tomllib.loads(files["pyproject.toml"])
        groups = data.get("project", {}).get("entry-points", {})
        return [(group, name, target) for group, table in groups.items() for name, target in table.items()]

    def install(self, site: Path, package: str) -> ThrowAwayPackage:
        """Write the source files into the site, declare the entry points and install the package."""
        for path, content in self.files().items():
            if not path.startswith(self.SOURCE_FOLDER):
                continue
            destination = site.joinpath(*path[len(self.SOURCE_FOLDER) :].split("/"))
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(content, encoding="utf-8")
        installed = ThrowAwayPackage(site, package)
        for group, name, target in self.entry_points():
            installed.declare(group, name, target)
        installed.install()
        return installed
