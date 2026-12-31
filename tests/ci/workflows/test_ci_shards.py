from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple, cast

# Third-party imports
import pytest

# First-party imports
from tests.ci.workflows.helpers import ROOT, jobs, runs


class TestCiShards:
    APART: ClassVar[Tuple[str, ...]] = ("harness", "ci")
    PATTERNS: ClassVar[Tuple[str, ...]] = ("test_*.py", "*_test.py")
    SHARDS: ClassVar[List[List[str]]] = [["tests/core"], ["tests/model"]]

    def shards(self) -> List[Dict[str, str]]:
        strategy = cast(Dict[str, Dict[str, List[Dict[str, str]]]], jobs("ci.yml")["checks"]["strategy"])
        return strategy["matrix"]["shard"]

    def wrong(self, root: Path, shards: List[List[str]]) -> Dict[str, int]:
        """Return each engine test file under ``root`` that is not in exactly one shard, with its number of shards."""
        tests = root / "tests"
        files = sorted({path for pattern in self.PATTERNS for path in tests.rglob(pattern)})
        found: Dict[str, int] = {}
        for path in files:
            if path.relative_to(tests).parts[0] in self.APART:
                continue
            count = sum(path.is_relative_to(root / folder) for shard in shards for folder in shard)
            if count != 1:
                found[path.relative_to(root).as_posix()] = count
        return found

    def suite(self, root: Path, names: List[str]) -> Path:
        for name in names:
            path = root / "tests" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("", encoding="utf-8")
        return root

    def test_every_test_of_the_engine_is_in_one_shard(self) -> None:
        assert self.wrong(ROOT, [shard["paths"].split() for shard in self.shards()]) == {}

    def test_every_path_of_a_shard_is_a_test_folder_of_the_engine(self) -> None:
        paths = [path for shard in self.shards() for path in shard["paths"].split()]
        assert [path for path in paths if not (ROOT / path).is_dir()] == []
        assert [path for path in paths if Path(path).parts[1] in self.APART] == []

    def test_the_test_step_runs_the_paths_of_its_shard(self) -> None:
        assert "uv run pytest -n 2 ${{ matrix.shard.paths }}" in runs("ci.yml", "checks")

    def test_each_shard_is_a_check_of_its_own_name(self) -> None:
        names = [shard["name"] for shard in self.shards()]
        assert len(set(names)) == len(names) > 1
        assert "${{ matrix.shard.name }}" in str(jobs("ci.yml")["checks"]["name"])

    @pytest.mark.parametrize(
        ("name", "count"),
        [("newcomer/test_a.py", 0), ("test_root.py", 0), ("newcomer/a_test.py", 0), ("model/test_a.py", 1)],
    )
    def test_a_test_left_out_of_the_shards_is_named(self, tmp_path: Path, name: str, count: int) -> None:
        root = self.suite(tmp_path, ["core/test_b.py", "harness/test_c.py", "ci/test_d.py", name])
        assert self.wrong(root, self.SHARDS) == ({f"tests/{name}": count} if count != 1 else {})

    def test_a_test_in_two_shards_is_named(self, tmp_path: Path) -> None:
        root = self.suite(tmp_path, ["core/deep/test_a.py"])
        assert self.wrong(root, [["tests/core"], ["tests/core/deep"]]) == {"tests/core/deep/test_a.py": 2}
