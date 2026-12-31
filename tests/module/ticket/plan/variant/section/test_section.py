from __future__ import annotations

import hashlib
import json
import re
from typing import List

import pytest

from hscaffold.model.core.config.personal.variant.enums import VariantPartKind
from hscaffold.model.core.config.personal.variant.part.part import VariantPart
from hscaffold.model.core.config.personal.variant.variant import PersonalVariant
from hscaffold.module.ticket.plan.variant.section.section import PlanVariantSection


class TestPlanVariantSection:
    NONE_LINE = "**Personal variant:** no personal variant"
    WORKFLOW_HASH = "sha256:" + "a" * 64
    OVERRIDE_HASH = "sha256:" + "b" * 64
    RULE_HASH = "sha256:" + "c" * 64
    OTHER_HASH = "sha256:" + "d" * 64

    def _workflow(self, hashed: bool = True) -> VariantPart:
        return VariantPart(
            kind=VariantPartKind.WORKFLOW,
            name="my-pack",
            version="1.2.0",
            hash=self.WORKFLOW_HASH if hashed else None,
        )

    def _override(self, digest: str = OVERRIDE_HASH) -> VariantPart:
        return VariantPart(kind=VariantPartKind.OVERRIDE, name="agents/planner.md", hash=digest)

    def _rule(self) -> VariantPart:
        return VariantPart(kind=VariantPartKind.RULE, name="MY-1", hash=self.RULE_HASH)

    def _variant(self) -> PersonalVariant:
        return PersonalVariant(parts=[self._workflow(), self._override(), self._rule()])

    def _head(self, count: str, digest: str) -> str:
        return f"**Personal variant:** {count} (variant sha256:{digest})"

    def test_the_lines_of_no_variant_say_so(self) -> None:
        assert PlanVariantSection().lines(None) == [self.NONE_LINE]

    def test_a_variant_gives_its_head_line_then_one_line_per_part_in_order(self) -> None:
        section = PlanVariantSection()
        variant = self._variant()

        assert section.lines(variant) == [
            self._head("3 parts", section.digest(variant)),
            f"- workflow `my-pack` version 1.2.0 {self.WORKFLOW_HASH}",
            f"- override `agents/planner.md` {self.OVERRIDE_HASH}",
            f"- rule `MY-1` {self.RULE_HASH}",
        ]

    def test_the_lines_keep_the_order_of_the_variant(self) -> None:
        variant = PersonalVariant(parts=[self._rule(), self._override()])

        assert PlanVariantSection().lines(variant)[1:] == [
            f"- rule `MY-1` {self.RULE_HASH}",
            f"- override `agents/planner.md` {self.OVERRIDE_HASH}",
        ]

    def test_one_part_is_counted_in_the_singular(self) -> None:
        section = PlanVariantSection()
        variant = PersonalVariant(parts=[self._override()])

        assert section.lines(variant)[0] == self._head("1 part", section.digest(variant))

    def test_an_installed_workflow_pack_has_no_hash_on_its_line(self) -> None:
        variant = PersonalVariant(parts=[self._workflow(hashed=False)])

        assert PlanVariantSection().lines(variant)[1:] == ["- workflow `my-pack` version 1.2.0"]

    def test_the_digest_of_no_variant_is_none(self) -> None:
        assert PlanVariantSection().digest(None) == "none"

    def test_the_digest_is_the_sha256_of_the_parts_sorted_by_kind_and_name(self) -> None:
        parts = [self._override(), self._rule(), self._workflow()]
        text = json.dumps(
            [part.model_dump(mode="json") for part in parts],
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        )

        digest = PlanVariantSection().digest(self._variant())

        assert re.fullmatch(r"[0-9a-f]{64}", digest)
        assert digest == hashlib.sha256(text.encode("utf-8")).hexdigest()

    def test_the_digest_does_not_depend_on_the_order_of_the_parts(self) -> None:
        section = PlanVariantSection()
        reordered = PersonalVariant(parts=[self._rule(), self._workflow(), self._override()])

        assert section.digest(reordered) == section.digest(self._variant())

    def test_the_digest_changes_when_one_hash_changes(self) -> None:
        section = PlanVariantSection()
        changed = PersonalVariant(parts=[self._workflow(), self._override(self.OTHER_HASH), self._rule()])

        assert section.digest(changed) != section.digest(self._variant())

    def test_the_digest_is_read_back_from_the_lines_among_others(self) -> None:
        section = PlanVariantSection()
        variant = self._variant()
        lines = ["# Plan", "", "**Plan:** Draft", *section.lines(variant), "", "## Tasks"]

        assert section.recorded(lines) == section.digest(variant)

    @pytest.mark.parametrize(
        "lines",
        [
            [],
            ["# Plan", "- override `agents/planner.md` sha256:" + "b" * 64],
            ["# Plan", "**Personal variant:** no personal variant", ""],
        ],
        ids=["empty", "no-head-line", "the-none-text"],
    )
    def test_no_digest_is_recorded_without_a_head_line(self, lines: List[str]) -> None:
        assert PlanVariantSection().recorded(lines) == "none"

    def test_the_personal_workflow_is_the_name_of_the_hashed_workflow_line(self) -> None:
        section = PlanVariantSection()

        assert section.personal_workflow(["# Plan", *section.lines(self._variant())]) == "my-pack"

    @pytest.mark.parametrize(
        "lines",
        [
            [],
            ["**Personal variant:** no personal variant"],
            ["- workflow `my-pack` version 1.2.0"],
            ["- override `agents/planner.md` sha256:" + "b" * 64, "- rule `MY-1` sha256:" + "c" * 64],
        ],
        ids=["empty", "the-none-text", "installed-pack", "no-workflow-line"],
    )
    def test_there_is_no_personal_workflow_without_a_hashed_workflow_line(self, lines: List[str]) -> None:
        assert PlanVariantSection().personal_workflow(lines) is None

    def test_no_variant_is_described_as_none(self) -> None:
        assert PlanVariantSection().describe(None) == ["Personal variant: none"]

    def test_a_variant_is_described_by_its_count_then_one_line_per_part(self) -> None:
        variant = PersonalVariant(parts=[self._workflow(hashed=False), self._override(), self._rule()])

        described = PlanVariantSection().describe(variant)

        assert described[0] == "Personal variant: 3 part(s)"
        assert [line.strip() for line in described[1:]] == [
            "workflow my-pack 1.2.0",
            f"override agents/planner.md {self.OVERRIDE_HASH}",
            f"rule MY-1 {self.RULE_HASH}",
        ]
        assert all(line == line.rstrip() for line in described)

    @pytest.mark.parametrize("forbidden", [r"/home", r"~", r"\b[A-Za-z]:[\\/]"], ids=["home", "tilde", "drive"])
    def test_no_line_holds_a_home_path_or_a_drive_letter(self, forbidden: str) -> None:
        section = PlanVariantSection()
        written = [*section.lines(self._variant()), *section.describe(self._variant()), *section.lines(None)]

        assert [line for line in written if re.search(forbidden, line)] == []
