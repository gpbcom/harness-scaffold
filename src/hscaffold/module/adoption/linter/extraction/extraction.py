from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.extension.pack.exception import (
    SELanguagePackSettingsUnreadableError,
    SELanguagePackSettingsUnsupportedError,
)
from hscaffold.model.extension.pack.settings.setting import PackSetting
from hscaffold.model.module.adoption.linter.file.enums import UnreadFileReason
from hscaffold.model.module.adoption.linter.file.file import UnreadFile
from hscaffold.model.module.adoption.linter.outcome.outcome import LinterOutcome
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.secret.secret import SecretText
from hscaffold.model.module.adoption.scan.language.language import LanguageFinding
from hscaffold.module.adoption.linter.merge.merge import SettingMerge
from hscaffold.module.adoption.linter.rule.rule import SettingRule


class LinterExtraction:
    """Ask each pack to read each configuration file the scan listed, and merge the rules (UC-F2-03).

    Attributes:
        HIDDEN_MESSAGE (ClassVar[str]): The cause of an unread file whose own cause holds a secret, with ``path``.
        FAILED_MESSAGE (ClassVar[str]): The cause of a file a pack failed on without an engine error, with ``path``
            and ``error``.
        root (Path): The root of the project.
        logger (Logger): Logger instance.

    Notes:
        - A file that fails is listed and the others are still read.
        - **No secret reaches a rule, an unread file or a log**: only paths, ids and counts are logged.
        - No pack or tool name is written here, so a new pack needs no change.
    """

    HIDDEN_MESSAGE: ClassVar[str] = "{path} could not be read, and the cause is hidden as it holds a secret."
    FAILED_MESSAGE: ClassVar[str] = "{path} could not be read ({error})."

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the extraction.

        Args:
            root (Path): The root of the project.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unread(self, path: str, pack_id: str, reason: UnreadFileReason, message: str) -> UnreadFile:
        """Build and log one unread file.

        Args:
            path (str): The relative path of the file.
            pack_id (str): The id of the pack that found it.
            reason (UnreadFileReason): Why it was not read.
            message (str): The cause, without any secret.

        Returns:
            UnreadFile: The unread file.
        """
        self.logger.warning("The file %s was not read by %s: %s.", path, pack_id, reason.value)
        return UnreadFile(path=path, read_by=pack_id, reason=reason, message=message)

    def _cause(self, path: str, error: SELanguagePackSettingsUnreadableError) -> str:
        """Give the cause of a pack's refusal, hidden when it holds a secret.

        Args:
            path (str): The relative path of the file.
            error (SELanguagePackSettingsUnreadableError): The refusal.

        Returns:
            str: The cause, or the hidden message.
        """
        if SecretText().holds_secret(error.cause):
            self.logger.debug("Hid the cause of the refusal on %s.", path)
            return self.HIDDEN_MESSAGE.format(path=path)
        return error.cause

    def _read(self, pack: LanguagePack, pack_id: str, path: str) -> Tuple[List[PackSetting], Optional[UnreadFile]]:
        """Ask a pack to read one file.

        Args:
            pack (LanguagePack): The pack.
            pack_id (str): The id of the pack.
            path (str): The relative path of the file.

        Returns:
            Tuple[List[PackSetting], Optional[UnreadFile]]: The settings, or the file that was not read.
        """
        self.logger.debug("Reading %s with the pack %s.", path, pack_id)
        try:
            return pack.read_settings(self.root / path), None
        except SELanguagePackSettingsUnsupportedError as error:
            return [], self._unread(path, pack_id, UnreadFileReason.NO_READER, self._cause(path, error))
        except SELanguagePackSettingsUnreadableError as error:
            return [], self._unread(path, pack_id, UnreadFileReason.UNPARSABLE, self._cause(path, error))
        except Exception as error:
            message = self.FAILED_MESSAGE.format(path=path, error=type(error).__name__)
            return [], self._unread(path, pack_id, UnreadFileReason.UNPARSABLE, message)

    ############################
    # Publicly Exposed Methods #
    ############################

    def extract(self, packs: List[Tuple[LanguageFinding, LanguagePack]], first_number: int = 1) -> LinterOutcome:
        """Read the configuration files of each language and build the merged rules.

        Args:
            packs (List[Tuple[LanguageFinding, LanguagePack]]): Each finding with the pack that found it.
            first_number (int): The number of the first rule.

        Returns:
            LinterOutcome: The rules, numbered one after the other from ``first_number``, and the unread files.
        """
        converter = SettingRule()
        raw: List[ExtractedRule] = []
        unread: List[UnreadFile] = []
        for finding, pack in packs:
            for path in finding.config_files:
                settings, failure = self._read(pack, finding.id, path)
                if failure is not None:
                    unread.append(failure)
                for setting in settings:
                    number = first_number + len(raw)
                    raw.append(converter.to_rule(setting, path, finding.id, f"AR-{number:02d}"))
        merged = SettingMerge().merge(raw)
        rules = [rule.model_copy(update={"id": f"AR-{first_number + index:02d}"}) for index, rule in enumerate(merged)]
        self.logger.info("Extracted %d rules, %d files not read.", len(rules), len(unread))
        return LinterOutcome(rules=rules, unread=unread)
