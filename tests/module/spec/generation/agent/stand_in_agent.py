from __future__ import annotations

# Standard library imports
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.page.request import SpecPageRequest
from hscaffold.module.spec.page.creation import SpecPageCreation


class StandInAgent:
    """The process the stand-in AI tool starts: a writer that edits pages, or a reviewer that answers a verdict.

    Attributes:
        KIND_VARIABLE (ClassVar[str]): The variable that holds ``writer`` or ``reviewer``.
        TASK_VARIABLE (ClassVar[str]): The variable that holds the task id.
        CALLS_VARIABLE (ClassVar[str]): The variable that holds the file where each agent appends its line.
        INVENT_VARIABLE (ClassVar[str]): The variable that holds a statement the writer adds to its pages.
        REFUSE_VARIABLE (ClassVar[str]): The variable that holds a statement the reviewer refuses.
        TOUCH_VARIABLE (ClassVar[str]): The variable that, when set to ``1``, makes the writer edit the record.
        COMMIT_VARIABLE (ClassVar[str]): The variable that, when set to ``1``, makes the writer commit.
        FAIL_VARIABLE (ClassVar[str]): The variable that holds the kind of agent that fails.
        BARE_VARIABLE (ClassVar[str]): The variable that, when set to ``1``, makes the reviewer answer no verdict.
        EXTRA_VARIABLE (ClassVar[str]): The variable that holds the statement of a further page the writer makes.
        LEDGER_ONLY_VARIABLE (ClassVar[str]): The variable that, when set to ``1``, makes the writer skip every page
            that is not a page of its listed items (a further page is left untouched).
        STRAY_VARIABLE (ClassVar[str]): The variable that holds the path of a further file the writer appends to.
        BLOCK_VARIABLE (ClassVar[str]): The variable that holds the kind of agent that answers it is blocked.
        SCRIBBLE_VARIABLE (ClassVar[str]): The variable that, when set to ``1``, makes the reviewer write a file.
        SCRIBBLE_PATH (ClassVar[str]): The path of that file, relative to the folder the reviewer works in.
        SOURCED_LINE (ClassVar[str]): The line the writer appends to each page.
        RECORD_PATH (ClassVar[str]): The path of the record, relative to the project.
        PAGE_PATTERN (ClassVar[str]): The line of a brief that names a page: a spec id, then its path.
    """

    KIND_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_KIND"
    TASK_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_TASK"
    CALLS_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_CALLS"
    INVENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_INVENT"
    REFUSE_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_REFUSE"
    TOUCH_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_TOUCH"
    COMMIT_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_COMMIT"
    FAIL_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_FAIL"
    BARE_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_BARE"
    EXTRA_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_EXTRA"
    LEDGER_ONLY_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_LEDGER_ONLY"
    STRAY_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_STRAY"
    BLOCK_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_BLOCK"
    SCRIBBLE_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_SCRIBBLE"
    SCRIBBLE_PATH: ClassVar[str] = "scribble.txt"
    SOURCED_LINE: ClassVar[str] = "Sourced from the record."
    RECORD_PATH: ClassVar[str] = "docs/INTERVIEW.md"
    PAGE_PATTERN: ClassVar[str] = r"^(?:- )?([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*) (\S+\.md)$"

    ############################
    # Internal Helpers Methods #
    ############################

    def _pages(self, brief: str) -> List[Tuple[str, str]]:
        return [(match.group(1), match.group(2)) for match in re.finditer(self.PAGE_PATTERN, brief, re.MULTILINE)]

    def _append(self, path: Path, line: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")

    def _insert(self, path: Path, line: str) -> None:
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        lines = text.splitlines()
        rules = [index for index, current in enumerate(lines) if current.strip() == "---"]
        at = rules[-1] if rules else len(lines)
        lines.insert(at, line)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def _extra(self) -> None:
        root = Path.cwd()
        made = SpecPageCreation(ScopeRoots(project=root, home=root / ".home"), "docs/specs").create_all(
            [SpecPageRequest(kind="d", owner=None, title="A further page")]
        )
        for _, page in made:
            path = root / page if (root / page).exists() else root / "docs/specs" / page
            self._insert(path, self.SOURCED_LINE)
            self._insert(path, os.environ.get(self.EXTRA_VARIABLE, ""))

    def _write(self, brief: str) -> int:
        for _, page in self._pages(brief):
            if os.environ.get(self.LEDGER_ONLY_VARIABLE) == "1" and "further-page" in page:
                continue
            self._insert(Path(page), self.SOURCED_LINE)
            invented = os.environ.get(self.INVENT_VARIABLE)
            if invented:
                self._insert(Path(page), invented)
        if (
            os.environ.get(self.EXTRA_VARIABLE)
            and os.environ.get(self.LEDGER_ONLY_VARIABLE) != "1"
            and not any("further-page" in page for _, page in self._pages(brief))
        ):
            self._extra()
        if os.environ.get(self.TOUCH_VARIABLE) == "1":
            self._append(Path(self.RECORD_PATH), "The writer edited the record.")
        stray = os.environ.get(self.STRAY_VARIABLE)
        if stray:
            self._append(Path(stray), "The writer strayed.")
        if os.environ.get(self.COMMIT_VARIABLE) == "1":
            subprocess.run(["git", "add", "-A"], check=True, capture_output=True)
            subprocess.run(["git", "commit", "-q", "-m", "The writer commits."], check=True, capture_output=True)
        return self._answer({"status": "done"})

    def _review(self, brief: str) -> int:
        if os.environ.get(self.SCRIBBLE_VARIABLE) == "1":
            self._append(Path(self.SCRIBBLE_PATH), "The reviewer wrote a file.")
        if os.environ.get(self.BARE_VARIABLE) == "1":
            return self._answer({"status": "done"})
        refused = os.environ.get(self.REFUSE_VARIABLE)
        pages = self._pages(brief)
        text = Path(pages[0][1]).read_text(encoding="utf-8") if pages else ""
        if refused and refused in text.splitlines():
            return self._answer({"status": "done", "accepted": False, "unsourced": [refused]})
        return self._answer({"status": "done", "accepted": True, "unsourced": []})

    def _answer(self, result: Dict[str, JsonValue]) -> int:
        sys.stdout.write(json.dumps({"text": "", "result": result}))
        sys.stdout.flush()
        return 0

    ############################
    # Publicly Exposed Methods #
    ############################

    def main(self) -> int:
        brief = sys.stdin.read()
        kind = os.environ.get(self.KIND_VARIABLE, "")
        self._append(Path(os.environ[self.CALLS_VARIABLE]), f"{kind} {os.environ.get(self.TASK_VARIABLE, '')}")
        if os.environ.get(self.FAIL_VARIABLE) == kind:
            sys.stderr.write("The stand-in agent fails.\n")
            return 1
        if os.environ.get(self.BLOCK_VARIABLE) == kind:
            return self._answer({"status": "blocked"})
        return self._write(brief) if kind == "writer" else self._review(brief)
