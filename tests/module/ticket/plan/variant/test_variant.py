from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional

import pytest

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.personal.method.method import PersonalMethod
from hscaffold.model.core.config.personal.variant.enums import VariantPartKind
from hscaffold.model.core.config.personal.variant.variant import PersonalVariant
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.module.ticket.plan.variant.eligibility.eligibility import PersonalVariantEligibility
from hscaffold.module.ticket.plan.variant.exception import (
    SEPersonalVariantInsideRepository,
    SEPersonalVariantRefused,
    SEPersonalVariantUnreadable,
)
from hscaffold.module.ticket.plan.variant.variant import PersonalVariantResolver
from tests.module.ticket.plan.variant.helpers import (
    PACK_RULE,
    PACK_RULE_OFF,
    PERSONAL_PACK,
    PERSONAL_RULE,
    PROJECT_RULE,
    TICKET,
    a_brief,
    a_claim,
    a_file,
    a_hash,
    a_method,
    a_pack,
    a_project,
    a_rule,
    the_settings,
    the_tree,
)


class TestPersonalVariantResolver:
    def _read(
        self,
        tmp_path: Path,
        workflow: Optional[str] = None,
        overrides: Optional[Path] = None,
        rules: Optional[Path] = None,
        config: Optional[HarnessConfig] = None,
    ) -> Optional[PersonalVariant]:
        root = tmp_path / "project"
        config = config if config else a_project(root)
        method = PersonalMethod.model_validate(
            a_method(
                workflow=workflow,
                overrides=str(overrides) if overrides else None,
                rules=[str(rules)] if rules else None,
            )
        )
        return PersonalVariantResolver(root, home=tmp_path / "home").read(config, method)

    def test_an_empty_method_gives_no_variant(self, tmp_path: Path) -> None:
        assert self._read(tmp_path) is None

    def test_a_missing_overrides_folder_gives_no_variant(self, tmp_path: Path) -> None:
        assert self._read(tmp_path, overrides=tmp_path / "absent") is None

    def test_one_brief_gives_one_override_part_and_one_brief(self, tmp_path: Path) -> None:
        folder = tmp_path / "method"
        path = a_brief(folder, "planner", "Ask about the migration first.\n")

        variant = self._read(tmp_path, overrides=folder)

        assert variant is not None
        [part] = variant.parts
        assert (part.kind, part.name, part.version, part.hash) == (
            VariantPartKind.OVERRIDE,
            "agents/planner.md",
            None,
            a_hash(path),
        )
        [brief] = variant.briefs
        assert (brief.kind, brief.text) == (AgentKind.PLANNER, "Ask about the migration first.")
        assert variant.pack is None

    def test_dot_files_are_ignored(self, tmp_path: Path) -> None:
        folder = tmp_path / "method"
        a_brief(folder, "planner", "Ask first.\n")
        a_file(folder / "agents" / ".planner.md.swp", "swap")
        a_file(folder / ".DS_Store", "junk")

        variant = self._read(tmp_path, overrides=folder)

        assert variant is not None
        assert [part.name for part in variant.parts] == ["agents/planner.md"]

    def test_a_personal_pack_is_read_from_the_packs_folder_with_a_version_and_a_hash(self, tmp_path: Path) -> None:
        folder = tmp_path / "method"
        path = a_pack(folder)

        variant = self._read(tmp_path, workflow=PERSONAL_PACK, overrides=folder)

        assert variant is not None
        [part] = variant.parts
        assert (part.kind, part.name, part.version, part.hash) == (
            VariantPartKind.WORKFLOW,
            PERSONAL_PACK,
            "1",
            a_hash(path),
        )
        assert variant.pack is not None
        assert variant.pack.name == PERSONAL_PACK
        assert variant.briefs == []

    def test_an_installed_pack_with_no_personal_file_has_a_version_and_no_hash(self, tmp_path: Path) -> None:
        variant = self._read(tmp_path, workflow="quick")

        assert variant is not None
        [part] = variant.parts
        assert (part.kind, part.name, part.version, part.hash) == (VariantPartKind.WORKFLOW, "quick", "1", None)
        assert variant.pack is not None
        assert variant.pack.name == "quick"

    def test_the_parts_are_the_workflow_then_the_overrides_then_the_rules(self, tmp_path: Path) -> None:
        folder = tmp_path / "method"
        a_pack(folder)
        a_brief(folder, "planner", "Plan small.\n")
        a_brief(folder, "implementer", "Name things well.\n")
        rule = a_rule(tmp_path / "rules")

        variant = self._read(tmp_path, workflow=PERSONAL_PACK, overrides=folder, rules=rule)

        assert variant is not None
        assert [(part.kind, part.name) for part in variant.parts] == [
            (VariantPartKind.WORKFLOW, PERSONAL_PACK),
            (VariantPartKind.OVERRIDE, "agents/implementer.md"),
            (VariantPartKind.OVERRIDE, "agents/planner.md"),
            (VariantPartKind.RULE, PERSONAL_RULE),
        ]
        assert variant.parts[-1].hash == a_hash(rule)
        assert variant.parts[-1].version is None

    def test_a_personal_pack_without_the_code_review_is_refused(self, tmp_path: Path) -> None:
        folder = tmp_path / "method"
        a_pack(folder, code_review=False)

        with pytest.raises(SEPersonalVariantRefused) as refused:
            self._read(tmp_path, workflow=PERSONAL_PACK, overrides=folder)

        message = f"{refused.value.cause} {refused.value.action}"
        assert PERSONAL_PACK in message
        assert "method.workflow" in message

    def test_an_unknown_pack_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEPersonalVariantRefused) as refused:
            self._read(tmp_path, workflow="no-such-pack")

        assert "no-such-pack" in f"{refused.value.cause} {refused.value.action}"

    @pytest.mark.parametrize("rule_id", [PROJECT_RULE, PACK_RULE, PACK_RULE_OFF])
    def test_a_rule_with_the_id_of_a_project_or_pack_rule_is_refused(self, tmp_path: Path, rule_id: str) -> None:
        rule = a_rule(tmp_path / "rules", rule_id)

        with pytest.raises(SEPersonalVariantRefused) as refused:
            self._read(tmp_path, rules=rule)

        assert rule_id in refused.value.cause

    @pytest.mark.parametrize("text", [None, "id: [unclosed\n"], ids=["missing", "not-yaml"])
    def test_a_rule_file_that_cannot_be_read_is_refused(self, tmp_path: Path, text: Optional[str]) -> None:
        path = tmp_path / "rules" / f"{PERSONAL_RULE}.yaml"
        if text is not None:
            a_file(path, text)

        with pytest.raises(SEPersonalVariantUnreadable):
            self._read(tmp_path, rules=path)

    def test_an_overrides_folder_inside_the_project_is_refused(self, tmp_path: Path) -> None:
        folder = tmp_path / "project" / "method"
        a_brief(folder, "planner", "Ask first.\n")

        with pytest.raises(SEPersonalVariantInsideRepository):
            self._read(tmp_path, overrides=folder)

    def test_a_rule_inside_the_project_is_refused(self, tmp_path: Path) -> None:
        rule = a_rule(tmp_path / "project" / "rules")

        with pytest.raises(SEPersonalVariantInsideRepository):
            self._read(tmp_path, rules=rule)

    def test_a_leading_tilde_is_the_given_home(self, tmp_path: Path) -> None:
        home = tmp_path / "home"
        a_brief(home / "method", "planner", "Ask first.\n")
        a_rule(home / "method-rules")
        root = tmp_path / "project"
        config = a_project(root)
        method = PersonalMethod.model_validate(
            a_method(overrides="~/method", rules=[f"~/method-rules/{PERSONAL_RULE}.yaml"])
        )
        resolver = PersonalVariantResolver(root, home=home)

        variant = resolver.read(config, method)

        assert resolver.folder(method) == home / "method"
        assert resolver.packs_folder(method) == home / "method" / "packs"
        assert variant is not None
        assert [part.name for part in variant.parts] == ["agents/planner.md", PERSONAL_RULE]

    def test_the_same_files_give_the_same_variant(self, tmp_path: Path) -> None:
        folder = tmp_path / "method"
        a_pack(folder)
        a_brief(folder, "planner", "Plan small.\n")
        rule = a_rule(tmp_path / "rules")
        config = a_project(tmp_path / "project")

        first = self._read(tmp_path, workflow=PERSONAL_PACK, overrides=folder, rules=rule, config=config)
        second = self._read(tmp_path, workflow=PERSONAL_PACK, overrides=folder, rules=rule, config=config)

        assert first == second

    def test_nothing_is_written_below_the_project_root(self, tmp_path: Path) -> None:
        folder = tmp_path / "method"
        a_pack(folder)
        a_brief(folder, "planner", "Plan small.\n")
        rule = a_rule(tmp_path / "rules")
        root = tmp_path / "project"
        config = a_project(root)
        before = the_tree(root)

        self._read(tmp_path, workflow=PERSONAL_PACK, overrides=folder, rules=rule, config=config)

        assert the_tree(root) == before

    @pytest.mark.parametrize(("environment", "applies"), [({"CI": "true"}, False), ({}, True)], ids=["ci", "own"])
    def test_a_ticket_has_the_variant_only_when_it_is_eligible(
        self, tmp_path: Path, environment: Dict[str, str], applies: bool
    ) -> None:
        home = tmp_path / "home"
        root = tmp_path / "project"
        folder = tmp_path / "method"
        a_brief(folder, "planner", "Ask first.\n")
        config = a_project(root)
        a_claim(root)
        settings = the_settings(home, a_method(overrides=str(folder)))
        eligibility = PersonalVariantEligibility(root, settings=settings, environment=environment)
        resolver = PersonalVariantResolver(root, settings=settings, eligibility=eligibility, home=home)

        variant = resolver.for_ticket(TICKET, config)

        assert (variant is not None) is applies
        if variant is not None:
            assert [part.name for part in variant.parts] == ["agents/planner.md"]
