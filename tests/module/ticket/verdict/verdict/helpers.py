from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional, Sequence

# First-party imports
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.model.module.ticket.done.failure.failure import DoneFailure
from hscaffold.model.module.ticket.done.report.report import DoneReport
from hscaffold.model.module.ticket.done.verdict.verdict import DoneVerdict
from hscaffold.model.module.ticket.verdict.record.record import VerdictRecord
from hscaffold.module.ticket.verdict.record.record import VerdictRecordBuilder
from hscaffold.module.ticket.verdict.verdict import VerdictFile
from tests.module.ticket.plan.helpers import a_task

TICKET = "T1.01"
EXTRA_CHECKS = 20
UNOWNED = "docs/unowned.md"
EVIDENCE_FOLDER = f"docs/tickets/{TICKET}/tests-evidences"


def a_failure(file: Optional[str], line: Optional[int], message: str) -> DoneFailure:
    """Build one failure."""
    return DoneFailure(file=file, line=line, message=message)


def a_failed(name: str, failures: Sequence[DoneFailure]) -> DoneVerdict:
    """Build a check that failed with exit code 1, with its evidence file."""
    return DoneVerdict(
        name=name,
        status=DoneStatus.FAILED,
        exit_code=1,
        evidence=f"{name}.txt",
        failures=list(failures),
    )


def sample_verdicts() -> List[DoneVerdict]:
    """Give the checks of the sample run.

    A merge that passed, a lint, a type check and a test run that failed (the last with no failure named), a check
    that is not applicable, a build that timed out (failed, no exit code, an evidence name) and twenty more failing
    checks, so that the verdict is longer than a default page.
    """
    verdicts = [
        DoneVerdict(name="merge", status=DoneStatus.PASSED, exit_code=0),
        a_failed(
            "python-lint",
            [
                a_failure("src/pkg/a.py", 3, "E501 line too long"),
                a_failure("pyproject.toml", None, "Missing the lint section"),
                a_failure("src/pkg/b.py", 9, "F401 unused import"),
            ],
        ),
        a_failed(
            "python-typecheck",
            [a_failure("src/pkg/b.py", 7, "Incompatible return"), a_failure(UNOWNED, None, "Not typed")],
        ),
        a_failed("python-test", []),
        DoneVerdict(name="typescript", status=DoneStatus.NOT_APPLICABLE, reason="No TypeScript file changed."),
        DoneVerdict(name="build", status=DoneStatus.FAILED, exit_code=None, evidence="build.txt"),
    ]
    for number in range(1, EXTRA_CHECKS + 1):
        verdicts.append(a_failed(f"extra-{number:02d}", [a_failure("tests/test_a.py", number, f"Failure {number}")]))
    return verdicts


def sample_report() -> DoneReport:
    """Give the done report of the sample run."""
    return DoneReport(ticket=TICKET, base="origin/develop", changed=["src/pkg/a.py"], verdicts=sample_verdicts())


def sample_commands() -> Dict[str, List[str]]:
    """Give the command of each check of the sample run but the merge's, which has none."""
    return {verdict.name: ["tool", verdict.name, "--check"] for verdict in sample_verdicts() if verdict.name != "merge"}


def sample_outputs() -> Dict[str, str]:
    """Give the output path of each check that has an evidence file."""
    return {
        verdict.name: f"{EVIDENCE_FOLDER}/{verdict.evidence}"
        for verdict in sample_verdicts()
        if verdict.evidence is not None
    }


def sample_record() -> VerdictRecord:
    """Build the verdict record of the sample run."""
    return VerdictRecordBuilder().build(sample_report(), sample_commands(), sample_outputs())


def sample_tasks() -> List[PlanTask]:
    """Give the plan tasks that own the files of the sample run, the root ``pyproject.toml`` among them."""
    return [
        a_task("K01", files=["src/pkg/a.py"]),
        a_task("K02", files=["src/pkg/b.py"]),
        a_task("K03", files=["pyproject.toml"]),
        a_task("K04", files=["tests/test_a.py"]),
    ]


def a_file(tmp_path: Path) -> VerdictFile:
    """Build the verdict file of the sample ticket in a Git directory of the temporary folder."""
    return VerdictFile(tmp_path / ".git", TICKET)


def a_written_file(tmp_path: Path) -> VerdictFile:
    """Build the verdict file and write the sample record to it."""
    file = a_file(tmp_path)
    file.write(sample_record())
    return file
