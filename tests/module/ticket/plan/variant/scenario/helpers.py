from __future__ import annotations

# Standard library imports
import io
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Dict, Mapping, Optional

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.board.claim.enums import ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.ticket.approval.guard import ApprovalGuard
from hscaffold.module.ticket.plan.approval.gate import PlanApprovalGate
from hscaffold.module.ticket.plan.planning import TicketPlanning
from hscaffold.module.ticket.plan.variant.eligibility.eligibility import PersonalVariantEligibility
from hscaffold.module.ticket.plan.variant.variant import PersonalVariantResolver
from tests.module.ticket.assignee.flow.stand_in_assignee import StandInAssignee
from tests.module.ticket.assignee.helpers import PERSON, ROLES
from tests.module.ticket.assignee.host.stand_in_host import StandInHost
from tests.module.ticket.plan.planning.helpers import (
    HARNESS_YAML,
    PHASE_PAGE,
    SOUND_TICKET,
    adapter,
    an_answer,
    project,
    valid_tasks,
)

PEOPLE = ("ana", "bea")
CLAIMS = {"T0.01": "ana", "T0.02": "bea"}
OVERRIDES = {
    "ana": "Ana wants a rollback step in every plan, marker ana-override-7q.\n",
    "bea": "Bea wants a migration note in every plan, marker bea-override-3k.\n",
}
CHANGED_OVERRIDE = "Ana now wants a feature flag in every plan, marker ana-override-9z.\n"
UNREVIEWED_PACK = "no-code-review"
NOW = datetime(2026, 12, 1, 9, 0, tzinfo=UTC)
PHASES = "docs/specs/00-vision/roadmap/phases"


def a_home(base: Path, person: str, workflow: Optional[str] = None) -> Path:
    """Write the home of a person outside the project, with their settings and their planner addition."""
    home = base / "homes" / f"machine-of-{person}-q7x"
    folder = home / "method-of-their-own"
    override = folder / "agents" / "planner.md"
    override.parent.mkdir(parents=True, exist_ok=True)
    override.write_bytes(OVERRIDES[person].encode("utf-8"))
    method: Dict[str, str] = {"overrides-dir": str(folder)}
    if workflow is not None:
        method["workflow"] = workflow
    path = PersonalSettingsFile(home=home, platform="linux").path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump({"team": {"me": person}, "method": method}), encoding="utf-8")
    return home


def override_of(home: Path) -> Path:
    """Give the planner addition of a home."""
    return home / "method-of-their-own" / "agents" / "planner.md"


def an_unreviewed_pack(home: Path) -> None:
    """Write a personal workflow pack that is the default one without its code review step."""
    packs = AppConfigFile().find("workflow-pack")
    assert isinstance(packs, dict)
    default = packs["default"]
    assert isinstance(default, dict)
    steps = default["steps"]
    assert isinstance(steps, list)
    kept: JsonValue = [step for step in steps if isinstance(step, dict) and step["name"] != "code-review"]
    pack: Dict[str, JsonValue] = {**default, "name": UNREVIEWED_PACK, "steps": kept}
    path = home / "method-of-their-own" / "packs" / f"{UNREVIEWED_PACK}.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(pack, sort_keys=False), encoding="utf-8")


def a_project(base: Path) -> Path:
    """Write the sample project of a team of two, with one claimed ticket each."""
    root = base / "project"
    project(root, None)
    team = "team:\n  people:\n" + "".join(PERSON.format(id=person) for person in PEOPLE) + ROLES
    rows = "".join(
        f"| {ticket} Sample ticket | A sample, as UC-F5-01 says. | `src/sample/` | The sample works. |\n"
        for ticket in CLAIMS
    )
    head = PHASE_PAGE[: PHASE_PAGE.index("| T1.01")]
    graph = {"tickets": {ticket: {"deps": [], "sprint": "S01"} for ticket in CLAIMS}}
    pages = {
        "harness.yaml": HARNESS_YAML + team,
        f"{PHASES}/01-p1-sample.md": head + rows,
        f"{PHASES}/gantt/ticket-graph.json": json.dumps(graph),
    }
    for ticket in CLAIMS:
        pages[f"docs/tickets/{ticket}/TICKET.md"] = SOUND_TICKET.replace("T1.01", ticket)
    for name, text in pages.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    claims = [
        ClaimRecord(
            ticket=ticket,
            person=person,
            verified=ClaimVerification.HOST_CREDENTIAL,
            claimed_at=NOW,
            last_activity_at=NOW,
        )
        for ticket, person in CLAIMS.items()
    ]
    ClaimFile(root).write(ClaimRegister(claims=claims))
    return root


def a_resolver(root: Path, home: Path, environment: Optional[Mapping[str, str]] = None) -> PersonalVariantResolver:
    """Build the resolver of the person whose home is given, on a machine with the given environment."""
    settings = PersonalSettingsFile(home=home, platform="linux")
    eligibility = PersonalVariantEligibility(
        root, settings=settings, environment=environment if environment is not None else {}
    )
    return PersonalVariantResolver(root, settings=settings, eligibility=eligibility, home=home)


def a_console() -> TerminalConsole:
    """Build a plain console that nobody can answer, in an environment that is no agent's."""
    probe = ModeProbe(environment={"NO_COLOR": "1"}, stdout=io.StringIO(), stdin=io.StringIO(""), non_interactive=True)
    return TerminalConsole(probe=probe)


def a_planning(
    root: Path, home: Path, log_name: str, environment: Optional[Mapping[str, str]] = None
) -> TicketPlanning:
    """Build the planning flow of one person, whose assignee check lets every ticket pass."""
    return TicketPlanning(
        root,
        console=a_console(),
        adapter=adapter(root, log_name, [an_answer(valid_tasks())]),
        assignee=StandInAssignee(root),
        variants=a_resolver(root, home, environment),
    )


def a_gate(root: Path, home: Path, person: str) -> PlanApprovalGate:
    """Build the approval gate of one person, whose verified account is their own."""
    console = a_console()
    config = HarnessConfigFile().load(root / "harness.yaml")
    guard = ApprovalGuard(root, config, console, adapter=StandInHost(person))
    return PlanApprovalGate(root, console=console, guard=guard, variants=a_resolver(root, home))


def shared_files(root: Path) -> Dict[str, bytes]:
    """Read every file of the project by relative path, but the tickets' folders and the untracked Git folder.

    Notes:
        The Git folder holds the claims file and the log of the calls of the AI tool, which are never shared.
    """
    found: Dict[str, bytes] = {}
    for path in root.rglob("*"):
        relative = path.relative_to(root)
        if path.is_file() and relative.parts[0] != ".git" and relative.parts[:2] != ("docs", "tickets"):
            found[relative.as_posix()] = path.read_bytes()
    return found
