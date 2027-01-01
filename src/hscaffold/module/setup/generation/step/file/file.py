from __future__ import annotations

# Standard library imports
import inspect
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional, Sequence, Set, Tuple

# Third-party imports
import yaml

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.file.text.exception import SETextFileUnwritable
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.engine.managed.render.render import AdapterFileRender
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.extension.pack.skeleton.file.file import SkeletonFile
from hscaffold.model.module.setup.generation.raw.file.file import RawFile
from hscaffold.module.board.issue.form.form import IssueFormRender
from hscaffold.module.rule.render.command.command import CommandRender
from hscaffold.module.rule.render.render import RuleRender
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.generation.pipeline.render import PipelineRender
from hscaffold.module.setup.generation.step.file.exception import SEStepWriterUnmanagedFile, SEStepWriterUnwritable


class StepFiles:
    """The files of one generation step: rendered with ``harness.yaml``, overrides merged, then written and recorded.

    Attributes:
        PACK_TEMPLATE_VERSION (str): The version given to the templates of a pack.
        engine_version (str): The version of the engine written in the manifest.
        lookup (AdapterLookup): The adapters of the configuration.
        rules (RuleRender): The renderer of the rules into each tool's instruction file.
        packs (PackSet): The language packs of the configuration.
        commands (CommandRender): The renderer of the block naming the project's commands in each instruction file.
        text_file (TextFile): The writer of one file through a temporary name.
        manifest_file (ManifestFile): The reader of the scope's manifest.
        logger (Logger): Logger instance.

    Notes:
        - **Rendering writes nothing**, and ``write`` records what it writes in the manifest of the scope.
        - The block of the project's commands, then the rules, are placed in the instruction files before the overrides
          merge, so that the rules' limit counts the block.
        - A template whose file is absent is not given to the renderer, which then refuses its id.
        - **A file that exists, holds other bytes and that no manifest lists is never overwritten** (BR-F3-01).
        - A file that already holds the bytes to write is accepted, so that a killed step runs again (BR-F1-05).
        - **No content of a file is logged**, only paths and counts.
    """

    PACK_TEMPLATE_VERSION: ClassVar[str] = "1"

    def __init__(
        self,
        engine_version: str,
        lookup: Optional[AdapterLookup] = None,
        rules: Optional[RuleRender] = None,
        packs: Optional[PackSet] = None,
        commands: Optional[CommandRender] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the files of a step.

        Args:
            engine_version (str): The version of the engine, written in the manifest.
            lookup (Optional[AdapterLookup]): The adapters, a new lookup when ``None``.
            rules (Optional[RuleRender]): The rule renderer, a new one when ``None``.
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            commands (Optional[CommandRender]): The commands renderer, a new one over the packs when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.engine_version = engine_version
        self.lookup = lookup if lookup else AdapterLookup()
        self.rules = rules if rules else RuleRender()
        self.packs = packs if packs else PackSet()
        self.commands = commands if commands else CommandRender(self.packs)
        self.text_file = TextFile()
        self.manifest_file = ManifestFile()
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
        report = self.packs.overrides(config, scope_root).merge_all(texts)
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
        self.logger.info("Rendered %d files under %s.", len(files), scope_root)
        return files

    def _merge_raw(
        self, config: HarnessConfig, rendered: Sequence[RawFile], scope_root: Path
    ) -> List[Tuple[ManagedFile, bytes]]:
        """Merge the overrides into raw files and build the managed files.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``, whose packs give the comment styles.
            rendered (Sequence[RawFile]): The files rendered before any override.
            scope_root (Path): The root folder of the scope, whose overrides folder is merged.

        Returns:
            List[Tuple[ManagedFile, bytes]]: Each managed file with its final content, sorted by path.
        """
        texts = {file.path: file.text for file in rendered}
        origins = {file.path: (file.tool, file.template, file.kind) for file in rendered}
        self.logger.debug("Merging %d raw files.", len(texts))
        return self._merge(config, texts, origins, scope_root)

    def _missing_parents(self, scope_root: Path, target: Path) -> List[Path]:
        """List the folders of a target that do not exist yet, outermost first.

        Args:
            scope_root (Path): The folder the search stops at.
            target (Path): The file to write.

        Returns:
            List[Path]: The missing parent folders, outermost first.
        """
        missing: List[Path] = []
        parent = target.parent
        while parent != scope_root and parent != parent.parent and not parent.exists():
            missing.append(parent)
            parent = parent.parent
        missing.reverse()
        self.logger.debug("Found %d missing folders for %s.", len(missing), target)
        return missing

    def _rollback(self, files: Sequence[Path], folders: Sequence[Path]) -> None:
        """Remove what this call created, the folders innermost first.

        Args:
            files (Sequence[Path]): The files this call created.
            folders (Sequence[Path]): The folders this call created, outermost first.
        """
        for file in files:
            file.unlink(missing_ok=True)
            self.text_file.temporary_path(file).unlink(missing_ok=True)
        for folder in reversed(folders):
            try:
                folder.rmdir()
            except OSError as error:
                self.logger.warning("Cannot remove the folder %s (%s).", folder, type(error).__name__)
        self.logger.info("Removed %d files and %d folders.", len(files), len(folders))

    ############################
    # Publicly Exposed Methods #
    ############################

    def pack_templates_folder(self, pack: LanguagePack) -> Path:
        """Give the templates folder of a pack.

        Args:
            pack (LanguagePack): The pack.

        Returns:
            Path: The pack's folder of ``conf/templates``, or ``templates`` beside the module of another pack.
        """
        return AppConfigFile().templates_of(Path(inspect.getfile(type(pack))))

    def render_skeleton(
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

    def render_harness(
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
        render = AdapterFileRender(scope_root)
        texts: Dict[str, str] = {}
        origins: Dict[str, Tuple[str, str, ManagedFileKind]] = {}
        for spec in adapter.files(config, scope):
            known = self._adapter_known(adapter, folder, spec.template, spec.template_version)
            texts[spec.path] = render.render(adapter, spec, known, config)
            origins[spec.path] = (adapter.ID, spec.template, ManagedFileKind(spec.kind.value))
            self.logger.debug("Rendered %s for %s.", spec.path, adapter.ID)
        for rendering in self.commands.renderings(config, adapter, scope, texts):
            texts[rendering.path] = rendering.text
            self.logger.debug("Placed the commands in %s for %s.", rendering.path, adapter.ID)
        offered = [layout for tool in self.lookup.ai_tools(config, scope, scope) if (layout := tool.rule_layout())]
        for rendering in self.rules.renderings(config, adapter.ID, scope, scope_root, texts, offered):
            texts[rendering.path] = rendering.text
            origins.setdefault(rendering.path, (adapter.ID, RuleRender.TEMPLATE_ID, ManagedFileKind.RULE))
            self.logger.debug("Placed the rules in %s for %s.", rendering.path, adapter.ID)
        return self._merge(config, texts, origins, scope_root)

    def render_pipeline(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]:
        """Render the CI pipeline of the Git host and merge the overrides.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            scope_root (Path): The root folder of the scope, whose overrides folder is merged.

        Returns:
            List[Tuple[ManagedFile, bytes]]: Each managed file with its final content, sorted by path, empty when
            there is no pipeline.
        """
        rendered = PipelineRender(self.lookup, self.packs).render(config)
        if not rendered:
            self.logger.debug("There is no pipeline to render.")
            return []
        return self._merge_raw(config, rendered, scope_root)

    def render_issue_forms(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]:
        """Render the issue forms of the Git host and merge the overrides.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            scope_root (Path): The root folder of the scope, whose overrides folder is merged.

        Returns:
            List[Tuple[ManagedFile, bytes]]: Each managed file with its final content, sorted by path, empty when
            the host has no issue forms.
        """
        rendered = IssueFormRender(self.lookup).render(config)
        if not rendered:
            self.logger.debug("There are no issue forms to render.")
            return []
        return self._merge_raw(config, rendered, scope_root)

    def unmanaged(self, scope_root: Path, files: Sequence[Tuple[ManagedFile, bytes]]) -> List[str]:
        """List the files of a batch that exist and that the engine does not manage.

        Args:
            scope_root (Path): The folder the paths start from.
            files (Sequence[Tuple[ManagedFile, bytes]]): The files to write, with their bytes.

        Returns:
            List[str]: The sorted paths whose target exists, is listed in no manifest and holds other bytes.
        """
        manifest = self.manifest_file.read(scope_root)
        listed: Set[str] = {entry.path for entry in manifest.files} if manifest is not None else set()
        refused: List[str] = []
        for file, content in files:
            target = scope_root / file.path
            if not target.exists() or file.path in listed:
                continue
            if target.is_file() and target.read_bytes() == content:
                continue
            refused.append(file.path)
        self.logger.debug("Found %d unmanaged files.", len(refused))
        return sorted(refused)

    def write(
        self,
        scope_root: Path,
        scope: AiToolScope,
        files: Sequence[Tuple[ManagedFile, bytes]],
        on_file: Optional[Callable[[str], None]] = None,
    ) -> Manifest:
        """Write the files of a step and record them in the manifest.

        Args:
            scope_root (Path): The folder the files are written in.
            scope (AiToolScope): The scope of the manifest.
            files (Sequence[Tuple[ManagedFile, bytes]]): The files to write, with their bytes.
            on_file (Optional[Callable[[str], None]]): Called with each path once it is written.

        Returns:
            Manifest: The manifest written for the batch.

        Raises:
            SEStepWriterUnmanagedFile: If a file exists, holds other bytes and is listed by no manifest.
            SEStepWriterUnwritable: If a file cannot be written, after the removal of what this call created.
        """
        refused = self.unmanaged(scope_root, files)
        if refused:
            self.logger.error("Cannot write %s, as it is not managed.", refused[0])
            raise SEStepWriterUnmanagedFile(
                f"Cannot write {refused[0]}: the file exists and hscaffold does not manage it.",
                "Move or remove the file, then run hscaffold init again.",
            )
        created_files: List[Path] = []
        created_folders: List[Path] = []
        for file, content in sorted(files, key=lambda item: item[0].path):
            target = scope_root / file.path
            existed = target.exists()
            try:
                for folder in self._missing_parents(scope_root, target):
                    folder.mkdir()
                    created_folders.append(folder)
                self.text_file.replace(target, content)
            except (SETextFileUnwritable, OSError) as error:
                self._rollback(created_files, created_folders)
                self.logger.error("Cannot write %s (%s).", file.path, type(error).__name__)
                raise SEStepWriterUnwritable(
                    f"Cannot write {file.path}: {type(error).__name__}.",
                    "Fix the permission or free some space, then run hscaffold init again.",
                ) from error
            if not existed:
                created_files.append(target)
            if on_file is not None:
                on_file(file.path)
        manifest = Generation(scope_root, scope, self.engine_version).generate(files)
        self.logger.info("Wrote %d files.", len(files))
        return manifest
