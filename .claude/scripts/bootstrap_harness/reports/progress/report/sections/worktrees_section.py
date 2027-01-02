from __future__ import annotations

# Standard library imports
import json
from datetime import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.trees.clean_trees import CleanTrees
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.progress.models.exceptions import SEReportSourceFailed
from bootstrap_harness.reports.progress.report.report_commands import ReportCommands


class WorktreesSection:
    """The 🌿 Worktrees, background branches and pull requests section of the progress report (TKT-9).

    Attributes:
        CACHES (FrozenSet[str]): The folders whose files are no edit: caches and installed packages.
        TASK_TREES (Tuple[str, ...]): The folder, under the main checkout, of the workflow workers' worktrees.
        FILES_SHOWN (int): The uncommitted files listed per worktree.
        COMMITS_SHOWN (int): The commits listed per worktree.
        STATUS_ICONS (Dict[str, str]): The icon of a file's git status: new, deleted, in conflict, changed.
        PR_FIELDS (str): The fields ``gh pr list`` gives.
        CONFLICTS (FrozenSet[str]): The ``mergeable`` and ``mergeStateStatus`` values of a pull request that conflicts
            with its base branch.
        commands (ReportCommands): Runs ``git`` and ``gh``.
        logger (Logger): Logger instance.

    Notes:
        - **The last edit is read from the files git lists as changed**, never by walking the tree (a worktree holds
          about 94,000 files). A file under a cache (``__pycache__``, ``.ruff_cache``, ``.pytest_cache``, ``.venv``,
          ``node_modules``) is no edit and is counted nowhere: a test run rewrites them while nobody edits anything.
        - ``gh pr checks`` has no ``--json``: its tab-separated output gives each check's state in its second column.
          Without ``gh``, a GitHub remote or the network, the pull requests give one ⚠️ line.
        - **Only this repository's own trees are hidden** (``hidden``): a worker's under ``<main>/.claude/worktrees/``
          and a clean tree of ``checks.py`` directly in ``CleanTrees``'s folder beside the main checkout. Any path
          holding ``erp-checks`` was once hidden, so inside ``checks.py`` (whose pytest temporary folder is
          ``.<repository>-erp-checks/erp-checks-<pid>-pytest/``) every worktree a test made disappeared, and a test of
          this section failed in every ticket's gate.
        - **A pull request that conflicts with its base says so** (``⚠️ conflicts with develop``, 🙋 as it needs the
          person): ``mergeable`` CONFLICTING or ``mergeStateStatus`` DIRTY, asked in the one ``gh pr list`` call.
          ``automerge.yml`` never merges it, and on 2026-12-18 #365 and #367 sat for more than 30 minutes on a line
          that showed every check passed (L-110). UNKNOWN, which GitHub gives for a few seconds after a push, shows
          nothing.
        - **A worktree removed while the report reads it is skipped**, with one ``DEBUG`` line, and the other
          worktrees and the pull requests still print: ``git worktree list`` names it, then a finish removes it (its
          ``<ID>-rebuild-*`` tree) before ``git -C`` reads it. On 2026-12-21 that one ``git -C`` exit 128 made the
          whole section one ⚠️ line (L-138). A worktree still on disk that git cannot read keeps that ⚠️ line.
    """

    CACHES: ClassVar[FrozenSet[str]] = frozenset(
        {"__pycache__", ".ruff_cache", ".pytest_cache", ".mypy_cache", ".venv", "node_modules"}
    )
    TASK_TREES: ClassVar[Tuple[str, ...]] = (".claude", "worktrees")
    FILES_SHOWN: ClassVar[int] = 12
    COMMITS_SHOWN: ClassVar[int] = 3
    STATUS_ICONS: ClassVar[Dict[str, str]] = {"??": "🆕", "D": "🗑️", "U": "⚔️"}
    PR_FIELDS: ClassVar[str] = "number,title,labels,baseRefName,mergeable,mergeStateStatus"
    CONFLICTS: ClassVar[FrozenSet[str]] = frozenset({"CONFLICTING", "DIRTY"})

    def __init__(self, commands: Optional[ReportCommands] = None, logger: Optional[Logger] = None) -> None:
        """Create the section.

        Args:
            commands (Optional[ReportCommands]): Runs ``git`` and ``gh``. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.commands = commands if commands else ReportCommands(self.logger)

    ############################
    # Internal Helpers Methods #
    ############################

    def _worktrees(self, main: Path) -> List[Tuple[str, str, bool]]:
        """Return every checkout of the repository: its folder, its branch and whether it is locked (in use).

        Args:
            main (Path): The main checkout.

        Returns:
            List[Tuple[str, str, bool]]: The folder, the branch and the locked flag of each checkout.
        """
        self.logger.debug(
            "Returning every checkout of the repository: its folder, its branch and whether it is locked (in use)."
        )
        out = self.commands.output(["git", "-C", str(main), "worktree", "list", "--porcelain"])
        found: List[Tuple[str, str, bool]] = []
        for block in out.strip().split("\n\n"):
            fields = dict([*line.split(" ", 1), ""][:2] for line in block.splitlines())
            if "worktree" in fields:
                branch = fields.get("branch", "").removeprefix("refs/heads/") or "(detached)"
                found.append((fields["worktree"], branch, "locked" in fields))
        return found

    def _status(self, tree: Path) -> List[Tuple[str, str]]:
        """Return each uncommitted file of a checkout with its git status code, the files of caches left out.

        Args:
            tree (Path): The checkout to read.

        Returns:
            List[Tuple[str, str]]: Each uncommitted file with its git status code.
        """
        self.logger.debug(
            "Returning each uncommitted file of a checkout with its git status code, the files of caches left out."
        )
        out = self.commands.output(["git", "-C", str(tree), "status", "--porcelain", "--untracked-files=all"])
        changed = [(line[:2].strip(), line[3:].split(" -> ")[-1].strip('"')) for line in out.splitlines() if line]
        return [(code, name) for code, name in changed if not self.CACHES & set(Path(name).parts)]

    def _ahead(self, tree: Path) -> str:
        """Return how many commits a checkout has that ``develop`` has not, ``?`` without a ``develop``.

        Args:
            tree (Path): The checkout to read.

        Returns:
            str: The number of commits ahead of ``develop``, or ``?``.
        """
        self.logger.debug(
            "Returning how many commits a checkout has that ``develop`` has not, ``?`` without a ``develop``."
        )
        for base in ("origin/develop", "develop"):
            try:
                return self.commands.output(["git", "-C", str(tree), "rev-list", "--count", f"{base}..HEAD"]).strip()
            except SEReportSourceFailed:
                continue
        return "?"

    def _icon(self, code: str) -> str:
        """Return the icon of a file's git status.

        Args:
            code (str): The git status code of a file.

        Returns:
            str: The icon of the status.
        """
        return next((icon for key, icon in self.STATUS_ICONS.items() if key in code), "✏️")

    def _tree_lines(self, path: str, branch: str) -> List[str]:
        """Return the lines of one background worktree: its counts, its files, its last edit and its commits.

        Args:
            path (str): The folder of the worktree.
            branch (str): The branch the worktree has checked out.

        Returns:
            List[str]: The lines of the worktree.
        """
        self.logger.debug(
            "Returning the lines of one background worktree: its counts, its files, its last edit and its commits."
        )
        tree = Path(path)
        changed = self._status(tree)
        edit = self.last_edit(tree, [name for code, name in changed if "D" not in code])
        lines = [
            f"- 🤖 {branch} · 📂 {tree.name} · ✏️ {len(changed)} uncommitted · 🧾 {self._ahead(tree)} commit(s) ahead"
            f" of develop · 🕘 {edit}"
        ]
        lines += [f"  - {self._icon(code)} {name}" for code, name in changed[: self.FILES_SHOWN]]
        if len(changed) > self.FILES_SHOWN:
            lines.append(f"  - … {len(changed) - self.FILES_SHOWN} more")
        try:
            log = self.commands.output(["git", "-C", path, "log", "--format=%h %s", "origin/develop..HEAD"])
        except SEReportSourceFailed:
            log = ""
        lines += [f"  - 🧾 {line}" for line in log.splitlines()[: self.COMMITS_SHOWN]]
        return lines

    def _half_there(self, path: str) -> bool:
        """Tell whether a worktree's folder is gone, or is there without its ``.git`` entry.

        Args:
            path (str): The folder of the worktree.

        Returns:
            bool: True when the folder is missing or holds no ``.git``, as while git creates or removes it.
        """
        return not (Path(path) / ".git").exists()

    def _present_tree_lines(self, path: str, branch: str) -> List[str]:
        """Return the lines of one background worktree, none when it is being created or removed as it is read.

        Args:
            path (str): The folder of the worktree.
            branch (str): The branch the worktree has checked out.

        Returns:
            List[str]: The lines of the worktree, empty when its folder or its ``.git`` entry is gone.

        Raises:
            SEReportSourceFailed: When git cannot read a worktree whose folder and ``.git`` entry are still there.

        Notes:
            - A finish removes its temporary ``<ID>-rebuild-*`` worktree at any moment, so a worktree that
              ``git worktree list`` gave may be gone before or during ``git -C`` (L-138).
            - ``checks.py`` creates and removes its ``scratch-*`` trees beside a worktree: for a moment the folder is
              there without its ``.git`` file, and ``git -C`` would fail or read the repository above it (L-224).
        """
        if self._half_there(path):
            self.logger.debug("Worktree %s is being created or removed as the report reads it: skipped.", path)
            return []
        try:
            return self._tree_lines(path, branch)
        except SEReportSourceFailed:
            if not self._half_there(path):
                self.logger.error("Worktree %s is there, but git cannot read it.", path)
                raise
            self.logger.debug("Worktree %s was removed while the report read it: skipped.", path)
            return []

    def _merge_problem(self, pull: JsonTypes.Object) -> str:
        """Return what keeps an open pull request from merging, as the end of its line.

        Args:
            pull (JsonTypes.Object): The pull request, as ``gh pr list --json`` gives it.

        Returns:
            str: `` · ⚠️ conflicts with <base>`` when it conflicts with its base branch, or an empty string (UNKNOWN
            included, which GitHub gives for a few seconds after a push).
        """
        states = {str(pull.get("mergeable", "")), str(pull.get("mergeStateStatus", ""))}
        if not self.CONFLICTS & states:
            self.logger.debug("Pull request #%s has no merge conflict.", pull.get("number"))
            return ""
        base = str(pull.get("baseRefName") or "develop")
        self.logger.warning("Pull request #%s conflicts with %s and cannot merge.", pull.get("number"), base)
        return f" · ⚠️ conflicts with {base}"

    def _pull_request_lines(self, main: Path) -> List[str]:
        """Return every open pull request with its labels, its checks by state and a conflict with its base.

        Args:
            main (Path): The main checkout.

        Returns:
            List[str]: The lines of the open pull requests.
        """
        try:
            out = self.commands.output(["gh", "pr", "list", "--state", "open", "--json", self.PR_FIELDS], cwd=main)
            pulls = json.loads(out or "[]")
        except (SEReportSourceFailed, json.JSONDecodeError) as error:
            self.logger.warning("The pull requests cannot be listed: %s.", type(error).__name__)
            return [f"⚠️ pull requests: gh is missing, offline or has no GitHub remote here ({error})."]
        if not pulls:
            return ["🔀 no open pull request"]
        lines: List[str] = []
        for pull in pulls:
            number, title = pull.get("number"), str(pull.get("title", ""))
            labels = ", ".join(str(label.get("name", "")) for label in pull.get("labels", [])) or "none"
            try:
                checks = self.commands.output(["gh", "pr", "checks", str(number)], cwd=main, any_exit=True)
            except SEReportSourceFailed:
                checks = ""
            tally: Dict[str, int] = {}
            for line in checks.splitlines():
                parts = line.split("\t")
                if len(parts) > 1:
                    tally[parts[1]] = tally.get(parts[1], 0) + 1
            ci = " · ".join(f"{state} {count}" for state, count in sorted(tally.items())) or "none"
            problem = self._merge_problem(pull)
            icon = "🙋" if "needs-person" in labels or problem else ("📦" if title.startswith("deps:") else "🔀")
            lines.append(f"- {icon} #{number} {title} · 🏷️ {labels} · CI: {ci}{problem}")
        return lines

    ############################
    # Publicly Exposed Methods #
    ############################

    def hidden(self, main: Path, path: Path) -> bool:
        """Return whether a worktree is the harness's own: a workflow worker's, or a clean tree of ``checks.py``.

        Args:
            main (Path): The main checkout.
            path (Path): The worktree.

        Returns:
            bool: True for a folder under ``<main>/.claude/worktrees/``, or an ``erp-checks-*`` folder directly in
            ``<parent>/.<repository>-erp-checks/``.
        """
        self.logger.debug(
            "Returning whether a worktree is the harness's own: a workflow worker's, or a clean tree of ``checks.py``."
        )
        checks = main.parent / f".{main.name}{CleanTrees.CHECKS_FOLDER_SUFFIX}"
        clean = path.parent == checks and path.name.startswith(CleanTrees.TREE_PREFIX)
        return clean or path.is_relative_to(main.joinpath(*self.TASK_TREES))

    def last_edit(self, tree: Path, names: List[str]) -> str:
        """Return the file of a checkout changed last.

        Args:
            tree (Path): The checkout.
            names (List[str]): Its uncommitted files, relative to it, caches already left out.

        Returns:
            str: ``last edit: <file> at HH:MM:SS``, or the time of its last commit when no file is uncommitted.
        """
        self.logger.debug("Returning the file of a checkout changed last.")
        newest: Optional[Tuple[float, str]] = None
        for name in names:
            try:
                moment = (tree / name).stat().st_mtime
            except OSError:
                continue
            if newest is None or moment > newest[0]:
                newest = (moment, name)
        if newest:
            return f"last edit: {newest[1]} at {datetime.fromtimestamp(newest[0]).strftime('%H:%M:%S')}"
        try:
            stamp = self.commands.output(["git", "-C", str(tree), "log", "-1", "--format=%ct"]).strip()
        except SEReportSourceFailed:
            return "no edit and no commit"
        when = datetime.fromtimestamp(int(stamp)).strftime("%H:%M:%S") if stamp.isdigit() else "?"
        return f"no uncommitted edit, last commit at {when}"

    def lines(self, main: Path) -> List[str]:
        """Return the 🌿 section: the worktrees, each background branch, the main checkout and the pull requests.

        Args:
            main (Path): The main checkout.

        Returns:
            List[str]: The lines of the section.
        """
        trees = self._worktrees(main)
        others = [tree for tree in trees if Path(tree[0]) != main]
        locked = sum(1 for tree in others if tree[2])
        lines = [
            f"🌳 worktrees besides the main checkout: {len(others)} · 🔒 in use {locked}"
            f" · 💤 left over {len(others) - locked}"
        ]
        for path, branch, _ in others:
            if not self.hidden(main, Path(path)):
                lines += self._present_tree_lines(path, branch)
        main_branch = next((branch for path, branch, _ in trees if Path(path) == main), "?")
        lines.append(f"✏️ uncommitted files in the main checkout ({main_branch}): {len(self._status(main))}")
        lines += self._pull_request_lines(main)
        self.logger.debug("Read %d worktrees.", len(trees))
        return lines
