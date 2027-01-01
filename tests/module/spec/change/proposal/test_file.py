from __future__ import annotations

import re
from datetime import date
from pathlib import Path

import pytest

from hscaffold.model.module.spec.change.enums import SpecChangeState
from hscaffold.module.spec.change.exception import SESpecChangeProposalInvalid
from hscaffold.module.spec.change.proposal.file import SpecChangeProposalFile

BASE = {"UC-F4-03": "sha256:" + "a" * 64, "BR-F4-02": "sha256:" + "b" * 64}
PAGE = "# 📏 BR-F4-12 A new rule\n\n**Status:** 🔄 proposed\n\n## Purpose\n\nThe statement."
BREADCRUMB = "🏠 [Home](../README.md) › 📏 [Rules](README.md) › 📏 BR-F4-12 A new rule"
FOOTER = "---\n\n⬅️ [Prev](prev.md) · ⬆️ [Up](README.md) · ➡️ [Next](next.md)"


def a_block(spec_id: str, page: str = PAGE, fence: str = "````", language: str = "markdown") -> str:
    return f"### {spec_id}\n\n{fence}{language}\n{page}\n{fence}\n"


def a_proposal(
    added: str = "BR-F4-12",
    modified: str = "UC-F4-03",
    removed: str = "BR-F4-99",
    blocks: str = "",
    state: str = "open",
    sections: str = "AMR",
    extra: str = "",
) -> str:
    rows = {
        "A": f"| {added} | [text](#{added.lower()}) |\n" if added else "",
        "M": f"| {modified} | [text](#{modified.lower()}) |\n" if modified else "",
        "R": f"| {removed} | no longer needed |\n" if removed else "",
    }
    names = {"A": "Added", "M": "Modified", "R": "Removed"}
    text = f"# Change proposal T2.13\n\n- ticket: T2.13\n- state: {state}\n{extra}\nFill it in.\n\n"
    for key in "AMR":
        if key in sections:
            text += f"## {names[key]}\n\n| ID | Text |\n| --- | --- |\n{rows[key]}\nOne row per page.\n\n"
        if key == "M" and "A" in sections:
            text += blocks
    text += "## Base\n\n<details>\n<summary>Base</summary>\n\n| ID | Digest |\n| --- | --- |\n"
    for spec_id, digest in BASE.items():
        text += f"| {spec_id} | {digest} |\n"
    return text + "\n</details>\n"


def a_filled() -> str:
    blocks = a_block("BR-F4-12") + "\n" + a_block("UC-F4-03", PAGE.replace("BR-F4-12", "UC-F4-03"))
    return a_proposal(blocks=blocks)


