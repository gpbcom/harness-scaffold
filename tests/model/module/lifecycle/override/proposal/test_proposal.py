from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.lifecycle.override.enums import OverrideLevel
from hscaffold.model.module.lifecycle.override.figure.figure import ProposalFigures
from hscaffold.model.module.lifecycle.override.proposal.exception import (
    SEInvalidOverrideProposalException,
    SEOverrideProposalInvalidBase,
    SEOverrideProposalInvalidBranch,
    SEOverrideProposalInvalidDifference,
    SEOverrideProposalInvalidFigures,
    SEOverrideProposalInvalidHash,
    SEOverrideProposalInvalidIssueUrl,
    SEOverrideProposalInvalidLevel,
    SEOverrideProposalInvalidRepository,
    SEOverrideProposalInvalidSource,
    SEOverrideProposalInvalidTarget,
    SEOverrideProposalInvalidText,
    SEOverrideProposalLevelMismatch,
)
from hscaffold.model.module.lifecycle.override.proposal.proposal import OverrideProposal
from hscaffold.model.module.lifecycle.override.side.side import FigureSide


class TestOverrideProposal:
    HASH = "sha256:" + "0123456789abcdef" * 4
    ISSUE_URL = "https://github.com/gpbcom/harness-scaffold/issues/new"

    def _project(self) -> Dict[str, JsonValue]:
        return {
            "level": "project",
            "source": "agents/planner.md",
            "target": ".harness/override/agents/planner.md",
            "hash": self.HASH,
            "text": "Plan first.\n",
            "repository": "my-project",
            "base": "develop",
            "branch": "feature/override-planner-01234567",
        }

    def _engine(self) -> Dict[str, JsonValue]:
        data = self._project()
        del data["base"]
        del data["branch"]
        data.update({"level": "engine", "repository": "harness-scaffold", "issue_url": self.ISSUE_URL})
        return data

    def test_defaults(self) -> None:
        proposal = OverrideProposal.model_validate(self._project())

        assert proposal.difference == ""
        assert proposal.figures == ProposalFigures()
        assert proposal.issue_url is None

    def test_full_valid_construction(self) -> None:
        data = self._project()
        data.update(
            {
                "level": "company",
                "source": "  rules/a.md ",
                "target": " override/rules/a.md ",
                "repository": " acme ",
                "base": " develop ",
                "branch": " feature/override-a-01234567 ",
                "difference": "-old\n+new",
                "figures": {"shaped": {"tickets": ["T1.01"]}},
            }
        )

        proposal = OverrideProposal.model_validate(data)

        assert proposal.level is OverrideLevel.COMPANY
        assert proposal.source == "rules/a.md"
        assert proposal.target == "override/rules/a.md"
        assert proposal.hash == self.HASH
        assert proposal.text.startswith("Plan first.")
        assert proposal.repository == "acme"
        assert proposal.base == "develop"
        assert proposal.branch == "feature/override-a-01234567"
        assert "+new" in proposal.difference
        assert proposal.figures == ProposalFigures(shaped=FigureSide(tickets=["T1.01"]))
        assert proposal.issue_url is None

    def test_none_becomes_the_default(self) -> None:
        project = self._project()
        project.update({"difference": None, "figures": None, "issue_url": None})
        engine = self._engine()
        engine.update({"base": None, "branch": None})

        proposal = OverrideProposal.model_validate(project)
        upstream = OverrideProposal.model_validate(engine)

        assert proposal.difference == ""
        assert proposal.figures == ProposalFigures()
        assert proposal.issue_url is None
        assert upstream.base is None
        assert upstream.branch is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("level", "team", SEOverrideProposalInvalidLevel),
            ("level", "", SEOverrideProposalInvalidLevel),
            ("level", 5, SEOverrideProposalInvalidLevel),
            ("level", None, SEOverrideProposalInvalidLevel),
            ("source", "", SEOverrideProposalInvalidSource),
            ("source", "   ", SEOverrideProposalInvalidSource),
            ("source", "/home/someone/agents/planner.md", SEOverrideProposalInvalidSource),
            ("source", "~/agents/planner.md", SEOverrideProposalInvalidSource),
            ("source", 5, SEOverrideProposalInvalidSource),
            ("source", None, SEOverrideProposalInvalidSource),
            ("target", "", SEOverrideProposalInvalidTarget),
            ("target", "/etc/planner.md", SEOverrideProposalInvalidTarget),
            ("target", "C:/planner.md", SEOverrideProposalInvalidTarget),
            ("target", "../planner.md", SEOverrideProposalInvalidTarget),
            ("target", "agents/../planner.md", SEOverrideProposalInvalidTarget),
            ("target", 5, SEOverrideProposalInvalidTarget),
            ("target", None, SEOverrideProposalInvalidTarget),
            ("hash", "", SEOverrideProposalInvalidHash),
            ("hash", "0" * 64, SEOverrideProposalInvalidHash),
            ("hash", "sha1:" + "0" * 64, SEOverrideProposalInvalidHash),
            ("hash", "sha256:" + "0" * 63, SEOverrideProposalInvalidHash),
            ("hash", "sha256:" + "0" * 65, SEOverrideProposalInvalidHash),
            ("hash", "sha256:" + "A" * 64, SEOverrideProposalInvalidHash),
            ("hash", "sha256:" + "g" * 64, SEOverrideProposalInvalidHash),
            ("hash", 5, SEOverrideProposalInvalidHash),
            ("hash", None, SEOverrideProposalInvalidHash),
            ("text", 5, SEOverrideProposalInvalidText),
            ("text", None, SEOverrideProposalInvalidText),
            ("repository", "", SEOverrideProposalInvalidRepository),
            ("repository", "   ", SEOverrideProposalInvalidRepository),
            ("repository", 5, SEOverrideProposalInvalidRepository),
            ("repository", None, SEOverrideProposalInvalidRepository),
            ("base", "", SEOverrideProposalInvalidBase),
            ("base", 5, SEOverrideProposalInvalidBase),
            ("branch", "", SEOverrideProposalInvalidBranch),
            ("branch", "develop", SEOverrideProposalInvalidBranch),
            ("branch", "override-planner", SEOverrideProposalInvalidBranch),
            ("branch", "bugfix/override-planner", SEOverrideProposalInvalidBranch),
            ("branch", 5, SEOverrideProposalInvalidBranch),
            ("difference", 5, SEOverrideProposalInvalidDifference),
            ("difference", True, SEOverrideProposalInvalidDifference),
            ("figures", 5, SEOverrideProposalInvalidFigures),
            ("figures", "not measured", SEOverrideProposalInvalidFigures),
            ("issue_url", "", SEOverrideProposalInvalidIssueUrl),
            ("issue_url", "http://github.com/gpbcom/harness-scaffold/issues/new", SEOverrideProposalInvalidIssueUrl),
            ("issue_url", "github.com/issues/new", SEOverrideProposalInvalidIssueUrl),
            ("issue_url", 5, SEOverrideProposalInvalidIssueUrl),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = self._project()
        data[field] = value

        with pytest.raises(exception):
            OverrideProposal.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = self._project()
        data["unknown"] = 1

        with pytest.raises(ValidationError):
            OverrideProposal.model_validate(data)

    @pytest.mark.parametrize("level", list(OverrideLevel))
    def test_round_trip(self, level: OverrideLevel) -> None:
        data = self._engine() if level is OverrideLevel.ENGINE else self._project()
        data["level"] = level.value
        data["figures"] = {"shaped": {"tickets": ["T1.01"], "tokens": 3}}
        proposal = OverrideProposal.model_validate(data)

        assert OverrideProposal.model_validate(proposal.model_dump()) == proposal
        assert OverrideProposal.model_validate_json(proposal.model_dump_json()) == proposal

    def test_an_engine_proposal_holds_its_issue_address(self) -> None:
        proposal = OverrideProposal.model_validate(self._engine())

        assert proposal.level is OverrideLevel.ENGINE
        assert proposal.issue_url == self.ISSUE_URL
        assert proposal.base is None
        assert proposal.branch is None

    @pytest.mark.parametrize(
        "changes",
        [
            {"issue_url": None},
            {"base": "develop"},
            {"branch": "feature/override-planner-01234567"},
        ],
    )
    def test_an_engine_proposal_needs_an_issue_address_and_no_base_or_branch(
        self, changes: Dict[str, JsonValue]
    ) -> None:
        data = self._engine()
        data.update(changes)

        with pytest.raises(SEOverrideProposalLevelMismatch):
            OverrideProposal.model_validate(data)

    @pytest.mark.parametrize("level", [OverrideLevel.COMPANY, OverrideLevel.PROJECT])
    @pytest.mark.parametrize(
        "changes",
        [
            {"base": None},
            {"branch": None},
            {"issue_url": "https://github.com/gpbcom/harness-scaffold/issues/new"},
        ],
    )
    def test_a_project_or_company_proposal_needs_a_base_and_a_branch_and_no_issue_address(
        self, level: OverrideLevel, changes: Dict[str, JsonValue]
    ) -> None:
        data = self._project()
        data["level"] = level.value
        data.update(changes)

        with pytest.raises(SEOverrideProposalLevelMismatch):
            OverrideProposal.model_validate(data)

    def test_the_hash_pattern_and_the_branch_prefix_are_fixed(self) -> None:
        assert OverrideProposal.HASH_PATTERN == r"^sha256:[0-9a-f]{64}$"
        assert OverrideProposal.BRANCH_PREFIX == "feature/"

    @pytest.mark.parametrize(
        "exception",
        [
            SEOverrideProposalInvalidBase,
            SEOverrideProposalInvalidBranch,
            SEOverrideProposalInvalidDifference,
            SEOverrideProposalInvalidFigures,
            SEOverrideProposalInvalidHash,
            SEOverrideProposalInvalidIssueUrl,
            SEOverrideProposalInvalidLevel,
            SEOverrideProposalInvalidRepository,
            SEOverrideProposalInvalidSource,
            SEOverrideProposalInvalidTarget,
            SEOverrideProposalInvalidText,
            SEOverrideProposalLevelMismatch,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidOverrideProposalException)
        assert issubclass(SEInvalidOverrideProposalException, SEInvalidModelException)
