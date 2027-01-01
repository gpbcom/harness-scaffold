from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.module.adoption.importer.importer import SourceImport
from hscaffold.module.adoption.importer.map.map import ImportMapFile
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.check.helpers import CheckProject


class ImportProject(CheckProject):
    """A managed project in ``tmp_path`` that a BMAD or OpenSpec sample can be imported into.

    It is the project of the specification check, with no AI tool, plus one technical owner folder ``T01`` that holds
    ``requirements/`` and one requirement. Its business rules are those of ``F4``, so the next free IDs are
    ``BR-F4-03`` and ``REQ-T01-02``. The samples are written from Python strings, and no Markdown fixture is kept in
    ``tests/``.
    """

    CONFIG_TEXT = "".join(
        [
            "project:\n  name: demo\nlanguages:\n- python\n",
            "git:\n  host: github\nproject-management:\n  tool: none\nai-tools: []\n",
        ]
    )
    TECHNICAL = "03-technical/t01-engine-core"
    REQUIREMENTS = f"{TECHNICAL}/requirements"
    REQUIREMENT = f"{REQUIREMENTS}/req-t01-01-first-requirement.md"
    FOLDERS = {
        **CheckProject.FOLDERS,
        "03-technical": ("⚙️", "Technical capabilities"),
        TECHNICAL: ("⚙️", "T01 Engine core"),
        REQUIREMENTS: ("📌", "Requirements"),
    }
    PRD = "docs/prd.md"
    BRIEF = "docs/project-brief.md"
    ARCHITECTURE = "docs/architecture.md"
    STORY = "docs/stories/1.1.login.md"
    PRD_TEXT = (
        "# Product requirements\n\n"
        "## Requirements\n\n"
        "- FR1: The user can sign in with an email address.\n"
        "- FR2: The user can reset a forgotten password.\n"
        "- NFR1: Every page answers within 3 seconds.\n\n"
        "## Epic 1 Accounts\n\n"
        "Sign in and reset a password.\n"
    )
    CONTRADICTING_PRD_TEXT = (
        "# Product requirements\n\n"
        "## Requirements\n\n"
        "- FR1: BR-F4-01 and BR-F4-02 must answer within 5 seconds.\n"
        "- FR2: BR-F4-01 and BR-F4-02 must answer within 10 seconds, quickly.\n"
    )
    BRIEF_TEXT = "# Project brief\n\nA small sign-in service.\n"
    ARCHITECTURE_TEXT = "# Architecture\n\nOne service and one database.\n"
    STORY_TEXT = "# Story 1.1 Login\n\nAs a user, I sign in.\n"
    SPEC = "openspec/specs/auth/spec.md"
    SPEC_TEXT = (
        "# Auth\n\n"
        "## Requirements\n\n"
        "### Requirement: User login\n"
        "The system SHALL let a user sign in with an email address.\n\n"
        "### Requirement: Session expiry\n"
    )
    CHANGE = "openspec/changes/add-2fa"
    PROPOSAL_TEXT = "# Add two factor sign in\n\nWhy: a password alone is weak.\n"
    DELTA_TEXT = (
        "## ADDED Requirements\n\n"
        "### Requirement: Two factor code\n"
        "The system SHALL ask for a code.\n\n"
        "## MODIFIED Requirements\n\n"
        "### Requirement: User login\n"
        "The system SHALL let a user sign in with an email address and a code.\n\n"
        "## REMOVED Requirements\n\n"
        "### Requirement: Session expiry\n"
    )
    STAMP_PATTERN = r"^\d{8}T\d{6}Z$"

    def __init__(self, tmp_path: Path, specs: bool = True, with_config: bool = True) -> None:
        super().__init__(tmp_path, specs=specs, with_config=with_config, populate=False)
        self.items.append((self.REQUIREMENT, "requirement", "📌", "REQ-T01-01", "First requirement"))
        self.sample_paths: List[str] = []
        self._write_tree()

    @property
    def backups(self) -> Path:
        """Return the backups folder of the project."""
        return self.root / ".hscaffold" / "backups"

    ############################
    # Publicly Exposed Methods #
    ############################

    def put(self, relative: str, text: str, sample: bool = True) -> Path:
        """Write a file of the project, given relative to its root, and remember it as a file of the sample."""
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        if sample and relative not in self.sample_paths:
            self.sample_paths.append(relative)
        return path

    def bmad_sample(self, prd_text: Optional[str] = None) -> ImportSource:
        """Write a small BMAD project, a PRD, a brief, an architecture and a story, and return its source."""
        self.put(self.PRD, prd_text if prd_text is not None else self.PRD_TEXT)
        self.put(self.BRIEF, self.BRIEF_TEXT)
        self.put(self.ARCHITECTURE, self.ARCHITECTURE_TEXT)
        self.put(self.STORY, self.STORY_TEXT)
        return ImportSource.BMAD

    def openspec_sample(self) -> ImportSource:
        """Write a small OpenSpec project, one capability with two requirements and one change, and return it."""
        self.put(self.SPEC, self.SPEC_TEXT)
        self.put(f"{self.CHANGE}/proposal.md", self.PROPOSAL_TEXT)
        self.put(f"{self.CHANGE}/specs/auth/spec.md", self.DELTA_TEXT)
        return ImportSource.OPENSPEC

    def sample(self, source: ImportSource) -> ImportSource:
        """Write the sample of a source and return the source."""
        if source == ImportSource.BMAD:
            return self.bmad_sample()
        return self.openspec_sample()

    def source_bytes(self) -> Dict[str, bytes]:
        """Return the bytes of every file of the sample."""
        return {relative: (self.root / relative).read_bytes() for relative in self.sample_paths}

    def line_in(self, relative: str, text: str) -> int:
        """Return the 1-based number of the first line of a file of the project that starts with ``text``."""
        for number, line in enumerate((self.root / relative).read_text(encoding="utf-8").splitlines(), start=1):
            if line.startswith(text):
                return number
        raise AssertionError(f"No line of {relative} starts with {text!r}")

    def terminal(self, answers: str = "", interactive: bool = True) -> TerminalConsole:
        """Return a console over memory that answers ``answers`` one line at a time, or has no terminal at all."""
        self.probe = TtyProbe(answers=answers, interactive=interactive)
        return TerminalConsole(probe=self.probe)

    def output(self) -> str:
        """Return what the last console wrote."""
        return self.probe.output.getvalue()

    def importer(
        self, source: ImportSource, answers: str = "", interactive: bool = True, assume_yes: bool = False
    ) -> SourceImport:
        """Return the import of a source into the project, on a new scripted console."""
        console = self.terminal(answers, interactive)
        return SourceImport(self.roots(), source, assume_yes=assume_yes, console=console)

    def page_of(self, source: ImportSource, source_id: str) -> Tuple[str, Path]:
        """Return the page ID and the file of the page that took a source ID, read from the import map."""
        import_map = ImportMapFile(self.root).read(source)
        page_id = import_map.page_of(source_id)
        assert page_id is not None, f"{source_id} was not imported"
        paths = {entry.key: entry.value for entry in import_map.pages}
        return page_id, self.root / paths[page_id]

    def backed_up(self) -> List[Path]:
        """Return the files saved under the backups folder, sorted."""
        return sorted(path for path in self.backups.rglob("*") if path.is_file()) if self.backups.exists() else []
