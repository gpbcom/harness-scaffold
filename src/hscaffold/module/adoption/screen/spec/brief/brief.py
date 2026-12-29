from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional, Sequence

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.brief.render.render import BriefRenderer
from hscaffold.engine.brief.untrusted.untrusted import UntrustedBlock
from hscaffold.model.module.adoption.screen.draft.finding.finding import DraftFinding
from hscaffold.model.module.adoption.screen.found.found import FoundScreen


class DrawingBrief:
    """The brief of the agent that draws the specification of one screen.

    Attributes:
        TEMPLATE (ClassVar[str]): The brief template, below ``conf/templates``.
        ANSWER_KEY (ClassVar[str]): The key of the structured answer that holds the page.
        MARK (ClassVar[str]): The mark of a statement no person has confirmed.
        CODE_SOURCE (ClassVar[str]): The syntax of the source of a statement shown by a line of code.
        SCREENSHOT_SOURCE (ClassVar[str]): The syntax of the source of a statement shown by a screenshot.
        NOTHING (ClassVar[str]): The text of a list that holds nothing.
        STATES_SOURCE (ClassVar[str]): The source named by the untrusted block of the screen states.
        REFUSED_SOURCE (ClassVar[str]): The source named by the untrusted block of the refused statements.
        logger (Logger): The logger of the class.

    Notes:
        - **The brief names files and never copies their contents** (NFR-SEC-02), and it is never logged.
        - **The screen states and the refused statements are outside text** (REQ-T08-09): each sits in an untrusted
          block, its delimiters neutralised.
    """

    TEMPLATE: ClassVar[str] = "adoption/screen/brief.md"
    ANSWER_KEY: ClassVar[str] = "page"
    MARK: ClassVar[str] = "(Proposed)"
    CODE_SOURCE: ClassVar[str] = "Source: `<path>#L<line>`"
    SCREENSHOT_SOURCE: ClassVar[str] = "Source: `<screenshot path>`"
    NOTHING: ClassVar[str] = "none"
    STATES_SOURCE: ClassVar[str] = "screen states"
    REFUSED_SOURCE: ClassVar[str] = "refused statements"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the brief.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def drawing_brief(
        self, screen: FoundScreen, files: Sequence[str], screenshots: Sequence[str], template: str
    ) -> str:
        """Fill the brief template of one screen.

        Args:
            screen (FoundScreen): The screen to draw.
            files (Sequence[str]): The root-relative POSIX paths of the code files the agent reads.
            screenshots (Sequence[str]): The root-relative POSIX paths of the screenshots the agent reads.
            template (str): The text of the screen page template.

        Returns:
            str: The brief.

        Raises:
            SETemplateVariableMissing: When a placeholder has no value.
        """
        values: Dict[str, str] = {
            "route": screen.route,
            "interface": screen.interface,
            "files": "\n".join(files) or self.NOTHING,
            "states": "\n".join(screen.states) or self.NOTHING,
            "screenshots": "\n".join(screenshots) or self.NOTHING,
            "page-template": template.strip(),
            "answer-key": self.ANSWER_KEY,
            "mark": self.MARK,
            "code-source": self.CODE_SOURCE,
            "screenshot-source": self.SCREENSHOT_SOURCE,
        }
        filled = BriefRenderer().fill(AppConfigFile().templates() / self.TEMPLATE, values)
        self.logger.debug("Filled the drawing brief of %s.", screen.route)
        return filled

    def retry_brief(self, brief: str, findings: Sequence[DraftFinding]) -> str:
        """Add the refused statements of a draft to its brief.

        Args:
            brief (str): The brief of the first run.
            findings (Sequence[DraftFinding]): The statements that were refused.

        Returns:
            str: The brief, followed by the untrusted block of one line per finding, or by nothing with no finding.
        """
        lines = "\n".join(f"Line {item.line}: {item.cause.value}: {item.statement}" for item in findings)
        block = f"{UntrustedBlock().wrap(self.REFUSED_SOURCE, lines)}\n" if findings else ""
        self.logger.debug("Added %d findings to the brief.", len(findings))
        return f"{brief}\n{block}"
