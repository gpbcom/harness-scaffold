from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.module.ticket.plan.variant.exception import (
    SEPersonalVariantInsideRepository,
    SEPersonalVariantRefused,
)
from hscaffold.module.ticket.plan.variant.guard.guard import PersonalVariantGuard


def a_definition(rule_id: str) -> RuleDefinition:
    return RuleDefinition.model_validate(
        {
            "id": rule_id,
            "examples": {"broken": "a.py", "clean": "b.py"},
            "enforcers": [{"kind": "pattern", "what": "forbids it", "pattern": "TODO"}],
        }
    )


class TestPersonalVariantGuard:
    @pytest.mark.parametrize("path", ["outside", "outside/notes.yaml", "repo-notes/file.yaml", "repo/../outside"])
    def test_a_path_outside_the_repository_passes(self, tmp_path: Path, path: str) -> None:
        root = tmp_path / "repo"
        root.mkdir()

        PersonalVariantGuard().check_outside(tmp_path / path, root)

    @pytest.mark.parametrize("path", ["repo", "repo/sub/file.yaml", "outside/../repo/file.yaml"])
    def test_a_path_inside_the_repository_is_refused(self, tmp_path: Path, path: str) -> None:
        root = tmp_path / "repo"
        root.mkdir()
        (tmp_path / "outside").mkdir()

        with pytest.raises(SEPersonalVariantInsideRepository):
            PersonalVariantGuard().check_outside(tmp_path / path, root)

    @pytest.mark.parametrize("path", ["link", "link/file.yaml"])
    def test_a_symlink_into_the_repository_is_refused(self, tmp_path: Path, path: str) -> None:
        root = tmp_path / "repo"
        root.mkdir()
        (tmp_path / "link").symlink_to(root, target_is_directory=True)

        with pytest.raises(SEPersonalVariantInsideRepository):
            PersonalVariantGuard().check_outside(tmp_path / path, root)

    @pytest.mark.parametrize(
        ("relative", "kind"),
        [("agents/planner.md", AgentKind.PLANNER), ("agents/test-writer.md", AgentKind.TEST_WRITER)],
    )
    def test_an_agent_brief_overrides_its_kind(self, relative: str, kind: AgentKind) -> None:
        assert PersonalVariantGuard().check_override(relative) == kind

    @pytest.mark.parametrize(
        "relative",
        ["agents/unknown.md", "agents/planner.txt", "neutral/agents/planner.md", "agents/sub/planner.md"],
    )
    def test_an_override_that_is_no_agent_brief_is_refused_by_name(self, relative: str) -> None:
        with pytest.raises(SEPersonalVariantRefused) as error:
            PersonalVariantGuard().check_override(relative)

        assert relative in error.value.cause

    def test_a_rule_with_a_new_id_passes(self) -> None:
        PersonalVariantGuard().check_rule(a_definition("MINE-1"), ["TKT-1", "PACK-1"])

    @pytest.mark.parametrize("rule_id", ["TKT-1", "PACK-1"])
    def test_a_rule_that_takes_an_existing_id_is_refused_by_name(self, rule_id: str) -> None:
        with pytest.raises(SEPersonalVariantRefused) as error:
            PersonalVariantGuard().check_rule(a_definition(rule_id), ["TKT-1", "PACK-1"])

        assert rule_id in error.value.cause
