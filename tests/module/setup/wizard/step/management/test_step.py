from __future__ import annotations

from pathlib import Path
from typing import Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.module.setup.wizard.answer.answers import WizardAnswers
from hscaffold.module.setup.wizard.step.management.management import ManagementToolStep
from tests.module.lifecycle.tty import TtyProbe

TOKEN = "ghp_" + "a" * 36
SITE = "https://acme.atlassian.net"


class TestManagementToolStep:
    def section(self, answers: WizardAnswers) -> ProjectManagementConfig:
        assert answers.project_management is not None
        return answers.project_management

    def a_step(self, answers: str) -> Tuple[ManagementToolStep, TtyProbe]:
        probe = TtyProbe(answers=answers)
        return ManagementToolStep(TerminalConsole(probe=probe), Registry()), probe

    def with_host(self, host: GitHost) -> WizardAnswers:
        return WizardAnswers(git=GitConfig(host=host))

    def test_the_step_is_numbered_and_keyed(self) -> None:
        assert (ManagementToolStep.NUMBER, ManagementToolStep.TITLE, ManagementToolStep.KEY) == (
            3,
            "Project management",
            "project-management",
        )

    @pytest.mark.parametrize(
        ("host", "tool", "typed"),
        [
            (GitHost.GITHUB, ProjectManagementTool.GITHUB_PROJECTS, "\n"),
            (GitHost.GITLAB, ProjectManagementTool.GITLAB, "\n"),
            (GitHost.BITBUCKET, ProjectManagementTool.JIRA, f"\n{SITE}\nPRJ\n"),
            (GitHost.PLAIN, ProjectManagementTool.NONE, "\n"),
        ],
    )
    def test_the_default_tool_follows_the_host(self, host: GitHost, tool: ProjectManagementTool, typed: str) -> None:
        step, _ = self.a_step(typed)
        assert self.section(step.answer(self.with_host(host))).tool == tool

    def test_the_tool_defaults_to_github_projects_without_a_git_answer(self) -> None:
        step, _ = self.a_step("\n")
        assert step.answer(WizardAnswers()).project_management == ProjectManagementConfig(
            tool=ProjectManagementTool.GITHUB_PROJECTS
        )

    def test_plain_git_offers_only_jira_and_none(self) -> None:
        step, probe = self.a_step("github-projects\nnone\n")
        result = step.answer(self.with_host(GitHost.PLAIN))
        assert self.section(result).tool == ProjectManagementTool.NONE
        assert "is not offered" in probe.output.getvalue()

    def test_the_adapter_not_built_yet_is_said_but_the_tool_is_kept(self, tmp_path: Path) -> None:
        probe = TtyProbe(answers="gitlab\n")
        step = ManagementToolStep(TerminalConsole(probe=probe), Registry(paths=[str(tmp_path)]))
        result = step.answer(self.with_host(GitHost.GITHUB))
        assert self.section(result).tool == ProjectManagementTool.GITLAB
        assert ManagementToolStep.NOT_BUILT in probe.output.getvalue()

    def test_jira_asks_a_site_and_a_project_and_keeps_them(self) -> None:
        step, probe = self.a_step(f"jira\n{SITE}\nPRJ\n")
        result = step.answer(self.with_host(GitHost.GITHUB))
        assert result.project_management == ProjectManagementConfig(
            tool=ProjectManagementTool.JIRA, site=SITE, project="PRJ"
        )
        assert "keyring" in probe.output.getvalue()

    def test_a_tool_without_a_site_asks_neither_site_nor_project(self) -> None:
        step, probe = self.a_step("none\n")
        result = step.answer(self.with_host(GitHost.GITHUB))
        assert self.section(result).site is None
        assert "Site address" not in probe.output.getvalue()

    def test_a_site_that_is_not_an_address_is_refused_and_asked_again(self) -> None:
        step, probe = self.a_step(f"jira\nnot-a-url\n{SITE}\nPRJ\n")
        result = step.answer(self.with_host(GitHost.GITHUB))
        assert self.section(result).site == SITE
        assert probe.output.getvalue().count("Site address") == 2

    def test_a_token_typed_as_the_site_is_refused_and_asked_again(self) -> None:
        step, probe = self.a_step(f"jira\n{TOKEN}\n{SITE}\nPRJ\n")
        result = step.answer(self.with_host(GitHost.GITHUB))
        assert self.section(result).site == SITE
        assert probe.output.getvalue().count("Site address") == 2
        assert ManagementToolStep.TOKEN_REFUSED in probe.output.getvalue()

    def test_a_token_typed_as_the_project_is_refused_and_asked_again(self) -> None:
        step, probe = self.a_step(f"jira\n{SITE}\n{TOKEN}\nPRJ\n")
        result = step.answer(self.with_host(GitHost.GITHUB))
        assert self.section(result).project == "PRJ"
        assert probe.output.getvalue().count("Project key") == 2
        assert ManagementToolStep.TOKEN_REFUSED in probe.output.getvalue()

    def test_a_token_is_never_kept_in_the_answers(self) -> None:
        step, _ = self.a_step(f"jira\n{TOKEN}\n{SITE}\nPRJ\n")
        result = step.answer(self.with_host(GitHost.GITHUB))
        assert TOKEN not in self.section(result).model_dump_json()

    def test_a_tool_kept_from_the_interview_is_not_asked(self) -> None:
        answers = WizardAnswers(
            git=GitConfig(host=GitHost.GITHUB),
            project_management=ProjectManagementConfig(tool=ProjectManagementTool.NONE),
            from_interview=["project-management"],
        )
        step, probe = self.a_step("y\n")
        assert self.section(step.answer(answers)).tool == ProjectManagementTool.NONE
        assert "Which project-management tool?" not in probe.output.getvalue()

    def test_no_file_is_written(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.chdir(tmp_path)
        step, _ = self.a_step("none\n")
        step.answer(self.with_host(GitHost.GITHUB))
        assert list(tmp_path.rglob("*")) == []
