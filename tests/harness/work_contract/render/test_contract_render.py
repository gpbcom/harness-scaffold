from __future__ import annotations

# Standard library imports
import json

# Third-party imports
import pytest

# First-party imports
from tests.harness.work_contract.render.helpers import a_contract, load_render, row_of


class TestContractRender:
    def test_the_state_the_version_and_the_starting_commit_are_shown(self) -> None:
        text = load_render().render_markdown(a_contract())
        assert "Proposed" in text
        assert "3" in text
        assert "abc1234def" in text

    def test_each_criterion_is_shown_with_its_check(self) -> None:
        text = load_render().render_markdown(a_contract())
        assert "The report lists every order." in text
        assert "pytest tests/test_a.py" in text

    def test_the_shared_contracts_are_shown(self) -> None:
        text = load_render().render_markdown(a_contract())
        assert "OrderList" in text
        assert "GET /v1/orders returns a list" in text

    @pytest.mark.parametrize(
        ("path", "owner"),
        [("src/a.py", "Backend Engineer"), ("tests/test_a.py", "Test Engineer")],
    )
    def test_a_file_with_one_owner_shows_it(self, path: str, owner: str) -> None:
        row = row_of(load_render().render_markdown(a_contract()), path)
        assert owner in row
        assert "no owner" not in row

    def test_a_file_of_the_study_note_without_an_owner_is_marked_as_a_gap(self) -> None:
        row = row_of(load_render().render_markdown(a_contract()), "docs/unowned.md")
        assert "no owner" in row

    def test_a_file_owned_by_two_roles_is_marked_as_an_overlap_with_both_roles(self) -> None:
        row = row_of(load_render().render_markdown(a_contract()), "src/shared.py")
        assert "Backend Engineer" in row
        assert "Test Engineer" in row
        assert "overlap" in row.lower()

    def test_the_tasks_come_in_order_with_their_dependencies(self) -> None:
        text = load_render().render_markdown(a_contract())
        assert text.index("Tests for the report") < text.index("Build the report")
        build_line = next(line for line in text.splitlines() if "Build the report" in line)
        assert "K01" in build_line

    def test_the_required_checks_and_the_handoff_evidence_are_shown(self) -> None:
        text = load_render().render_markdown(a_contract())
        assert "ruff check src" in text
        for item in ("commits", "changed files", "checks with exit codes", "blockers"):
            assert item in text

    def test_an_accepted_gap_is_shown_as_accepted_with_its_reason(self) -> None:
        text = load_render().render_markdown(a_contract())
        assert "accepted" in text.lower()
        assert "Edited by hand later" in text

    def test_the_flags_are_shown_with_their_messages(self) -> None:
        text = load_render().render_markdown(a_contract())
        assert "Two roles own src/shared.py." in text

    def test_the_machine_readable_marker_closes_the_comment(self) -> None:
        text = load_render().render_markdown(a_contract()).rstrip()
        assert text.endswith("-->")
        start = text.rindex("<!-- work-contract")
        body = text[start + len("<!-- work-contract") : -len("-->")]
        assert json.loads(body)["ticket"] == "T9.01"

    def test_the_contract_is_read_back_exactly(self) -> None:
        module = load_render()
        contract = a_contract()
        assert module.read_markdown(module.render_markdown(contract)) == contract

    def test_a_contract_holding_a_comment_closer_is_read_back_exactly(self) -> None:
        module = load_render()
        contract = a_contract()
        contract["owner"] = "bot --> <!-- work-contract {}"
        text = module.render_markdown(contract).rstrip()
        marker = text[text.rindex("<!-- work-contract") :]
        assert marker.count("-->") == 1
        assert module.read_markdown(text) == contract

    def test_a_contract_with_non_ascii_text_is_read_back_exactly(self) -> None:
        module = load_render()
        contract = a_contract()
        contract["owner"] = "architecte-é"
        assert module.read_markdown(module.render_markdown(contract)) == contract

    @pytest.mark.parametrize("text", ["", "A plain comment on the ticket.", "<!-- another-marker {} -->"])
    def test_a_text_without_the_marker_gives_none(self, text: str) -> None:
        assert load_render().read_markdown(text) is None

    def test_the_contract_is_found_in_a_comment_with_text_before_it(self) -> None:
        module = load_render()
        contract = a_contract()
        assert module.read_markdown("Hello\n\n" + module.render_markdown(contract)) == contract
