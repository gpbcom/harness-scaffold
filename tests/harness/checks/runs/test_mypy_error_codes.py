from __future__ import annotations

# Standard library imports
import subprocess
import sys
from pathlib import Path
from typing import ClassVar

# Third-party imports
import pytest


class TestMypyErrorCodes:
    """The repository's mypy settings fail an always-true condition and a dropped awaitable (L-162)."""

    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]
    UNAWAITED_CONDITION: ClassVar[str] = (
        "from __future__ import annotations\n"
        "\n"
        "\n"
        "class Gate:\n"
        "    async def check(self, identifier: str) -> bool:\n"
        "        return False\n"
        "\n"
        "\n"
        "async def finish(identifier: str) -> None:\n"
        "    if not Gate().check(identifier):\n"
        '        raise RuntimeError("The push awaits its approval.")\n'
    )
    DROPPED_TASK: ClassVar[str] = (
        "from __future__ import annotations\n"
        "\n"
        "import asyncio\n"
        "\n"
        "\n"
        "async def tidy() -> None:\n"
        "    asyncio.ensure_future(asyncio.sleep(0))\n"
    )
    AWAITED_CONDITION: ClassVar[str] = UNAWAITED_CONDITION.replace("if not Gate()", "if not await Gate()")

    def _mypy(self, tmp_path: Path, source: str) -> subprocess.CompletedProcess[str]:
        module = tmp_path / "sample.py"
        module.write_text(source, encoding="utf-8")
        return subprocess.run(
            [
                sys.executable,
                "-m",
                "mypy",
                "--config-file",
                str(self.ROOT / "pyproject.toml"),
                "--cache-dir",
                str(tmp_path / "cache"),
                "--no-incremental",
                str(module),
            ],
            capture_output=True,
            text=True,
            check=False,
            cwd=tmp_path,
        )

    @pytest.mark.parametrize(
        ("source", "code"),
        [(UNAWAITED_CONDITION, "[truthy-bool]"), (DROPPED_TASK, "[unused-awaitable]")],
    )
    def test_an_unawaited_coroutine_or_a_dropped_awaitable_fails_the_type_check(
        self, tmp_path: Path, source: str, code: str
    ) -> None:
        result = self._mypy(tmp_path, source)
        assert result.returncode == 1, result.stdout + result.stderr
        assert code in result.stdout

    def test_the_awaited_coroutine_passes_the_type_check(self, tmp_path: Path) -> None:
        result = self._mypy(tmp_path, self.AWAITED_CONDITION)
        assert result.returncode == 0, result.stdout + result.stderr
