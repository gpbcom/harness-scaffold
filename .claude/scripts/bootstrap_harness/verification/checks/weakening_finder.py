from __future__ import annotations

# Standard library imports
import re
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.verification.models.diff_hunk import DiffHunk


class WeakeningFinder:
    """The tests a change weakens: removed or changed assertions and added skip markers.

    Attributes:
        HUNK (re.Pattern[str]): The header of a hunk.
        TEST_DIRS (Tuple[str, ...]): The folders whose files are tests.
        TEST_NAME (re.Pattern[str]): The names of test files.
        ASSERTION (re.Pattern[str]): A line that asserts.
        SKIP (re.Pattern[str]): A line that skips or expects the failure of a test.
        logger (Logger): Logger instance.

    Notes:
        - UC-F25-34 and UC-F25-35 (error flow 3e) reject a candidate whose tests were made weaker to pass. This class
          reads the unified diff (zero context lines) between a base commit and a head commit, or the working tree,
          and lists each weakened line of a test file.
        - Pairing: within one file, a removed assertion whose normalised text is added again (anywhere in that file)
          is kept and is no weakening. Otherwise, inside one hunk, the removed and the added assertions are paired in
          order: a pair is a ``changed_assertion``, a removed assertion left without a partner is a
          ``removed_assertion``.
        - An added skip marker that the file did not already hold is a ``skipped_test``.
        - A reported line is the line of the base file for an assertion and the line of the new file for a skip
          marker.
    """

    HUNK: ClassVar[re.Pattern[str]] = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
    TEST_DIRS: ClassVar[Tuple[str, ...]] = ("tests", "test", "e2e", "__tests__")
    TEST_NAME: ClassVar[re.Pattern[str]] = re.compile(
        r"(^test_.*\.py$)|(_test\.py$)|(\.(spec|test)\.(ts|tsx|js|jsx|mjs)$)"
    )
    ASSERTION: ClassVar[re.Pattern[str]] = re.compile(
        r"^\s*assert\b|\bexpect\s*\(|\bassert[A-Z_]\w*\s*\(|\bself\.assert\w*\(|\bpytest\.raises\b|\bassert_\w+\("
    )
    SKIP: ClassVar[re.Pattern[str]] = re.compile(
        r"@pytest\.mark\.(skip|skipif|xfail)\b|\bpytest\.(skip|xfail)\s*\(|\b(test|it|describe)\.(skip|fixme)\b"
        r"|\b(xit|xtest|xdescribe)\s*\(|@unittest\.skip"
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the finder.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _git(self, top: Path, *args: str) -> str:
        """Run one git command in a folder and return its output.

        Args:
            top (Path): The repository root.
            *args (str): The arguments of git.

        Returns:
            str: The standard output.

        Raises:
            subprocess.CalledProcessError: When git fails.
        """
        done = subprocess.run(
            ["git", "-c", "core.quotepath=off", *args], cwd=top, check=True, capture_output=True, text=True
        )
        self.logger.debug("Ran git %s.", args[0] if args else "")
        return done.stdout

    def _normal(self, text: str) -> str:
        """Normalise a line so that indentation and trailing spaces never matter.

        Args:
            text (str): The line.

        Returns:
            str: The line with single spaces.
        """
        return " ".join(text.split())

    def _parse(self, diff: str) -> Dict[str, List[DiffHunk]]:
        """Parse a zero-context diff into, per file, its hunks.

        Args:
            diff (str): The unified diff.

        Returns:
            Dict[str, List[DiffHunk]]: The hunks of each file.
        """
        files: Dict[str, List[DiffHunk]] = {}
        current = ""
        old_name = ""
        in_hunk = False
        for line in diff.splitlines():
            if line.startswith("diff --git "):
                in_hunk = False
                old_name = ""
                current = ""
            elif not in_hunk and line.startswith("--- "):
                old_name = line[4:]
            elif not in_hunk and line.startswith("+++ "):
                new_name = line[4:]
                name = old_name if new_name == "/dev/null" else new_name
                current = name[2:] if name[:2] in ("a/", "b/") else name
            elif line.startswith("@@"):
                match = self.HUNK.match(line)
                if match and current:
                    in_hunk = True
                    files.setdefault(current, []).append(DiffHunk(int(match.group(1)), int(match.group(3)), [], []))
            elif in_hunk and current and line.startswith("-"):
                files[current][-1].removed.append(line[1:])
            elif in_hunk and current and line.startswith("+"):
                files[current][-1].added.append(line[1:])
        self.logger.debug("Parsed the hunks of %d files.", len(files))
        return files

    def _item(self, file: str, line: int, kind: str, text: str) -> JsonTypes.Object:
        """Build one finding.

        Args:
            file (str): The file.
            line (int): The line.
            kind (str): ``removed_assertion``, ``skipped_test`` or ``changed_assertion``.
            text (str): The line of code.

        Returns:
            JsonTypes.Object: The finding.
        """
        return {"file": file, "line": line, "kind": kind, "text": text.strip()}

    def _file_findings(self, name: str, hunks: List[DiffHunk]) -> List[JsonTypes.Object]:
        """List the weakenings of one test file from its hunks.

        Args:
            name (str): The file.
            hunks (List[DiffHunk]): Its hunks.

        Returns:
            List[JsonTypes.Object]: The findings.
        """
        kept: Dict[str, int] = {}
        old_skips: Dict[str, int] = {}
        for hunk in hunks:
            for text in hunk.added:
                if self.ASSERTION.search(text):
                    kept[self._normal(text)] = kept.get(self._normal(text), 0) + 1
            for text in hunk.removed:
                if self.SKIP.search(text):
                    old_skips[self._normal(text)] = old_skips.get(self._normal(text), 0) + 1
        found: List[JsonTypes.Object] = []
        for hunk in hunks:
            leftover: List[Tuple[int, str]] = []
            for offset, text in enumerate(hunk.removed):
                key = self._normal(text)
                if not self.ASSERTION.search(text):
                    continue
                if kept.get(key, 0) > 0:
                    kept[key] -= 1
                    continue
                leftover.append((hunk.old_line + offset, text))
            fresh = [text for text in hunk.added if self.ASSERTION.search(text)]
            for index, (line, text) in enumerate(leftover):
                kind = "changed_assertion" if index < len(fresh) else "removed_assertion"
                found.append(self._item(name, line, kind, text))
            for offset, text in enumerate(hunk.added):
                key = self._normal(text)
                if not self.SKIP.search(text):
                    continue
                if old_skips.get(key, 0) > 0:
                    old_skips[key] -= 1
                    continue
                found.append(self._item(name, hunk.new_line + offset, "skipped_test", text))
        self.logger.debug("Found %d weakenings in %s.", len(found), name)
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_test_file(self, path: str) -> bool:
        """Tell whether a path is a test file: in a tests or e2e folder, or named as a test.

        Args:
            path (str): The path.

        Returns:
            bool: Whether it is a test file.
        """
        parts = path.split("/")
        if any(part in self.TEST_DIRS for part in parts[:-1]):
            self.logger.debug("%s is in a tests folder.", path)
            return True
        named = self.TEST_NAME.search(parts[-1]) is not None
        self.logger.debug("%s is named as a test: %s.", path, named)
        return named

    def find(self, top: Path, base: str, head: Optional[str]) -> List[JsonTypes.Object]:
        """Find the weakened tests between a base commit and a head commit.

        Args:
            top (Path): The root of the git repository.
            base (str): The commit to compare from.
            head (Optional[str]): The commit to compare to, or ``None`` for the working tree, untracked test files
                included.

        Returns:
            List[JsonTypes.Object]: Items ``{file, line, kind, text}``, the kind being ``removed_assertion``,
                ``skipped_test`` or ``changed_assertion``.
        """
        args = ["diff", "--unified=0", "--no-renames", "--no-color", base]
        if head is not None:
            args.append(head)
        files = self._parse(self._git(top, *args))
        if head is None:
            for name in self._git(top, "ls-files", "--others", "--exclude-standard").splitlines():
                text = (top / name).read_text(encoding="utf-8", errors="replace")
                files[name] = [DiffHunk(0, 1, [], text.splitlines())]
        found: List[JsonTypes.Object] = []
        for name in sorted(files):
            if self.is_test_file(name):
                found.extend(self._file_findings(name, files[name]))
        self.logger.info("Found %d weakened lines.", len(found))
        return found
