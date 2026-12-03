from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand


class RoadmapPaths:
    """Where the roadmap, its ticket graph, its outputs and the tickets' folders are, in one repository.

    Attributes:
        ROADMAP_PATH (str): The folder of the phase pages, relative to the repository root.
        REPOSITORY_ENV (str): The environment variable that names another repository to read.
        harness (Path): The root of the repository that holds the harness.
        root (Path): The root of the repository whose roadmap is read.
        roadmap (Path): The folder of the phase pages.
        graph (Path): The ticket graph, ``gantt/ticket-graph.json``.
        html (Path): The interactive Gantt page that ``build`` writes.
        page (Path): The ``parallel-plan.md`` page that ``build`` writes between its markers.
        template (Path): The HTML template of the interactive Gantt page.
        tickets (Path): The folder of the tickets' documents, ``docs/tickets``.
        logger (Logger): Logger instance.

    Notes:
        - ``HS_REPOSITORY`` names another repository to read the roadmap and the tickets from: the tests use it.
        - **The template is always the harness's own**, whatever repository is read.
    """

    ROADMAP_PATH: ClassVar[str] = "docs/specs/00-vision/roadmap/phases"
    REPOSITORY_ENV: ClassVar[str] = "HS_REPOSITORY"

    def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the paths of one repository.

        Args:
            root (Optional[Path]): The repository to read. Defaults to ``HS_REPOSITORY``, then to the harness's own.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.harness = HarnessCommand.REPOSITORY
        self.root = Path(root or os.environ.get(self.REPOSITORY_ENV) or self.harness).resolve()
        self.roadmap = self.root / self.ROADMAP_PATH
        self.graph = self.roadmap / "gantt" / "ticket-graph.json"
        self.html = self.roadmap / "gantt" / "parallel-plan.html"
        self.page = self.roadmap / "parallel-plan.md"
        self.template = self.harness / ".claude" / "scripts" / "reports" / "roadmap_gantt.html"
        self.tickets = self.root / "docs" / "tickets"
        self.logger.debug("Reading the roadmap of %s.", self.root)
