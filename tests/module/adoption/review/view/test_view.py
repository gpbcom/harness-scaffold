from __future__ import annotations

import io
from typing import Dict, List, Optional, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.adoption.review.enums import ReviewGroup
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.module.adoption.review.view.view import ReviewView


class TestReviewView:
    def _console(
        self, monkeypatch: pytest.MonkeyPatch, plain: bool = False, no_color: bool = False
    ) -> Tuple[TerminalConsole, io.StringIO]:
        out = io.StringIO()
        monkeypatch.setattr(out, "isatty", lambda: not plain)
        environment: Dict[str, str] = {"TERM": "xterm-256color", "COLUMNS": "200"}
        if no_color:
            environment["NO_COLOR"] = "1"
        probe = ModeProbe(environment=environment, stdout=out, plain=plain)
        return TerminalConsole(probe), out

    def _view(
        self, monkeypatch: pytest.MonkeyPatch, plain: bool = False, no_color: bool = False
    ) -> Tuple[ReviewView, io.StringIO]:
        console, out = self._console(monkeypatch, plain=plain, no_color=no_color)
        return ReviewView(console), out

    def _source(
        self,
        path: str = "CLAUDE.md",
        line: Optional[int] = 42,
        excerpt: Optional[str] = None,
        setting: Optional[str] = None,
    ) -> RuleSource:
        return RuleSource(
            kind=RuleSourceKind.AI_INSTRUCTION,
            path=path,
            line_start=line,
            excerpt=excerpt,
            setting=setting,
            read_by="claude",
        )

    def _rule(
        self,
        identifier: str = "AR-01",
        statement: str = "Every class has a docstring.",
        origin: ExtractedRuleOrigin = ExtractedRuleOrigin.INSTRUCTION,
        status: ExtractedRuleStatus = ExtractedRuleStatus.EXTRACTED,
        sources: Optional[List[RuleSource]] = None,
        enforcers: Optional[List[str]] = None,
        original: Optional[str] = None,
        conflicts: Optional[List[str]] = None,
    ) -> ExtractedRule:
        return ExtractedRule(
            id=identifier,
            statement=statement,
            original_statement=original,
            origin=origin,
            status=status,
            sources=sources if sources is not None else [self._source()],
            enforcers=enforcers or [],
            enforced=bool(enforcers),
            conflicts_with=conflicts or [],
        )

    @pytest.mark.parametrize(
        ("origin", "group"),
        [
            (ExtractedRuleOrigin.INSTRUCTION, ReviewGroup.AI_TOOL),
            (ExtractedRuleOrigin.LINTER, ReviewGroup.LINTER),
            (ExtractedRuleOrigin.CI, ReviewGroup.PIPELINE),
            (ExtractedRuleOrigin.HOOK, ReviewGroup.PIPELINE),
            (ExtractedRuleOrigin.CODEOWNERS, ReviewGroup.PIPELINE),
            (ExtractedRuleOrigin.BRANCH_PROTECTION, ReviewGroup.PIPELINE),
            (ExtractedRuleOrigin.INFERRED, ReviewGroup.INFERRED),
        ],
    )
    def test_a_rule_belongs_to_the_group_of_its_origin(
        self, monkeypatch: pytest.MonkeyPatch, origin: ExtractedRuleOrigin, group: ReviewGroup
    ) -> None:
        view, _ = self._view(monkeypatch)
        assert view.group_of(self._rule(origin=origin)) == group

    def test_the_groups_come_in_the_documented_order(self) -> None:
        assert ReviewView.GROUP_ORDER == (
            ReviewGroup.AI_TOOL,
            ReviewGroup.LINTER,
            ReviewGroup.PIPELINE,
            ReviewGroup.INFERRED,
        )

    def test_the_citation_gives_the_path_and_line(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, _ = self._view(monkeypatch)
        assert view.citation(self._rule()) == "CLAUDE.md:42"

    def test_the_citation_gives_the_path_alone_without_a_line(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, _ = self._view(monkeypatch)
        rule = self._rule(sources=[self._source("src/app.py", None)])
        assert view.citation(rule) == "src/app.py"

    def test_the_citation_of_two_sources_names_both(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, _ = self._view(monkeypatch)
        rule = self._rule(sources=[self._source("CLAUDE.md", 51), self._source("pyproject.toml", 38)])
        assert view.citation(rule) == "CLAUDE.md:51, pyproject.toml:38"

    def test_the_citation_counts_the_files_beyond_two(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, _ = self._view(monkeypatch)
        sources = [self._source(f"src/file{index}.py", None) for index in range(6)]
        citation = view.citation(self._rule(sources=sources))
        assert citation == "src/file0.py, src/file1.py and 4 more files"

    @pytest.mark.parametrize(
        ("status", "marker", "word"),
        [
            (ExtractedRuleStatus.CONFIRMED, "(x)", "confirmed"),
            (ExtractedRuleStatus.EDITED, "(x)", "edited"),
            (ExtractedRuleStatus.REJECTED, "[-]", "rejected"),
            (ExtractedRuleStatus.EXTRACTED, "[ ]", "waiting"),
            (ExtractedRuleStatus.PROPOSED, "[ ]", "waiting"),
        ],
    )
    def test_a_row_carries_the_marker_and_the_decision_word(
        self, monkeypatch: pytest.MonkeyPatch, status: ExtractedRuleStatus, marker: str, word: str
    ) -> None:
        view, _ = self._view(monkeypatch)
        row = view.row(self._rule(status=status))
        assert marker in row
        assert row.rstrip().endswith(word)

    def test_a_row_holds_the_id_the_statement_and_the_citation_in_order(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, _ = self._view(monkeypatch)
        row = view.row(self._rule())
        assert row.index("AR-01") < row.index("Every class has a docstring.") < row.index("CLAUDE.md:42")

    def test_an_unenforced_rule_is_marked_in_words(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, _ = self._view(monkeypatch)
        row = view.row(self._rule())
        assert ReviewView.UNENFORCED == "[unenforced]"
        assert "[unenforced]" in row
        assert "enforced by" not in row

    def test_an_enforced_rule_names_its_enforcers(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, _ = self._view(monkeypatch)
        row = view.row(self._rule(enforcers=["ruff", "mypy"]))
        assert "enforced by ruff, mypy" in row
        assert "[unenforced]" not in row

    @pytest.mark.parametrize(
        ("status", "shown"),
        [
            (ExtractedRuleStatus.PROPOSED, True),
            (ExtractedRuleStatus.EXTRACTED, True),
            (ExtractedRuleStatus.REJECTED, True),
            (ExtractedRuleStatus.CONFIRMED, False),
            (ExtractedRuleStatus.EDITED, False),
        ],
    )
    def test_proposed_is_shown_only_on_an_undecided_inferred_rule(
        self, monkeypatch: pytest.MonkeyPatch, status: ExtractedRuleStatus, shown: bool
    ) -> None:
        view, _ = self._view(monkeypatch)
        row = view.row(self._rule(origin=ExtractedRuleOrigin.INFERRED, status=status))
        assert ("(Proposed)" in row) is shown
        if shown:
            assert row.index("(Proposed)") < row.index("Every class has a docstring.")

    def test_proposed_is_never_shown_on_a_rule_that_is_not_inferred(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, _ = self._view(monkeypatch)
        assert "(Proposed)" not in view.row(self._rule(status=ExtractedRuleStatus.PROPOSED))

    def test_the_conflict_line_names_both_rules_and_their_citations(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, _ = self._view(monkeypatch)
        first = self._rule("AR-09", "Line length is 100.", sources=[self._source("CLAUDE.md", 7)])
        second = self._rule("AR-02", "Line length is 120.", sources=[self._source("pyproject.toml", 38)])
        line = view.conflict_line(first, second)
        assert "AR-09 (CLAUDE.md:7)" in line
        assert "AR-02 (pyproject.toml:38)" in line
        assert "Decide before continuing." in line

    def test_nothing_found_writes_the_empty_state_only(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, out = self._view(monkeypatch)
        view.show([], [])
        assert ReviewView.EMPTY_LINE in out.getvalue()
        assert "rules:" not in out.getvalue()
        assert ReviewView.HELP_LINE not in out.getvalue()

    def test_show_writes_the_count_line(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, out = self._view(monkeypatch)
        rules = [
            self._rule("AR-01", status=ExtractedRuleStatus.CONFIRMED, enforcers=["ruff"]),
            self._rule("AR-02", status=ExtractedRuleStatus.EDITED),
            self._rule("AR-03", status=ExtractedRuleStatus.REJECTED),
            self._rule("AR-04"),
            self._rule("AR-05"),
        ]
        view.show(rules, [("AR-04", "AR-05")])
        assert "5 rules: 1 confirmed, 1 edited, 1 rejected, 2 waiting." in out.getvalue()
        assert "Unenforced: 4." in out.getvalue()
        assert "Conflicts: 1." in out.getvalue()

    def test_show_groups_the_rules_in_order_with_titles_and_counts(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, out = self._view(monkeypatch)
        rules = [
            self._rule("AR-35", origin=ExtractedRuleOrigin.INFERRED),
            self._rule("AR-27", origin=ExtractedRuleOrigin.CODEOWNERS),
            self._rule("AR-15", origin=ExtractedRuleOrigin.LINTER),
            self._rule("AR-01"),
            self._rule("AR-02"),
        ]
        view.show(rules, [])
        text = out.getvalue()
        titles = [
            "Group: CLAUDE.md and AI tool files (2)",
            "Group: Linter and formatter (1)",
            "Group: CI, hooks, owners (1)",
            "Group: Inferred (Proposed) (1)",
        ]
        positions = [text.index(title) for title in titles]
        assert positions == sorted(positions)
        assert text.index("AR-01") < text.index("AR-15") < text.index("AR-27") < text.index("AR-35")

    def test_show_leaves_out_an_empty_group(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, out = self._view(monkeypatch)
        view.show([self._rule()], [])
        assert "Group: Linter and formatter" not in out.getvalue()
        assert "Group: Inferred" not in out.getvalue()

    def test_a_rule_with_two_sources_is_shown_once_citing_both(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, out = self._view(monkeypatch)
        rule = self._rule(
            sources=[self._source("CLAUDE.md", 51), self._source("pyproject.toml", 38)], enforcers=["ruff"]
        )
        view.show([rule], [])
        assert out.getvalue().count("AR-01") == 1
        assert "CLAUDE.md:51" in out.getvalue()
        assert "pyproject.toml:38" in out.getvalue()

    def test_show_writes_the_conflict_and_the_help_line(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, out = self._view(monkeypatch)
        first = self._rule("AR-09", sources=[self._source("CLAUDE.md", 7)], conflicts=["AR-02"])
        second = self._rule("AR-02", sources=[self._source("pyproject.toml", 38)], conflicts=["AR-09"])
        view.show([first, second], [("AR-09", "AR-02")])
        assert view.conflict_line(first, second) in out.getvalue()
        assert ReviewView.HELP_LINE in out.getvalue()
        assert "[c] confirm" in ReviewView.HELP_LINE

    @pytest.mark.parametrize(("plain", "no_color"), [(False, True), (True, False), (True, True)])
    def test_the_markers_stay_words_without_colour_and_in_plain_output(
        self, monkeypatch: pytest.MonkeyPatch, plain: bool, no_color: bool
    ) -> None:
        view, out = self._view(monkeypatch, plain=plain, no_color=no_color)
        rules = [
            self._rule("AR-01"),
            self._rule("AR-02", status=ExtractedRuleStatus.CONFIRMED, enforcers=["ruff"]),
            self._rule("AR-35", origin=ExtractedRuleOrigin.INFERRED),
        ]
        view.show(rules, [])
        text = out.getvalue()
        assert "[unenforced]" in text
        assert "enforced by ruff" in text
        assert "(Proposed)" in text
        assert "(x)" in text
        assert "\x1b[" not in text

    def test_details_shows_the_original_statement_of_an_edited_rule(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, out = self._view(monkeypatch)
        rule = self._rule(
            status=ExtractedRuleStatus.EDITED,
            statement="Lines are at most 120 characters.",
            original="Lines are short.",
        )
        view.details(rule)
        assert "Original: Lines are short." in out.getvalue()

    def test_details_without_an_edit_shows_no_original(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, out = self._view(monkeypatch)
        view.details(self._rule())
        assert "Original:" not in out.getvalue()

    def test_details_shows_every_source_and_enforcer(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, out = self._view(monkeypatch)
        rule = self._rule(
            sources=[
                self._source("CLAUDE.md", 51, excerpt="Keep lines short."),
                self._source("pyproject.toml", 38, setting="tool.ruff.line-length"),
            ],
            enforcers=["ruff", "mypy"],
        )
        view.details(rule)
        text = out.getvalue()
        for expected in (
            "AR-01",
            "CLAUDE.md:51",
            "ai-instruction",
            "Keep lines short.",
            "pyproject.toml:38",
            "tool.ruff.line-length",
            "claude",
            "ruff",
            "mypy",
        ):
            assert expected in text

    def test_the_summary_writes_the_counts(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, out = self._view(monkeypatch)
        rules = [
            self._rule("AR-01", status=ExtractedRuleStatus.CONFIRMED),
            self._rule("AR-02", status=ExtractedRuleStatus.REJECTED),
        ]
        view.summary(rules, [])
        assert "2 rules: 1 confirmed, 0 edited, 1 rejected, 0 waiting." in out.getvalue()
        assert "Unenforced: 2." in out.getvalue()
        assert "will not be installed" not in out.getvalue()

    def test_the_summary_warns_that_waiting_rules_will_not_be_installed(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, out = self._view(monkeypatch)
        rules = [self._rule("AR-01", status=ExtractedRuleStatus.CONFIRMED), self._rule("AR-02"), self._rule("AR-03")]
        view.summary(rules, [])
        assert "2 rules wait for review and will not be installed." in out.getvalue()

    def test_the_waiting_line_gives_both_counts(self, monkeypatch: pytest.MonkeyPatch) -> None:
        view, _ = self._view(monkeypatch)
        assert view.waiting_line(18, 24) == (
            '18 rules confirmed, 24 waiting for review. Run "hscaffold adopt" in a terminal to review them.'
        )
