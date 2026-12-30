from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.brief.untrusted.untrusted import UntrustedBlock
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.ticket.explanation.answer.answer import ExplanationAnswer
from hscaffold.module.ticket.agent.agent import TicketAgent
from hscaffold.module.ticket.done.check.link.link import DocumentLinkCheck
from hscaffold.module.ticket.exception import SETicketAgentAnswerInvalid
from hscaffold.module.ticket.explanation.exception import (
    SETicketExplanationLinkBroken,
    SETicketExplanationNoAnswer,
)
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.review.diff.diff import ReviewDiff


class TicketExplanation(TicketFlow):
    """The explanation documents of a ticket, written once its review approves (UC-F5-06, BR-F5-07, TKT-14).

    Attributes:
        TEMPLATE_OWNER (ClassVar[Tuple[str, ...]]): The folders of the template below ``conf/templates``.
        TEMPLATE_FILE (ClassVar[str]): The template of the prompt.
        EXPLAIN_FILE (ClassVar[str]): The document that says how the ticket works.
        IMPLEMENTATION_FILE (ClassVar[str]): The document that says why it is built this way.
        ATTEMPTS_MAX (ClassVar[int]): The most times the explainer is asked.
        NONE (ClassVar[str]): The text of an empty list.
        EVENT (ClassVar[str]): The event of the writing.
        ticket (str): The ticket.
        own_files (List[str]): The files of the ticket.
        agent (TicketAgent): The call that runs the agent.
        diff (ReviewDiff): The diff reader.
        links (DocumentLinkCheck): The check of the links of the documents.
        untrusted (UntrustedBlock): Neutralises the texts that fill the untrusted blocks of the template.
        logger (Logger): The logger of the class.

    Notes:
        - **The prompt, the answer and the documents are never logged**, only the ticket and the counts.
        - **No document is written unless every link of both resolves.**
    """

    TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("ticket", "explanation")
    TEMPLATE_FILE: ClassVar[str] = "explain.md"
    EXPLAIN_FILE: ClassVar[str] = "EXPLAIN.md"
    IMPLEMENTATION_FILE: ClassVar[str] = "IMPLEMENTATION.md"
    ATTEMPTS_MAX: ClassVar[int] = 2
    NONE: ClassVar[str] = "None."
    EVENT: ClassVar[str] = "Explanation: EXPLAIN.md and IMPLEMENTATION.md written"

    def __init__(
        self,
        root: Path,
        ticket_id: str,
        own_files: List[str],
        console: Optional[TerminalConsole] = None,
        agent: Optional[TicketAgent] = None,
        diff: Optional[ReviewDiff] = None,
        links: Optional[DocumentLinkCheck] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the explanation of a ticket.

        Args:
            root (Path): The project root.
            ticket_id (str): The ticket.
            own_files (List[str]): The files of the ticket.
            console (Optional[TerminalConsole]): The console, a new one when ``None``.
            agent (Optional[TicketAgent]): The agent call, ``TicketAgent(root)`` when ``None``.
            diff (Optional[ReviewDiff]): The diff reader, ``ReviewDiff(root)`` when ``None``.
            links (Optional[DocumentLinkCheck]): The link check, ``DocumentLinkCheck(root)`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.logger = logger if logger else getLogger(__name__)
        self.ticket = ticket_id
        self.own_files = own_files
        self.agent = agent if agent else TicketAgent(root)
        self.diff = diff if diff else ReviewDiff(root)
        self.links = links if links else DocumentLinkCheck(root)
        self.untrusted = UntrustedBlock()

    ############################
    # Internal Helpers Methods #
    ############################

    def _values(self, diff: str, broken: List[str]) -> Dict[str, str]:
        """Write the value of each placeholder of the template.

        Args:
            diff (str): The diff of the ticket's own files.
            broken (List[str]): The broken links of the attempt before.

        Returns:
            Dict[str, str]: The value of each placeholder.
        """
        folder = f"{self.TICKETS_FOLDER}/{self.ticket}"
        self.logger.debug("Wrote the values of %s with %d broken links.", self.ticket, len(broken))
        return {
            "ticket": self.ticket,
            "ticket-file": f"{folder}/TICKET.md",
            "review-file": f"{folder}/REVIEW.md",
            "diff": self.untrusted.neutralise(diff),
            "broken": self.untrusted.neutralise("\n".join(broken)) if broken else self.NONE,
        }

    def _documents(self, answer: ExplanationAnswer) -> Dict[Path, str]:
        """Give each document of an answer its file in the ticket's folder.

        Args:
            answer (ExplanationAnswer): The answer of the explainer.

        Returns:
            Dict[Path, str]: The text of each file, ``EXPLAIN.md`` first.
        """
        folder = self.folder(self.ticket)
        self.logger.debug("Placed the two documents of %s.", self.ticket)
        return {folder / self.EXPLAIN_FILE: answer.explain, folder / self.IMPLEMENTATION_FILE: answer.implementation}

    def _broken(self, documents: Dict[Path, str]) -> List[str]:
        """List the broken links of the documents, one line each.

        Args:
            documents (Dict[Path, str]): The text of each file.

        Returns:
            List[str]: The ``- <file>:<line> <message>`` lines, in the order of the documents.
        """
        lines = [
            f"- {failure.file}:{failure.line} {failure.message}"
            for document, text in documents.items()
            for failure in self.links.broken(text, document)
        ]
        self.logger.debug("Found %d broken links in the documents of %s.", len(lines), self.ticket)
        return lines

    def _write(self, documents: Dict[Path, str]) -> List[Path]:
        """Write the documents, each ending with one newline, and record the event.

        Args:
            documents (Dict[Path, str]): The text of each file.

        Returns:
            List[Path]: The files written, in the order given.
        """
        text_file = TextFile()
        for document, text in documents.items():
            text_file.write(document, text.rstrip("\r\n") + TextFile.LINE_END)
        TicketProgressFile(self.folder(self.ticket)).add_event(self.EVENT)
        self.logger.info("Wrote the %d documents of %s.", len(documents), self.ticket)
        return list(documents)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def explain(self) -> List[Path]:
        """Ask the explainer for both documents and write them once every link resolves.

        Returns:
            List[Path]: The paths of ``EXPLAIN.md`` and ``IMPLEMENTATION.md``.

        Raises:
            SETicketIdInvalid: When the ticket ID is not valid.
            SETicketConfigRefused: When ``harness.yaml`` cannot be used.
            SETicketModuleOff: When the tickets module is off.
            SETicketToolMissing: When there is no AI tool to run with.
            SETicketExplanationNoAnswer: When no attempt gives a valid answer.
            SETicketExplanationLinkBroken: When links still do not resolve after ``ATTEMPTS_MAX`` attempts.
        """
        self.ticket = self.ticket_id(self.ticket)
        config = self.harness()
        template = AppConfigFile().templates(*self.TEMPLATE_OWNER) / self.TEMPLATE_FILE
        diff = await self.diff.text(self.own_files)
        broken: List[str] = []
        answered = False
        for attempt in range(1, self.ATTEMPTS_MAX + 1):
            values = self._values(diff, broken)
            try:
                answer = await self.agent.ask(
                    config, AgentKind.EXPLAINER, self.ticket, template, values, ExplanationAnswer
                )
            except SETicketAgentAnswerInvalid as error:
                self.logger.warning(
                    "The explainer of %s gave no valid answer, attempt %d of %d: %s.",
                    self.ticket,
                    attempt,
                    self.ATTEMPTS_MAX,
                    type(error).__name__,
                )
                broken = []
                continue
            answered = True
            documents = self._documents(answer)
            broken = self._broken(documents)
            if not broken:
                return self._write(documents)
            self.logger.warning(
                "The documents of %s hold %d broken links, attempt %d of %d.",
                self.ticket,
                len(broken),
                attempt,
                self.ATTEMPTS_MAX,
            )
        if answered:
            self.logger.error("The documents of %s still hold broken links.", self.ticket)
            raise SETicketExplanationLinkBroken(
                f"The documents of {self.ticket} hold broken links after {self.ATTEMPTS_MAX} attempts.",
                "Run the command again.",
            )
        self.logger.error("The explainer of %s gave no valid answer.", self.ticket)
        raise SETicketExplanationNoAnswer(
            f"The explainer of {self.ticket} gave no valid answer in {self.ATTEMPTS_MAX} attempts.",
            "Run the command again, and check the AI tool.",
        )
