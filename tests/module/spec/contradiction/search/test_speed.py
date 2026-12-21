from __future__ import annotations

from pathlib import Path
from time import perf_counter

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.module.spec.contradiction.contradiction import ContradictionCheck
from hscaffold.module.spec.tree.tree import SpecTree
from tests.module.spec.contradiction.search.helpers import ContradictionProject


class TestSpeed:
    PAGE_COUNT = 1000
    GROUP_SIZE = 10
    LIMIT_S = 10.0

    def test_a_thousand_pages_in_groups_are_searched_in_under_10_seconds_without_an_agent(self, tmp_path: Path) -> None:
        """Check NFR-PERF-03: 1,000 pages checked in under 10 seconds, with no AI tool."""
        project = ContradictionProject(tmp_path, contradictions=False)
        folder = project.generate(self.PAGE_COUNT, self.GROUP_SIZE)
        config = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [],
            }
        )
        check = ContradictionCheck()

        started = perf_counter()
        tree = SpecTree(folder)
        for path in tree.paths():
            tree.add(path)
        findings = check.questions(tree, config)
        elapsed_s = perf_counter() - started

        assert findings
        assert all(found.check == ClarificationCheck.CONTRADICTION for found in findings)
        assert all(found.finding.startswith("Possible") for found in findings)
        assert elapsed_s < self.LIMIT_S
