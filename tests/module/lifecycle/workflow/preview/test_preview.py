from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.preview.preview import PackPreview
from hscaffold.model.module.lifecycle.workflow.change.change import PackChange
from hscaffold.model.module.lifecycle.workflow.plan.plan import WorkflowUpdatePlan
from hscaffold.model.module.lifecycle.workflow.refusal.enums import PackRefusalReason
from hscaffold.model.module.lifecycle.workflow.refusal.refusal import PackRefusal
from hscaffold.module.lifecycle.workflow.preview.preview import WorkflowUpdatePreview
from tests.module.lifecycle.tty import TtyProbe

TITLE = "Packs and catalogues"
UP_TO_DATE = "Already up to date."
SOURCE = "https://example.com/pack.git"
HOMEPAGE = "https://example.com/pack"
INDEX = "https://example.com/index.git@2026.12"


def a_pin(kind: PackKind, name: str, version: str) -> PackPin:
    return PackPin(
        kind=kind,
        name=name,
        source="https://example.com/pack.git",
        version=version,
        engine=">=0.1",
        signature=PackPin.UNSIGNED,
        hash="sha256:" + "a" * 64,
    )


def a_change(
    folder: Path,
    kind: PackKind = PackKind.WORKFLOW,
    name: str = "default",
    differences: Optional[List[str]] = None,
) -> PackChange:
    preview = PackPreview(pin=a_pin(kind, name, "1.1.0"), files=[f"{name}.yaml"], checkout=folder)
    return PackChange(preview=preview, current=a_pin(kind, name, "1.0.0"), differences=differences or [])


def an_offer(
    folder: Path,
    name: str = "default",
    licence: Optional[str] = None,
    index: Optional[str] = None,
    homepage: Optional[str] = None,
    previous_licence: Optional[str] = None,
    licence_changed: bool = False,
) -> PackChange:
    change = a_change(folder, name=name)
    terms = {"licence": licence, "index": index}
    pin = PackPin.model_validate({**change.preview.pin.model_dump(), **{k: v for k, v in terms.items() if v}})
    offered = {"homepage": homepage, "previous_licence": previous_licence, "licence_changed": licence_changed}
    preview = PackPreview.model_validate(
        {
            "pin": pin,
            "files": change.preview.files,
            "checkout": folder,
            **{k: v for k, v in offered.items() if v},
        }
    )
    return PackChange(preview=preview, current=change.current, differences=[])


def a_refusal(
    reason: PackRefusalReason, kind: PackKind = PackKind.WORKFLOW, name: str = "thorough", detail: str = "why"
) -> PackRefusal:
    return PackRefusal(kind=kind, name=name, reason=reason, detail=detail)


def shown(changes: Optional[List[PackChange]] = None, refusals: Optional[List[PackRefusal]] = None) -> str:
    probe = TtyProbe(interactive=False)
    plan = WorkflowUpdatePlan(changes=changes or [], refusals=refusals or [])
    WorkflowUpdatePreview(TerminalConsole(probe=probe)).display(plan)
    return probe.output.getvalue()


def a_merge(overlaps: int) -> Dict[str, JsonValue]:
    """One merge of the team's extension, as the plan takes it."""
    overlap: Dict[str, JsonValue] = {"base": 40, "extension": 70, "offered": 55}
    found: List[JsonValue] = [{"key": key, "setting": "max-turns", **overlap} for key in ("plan", "waves")[:overlaps]]
    extension: Dict[str, JsonValue] = {
        "name": "mine",
        "version": "1",
        "engine": ">=0.1",
        "extends": "default@>=1,<2",
        "base": "1.0.0",
    }
    return {"extension": extension, "version": "1.1.0", "merge": {"items": [], "overlaps": found}}


def shown_merges(folder: Path, overlaps: int) -> str:
    probe = TtyProbe(interactive=False)
    plan = WorkflowUpdatePlan.model_validate({"changes": [a_change(folder)], "merges": [a_merge(overlaps)]})
    WorkflowUpdatePreview(TerminalConsole(probe=probe)).display(plan)
    return probe.output.getvalue()


