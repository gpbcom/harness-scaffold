from __future__ import annotations

from typing import List, Optional, Tuple

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.module.adoption.importer.change.change import ImportedChange
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.importer.item.item import ImportItem
from hscaffold.model.module.adoption.importer.map.map import ImportMap
from hscaffold.model.module.adoption.importer.plan.plan import ImportPlan
from hscaffold.module.adoption.importer.view.view import ImportView
from tests.module.lifecycle.tty import TtyProbe


class TestImportView:
    PAGE_PATH = "docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-sign-in.md"

    def _console(self) -> TerminalConsole:
        self.probe = TtyProbe(interactive=False)
        return TerminalConsole(probe=self.probe)

    def _item(self, source_id: str, title: str, kind: Optional[str], line: int, reason: Optional[str]) -> ImportItem:
        return ImportItem(
            source_id=source_id,
            kind=kind,
            title=title,
            text=title,
            file="docs/prd.md",
            line=line,
            reason=reason,
        )

    def _change(self) -> ImportedChange:
        return ImportedChange(
            name="add-2fa",
            file="openspec/changes/add-2fa",
            added=["auth/Two factor code", "auth/Backup codes"],
            modified=["auth/User login"],
            removed=["auth/Session expiry", "auth/Remember me", "auth/Legacy token"],
        )

    def _plan(self, with_change: bool = True) -> ImportPlan:
        return ImportPlan(
            source=ImportSource.BMAD,
            create=[
                self._item("FR1", "Users sign in", "br", 5, None),
                self._item("NFR1", "Pages load fast", "req", 7, None),
            ],
            replace=[self._item("FR2", "Users reset a password", "br", 6, None)],
            unchanged=[self._item("FR3", "Users sign out", "br", 8, None)],
            not_imported=[self._item("epic-1", "Epic 1 Accounts", None, 12, "A roadmap row is not a page.")],
            changes=[self._change()] if with_change else [],
        )

    def _map(self) -> ImportMap:
        return ImportMap(
            source=ImportSource.BMAD,
            aliases=[TextEntry(key="FR2", value="BR-F4-02")],
            pages=[TextEntry(key="BR-F4-02", value=self.PAGE_PATH)],
        )

    def _preview(self, plan: ImportPlan) -> str:
        ImportView(self._console()).preview(plan, self._map())
        return self.probe.output.getvalue()

    def _report(self, plan: ImportPlan, created: List[Tuple[str, str]], replaced: List[str]) -> str:
        ImportView(self._console()).report(created, replaced, plan)
        return self.probe.output.getvalue()

    def test_the_preview_lists_each_page_to_create_with_its_kind_title_and_source_id(self) -> None:
        output = self._preview(self._plan())

        for token in ("br", "Users sign in", "FR1", "req", "Pages load fast", "NFR1"):
            assert token in output

    def test_the_preview_lists_each_page_to_replace_with_its_page_id_and_path(self) -> None:
        output = self._preview(self._plan())

        assert "BR-F4-02" in output
        assert self.PAGE_PATH in output

    def test_the_preview_lists_what_is_not_imported_with_its_file_line_and_reason(self) -> None:
        output = self._preview(self._plan())

        for token in ("epic-1", "docs/prd.md", "12", "A roadmap row is not a page."):
            assert token in output

    def test_the_preview_lists_each_change_with_its_added_modified_and_removed_counts(self) -> None:
        output = self._preview(self._plan())

        after = output[output.index("add-2fa") :]
        assert "2" in after
        assert "1" in after
        assert "3" in after

    def test_a_preview_with_no_change_names_none(self) -> None:
        assert "add-2fa" not in self._preview(self._plan(with_change=False))

    def test_the_report_lists_each_page_created_with_its_id_and_path(self) -> None:
        created = [
            ("BR-F4-03", self.PAGE_PATH),
            ("REQ-T01-02", "docs/specs/03-technical/t01-engine-core/requirements/r.md"),
        ]

        output = self._report(self._plan(), created, [])

        for token in ("BR-F4-03", self.PAGE_PATH, "REQ-T01-02", "requirements/r.md"):
            assert token in output

    def test_the_report_lists_each_page_replaced_by_its_path(self) -> None:
        output = self._report(self._plan(), [], [self.PAGE_PATH])

        assert self.PAGE_PATH in output

    def test_the_report_lists_what_was_not_imported_and_why(self) -> None:
        output = self._report(self._plan(), [], [])

        assert "epic-1" in output
        assert "A roadmap row is not a page." in output

    def test_the_report_lists_each_change_with_the_note_that_it_needs_its_roadmap_ticket(self) -> None:
        output = self._report(self._plan(), [], [])

        assert "add-2fa" in output
        assert "roadmap ticket" in output
        assert "spec change" in output

    def test_a_report_with_no_change_does_not_mention_the_roadmap_ticket(self) -> None:
        output = self._report(self._plan(with_change=False), [], [])

        assert "roadmap ticket" not in output
