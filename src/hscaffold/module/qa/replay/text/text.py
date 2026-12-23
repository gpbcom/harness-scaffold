from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, cast

# First-party imports
from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.bug.replay.enums import ReplayOutcome
from hscaffold.model.module.qa.bug.replay.replay import BugReplay
from hscaffold.model.module.qa.scenario.scenario import QaScenario


class ReplayText:
    """The result lines a replay of a finding prints (UC-F8-06).

    Attributes:
        LOCAL (ClassVar[str]): The warning of a replay played outside the isolated runner, printed before the play.
        DEGRADED (ClassVar[str]): The label of a replay run without a test-environment contract.
        QUARANTINED (ClassVar[str]): The label of a quarantined script, naming its ``scenario``.
        REPRODUCED (ClassVar[str]): The result of a reproduced finding, naming its ``fingerprint`` and ``build``.
        NOT_REPRODUCED (ClassVar[str]): The result of a passing replay, naming its ``build``.
        FAILED_THEN (ClassVar[str]): The failed then line, given as ``line``.
        FAILED_INDEX (ClassVar[str]): The failed then line named by its ``index``, when the scenario no longer has it.
        QUOTE (ClassVar[str]): The quotation of the specification, with its ``refs`` and ``quote``.
        EVIDENCE (ClassVar[str]): One piece of evidence, given as ``path``.
        logger (Logger): The logger of the text.

    Notes:
        - The lines hold no date, absolute path or colour code, so they are the same on Windows, macOS and Linux
          (NFR-PLAT-01).
        - The outcome is read from the replay, which its script decided (BR-F8-02).
        - **No line is logged**, only how many there are.
    """

    LOCAL: ClassVar[str] = "Warning: the script runs on this machine, outside the isolated runner."
    DEGRADED: ClassVar[str] = "Degraded: no test-environment contract, the script ran against a fresh data set."
    QUARANTINED: ClassVar[str] = "Quarantined: the script of {scenario} is quarantined, no verdict is recorded."
    REPRODUCED: ClassVar[str] = "Reproduced {fingerprint} on build {build}."
    NOT_REPRODUCED: ClassVar[str] = "Not reproduced on this build: {build}."
    FAILED_THEN: ClassVar[str] = "Failed: {line}"
    FAILED_INDEX: ClassVar[str] = "Failed: then line {index}."
    QUOTE: ClassVar[str] = 'Specification ({refs}): "{quote}"'
    EVIDENCE: ClassVar[str] = "Evidence: {path}"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the writer of the result lines.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def lines(self, report: BugReport, scenario: QaScenario, replay: BugReplay, quarantined: bool) -> List[str]:
        """Give the lines of one replay: its labels, its result, then its evidence paths in sorted order.

        Args:
            report (BugReport): The report of the finding.
            scenario (QaScenario): The scenario of the finding.
            replay (BugReplay): The replay to describe.
            quarantined (bool): Whether the script of the scenario is quarantined.

        Returns:
            List[str]: The lines, in the order they are printed.
        """
        lines: List[str] = []
        if replay.degraded:
            lines.append(self.DEGRADED)
        if quarantined:
            lines.append(self.QUARANTINED.format(scenario=scenario.id))
        match replay.outcome:
            case ReplayOutcome.REPRODUCED:
                lines.append(self.REPRODUCED.format(fingerprint=report.fingerprint, build=replay.build))
                index = cast(int, replay.failed_then)
                if index < len(scenario.then):
                    lines.append(self.FAILED_THEN.format(line=scenario.then[index]))
                else:
                    lines.append(self.FAILED_INDEX.format(index=index))
                if report.quote:
                    lines.append(self.QUOTE.format(refs=", ".join(report.spec_refs), quote=report.quote))
            case ReplayOutcome.NOT_REPRODUCED:
                lines.append(self.NOT_REPRODUCED.format(build=replay.build))
        lines.extend(self.EVIDENCE.format(path=path) for path in sorted(replay.evidence))
        self.logger.debug("Wrote %d result lines of a replay.", len(lines))
        return lines
