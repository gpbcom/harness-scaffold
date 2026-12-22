from __future__ import annotations

import sys
from pathlib import Path
from types import ModuleType
from typing import Optional, Tuple, Type

import pytest

from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.whoami.whoami import Whoami
from tests.extension.registry.throw_away_package import ThrowAwayPackage
from tests.module.lifecycle.doctor.helpers import HARNESS_YAML
from tests.module.lifecycle.fixed_lookup import FixedLookup
from tests.module.lifecycle.tty import TtyProbe

ANA = "  - id: ana\n    name: Ana Martin\n    git-account: ana-martin\n    roles:\n    - lead\n    - developer\n"
BOB = "  - id: bob\n    name: Bob Stone\n    git-account: bob-stone\n    roles:\n    - developer\n"
CLEO = "  - id: cleo\n    name: Cleo Lee\n    git-account: cleo-lee\n    roles:\n    - developer\n    active: false\n"
TEAM_TAIL = (
    "  roles:\n  - name: lead\n  - name: developer\n"
    "  approvers:\n    plan:\n    - lead\n    push:\n    - lead\n    release:\n    - lead\n"
)


def team_yaml(*people: str) -> str:
    """Write the team section of a harness.yaml from the blocks of its people."""
    return "team:\n  people:\n" + "".join(people) + TEAM_TAIL


def write_project(project: Path, team: Optional[str] = None, host: str = "plain") -> str:
    """Write the harness.yaml of a project on a host, with two people unless another team is given."""
    text = HARNESS_YAML.replace("host: github", f"host: {host}") + (team if team is not None else team_yaml(ANA, BOB))
    (project / "harness.yaml").write_text(text, encoding="utf-8")
    return text


def plain_lookup(roots: ScopeRoots) -> AdapterLookup:
    """Give a lookup of the real adapters, whose plain Git host reads the folder it runs in."""
    return FixedLookup({}, roots.project / "templates")


def hosted_lookup(roots: ScopeRoots, host: Type[GitHostAdapter], monkeypatch: pytest.MonkeyPatch) -> AdapterLookup:
    """Give a lookup whose registry holds the stand-in host class under the name github."""
    site = roots.project.parent / "git-site"
    site.mkdir(parents=True, exist_ok=True)
    module = ModuleType("whoami_team_host")
    module.__dict__["Host"] = host
    monkeypatch.setitem(sys.modules, module.__name__, module)
    ThrowAwayPackage(site, "whoami-team-host").declare(
        RegistryKind.GIT_HOST.group, "github", "whoami_team_host:Host"
    ).install()
    registry = Registry(contracts=[GitHostAdapter.CONTRACT], paths=[str(site)])
    return FixedLookup({}, roots.project / "templates", registry)


def a_whoami(
    roots: ScopeRoots, lookup: AdapterLookup, answers: str = "", interactive: bool = False
) -> Tuple[Whoami, TtyProbe]:
    """Build the flow on real folders, a lookup and a console over a probe that answers what it is told."""
    probe = TtyProbe(answers, interactive)
    return Whoami(roots, lookup=lookup, console=TerminalConsole(probe=probe)), probe


def stated(roots: ScopeRoots) -> Optional[str]:
    """Read the id the personal settings of the test's home hold."""
    return PersonalSettingsFile(home=roots.home).read().team.me
