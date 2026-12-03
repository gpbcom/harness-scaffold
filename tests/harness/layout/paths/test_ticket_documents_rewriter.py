from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict

import pytest

from bootstrap_harness.layout.paths.ticket_documents_rewriter import TicketDocumentsRewriter


class TestTicketDocumentsRewriter:
    MOVES: ClassVar[Dict[str, str]] = {
        "erp_platform.service.contracts.contract_service": "erp_platform.service.contracts.contract",
        "erp_platform.service.contracts": "erp_platform.service.agreements",
        "backend/platform/src/old_file.py": "backend/platform/src/new_file.py",
    }

    def rewriter(self, root: Path) -> TicketDocumentsRewriter:
        return TicketDocumentsRewriter(root, self.MOVES)

    def write(self, root: Path, name: str, text: str) -> Path:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("backend/services/devops/src/x.py\n", "backend/devops/src/x.py\n"),
            ("see `backend/services/devops/src/x.py` here\n", "see `backend/devops/src/x.py` here\n"),
            ("backend/platform/src/old_file.py\n", "backend/platform/src/new_file.py\n"),
        ],
    )
    def test_an_old_path_is_rewritten(self, tmp_path: Path, text: str, expected: str) -> None:
        assert self.rewriter(tmp_path).rewrite_text(text) == expected

    def test_a_line_stating_the_move_is_left_as_it_is(self, tmp_path: Path) -> None:
        text = "`backend/services/devops` moved to `backend/devops`\n"
        assert self.rewriter(tmp_path).rewrite_text(text) == text

    def test_a_dotted_module_is_replaced_by_the_longest_key(self, tmp_path: Path) -> None:
        text = "from erp_platform.service.contracts.contract_service import X\n"
        expected = "from erp_platform.service.contracts.contract import X\n"
        assert self.rewriter(tmp_path).rewrite_text(text) == expected

    @pytest.mark.parametrize(
        "text",
        [
            "erp_platform.service.contracts.contract_service_extra\n",
            "erp_platform.service.contracts.contract_service-2\n",
            "erp_platform.service.contracts.contract_service9\n",
            "erp_platform.service.contractsx\n",
            "backend/platform/src/old_file.pyc\n",
        ],
    )
    def test_a_name_inside_a_longer_name_is_left(self, tmp_path: Path, text: str) -> None:
        assert self.rewriter(tmp_path).rewrite_text(text) == text

    def test_a_shorter_key_applies_to_a_whole_name_only(self, tmp_path: Path) -> None:
        text = "import erp_platform.service.contracts\n"
        assert self.rewriter(tmp_path).rewrite_text(text) == "import erp_platform.service.agreements\n"

    def test_rewriting_twice_changes_nothing_more(self, tmp_path: Path) -> None:
        text = "backend/services/devops/x.py and erp_platform.service.contracts.contract_service\n"
        once = self.rewriter(tmp_path).rewrite_text(text)
        assert self.rewriter(tmp_path).rewrite_text(once) == once

    def test_a_ticket_has_its_documents_rewritten_and_the_changed_paths_returned_sorted(self, tmp_path: Path) -> None:
        self.write(tmp_path, "docs/tickets/T1.20/TICKET.md", "backend/services/devops/x.py\n")
        self.write(tmp_path, "docs/tickets/T1.20/data.json", '{"a": "backend/services/devops/x.py"}\n')
        self.write(tmp_path, "docs/tickets/T1.20/sub/plan.yaml", "path: backend/services/devops/x.py\n")
        self.write(tmp_path, "docs/tickets/T1.20/clean.md", "nothing here\n")
        changed = self.rewriter(tmp_path).rewrite_ticket("T1.20")
        assert changed == [
            "docs/tickets/T1.20/TICKET.md",
            "docs/tickets/T1.20/data.json",
            "docs/tickets/T1.20/sub/plan.yaml",
        ]
        text = (tmp_path / "docs/tickets/T1.20/TICKET.md").read_text(encoding="utf-8")
        assert text == "backend/devops/x.py\n"

    def test_other_files_and_other_tickets_are_left_alone(self, tmp_path: Path) -> None:
        text = "backend/services/devops/x.py\n"
        other_file = self.write(tmp_path, "docs/tickets/T1.20/notes.txt", text)
        other_ticket = self.write(tmp_path, "docs/tickets/T1.21/TICKET.md", text)
        assert self.rewriter(tmp_path).rewrite_ticket("T1.20") == []
        assert other_file.read_text(encoding="utf-8") == text
        assert other_ticket.read_text(encoding="utf-8") == text

    def test_a_missing_ticket_folder_returns_nothing(self, tmp_path: Path) -> None:
        assert self.rewriter(tmp_path).rewrite_ticket("T9.99") == []
