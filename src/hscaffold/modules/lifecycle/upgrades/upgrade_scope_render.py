from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import yaml

# First-party imports
from hscaffold.adapters.ai.ai_tool import AiToolAdapter
from hscaffold.managed.overrides.override_folder import OverrideFolder
from hscaffold.managed.templates.template import TemplateRenderer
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
        - A template is found where the adapter keeps it: its own ``templates()`` when it has one, the
          ``templates.yaml`` of its folder, or a file of its folder named by the template id.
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
    # Internal Helpers Methods #
    ############################

    def _known(self, adapter: AiToolAdapter, folder: Path, spec_template: str, version: str) -> List[Template]:
        """List the templates of one adapter that can render a file.

        Args:
            adapter (AiToolAdapter): The adapter.
            folder (Path): Its templates folder.
            spec_template (str): The template id of the file to render.
            version (str): The template version the file names.

        Returns:
            List[Template]: The templates whose file exists, the adapter's own first.
        """
        found: List[Template] = []
        own = getattr(adapter, "templates", None)
        if callable(own):
            found.extend(own())
        catalogue = folder / "templates.yaml"
        if catalogue.is_file():
            data = yaml.safe_load(catalogue.read_text(encoding="utf-8"))
            entries = data["templates"] if isinstance(data, dict) else (data or [])
            found.extend(
                Template(id=str(entry["id"]), version=str(entry["version"]), path=folder / str(entry["file"]))
                for entry in entries
            )
        found.append(Template(id=spec_template, version=version, path=folder / spec_template))
        existing = [template for template in found if template.path.is_file()]
        self.logger.debug("Found %d templates for %s.", len(existing), spec_template)
        return existing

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
                known = self._known(adapter, folder, spec.template, spec.template_version)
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
