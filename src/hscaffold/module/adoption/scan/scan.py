from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from time import monotonic
from typing import Callable, List, Optional, Set

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap
from hscaffold.model.module.adoption.scan.result.result import ScanResult
from hscaffold.module.adoption.scan.host.host import HostFinder
from hscaffold.module.adoption.scan.language.language import LanguageFinder
from hscaffold.module.adoption.scan.place.place import PlaceFinder
from hscaffold.module.adoption.scan.tool.tool import ToolFinder
from hscaffold.module.adoption.scan.tree.tree import ProjectTree


class ProjectScan:
    """Run every finder on one folder and give one result.

    Attributes:
        root (Path): The folder to scan.
        registry (Registry): The registry the packs and adapters come from.
        clock (Callable[[], float]): Reads the time in seconds.
        logger (Logger): The logger of the scan.

    Notes:
        - **The scan writes nothing, not even a cache, and reaches no network.**
        - A pack, an adapter, a file or Git that fails is a gap of the result, never an exception.
    """

    def __init__(
        self,
        root: Path,
        registry: Optional[Registry] = None,
        clock: Optional[Callable[[], float]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the scan.

        Args:
            root (Path): The folder to scan.
            registry (Optional[Registry]): The registry of the packs and adapters, the language packs and Git host
                adapters when ``None``.
            clock (Optional[Callable[[], float]]): Reads the time in seconds, ``time.monotonic`` when ``None``.
            logger (Optional[Logger]): The logger of the scan.
        """
        self.root = root
        self.registry = registry if registry else Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT])
        self.clock = clock if clock else monotonic
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _once(self, gaps: List[ScanGap]) -> List[ScanGap]:
        """Keep each gap once, in the order they come.

        Args:
            gaps (List[ScanGap]): The gaps of every finder.

        Returns:
            List[ScanGap]: The gaps without duplicates.
        """
        seen: Set[str] = set()
        kept: List[ScanGap] = []
        for gap in gaps:
            key = gap.model_dump_json()
            if key not in seen:
                seen.add(key)
                kept.append(gap)
        self.logger.debug("Kept %d gaps of %d.", len(kept), len(gaps))
        return kept

    ############################
    # Publicly Exposed Methods #
    ############################

    async def scan(self) -> ScanResult:
        """Scan the folder.

        Returns:
            ScanResult: What was found, with the gaps of every part that could not be read.
        """
        started = self.clock()
        tree = ProjectTree(self.root)
        tree.files()
        languages_finder = LanguageFinder(self.registry, tree)
        tools_finder = ToolFinder(self.registry, tree)
        hosts_finder = HostFinder(self.registry, tree)
        places = PlaceFinder(tree)
        languages = languages_finder.find()
        tools = tools_finder.find()
        ci_files = hosts_finder.ci_files()
        host = await hosts_finder.host()
        hooks = places.hooks()
        code_owners = places.code_owners()
        specifications = places.specifications()
        front_ends = places.front_ends(languages)
        gaps = self._once([*tree.gaps, *languages_finder.gaps, *tools_finder.gaps, *hosts_finder.gaps])
        duration_s = max(self.clock() - started, 0.0)
        self.logger.info(
            "Scanned %s in %.2f s: %d languages, %d AI tools, %d CI files, %d gaps.",
            self.root,
            duration_s,
            len(languages),
            len(tools),
            len(ci_files),
            len(gaps),
        )
        return ScanResult(
            root=self.root,
            duration_s=duration_s,
            languages=languages,
            host=host,
            ci_files=ci_files,
            hooks=hooks,
            code_owners=code_owners,
            ai_tools=tools,
            specifications=specifications,
            front_ends=front_ends,
            gaps=gaps,
        )
