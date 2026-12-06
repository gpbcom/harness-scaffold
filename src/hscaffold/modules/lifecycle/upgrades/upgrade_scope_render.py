from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# First-party imports
from hscaffold.managed.overrides.override_folder import OverrideFolder
from hscaffold.managed.templates.template_renderer import TemplateRenderer
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.managed.enums import ManagedFileKind
from hscaffold.models.managed.managed_files.managed_file import ManagedFile
from hscaffold.models.managed.overrides.override_report import OverrideReport
from hscaffold.models.managed.templates.template import Template
from hscaffold.modules.lifecycle.toolsets.toolset import Toolset


class ScopeRender:
    """Render the managed files of one scope with ``harness.yaml``, overrides merged.

    Attributes:
        scope_root (Path): The root folder of the scope.
        scope (AiToolScope): The scope.
        toolset (Toolset): The adapters of the configuration.
        logger (Logger): Logger instance.

    Notes:
        - Nothing is written.
        - A template whose file is absent is not given to the renderer, which then refuses its id.
        - **No content of a file is logged.**
    """

    def __init__(
        self,
        scope_root: Path,
        scope: AiToolScope,
        toolset: Optional[Toolset] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the renderer.

        Args:
            scope_root (Path): The root folder of the scope.
            scope (AiToolScope): The scope.
            toolset (Optional[Toolset]): The adapters, a new toolset when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.scope_root = scope_root
        self.scope = scope
        self.toolset = toolset if toolset else Toolset()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def render(
        self, config: HarnessConfig, chosen: Optional[AiToolScope] = None
    ) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]:
        """Render every managed file of the scope and merge the overrides.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            chosen (Optional[AiToolScope]): The scope the person chose, if any.

        Returns:
            Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]: Each managed file with its final content, sorted
                by path, and the report of the merge.
        """
        texts: Dict[str, str] = {}
        origins: Dict[str, Tuple[str, str, ManagedFileKind]] = {}
        for adapter in self.toolset.adapters(config, self.scope, chosen):
            folder = self.toolset.templates_folder(adapter)
            for spec in adapter.files(config, self.scope):
                template = Template(id=spec.template, version=spec.template_version, path=folder / spec.template)
                known = [template] if template.path.is_file() else []
                texts[spec.path] = TemplateRenderer(known).render(spec.template, config).text
                origins[spec.path] = (adapter.ID, spec.template, ManagedFileKind(spec.kind.value))
                self.logger.debug("Rendered %s for %s.", spec.path, adapter.ID)
        report = OverrideFolder(self.scope_root).merge_all(texts)
        files: List[Tuple[ManagedFile, bytes]] = []
        for path in sorted(origins):
            tool, template_id, kind = origins[path]
            override = f"{OverrideFolder.DEFAULT_FOLDER}/{path}" if path in report.applied else None
            managed = ManagedFile(path=path, tool=tool, kind=kind, template=template_id, override=override)
            files.append((managed, report.merged[path].encode("utf-8")))
        self.logger.info("Rendered %d files for scope %s.", len(files), self.scope.value)
        return files, report
