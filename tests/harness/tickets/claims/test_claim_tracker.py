from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.claims.claim_tracker import ClaimTracker


class TestClaimTracker:
    SCRIPT = (
        "import json, os, sys\n"
        "args = sys.argv[1:]\n"
        "with open(os.environ['FAKE_GH_LOG'], 'a', encoding='utf-8') as log:\n"
        "    log.write(json.dumps({'args': args, 'cwd': os.getcwd()}) + '\\n')\n"
        "with open(os.environ['FAKE_GH_STATE'], encoding='utf-8') as handle:\n"
        "    state = json.load(handle)\n"
        "user = ['api', 'user', '--jq', '.login']\n"
        "issue = ['api', 'repos/owner/name/issues/4', '--jq', '.assignees[].login']\n"
        "post = ['api', '-X', 'POST', 'repos/owner/name/issues/4/assignees', '-f', 'assignees[]=alice']\n"
        "if args == user:\n"
        "    key = 'user'\n"
        "elif args == issue:\n"
        "    key = 'issue'\n"
        "elif args == post:\n"
        "    key = 'post'\n"
        "else:\n"
        "    sys.stderr.write('unexpected arguments\\n')\n"
        "    sys.exit(1)\n"
        "sys.stdout.write(state[key + '_out'])\n"
        "sys.exit(state[key + '_exit'])\n"
    )

    def _gh(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        user_out: str = "alice\n",
        user_exit: int = 0,
        issue_out: str = "alice\nbob\n",
        issue_exit: int = 0,
        post_out: str = "{}\n",
        post_exit: int = 0,
    ) -> Path:
        bin_folder = tmp_path / "bin"
        bin_folder.mkdir(exist_ok=True)
        gh = bin_folder / "gh"
        gh.write_text(f"#!{sys.executable}\n{self.SCRIPT}", encoding="utf-8")
        gh.chmod(0o755)
        state = {
            "user_out": user_out,
            "user_exit": user_exit,
            "issue_out": issue_out,
            "issue_exit": issue_exit,
            "post_out": post_out,
            "post_exit": post_exit,
        }
        state_file = tmp_path / "gh-state.json"
        state_file.write_text(json.dumps(state), encoding="utf-8")
        log = tmp_path / "gh-calls.jsonl"
        monkeypatch.setenv("FAKE_GH_STATE", str(state_file))
        monkeypatch.setenv("FAKE_GH_LOG", str(log))
        monkeypatch.setenv("PATH", f"{bin_folder}{os.pathsep}{os.environ['PATH']}")
        return log

    def _no_gh(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        empty = tmp_path / "empty-bin"
        empty.mkdir()
        monkeypatch.setenv("PATH", str(empty))

    def _calls(self, log: Path) -> List[JsonTypes.Object]:
        if not log.exists():
            return []
        return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]

    def _main(self, tmp_path: Path, content: Optional[JsonTypes.Object] = None) -> Path:
        main = tmp_path / "main"
        (main / ".claude").mkdir(parents=True)
        body = {"repo": "owner/name", "issues": {"T9.01": {"number": 4}}} if content is None else content
        (main / ".claude" / "github.json").write_text(json.dumps(body), encoding="utf-8")
        return main

    def test_the_repository_is_read_from_the_github_file(self, tmp_path: Path) -> None:
        assert ClaimTracker().repository(self._main(tmp_path)) == "owner/name"

    def test_the_issue_of_a_ticket_is_read_from_the_github_file(self, tmp_path: Path) -> None:
        assert ClaimTracker().issue_of(self._main(tmp_path), "T9.01") == 4

    def test_there_is_no_repository_or_issue_without_the_file(self, tmp_path: Path) -> None:
        main = tmp_path / "empty"
        main.mkdir()
        assert ClaimTracker().repository(main) is None
        assert ClaimTracker().issue_of(main, "T9.01") is None

    def test_there_is_no_repository_without_the_key(self, tmp_path: Path) -> None:
        assert ClaimTracker().repository(self._main(tmp_path, {"issues": {}})) is None

    @pytest.mark.parametrize(
        "content",
        [{"repo": "owner/name"}, {"repo": "owner/name", "issues": {"T9.02": {"number": 5}}}],
    )
    def test_there_is_no_issue_for_an_unknown_ticket(self, tmp_path: Path, content: JsonTypes.Object) -> None:
        assert ClaimTracker().issue_of(self._main(tmp_path, content), "T9.01") is None

    def test_there_is_no_issue_without_its_number(self, tmp_path: Path) -> None:
        main = self._main(tmp_path, {"repo": "owner/name", "issues": {"T9.01": {}}})
        assert ClaimTracker().issue_of(main, "T9.01") is None

    def test_the_verified_account_is_the_login_gh_prints(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        log = self._gh(tmp_path, monkeypatch, user_out="alice\n")
        main = self._main(tmp_path)
        assert ClaimTracker().verified_account(main) == "alice"
        calls = self._calls(log)
        assert [call["args"] for call in calls] == [["api", "user", "--jq", ".login"]]
        assert Path(str(calls[0]["cwd"])).resolve() == main.resolve()

    @pytest.mark.parametrize(("out", "code"), [("", 1), ("", 0), ("\n", 0), ("alice\n", 1)])
    def test_there_is_no_verified_account_when_gh_fails_or_prints_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, out: str, code: int
    ) -> None:
        self._gh(tmp_path, monkeypatch, user_out=out, user_exit=code)
        assert ClaimTracker().verified_account(self._main(tmp_path)) is None

    def test_there_is_no_verified_account_when_gh_is_not_installed(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._no_gh(tmp_path, monkeypatch)
        assert ClaimTracker().verified_account(self._main(tmp_path)) is None

    def test_the_verified_account_never_falls_back_to_git(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._gh(tmp_path, monkeypatch, user_out="", user_exit=1)
        main = self._main(tmp_path)
        subprocess.run(["git", "init", "-q", str(main)], check=True)
        subprocess.run(["git", "-C", str(main), "config", "user.name", "Git Person"], check=True)
        subprocess.run(["git", "-C", str(main), "config", "user.email", "git@example.com"], check=True)
        monkeypatch.setenv("GIT_AUTHOR_NAME", "Author Person")
        monkeypatch.setenv("GIT_COMMITTER_NAME", "Committer Person")
        assert ClaimTracker().verified_account(main) is None

    def test_the_assignees_are_the_logins_in_order(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        log = self._gh(tmp_path, monkeypatch, issue_out="bob\nalice\n")
        main = self._main(tmp_path)
        assert ClaimTracker().assignees(main, "owner/name", 4) == ("bob", "alice")
        calls = self._calls(log)
        assert [call["args"] for call in calls] == [["api", "repos/owner/name/issues/4", "--jq", ".assignees[].login"]]
        assert Path(str(calls[0]["cwd"])).resolve() == main.resolve()

    def test_an_issue_without_assignees_gives_an_empty_tuple(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._gh(tmp_path, monkeypatch, issue_out="")
        assert ClaimTracker().assignees(self._main(tmp_path), "owner/name", 4) == ()

    def test_there_are_no_assignees_when_gh_fails(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self._gh(tmp_path, monkeypatch, issue_out="alice\n", issue_exit=1)
        assert ClaimTracker().assignees(self._main(tmp_path), "owner/name", 4) is None

    def test_there_are_no_assignees_when_gh_is_not_installed(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._no_gh(tmp_path, monkeypatch)
        assert ClaimTracker().assignees(self._main(tmp_path), "owner/name", 4) is None

    def test_assign_sends_the_post_of_the_interface_and_is_true_on_success(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        log = self._gh(tmp_path, monkeypatch)
        main = self._main(tmp_path)
        assert ClaimTracker().assign(main, "owner/name", 4, "alice") is True
        calls = self._calls(log)
        assert [call["args"] for call in calls] == [
            ["api", "-X", "POST", "repos/owner/name/issues/4/assignees", "-f", "assignees[]=alice"]
        ]
        assert Path(str(calls[0]["cwd"])).resolve() == main.resolve()

    def test_assign_is_false_when_gh_fails(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self._gh(tmp_path, monkeypatch, post_exit=1)
        assert ClaimTracker().assign(self._main(tmp_path), "owner/name", 4, "alice") is False

    def test_assign_is_false_when_gh_is_not_installed(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self._no_gh(tmp_path, monkeypatch)
        assert ClaimTracker().assign(self._main(tmp_path), "owner/name", 4, "alice") is False
