from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.module.qa.bug.bug import BugReport


class BugBody:
    """The title, body and labels of the item that files a bug report (E-F8-04, UC-F8-05 step 4).

    Attributes:
        TITLE (ClassVar[str]): The template of the title.
        TITLE_CHARS_MAX (ClassVar[int]): The most characters of the expected text in the title.
        LABEL_PREFIX (ClassVar[str]): The default prefix of the fingerprint label.
        LEFT_OUT (ClassVar[str]): The note after an evidence link that is not uploaded.
        label_prefix (str): The prefix of the fingerprint label.
        logger (Logger): The logger of the body.
    """

    TITLE: ClassVar[str] = "{fingerprint} {rating} {reference}: {expected}"
    TITLE_CHARS_MAX: ClassVar[int] = 80
    LABEL_PREFIX: ClassVar[str] = "qa-fp-"
    LEFT_OUT: ClassVar[str] = " (left out of the upload: kept locally)"

    def __init__(self, label_prefix: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the renderer.

        Args:
            label_prefix (Optional[str]): The prefix of the fingerprint label, ``LABEL_PREFIX`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.label_prefix = label_prefix if label_prefix is not None else self.LABEL_PREFIX
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def title(self, report: BugReport) -> str:
        """Render the title of the item.

        Args:
            report (BugReport): The report.

        Returns:
            str: The fingerprint, the rating, the first specification reference and the expected text.
        """
        if report.severity is not None:
            rating = report.severity.value
        elif report.impact is not None:
            rating = report.impact.value
        else:
            rating = report.kind.value
        reference = report.spec_refs[0] if report.spec_refs else report.scenario
        lines = report.expected.splitlines()
        expected = (lines[0] if lines else "")[: self.TITLE_CHARS_MAX]
        self.logger.debug("Rendered the title of %s.", report.fingerprint)
        return self.TITLE.format(fingerprint=report.fingerprint, rating=rating, reference=reference, expected=expected)

    def body(self, report: BugReport, left_out: Sequence[str] = ()) -> str:
        """Render the body of the item.

        Args:
            report (BugReport): The report.
            left_out (Sequence[str]): The evidence links that are not uploaded.

        Returns:
            str: The Markdown body, with LF line ends.
        """
        lines: List[str] = ["## Expected", "", report.expected, ""]
        if report.quote:
            lines += [f"> {report.quote}", ""]
        lines += [f"Specification: {', '.join(report.spec_refs)}", ""]
        lines += ["## Actual", "", report.actual, "", f"Persona: {report.persona}", ""]
        if report.intermittent:
            lines += ["Intermittent: yes", ""]
        lines += ["## Steps", ""]
        lines += [f"{number}. {step}" for number, step in enumerate(report.steps, start=1)]
        lines.append("")
        if report.script:
            lines += ["## Script", "", report.script, ""]
        lines += ["## Evidence", ""]
        lines += [f"- {link}{self.LEFT_OUT if link in left_out else ''}" for link in report.evidence]
        lines += ["", "## Rule and scenario", ""]
        lines += [f"Rules: {', '.join(report.rule_refs)}", f"Scenario: {report.scenario}", ""]
        lines += ["## Fingerprint", "", report.fingerprint, ""]
        lines += ["## Replay", "", f"`{report.replay}`", ""]
        self.logger.debug("Rendered the body of %s.", report.fingerprint)
        return "\n".join(lines)

    def labels(self, report: BugReport) -> List[str]:
        """Give the labels of the item.

        Args:
            report (BugReport): The report.

        Returns:
            List[str]: The fingerprint label and the kind.
        """
        return [self.label_prefix + report.fingerprint, report.kind.value]
