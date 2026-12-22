from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.module.qa.judge.attempt.attempt import ScriptAttempt
from hscaffold.model.module.qa.judge.enums import RerunOutcome
from hscaffold.model.module.qa.judge.rerun.rerun import ScriptRerun
from hscaffold.model.module.qa.verdict.enums import ScriptStatus
from hscaffold.model.module.qa.verdict.result.result import ScriptResult
from hscaffold.module.qa.verdict.runner.runner import ScriptRunner


class ScriptRerunner:
    """Applies the re-run rule to a failed script (UC-F8-04, BR-F8-02).

    Attributes:
        RETRIES (ClassVar[int]): The default number of replays of a failed script.
        runner (ScriptRunner): The runner that restores the environment and plays the script.
        retries (int): The number of replays.
        logger (Logger): The logger of the re-runner.

    Notes:
        - ``qa.retries`` is Proposed and not read from ``harness.yaml``: ``RETRIES`` stands for it.
    """

    RETRIES: ClassVar[int] = 2

    def __init__(self, runner: ScriptRunner, retries: Optional[int] = None, logger: Optional[Logger] = None) -> None:
        """Create the re-runner.

        Args:
            runner (ScriptRunner): The runner that plays the script.
            retries (Optional[int]): The number of replays, ``RETRIES`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.runner = runner
        self.retries = self.RETRIES if retries is None else retries
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def outcome(self, attempts: Sequence[ScriptAttempt]) -> RerunOutcome:
        """Classify the attempts of a script.

        Args:
            attempts (Sequence[ScriptAttempt]): Every attempt, the first one included.

        Returns:
            RerunOutcome: ``REAL_FAILURE`` when none passed, ``INTERMITTENT`` when the business outcomes differ,
                otherwise ``FLAKY``.
        """
        if not any(attempt.passed for attempt in attempts):
            self.logger.debug("No attempt of the script passed.")
            return RerunOutcome.REAL_FAILURE
        if len({attempt.outcome for attempt in attempts}) > 1:
            self.logger.debug("The attempts of the script gave different business outcomes.")
            return RerunOutcome.INTERMITTENT
        return RerunOutcome.FLAKY

    def result(self, attempts: Sequence[ScriptAttempt]) -> ScriptResult:
        """Build the result of a script from its attempts.

        Args:
            attempts (Sequence[ScriptAttempt]): Every attempt, the first one included.

        Returns:
            ScriptResult: The result, with the sorted union of the evidence.
        """
        passed = [attempt for attempt in attempts if attempt.passed]
        failed_then: Optional[int] = None
        if not passed:
            status = ScriptStatus.FAIL
            failed_then = attempts[-1].failed_then
        elif len(passed) < len(attempts):
            status = ScriptStatus.FLAKY
        else:
            status = ScriptStatus.PASS
        self.logger.debug("The script %s has %d attempts, %d passed.", attempts[0].scenario, len(attempts), len(passed))
        evidence = sorted({path for attempt in attempts for path in attempt.evidence})
        return ScriptResult(
            id=attempts[0].scenario,
            status=status,
            attempts=len(attempts),
            failed_then=failed_then,
            evidence=evidence,
        )

    async def rerun(self, first: ScriptAttempt) -> ScriptRerun:
        """Replay a failed script and classify every attempt.

        Args:
            first (ScriptAttempt): The failed attempt.

        Returns:
            ScriptRerun: The result, the attempts and the outcome.

        Notes:
            - ``SEVerdictRestoreFailed`` from the runner propagates.
        """
        replays: List[ScriptAttempt] = []
        for _ in range(self.retries):
            await self.runner.restore()
            replays.append(await self.runner.play(first.scenario))
        attempts = [first, *replays]
        rerun = ScriptRerun(result=self.result(attempts), attempts=attempts, outcome=self.outcome(attempts))
        self.logger.info("Replayed the script %s %d times: %s.", first.scenario, self.retries, rerun.outcome.value)
        return rerun

    async def reproduce(self, scenario: str) -> Optional[ScriptRerun]:
        """Play a script once, and replay it in full when it fails.

        Args:
            scenario (str): The ID of the scenario.

        Returns:
            Optional[ScriptRerun]: ``None`` when the failure is not reproduced, otherwise the re-run.
        """
        await self.runner.restore()
        attempt = await self.runner.play(scenario)
        if attempt.passed:
            self.logger.info("The script %s passed, the failure is not reproduced.", scenario)
            return None
        self.logger.debug("The script %s failed, replaying it.", scenario)
        return await self.rerun(attempt)