def the_line(text: str, part: str) -> str:
    return next(line for line in text.splitlines() if part in line)


def a_term(text: str) -> str:
    badge = TerminalConsole(probe=TtyProbe(interactive=False)).theme.badge(LineKind.INFORMATION, True)
    return f"{badge}   {text}"


def under_the_change(text: str, name: str = "default") -> List[str]:
    lines = text.splitlines()
    start = lines.index(the_line(text, f"pack workflow {name} 1.0.0 -> 1.1.0")) + 1
    following: List[str] = []
    for line in lines[start:]:
        if "pack workflow" in line or "not offered:" in line:
            break
        following.append(line)
    return following


class TestWorkflowUpdatePreview:
    def test_the_title_the_message_and_the_words_of_each_kind(self) -> None:
        assert WorkflowUpdatePreview.TITLE == TITLE
        assert WorkflowUpdatePreview.UP_TO_DATE == UP_TO_DATE
        assert WorkflowUpdatePreview.WORDS == {
            PackKind.CATALOGUE: "catalogue",
            PackKind.WORKFLOW: "pack workflow",
        }

    @pytest.mark.parametrize(
        ("kind", "name", "word"),
        [
            (PackKind.WORKFLOW, "default", "pack workflow"),
            (PackKind.CATALOGUE, "anthropic", "catalogue"),
        ],
    )
    def test_a_change_line_has_its_word_name_and_versions(
        self, tmp_path: Path, kind: PackKind, name: str, word: str
    ) -> None:
        text = shown(changes=[a_change(tmp_path, kind=kind, name=name)])
        assert f"{word} {name} 1.0.0 -> 1.1.0" in text

    def test_a_change_line_holds_each_difference(self, tmp_path: Path) -> None:
        text = shown(changes=[a_change(tmp_path, differences=["adds step lint", "drops step explain"])])
        line = the_line(text, "pack workflow default 1.0.0 -> 1.1.0")
        assert "adds step lint" in line
        assert "drops step explain" in line

    def test_a_change_without_a_difference_ends_with_the_offered_version(self, tmp_path: Path) -> None:
        text = shown(changes=[a_change(tmp_path)])
        assert the_line(text, "pack workflow default").rstrip().endswith("1.0.0 -> 1.1.0")

    def test_an_engine_range_refusal_reads_incompatible_with_its_detail(self) -> None:
        text = shown(refusals=[a_refusal(PackRefusalReason.ENGINE_RANGE, detail="needs engine >=9")])
        assert "workflow thorough incompatible: needs engine >=9" in text
        assert "not offered:" not in text

    @pytest.mark.parametrize(
        "reason",
        [PackRefusalReason.NOT_NEUTRAL, PackRefusalReason.SIGNATURE, PackRefusalReason.UNSIGNED],
    )
    def test_any_other_refusal_reads_not_offered_with_its_detail(self, reason: PackRefusalReason) -> None:
        refusal = a_refusal(reason, kind=PackKind.CATALOGUE, name="anthropic", detail="it was not accepted")
        text = shown(refusals=[refusal])
        assert "catalogue anthropic not offered: it was not accepted" in text
        assert "incompatible:" not in text

    def test_a_plan_with_a_change_has_the_title_and_is_not_up_to_date(self, tmp_path: Path) -> None:
        text = shown(changes=[a_change(tmp_path)])
        assert text.index(TITLE) < text.index("1.0.0 -> 1.1.0")
        assert UP_TO_DATE not in text

    def test_a_plan_with_only_refusals_has_the_title_and_ends_up_to_date(self) -> None:
        text = shown(refusals=[a_refusal(PackRefusalReason.SIGNATURE, detail="bad signature")])
        assert text.index(TITLE) < text.index("not offered: bad signature") < text.index(UP_TO_DATE)
        assert text.rstrip().endswith(UP_TO_DATE)

    def test_an_empty_plan_says_up_to_date_with_no_title(self) -> None:
        text = shown()
        assert text.rstrip().endswith(UP_TO_DATE)
        assert TITLE not in text

    def test_the_lines_carry_the_badge_of_their_kind(self, tmp_path: Path) -> None:
        console = TerminalConsole(probe=TtyProbe(interactive=False))
        text = shown(changes=[a_change(tmp_path)], refusals=[a_refusal(PackRefusalReason.UNSIGNED)])
        assert the_line(text, TITLE).startswith(console.theme.badge(LineKind.INFORMATION, True))
        assert the_line(text, "pack workflow default").startswith(console.theme.badge(LineKind.RUNNING, True))
        assert the_line(text, "not offered:").startswith(console.theme.badge(LineKind.REFUSED, True))

    def test_the_source_licence_and_homepage_follow_the_change_line(self, tmp_path: Path) -> None:
        text = shown(changes=[an_offer(tmp_path, licence="Apache-2.0", homepage=HOMEPAGE)])
        assert under_the_change(text) == [
            a_term(f"source: {SOURCE}"),
            a_term("licence: Apache-2.0"),
            a_term(f"homepage: {HOMEPAGE}"),
        ]

    def test_a_pin_without_a_licence_reads_licence_not_stated(self, tmp_path: Path) -> None:
        text = shown(changes=[an_offer(tmp_path)])
        assert under_the_change(text) == [a_term(f"source: {SOURCE}"), a_term("licence: not stated")]

    def test_the_index_of_a_pin_follows_its_source(self, tmp_path: Path) -> None:
        text = shown(changes=[an_offer(tmp_path, licence="Apache-2.0", index=INDEX)])
        assert under_the_change(text) == [
            a_term(f"source: {SOURCE}"),
            a_term(f"index: {INDEX}"),
            a_term("licence: Apache-2.0"),
        ]

    @pytest.mark.parametrize(
        ("old", "new", "line"),
        [
            ("MIT", "Apache-2.0", "licence changed: MIT -> Apache-2.0"),
            (None, "Apache-2.0", "licence changed: not stated -> Apache-2.0"),
            ("MIT", None, "licence changed: MIT -> not stated"),
        ],
    )
    def test_a_licence_change_is_the_last_line_under_the_change(
        self, tmp_path: Path, old: Optional[str], new: Optional[str], line: str
    ) -> None:
        offer = an_offer(tmp_path, licence=new, previous_licence=old, licence_changed=True)
        assert under_the_change(shown(changes=[offer]))[-1] == a_term(line)

    def test_each_change_is_followed_by_its_own_terms(self, tmp_path: Path) -> None:
        offers = [
            an_offer(tmp_path, name="default", licence="Apache-2.0"),
            an_offer(tmp_path, name="thorough", licence="MIT"),
        ]
        text = shown(changes=offers)
        assert under_the_change(text, "default") == [a_term(f"source: {SOURCE}"), a_term("licence: Apache-2.0")]
        assert under_the_change(text, "thorough") == [a_term(f"source: {SOURCE}"), a_term("licence: MIT")]

    @pytest.mark.parametrize("overlaps", [0, 1, 2])
    def test_a_merge_line_follows_the_packs_and_counts_its_overlaps(self, tmp_path: Path, overlaps: int) -> None:
        text = shown_merges(tmp_path, overlaps)
        line = f"mine extends default: merged with 1.1.0, {overlaps} overlaps."
        assert text.index("pack workflow default 1.0.0 -> 1.1.0") < text.index(line)
        assert text.count("? overlap") == overlaps

    def test_each_overlap_has_its_line_with_keeping_the_extension_recommended(self, tmp_path: Path) -> None:
        text = shown_merges(tmp_path, 2)
        kept = "keep the extension's (recommended), take the base's"
        first = f"? overlap   mine plan max-turns: {kept}"
        second = f"? overlap   mine waves max-turns: {kept}"
        assert text.index("merged with 1.1.0") < text.index(first) < text.index(second)
