from __future__ import annotations

import asyncio
from typing import Dict, List, Union

import pytest

from hscaffold.extension.adapter.git.gitlab.protection.protection import GitLabProtectionReader
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostError, SEGitHostUnreachableError
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.module.adoption.pipeline.number.number import RuleNumbering
from hscaffold.module.adoption.pipeline.protection.protection import ProtectionRuleReader
from tests.module.adoption.pipeline.protection.stand_in_adapter import StandInAdapter


class TestProtectionRuleReader:
    def a_reader(
        self, answers: Dict[str, Union[BranchProtection, Degradation, SEGitHostError]]
    ) -> ProtectionRuleReader:
        return ProtectionRuleReader(RuleNumbering([]), GitLabProtectionReader(), StandInAdapter(answers))

    def a_full_protection(self) -> BranchProtection:
        return BranchProtection(
            branch="main",
            required_checks=["lint", "unit"],
            required_approvals=2,
            force_push_allowed=False,
            signed_commits=True,
        )

    def test_no_reader_and_no_adapter_gives_no_rule_and_one_gap_per_branch(self) -> None:
        rules, gaps = asyncio.run(ProtectionRuleReader(RuleNumbering([])).read(["main", "develop"]))
        assert rules == []
        assert [gap.subject for gap in gaps] == ["branch-protection/main", "branch-protection/develop"]
        assert all(gap.kind == GapKind.NOT_READ and gap.part == ScanPart.GIT_HOST for gap in gaps)
        assert all(ProtectionRuleReader.GENERIC_TOKEN in gap.reason for gap in gaps)

    def test_the_plain_reason_says_nothing_is_guessed(self) -> None:
        assert ProtectionRuleReader.GENERIC_TOKEN in ProtectionRuleReader.PLAIN_REASON
        assert "guess" in ProtectionRuleReader.PLAIN_REASON

    def test_a_degradation_gives_a_gap_that_names_the_token_hint(self) -> None:
        degradation = Degradation(
            operation="read_branch_protection", reason="The token may not read it.", instead="Read it."
        )
        rules, gaps = asyncio.run(self.a_reader({"main": degradation}).read(["main"]))
        assert rules == []
        assert len(gaps) == 1
        assert gaps[0].subject == "gitlab:branch-protection/main"
        assert gaps[0].kind == GapKind.NOT_READ
        assert gaps[0].part == ScanPart.GIT_HOST
        assert GitLabProtectionReader.TOKEN_HINT in gaps[0].reason
        assert "The token may not read it." in gaps[0].reason

    def test_an_unreachable_host_gives_a_gap_and_no_exception(self) -> None:
        error = SEGitHostUnreachableError("gitlab", "read_branch_protection", "The host is down.", "Retry later.")
        rules, gaps = asyncio.run(self.a_reader({"main": error}).read(["main"]))
        assert rules == []
        assert len(gaps) == 1
        assert gaps[0].part == ScanPart.GIT_HOST

    def test_a_full_protection_gives_five_rules(self) -> None:
        rules, gaps = asyncio.run(self.a_reader({"main": self.a_full_protection()}).read(["main"]))
        assert gaps == []
        assert len(rules) == 5
        assert {rule.origin for rule in rules} == {ExtractedRuleOrigin.BRANCH_PROTECTION}
        settings: List[str] = [str(rule.sources[0].setting) for rule in rules]
        assert sorted(settings) == [
            "force-push",
            "required-approvals",
            "required-checks",
            "required-checks",
            "signed-commits",
        ]

    def test_each_rule_has_its_source_and_its_enforcer(self) -> None:
        rules, _ = asyncio.run(self.a_reader({"main": self.a_full_protection()}).read(["main"]))
        for rule in rules:
            assert rule.enforced is True
            assert len(rule.sources) == 1
            assert rule.sources[0].kind == RuleSourceKind.BRANCH_PROTECTION
            assert rule.sources[0].path == "gitlab:branch-protection/main"
            assert rule.sources[0].read_by == "gitlab"
            assert rule.enforcers == [f"gitlab branch protection of main: {rule.sources[0].setting}"]

    def test_the_ids_are_never_taken_twice(self) -> None:
        rules, _ = asyncio.run(self.a_reader({"main": self.a_full_protection()}).read(["main"]))
        assert len({rule.id for rule in rules}) == 5

    def test_the_statements_are_worded_as_pinned(self) -> None:
        rules, _ = asyncio.run(self.a_reader({"main": self.a_full_protection()}).read(["main"]))
        statements = [rule.statement for rule in rules]
        assert "The check `lint` passes before a merge into `main`." in statements
        assert "The check `unit` passes before a merge into `main`." in statements
        assert "A merge into `main` needs 2 approvals." in statements
        assert "Commits on `main` are signed." in statements
        assert "Force pushes to `main` are refused." in statements

    def test_one_approval_is_written_in_the_singular(self) -> None:
        protection = BranchProtection(branch="main", required_approvals=1)
        rules, _ = asyncio.run(self.a_reader({"main": protection}).read(["main"]))
        assert "A merge into `main` needs 1 approval." in [rule.statement for rule in rules]

    def test_an_unprotected_branch_gives_no_rule_and_no_gap(self) -> None:
        protection = BranchProtection(branch="main", notes=["The branch is not protected."])
        rules, gaps = asyncio.run(self.a_reader({"main": protection}).read(["main"]))
        assert rules == []
        assert gaps == []

    def test_a_forbidden_force_push_alone_gives_no_rule(self) -> None:
        protection = BranchProtection(branch="main", force_push_allowed=False)
        rules, gaps = asyncio.run(self.a_reader({"main": protection}).read(["main"]))
        assert rules == []
        assert gaps == []

    @pytest.mark.parametrize("force_push_allowed", [True])
    def test_an_allowed_force_push_gives_no_force_push_rule(self, force_push_allowed: bool) -> None:
        protection = BranchProtection(branch="main", signed_commits=True, force_push_allowed=force_push_allowed)
        rules, _ = asyncio.run(self.a_reader({"main": protection}).read(["main"]))
        assert [rule.sources[0].setting for rule in rules] == ["signed-commits"]

    def test_branches_are_read_in_order(self) -> None:
        degradation = Degradation(operation="read_branch_protection", reason="No right.", instead="Read it.")
        answers: Dict[str, Union[BranchProtection, Degradation, SEGitHostError]] = {
            "develop": degradation,
            "main": BranchProtection(branch="main", signed_commits=True),
        }
        rules, gaps = asyncio.run(self.a_reader(answers).read(["main", "develop"]))
        assert len(rules) == 1
        assert [gap.subject for gap in gaps] == ["gitlab:branch-protection/develop"]
