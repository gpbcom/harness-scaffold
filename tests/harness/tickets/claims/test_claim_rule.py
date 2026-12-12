from __future__ import annotations

# Standard library imports
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.tickets.claims.claim_rule import ClaimRule

GH_SCRIPT = """#!{python}
import json
import sys

state_file = {state!r}
log_file = {log!r}
args = sys.argv[1:]
with open(log_file, "a", encoding="utf-8") as log:
    log.write(" ".join(args) + "\\n")
with open(state_file, encoding="utf-8") as handle:
    state = json.load(handle)
repo = "owner/name"
if args == ["api", "user", "--jq", ".login"]:
    if state["login"] is None:
        sys.exit(1)
    print(state["login"])
elif args == ["api", "repos/" + repo + "/issues/4", "--jq", ".assignees[].login"]:
    if state["assignees"] is None:
        sys.exit(1)
    for login in state["assignees"]:
        print(login)
elif args[:3] == ["api", "-X", "POST"] and args[3] == "repos/" + repo + "/issues/4/assignees":
    if state["post_fails"]:
        sys.exit(1)
    state["assignees"].append(args[5].split("=", 1)[1])
    with open(state_file, "w", encoding="utf-8") as handle:
        json.dump(state, handle)
else:
    sys.exit(2)
"""

TICKET = "T9.01"


