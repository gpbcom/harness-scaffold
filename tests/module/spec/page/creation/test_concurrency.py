from __future__ import annotations

# Standard library imports
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.lock.id.lock import IdAllocationLock
from hscaffold.model.module.spec.page.request import SpecPageRequest
from hscaffold.module.spec.exception import SESpecIdLockTimeout
from tests.module.spec.page.creation.helpers import CreationProject


class TestConcurrency:
    def _create_together(self, project: CreationProject, titles: Tuple[str, str]) -> List[Tuple[str, str]]:
        start = Barrier(len(titles))

        def create(title: str) -> Tuple[str, str]:
            flow = project.flow()
            start.wait()
            return flow.create_all([SpecPageRequest(kind="br", owner="F4", title=title)])[0]

        with ThreadPoolExecutor(max_workers=len(titles)) as pool:
            futures = [pool.submit(create, title) for title in titles]
            return [future.result() for future in futures]

    def test_two_runs_started_together_give_two_ids_and_lose_nothing(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path)

        results = self._create_together(project, ("First rule", "Second rule"))

        assert sorted(spec_id for spec_id, _ in results) == ["BR-F4-08", "BR-F4-09"]
        assert all((project.root / path).is_file() for _, path in results)
        readme = (project.rules / "README.md").read_text(encoding="utf-8")
        record = (project.rules / "ids.md").read_text(encoding="utf-8")
        for spec_id, path in results:
            assert any(
                row.startswith(f"| 📏 | {spec_id} |") and Path(path).name in row for row in project.table_rows(readme)
            )
            assert spec_id in record
        assert not (project.docs / IdAllocationLock.FILE_NAME).exists()

    def test_a_held_lock_times_out_names_its_holder_and_writes_nothing(self, tmp_path: Path) -> None:
        project = CreationProject(tmp_path)
        lock = IdAllocationLock(project.docs, 1.0)
        lock.acquire()
        try:
            before = project.snapshot()

            with pytest.raises(SESpecIdLockTimeout) as refused:
                project.flow(lock_timeout_s=0.2).new("br", "F4", "X", None)

            holder = lock.holder()
            assert holder
            assert str(holder) in f"{refused.value.cause}\n{refused.value.action}"
            assert SESpecIdLockTimeout.EXIT_CODE == ExitCode.FAILURE
            assert project.snapshot() == before
        finally:
            lock.release()

    def test_a_batch_of_three_pages_gives_three_consecutive_ids_in_file_order(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("NO_COLOR", "1")
        monkeypatch.setenv("COLUMNS", "300")
        monkeypatch.setenv("TERM", "dumb")
        project = CreationProject(tmp_path)
        project.write(
            "batch.json",
            '[{"kind": "br", "owner": "F4", "title": "Third alone"},'
            ' {"kind": "br", "owner": "F4", "title": "Fourth alone"},'
            ' {"kind": "br", "owner": "F4", "title": "Fifth alone"}]',
        )

        code = project.flow().new(None, None, None, "batch.json")

        lines = [line.strip() for line in capsys.readouterr().out.splitlines() if line.strip()]
        base = CreationProject.OWNER_FOLDER
        assert int(code) == 0
        assert lines == [
            f"BR-F4-08 {base}/br-f4-08-third-alone.md",
            f"BR-F4-09 {base}/br-f4-09-fourth-alone.md",
            f"BR-F4-10 {base}/br-f4-10-fifth-alone.md",
        ]
        assert "➡️ [BR-F4-09 " in (project.rules / "br-f4-08-third-alone.md").read_text(encoding="utf-8")
