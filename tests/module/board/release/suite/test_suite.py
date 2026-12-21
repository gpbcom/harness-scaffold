from __future__ import annotations

import asyncio
import sys
import xml.etree.ElementTree as ElementTree
from pathlib import Path
from typing import Dict, List, Sequence

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.module.board.release.suite.factory.factory import ReleaseSuitesFactory
from tests.module.setup.generation.pipeline.step_pack import StepPack
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet


class TestReleaseSuites:
    def _config(self) -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "released-project"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _step(self, name: str, code: str) -> CiStep:
        return CiStep(name=name, arguments=[sys.executable, "-c", code])

    def _snapshot(self, root: Path) -> Dict[str, bytes]:
        return {str(path.relative_to(root)): path.read_bytes() for path in root.rglob("*") if path.is_file()}

    def _run(self, root: Path, folder: Path, packs: Sequence[StepPack]) -> List[str]:
        suites = ReleaseSuitesFactory(root, self._config(), folder, StandInPackSet(packs)).create()
        asyncio.run(suites.execute())
        return suites.names

    def test_one_junit_file_is_written_per_suite_with_one_testcase_per_step(self, tmp_path: Path) -> None:
        root = tmp_path / "root"
        root.mkdir()
        folder = tmp_path / "reports"
        folder.mkdir()
        pack = StepPack("python", [self._step("lint", "pass"), self._step("tests", "print('ok')")])
        names = self._run(root, folder, [pack])
        assert names == ["python"]
        tree = ElementTree.parse(folder / "python.xml")
        cases = list(tree.getroot().iter("testcase"))
        assert [case.get("name") for case in cases] == ["lint", "tests"]
        assert not list(tree.getroot().iter("failure"))
        assert all(float(case.get("time", "-1")) >= 0 for case in cases)

    def test_a_failing_step_gives_a_failure_and_stops_its_suite(self, tmp_path: Path) -> None:
        root = tmp_path / "root"
        root.mkdir()
        folder = tmp_path / "reports"
        folder.mkdir()
        steps = [
            self._step("first", "pass"),
            self._step("second", "raise SystemExit(3)"),
            self._step("third", "pass"),
        ]
        names = self._run(root, folder, [StepPack("python", steps)])
        assert names == ["python"]
        cases = list(ElementTree.parse(folder / "python.xml").getroot().iter("testcase"))
        assert [case.get("name") for case in cases] == ["first", "second"]
        assert len(list(cases[1].iter("failure"))) == 1
        assert not list(cases[0].iter("failure"))

    def test_the_names_follow_the_packs_in_order_and_skip_packs_without_steps(self, tmp_path: Path) -> None:
        root = tmp_path / "root"
        root.mkdir()
        folder = tmp_path / "reports"
        folder.mkdir()
        packs = [
            StepPack("python", [self._step("tests", "pass")]),
            StepPack("empty", []),
            StepPack("typescript", [self._step("tests", "pass")]),
        ]
        names = self._run(root, folder, packs)
        assert names == ["python", "typescript"]
        assert sorted(path.name for path in folder.iterdir()) == ["python.xml", "typescript.xml"]

    def test_nothing_is_written_under_the_root(self, tmp_path: Path) -> None:
        root = tmp_path / "root"
        root.mkdir()
        (root / "kept.txt").write_text("kept", encoding="utf-8")
        folder = tmp_path / "reports"
        folder.mkdir()
        before = self._snapshot(root)
        self._run(root, folder, [StepPack("python", [self._step("tests", "pass")])])
        assert self._snapshot(root) == before
