from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.core.entry.listing.listing import ListEntry
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus

TICKET = "T9.99"


class TestHandoffGlob:
    def listed(self, entries: List[ListEntry]) -> Dict[str, List[str]]:
        return {entry.key: entry.values for entry in entries}

    def texts(self, entries: List[TextEntry]) -> Dict[str, str]:
        return {entry.key: entry.value for entry in entries}

    def _hand_off(self, repository: Path, task: str, changes: Dict[str, str]) -> None:
        worktree = asyncio.run(WorktreeFolder(repository, TICKET).create(task))
        for name, text in changes.items():
            target = worktree.path / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        asyncio.run(HandoffFile(repository, TICKET).save(worktree, HandoffStatus.DONE))

    @pytest.mark.parametrize(
        ("entry", "changes"),
        [
            ("src/pkg/{a,b}.py", {"src/pkg/a.py": "A = 1\n", "src/pkg/b.py": "B = 1\n"}),
            ("src/**/*.py", {"src/deep/er/one.py": "X = 1\n", "src/app.py": "VALUE = 1\n"}),
            ("src/pkg", {"src/pkg/one.py": "X = 1\n", "src/pkg/sub/two.py": "Y = 1\n"}),
        ],
    )
    def test_the_files_matching_a_glob_of_the_task_are_integrated(
        self, sample_repository: Path, entry: str, changes: Dict[str, str]
    ) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            self._hand_off(sample_repository, "K01", changes)
            result = asyncio.run(HandoffFile(sample_repository, TICKET).integrate(["K01"], {"K01": [entry]}))
            assert result.integrated == ["K01"]
            assert self.listed(result.refused) == {}
            for name, text in changes.items():
                assert (sample_repository / name).read_text(encoding="utf-8") == text
        finally:
            asyncio.run(folder.remove_all())

    def test_a_file_matching_the_glob_of_another_task_is_refused(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            self._hand_off(sample_repository, "K01", {"src/pkg/b.py": "B = 1\n"})
            ownership = {"K01": ["src/pkg/a.py"], "K02": ["src/pkg/{b,c}.py"]}
            result = asyncio.run(HandoffFile(sample_repository, TICKET).integrate(["K01"], ownership))
            assert self.listed(result.refused) == {"K01": ["src/pkg/b.py"]}
            assert result.integrated == []
            assert not (sample_repository / "src/pkg/b.py").exists()
        finally:
            asyncio.run(folder.remove_all())

    def test_the_owner_of_a_conflict_is_the_task_whose_glob_matches(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            self._hand_off(sample_repository, "K01", {"src/pkg/a.py": "A = 1\n"})
            self._hand_off(sample_repository, "K02", {"src/pkg/a.py": "A = 2\n"})
            ownership = {"K01": ["src/pkg/{a,b}.py"], "K02": ["src/pkg/{a,c}.py"]}
            result = asyncio.run(HandoffFile(sample_repository, TICKET).integrate(["K01", "K02"], ownership))
            assert result.integrated == ["K01"]
            assert result.conflict_task == "K02"
            assert self.texts(result.conflict_owners) == {"src/pkg/a.py": "K01"}
        finally:
            asyncio.run(folder.remove_all())

    def test_a_new_file_beside_an_owned_glob_is_appended(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            self._hand_off(sample_repository, "K01", {"src/pkg/a.py": "A = 1\n", "src/pkg/helper.py": "H = 1\n"})
            ownership = {"K01": ["src/pkg/{a,b}.py"], "K02": ["tests/*.py"]}
            result = asyncio.run(HandoffFile(sample_repository, TICKET).integrate(["K01"], ownership))
            assert result.integrated == ["K01"]
            assert self.listed(result.appended)["K01"] == ["src/pkg/helper.py"]
            assert (sample_repository / "src/pkg/helper.py").exists()
        finally:
            asyncio.run(folder.remove_all())

    def test_a_new_file_matching_another_tasks_glob_is_not_appended(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            self._hand_off(sample_repository, "K01", {"src/pkg/a.py": "A = 1\n", "src/pkg/helper.py": "H = 1\n"})
            ownership = {"K01": ["src/pkg/{a,b}.py"], "K02": ["src/pkg/help*.py"]}
            result = asyncio.run(HandoffFile(sample_repository, TICKET).integrate(["K01"], ownership))
            assert self.listed(result.refused) == {"K01": ["src/pkg/helper.py"]}
            assert result.integrated == []
            assert not (sample_repository / "src/pkg/helper.py").exists()
        finally:
            asyncio.run(folder.remove_all())
