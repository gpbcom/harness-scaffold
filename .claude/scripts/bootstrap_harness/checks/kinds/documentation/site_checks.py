from __future__ import annotations

# Standard library imports
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.kinds.code_check import CodeCheck
from bootstrap_harness.checks.kinds.python_packages import PythonPackages
from bootstrap_harness.checks.ticket_checks import TicketChecks


class SiteChecks(CodeCheck):
    """The documentation site, built and its links checked as CI's ``docs-site.yml`` does, when a ticket changes it.

    Attributes:
        BUILD (str): The name of the check that builds the site with MkDocs in strict mode.
        LINKS (str): The name of the check of the internal links of the built site.
        WORKFLOW (str): The workflow these checks mirror.
        WATCHED (Tuple[str, ...]): The ``paths`` of the workflow's ``pull_request`` trigger, as it writes them: a
            path ending in ``/**`` is a folder, any other one a file. Keep it in step with the workflow.
        LINK_SCRIPT (str): The script of the workflow's ``Links`` step.
        FOLDER_VARIABLE (str): The variable that names the built site to ``LINK_SCRIPT``.
        COPYRIGHT_VARIABLE (str): The variable of the footer the workflow's ``Build`` step sets.
        COPYRIGHT (str): The footer of a site built for no version, as the workflow writes it for a pull request.
        SITE_FOLDER (str): The name of the built site's folder, in the temporary folder of the checks.
        packages (PythonPackages): Names the temporary folder of the checks, and removes it.
        logger (Logger): Logger instance.

    Notes:
        - **A change to a file the workflow watches runs its two commands** (TKT-6, L-225): ``uv run --locked mkdocs
          build --strict``, then ``uv run --no-project python packaging/site/link.py`` on the site it built. Left
          out, T9.73 put links to ``docs/specs/`` pages, which the site does not publish, in
          ``docs/technical/parity.md``: its checks and its review passed, and its pull request failed CI's
          "Documentation site" on two broken links.
        - A selected round judges the files changed or failed since the last full run, as the Python checks do.
        - **The site is built in a folder of its own, removed when the checks end**, whatever their outcome (TKT-27):
          ``site`` in the temporary folder of the checks (``PythonPackages.temp_folder``), never the tree's
          ``site/``.
        - The links are checked only on a site that built, as the workflow's steps run one after another.
        - A failure goes to the changed files its output names, else to the first changed file the workflow
          watches. A missing ``uv`` or ``mkdocs`` is the environment's fault, flagged for the person, as every
          missing tool is (``EnvironmentFailures``).
    """

    BUILD: ClassVar[str] = "site build"
    LINKS: ClassVar[str] = "site links"
    WORKFLOW: ClassVar[str] = ".github/workflows/docs-site.yml"
    WATCHED: ClassVar[Tuple[str, ...]] = (
        "docs/**",
        "mkdocs.yml",
        "assets/**",
        "packaging/site/**",
        ".github/workflows/docs-site.yml",
    )
    LINK_SCRIPT: ClassVar[str] = "packaging/site/link.py"
    FOLDER_VARIABLE: ClassVar[str] = "HSCAFFOLD_SITE_FOLDER"
    COPYRIGHT_VARIABLE: ClassVar[str] = "HSCAFFOLD_SITE_COPYRIGHT"
    COPYRIGHT: ClassVar[str] = "Harness-Scaffold development version"
    SITE_FOLDER: ClassVar[str] = "site"

    def __init__(self, packages: Optional[PythonPackages] = None, logger: Optional[Logger] = None) -> None:
        """Create the site checks.

        Args:
            packages (Optional[PythonPackages]): Names the temporary folder of the checks. Defaults to new ones.
            logger (Optional[Logger]): Logger instance.
        """
        self.packages = packages if packages else PythonPackages()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _run(self, checks: TicketChecks, site: Path, file: str) -> None:
        """Build the site in a folder, then check its links when it built.

        Args:
            checks (TicketChecks): The checks of the ticket.
            site (Path): The folder the site is built in.
            file (str): The file a failure goes to when its output names none of the ticket's.
        """
        built = checks.check(
            self.BUILD,
            ["uv", "run", "--locked", "mkdocs", "build", "--strict", "--site-dir", str(site)],
            file,
            env={self.COPYRIGHT_VARIABLE: self.COPYRIGHT},
        )
        if not built:
            self.logger.info("The site did not build: its links are not checked.")
            checks.skip(self.LINKS, "the site did not build")
            return
        checks.check(
            self.LINKS,
            ["uv", "run", "--no-project", "python", self.LINK_SCRIPT],
            file,
            env={self.FOLDER_VARIABLE: str(site)},
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def watched(self, files: List[str]) -> List[str]:
        """Return the files whose change runs the workflow.

        Args:
            files (List[str]): The changed files, present or deleted.

        Returns:
            List[str]: The files under a folder of ``WATCHED`` or equal to one of its files, in their order.
        """
        found = [
            name
            for name in files
            if any(
                name.startswith(entry.removesuffix("**")) if entry.endswith("/**") else name == entry
                for entry in self.WATCHED
            )
        ]
        self.logger.debug("The documentation site's workflow watches %d of %d changed files.", len(found), len(files))
        return found

    def apply(self, checks: TicketChecks, changed: List[str]) -> None:
        """Build the site and check its links, as ``docs-site.yml`` does, when the change reaches a file it watches.

        Args:
            checks (TicketChecks): The checks of the ticket.
            changed (List[str]): The files the ticket changed.
        """
        selection = checks.selection if checks.selection is not None and checks.selection.selected else None
        watched = self.watched(list(selection.files) if selection is not None else changed)
        if not watched:
            checks.skip(self.BUILD, "no file the documentation site is built from changed")
            return
        site = self.packages.temp_folder(checks.root) / self.SITE_FOLDER
        shutil.rmtree(site, ignore_errors=True)
        try:
            self._run(checks, site, watched[0])
        finally:
            shutil.rmtree(site, ignore_errors=True)
            self.packages.trees.remove_run_pytest_temp(checks.root)
        self.logger.debug("Checked the documentation site for %s.", checks.ticket)
