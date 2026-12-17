from __future__ import annotations

# Standard library imports
import inspect
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# Third-party imports
import yaml

# First-party imports
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.extension.pack.skeleton.file.file import SkeletonFile
from hscaffold.module.rule.render.render import RuleRender
from hscaffold.module.setup.generation.pack.set import PackSet


class StepRender:
    """Render the files of one generation step with ``harness.yaml``, overrides merged.

    Attributes:
        PACK_TEMPLATE_VERSION (str): The version given to the templates of a pack.
        TEMPLATES_FOLDER (str): The folder of a pack's templates, beside its module.
        lookup (AdapterLookup): The adapters of the configuration.
        rules (RuleRender): The renderer of the rules into each tool's instruction file.
        packs (PackSet): The language packs of the configuration.
        logger (Logger): Logger instance.

    Notes:
        - Nothing is written.
        - The rules are placed in the instruction files before the overrides merge.
        - A template whose file is absent is not given to the renderer, which then refuses its id.
        - **No content of a file is logged.**
    """

    PACK_TEMPLATE_VERSION: ClassVar[str] = "1"
    TEMPLATES_FOLDER: ClassVar[str] = "templates"

    def __init__(
        self,
        lookup: Optional[AdapterLookup] = None,
        rules: Optional[RuleRender] = None,
        packs: Optional[PackSet] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the renderer.

        Args:
            lookup (Optional[AdapterLookup]): The adapters, a new lookup when ``None``.
            rules (Optional[RuleRender]): The rule renderer, a new one when ``None``.
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.lookup = lookup if lookup else AdapterLookup()
        self.rules = rules if rules else RuleRender()
        self.packs = packs if packs else PackSet()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _adapter_known(self, adapter: AiToolAdapter, folder: Path, template_id: str, version: str) -> List[Template]:
        """List the templates of one adapter that can render a file.

        Args:
            adapter (AiToolAdapter): The adapter.
            folder (Path): Its templates folder.
            template_id (str): The template id of the file to render.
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
        found.append(Template(id=template_id, version=version, path=folder / template_id))
        existing = [template for template in found if template.path.is_file()]
        self.logger.debug("Found %d templates for %s.", len(existing), template_id)
        return existing

    def _skeleton_files(self, config: HarnessConfig, pack: LanguagePack, folders: Sequence[str]) -> List[SkeletonFile]:
        """List the skeleton files of the toolchain the configuration selects for a pack.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            pack (LanguagePack): The pack.
            folders (Sequence[str]): The folders the pack's skeleton is generated in.

        Returns:
            List[SkeletonFile]: The files of the selected toolchain, the pack's default one when none is selected.
        """
        pack_id = pack.describe().id
        selected = [
            language.toolchain for language in config.languages if language.id == pack_id and language.toolchain
        ]
        by_toolchain = getattr(pack, "toolchain_skeleton", None)
        if selected and callable(by_toolchain):
            self.logger.debug("Using the toolchain %s of %s.", selected[0], pack_id)
            files: List[SkeletonFile] = by_toolchain(config, folders, selected[0])
            return files
        return pack.skeleton(config, folders)

    def _merge(
        self,
        config: HarnessConfig,
        texts: Dict[str, str],
        origins: Dict[str, Tuple[str, str, ManagedFileKind]],
        scope_root: Path,
    ) -> List[Tuple[ManagedFile, bytes]]:
        """Merge the overrides into rendered texts and build the managed files.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``, whose packs give the comment styles.
            texts (Dict[str, str]): The rendered text of each path.
            origins (Dict[str, Tuple[str, str, ManagedFileKind]]): The tool, template id and kind of each path.
            scope_root (Path): The root folder of the scope, whose overrides folder is merged.

        Returns:
            List[Tuple[ManagedFile, bytes]]: Each managed file with its final content, sorted by path.
        """
        report = OverrideFolder(scope_root, comment_styles=self.packs.comment_styles(config)).merge_all(texts)
        files: List[Tuple[ManagedFile, bytes]] = []
        for path in sorted(origins):
            tool, template_id, kind = origins[path]
            override = f"{OverrideFolder.DEFAULT_FOLDER}/{path}" if path in report.applied else None
            managed = ManagedFile(path=path, tool=tool, kind=kind, template=template_id, override=override)
            files.append((managed, report.merged[path].encode("utf-8")))
        self.logger.info("Rendered %d files under %s.", len(files), scope_root)
        return files

    ############################
    # Publicly Exposed Methods #
    ############################

    def pack_templates_folder(self, pack: LanguagePack) -> Path:
        """Give the templates folder of a pack.

        Args:
            pack (LanguagePack): The pack.

        Returns:
            Path: The ``templates`` folder beside the pack's module.
        """
        return Path(inspect.getfile(type(pack))).resolve().parent / self.TEMPLATES_FOLDER

    def skeleton(
        self, config: HarnessConfig, pack: LanguagePack, folders: Sequence[str], scope_root: Path
    ) -> List[Tuple[ManagedFile, bytes]]:
        """Render the skeleton of one pack and merge the overrides.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            pack (LanguagePack): The pack.
            folders (Sequence[str]): The folders the pack's skeleton is generated in.
            scope_root (Path): The root folder of the scope, whose overrides folder is merged.

        Returns:
            List[Tuple[ManagedFile, bytes]]: Each managed file with its final content, sorted by path.
        """
        templates = self.pack_templates_folder(pack)
        tool = pack.describe().id
        texts: Dict[str, str] = {}
        origins: Dict[str, Tuple[str, str, ManagedFileKind]] = {}
        for file in self._skeleton_files(config, pack, folders):
            template = Template(id=file.template, version=self.PACK_TEMPLATE_VERSION, path=templates / file.template)
            known = [template] if template.path.is_file() else []
            texts[file.target_path] = TemplateRenderer(known).render(file.template, config).text
            origins[file.target_path] = (tool, file.template, file.kind)
            self.logger.debug("Rendered %s for %s.", file.target_path, tool)
        return self._merge(config, texts, origins, scope_root)

    def harness(
        self, config: HarnessConfig, adapter: AiToolAdapter, scope: AiToolScope, scope_root: Path
    ) -> List[Tuple[ManagedFile, bytes]]:
        """Render the files of one adapter at one scope and merge the overrides.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            adapter (AiToolAdapter): The adapter.
            scope (AiToolScope): The scope.
            scope_root (Path): The root folder of the scope, whose overrides folder is merged.

        Returns:
            List[Tuple[ManagedFile, bytes]]: Each managed file with its final content, sorted by path.
        """
        folder = self.lookup.templates_folder(adapter)
        texts: Dict[str, str] = {}
        origins: Dict[str, Tuple[str, str, ManagedFileKind]] = {}
        for spec in adapter.files(config, scope):
            known = self._adapter_known(adapter, folder, spec.template, spec.template_version)
            texts[spec.path] = TemplateRenderer(known).render(spec.template, config).text
            origins[spec.path] = (adapter.ID, spec.template, ManagedFileKind(spec.kind.value))
            self.logger.debug("Rendered %s for %s.", spec.path, adapter.ID)
        offered = [layout for tool in self.lookup.ai_tools(config, scope, scope) if (layout := tool.rule_layout())]
        for rendering in self.rules.renderings(config, adapter.ID, scope, scope_root, texts, offered):
            texts[rendering.path] = rendering.text
            origins.setdefault(rendering.path, (adapter.ID, RuleRender.TEMPLATE_ID, ManagedFileKind.RULE))
            self.logger.debug("Placed the rules in %s for %s.", rendering.path, adapter.ID)
        return self._merge(config, texts, origins, scope_root)
