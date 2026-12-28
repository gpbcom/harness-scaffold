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
        PATH (re.Pattern[str]): One path of the repository, a file or a folder, as an item of a list of areas.
        ROOT_FILE (re.Pattern[str]): One file name at the repository root, with its extension (``mkdocs.yml``).
        paths (RoadmapPaths): Where the roadmap and the repository are.
        default_names (Optional[Dict[str, str]]): The bare names the roadmap's own graph gives, read once.
        logger (Logger): Logger instance.

    Notes:
        - An area is a folder of the layout (``backend/services/<service>`` or ``backend/<service>``,
          ``frontend/<app>``, ``backend/shared/<lib>``, ``infra/<x>``, ``.claude``...), or the bare name of a known
          service or front end. In Harness-Scaffold, an area is a folder of ``src/hscaffold/``: one adapter
          (``extension/adapter/<kind>/<name>``), one pack (``extension/pack/<name>``), one folder of a layer
          (``core/<name>``, ``engine/<name>``, ``extension/<name>``, ``module/<name>``), or another folder of the
          package, and ``packaging`` and ``assets`` beside them. Its ``tests/`` mirror ``src/hscaffold/``: one adapter's
          tests (``tests/extension/adapter/<kind>/<name>``) are an area of their own, so two adapters run at once.
          Both layouts of SimpleERP's services hold while they move (D576, ``BackendLayout``).
        - **A text that names no area locks every area**: ``*``.
    """

    AREA: ClassVar[re.Pattern[str]] = re.compile(
        r"(?<![\w/.-])("
        r"backend/models|backend/shared/[\w-]+|backend/shared|" + BackendLayout.SERVICE_AREA + "|"
        r"frontend/portals/[\w-]+|frontend/packages/[\w-]+|frontend/packages|frontend/(?!portals\b|packages\b)[\w-]+"
        r"|plugins/[\w-]+|plugins|sdk|infra/[\w-]+|packs/[\w-]+"
        r"|(?:tests|src/hscaffold)/extension/adapter/[\w-]+/[\w-]+"
        r"|(?:tests|src/hscaffold)/extension/(?:adapter|pack)/[\w-]+"
        r"|(?:tests|src/hscaffold)/(?:core|extension|engine|module)/[\w-]+"
        r"|tests/[\w-]+|src/hscaffold/[\w-]+|src/hscaffold|\.claude|\.github|docs|packaging|assets"
        r")(?![\w-])"
    )
    PATH: ClassVar[re.Pattern[str]] = re.compile(r"\.?[\w-][\w.-]*(?:/[\w.-]+)*")
    ROOT_FILE: ClassVar[re.Pattern[str]] = re.compile(r"\.?[\w-]+(?:\.[\w-]+)*\.[A-Za-z]\w*")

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
    # Internal Helpers Methods #
    ############################

    def _is_root_file(self, item: str) -> bool:
        """Tell whether an item of a list of areas is one file at the repository root.

        Args:
            item (str): The item as the text writes it, its trailing ``/`` kept.

        Returns:
            bool: ``True`` for a name without ``/`` that has an extension (``README.md``) or is a file on disk
            (``.gitignore``); ``False`` for a word or a folder (``qa``, ``qa/``).
        """
        return "/" not in item and (self.ROOT_FILE.fullmatch(item) is not None or (self.paths.root / item).is_file())

    def _is_precise(self, item: str) -> bool:
        """Tell whether an item of a list of areas is a path the start rule may lock as written.

        Args:
            item (str): The item as the text writes it, its trailing ``/`` kept.

        Returns:
            bool: ``True`` for a path of the layout's folders, or one file at the repository root.
        """
        return self.PATH.fullmatch(item.rstrip("/")) is not None and (
            self._is_root_file(item) or self.areas(item.rstrip("/"), {}) != {"*"}
        )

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

    def precise_areas(self, text: str, known: Optional[Dict[str, str]] = None) -> Set[str]:
        """Return the paths a ticket changes as the text writes them, or its areas when the text is not a list of paths.

        Args:
            text (str): The areas as the graph writes them: paths separated by commas, or words.
            known (Optional[Dict[str, str]]): The bare names to look for in words. Defaults to the roadmap's own.

        Returns:
            Set[str]: Each path, a file or a folder, without its trailing ``/``; else what ``areas`` gives.

        Notes:
            - **The start rule locks what a ticket names, no wider** (D48): two tickets that change
              ``.claude/scripts/bootstrap_harness/throttle/`` and ``.claude/scripts/bootstrap_harness/github/board/``
              share no area, where ``areas`` gives both ``.claude``. A folder still overlaps the paths below it.
            - **A file at the repository root locks that file only**: ``README.md, assets/`` gives ``README.md`` and
              ``assets``, and ``mkdocs.yml, docs/index.md`` shares no area with ``docs/manual/``.
            - A text holding a word, or a path outside the layout (one ``areas`` locks every area for), such as a
              root folder ``qa/``, is read by ``areas``, so prose and old areas keep their meaning.
        """
        items = [item.strip().strip("`").strip().removeprefix("./") for item in text.split(",")]
        named = [item for item in items if item]
        paths = [item.rstrip("/") for item in named]
        precise = bool(named) and all(self._is_precise(item) for item in named)
        self.logger.debug("Areas of %r read %s.", text, "as its paths" if precise else "as layout folders")
        return set(paths) if precise else self.areas(text, known)
