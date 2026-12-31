from __future__ import annotations

import asyncio
import subprocess
from typing import Dict, Optional

import pytest

from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.exception import (
    SELifecycleAccountMismatch,
    SELifecyclePersonUnknown,
    SELifecycleTeamMissing,
)
from hscaffold.module.lifecycle.whoami.whoami import Whoami
from tests.module.lifecycle.identity.team_host import TeamHost
from tests.module.lifecycle.whoami.helpers import (
    ANA,
    BOB,
    CLEO,
    a_whoami,
    hosted_lookup,
    plain_lookup,
    stated,
    team_yaml,
    write_project,
)


class TestStatement:
    def test_set_records_the_person_and_shows_their_id_name_and_roles(self, roots: ScopeRoots) -> None:
        write_project(roots.project)
        whoami, probe = a_whoami(roots, plain_lookup(roots))
        assert asyncio.run(whoami.whoami("ana")) == ExitCode.SUCCESS
        assert stated(roots) == "ana"
        for shown in ("ana", "Ana Martin", "lead", "developer"):
            assert shown in probe.output.getvalue()

    def test_set_can_correct_the_person_recorded(self, roots: ScopeRoots) -> None:
        write_project(roots.project)
        asyncio.run(a_whoami(roots, plain_lookup(roots))[0].whoami("ana"))
        assert asyncio.run(a_whoami(roots, plain_lookup(roots))[0].whoami("bob")) == ExitCode.SUCCESS
        assert stated(roots) == "bob"

    def test_the_same_person_is_recorded_again_without_a_fault(self, roots: ScopeRoots) -> None:
        write_project(roots.project)
        asyncio.run(a_whoami(roots, plain_lookup(roots))[0].whoami("ana"))
        assert asyncio.run(a_whoami(roots, plain_lookup(roots))[0].whoami("ana")) == ExitCode.SUCCESS
        assert stated(roots) == "ana"

    def test_a_later_run_with_no_handle_shows_the_person_recorded(self, roots: ScopeRoots) -> None:
        write_project(roots.project)
        asyncio.run(a_whoami(roots, plain_lookup(roots))[0].whoami("bob"))
        whoami, probe = a_whoami(roots, plain_lookup(roots))
        assert asyncio.run(whoami.whoami()) == ExitCode.SUCCESS
        assert "Bob Stone" in probe.output.getvalue()
        assert Whoami.QUESTION not in probe.output.getvalue()

    def test_with_no_terminal_nothing_is_asked_and_the_next_step_is_named(self, roots: ScopeRoots) -> None:
        write_project(roots.project)
        whoami, probe = a_whoami(roots, plain_lookup(roots), answers="ana\n", interactive=False)
        assert asyncio.run(whoami.whoami()) == ExitCode.FAILURE
        assert "hscaffold whoami --set" in probe.output.getvalue()
        assert Whoami.QUESTION not in probe.output.getvalue()
        assert stated(roots) is None

    @pytest.mark.parametrize("handle", ["zed", "ANA", "cleo"])
    def test_a_handle_that_is_no_active_person_is_refused_and_the_ids_are_listed(
        self, roots: ScopeRoots, handle: str
    ) -> None:
        write_project(roots.project, team_yaml(ANA, BOB, CLEO))
        with pytest.raises(SELifecyclePersonUnknown) as refused:
            asyncio.run(a_whoami(roots, plain_lookup(roots))[0].whoami(handle))
        assert refused.value.exit_code == ExitCode.USAGE
        assert "ana" in refused.value.action
        assert "bob" in refused.value.action
        assert stated(roots) is None

    def test_a_refused_handle_leaves_the_person_recorded_before(self, roots: ScopeRoots) -> None:
        write_project(roots.project)
        asyncio.run(a_whoami(roots, plain_lookup(roots))[0].whoami("ana"))
        with pytest.raises(SELifecyclePersonUnknown):
            asyncio.run(a_whoami(roots, plain_lookup(roots))[0].whoami("zed"))
        assert stated(roots) == "ana"

    @pytest.mark.parametrize("handle", [None, "ana"])
    def test_a_harness_yaml_with_no_team_is_refused(self, roots: ScopeRoots, handle: Optional[str]) -> None:
        write_project(roots.project, team="")
        with pytest.raises(SELifecycleTeamMissing) as refused:
            asyncio.run(a_whoami(roots, plain_lookup(roots))[0].whoami(handle))
        assert refused.value.exit_code == ExitCode.USAGE
        assert stated(roots) is None

    def test_the_harness_yaml_never_changes(self, roots: ScopeRoots) -> None:
        text = write_project(roots.project)
        asyncio.run(a_whoami(roots, plain_lookup(roots))[0].whoami("ana"))
        asyncio.run(a_whoami(roots, plain_lookup(roots))[0].whoami("bob"))
        asyncio.run(a_whoami(roots, plain_lookup(roots))[0].whoami())
        assert (roots.project / "harness.yaml").read_text(encoding="utf-8") == text

    def test_the_git_user_of_the_clone_appears_nowhere(self, roots: ScopeRoots) -> None:
        write_project(roots.project)
        git = ["git", "-C", str(roots.project)]
        subprocess.run([*git, "init", "-q"], check=True)
        subprocess.run([*git, "config", "user.name", "Mallory Quill"], check=True)
        subprocess.run([*git, "config", "user.email", "mallory@elsewhere.example"], check=True)
        before, probe = a_whoami(roots, plain_lookup(roots))
        assert asyncio.run(before.whoami()) == ExitCode.FAILURE
        asyncio.run(a_whoami(roots, plain_lookup(roots))[0].whoami("bob"))
        after, shown = a_whoami(roots, plain_lookup(roots))
        assert asyncio.run(after.whoami()) == ExitCode.SUCCESS
        everything = probe.output.getvalue() + shown.output.getvalue()
        settings = PersonalSettingsFile(home=roots.home).path().read_text(encoding="utf-8")
        for name in ("Mallory", "mallory"):
            assert name not in everything
            assert name not in settings

    def test_on_a_host_with_accounts_the_verified_person_is_shown_and_recorded(
        self, roots: ScopeRoots, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        write_project(roots.project, host="github")
        host = TeamHost.holding(GitAccount.model_validate({"login": "bob-stone"}))
        whoami, probe = a_whoami(roots, hosted_lookup(roots, host, monkeypatch))
        assert asyncio.run(whoami.whoami()) == ExitCode.SUCCESS
        assert "Bob Stone" in probe.output.getvalue()
        assert stated(roots) == "bob"

    def test_on_a_host_with_accounts_nothing_is_asked(self, roots: ScopeRoots, monkeypatch: pytest.MonkeyPatch) -> None:
        write_project(roots.project, host="github")
        host = TeamHost.holding(GitAccount.model_validate({"login": "bob-stone"}))
        whoami, probe = a_whoami(roots, hosted_lookup(roots, host, monkeypatch), answers="ana\n", interactive=True)
        asyncio.run(whoami.whoami())
        assert Whoami.QUESTION not in probe.output.getvalue()
        assert stated(roots) == "bob"

    def test_on_a_host_with_accounts_set_with_the_verified_person_is_accepted(
        self, roots: ScopeRoots, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        write_project(roots.project, host="github")
        host = TeamHost.holding(GitAccount.model_validate({"login": "ana-martin"}))
        assert (
            asyncio.run(a_whoami(roots, hosted_lookup(roots, host, monkeypatch))[0].whoami("ana")) == ExitCode.SUCCESS
        )
        assert stated(roots) == "ana"

    def test_on_a_host_with_accounts_set_with_another_person_is_refused(
        self, roots: ScopeRoots, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        write_project(roots.project, host="github")
        host = TeamHost.holding(GitAccount.model_validate({"login": "ana-martin"}))
        with pytest.raises(SELifecycleAccountMismatch) as refused:
            asyncio.run(a_whoami(roots, hosted_lookup(roots, host, monkeypatch))[0].whoami("bob"))
        assert refused.value.exit_code == ExitCode.USAGE
        for named in ("ana-martin", "ana", "bob"):
            assert named in refused.value.cause
        assert stated(roots) is None

    def test_on_a_host_that_cannot_verify_set_is_refused(
        self, roots: ScopeRoots, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        write_project(roots.project, host="github")
        degradation = Degradation(operation="current_account", reason="Cannot tell.", instead="Ask.")
        host = TeamHost.holding(degradation)
        with pytest.raises(SELifecycleAccountMismatch):
            asyncio.run(a_whoami(roots, hosted_lookup(roots, host, monkeypatch))[0].whoami("ana"))
        assert stated(roots) is None

    @pytest.mark.parametrize(
        "account",
        [{"login": "stranger"}, {"login": "ana-martin", "kind": "automation"}, {"login": "cleo-lee"}],
        ids=["unknown", "automation", "left"],
    )
    def test_an_account_of_no_person_fails_and_records_nothing(
        self, roots: ScopeRoots, monkeypatch: pytest.MonkeyPatch, account: Dict[str, str]
    ) -> None:
        write_project(roots.project, team_yaml(ANA, BOB, CLEO), host="github")
        host = TeamHost.holding(GitAccount.model_validate(account))
        whoami, probe = a_whoami(roots, hosted_lookup(roots, host, monkeypatch))
        assert asyncio.run(whoami.whoami()) == ExitCode.FAILURE
        assert probe.output.getvalue() != ""
        assert stated(roots) is None
