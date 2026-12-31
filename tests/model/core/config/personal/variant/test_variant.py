from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.model.core.config.personal.variant.brief.brief import VariantBrief
from hscaffold.model.core.config.personal.variant.enums import VariantPartKind
from hscaffold.model.core.config.personal.variant.exception import (
    SEPersonalVariantInvalidBriefs,
    SEPersonalVariantInvalidPack,
    SEPersonalVariantInvalidParts,
)
from hscaffold.model.core.config.personal.variant.part.part import VariantPart
from hscaffold.model.core.config.personal.variant.variant import PersonalVariant
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class TestPersonalVariant:
    HASH = "sha256:" + "a" * 64

    def test_defaults(self) -> None:
        variant = PersonalVariant()

        assert variant.parts == []
        assert variant.briefs == []
        assert variant.pack is None
        assert variant.empty is True

    def test_full_valid_construction(self) -> None:
        pack = WorkflowPackFile().read("default")
        workflow = VariantPart(kind=VariantPartKind.WORKFLOW, name=pack.name, version=pack.version)
        rule = VariantPart(kind=VariantPartKind.RULE, name="TKT-3", hash=self.HASH)
        brief = VariantBrief(kind=AgentKind.REVIEWER, text="Check the names first.")

        variant = PersonalVariant(parts=[workflow, rule], briefs=[brief], pack=pack)

        assert variant.parts == [workflow, rule]
        assert variant.briefs == [brief]
        assert variant.pack == pack
        assert variant.empty is False

    def test_mappings_are_read_as_parts_and_briefs(self) -> None:
        variant = PersonalVariant.model_validate(
            {
                "parts": [{"kind": "override", "name": "agents/reviewer.md", "hash": self.HASH}],
                "briefs": [{"kind": "reviewer", "text": "Check the names first."}],
            }
        )

        assert variant.parts == [VariantPart(kind=VariantPartKind.OVERRIDE, name="agents/reviewer.md", hash=self.HASH)]
        assert variant.briefs == [VariantBrief(kind=AgentKind.REVIEWER, text="Check the names first.")]

    def test_a_variant_with_briefs_but_no_parts_is_empty(self) -> None:
        brief = VariantBrief(kind=AgentKind.REVIEWER, text="Check the names first.")

        assert PersonalVariant(briefs=[brief]).empty is True

    def test_none_becomes_the_default(self) -> None:
        variant = PersonalVariant.model_validate({"parts": None, "briefs": None, "pack": None})

        assert variant == PersonalVariant()

    @pytest.mark.parametrize("value", ["parts", 7, True, {"kind": "rule"}, ["TKT-3"], [7]])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEPersonalVariantInvalidParts):
            PersonalVariant.model_validate({"parts": value})

    @pytest.mark.parametrize("value", ["briefs", 7, True, {"kind": "reviewer"}, ["reviewer"], [7]])
    def test_bad_briefs_are_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEPersonalVariantInvalidBriefs):
            PersonalVariant.model_validate({"briefs": value})

    @pytest.mark.parametrize("value", ["default", 7, True, ["default"]])
    def test_a_bad_pack_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEPersonalVariantInvalidPack):
            PersonalVariant.model_validate({"pack": value})

    def test_two_briefs_of_one_kind_are_refused(self) -> None:
        briefs = [
            VariantBrief(kind=AgentKind.REVIEWER, text="Check the names first."),
            VariantBrief(kind=AgentKind.REVIEWER, text="Check the tests first."),
        ]

        with pytest.raises(SEPersonalVariantInvalidBriefs):
            PersonalVariant(briefs=briefs)

    def test_two_workflow_parts_are_refused(self) -> None:
        parts = [
            VariantPart(kind=VariantPartKind.WORKFLOW, name="default", version="1"),
            VariantPart(kind=VariantPartKind.WORKFLOW, name="careful", version="1"),
        ]

        with pytest.raises(SEPersonalVariantInvalidParts):
            PersonalVariant(parts=parts)

    @pytest.mark.parametrize(
        ("kind", "name", "version"),
        [
            (None, None, None),
            (VariantPartKind.WORKFLOW, "careful", None),
            (VariantPartKind.WORKFLOW, None, "999"),
            (VariantPartKind.RULE, None, None),
        ],
    )
    def test_a_pack_without_its_workflow_part_is_refused(
        self, kind: Optional[VariantPartKind], name: Optional[str], version: Optional[str]
    ) -> None:
        pack = WorkflowPackFile().read("default")
        parts: List[VariantPart] = []
        if kind is VariantPartKind.WORKFLOW:
            parts = [VariantPart(kind=kind, name=name or pack.name, version=version or pack.version)]
        elif kind is VariantPartKind.RULE:
            parts = [VariantPart(kind=kind, name=pack.name, hash=self.HASH)]

        with pytest.raises(SEPersonalVariantInvalidPack):
            PersonalVariant(parts=parts, pack=pack)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            PersonalVariant.model_validate({"parts": [], "owner": "ana"})

    def test_round_trip(self) -> None:
        pack = WorkflowPackFile().read("default")
        variant = PersonalVariant(
            parts=[VariantPart(kind=VariantPartKind.WORKFLOW, name=pack.name, version=pack.version)],
            briefs=[VariantBrief(kind=AgentKind.PLANNER, text="Keep the tasks small.")],
            pack=pack,
        )

        assert PersonalVariant.model_validate(variant.model_dump()) == variant
