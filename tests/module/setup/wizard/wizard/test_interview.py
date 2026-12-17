from __future__ import annotations

import asyncio

from hscaffold.core.exception.enums import ExitCode
from tests.module.setup.wizard.wizard.conftest import INTERVIEW_ANSWERS, WizardBuilder


class TestWizardInterview:
    CONTENT = "git:\n  host: gitlab\n"

    def test_a_git_host_from_the_interview_is_marked_and_not_asked(self, build: WizardBuilder) -> None:
        wizard, probe, folder = build(answers=INTERVIEW_ANSWERS)
        (folder / "harness.yaml").write_text(self.CONTENT, encoding="utf-8")
        assert asyncio.run(wizard.init()) == ExitCode.SUCCESS
        text = probe.output.getvalue()
        assert "[from the interview]" in text
        assert "Which Git host?" not in text
        assert wizard.answers.git is not None
        assert wizard.answers.git.host.value == "gitlab"

    def test_the_interview_file_is_left_as_it_was(self, build: WizardBuilder) -> None:
        wizard, _, folder = build(answers=INTERVIEW_ANSWERS)
        path = folder / "harness.yaml"
        path.write_text(self.CONTENT, encoding="utf-8")
        asyncio.run(wizard.init())
        assert path.read_text(encoding="utf-8") == self.CONTENT
        assert [item.name for item in folder.iterdir()] == ["harness.yaml"]
