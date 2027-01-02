from __future__ import annotations

# Standard library imports
import os
import shlex
import subprocess
import sys
from pathlib import Path
from subprocess import CompletedProcess
from textwrap import dedent
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
import pytest

# First-party imports
import hscaffold


class TestShardProgram:
    HOSTS: ClassVar[Tuple[str, ...]] = ("github", "gitlab", "bitbucket")
    SUITE: ClassVar[Tuple[str, ...]] = ("a.py::t1", "a.py::t2", "b.py::t3")
    FOLDER: ClassVar[str] = "app"
    REPORT: ClassVar[str] = "test-shard-python"
    PASSING: ClassVar[str] = "def test_one() -> None:\n    pass\n\n\ndef test_two() -> None:\n    pass\n"

    def _program(self, host: str) -> str:
        templates = Path(hscaffold.__file__).parent / "conf" / "templates" / "adapter" / "git"
        lines = (templates / host / "pipeline" / "shard" / "job.yml").read_text(encoding="utf-8").splitlines()
        start = next(number for number, line in enumerate(lines) if line.endswith("python3 - <<'EOF'")) + 1
        end = next(number for number in range(start, len(lines)) if lines[number].strip() == "EOF")
        return dedent("\n".join(lines[start:end])) + "\n"

    def _command(self, arguments: List[str]) -> str:
        return subprocess.list2cmdline(arguments) if os.name == "nt" else shlex.join(arguments)

    def _shard(self, host: str, root: Path, index: int, count: int, code: int = 0) -> CompletedProcess[str]:
        """Run one shard, whose run command writes its arguments to ``ran-<index>.txt`` in the test folder."""
        folder = root / self.FOLDER
        folder.mkdir(exist_ok=True)
        (folder / "suite.txt").write_text("".join(f"{test_id}\n" for test_id in self.SUITE), encoding="utf-8")
        collect = "print(open('suite.txt', encoding='utf-8').read())"
        run = (
            "import pathlib, sys; "
            "pathlib.Path(sys.argv[1]).write_text('\\n'.join(sys.argv[2:]), encoding='utf-8'); "
            f"sys.exit({code})"
        )
        environment = {
            **os.environ,
            "HSCAFFOLD_SHARD_COLLECT": self._command([sys.executable, "-c", collect]),
            "HSCAFFOLD_SHARD_RUN": self._command([sys.executable, "-c", run, str(root / f"ran-{index}.txt")]),
            "HSCAFFOLD_SHARD_INDEX": str(index),
            "HSCAFFOLD_SHARD_COUNT": str(count),
            "HSCAFFOLD_SHARD_FOLDER": self.FOLDER,
            "HSCAFFOLD_SHARD_REPORT": self.REPORT,
        }
        return subprocess.run(
            [sys.executable, "-"],
            input=self._program(host),
            cwd=root,
            env=environment,
            capture_output=True,
            encoding="utf-8",
            check=False,
        )

    def _pytest_shards(self, host: str, root: Path, files: Dict[str, str], count: int) -> List[CompletedProcess[str]]:
        """Run every shard over a real pytest suite, collected by the host's own collect part."""
        folder = root / self.FOLDER
        folder.mkdir()
        for name, text in {"pytest.ini": "[pytest]\n", **files}.items():
            (folder / name).write_text(text, encoding="utf-8")
        command = self._command([sys.executable, "-m", "pytest", "-p", "no:cacheprovider"])
        templates = Path(hscaffold.__file__).parent / "conf" / "templates" / "adapter" / "git"
        part = (templates / host / "pipeline" / "shard" / "runner" / "pytest-collect.txt").read_text(encoding="utf-8")
        environment = {
            **os.environ,
            "HSCAFFOLD_SHARD_COLLECT": part.replace("{{ command }}", command).strip(),
            "HSCAFFOLD_SHARD_RUN": command,
            "HSCAFFOLD_SHARD_COUNT": str(count),
            "HSCAFFOLD_SHARD_FOLDER": self.FOLDER,
            "HSCAFFOLD_SHARD_REPORT": self.REPORT,
        }
        return [
            subprocess.run(
                [sys.executable, "-"],
                input=self._program(host),
                cwd=root,
                env={**environment, "HSCAFFOLD_SHARD_INDEX": str(index)},
                capture_output=True,
                encoding="utf-8",
                check=False,
            )
            for index in range(1, count + 1)
        ]

    def _lines(self, path: Path) -> List[str]:
        return path.read_text(encoding="utf-8").splitlines()

    def test_the_shard_program_is_the_same_on_every_host(self) -> None:
        assert len({self._program(host) for host in self.HOSTS}) == 1

    @pytest.mark.parametrize("host", HOSTS)
    @pytest.mark.parametrize("count", [2, 3])
    def test_the_shards_together_run_every_collected_test_exactly_once(
        self, host: str, count: int, tmp_path: Path
    ) -> None:
        reported: List[str] = []
        for index in range(1, count + 1):
            done = self._shard(host, tmp_path, index, count)
            assert done.returncode == 0, done.stderr
            ids = self._lines(tmp_path / f"{self.REPORT}-{index}.txt")
            assert ids == list(self.SUITE[index - 1 :: count])
            assert self._lines(tmp_path / f"ran-{index}.txt") == ids
            reported.extend(ids)

        assert sorted(reported) == list(self.SUITE)

    @pytest.mark.parametrize("host", HOSTS)
    def test_a_shard_exits_with_the_exit_code_of_the_run_command(self, host: str, tmp_path: Path) -> None:
        done = self._shard(host, tmp_path, 1, 2, code=3)

        assert done.returncode == 3, done.stderr

    @pytest.mark.parametrize("host", HOSTS)
    @pytest.mark.parametrize("index", [4, 5])
    def test_a_shard_with_no_test_writes_an_empty_report_and_runs_nothing(
        self, host: str, index: int, tmp_path: Path
    ) -> None:
        done = self._shard(host, tmp_path, index, 5, code=3)

        assert done.returncode == 0, done.stderr
        assert self._lines(tmp_path / f"{self.REPORT}-{index}.txt") == []
        assert not (tmp_path / f"ran-{index}.txt").exists()

    @pytest.mark.skipif(os.name == "nt", reason="A collect part is a POSIX shell command, run on a Linux runner.")
    @pytest.mark.parametrize("host", HOSTS)
    def test_the_shards_of_a_suite_that_collects_run_all_of_it(self, host: str, tmp_path: Path) -> None:
        done = self._pytest_shards(host, tmp_path, {"test_a.py": self.PASSING}, 2)

        assert [shard.returncode for shard in done] == [0, 0], [shard.stdout for shard in done]
        assert self._lines(tmp_path / f"{self.REPORT}-1.txt") == ["test_a.py::test_one"]
        assert self._lines(tmp_path / f"{self.REPORT}-2.txt") == ["test_a.py::test_two"]

    @pytest.mark.skipif(os.name == "nt", reason="A collect part is a POSIX shell command, run on a Linux runner.")
    @pytest.mark.parametrize("host", HOSTS)
    @pytest.mark.parametrize(
        "files",
        [
            {"test_a.py": PASSING, "test_b.py": "import no_such_module\n"},
            {"test_a.py": PASSING, "conftest.py": "import no_such_module\n"},
            {},
        ],
        ids=["module", "conftest", "no-test"],
    )
    def test_a_suite_that_cannot_be_collected_fails_a_shard(
        self, host: str, files: Dict[str, str], tmp_path: Path
    ) -> None:
        done = self._pytest_shards(host, tmp_path, files, 2)

        assert any(shard.returncode != 0 for shard in done), [shard.stdout for shard in done]
