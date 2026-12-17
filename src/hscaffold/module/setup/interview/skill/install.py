from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolId, AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender


class InterviewSkillInstall:
    """Render and write the missing ``interview`` skill of each AI coding tool of ``harness.yaml``.

    Attributes:
        SKILL_NAME (str): The name of the skill, the end of its template id.
        roots (ScopeRoots): The root folder of each scope.
        engine_version (str): The version of the engine written in the manifests.
        lookup (AdapterLookup): The adapters of the configuration.
        logger (Logger): Logger instance.

    Notes:
        - Only the skill files that do not exist yet are written, so that the manifest lists them.
        - **An installed skill, current or not, is never rewritten**: ``hscaffold upgrade`` updates it.
        - **No content of a file is logged**, only paths and counts.
    """

    SKILL_NAME: ClassVar[str] = "interview"

    def __init__(
        self,
        roots: ScopeRoots,
        engine_version: str,
        lookup: Optional[AdapterLookup] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the installer.

        Args:
            roots (ScopeRoots): The root folder of each scope.
            engine_version (str): The version of the engine, written in the manifests.
            lookup (Optional[AdapterLookup]): The adapters, a new lookup when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.roots = roots
        self.engine_version = engine_version
        self.lookup = lookup if lookup else AdapterLookup()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def skill_files(
        self, config: HarnessConfig, scope: AiToolScope, tool: Optional[AiToolId] = None
    ) -> List[Tuple[ManagedFile, bytes]]:
        """Render the interview skill files of one scope.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            scope (AiToolScope): The scope to render.
            tool (Optional[AiToolId]): The only tool to keep, every tool when ``None``.

        Returns:
            List[Tuple[ManagedFile, bytes]]: The interview skill files with their content, sorted by path.

        Raises:
            SEException: Whatever ``ScopeRender`` raises.

        Notes:
            - Nothing is written.
        """
        rendered, _ = ScopeRender(self.roots.of(scope), scope, self.lookup).render(config)
        kept = [
            (managed, data)
            for managed, data in rendered
            if managed.kind == ManagedFileKind.SKILL
            and managed.template.endswith(self.SKILL_NAME)
            and (tool is None or managed.tool == tool.value)
        ]
        self.logger.debug("Kept %d interview skill files of %d for scope %s.", len(kept), len(rendered), scope.value)
        return sorted(kept, key=lambda item: item[0].path)

    def install(self, config: HarnessConfig, tool: Optional[AiToolId] = None) -> List[str]:
        """Write the interview skill files that are missing, in every scope of the tools.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            tool (Optional[AiToolId]): The only tool to install for, every tool when ``None``.

        Returns:
            List[str]: The relative paths written, sorted.

        Raises:
            SEException: Whatever ``ScopeRender`` and ``Generation`` raise.

        Notes:
            - A skill whose file exists is left as it is, even edited by hand or out of date.
        """
        written: List[str] = []
        for scope in self.lookup.scopes(config, None):
            root = self.roots.of(scope)
            missing = [
                (managed, data)
                for managed, data in self.skill_files(config, scope, tool)
                if not (root / managed.path).exists()
            ]
            self.logger.debug("%d interview skill files are missing in scope %s.", len(missing), scope.value)
            if not missing:
                continue
            Generation(root, scope, self.engine_version).generate(missing)
            written.extend(managed.path for managed, _ in missing)
            self.logger.info("Wrote %d interview skill files in scope %s.", len(missing), scope.value)
        return sorted(written)
