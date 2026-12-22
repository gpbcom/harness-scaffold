from __future__ import annotations

import sys
from pathlib import Path
from types import ModuleType
from typing import List, Optional, Sequence, Tuple, Type

import yaml

from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.enums import GitAccountKind
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from hscaffold.module.lifecycle.doctor.team.team import TeamCheck
from tests.extension.registry.throw_away_package import ThrowAwayPackage
from tests.module.lifecycle.doctor.helpers import VERSION
from tests.module.lifecycle.doctor.team.people_host import PeopleHost
from tests.module.lifecycle.echo import EchoAdapter
from tests.module.lifecycle.fixed_lookup import FixedLookup
from tests.module.lifecycle.tty import TtyProbe

SECRET = "ghp_people00000000000000000000000000000"
Person = Tuple[str, str, str, Sequence[str], bool]
ANA: Person = ("ana", "Ana Martin", "ana-martin", ("lead", "developer"), True)
BEN: Person = ("ben", "Ben Ortiz", "ben-ortiz", ("developer",), True)
ACCOUNTS = {
    "ana-martin": GitAccount(login="ana-martin"),
    "ben-ortiz": GitAccount(login="ben-ortiz"),
}


def team_yaml(people: Sequence[Person] = (ANA, BEN), release: str = "lead") -> str:
    """Write the ``team`` section of a harness.yaml, with the roles lead, developer and release-manager."""
    lines = [
        "team:",
        "  roles:",
        "  - name: lead",
        "  - name: developer",
        "  - name: release-manager",
        "  people:",
    ]
    for person_id, name, account, roles, active in people:
        lines += [
            f"  - id: {person_id}",
            f"    name: {name}",
            f"    git-account: {account}",
            f"    roles: [{', '.join(roles)}]",
        ]
        if not active:
            lines.append("    active: false")
    lines += ["  approvers:", "    plan: [lead]", "    push: [lead]", f"    release: [{release}]"]
    return "\n".join(lines) + "\n"


def line_of(text: str, needle: str) -> int:
    """Give the 1-based number of the first line that holds the needle."""
    return next(number for number, line in enumerate(text.splitlines(), start=1) if needle in line)


def a_team(text: str) -> TeamConfig:
    """Build the team configuration of a ``team`` section."""
    return TeamConfig.model_validate(yaml.safe_load(text)["team"])


def a_git_config() -> GitConfig:
    """Build a Git configuration for the stand-in host."""
    return GitConfig.model_validate({"host": "github"})


def a_login(login: str, kind: GitAccountKind = GitAccountKind.PERSON) -> GitAccount:
    """Build an account."""
    return GitAccount(login=login, kind=kind)


def a_check(
    folder: Path, host: Type[PeopleHost], text: Optional[str] = None, home: Optional[Path] = None
) -> Tuple[TeamCheck, PeopleHost, PersonalSettingsFile, str]:
    """Build a team check on a harness.yaml of the folder, with the host and the settings of a home."""
    content = text if text is not None else team_yaml()
    path = folder / "harness.yaml"
    path.write_text(content, encoding="utf-8")
    settings = PersonalSettingsFile(home=home or folder / "home", environment={}, platform="linux")
    adapter = host(a_git_config())
    return TeamCheck(path, a_team(content), adapter, settings), adapter, settings, content


def of_subject(checks: Sequence[DoctorCheck], subject: str) -> List[DoctorCheck]:
    """Keep the lines of one subject."""
    return [check for check in checks if check.subject == subject]


def a_team_doctor(
    roots: ScopeRoots, host: Type[PeopleHost], drift_only: bool = False, git_host: bool = True
) -> Tuple[Doctor, TtyProbe]:
    """Build a doctor on real folders whose Git host is the given stand-in."""
    probe = TtyProbe(interactive=False)
    site = roots.project.parent / "git-site"
    site.mkdir(parents=True, exist_ok=True)
    module = ModuleType(f"doctor_people_host_{id(host)}")
    module.__dict__["Host"] = host
    sys.modules[module.__name__] = module
    ThrowAwayPackage(site, "people-git-host").declare(
        RegistryKind.GIT_HOST.group, "github", f"{module.__name__}:Host"
    ).install()
    lookup = FixedLookup(
        {"claude-code": EchoAdapter((), None, ())},
        roots.project / "templates",
        Registry(contracts=[GitHostAdapter.CONTRACT], paths=[str(site)]),
    )
    doctor = Doctor(
        roots,
        VERSION,
        drift_only=drift_only,
        lookup=lookup,
        console=TerminalConsole(probe=probe),
        git_host=git_host,
    )
    return doctor, probe
