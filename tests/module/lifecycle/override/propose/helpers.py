"""A project with a bare origin, a person's method folder, step records and a company repository."""

from __future__ import annotations

# Standard library imports
import hashlib
import subprocess
from asyncio import run
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Callable, List, Optional, Tuple

# Third-party imports
import yaml

# First-party imports
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.shaping.shaping import StepShaping
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.module.lifecycle.override.enums import OverrideLevel
from hscaffold.module.lifecycle.override.propose.propose import OverrideProposer
from hscaffold.module.lifecycle.override.source.source import OverrideSource
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.company.helpers import a_console, a_project, install_pack, publish
from tests.module.lifecycle.override.propose.fake.host import StandInHost
from tests.module.lifecycle.tty import TtyProbe

BRIEF = "Review tersely.\n"
BRIEF_NAME = "agents/reviewer.md"
TARGET = ".hscaffold/overrides/agent/reviewer.md"
START = datetime(2026, 12, 1, 9, 0, tzinfo=UTC)
SHAPED = ("T1.01", "T1.02", "T1.03")
OTHERS = ("T1.04", "T1.06")
OUTSIDE = "T1.05"
TICKET_CONTENT = "Confidential title of a ticket"


def git(folder: Path, *arguments: str) -> str:
    done = subprocess.run(["git", *arguments], cwd=folder, check=True, capture_output=True, text=True, encoding="utf-8")
    return done.stdout


def branches(repository: Path) -> List[str]:
    return git(repository, "for-each-ref", "--format=%(refname:short)", "refs/heads").split()


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def a_branch_name(text: str = BRIEF, name: str = "reviewer") -> str:
    return f"feature/override-{name}-{digest(text)[:8]}"


def a_company(tmp_path: Path, source: LocalSource, locked: Optional[List[str]] = None) -> LocalSource:
    """Publish a company configuration in a bare repository whose default branch is ``develop``."""
    settings = yaml.safe_dump({"release": {"artefacts-dir": "dist"}, "locked": locked or []})
    publish(source, "1.0.0", settings=settings)
    bare = tmp_path / "company.git"
    git(tmp_path, "clone", "--quiet", "--bare", str(source.folder), str(bare))
    git(bare, "branch", "develop", "main")
    git(bare, "symbolic-ref", "HEAD", "refs/heads/develop")
    return LocalSource(bare)


def a_repository(tmp_path: Path, company: Optional[LocalSource] = None) -> Path:
    """Make a project on ``develop``, pushed to a bare ``origin``, that may extend a company configuration."""
    root = tmp_path / "acme-api"
    if company is None:
        a_project(root)
    else:
        a_project(root, f"{company.url}@1.0.0")
        install_pack(root, company, PackKind.COMPANY)
    (root / ".gitignore").write_text(".hscaffold/packs/\n", encoding="utf-8")
    git(tmp_path, "init", "--quiet", "--bare", "-b", "develop", "origin.git")
    git(root, "init", "--quiet", "-b", "develop")
    git(root, "add", "--all")
    git(root, "commit", "--quiet", "-m", "Start")
    git(root, "remote", "add", "origin", str(tmp_path / "origin.git"))
    git(root, "push", "--quiet", "origin", "develop")
    git(root, "fetch", "--quiet", "origin")
    return root


def a_home(tmp_path: Path) -> Path:
    """Make a home whose personal settings name its method folder."""
    home = tmp_path / "home"
    settings = PersonalSettingsFile(home=home, environment={}).path()
    settings.parent.mkdir(parents=True, exist_ok=True)
    settings.write_text(yaml.safe_dump({"method": {"overrides-dir": str(home / "method")}}), encoding="utf-8")
    return home


def a_personal_file(home: Path, name: str = BRIEF_NAME, text: str = BRIEF) -> Path:
    path = home / "method" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    return path


def a_project_override(root: Path, name: str, text: str) -> Path:
    path = root / ".hscaffold" / "overrides" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    git(root, "add", "--all")
    git(root, "commit", "--quiet", "-m", f"Override {name}")
    git(root, "push", "--quiet", "origin", "develop")
    return path


def a_step_record(root: Path, ticket: str, started: datetime, duration_s: int, shaped_by: Optional[str] = None) -> None:
    """Record one ended step of a ticket, shaped by the override of a content when it is given."""
    moment = [started]
    folder = root / "docs" / "tickets" / ticket
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "TICKET.md").write_text(f"# {TICKET_CONTENT}\n", encoding="utf-8")
    recorder = JournalRecorder(root / ".git", ticket, clock=lambda: moment[0])
    recorder.begin(["src/a.py"], [{"id": "K01", "title": "One", "brief": TICKET_CONTENT}])
    recorder.task_started("K01")
    moment[0] = started + timedelta(seconds=duration_s)
    inputs = []
    if shaped_by is not None:
        inputs = [{"kind": "personal-variant", "path": BRIEF_NAME, "hash": f"sha256:{digest(shaped_by)}"}]
    recorder.task_ended(
        "K01",
        JournalTaskState.HANDED_OFF,
        handoff="pending/K01.patch",
        shaping=StepShaping.model_validate({"inputs": inputs}),
    )


def step_records(root: Path, text: str = BRIEF) -> None:
    """Record three shaped tickets, two others of the same period and one of a later period."""
    for index, ticket in enumerate(SHAPED):
        a_step_record(root, ticket, START + timedelta(minutes=10 * index), 300, text)
    for index, ticket in enumerate(OTHERS):
        a_step_record(root, ticket, START + timedelta(minutes=2 + 10 * index), 420)
    a_step_record(root, OUTSIDE, START + timedelta(days=3), 999)


def hosts_into(built: List[StandInHost], fail_on: Optional[str] = None) -> Callable[[Path], GitHostAdapter]:
    def build(folder: Path) -> GitHostAdapter:
        host = StandInHost(folder, fail_on)
        built.append(host)
        return host

    return build


def pull_requests(built: List[StandInHost]) -> List[Tuple[str, str, str, str]]:
    return [opened for host in built for opened in host.opened]


def printed(probe: TtyProbe) -> str:
    """Give the output with its wrapping undone."""
    return " ".join(probe.output.getvalue().split())


def propose(
    root: Path,
    home: Path,
    path: Path,
    level: OverrideLevel,
    built: List[StandInHost],
    dry_run: bool = False,
    yes: bool = False,
    answers: str = "",
    interactive: bool = True,
    fail_on: Optional[str] = None,
) -> Tuple[ExitCode, TtyProbe]:
    console, probe = a_console(answers, interactive)
    proposer = OverrideProposer(
        root,
        console=console,
        source=OverrideSource(root, settings=PersonalSettingsFile(home=home, environment={})),
        hosts=hosts_into(built, fail_on),
    )
    return run(proposer.propose(path, level, dry_run=dry_run, yes=yes)), probe
