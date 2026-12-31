from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.module.spec.contradiction.contradiction import ContradictionCheck
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter
from tests.module.spec.contradiction.contradiction.helpers import ContradictionProject


class TestConfirmation:
    def test_an_agent_that_clears_the_pair_drops_it(self, tmp_path: Path) -> None:
        project = ContradictionProject(tmp_path)
        before = project.snapshot()
        adapter = StandInAiToolAdapter(script="print('{\"contradiction\": false}')")
        check = ContradictionCheck(adapter=adapter)

        findings = check.questions(project.tree(), project.config_with_tool())

        assert findings == []
        assert check.notices == []
        assert project.snapshot() == before

    def test_an_agent_that_confirms_the_pair_keeps_it_as_confirmed(self, tmp_path: Path) -> None:
        project = ContradictionProject(tmp_path)
        before = project.snapshot()
        adapter = StandInAiToolAdapter(script="print('{\"contradiction\": true}')")
        check = ContradictionCheck(adapter=adapter)

        findings = check.questions(project.tree(), project.config_with_tool())

        assert len(findings) == 1
        assert findings[0].finding.startswith("Confirmed")
        assert (findings[0].page, findings[0].line) == (project.FIRST, project.FIRST_LINE)
        assert check.notices == []
        assert project.snapshot() == before

    @pytest.mark.parametrize(
        "adapter",
        [
            StandInAiToolAdapter(executable="/nonexistent/tool-of-the-test"),
            StandInAiToolAdapter(script='print(\'{"verdict": "maybe"}\')'),
            StandInAiToolAdapter(script="print('I cannot tell.')"),
        ],
        ids=["missing-executable", "answer-outside-the-brief", "plain-text"],
    )
    def test_an_agent_that_fails_leaves_the_pair_possible_and_one_notice(
        self, tmp_path: Path, adapter: StandInAiToolAdapter
    ) -> None:
        project = ContradictionProject(tmp_path)
        before = project.snapshot()
        check = ContradictionCheck(adapter=adapter)

        findings = check.questions(project.tree(), project.config_with_tool())

        assert len(findings) == 1
        assert findings[0].finding.startswith("Possible")
        assert check.notices == [ContradictionCheck.UNCONFIRMED_NOTICE.format(count=1)]
        assert project.snapshot() == before
