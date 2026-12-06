from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional, Set

# First-party imports
from bootstrap_harness.layout.backend_layout import BackendLayout
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.gantt.roadmap.roadmap_paths import RoadmapPaths


class AreaResolver:
    """The areas a ticket changes, as folders of the repository's layout.

    Attributes:
        AREA (re.Pattern[str]): A folder of the layout, in a text.
        paths (RoadmapPaths): Where the roadmap and the repository are.
        default_names (Optional[Dict[str, str]]): The bare names the roadmap's own graph gives, read once.
        logger (Logger): Logger instance.

    Notes:
        - An area is a folder of the layout (``backend/services/<service>`` or ``backend/<service>``,
          ``frontend/<app>``, ``backend/shared/<lib>``, ``infra/<x>``, ``.claude``...), or the bare name of a known
          service or front end. In Harness-Scaffold, an area is a folder of ``src/hscaffold/``: one adapter
          (``adapters/<kind>/<name>``), one pack or module (``packs/<name>``, ``modules/<name>``), or another folder
          of the package, and ``packaging`` and ``assets`` beside them. Its ``tests/`` mirror ``src/hscaffold/``: one
          adapter's tests (``tests/adapters/<kind>/<name>``) are an area of their own, so two adapters run at once.
          Both layouts of SimpleERP's services hold while they move (D576, ``BackendLayout``).
        - **A text that names no area locks every area**: ``*``.
    """

    AREA: ClassVar[re.Pattern[str]] = re.compile(
        r"(?<![\w/.-])("
        r"backend/models|backend/shared/[\w-]+|backend/shared|" + BackendLayout.SERVICE_AREA + "|"
        r"frontend/portals/[\w-]+|frontend/packages/[\w-]+|frontend/packages|frontend/(?!portals\b|packages\b)[\w-]+"
        r"|plugins/[\w-]+|plugins|sdk|infra/[\w-]+|packs/[\w-]+"
        r"|tests/adapters/[\w-]+/[\w-]+|tests/(?:adapters|packs|modules)/[\w-]+|tests/[\w-]+|\.claude|\.github|docs"
        r"|src/hscaffold/adapters/[\w-]+/[\w-]+|src/hscaffold/(?:adapters|packs|modules)/[\w-]+"
        r"|src/hscaffold/[\w-]+|src/hscaffold|packaging|assets"
        r")(?![\w-])"
    )

    def __init__(self, paths: Optional[RoadmapPaths] = None, logger: Optional[Logger] = None) -> None:
        """Create the resolver.

        Args:
            paths (Optional[RoadmapPaths]): Where the roadmap is. Defaults to the environment's repository.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.paths = paths if paths else RoadmapPaths()
        self.default_names: Optional[Dict[str, str]] = None

    ############################
    # Publicly Exposed Methods #
    ############################

    def known_folders(self, tickets: Optional[Dict[str, JsonTypes.Object]] = None) -> Dict[str, str]:
        """Return the bare names that stand for a service or a front end, each with its folder.

        Args:
            tickets (Optional[Dict[str, JsonTypes.Object]]): The graph's tickets. Without them, the graph of the
                roadmap is read, when it exists.

        Returns:
            Dict[str, str]: The folder of each name.

        Notes:
            The names come from the folders the ticket graph's areas name and from the folders on disk:
            ``customers`` for ``backend/services/customers`` or ``backend/customers``, ``backoffice`` for
            ``frontend/backoffice``, ``supplier portal`` for ``frontend/portals/supplier``.
        """
        if tickets is None:
            graph = self.paths.graph
            tickets = json.loads(graph.read_text(encoding="utf-8"))["tickets"] if graph.is_file() else {}
        folders = {area for info in tickets.values() for area in self.AREA.findall(str(info.get("area", "")))}
        layout = BackendLayout(self.paths.root)
        folders |= set(layout.service_folders())
        for parent in ("frontend", "frontend/portals"):
            if (self.paths.root / parent).is_dir():
                folders |= {f"{parent}/{p.name}" for p in (self.paths.root / parent).iterdir() if p.is_dir()}
        found: Dict[str, str] = {}
        for folder in sorted(folders):
            parts = folder.split("/")
            if layout.is_service_folder(folder):
                names = [parts[-1]]
            elif len(parts) == 3 and parts[:2] == ["frontend", "portals"]:
                names = [f"{parts[2]} portal"]
            elif len(parts) == 2 and parts[0] == "frontend" and parts[1] not in ("portals", "packages"):
                names = [parts[1]]
            else:
                continue
            for name in names:
                found[name] = folder
                found[name.replace("-", " ")] = folder
        self.logger.debug("Known %d bare names of services and front ends.", len(found))
        return found

    def areas(self, text: str, known: Optional[Dict[str, str]] = None) -> Set[str]:
        """Return the areas a ticket changes, as folders of the layout; ``*`` when it may change any of them.

        Args:
            text (str): The areas as the graph or the roadmap write them.
            known (Optional[Dict[str, str]]): The bare names to look for. Defaults to the roadmap's own.

        Returns:
            Set[str]: The folders, or ``{"*"}``.
        """
        self.logger.debug(
            "Returning the areas a ticket changes, as folders of the layout; ``*`` when it may change any of them."
        )
        found = {area.rstrip("/") for area in self.AREA.findall(text)}
        if known is not None:
            names = known
        else:
            if self.default_names is None:
                self.default_names = self.known_folders()
            names = self.default_names
        for name, folder in names.items():
            if re.search(rf"(?<![/\w-]){re.escape(name)}(?![\w-])", text, re.IGNORECASE):
                found.add(folder)
        if not found or "any " in text or "every service" in text:
            return {"*"}
        return found
