from __future__ import annotations

# Standard library imports
import hashlib
import json
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.check_commands import CheckCommands
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.checks.trees.clean_trees import CleanTrees


class VerdictKey:
    """The key of what a verdict of the code checks judged, so that a later run with the same key reuses it (TKT-18).

    Attributes:
        CHECK_TOOLS (Tuple[str, ...]): The tools whose presence decides whether a check applies: a verdict made
            without one is not reused once it is there.
        PACKAGE (Path): The folder of the code of the checks, whose sources are part of the key.
        PUSH_PARTS (Tuple[str, ...]): The parts of the key that must be equal for the push run to reuse a verdict:
            the ticket's own files, by name and content, and the code of the checks.
        runner (CheckCommands): Runs git and looks the tools up.
        repository (CheckRepository): Reads the open tickets.
        trees (CleanTrees): Writes the tree of the ticket's changes.
        logger (Logger): Logger instance.

    Notes:
        The tree of the code, the files changed, the base they are changed from, the commit of ``origin/develop`` they
        are checked onto, the code of the checks, the tools on the ``PATH`` and the files of the other open tickets
        (``structure with open tickets``): when one of them differs, the code checks run again. A verdict made onto an
        older ``develop`` is never reused, since a rule merged on ``develop`` since may fail the same code (TKT-6). The
        code of the checks is every Python file of this package, as it was the bytes of ``checks.py`` before the
        script was converted (TKT-33).
        The ``own`` part is the content of the ticket's own files, whatever ``HEAD`` holds: with ``files`` and
        ``script``, it is what the push run compares (``PUSH_PARTS``), so that a ``develop`` or another ticket that
        moved does not run the whole suite again (TKT-18).
    """

    CHECK_TOOLS: ClassVar[Tuple[str, ...]] = ("uv", "pnpm", "terraform", "helm", "docker", "trivy")
    PACKAGE: ClassVar[Path] = Path(__file__).resolve().parents[1]
    PUSH_PARTS: ClassVar[Tuple[str, ...]] = ("own", "files", "script")

    def __init__(
        self,
        runner: Optional[CheckCommands] = None,
        repository: Optional[CheckRepository] = None,
        trees: Optional[CleanTrees] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the key.

        Args:
            runner (Optional[CheckCommands]): Runs git. Defaults to a new one.
            repository (Optional[CheckRepository]): Reads the open tickets. Defaults to one on ``runner``.
            trees (Optional[CleanTrees]): Gives the checks folder. Defaults to ones on ``runner``.
            logger (Optional[Logger]): Logger instance.
        """
        self.runner = runner if runner else CheckCommands()
        self.repository = repository if repository else CheckRepository(self.runner)
        self.trees = trees if trees else CleanTrees(self.runner, self.repository)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _code_digest(self) -> str:
        """Return the digest of the code of the checks: every Python file of this package, with its path.

        Returns:
            str: The hexadecimal SHA-256 digest.
        """
        digest = hashlib.sha256()
        for path in sorted(self.PACKAGE.rglob("*.py")):
            digest.update(str(path.relative_to(self.PACKAGE)).encode("utf-8") + b"\0" + path.read_bytes())
        self.logger.debug("Digested the code of the checks.")
        return digest.hexdigest()

    def _own_digest(self, files: List[str], root: Path) -> str:
        """Return the digest of the ticket's own files as the checkout holds them, whatever ``HEAD`` holds.

        Args:
            files (List[str]): The ticket's changed files of code.
            root (Path): The checkout.

        Returns:
            str: The hexadecimal SHA-256 digest of each file's name, kind and content, a deleted file included.
        """
        digest = hashlib.sha256()
        for name in files:
            path = root / name
            if path.is_symlink():
                kind, content = "link", os.readlink(path).encode("utf-8")
            elif path.is_file():
                kind = "executable" if os.access(path, os.X_OK) else "file"
                content = path.read_bytes()
            else:
                kind, content = "gone", b""
            digest.update(f"{name}\0{kind}\0{hashlib.sha256(content).hexdigest()}\n".encode())
        self.logger.debug("Digested the ticket's %d own files.", len(files))
        return digest.hexdigest()

    ############################
    # Publicly Exposed Methods #
    ############################

    def code_files(self, ticket: str, changed: List[str]) -> List[str]:
        """Return the changed files the code checks judge: every one but the ticket's own documents.

        Args:
            ticket (str): The ticket ID.
            changed (List[str]): The files the ticket changed.

        Returns:
            List[str]: The files outside ``docs/tickets/<ID>/``.

        Notes:
            The documents of ``docs/tickets/<ID>/`` change between two verify rounds (the events, the evidence, the
            review note), so they never make the code checks run again; they are checked again on every run instead.
        """
        folder = f"docs/tickets/{ticket}/"
        kept = [name for name in changed if not name.startswith(folder)]
        self.logger.debug("%d of %d changed files are code of %s.", len(kept), len(changed), ticket)
        return kept

    def ticket_tree_id(self, changed: List[str], root: Optional[Path] = None) -> str:
        """Return the git tree of ``HEAD`` with the given changes of ``root``, as ``CleanTrees.changes_tree`` writes it.

        Args:
            changed (List[str]): The changed files.
            root (Optional[Path]): The checkout, ``ROOT`` by default.

        Returns:
            str: The tree's id, empty when git cannot write it.
        """
        return self.trees.changes_tree(changed, root if root is not None else self.repository.ROOT)

    def verify_key(
        self, ticket: str, base: str, changed: List[str], root: Optional[Path] = None, develop: str = ""
    ) -> Dict[str, str]:
        """Return what a verdict of the code checks depends on, and its digest under ``key``.

        Args:
            ticket (str): The ticket ID.
            base (str): The branch the ticket's branch left.
            changed (List[str]): The files the ticket changed.
            root (Optional[Path]): The checkout, ``ROOT`` by default.
            develop (str): The commit of ``origin/develop`` the changes are checked onto, empty when there is none.

        Returns:
            Dict[str, str]: Each part of the key, and the key itself under ``key``.
        """
        where = root if root is not None else self.repository.ROOT
        files = self.code_files(ticket, changed)
        _, merge_base = self.runner.run(["git", "merge-base", base, "HEAD"], where)
        open_files = self.repository.open_ticket_files(self.repository.main_checkout(where))
        others = {name: paths for name, paths in open_files.items() if name != ticket}
        parts = {
            "tree": self.ticket_tree_id(files, where),
            "own": self._own_digest(files, where),
            "base": merge_base.strip(),
            "develop": develop,
            "files": hashlib.sha256("\n".join(files).encode("utf-8")).hexdigest(),
            "script": self._code_digest(),
            "tools": ",".join(tool for tool in self.CHECK_TOOLS if self.runner.which(tool)),
            "others": hashlib.sha256(json.dumps(others, sort_keys=True).encode("utf-8")).hexdigest(),
        }
        parts["key"] = hashlib.sha256(json.dumps(parts, sort_keys=True).encode("utf-8")).hexdigest()
        self.logger.debug("The key of %s's code checks is %s.", ticket, parts["key"][:12])
        return parts
