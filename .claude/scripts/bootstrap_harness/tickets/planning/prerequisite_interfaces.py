from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.tickets.planning.source_interfaces import SourceInterfaces
from bootstrap_harness.tickets.start.start_rule import StartRule
from bootstrap_harness.tickets.tree.finish.ticket_publisher import TicketPublisher
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes


class PrerequisiteInterfaces:
    """The section of the planner facts that gives what each prerequisite of a ticket delivered (LV-P0-03, LV-P0-06).

    Attributes:
        INTERFACE_LINES_MAX (int): How many lines of interface one prerequisite gives at most.
        TYPESCRIPT_SUFFIXES (Tuple[str, ...]): The suffixes of the TypeScript and Vue sources.
        TYPESCRIPT_TESTS (re.Pattern[str]): A TypeScript test file, left out.
        tickets (StartRule): The start rule, whose graph and ledger give the prerequisites and ``develop``.
        git (TicketGit): Runs git.
        sources (SourceInterfaces): Reads the interface of one source file.
        logger (Logger): Logger instance.

    Notes:
        - A prerequisite is read on ``develop``, or on ``feature/tickets`` for one committed there and not merged yet.
          Its interface is that of the source files its own commits (not the merges) added or changed, as they are on
          that branch today.
        - The section says when it is truncated, so that a cap is never silent.
    """

    INTERFACE_LINES_MAX: ClassVar[int] = 150
    TYPESCRIPT_SUFFIXES: ClassVar[Tuple[str, ...]] = (".ts", ".tsx", ".vue")
    TYPESCRIPT_TESTS: ClassVar[re.Pattern[str]] = re.compile(r"(^|/)e2e/|\.(spec|test)\.tsx?$")

    def __init__(
        self,
        tickets: StartRule,
        git: Optional[TicketGit] = None,
        sources: Optional[SourceInterfaces] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the section.

        Args:
            tickets (StartRule): The start rule of ``tickets.py``.
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            sources (Optional[SourceInterfaces]): Reads one source file's interface. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.tickets = tickets
        self.git = git if git else TicketGit()
        self.sources = sources if sources else SourceInterfaces()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _ticket_commits(self, main: Path, ref: str, prerequisite: str) -> List[Tuple[str, str]]:
        """Return the commits of a ticket on a branch, its own and not the merges.

        Args:
            main (Path): The main checkout.
            ref (str): The branch.
            prerequisite (str): The ticket ID.

        Returns:
            List[Tuple[str, str]]: Each commit and its subject, newest first.
        """
        self.logger.debug("Ticket commits: main %s, ref %s.", main, ref)
        listed = self.git.command(main, "log", "--no-merges", "--format=%H%x09%s", ref, check=False)[1].splitlines()
        found: List[Tuple[str, str]] = []
        for line in listed:
            sha, _, subject = line.partition("\t")
            match = TicketPublisher.TICKET_SUBJECT.match(subject)
            if match and match.group(1) == prerequisite:
                found.append((sha, subject))
        return found

    def _interface_of(self, main: Path, ref: str, paths: List[str]) -> List[str]:
        """Return the public interface of the source files among some paths, as they are on a branch.

        Args:
            main (Path): The main checkout.
            ref (str): The branch.
            paths (List[str]): The files.

        Returns:
            List[str]: The lines of their interfaces.
        """
        self.logger.debug("Interface of: main %s, ref %s.", main, ref)
        lines: List[str] = []
        for path in sorted(set(paths)):
            parts = Path(path).parts
            if "tests" in parts or "src" not in parts:
                continue
            is_python = path.endswith(".py") and parts[-1] != "conftest.py"
            is_typescript = path.endswith(self.TYPESCRIPT_SUFFIXES) and not self.TYPESCRIPT_TESTS.search(path)
            if not (is_python or is_typescript):
                continue
            code, text = self.git.command(main, "show", f"{ref}:{path}", check=False)
            if code != 0:
                continue
            if is_python:
                lines += self.sources.python_interface(path, text)
            else:
                lines += self.sources.typescript_interface(path, text)
        return lines

    def _changed_paths(self, main: Path, commits: List[Tuple[str, str]]) -> List[str]:
        """Return the files some commits changed.

        Args:
            main (Path): The main checkout.
            commits (List[Tuple[str, str]]): The commits and their subjects.

        Returns:
            List[str]: The files, commit by commit.
        """
        self.logger.debug("Changed paths: main %s, %d commits.", main, len(commits))
        paths: List[str] = []
        for sha, _ in commits:
            shown = self.git.command(main, "show", "--name-only", "--format=", sha, check=False)[1]
            paths += [name for name in shown.splitlines() if name]
        return paths

    ############################
    # Publicly Exposed Methods #
    ############################

    def interfaces_section(self, main: Path, ticket: str) -> List[str]:
        """Write the public interface of each prerequisite of the ticket graph.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket planned.

        Returns:
            List[str]: The lines of the section.
        """
        lines = ["## 🔌 Interfaces of the prerequisites", ""]
        deps = self.tickets.graph_file.deps_of(self.tickets.graph_file.graph(main), ticket)
        if not deps:
            return [*lines, "- None: the ticket graph names no prerequisite.", ""]
        shared_branch = TicketHomes.SHARED_BRANCH
        develop = self.tickets.ledger.develop_ref(main)
        shared = self.git.command(main, "rev-parse", "--verify", "--quiet", shared_branch, check=False)[0] == 0
        refs = [develop, shared_branch] if shared else [develop]
        lines += [
            f"What each prerequisite delivered, read on `{develop}`, or on `{shared_branch}` for a prerequisite "
            "committed there and not merged yet. Pin the tests and the code of this ticket on these names and "
            "signatures, and never redefine them. Validators and private helpers are left out.",
            "",
        ]
        for dep in deps:
            ref: str = develop
            commits: List[Tuple[str, str]] = []
            for candidate in refs:
                commits = self._ticket_commits(main, candidate, dep)
                if commits:
                    ref = candidate
                    break
            if not commits:
                where = " or ".join(f"`{candidate}`" for candidate in refs)
                lines += [f"### {dep}", "", f"- Not committed on {where} yet: its interface is not known.", ""]
                continue
            entries = self._interface_of(main, ref, self._changed_paths(main, commits))
            subjects = "; ".join(f"`{sha[:9]}` {subject}" for sha, subject in commits)
            lines += [f"### {dep}", "", f"Commits on `{ref}`: {subjects}.", ""]
            if not entries:
                lines += ["- No Python or TypeScript source module: nothing to pin.", ""]
                continue
            if len(entries) > self.INTERFACE_LINES_MAX:
                left = len(entries) - self.INTERFACE_LINES_MAX
                entries = [
                    *entries[: self.INTERFACE_LINES_MAX],
                    f"- … {left} more line(s) left out: read the files above.",
                ]
            lines += [*entries, ""]
        self.logger.debug("Read the interfaces of %d prerequisites of %s.", len(deps), ticket)
        return lines
