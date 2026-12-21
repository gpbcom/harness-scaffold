from __future__ import annotations

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.adoption.linter.file.enums import UnreadFileReason
from hscaffold.model.module.adoption.linter.file.file import UnreadFile
from hscaffold.model.module.adoption.linter.outcome.outcome import LinterOutcome
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.module.adoption.linter.view.view import LinterView
from tests.module.lifecycle.tty import TtyProbe


def a_rule(number: int) -> ExtractedRule:
    return ExtractedRule(
        id=f"AR-{number:02d}",
        statement=f"Rule {number}",
        origin=ExtractedRuleOrigin.LINTER,
        status=ExtractedRuleStatus.EXTRACTED,
        sources=[
            RuleSource(kind=RuleSourceKind.LINTER_CONFIG, path="pyproject.toml", line_start=number, read_by="python")
        ],
        language="python",
    )


def shown(outcome: LinterOutcome) -> str:
    probe = TtyProbe()
    LinterView(TerminalConsole(probe=probe)).display(outcome)
    return probe.output.getvalue()


class TestLinterView:
    def test_the_rule_count_is_printed(self) -> None:
        text = shown(LinterOutcome(rules=[a_rule(1), a_rule(2)]))
        assert LinterView.RULES_LINE.format(count=2) in text

    def test_no_rule_prints_a_count_of_zero_and_no_unread_line(self) -> None:
        text = shown(LinterOutcome())
        assert LinterView.RULES_LINE.format(count=0) in text
        assert "not read by" not in text

    def test_each_unread_file_has_its_own_line(self) -> None:
        unread = [
            UnreadFile(path="pytest.ini", read_by="python", reason=UnreadFileReason.NO_READER, message="No reader."),
            UnreadFile(
                path="pyproject.toml", read_by="python", reason=UnreadFileReason.UNPARSABLE, message="Line 3 is bad."
            ),
        ]
        text = shown(LinterOutcome(unread=unread))
        lines = text.splitlines()
        for file in unread:
            expected = LinterView.UNREAD_LINE.format(path=file.path, read_by=file.read_by, message=file.message)
            assert len([line for line in lines if expected in line]) == 1