class TestFile:
    def test_a_new_text_holds_the_ticket_the_open_state_and_the_tables(self) -> None:
        text = SpecChangeProposalFile().new_text("T2.13", BASE)
        assert "- ticket: T2.13" in text
        assert "- state: open" in text
        for heading in ("## Added", "## Modified", "## Removed", "## Base"):
            assert heading in text
        assert text.count("| ID | Text |") == 3
        assert "<details>" in text

    def test_a_new_text_holds_one_base_row_per_page(self) -> None:
        text = SpecChangeProposalFile().new_text("T2.13", BASE)
        for spec_id, digest in BASE.items():
            assert f"| {spec_id} | {digest} |" in text

    def test_parsing_a_new_text_is_refused_for_it_has_no_item(self) -> None:
        text = SpecChangeProposalFile().new_text("T2.13", BASE)
        with pytest.raises(SESpecChangeProposalInvalid):
            SpecChangeProposalFile().parse(text, "T2.13.md")

    def test_a_filled_proposal_is_parsed(self) -> None:
        proposal = SpecChangeProposalFile().parse(a_filled(), "T2.13.md")
        assert proposal.ticket == "T2.13"
        assert proposal.state is SpecChangeState.OPEN
        assert proposal.merged_at is None
        assert [item.id for item in proposal.added] == ["BR-F4-12"]
        assert [item.id for item in proposal.modified] == ["UC-F4-03"]
        assert proposal.removed == ["BR-F4-99"]
        assert proposal.added[0].text.strip() == PAGE
        assert {entry.key: entry.value for entry in proposal.base} == BASE

    def test_a_merged_proposal_keeps_its_date(self) -> None:
        text = a_proposal(blocks=a_block("BR-F4-12"), state="merged", extra="- merged-at: 2026-12-11\n", modified="")
        proposal = SpecChangeProposalFile().parse(text, "T2.13.md")
        assert proposal.state is SpecChangeState.MERGED
        assert proposal.merged_at == date(2026, 12, 11)

    def test_a_pasted_breadcrumb_and_footer_are_dropped(self) -> None:
        pasted = f"{BREADCRUMB}\n\n{PAGE}\n\n{FOOTER}"
        text = a_proposal(blocks=a_block("BR-F4-12", pasted), modified="")
        item = SpecChangeProposalFile().parse(text, "T2.13.md").added[0]
        assert item.text.strip() == PAGE

    def test_a_fence_inside_an_item_text_is_kept(self) -> None:
        inner = PAGE + "\n\n```mermaid\nflowchart TD\n  A --> B\n```"
        text = a_proposal(blocks=a_block("BR-F4-12", inner), modified="")
        item = SpecChangeProposalFile().parse(text, "T2.13.md").added[0]
        assert "```mermaid\nflowchart TD\n  A --> B\n```" in item.text

    def test_a_row_with_no_block_is_refused_naming_the_item(self) -> None:
        text = a_proposal(blocks=a_block("BR-F4-12"))
        with pytest.raises(SESpecChangeProposalInvalid, match="UC-F4-03"):
            SpecChangeProposalFile().parse(text, "T2.13.md")

    def test_a_block_with_no_row_is_refused_naming_the_item(self) -> None:
        text = a_proposal(blocks=a_block("BR-F4-12") + a_block("UC-F4-03") + a_block("BR-F4-50"))
        with pytest.raises(SESpecChangeProposalInvalid, match="BR-F4-50"):
            SpecChangeProposalFile().parse(text, "T2.13.md")

    def test_a_block_with_no_fence_is_refused_naming_the_item(self) -> None:
        text = a_proposal(blocks=a_block("BR-F4-12") + "### UC-F4-03\n\nNo fence here.\n")
        with pytest.raises(SESpecChangeProposalInvalid, match="UC-F4-03"):
            SpecChangeProposalFile().parse(text, "T2.13.md")

    def test_an_unknown_state_is_refused(self) -> None:
        text = a_proposal(blocks=a_block("BR-F4-12") + a_block("UC-F4-03"), state="pending")
        with pytest.raises(SESpecChangeProposalInvalid):
            SpecChangeProposalFile().parse(text, "T2.13.md")

    @pytest.mark.parametrize(("sections", "name"), [("AM", "Removed"), ("AR", "Modified"), ("MR", "Added")])
    def test_a_missing_section_is_refused_naming_it(self, sections: str, name: str) -> None:
        text = a_proposal(blocks=a_block("BR-F4-12") + a_block("UC-F4-03"), sections=sections)
        with pytest.raises(SESpecChangeProposalInvalid, match=name):
            SpecChangeProposalFile().parse(text, "T2.13.md")

    def test_an_id_listed_twice_is_refused_naming_it(self) -> None:
        text = a_proposal(modified="BR-F4-12", blocks=a_block("BR-F4-12"))
        with pytest.raises(SESpecChangeProposalInvalid, match="BR-F4-12"):
            SpecChangeProposalFile().parse(text, "T2.13.md")

    def test_changing_the_state_changes_only_the_state_and_merged_at_lines(self) -> None:
        text = a_filled()
        result = SpecChangeProposalFile().with_state(text, SpecChangeState.MERGED, date(2026, 12, 11))
        assert "- state: merged" in result
        assert "- merged-at: 2026-12-11" in result
        kept = [line for line in result.split("\n") if not re.match(r"- (state|merged-at):", line)]
        assert kept == [line for line in text.split("\n") if not line.startswith("- state:")]

    @pytest.mark.parametrize("ending", ["\n", "\r\n"])
    def test_changing_the_state_keeps_the_other_bytes(self, ending: str) -> None:
        text = a_filled().replace("\n", ending)
        result = SpecChangeProposalFile().with_state(text, SpecChangeState.ARCHIVED)
        assert result == text.replace("- state: open", "- state: archived")

    def test_changing_the_state_without_a_date_keeps_an_existing_merged_at_line(self) -> None:
        text = a_proposal(blocks=a_block("BR-F4-12"), state="merged", extra="- merged-at: 2026-12-11\n", modified="")
        result = SpecChangeProposalFile().with_state(text, SpecChangeState.ARCHIVED)
        assert "- state: archived" in result
        assert "- merged-at: 2026-12-11" in result

    def test_a_file_that_is_not_utf8_is_refused(self, tmp_path: Path) -> None:
        path = tmp_path / "T2.13.md"
        path.write_bytes(b"# Change proposal \xff\xfe\n")
        with pytest.raises(SESpecChangeProposalInvalid):
            SpecChangeProposalFile().read(path)

    def test_a_file_is_read_and_parsed(self, tmp_path: Path) -> None:
        path = tmp_path / "T2.13.md"
        path.write_text(a_filled(), encoding="utf-8")
        proposal = SpecChangeProposalFile().read(path)
        assert [item.id for item in proposal.added] == ["BR-F4-12"]
