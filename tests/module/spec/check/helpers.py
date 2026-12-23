from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.spec.check.check import SpecCheck
from tests.module.lifecycle.tty import TtyProbe


class CheckProject:
    """A project in ``tmp_path`` whose specifications folder passes every check.

    It holds one use case with both diagrams, two business rules, one decision and one persona, with their folder
    READMEs: Contents, breadcrumbs, footers and status lines. The sections of each page are those of the shipped
    template of its kind.
    """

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
    TEMPLATES = Path(__file__).resolve().parents[4] / "src" / "hscaffold" / "conf" / "templates" / "spec" / "pages"
    FOLDER = "docs/specs"
    OVERRIDE = ".hscaffold/overrides/docs/specs/_templates/business-rule.md"
    FEATURE = "02-functional/f04-specifications"
    USE_CASES = f"{FEATURE}/use-cases"
    RULES = f"{FEATURE}/business-rules"
    USE_CASE = f"{USE_CASES}/uc-f4-01-check-it.md"
    RULE_ONE = f"{RULES}/br-f4-01-first-rule.md"
    RULE_TWO = f"{RULES}/br-f4-02-second-rule.md"
    DECISION = "06-decisions/d1-first-choice.md"
    PERSONA = "01-users/personas/u01-first-persona.md"
    FOLDERS: Dict[str, Tuple[str, str]] = {
        "": ("🏠", "Demo specifications"),
        "01-users": ("👤", "Users"),
        "01-users/personas": ("👥", "Personas"),
        "02-functional": ("🧩", "Functional capabilities"),
        FEATURE: ("📚", "F4 Specifications"),
        USE_CASES: ("📝", "Use cases"),
        RULES: ("📏", "Business rules"),
        "06-decisions": ("📜", "Decisions"),
    }
    FLOWCHART = '```mermaid\nflowchart TD\n    A["Start"] --> B["End"]\n```'
    SEQUENCE = "```mermaid\nsequenceDiagram\n    actor Persona\n    Persona->>Persona: act\n```"
    FINDING = re.compile(r"^FAIL {2}(?P<page>\S+) {2}line (?P<line>\d+) {2}(?P<check>\S+) {2}(?P<message>.*)$")

    def __init__(self, tmp_path: Path, specs: bool = True, with_config: bool = True, populate: bool = True) -> None:
        self.root = tmp_path / "project"
        self.home = tmp_path / "home"
        self.root.mkdir()
        self.home.mkdir()
        self.probe = TtyProbe(interactive=False)
        self.items: List[Tuple[str, str, str, str, str]] = [
            (self.USE_CASE, "use-case", "📝", "UC-F4-01", "Check it"),
            (self.RULE_ONE, "business-rule", "📏", "BR-F4-01", "First rule"),
            (self.RULE_TWO, "business-rule", "📏", "BR-F4-02", "Second rule"),
            (self.DECISION, "decision", "📜", "D1", "First choice"),
            (self.PERSONA, "persona", "🧑", "U01", "First persona"),
        ]
        if with_config:
            config = self.CONFIG_TEXT + f"modules:\n  specs: {'true' if specs else 'false'}\n"
            (self.root / "harness.yaml").write_text(config, encoding="utf-8")
        if populate:
            self._write_tree()

    @property
    def docs(self) -> Path:
        """Return the specifications folder."""
        return self.root / self.FOLDER

    ############################
    # Internal Helpers Methods #
    ############################

    def _chain(self, folder: str) -> List[str]:
        parts = [part for part in folder.split("/") if part]
        return [""] + ["/".join(parts[: index + 1]) for index in range(len(parts))]

    def _breadcrumb(self, folder: str, own: str, is_readme: bool) -> str:
        chain = self._chain(folder)
        depth = len(chain)
        shown = chain[:-1] if is_readme else chain
        parts: List[str] = []
        for index, name in enumerate(shown):
            icon, title = self.FOLDERS[name]
            parts.append(f"{icon} [{title}]({'../' * (depth - 1 - index)}README.md)")
        parts.append(own)
        return " › ".join(parts)

    def _sections(self, template: str, extra: str) -> str:
        text = DocumentIcons().fill((self.TEMPLATES / f"{template}.md").read_text(encoding="utf-8"))
        heading = DocumentHeading()
        blocks: List[str] = []
        for line in text.splitlines():
            if not line.startswith("## "):
                continue
            line = heading.words(line)
            match line:
                case "## Flowchart":
                    body = self.FLOWCHART
                case "## Sequence diagram":
                    body = self.SEQUENCE
                case "## Open questions":
                    body = "None."
                case "## Statement" | "## Summary" | "## Context" | "## Who":
                    body = f"Filled in. {extra}".strip()
                case _:
                    body = "Filled in."
            blocks.append(f"{line}\n\n{body}\n")
        return "\n".join(blocks)

    def _page(self, item: Tuple[str, str, str, str, str], extra: str = "") -> str:
        relative, template, icon, spec_id, name = item
        folder = relative.rsplit("/", 1)[0]
        crumb = self._breadcrumb(folder, f"{icon} {spec_id} {name}", False)
        return (
            f"{crumb}\n\n# {icon} {spec_id} {name}\n\n**Status:** ✅ specified\n\n"
            f"{self._sections(template, extra)}\n---\n\n⬆️ [Up](README.md)\n"
        )

    def _rows(self, folder: str) -> List[str]:
        rows: List[str] = []
        prefix = f"{folder}/" if folder else ""
        for name in sorted(self.FOLDERS):
            if name and name.startswith(prefix) and "/" not in name[len(prefix) :]:
                icon, title = self.FOLDERS[name]
                rows.append(f"| {icon} |  | [{title}]({name[len(prefix) :]}/README.md) | ✅ |")
        for relative, _, icon, spec_id, name in self.items:
            if relative.rsplit("/", 1)[0] == folder:
                rows.append(f"| {icon} | {spec_id} | [{name}]({relative.rsplit('/', 1)[1]}) | ✅ |")
        return rows

    def _readme(self, folder: str) -> str:
        icon, title = self.FOLDERS[folder]
        if not folder:
            links = "\n".join(f"- [{self.FOLDERS[name][1]}]({name}/README.md)" for name in self.FOLDERS if name)
            return (
                f"# {icon} {title}\n\n**Status:** ✅ specified\n\n{links}\n\n## How to read\n\nOne page per item.\n\n"
                "---\n\n➡️ [Users](01-users/README.md)\n"
            )
        crumb = self._breadcrumb(folder, f"{icon} {title}", True)
        table = "\n".join(["| | ID | Page | Status |", "|---|---|---|---|", *self._rows(folder)])
        return (
            f"{crumb}\n\n# {icon} {title}\n\n**Status:** ✅ specified\n\n## Contents\n\n{table}\n\n"
            "---\n\n⬆️ [Up](../README.md)\n"
        )

    def _write_tree(self) -> None:
        for folder in self.FOLDERS:
            self.write(f"{folder}/README.md" if folder else "README.md", self._readme(folder))
        for item in self.items:
            extra = "U01 does it." if item[0] == self.USE_CASE else ""
            self.write(item[0], self._page(item, extra))

    ############################
    # Publicly Exposed Methods #
    ############################

    def roots(self) -> ScopeRoots:
        """Return the roots of the project."""
        return ScopeRoots(project=self.root, home=self.home)

    def flow(self, folder: Optional[str] = None) -> SpecCheck:
        """Return the structural check flow on the project (no semantic check), on a plain console at ``self.probe``."""
        self.probe = TtyProbe(interactive=False)
        return SpecCheck(self.roots(), folder=folder, console=TerminalConsole(probe=self.probe), checks=[])

    def run(self, folder: Optional[str] = None) -> Tuple[ExitCode, str]:
        """Run the check and return its exit code with what it printed."""
        code = self.flow(folder).check()
        return code, self.probe.output.getvalue()

    def findings(self, output: str) -> List[Tuple[str, int, str, str]]:
        """Parse the printed lines into ``(page, line, check, message)``."""
        result: List[Tuple[str, int, str, str]] = []
        for text in output.splitlines():
            match = self.FINDING.match(text)
            assert match is not None, f"Not a finding line: {text!r}"
            result.append((match["page"], int(match["line"]), match["check"], match["message"]))
        return result

    def path(self, relative: str) -> Path:
        """Return the file of a page given relative to the specifications folder."""
        return self.docs / relative

    def read(self, relative: str) -> str:
        """Return the text of a page."""
        return self.path(relative).read_text(encoding="utf-8")

    def write(self, relative: str, text: str) -> Path:
        """Write a page below the specifications folder, with its folders, and return it."""
        path = self.path(relative)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def replace(self, relative: str, old: str, new: str) -> None:
        """Replace the first ``old`` of a page by ``new``, and fail the test when ``old`` is not there."""
        text = self.read(relative)
        assert old in text, f"{old!r} is not in {relative}"
        self.write(relative, text.replace(old, new, 1))

    def remove(self, relative: str) -> None:
        """Remove a page."""
        self.path(relative).unlink()

    def line_of(self, relative: str, text: str) -> int:
        """Return the 1-based number of the first line of a page that starts with ``text``."""
        for number, line in enumerate(self.read(relative).splitlines(), start=1):
            if line.startswith(text):
                return number
        raise AssertionError(f"No line of {relative} starts with {text!r}")

    def add_pages(self, count: int) -> None:
        """Add ``count`` business rules that link to the first one and cite two IDs, and list them in the README."""
        for number in range(100, 100 + count):
            name = f"Generated rule {number}"
            relative = f"{self.RULES}/br-f4-{number}-generated-rule-{number}.md"
            item = (relative, "business-rule", "📏", f"BR-F4-{number}", name)
            self.items.append(item)
            extra = "See [the first rule](br-f4-01-first-rule.md#statement), BR-F4-01 and BR-F4-02."
            self.write(relative, self._page(item, extra))
        self.write(f"{self.RULES}/README.md", self._readme(self.RULES))

    def snapshot(self) -> Dict[str, Optional[bytes]]:
        """Return the bytes of every file of the project, and ``None`` for every folder."""
        result: Dict[str, Optional[bytes]] = {}
        for path in sorted(self.root.rglob("*")):
            result[path.relative_to(self.root).as_posix()] = path.read_bytes() if path.is_file() else None
        return result
