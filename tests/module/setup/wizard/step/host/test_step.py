from __future__ import annotations

from pathlib import Path
from typing import Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.setup.wizard.answer.answers import WizardAnswers
from hscaffold.module.setup.wizard.step.host.host import GitHostStep
from tests.module.lifecycle.tty import TtyProbe


class TestGitHostStep:
    def section(self, answers: WizardAnswers) -> GitConfig:
        assert answers.git is not None
        return answers.git

    def a_step(self, answers: str) -> Tuple[GitHostStep, TtyProbe]:
        probe = TtyProbe(answers=answers)
        return GitHostStep(TerminalConsole(probe=probe), Registry()), probe

    def test_the_step_is_numbered_and_keyed(self) -> None:
        assert (GitHostStep.NUMBER, GitHostStep.TITLE, GitHostStep.KEY) == (3, "Git host", "git")

    def test_the_defaults_are_github_main_and_develop(self) -> None:
        step, _ = self.a_step("\n\n\n")
        assert step.answer(WizardAnswers()).git == GitConfig(host=GitHost.GITHUB)

    def test_every_host_is_listed_in_order_and_marked_when_its_adapter_is_not_built(self) -> None:
        step, probe = self.a_step("\n\n\n")
        step.answer(WizardAnswers())
        output = probe.output.getvalue()
        positions = [output.index(host.value) for host in GitHost]
        assert positions == sorted(positions)
        built = Registry().names(RegistryKind.GIT_HOST)
        for host in GitHost:
            marked = f"  {host.value} {GitHostStep.NOT_BUILT}" in output
            assert marked == (host.value not in built)

    @pytest.mark.parametrize("host", list(GitHost))
    def test_a_host_without_an_adapter_is_still_taken(self, host: GitHost) -> None:
        registry = Registry()
        registry.entries = {kind: [] for kind in RegistryKind}
        probe = TtyProbe(answers=f"{host.value}\n\n\n")
        step = GitHostStep(TerminalConsole(probe=probe), registry)
        assert self.section(step.answer(WizardAnswers())).host == host
        assert "later release" in probe.output.getvalue()

    def test_the_branches_typed_are_kept_and_shown(self) -> None:
        step, probe = self.a_step("gitlab\nmaster\ndev\n")
        result = step.answer(WizardAnswers())
        assert result.git == GitConfig.model_validate(
            {"host": GitHost.GITLAB, "main-branch": "master", "development-branch": "dev"}
        )
        assert "Step 3 of 5 Git host:" in probe.output.getvalue()

    def test_a_host_that_is_not_offered_is_asked_again(self) -> None:
        step, _ = self.a_step("svn\nbitbucket\n\n\n")
        assert self.section(step.answer(WizardAnswers())).host == GitHost.BITBUCKET

    @pytest.mark.parametrize("bad_branch", ["my branch", "a..b", "feature/"])
    def test_a_bad_main_branch_is_refused_and_asked_again(self, bad_branch: str) -> None:
        step, probe = self.a_step(f"\n{bad_branch}\ntrunk\n\n")
        result = step.answer(WizardAnswers())
        assert self.section(result).main_branch == "trunk"
        assert probe.output.getvalue().count("Main branch") == 2

    def test_a_bad_development_branch_is_refused_and_asked_again(self) -> None:
        step, probe = self.a_step("\n\nmy branch\nnext\n")
        result = step.answer(WizardAnswers())
        assert self.section(result).development_branch == "next"
        assert probe.output.getvalue().count("Development branch") == 2

    def test_the_same_branch_twice_is_refused_and_asked_again(self) -> None:
        step, probe = self.a_step("\nmain\nmain\ndevelop\n")
        result = step.answer(WizardAnswers())
        assert result.git == GitConfig.model_validate(
            {"host": GitHost.GITHUB, "main-branch": "main", "development-branch": "develop"}
        )
        assert probe.output.getvalue().count("Development branch") == 2

    def test_a_git_answer_kept_from_the_interview_is_not_asked(self) -> None:
        answers = WizardAnswers(git=GitConfig(host=GitHost.GITLAB), from_interview=["git"])
        step, probe = self.a_step("y\n")
        assert self.section(step.answer(answers)).host == GitHost.GITLAB
        assert "Which Git host?" not in probe.output.getvalue()

    def test_no_file_is_written(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.chdir(tmp_path)
        step, _ = self.a_step("\n\n\n")
        step.answer(WizardAnswers())
        assert list(tmp_path.rglob("*")) == []
