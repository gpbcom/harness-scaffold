from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import yaml

# First-party imports
from hscaffold.config.harness_config_file import HarnessConfigFile
from hscaffold.model.lifecycle.root.roots import ScopeRoots
from hscaffold.module.spec.check.check import SpecCheck
from tests.module.spec.page.creation.helpers import CreationProject


class TestRepository:
    LIST_PATH = Path(__file__).parent / "known-findings.yaml"
    PROJECT = Path(__file__).resolve().parents[5]

    def known(self) -> List[Tuple[str, str, str]]:
        data = yaml.safe_load(self.LIST_PATH.read_text(encoding="utf-8"))
        return [(item["page"], item["check"], item["message"]) for item in data["findings"]]

    def test_every_finding_of_the_repository_is_listed(self, tmp_path: Path) -> None:
        config_path = tmp_path / "harness.yaml"
        config_path.write_text(CreationProject.CONFIG_TEXT + "modules:\n  specs: true\n", encoding="utf-8")
        config = HarnessConfigFile().load(config_path)
        flow = SpecCheck(ScopeRoots(project=self.PROJECT, home=tmp_path))
        known = set(self.known())

        unlisted = [
            f"{item.page}:{item.line} [{item.check.value}] {item.message}"
            for item in flow.findings(flow.read(), config)
            if (item.page, item.check.value, item.message) not in known
        ]

        assert unlisted == [], "Findings not in known-findings.yaml:\n" + "\n".join(unlisted)

    def test_the_list_is_sorted_and_holds_no_double(self) -> None:
        rows = self.known()

        assert rows == sorted(rows)
        assert len(rows) == len(set(rows))
