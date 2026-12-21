from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest

import hscaffold
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.document.catalog.catalog import DocumentIconCatalog
from hscaffold.model.module.rule.page.page import RulePage
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.rule.index.page.page import RulePageFile
from hscaffold.module.spec.page.navigation.navigation import SpecPageNavigation
from hscaffold.module.spec.page.template.template import SpecPageTemplate
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.progress.progress import TicketProgressFile

TEMPLATES = Path(hscaffold.__file__).parent / "conf" / "templates"
NEW: Dict[str, str] = {
    "ticket": "\U0001f95d",
    "rule": "\U0001f347",
    "wave": "\U0001f349",
    "up": "\U0001f352",
    "summary": "\U0001f951",
    "not-started": "\U0001f336\ufe0f",
}


class TestIconChange:
    def _old(self) -> DocumentIcons:
        return DocumentIcons()

    def _new(self) -> DocumentIcons:
        shipped = DocumentIcons().catalog()
        icons = [
            entry.model_copy(update={"icon": NEW[entry.name]}) if entry.name in NEW else entry
            for entry in shipped.icons
        ]
        return DocumentIcons(catalog=DocumentIconCatalog(icons=icons))

    def _templates(self, icons: DocumentIcons) -> str:
        paths = [*sorted((TEMPLATES / "spec").glob("**/*.md")), TEMPLATES / "ticket" / "ticket.md"]
        return "\n".join(icons.fill(path.read_text(encoding="utf-8")) for path in paths)

    def _waves(self) -> List[List[PlanTask]]:
        task = PlanTask(
            id="K01",
            title="Tests",
            agent="test-writer",
            depends_on=[],
            files=["tests/test_a.py"],
            brief="Brief.",
            done_when="Done.",
        )
        return [[task]]

    def _plan(self, icons: DocumentIcons, tmp_path: Path) -> str:
        plan = TicketPlanFile(tmp_path / "T1.01", icons=icons)
        return plan.render(self._waves()) + "\n" + plan.awaiting_line()

    def _progress(self, icons: DocumentIcons, tmp_path: Path) -> str:
        folder = tmp_path / "T1.01"
        folder.mkdir()
        progress = TicketProgressFile(folder, text_file=TextFile(), icons=icons)
        progress.create()
        progress.add_assumptions(["An assumption."])
        progress.add_event("An event.")
        return (folder / "PROGRESS.md").read_text(encoding="utf-8")

    def _rule(self, icons: DocumentIcons) -> str:
        page = RulePage(id="RULE-1", title="Tests come first", rule="The rule.", why="The why.", check="The check.")
        return RulePageFile(icons=icons).render_page(page)

    def _outputs(self, icons: DocumentIcons, tmp_path: Path) -> Dict[str, str]:
        return {
            "templates": self._templates(icons),
            "status": SpecPageTemplate(icons=icons).status(),
            "footer": SpecPageNavigation(icons=icons).footer(None),
            "plan": self._plan(icons, tmp_path),
            "progress": self._progress(icons, tmp_path),
            "rule": self._rule(icons),
        }

    @pytest.mark.parametrize(
        ("output", "names"),
        [
            ("templates", ["ticket", "rule", "summary"]),
            ("status", ["not-started"]),
            ("footer", ["up"]),
            ("plan", ["wave"]),
            ("progress", ["ticket"]),
            ("rule", ["rule"]),
        ],
    )
    def test_a_new_icon_replaces_the_old_one_everywhere_it_is_written(
        self, output: str, names: List[str], tmp_path: Path
    ) -> None:
        old = {icon.name: icon.icon for icon in self._old().catalog().icons}
        text = self._outputs(self._new(), tmp_path)[output]
        for name in names:
            assert NEW[name] in text
        for name in NEW:
            assert old[name] not in text
