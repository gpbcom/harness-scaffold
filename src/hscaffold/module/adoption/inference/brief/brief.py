from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.scan.result.result import ScanResult
from hscaffold.module.adoption.inference.secret.secret import SecretFilePattern


class InferenceBrief:
    """Writer of the prompt that asks an agent for the conventions the code follows.

    Attributes:
        ANSWER_KEY (ClassVar[str]): The key of the answer that holds the conventions.
        TASK (ClassVar[str]): The task given to the agent.
        LANGUAGES (ClassVar[str]): The line that lists the languages of the project.
        STATED (ClassVar[str]): The line above the rules already stated.
        ANSWER (ClassVar[str]): The shape of the answer, ``{key}`` standing for ``ANSWER_KEY``.
        SECRETS (ClassVar[str]): The order about the secret files, ``{patterns}`` standing for their patterns.
        READ_ONLY (ClassVar[str]): The order to change no file.
        secrets (SecretFilePattern): The patterns of the secret files.
        logger (Logger): The logger of the writer.
    """

    ANSWER_KEY: ClassVar[str] = "conventions"
    TASK: ClassVar[str] = (
        "Describe the conventions that the code of this project follows and that no rule states.\n"
        "For each convention, give the files and lines that show it."
    )
    LANGUAGES: ClassVar[str] = "The languages of the project are: {languages}."
    STATED: ClassVar[str] = "These rules are already stated, so do not repeat them:"
    ANSWER: ClassVar[str] = (
        "Answer with structured data only, in this JSON shape:\n"
        '{{"{key}": [{{"statement": "...", "reason": "...", "evidence": [{{"path": "...", "line": 1}}]}}]}}'
    )
    SECRETS: ClassVar[str] = "Never read a file whose name matches one of these patterns: {patterns}."
    READ_ONLY: ClassVar[str] = "Only read the code: never write, move or delete a file."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the writer.

        Args:
            logger (Optional[Logger]): The logger of the writer.
        """
        self.secrets = SecretFilePattern()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def build(self, scan: Optional[ScanResult], rules: Sequence[ExtractedRule]) -> str:
        """Write the prompt of the inference.

        Args:
            scan (Optional[ScanResult]): The scan of the project, ``None`` when there is none.
            rules (Sequence[ExtractedRule]): The rules already stated.

        Returns:
            str: The prompt, which holds no file content.
        """
        parts: List[str] = [self.TASK]
        if scan is not None and scan.languages:
            parts.append(self.LANGUAGES.format(languages=", ".join(language.name for language in scan.languages)))
        if rules:
            parts.append("\n".join([self.STATED, *(f"- {rule.statement}" for rule in rules)]))
        parts.append(self.ANSWER.format(key=self.ANSWER_KEY))
        parts.append(self.SECRETS.format(patterns=", ".join(self.secrets.patterns())))
        parts.append(self.READ_ONLY)
        self.logger.info("Wrote the brief of the inference with %d stated rules.", len(rules))
        return "\n\n".join(parts)
