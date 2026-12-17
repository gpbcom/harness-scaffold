from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Callable, Dict

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.setup.interview.interview import Interview
from tests.module.lifecycle.tty import TtyProbe

PROPOSAL = "languages: python (Proposed, from pyproject.toml)"


def digests(folder: Path) -> Dict[str, str]:
    return {
        str(path.relative_to(folder)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


class TestInterviewExistingProject:
    def project(self, roots: ScopeRoots) -> None:
        (roots.project / "pyproject.toml").write_text('[project]\nname = "acme"\n', encoding="utf-8")
        (roots.project / "README.md").write_text("# Acme\n", encoding="utf-8")

    def test_the_proposal_is_printed_with_its_source(
        self, roots: ScopeRoots, probe: TtyProbe, build: Callable[..., Interview]
    ) -> None:
        self.project(roots)
        assert build().interview() == ExitCode.SUCCESS
        assert PROPOSAL in probe.output.getvalue()

    def test_the_proposal_is_in_the_record_as_proposed_by_the_scan_and_not_as_a_decision(
        self, roots: ScopeRoots, build: Callable[..., Interview]
    ) -> None:
        self.project(roots)
        build().interview()
        text = (roots.project / "docs" / "INTERVIEW.md").read_text(encoding="utf-8")
        assert "scan" in text
        assert "pyproject.toml" in text
        proposals = text.split("## Proposals to confirm", 1)[1].split("\n## ", 1)[0]
        decisions = text.split("## Decisions", 1)[1].split("\n## ", 1)[0]
        assert "TT-01.1" in proposals
        assert "proposed" in text
        assert "TT-01.1" not in decisions

    def test_every_file_that_existed_is_unchanged(self, roots: ScopeRoots, build: Callable[..., Interview]) -> None:
        self.project(roots)
        before = digests(roots.project)
        build().interview()
        after = digests(roots.project)
        assert {name: after.get(name) for name in before} == before

    def test_a_folder_with_only_a_readme_finds_nothing(
        self, roots: ScopeRoots, probe: TtyProbe, build: Callable[..., Interview]
    ) -> None:
        (roots.project / "README.md").write_text("# Acme\n", encoding="utf-8")
        build().interview()
        output = probe.output.getvalue()
        assert Interview.NOTHING_FOUND in output
        assert "(Proposed, from" not in output
