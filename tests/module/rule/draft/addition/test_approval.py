from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.rule.draft.addition import RuleAddition
from hscaffold.module.rule.draft.exception import SERuleDraftAgentConfirmationError
from tests.module.rule.draft.addition.helpers import (
    INDEX,
    PAGES,
    RULE_ID,
    STATEMENT,
    TITLE,
    add,
    draft_file,
    flat,
    project,
    snapshot,
)

UNATTENDED_START = RuleAddition.UNATTENDED.split("{")[0]


class TestRuleAdditionApproval:
    def _previewed(self, output: str) -> None:
        text = flat(output)
        assert "rule add" in text
        assert f"Create {PAGES}/{RULE_ID}.md" in text
        assert f"Create {INDEX}" in text
        assert STATEMENT in text
        assert TITLE in text

    def test_no_terminal_and_no_yes_shows_the_preview_and_writes_nothing(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        before = snapshot(root)
        code, output = add(root, draft_file(tmp_path), interactive=False)
        assert code == ExitCode.FAILURE
        assert snapshot(root) == before
        self._previewed(output)
        assert UNATTENDED_START in flat(output)
        assert RuleAddition.WRITE_QUESTION not in flat(output)

    @pytest.mark.parametrize("answer", ["no\n", "n\n", "\n", "anything else\n"])
    def test_an_answer_other_than_yes_shows_the_preview_and_writes_nothing(self, tmp_path: Path, answer: str) -> None:
        root = project(tmp_path)
        before = snapshot(root)
        code, output = add(root, draft_file(tmp_path), answers=answer)
        assert code == ExitCode.FAILURE
        assert snapshot(root) == before
        self._previewed(output)
        assert RuleAddition.WRITE_QUESTION in flat(output)
        assert RuleAddition.DECLINED in flat(output)

    def test_no_answer_at_all_writes_nothing(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        before = snapshot(root)
        code, _ = add(root, draft_file(tmp_path), answers="")
        assert code == ExitCode.FAILURE
        assert snapshot(root) == before

    def test_an_agent_with_yes_is_refused_before_the_draft_is_read(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        before = snapshot(root)
        missing = tmp_path / "outside" / "not-there.yaml"
        with pytest.raises(SERuleDraftAgentConfirmationError):
            add(root, missing, assume_yes=True, agent=True)
        assert snapshot(root) == before

    def test_an_agent_with_yes_is_refused_even_with_a_good_draft(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        before = snapshot(root)
        with pytest.raises(SERuleDraftAgentConfirmationError):
            add(root, draft_file(tmp_path), assume_yes=True, agent=True)
        assert snapshot(root) == before

    def test_an_agent_without_yes_sees_the_preview_and_is_not_asked(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        before = snapshot(root)
        code, output = add(root, draft_file(tmp_path), answers="yes\n", agent=True)
        assert code == ExitCode.FAILURE
        assert snapshot(root) == before
        self._previewed(output)
        assert RuleAddition.WRITE_QUESTION not in flat(output)
        assert UNATTENDED_START in flat(output)
