from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Callable, Dict, Generic, List, Optional, Set, Tuple, Type, TypeVar

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.adoption.rule.secret.secret import SecretText
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap

PluginT = TypeVar("PluginT")
AnswerT = TypeVar("AnswerT")


class PluginRoll(Generic[PluginT]):
    """The caller that asks every registered pack or adapter of one kind one question.

    Attributes:
        registry (Registry): The registry the names and classes come from.
        kind (RegistryKind): The kind asked.
        part (ScanPart): The part of the scan the gaps belong to.
        build (Callable[[str, Type[PluginT]], PluginT]): Builds a plugin from its name and class.
        plugins (Dict[str, PluginT]): The plugins built so far, by name.
        failed (Set[str]): The names left out after a failure.
        gaps (List[ScanGap]): One gap per plugin that failed, or one for names that cannot be listed.
        unlisted (bool): Whether the names could not be listed, so that its gap is given once.
        logger (Logger): The logger of the roll.

    Notes:
        - The broad ``except Exception`` is the one allowed here: any failure of a third-party plugin must be
          reported as a gap, never end the scan.
        - **The message of an exception that is no ``SEException`` is never logged or kept**, as it may quote the
          content of a file. Only its type name is.
        - **A cause that holds a secret is replaced by the type name.**
        - ``KeyboardInterrupt`` is never caught.
    """

    def __init__(
        self,
        registry: Registry,
        kind: RegistryKind,
        part: ScanPart,
        build: Callable[[str, Type[PluginT]], PluginT],
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the roll.

        Args:
            registry (Registry): The registry to ask.
            kind (RegistryKind): The kind of plugin.
            part (ScanPart): The part of the scan the gaps belong to.
            build (Callable[[str, Type[PluginT]], PluginT]): Builds a plugin from its name and class.
            logger (Optional[Logger]): The logger of the roll.
        """
        self.registry = registry
        self.kind = kind
        self.part = part
        self.build = build
        self.plugins: Dict[str, PluginT] = {}
        self.failed: Set[str] = set()
        self.gaps: List[ScanGap] = []
        self.unlisted = False
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _reason(self, error: Exception) -> str:
        """Give the reason of a gap, never quoting a message that is no engine one.

        Args:
            error (Exception): The failure.

        Returns:
            str: The cause of an ``SEException`` that holds no secret, else the type name.
        """
        if isinstance(error, SEException) and not SecretText().holds_secret(error.cause):
            return error.cause
        self.logger.debug("Kept only the type name of %s.", type(error).__name__)
        return type(error).__name__

    def _fail(self, subject: str, error: Exception) -> None:
        """Record one gap and log it.

        Args:
            subject (str): The registered name, or the kind's value.
            error (Exception): The failure.
        """
        reason = self._reason(error)
        self.gaps.append(ScanGap(kind=GapKind.NOT_SCANNED, part=self.part, subject=subject, reason=reason))
        self.logger.warning("Left out %s %s: %s.", self.kind.value, subject, type(error).__name__)

    def _plugin(self, name: str) -> PluginT:
        """Load and build a plugin once.

        Args:
            name (str): The registered name.

        Returns:
            PluginT: The plugin.
        """
        if name not in self.plugins:
            self.plugins[name] = self.build(name, self.registry.get(self.kind, name))
            self.logger.debug("Built %s %s.", self.kind.value, name)
        return self.plugins[name]

    ############################
    # Publicly Exposed Methods #
    ############################

    def ask(self, question: Callable[[str, PluginT], AnswerT]) -> List[Tuple[str, AnswerT]]:
        """Ask every registered plugin of the kind one question.

        Args:
            question (Callable[[str, PluginT], AnswerT]): Called with the name and the plugin.

        Returns:
            List[Tuple[str, AnswerT]]: The name and answer of each plugin that answered, in the registry's order.
        """
        try:
            names = self.registry.names(self.kind)
        except Exception as error:
            if not self.unlisted:
                self.unlisted = True
                self._fail(self.kind.value, error)
            return []
        answers: List[Tuple[str, AnswerT]] = []
        for name in names:
            if name in self.failed:
                continue
            try:
                answers.append((name, question(name, self._plugin(name))))
            except Exception as error:
                self.failed.add(name)
                self._fail(name, error)
        self.logger.info("Asked %d %s plugins, %d left out.", len(names), self.kind.value, len(self.failed))
        return answers
