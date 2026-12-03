from __future__ import annotations

# Standard library imports
import re
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


class SignalFinder:
    """The false-confidence signals of a candidate commit (UC-F25-34, step 4 and alternative flow 4a).

    Attributes:
        APP_PATTERN (re.Pattern[str]): A front-end path: its app folder, then the path inside it.
        STUB_MARKERS (Tuple[str, ...]): What a spec that stubs the network contains.
        SPEC_SUFFIXES (Tuple[str, ...]): The suffixes of a Playwright spec.
        NOT_RUN (Tuple[str, ...]): The statuses of a check that did not run.
        logger (Logger): Logger instance.

    Notes:
        - A green suite can still say little. This class lists three signals, with the files that raise them: a front
          end changed with no passed Playwright check (``no_full_flow``), a front end whose Playwright specs only stub
          the network (``mocks_only``), and an acceptance criterion whose check never ran (``criteria_not_covered``).
          It reads git only.
    """

    APP_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"^(frontend/(?:portals/[^/]+|[^/]+))/(.+)$")
    STUB_MARKERS: ClassVar[Tuple[str, ...]] = ("page.route(", "context.route(", "route.fulfill(")
    SPEC_SUFFIXES: ClassVar[Tuple[str, ...]] = (".ts", ".js", ".mts", ".mjs")
    NOT_RUN: ClassVar[Tuple[str, ...]] = ("skipped", "not_applicable", "pending")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the finder.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _git_lines(self, top: Path, *arguments: str) -> List[str]:
        """Run one read-only git command and return its non-empty output lines.

        Args:
            top (Path): The repository root.
            *arguments (str): The arguments of git.

        Returns:
            List[str]: The lines.

        Raises:
            subprocess.CalledProcessError: When git fails.
        """
        done = subprocess.run(
            ["git", "-C", str(top), *arguments], check=True, capture_output=True, text=True, encoding="utf-8"
        )
        lines = [line for line in done.stdout.splitlines() if line.strip()]
        self.logger.debug("Git %s printed %d lines.", arguments[0] if arguments else "", len(lines))
        return lines

    def _git_text(self, top: Path, commit: str, relative: str) -> Optional[str]:
        """Return a file's content at a commit.

        Args:
            top (Path): The repository root.
            commit (str): The commit.
            relative (str): The path of the file.

        Returns:
            Optional[str]: The content, or ``None`` when it cannot be read.
        """
        done = subprocess.run(
            ["git", "-C", str(top), "show", f"{commit}:{relative}"], capture_output=True, text=True, encoding="utf-8"
        )
        if done.returncode != 0:
            self.logger.debug("The file %s cannot be read at the commit.", relative)
            return None
        return done.stdout

    def _split_app(self, path: str) -> Optional[List[str]]:
        """Split a front-end path into its app folder and the path inside it.

        Args:
            path (str): The path.

        Returns:
            Optional[List[str]]: The app folder and the inner path, or ``None`` outside a front end.
        """
        found = self.APP_PATTERN.match(path)
        if not found:
            self.logger.debug("The path %s is outside a front end.", path)
            return None
        return [found.group(1), found.group(2)]

    def _is_stubbed(self, content: str) -> bool:
        """Tell whether a spec intercepts the network.

        Args:
            content (str): The spec.

        Returns:
            bool: Whether it stubs the network.
        """
        return any(marker in content for marker in self.STUB_MARKERS)

    def _has_full_flow(self, checks: List[JsonTypes.Object]) -> bool:
        """Tell whether a Playwright check passed.

        Args:
            checks (List[JsonTypes.Object]): The checks run.

        Returns:
            bool: Whether one named a Playwright command and passed.
        """
        return any(
            "playwright" in str(check.get("command", "")) and check.get("status") == "passed" for check in checks
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def find(
        self,
        top: Path,
        base: str,
        commit: str,
        checks: List[JsonTypes.Object],
        criteria: List[Dict[str, str]],
    ) -> List[JsonTypes.Object]:
        """List the false-confidence signals of a candidate commit.

        Args:
            top (Path): The repository root.
            base (str): The base commit.
            commit (str): The candidate commit.
            checks (List[JsonTypes.Object]): The checks run, each with ``name``, ``command`` and ``status``.
            criteria (List[Dict[str, str]]): The acceptance criteria, each with ``id`` and ``check``.

        Returns:
            List[JsonTypes.Object]: Signals as ``{kind, detail, files}``.
        """
        changed = self._git_lines(top, "diff", "--name-only", base, commit)
        screens: Dict[str, List[str]] = {}
        for path in changed:
            parts = self._split_app(path)
            if parts and not parts[1].startswith("e2e/"):
                screens.setdefault(parts[0], []).append(path)
        signals: List[JsonTypes.Object] = []
        if screens and not self._has_full_flow(checks):
            files = sorted(path for paths in screens.values() for path in paths)
            signals.append(
                {
                    "kind": "no_full_flow",
                    "detail": "A front end changed and no Playwright check passed against the real images.",
                    "files": files,
                }
            )
        tracked = self._git_lines(top, "ls-tree", "-r", "--name-only", commit)
        for app in sorted(screens):
            prefix = f"{app}/e2e/"
            all_specs = [path for path in tracked if path.startswith(prefix) and path.endswith(self.SPEC_SUFFIXES)]
            specs = [path for path in changed if path in all_specs] or all_specs
            contents = {path: self._git_text(top, commit, path) or "" for path in specs}
            if specs and all(self._is_stubbed(text) for text in contents.values()):
                signals.append(
                    {
                        "kind": "mocks_only",
                        "detail": f"Every Playwright spec of {app} stubs the network, so no real flow was tested.",
                        "files": sorted(specs),
                    }
                )
        ran = {str(check.get("name")) for check in checks if check.get("status") not in self.NOT_RUN}
        for criterion in criteria:
            if criterion.get("check") not in ran:
                signals.append(
                    {
                        "kind": "criteria_not_covered",
                        "detail": (
                            f"Criterion {criterion.get('id')} names the check {criterion.get('check')!r}, "
                            "which never ran."
                        ),
                        "files": [],
                    }
                )
        self.logger.info("Found %d false-confidence signals.", len(signals))
        return signals