class TestClaimRule:
    def prepare(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        login: Optional[str] = "me",
        assignees: Optional[List[str]] = None,
        post_fails: bool = False,
        issue: bool = True,
    ) -> Path:
        main = tmp_path / "main"
        (main / ".claude").mkdir(parents=True)
        issues: Dict[str, Dict[str, int]] = {TICKET: {"number": 4}} if issue else {}
        (main / ".claude" / "github.json").write_text(
            json.dumps({"repo": "owner/name", "issues": issues}), encoding="utf-8"
        )
        state = tmp_path / "state.json"
        state.write_text(
            json.dumps({"login": login, "assignees": assignees, "post_fails": post_fails}),
            encoding="utf-8",
        )
        log = tmp_path / "calls.log"
        log.write_text("", encoding="utf-8")
        binary = tmp_path / "bin"
        binary.mkdir()
        gh = binary / "gh"
        gh.write_text(GH_SCRIPT.format(python=sys.executable, state=str(state), log=str(log)), encoding="utf-8")
        gh.chmod(0o755)
        monkeypatch.setenv("PATH", f"{binary}{os.pathsep}{os.environ['PATH']}")
        return main

    def calls(self, tmp_path: Path) -> List[str]:
        return (tmp_path / "calls.log").read_text(encoding="utf-8").splitlines()

    def posts(self, tmp_path: Path) -> List[str]:
        return [call for call in self.calls(tmp_path) if "POST" in call]

    def test_an_unassigned_ticket_not_confirmed_is_proposed_and_never_assigned(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = self.prepare(tmp_path, monkeypatch, assignees=[])
        rule = ClaimRule()
        claim = rule.claim(main, TICKET, confirmed=False)
        assert not claim.may_start
        assert self.posts(tmp_path) == []
        assert rule.message(claim, confirmed=False) == (
            f"❓ {TICKET} will be assigned to you (@me). "
            f"Nothing starts until you confirm: call the tickets-claim skill with --ticket {TICKET} --yes."
        )

    def test_an_unassigned_ticket_confirmed_is_assigned_with_one_post(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = self.prepare(tmp_path, monkeypatch, assignees=[])
        rule = ClaimRule()
        claim = rule.claim(main, TICKET, confirmed=True)
        assert claim.may_start
        assert claim.assignees == ("me",)
        assert self.posts(tmp_path) == ["api -X POST repos/owner/name/issues/4/assignees -f assignees[]=me"]
        assert rule.message(claim, confirmed=True) == (
            f"✅ {TICKET} is assigned to you (@me) on the tracker: it may start."
        )

    @pytest.mark.parametrize("confirmed", [True, False])
    def test_a_ticket_already_mine_may_start_without_any_post(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, confirmed: bool
    ) -> None:
        main = self.prepare(tmp_path, monkeypatch, assignees=["me"])
        rule = ClaimRule()
        claim = rule.claim(main, TICKET, confirmed=confirmed)
        assert claim.may_start
        assert self.posts(tmp_path) == []
        assert rule.message(claim, confirmed=confirmed) == (
            f"✅ {TICKET} is assigned to you (@me) on the tracker: it may start."
        )

    @pytest.mark.parametrize("confirmed", [True, False])
    def test_a_ticket_assigned_to_someone_else_is_left_to_them(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, confirmed: bool
    ) -> None:
        main = self.prepare(tmp_path, monkeypatch, assignees=["other"])
        rule = ClaimRule()
        claim = rule.claim(main, TICKET, confirmed=confirmed)
        assert not claim.may_start
        assert self.posts(tmp_path) == []
        assert rule.message(claim, confirmed=confirmed) == (
            f"✋ {TICKET} is assigned to @other. "
            "Leave it to them (recommended): it is not taken over, and nothing starts. "
            "Only the assignee or the team lead reassigns it."
        )

    def test_an_unverifiable_account_is_refused_whatever_the_git_identity(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = self.prepare(tmp_path, monkeypatch, login=None, assignees=[])
        monkeypatch.setenv("GIT_AUTHOR_NAME", "gitperson")
        monkeypatch.setenv("GIT_COMMITTER_NAME", "gitperson")
        monkeypatch.setenv("GIT_AUTHOR_EMAIL", "gitperson@example.com")
        rule = ClaimRule()
        claim = rule.claim(main, TICKET, confirmed=True)
        message = rule.message(claim, confirmed=True)
        assert not claim.may_start
        assert self.posts(tmp_path) == []
        assert message == (
            "❌ Your account cannot be verified (gh api user failed): "
            f"log in with gh auth login, then claim {TICKET} again. "
            "Nothing starts, and the assignee is never read from git config."
        )
        assert "gitperson" not in message

    def test_a_ticket_without_an_issue_cannot_start(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        main = self.prepare(tmp_path, monkeypatch, assignees=[], issue=False)
        rule = ClaimRule()
        claim = rule.claim(main, TICKET, confirmed=True)
        assert not claim.may_start
        assert self.posts(tmp_path) == []
        assert rule.message(claim, confirmed=True) == (
            f"❌ {TICKET} has no issue on the tracker (.claude/github.json): nothing starts until it has one."
        )

    def test_unreadable_assignees_stop_the_ticket(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        main = self.prepare(tmp_path, monkeypatch, assignees=None)
        rule = ClaimRule()
        claim = rule.claim(main, TICKET, confirmed=True)
        assert not claim.may_start
        assert claim.assignees is None
        assert self.posts(tmp_path) == []
        assert rule.message(claim, confirmed=True) == (
            f"❌ The assignees of {TICKET} (issue #4) cannot be read from the tracker: nothing starts."
        )

    def test_a_post_that_fails_is_reported_as_not_assigned(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = self.prepare(tmp_path, monkeypatch, assignees=[], post_fails=True)
        rule = ClaimRule()
        claim = rule.claim(main, TICKET, confirmed=True)
        assert not claim.may_start
        assert len(self.posts(tmp_path)) == 1
        assert rule.message(claim, confirmed=True) == (
            f"❌ {TICKET} could not be assigned to you (@me) on the tracker: nothing starts."
        )

    def test_reading_a_claim_writes_nothing_and_asks_the_account_every_time(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = self.prepare(tmp_path, monkeypatch, assignees=[])
        claim = ClaimRule().read(main, TICKET)
        assert (claim.issue, claim.account, claim.assignees) == (4, "me", ())
        assert self.posts(tmp_path) == []
        assert "api user --jq .login" in self.calls(tmp_path)
