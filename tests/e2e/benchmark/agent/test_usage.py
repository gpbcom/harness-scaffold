from __future__ import annotations

import json
import re
import stat
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Union

import pytest

from tests.e2e.benchmark.agent.stand_in_agent import StandInAgent
from tests.e2e.benchmark.agent.usage import UsageLog
from tests.e2e.benchmark.agent.wrapper import AgentWrapper


@pytest.mark.skipif(sys.platform == "win32", reason="The stand-ins are shebang scripts.")
class TestUsageLog:
    def _script(self, folder: Path, body: str) -> Path:
        folder.mkdir(parents=True, exist_ok=True)
        script = folder / "claude"
        script.write_text(f"#!{sys.executable}\n{body}\n", encoding="utf-8")
        script.chmod(0o755)
        return script

    def _folder(self, folder: Path) -> Path:
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    def _run(self, script: Path, arguments: List[str], text: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [str(script), *arguments], input=text, capture_output=True, text=True, check=False, timeout=30
        )

    def _lines(self, log: Path) -> List[Dict[str, Union[int, float]]]:
        return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]

    def _line(self, input_tokens: int, output_tokens: int, cost_usd: float) -> str:
        line = {"input_tokens": input_tokens, "output_tokens": output_tokens, "cost_usd": cost_usd}
        return f"{json.dumps(line)}\n"

    def test_the_stand_in_prints_one_result_line_and_exits_0(self, tmp_path: Path) -> None:
        stand_in = StandInAgent().write(tmp_path)

        result = self._run(stand_in, ["-p", "build it"], "a prompt")

        assert stand_in == tmp_path / "claude"
        assert stat.S_IMODE(stand_in.stat().st_mode) == 0o755
        assert stand_in.read_text(encoding="utf-8").startswith(f"#!{sys.executable}\n")
        assert result.returncode == 0, result.stderr
        assert len(result.stdout.splitlines()) == 1
        assert json.loads(result.stdout) == {
            "type": "result",
            "subtype": "success",
            "is_error": False,
            "result": "stand-in",
            "usage": {"input_tokens": 1200, "output_tokens": 300},
            "total_cost_usd": 0.0105,
        }
        assert sorted(tmp_path.iterdir()) == [stand_in]

    def test_the_wrapper_prints_the_same_output_and_logs_the_usage(self, tmp_path: Path) -> None:
        stand_in = StandInAgent().write(self._folder(tmp_path / "real"))
        log = tmp_path / "usage.jsonl"
        wrapper = AgentWrapper().write(self._folder(tmp_path / "wrapper"), stand_in, log)

        direct = self._run(stand_in, ["-p", "build it"], "")
        result = self._run(wrapper, ["-p", "build it"], "")

        assert wrapper == tmp_path / "wrapper" / "claude"
        assert stat.S_IMODE(wrapper.stat().st_mode) == 0o755
        assert result.returncode == 0, result.stderr
        assert result.stdout == direct.stdout
        assert self._lines(log) == [{"input_tokens": 1200, "output_tokens": 300, "cost_usd": 0.0105}]

    def test_the_wrapper_passes_arguments_input_errors_and_exit_code_through(self, tmp_path: Path) -> None:
        body = "\n".join(
            [
                "import json, sys",
                "print(' '.join(sys.argv[1:]))",
                "print(sys.stdin.read())",
                "print(json.dumps(dict(usage=dict(input_tokens=7, output_tokens=2))))",
                "print('a warning', file=sys.stderr)",
                "sys.exit(3)",
            ]
        )
        target = self._script(tmp_path / "real", body)
        log = tmp_path / "usage.jsonl"
        wrapper = AgentWrapper().write(self._folder(tmp_path / "wrapper"), target, log)

        result = self._run(wrapper, ["-p", "build it"], "a prompt")

        assert result.returncode == 3
        assert result.stdout.splitlines()[:2] == ["-p build it", "a prompt"]
        assert result.stderr == "a warning\n"
        assert self._lines(log) == [{"input_tokens": 7, "output_tokens": 2, "cost_usd": 0.0}]

    def test_a_target_that_prints_no_usage_appends_nothing(self, tmp_path: Path) -> None:
        body = "\n".join(["print('plain text')", "print('[1]')", 'print(\'{"type": "system"}\')'])
        target = self._script(tmp_path / "real", body)
        log = tmp_path / "usage.jsonl"
        wrapper = AgentWrapper().write(self._folder(tmp_path / "wrapper"), target, log)

        result = self._run(wrapper, [], "")

        assert result.returncode == 0, result.stderr
        assert result.stdout.splitlines()[0] == "plain text"
        assert UsageLog(log).mark() == 0

    def test_the_mark_of_a_missing_log_is_0(self, tmp_path: Path) -> None:
        log = tmp_path / "usage.jsonl"

        usage = UsageLog(log)

        assert usage.path == log
        assert usage.mark() == 0

    def test_only_the_lines_after_the_mark_are_summed(self, tmp_path: Path) -> None:
        log = tmp_path / "usage.jsonl"
        log.write_text(self._line(1000, 500, 0.5), encoding="utf-8")
        usage = UsageLog(log)
        mark = usage.mark()

        with log.open("a", encoding="utf-8") as stream:
            stream.write(self._line(10, 20, 0.01))
            stream.write(self._line(1, 2, 0.002))

        input_tokens, output_tokens, cost_usd = usage.since(mark)

        assert mark == 1
        assert (input_tokens, output_tokens) == (11, 22)
        assert cost_usd == pytest.approx(0.012)

    @pytest.mark.parametrize(
        "malformed", ["not json", "[1, 2, 3]", '{"input_tokens": 1, "output_tokens": 2}'], ids=["text", "list", "key"]
    )
    def test_a_malformed_line_is_refused_with_its_number(self, tmp_path: Path, malformed: str) -> None:
        log = tmp_path / "usage.jsonl"
        log.write_text(f"{self._line(1, 2, 0.1)}{malformed}\n", encoding="utf-8")

        with pytest.raises(ValueError, match=r"\b2\b") as caught:
            UsageLog(log).since(0)

        assert re.search(r"\b2\b", str(caught.value).replace(str(log), ""))

    def test_the_wrapper_is_refused_in_the_folder_of_its_target(self, tmp_path: Path) -> None:
        stand_in = StandInAgent().write(tmp_path)
        source = stand_in.read_text(encoding="utf-8")

        with pytest.raises(ValueError, match="folder"):
            AgentWrapper().write(tmp_path, stand_in, tmp_path / "usage.jsonl")

        assert stand_in.read_text(encoding="utf-8") == source
