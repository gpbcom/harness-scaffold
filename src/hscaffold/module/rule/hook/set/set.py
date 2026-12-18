from __future__ import annotations

# Standard library imports
import inspect
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Type

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.config.app.exception import SEAppConfigUnreadable
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEError, SEInvalidModelException
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.pack.hook.set.set import HookSet
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.module.rule.hook.exception import SEHookSetUnreadableError


class HookSetFile:
    """Reads each language pack's hook set: ``pack.<pack>.hook-set`` of ``app.yaml``, or ``hook/hook-set.yaml``.

    Attributes:
        FOLDER (ClassVar[str]): The folder of the file of a pack that is not shipped, beside the pack's module.
        FILE_NAME (ClassVar[str]): The name of that file.
        SECTION (ClassVar[str]): The key of a shipped pack's hook set, below the pack.
        registry (Registry): The registry that names the installed packs.
        logger (Logger): The logger of the file.

    Notes:
        - **No value of the file is logged**, only the pack, the path and counts.
    """

    FOLDER: ClassVar[str] = "hook"
    FILE_NAME: ClassVar[str] = "hook-set.yaml"
    SECTION: ClassVar[str] = "hook-set"

    def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of hook sets.

        Args:
            registry (Optional[Registry]): The registry to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.registry = registry if registry else Registry()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse(self, path: Path, reason: str) -> SEHookSetUnreadableError:
        """Build the refusal of a hook set.

        Args:
            path (Path): The file.
            reason (str): The reason, a sentence.

        Returns:
            SEHookSetUnreadableError: The error to raise, its cause naming the file.
        """
        return SEHookSetUnreadableError(
            f"Cannot use the hook set {path}: {reason}",
            f"Fix {self.FILE_NAME} so that it is a YAML mapping with a pack, formatters and checks.",
        )

    def _build(self, data: JsonValue, path: Path) -> HookSet:
        """Validate the data of one hook set.

        Args:
            data (JsonValue): The parsed data.
            path (Path): The file or module the data comes from, named in the refusal.

        Returns:
            HookSet: The validated set.

        Raises:
            SEHookSetUnreadableError: If the data is not a mapping or is invalid.
        """
        if not isinstance(data, dict):
            self.logger.error("The hook set %s is not a mapping.", path)
            raise self._refuse(path, "its top level is not a mapping.")
        try:
            hook_set = HookSet.model_validate(data)
        except (SEInvalidModelException, ValidationError) as error:
            self.logger.error("The hook set %s is refused: %s.", path, type(error).__name__)
            raise self._refuse(path, f"it is invalid ({type(error).__name__}).") from error
        self.logger.debug(
            "Read the hook set of %s with %d formatters and %d checks.",
            hook_set.pack,
            len(hook_set.formatters),
            len(hook_set.checks),
        )
        return hook_set

    ############################
    # Publicly Exposed Methods #
    ############################

    def load(self, path: Path) -> HookSet:
        """Read one hook set.

        Args:
            path (Path): The ``hook-set.yaml`` file.

        Returns:
            HookSet: The validated set.

        Raises:
            SEHookSetUnreadableError: If the file is missing, unreadable, not valid YAML, not a mapping or invalid.
        """
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("The hook set %s is refused: %s.", path, type(error).__name__)
            raise self._refuse(path, f"it cannot be read ({type(error).__name__}).") from error
        try:
            data = yaml.safe_load(text)
        except yaml.YAMLError as error:
            self.logger.error("The hook set %s is refused: %s.", path, type(error).__name__)
            raise self._refuse(path, "it is not valid YAML.") from error
        return self._build(data, path)

    def of_pack(self, pack: Type[LanguagePack]) -> Optional[HookSet]:
        """Read the hook set of a pack.

        Args:
            pack (Type[LanguagePack]): The pack class.

        Returns:
            Optional[HookSet]: The set, or ``None`` when the pack has none.

        Raises:
            SEHookSetUnreadableError: If the set is there but cannot be loaded.
        """
        module = Path(inspect.getfile(pack)).resolve()
        app = AppConfigFile()
        owner = app.owner_of(module)
        if owner:
            try:
                data = app.find(*owner, self.SECTION)
            except SEAppConfigUnreadable as error:
                self.logger.error("The hook set of %s is refused: %s.", pack.__name__, type(error).__name__)
                raise self._refuse(module, "app.yaml cannot be read.") from error
            if data is None:
                self.logger.debug("The pack %s has no %s.", pack.__name__, self.SECTION)
                return None
            return self._build(data, module)
        path = module.parent / self.FOLDER / self.FILE_NAME
        if not path.is_file():
            self.logger.debug("The pack %s has no %s.", pack.__name__, self.FILE_NAME)
            return None
        return self.load(path)

    def installed(self) -> List[HookSet]:
        """Read the hook set of every installed language pack that has one.

        Returns:
            List[HookSet]: The sets, in the order of the registry's names.
        """
        sets: List[HookSet] = []
        for name in self.registry.names(RegistryKind.LANGUAGE_PACK):
            try:
                loaded = self.registry.get(RegistryKind.LANGUAGE_PACK, name)
                hook_set = self.of_pack(loaded)
            except (SEError, TypeError, OSError) as error:
                self.logger.warning("The pack %s is skipped: %s.", name, type(error).__name__)
                continue
            if hook_set is not None:
                sets.append(hook_set)
        self.logger.info("Read %d hook sets.", len(sets))
        return sets
