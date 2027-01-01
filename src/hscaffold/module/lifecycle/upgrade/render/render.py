from __future__ import annotations

# Standard library imports
import inspect
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import yaml

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.render.render import AdapterFileRender
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.override.report import OverrideReport
from hscaffold.model.module.setup.generation.raw.file.file import RawFile
from hscaffold.module.board.issue.form.form import IssueFormRender
from hscaffold.module.rule.render.command.command import CommandRender
from hscaffold.module.rule.render.render import RuleRender
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.generation.pipeline.render import PipelineRender


class ScopeRender:
    """Render the managed files of one scope with ``harness.yaml``, overrides merged.

    Attributes:
        scope_root (Path): The root folder of the scope.
        scope (AiToolScope): The scope.
        lookup (AdapterLookup): The adapters of the configuration.
        rules (RuleRender): The renderer of the rules into each tool's instruction file.
        packs (PackSet): The language packs of the configuration.
        files (AdapterFileRender): The renderer of the text of each adapter file.
        commands (CommandRender): The renderer of the block naming the project's commands.
        logger (Logger): Logger instance.

    Notes:
        - Nothing is written.
        - The files of an adapter include those the pinned skill, hook and MCP-server packs of the scope add, so
          they are written through ``Generation``, which scans them first.
        - Agents come from the resolved neutral pack, and the neutral overrides apply before the tool's shaping.
        - The commands block, then the rules, are placed in the instruction files before the overrides merge, as
          ``init`` does, so an override still applies.
        - A template whose file is absent is not given to the renderer, which then refuses its id.
        - A template is found where the adapter keeps it: its own ``templates()`` when it has one, the
          catalogue of its section of ``app.yaml``, a ``templates.yaml`` of its folder, or a file of its folder
          named by the template id.
        - A pipeline is rendered with the files of the project scope only when the manifest already lists one: an
          entry of kind ``ci`` whose tool is a Git host. Without it, an upgrade of a project generated before the
          pipeline existed adds none (D47), and with it, the upgrade refreshes the pipeline instead of removing it.
        - The issue forms of the host are rendered under the same gate, so they follow the pipeline.
        - The manifest is read with ``ManifestFile``, whose errors go through.
        - **No content of a file is logged.**
    """

    def __init__(
        self,
        scope_root: Path,
        scope: AiToolScope,
        lookup: Optional[AdapterLookup] = None,
        rules: Optional[RuleRender] = None,
        packs: Optional[PackSet] = None,
        files: Optional[AdapterFileRender] = None,
        commands: Optional[CommandRender] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the renderer.

        Args:
            scope_root (Path): The root folder of the scope.
            scope (AiToolScope): The scope.
            lookup (Optional[AdapterLookup]): The adapters, a new lookup when ``None``.
            rules (Optional[RuleRender]): The rule renderer, a new one when ``None``.
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            files (Optional[AdapterFileRender]): The adapter file renderer, one of ``scope_root`` when ``None``.
            commands (Optional[CommandRender]): The commands block renderer, one of ``packs`` when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.scope_root = scope_root
        self.scope = scope
        self.lookup = lookup if lookup else AdapterLookup()
        self.rules = rules if rules else RuleRender()
        self.packs = packs if packs else PackSet()
        self.files = files if files else AdapterFileRender(scope_root)
        self.commands = commands if commands else CommandRender(self.packs)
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
        app = AppConfigFile()
        owner = app.owner_of(Path(inspect.getfile(type(adapter))))
        data = app.find(*owner, "templates") if owner else None
        catalogue = folder / "templates.yaml"
        if data is None and catalogue.is_file():
            data = yaml.safe_load(catalogue.read_text(encoding="utf-8"))
        entries = data.get("templates") if isinstance(data, dict) else data
        if isinstance(entries, list):
            found.extend(
                Template(id=str(entry["id"]), version=str(entry["version"]), path=folder / str(entry["file"]))
                for entry in entries
                if isinstance(entry, dict)
            )
        found.append(Template(id=spec_template, version=version, path=folder / spec_template))
        existing = [template for template in found if template.path.is_file()]
        self.logger.debug("Found %d templates for %s.", len(existing), spec_template)
        return existing

    def _has_pipeline(self) -> bool:
        """Tell whether the manifest of the scope lists a generated pipeline.

        Returns:
            bool: ``True`` for the project scope when an entry has a Git host as tool and the kind ``ci``.
        """
        if self.scope != AiToolScope.PROJECT:
            return False
        manifest = ManifestFile().read(self.scope_root)
        if manifest is None:
            self.logger.debug("The scope has no manifest, so no pipeline is refreshed.")
            return False
        hosts = {host.value for host in GitHost}
        listed = any(entry.tool in hosts and entry.kind == ManagedFileKind.CI for entry in manifest.files)
        self.logger.debug("The manifest lists a pipeline: %s.", listed)
        return listed

    def _pipeline(
        self, config: HarnessConfig, texts: Dict[str, str], origins: Dict[str, Tuple[str, str, ManagedFileKind]]
    ) -> None:
        """Add the pipeline and the issue forms to the texts and origins when the manifest lists a pipeline.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            texts (Dict[str, str]): The text of each path, completed.
            origins (Dict[str, Tuple[str, str, ManagedFileKind]]): The origin of each path, completed.

        Notes:
            - The issue forms follow the pipeline: they are listed under the same gate, so an upgrade refreshes them
              and never reports them as removed.
        """
        if not self._has_pipeline():
            return
        pipeline = PipelineRender(self.lookup, self.packs).render(config)
        self.logger.debug("Refreshed %d pipeline files.", len(pipeline))
        forms = IssueFormRender(self.lookup).render(config)
        self.logger.debug("Refreshed %d issue forms.", len(forms))
        for file in [*pipeline, *forms]:
            texts[file.path] = file.text
            origins[file.path] = (file.tool, file.template, file.kind)

    def _raw(
        self, config: HarnessConfig, chosen: Optional[AiToolScope]
    ) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]:
        """Render every managed file of the scope, before any override is merged.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            chosen (Optional[AiToolScope]): The scope the person chose, if any.

        Returns:
            Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]: The text of each path, and the tool,
                template id and kind it comes from.
        """
        texts: Dict[str, str] = {}
        origins: Dict[str, Tuple[str, str, ManagedFileKind]] = {}
        adapters = self.lookup.ai_tools(config, self.scope, chosen)
        for adapter in adapters:
            folder = self.lookup.templates_folder(adapter)
            for spec in self.files.files(adapter, config, self.scope):
                known = self._known(adapter, folder, spec.template, spec.template_version)
                texts[spec.path] = self.files.render(adapter, spec, known, config)
                origins[spec.path] = (adapter.ID, spec.template, ManagedFileKind(spec.kind.value))
                self.logger.debug("Rendered %s for %s.", spec.path, adapter.ID)
        offered = [
            layout for tool in self.lookup.ai_tools(config, self.scope, self.scope) if (layout := tool.rule_layout())
        ]
        for adapter in adapters:
            for rendering in self.commands.renderings(config, adapter, self.scope, texts):
                texts[rendering.path] = rendering.text
                self.logger.debug("Placed the commands in %s for %s.", rendering.path, adapter.ID)
        for adapter in adapters:
            for rendering in self.rules.renderings(config, adapter.ID, self.scope, self.scope_root, texts, offered):
                texts[rendering.path] = rendering.text
                origins.setdefault(rendering.path, (adapter.ID, RuleRender.TEMPLATE_ID, ManagedFileKind.RULE))
                self.logger.debug("Placed the rules in %s for %s.", rendering.path, adapter.ID)
        self._pipeline(config, texts, origins)
        return texts, origins

    ############################
    # Publicly Exposed Methods #
    ############################

    def render_raw(self, config: HarnessConfig, chosen: Optional[AiToolScope] = None) -> List[RawFile]:
        """Render every managed file of the scope, before any override is merged.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            chosen (Optional[AiToolScope]): The scope the person chose, if any.

        Returns:
            List[RawFile]: Each managed file with its rendered text and its origin, sorted by path.

        Notes:
            - Nothing is written.
        """
        texts, origins = self._raw(config, chosen)
        rendered: List[RawFile] = []
        for path in sorted(texts):
            tool, template_id, kind = origins[path]
            rendered.append(RawFile(path=path, text=texts[path], tool=tool, template=template_id, kind=kind))
        self.logger.debug("Rendered %d raw files for scope %s.", len(rendered), self.scope.value)
        return rendered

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
        texts, origins = self._raw(config, chosen)
        report = self.packs.overrides(config, self.scope_root).merge_all(texts)
        merged = {entry.key: entry.value for entry in report.merged}
        files: List[Tuple[ManagedFile, bytes]] = []
        for path in sorted(origins):
            tool, template_id, kind = origins[path]
            managed = ManagedFile(
                path=path,
                tool=tool,
                kind=kind,
                template=template_id,
                override=self.packs.project_override(report, path),
                layers=report.layers_for(path),
            )
            files.append((managed, merged[path].encode("utf-8")))
        self.logger.info("Rendered %d files for scope %s.", len(files), self.scope.value)
        return files, report
