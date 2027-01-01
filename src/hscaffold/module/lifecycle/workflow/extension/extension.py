"""The team's own workflow extensions: read, resolved on their bases and merged with a newer one (REQ-T06-26)."""

from __future__ import annotations

# Standard library imports
import os
import uuid
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.engine.managed.layer.chain.chain import PackChain
from hscaffold.engine.managed.layer.exception import (
    SEPackLayerBaseRangeError,
    SEPackLayerChangeError,
    SEPackLayerUnreadableError,
)
from hscaffold.engine.managed.layer.workflow.workflow import WorkflowPackLayering
from hscaffold.engine.orchestrator.pack.exception import SEWorkflowPackEngineExcluded
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.engine.managed.layer.base.base import PackBase
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.range.range import EngineRange
from hscaffold.model.module.lifecycle.workflow.change.change import PackChange
from hscaffold.model.module.lifecycle.workflow.merge.merge import ExtensionMerge
from hscaffold.model.module.lifecycle.workflow.resolved.resolved import ResolvedWorkflowPack


class WorkflowExtension:
    """The team's own workflow extensions, in ``.hscaffold/workflows/`` (REQ-T06-26).

    Attributes:
        FOLDER_PARTS (ClassVar[Tuple[str, ...]]): The parts of the folder of the team's packs, below the project root.
        SUFFIX (ClassVar[str]): The suffix of a pack file.
        FULL_KEY (ClassVar[str]): The key of a full pack in a chain, which no pack name can equal.
        root (Path): The project root.
        engine_version (Optional[str]): The running engine's version, ``None`` to read the installed one.
        source (PackSource): The packs pinned in the lock.
        layering (WorkflowPackLayering): What applies and merges the changes of an extension.
        chain (PackChain): What orders a chain of extensions.
        logger (Logger): The logger of the class.

    Notes:
        - A team file with ``extends`` is an extension; a file without is a full copy, which runs unchanged (D47).
        - The files are shared through pull requests (BR-F9-05).
        - **No content of a pack is logged**, only names, paths, versions and counts.
    """

    FOLDER_PARTS: ClassVar[Tuple[str, ...]] = (".hscaffold", "workflows")
    SUFFIX: ClassVar[str] = ".yaml"
    FULL_KEY: ClassVar[str] = "{name} (full pack)"

    def __init__(
        self,
        root: Path,
        engine_version: Optional[str] = None,
        source: Optional[PackSource] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader of the team's extensions, reading nothing.

        Args:
            root (Path): The project root.
            engine_version (Optional[str]): The running engine's version, the installed one by default.
            source (Optional[PackSource]): The pinned packs, those of the project by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.engine_version = engine_version
        self.source = source if source else PackSource(root, engine_version)
        self.layering = WorkflowPackLayering()
        self.chain = PackChain()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _load(self, path: Path) -> JsonValue:
        """Read and parse a team file.

        Args:
            path (Path): The file.

        Returns:
            JsonValue: The parsed data.

        Raises:
            SEPackLayerUnreadableError: If the file cannot be read, is not UTF-8 or is not YAML.
        """
        try:
            data: JsonValue = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEPackLayerUnreadableError(
                f"Cannot read {path}.",
                "Check that it is a YAML file in UTF-8 that you may read.",
            ) from error
        self.logger.debug("Parsed %s.", path)
        return data

    def _extension(self, name: str) -> Optional[PackExtension]:
        """Read the team file of a name when it is an extension.

        Args:
            name (str): The name of the pack.

        Returns:
            Optional[PackExtension]: The extension, ``None`` for a full copy or a missing file.

        Raises:
            SEPackLayerUnreadableError: If the file cannot be read, is not UTF-8 or is not YAML.
            SEPackLayerChangeError: If the extension does not validate or names another pack.
        """
        path = self.path(name)
        if not path.exists():
            self.logger.debug("The project has no pack file %s.", path)
            return None
        data = self._load(path)
        if not isinstance(data, dict) or PackExtension.KEY not in data:
            self.logger.debug("The pack file %s is a full copy.", path)
            return None
        return self.read(name)

    def _pinned(self, name: str) -> Optional[WorkflowPack]:
        """Read the workflow pack of a name that the lock pins.

        Args:
            name (str): The name of the pack.

        Returns:
            Optional[WorkflowPack]: The pack of the store, ``None`` when the lock pins none of that name.

        Raises:
            SEPackSourceLockError: If the lock is unreadable or the store does not match it.
            SEWorkflowPackMissing: If the store lacks the file of the pack.
            SEWorkflowPackUnreadable: If the file cannot be read.
            SEWorkflowPackInvalid: If the file does not validate.
            SEWorkflowPackEngineExcluded: If the pack does not run on this engine.
        """
        if not any(pin.kind == PackKind.WORKFLOW and pin.name == name for pin in self.source.pinned()):
            self.logger.debug("The lock pins no workflow pack %s.", name)
            return None
        folder = self.source.store.folder(PackKind.WORKFLOW, name)
        return WorkflowPackFile(folder=folder, version=self.engine_version).read(name)

    def _full(self, name: str, own: bool) -> Optional[WorkflowPack]:
        """Read the full pack of a name.

        Args:
            name (str): The name of the pack.
            own (bool): Whether the team file of that name is left out, as the base of an extension of its own name.

        Returns:
            Optional[WorkflowPack]: The team's copy, else the pinned pack when ``own``, else the shipped pack, or
                ``None`` when there is none. A base of another name is looked for in the lock too.

        Raises:
            SEPackSourceLockError: If the lock is unreadable or the store does not match it.
            SEWorkflowPackMissing: If the store lacks the file of a pinned pack.
            SEWorkflowPackUnreadable: If a pack cannot be read.
            SEWorkflowPackInvalid: If a pack does not validate.
            SEWorkflowPackEngineExcluded: If a pack does not run on this engine.
        """
        if not own and self.path(name).exists():
            self.logger.debug("The full pack %s is the project's own.", name)
            return WorkflowPackFile(folder=self.folder(), version=self.engine_version).read(name)
        pinned = self._pinned(name)
        if pinned is not None:
            self.logger.debug("The full pack %s is the pinned one.", name)
            return pinned
        shipped = WorkflowPackFile(version=self.engine_version)
        if name not in shipped.names():
            self.logger.debug("There is no full pack %s.", name)
            return None
        return shipped.read(name)

    def _check_engine(self, extension: PackExtension) -> None:
        """Check that the running engine is in the range of an extension.

        Args:
            extension (PackExtension): The extension.

        Raises:
            SEWorkflowPackEngineExcluded: If the range excludes the engine's version.
        """
        version = self.engine_version if self.engine_version is not None else PackageVersion().read()
        if not EngineRange(text=extension.engine).contains(version):
            self.logger.error("The extension %s excludes the running engine.", extension.name)
            raise SEWorkflowPackEngineExcluded(
                f"Workflow pack {extension.name} runs on engine {extension.engine}, not on {version}.",
                "Update the pack, or use an engine its range holds.",
            )
        self.logger.debug("The extension %s runs on this engine.", extension.name)

    def _check_range(self, extension: PackExtension, version: str) -> None:
        """Check that the version of a base lies inside the range of the extension above it.

        Args:
            extension (PackExtension): The extension.
            version (str): The version of its base.

        Raises:
            SEPackLayerBaseRangeError: If the range excludes the version.
        """
        if not extension.extends.contains(version):
            self.logger.error("The base of %s is outside its range.", extension.name)
            raise SEPackLayerBaseRangeError(
                f"The pack {extension.name!r} extends {extension.extends.text}, not version {version}.",
                "Change extends so that its range holds the version of the base.",
            )
        self.logger.debug("The base of %s is in its range.", extension.name)

    def _layered(self, extension: PackExtension) -> ResolvedWorkflowPack:
        """Resolve an extension from the deepest base of its chain up.

        Args:
            extension (PackExtension): The extension at the top of the chain.

        Returns:
            ResolvedWorkflowPack: The resolved pack, its chain and the origin of each step.

        Raises:
            SEPackLayerBaseMissingError: If a base names no pack.
            SEPackLayerBaseRangeError: If the version of a base is outside the range of ``extends``.
            SEPackLayerLoopError: If the chain comes back to a pack.
            SEPackLayerTooDeepError: If the chain holds too many extensions.
            SEPackLayerChangeError: If a change does not apply or the pack is not valid.
            SEPackLayerControlError: If a change removes a control of the person.
            SEPackLayerUnreadableError: If a team file cannot be read.
            SEPackSourceLockError: If the lock is unreadable or the store does not match it.
            SEWorkflowPackUnreadable: If a full pack cannot be read.
            SEWorkflowPackInvalid: If a full pack does not validate.
            SEWorkflowPackEngineExcluded: If a pack of the chain does not run on this engine.
        """
        links: Dict[str, PackExtension] = {}
        bases: Dict[str, Optional[str]] = {}
        fulls: Dict[str, WorkflowPack] = {}
        key = extension.name
        current: Optional[PackExtension] = extension
        while current is not None and key not in bases:
            links[key] = current
            name = current.extends.name
            own = name == current.name
            following = None if own else self._extension(name)
            if following is None:
                bottom = self.FULL_KEY.format(name=name)
                bases[key] = bottom
                full = self._full(name, own)
                if full is not None:
                    fulls[bottom] = full
                    bases[bottom] = None
            else:
                bases[key] = name
                key = name
            current = following
        order = self.chain.order(extension.name, bases)
        full = fulls[order[0]]
        extensions = [links[link] for link in order[1:]]
        versions = [f"{full.name}@{full.version}"]
        below = full.version
        for link in extensions:
            self._check_engine(link)
            self._check_range(link, below)
            below = link.version
            versions.append(f"{link.name}@{link.version}")
        items = self.layering.layered(self.layering.items(full, full.name), extensions)
        pack = self.layering.pack(extension, items)
        self.logger.info("Resolved the extension %s through %d packs.", extension.name, len(versions))
        origins = {item.key: item.origin for item in items}
        return ResolvedWorkflowPack.model_validate({"pack": pack, "chain": versions, "origins": origins})

    ############################
    # Publicly Exposed Methods #
    ############################

    def folder(self) -> Path:
        """Give the folder of the team's packs.

        Returns:
            Path: The folder ``.hscaffold/workflows`` of the project.
        """
        return self.root.joinpath(*self.FOLDER_PARTS)

    def path(self, name: str) -> Path:
        """Give the path of the team file of a pack.

        Args:
            name (str): The name of the pack.

        Returns:
            Path: The file of the pack in the folder.
        """
        return self.folder() / f"{name}{self.SUFFIX}"

    def is_extension(self, name: str) -> bool:
        """Tell whether the team file of a pack is an extension.

        Args:
            name (str): The name of the pack.

        Returns:
            bool: ``True`` when the file is a mapping that holds ``extends``.

        Notes:
            - A file that cannot be read or parsed is no extension, so that the reader of full packs reports it.
        """
        path = self.path(name)
        if not path.exists():
            self.logger.debug("The project has no pack file %s.", path)
            return False
        try:
            data = self._load(path)
        except SEPackLayerUnreadableError:
            self.logger.warning("Cannot tell that %s is an extension.", path)
            return False
        return isinstance(data, dict) and PackExtension.KEY in data

    def read(self, name: str) -> PackExtension:
        """Read and check one team extension.

        Args:
            name (str): The name of the extension.

        Returns:
            PackExtension: The extension.

        Raises:
            SEPackLayerUnreadableError: If the file cannot be read, is not UTF-8 or is not YAML.
            SEPackLayerChangeError: If the extension does not validate or names another pack.
        """
        path = self.path(name)
        data = self._load(path)
        try:
            extension = PackExtension.model_validate(data)
        except (SEInvalidModelException, ValidationError) as error:
            self.logger.error("Refused the extension of %s: %s.", path, type(error).__name__)
            raise SEPackLayerChangeError(
                f"The extension in {path} is invalid.",
                "Check its name, version, engine, extends and changes.",
            ) from error
        if extension.name != name:
            self.logger.error("The name of the extension of %s differs.", path)
            raise SEPackLayerChangeError(
                f"The name of the extension in {path} is not {name!r}.",
                "Set the name key to the name the pack is filed under.",
            )
        self.logger.info("Read the extension %s from %s.", name, path)
        return extension

    def blank(self, source: str, name: str) -> PackExtension:
        """Build an extension of a shipped pack that changes nothing, writing nothing.

        Args:
            source (str): The name of the shipped pack.
            name (str): The name of the extension.

        Returns:
            PackExtension: The extension, held to the major version of the shipped pack.

        Raises:
            SEWorkflowPackMissing: If there is no shipped pack ``source``.
            SEWorkflowPackUnreadable: If the shipped packs cannot be read.
            SEWorkflowPackInvalid: If the shipped pack does not validate.
            SEWorkflowPackEngineExcluded: If the shipped pack does not run on this engine.
            SEPackExtensionInvalidName: If ``name`` is not a kebab-case name.
        """
        shipped = WorkflowPackFile(version=self.engine_version).read(source)
        following = int(shipped.version.split(".")[0]) + 1
        self.logger.debug("Building a blank extension %s of %s.", name, source)
        return PackExtension(
            name=name,
            version=shipped.version,
            engine=shipped.engine,
            extends=PackBase(name=source, range=f">={shipped.version},<{following}"),
            base=shipped.version,
            changes=[],
        )

    def render(self, extension: PackExtension) -> bytes:
        """Render an extension as the bytes of its file.

        Args:
            extension (PackExtension): The extension.

        Returns:
            bytes: The YAML text in UTF-8, with LF line ends and the keys in the order of the model.
        """
        data = extension.model_dump(mode="json", by_alias=True, exclude_none=True)
        self.logger.debug("Rendering the extension %s.", extension.name)
        return yaml.safe_dump(data, sort_keys=False, allow_unicode=True, line_break="\n").encode("utf-8")

    def write(self, extension: PackExtension) -> None:
        """Write the file of an extension whole, creating its folder.

        Args:
            extension (PackExtension): The extension.

        Notes:
            - The temporary file is removed when the write fails, and the error of the system propagates.
        """
        path = self.path(extension.name)
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(f"{path.name}.{uuid.uuid4().hex[:8]}.tmp")
        try:
            temporary.write_bytes(self.render(extension))
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)
        self.logger.info("Wrote the extension %s to %s.", extension.name, path)

    def resolve(self, name: str) -> ResolvedWorkflowPack:
        """Resolve a workflow pack as it runs, a full one or an extension.

        Args:
            name (str): The name of the pack.

        Returns:
            ResolvedWorkflowPack: The pack, its chain and the origin of each step.

        Raises:
            SEPackLayerBaseMissingError: If a base names no pack.
            SEPackLayerBaseRangeError: If the version of a base is outside the range of ``extends``.
            SEPackLayerLoopError: If the chain comes back to a pack.
            SEPackLayerTooDeepError: If the chain holds too many extensions.
            SEPackLayerChangeError: If a change does not apply or the pack is not valid.
            SEPackLayerControlError: If a change removes a control of the person.
            SEPackLayerUnreadableError: If a team file cannot be read.
            SEPackSourceLockError: If the lock is unreadable or the store does not match it.
            SEWorkflowPackMissing: If there is no pack of that name.
            SEWorkflowPackUnreadable: If a full pack cannot be read.
            SEWorkflowPackInvalid: If a full pack does not validate.
            SEWorkflowPackEngineExcluded: If a pack does not run on this engine.
        """
        extension = self._extension(name)
        if extension is not None:
            return self._layered(extension)
        pack = self._full(name, False)
        if pack is None:
            pack = WorkflowPackFile(version=self.engine_version).read(name)
        self.logger.info("Resolved the full pack %s.", name)
        return ResolvedWorkflowPack.model_validate(
            {"pack": pack, "chain": [f"{name}@{pack.version}"], "origins": {step.name: name for step in pack.steps}}
        )

    def extensions_of(self, base: str) -> List[PackExtension]:
        """List the team extensions of one base.

        Args:
            base (str): The name of the base.

        Returns:
            List[PackExtension]: The extensions whose ``extends`` names the base, sorted by name.

        Raises:
            SEPackLayerUnreadableError: If a team file cannot be read, is not UTF-8 or is not YAML.
            SEPackLayerChangeError: If an extension does not validate or names another pack.
        """
        names = sorted(path.stem for path in self.folder().glob(f"*{self.SUFFIX}"))
        found = [self._extension(name) for name in names]
        extensions = [item for item in found if item is not None and item.extends.name == base]
        self.logger.debug("Found %d extensions of %s.", len(extensions), base)
        return extensions

    def merges(self, change: PackChange) -> List[ExtensionMerge]:
        """Merge the team's extensions of a pinned workflow pack with its offered update, writing nothing.

        Args:
            change (PackChange): The offered update, beside the pin in force.

        Returns:
            List[ExtensionMerge]: One merge for each extension of the pack whose range holds the offered version,
                empty for another kind of pack.

        Raises:
            SEPackLayerUnreadableError: If a team file cannot be read.
            SEPackLayerChangeError: If an extension is invalid or a change that still applies is not allowed.
            SEPackLayerControlError: If a change removes or replaces a control of the person.
            SEWorkflowPackMissing: If the store or the checkout lacks the file of the pack.
            SEWorkflowPackUnreadable: If a pack cannot be read.
            SEWorkflowPackInvalid: If a pack does not validate.
            SEWorkflowPackEngineExcluded: If a pack does not run on this engine.

        Notes:
            - A leading ``v`` of the offered tag is left out of the range check.
        """
        name = change.current.name
        if change.current.kind != PackKind.WORKFLOW:
            self.logger.debug("No extension is merged with a pack of kind %s.", change.current.kind.value)
            return []
        version = change.preview.pin.version
        extensions = [
            extension for extension in self.extensions_of(name) if extension.extends.contains(version.removeprefix("v"))
        ]
        if not extensions:
            self.logger.debug("No extension of %s holds version %s.", name, version)
            return []
        stored = self.source.store.folder(PackKind.WORKFLOW, name)
        ancestor = WorkflowPackFile(folder=stored, version=self.engine_version).read(name)
        offered = WorkflowPackFile(folder=change.preview.checkout, version=self.engine_version).read(name)
        merges = [
            ExtensionMerge(
                extension=extension,
                version=version,
                merge=self.layering.merge(ancestor, extension, offered, name),
            )
            for extension in extensions
        ]
        self.logger.info("Merged %d extensions of %s with version %s.", len(merges), name, version)
        return merges
