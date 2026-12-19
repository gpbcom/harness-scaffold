from __future__ import annotations

# Standard library imports
import json
import re
import shutil
from datetime import UTC, datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.spec.change.archive.archive import SpecChangeArchive
from hscaffold.module.spec.change.check.check import SpecChangeCheck
from hscaffold.module.spec.change.creation.creation import SpecChangeCreation
from hscaffold.module.spec.change.merge.merge import SpecChangeMerge
from hscaffold.module.spec.change.page.page import SpecChangePage
from hscaffold.module.spec.check.check import SpecCheck
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.check.helpers import CheckProject


class ChangeProject:
    """A project whose living specifications pass every check, set up for the change flows.

    The living pages are in ``docs/living`` and not in ``docs/specs``, so that the phase page of the roadmap, which
    ``Roadmap`` reads in ``docs/specs/00-vision/roadmap/phases``, is outside the pages the checks judge.
    """

    TICKET = "T2.13"
    OTHER_TICKET = "T2.14"
    SPECS = "docs/living"
    CHANGES = "docs/harness/changes"
    ARCHIVE = "docs/harness/changes/archive"
    PHASES = "docs/specs/00-vision/roadmap/phases"
    KEY = "specs.change-format"
    ADDED_ID = "BR-F4-10"
    ADDED_TITLE = "New rule"
    ADDED_PAGE = "02-functional/f04-specifications/business-rules/br-f4-10-new-rule.md"
    MODIFIED_NOTE = "The rule now says more."
    MEANWHILE_NOTE = "Changed meanwhile."
    REASON = "No longer needed."
    FINDING = re.compile(r"^FAIL {2}(?P<page>\S+) {2}line (?P<line>\d+) {2}(?P<check>\S+) {2}(?P<message>.*)$")
    ROW = r"^\| {id} \| (?P<digest>sha256:[0-9a-f]+) \|$"

    def __init__(self, tmp_path: Path, change_format: Optional[str] = "delta") -> None:
        self.check_project = CheckProject(tmp_path)
        self.root = self.check_project.root
        self.probe = TtyProbe(interactive=False)
        shutil.move(str(self.root / CheckProject.FOLDER), str(self.root / self.SPECS))
        if change_format is not None:
            with (self.root / "harness.yaml").open("a", encoding="utf-8") as handle:
                handle.write(f"specs:\n  change-format: {change_format}\n")
        self._write_roadmap()

    @property
    def docs(self) -> Path:
        """Return the folder of the living pages."""
        return self.root / self.SPECS

    ############################
    # Internal Helpers Methods #
    ############################

    def _write_roadmap(self) -> None:
        phases = self.root / self.PHASES
        (phases / "gantt").mkdir(parents=True)
        rows = "".join(
            f"| {ticket} Sample ticket | Changes a page. | `src/sample/` | The sample passes. |\n"
            for ticket in (self.TICKET, self.OTHER_TICKET)
        )
        page = (
            "# P2: Sample\n\n"
            '### <a id="s01"></a>S01: Sample\n\n'
            "| Ticket | Delivers | Where | Done when |\n"
            "| --- | --- | --- | --- |\n"
            f"{rows}"
        )
        (phases / "01-p2-sample.md").write_text(page, encoding="utf-8")
        graph = {"tickets": {ticket: {"deps": [], "sprint": "S01"} for ticket in (self.TICKET, self.OTHER_TICKET)}}
        (phases / "gantt" / "ticket-graph.json").write_text(json.dumps(graph), encoding="utf-8")

    def _fence(self, text: str) -> str:
        longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
        return "`" * max(3, longest + 1)

    def _block(self, spec_id: str, text: str) -> str:
        fence = self._fence(text)
        return f"### {spec_id}\n\n{fence}markdown\n{text.strip()}\n{fence}\n"

    def _section(self, name: str, items: Dict[str, str]) -> str:
        rows = "".join(f"| {spec_id} | [text](#{spec_id.lower()}) |\n" for spec_id in items)
        blocks = "\n".join(self._block(spec_id, text) for spec_id, text in items.items())
        return f"## {name}\n\n| ID | Text |\n| --- | --- |\n{rows}\n{blocks}\n"

    ############################
    # Publicly Exposed Methods #
    ############################

    def roots(self) -> ScopeRoots:
        """Return the roots of the project."""
        return self.check_project.roots()

    def today(self) -> str:
        """Return today's UTC date as ``YYYY-MM-DD``."""
        return datetime.now(UTC).date().isoformat()

    def path(self, relative: str) -> Path:
        """Return the file of a living page given relative to the specifications folder."""
        return self.docs / relative

    def read(self, relative: str) -> str:
        """Return the text of a living page."""
        return self.path(relative).read_text(encoding="utf-8")

    def write(self, relative: str, text: str) -> Path:
        """Write a living page and return its file."""
        path = self.path(relative)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def replace(self, relative: str, old: str, new: str) -> None:
        """Replace the first ``old`` of a living page by ``new``, and fail the test when it is not there."""
        text = self.read(relative)
        assert old in text, f"{old!r} is not in {relative}"
        self.write(relative, text.replace(old, new, 1))

    def document(self, relative: str) -> SpecDocument:
        """Return the living page as the engine reads it."""
        return SpecDocument(self.path(relative), relative, self.read(relative))

    def body(self, relative: str) -> str:
        """Return the body of a living page, from its heading to before its footer."""
        return SpecChangePage().body(self.document(relative))

    def digest(self, relative: str) -> str:
        """Return the digest of a living page."""
        return SpecChangePage().digest(self.document(relative))

    def base(self) -> Dict[str, str]:
        """Return the digest of every living page by ID."""
        tree = SpecTree(self.docs)
        for path in tree.paths():
            tree.add(path)
        digests: Dict[str, str] = {}
        for document in tree.pages():
            spec_id = tree.id_of(document)
            if spec_id is not None:
                digests[spec_id] = SpecChangePage().digest(document)
        return digests

    def proposal_path(self, ticket: Optional[str] = None) -> Path:
        """Return the file of the open proposal of a ticket."""
        return self.root / self.CHANGES / f"{ticket or self.TICKET}.md"

    def archive_path(self, ticket: Optional[str] = None) -> Path:
        """Return the file of the archived proposal of a ticket."""
        return self.root / self.ARCHIVE / f"{ticket or self.TICKET}.md"

    def added_text(self) -> str:
        """Return the text of a new business rule, made from the first one."""
        return self.body(CheckProject.RULE_ONE).replace("BR-F4-01 First rule", f"{self.ADDED_ID} {self.ADDED_TITLE}", 1)

    def modified_text(self, relative: str = CheckProject.RULE_ONE) -> str:
        """Return the text of a living page whose first section says more."""
        return self.body(relative).replace("Filled in.", f"Filled in. {self.MODIFIED_NOTE}", 1)

    def proposal_text(
        self,
        added: Optional[Dict[str, str]] = None,
        modified: Optional[Dict[str, str]] = None,
        removed: Optional[Dict[str, str]] = None,
        base: Optional[Dict[str, str]] = None,
        state: str = "open",
        merged_at: Optional[str] = None,
        ticket: Optional[str] = None,
    ) -> str:
        """Return a proposal in the pinned format, with the digests of the living pages unless ``base`` is given."""
        name = ticket or self.TICKET
        digests = self.base() if base is None else base
        lines = [f"# Change proposal {name}", "", f"- ticket: {name}", f"- state: {state}"]
        if merged_at:
            lines.append(f"- merged-at: {merged_at}")
        lines += ["", "Fill in each section, then run the check.", ""]
        text = "\n".join(lines) + "\n"
        text += self._section("Added", added or {}) + "\n" + self._section("Modified", modified or {}) + "\n"
        reasons = "".join(f"| {spec_id} | {reason} |\n" for spec_id, reason in (removed or {}).items())
        text += f"## Removed\n\n| ID | Text |\n| --- | --- |\n{reasons}\n"
        rows = "".join(f"| {spec_id} | {digest} |\n" for spec_id, digest in digests.items())
        text += "## Base\n\n<details>\n<summary>Digests of the living pages</summary>\n\n"
        text += f"| ID | Digest |\n| --- | --- |\n{rows}\n</details>\n"
        return text

    def full_items(self) -> Tuple[Dict[str, str], Dict[str, str], Dict[str, str]]:
        """Return one added, one modified and one removed item, as ``(added, modified, removed)``."""
        return (
            {self.ADDED_ID: self.added_text()},
            {"BR-F4-01": self.modified_text()},
            {"BR-F4-02": self.REASON},
        )

    def write_proposal(
        self,
        added: Optional[Dict[str, str]] = None,
        modified: Optional[Dict[str, str]] = None,
        removed: Optional[Dict[str, str]] = None,
        base: Optional[Dict[str, str]] = None,
        state: str = "open",
        merged_at: Optional[str] = None,
        ticket: Optional[str] = None,
        archived: bool = False,
    ) -> Path:
        """Write a proposal at its open path, or at its archive path, and return the file."""
        text = self.proposal_text(added, modified, removed, base, state, merged_at, ticket)
        path = self.archive_path(ticket) if archived else self.proposal_path(ticket)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def write_full_proposal(self) -> Path:
        """Write the proposal that adds, modifies and removes one page."""
        added, modified, removed = self.full_items()
        return self.write_proposal(added, modified, removed)

    def write_modifying_proposal(self, base: Optional[Dict[str, str]] = None) -> Path:
        """Write a proposal that only modifies the first rule."""
        return self.write_proposal(modified={"BR-F4-01": self.modified_text()}, base=base)

    def set_base(self, spec_id: str, digest: str) -> None:
        """Set the base row of an ID in the open proposal."""
        path = self.proposal_path()
        text = path.read_text(encoding="utf-8")
        pattern = re.compile(self.ROW.format(id=re.escape(spec_id)), re.MULTILINE)
        assert pattern.search(text), f"No base row for {spec_id}"
        path.write_text(pattern.sub(f"| {spec_id} | {digest} |", text), encoding="utf-8")

    def contradicting_text(self) -> str:
        """Make the second rule give a value and return the text of a first rule that gives another."""
        self.replace(CheckProject.RULE_TWO, "Filled in.", "Filled in. BR-F4-01 waits 30 seconds with BR-F4-02.")
        return self.body(CheckProject.RULE_ONE).replace(
            "Filled in.", "Filled in. BR-F4-01 waits 25 seconds with BR-F4-02.", 1
        )

    def console(self, answers: str = "", interactive: bool = False) -> TerminalConsole:
        """Return a console on a new probe, interactive with the given answers or not."""
        self.probe = TtyProbe(answers=answers, interactive=interactive)
        return TerminalConsole(probe=self.probe)

    def output(self) -> str:
        """Return what the last console printed."""
        return self.probe.output.getvalue()

    def creation(self, interactive: bool = False) -> SpecChangeCreation:
        """Return the creation flow."""
        return SpecChangeCreation(self.roots(), folder=self.SPECS, console=self.console("", interactive))

    def check(self, interactive: bool = False) -> SpecChangeCheck:
        """Return the check flow."""
        return SpecChangeCheck(self.roots(), folder=self.SPECS, console=self.console("", interactive))

    def merge(
        self, answers: str = "", interactive: bool = True, assume_yes: bool = False, dry_run: bool = False
    ) -> SpecChangeMerge:
        """Return the merge flow, with a console that gives the answers."""
        return SpecChangeMerge(
            self.roots(),
            folder=self.SPECS,
            assume_yes=assume_yes,
            dry_run=dry_run,
            console=self.console(answers, interactive),
        )

    def archive(self) -> SpecChangeArchive:
        """Return the archive flow."""
        return SpecChangeArchive(self.roots(), folder=self.SPECS, console=self.console())

    def spec_check(self) -> Tuple[ExitCode, str]:
        """Run ``SpecCheck`` on the living pages and return its exit code with what it printed."""
        probe = TtyProbe(interactive=False)
        code = SpecCheck(self.roots(), folder=self.SPECS, console=TerminalConsole(probe=probe)).check()
        return code, probe.output.getvalue()

    def problem_lines(self) -> List[str]:
        """Return the ``FAIL`` lines the last console printed."""
        return [line for line in self.output().splitlines() if line.startswith("FAIL  ")]

    def snapshot(self) -> Dict[str, Optional[bytes]]:
        """Return the bytes of every file of the project, and ``None`` for every folder."""
        return self.check_project.snapshot()
