from __future__ import annotations

import shlex
import sys
from asyncio import run
from pathlib import Path

import pytest

from hscaffold.model.module.rule.enforcer.command.command import EnforcerCommand
from hscaffold.model.module.rule.enforcer.command.enums import OutputFormat
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enforcer.pattern.enums import PatternPresence, PatternTarget
from hscaffold.model.module.rule.enforcer.pattern.pattern import EnforcerPattern
from hscaffold.model.module.rule.enums import EnforcerKind
from hscaffold.module.rule.enforcer.enforcer import EnforcerJudge
from hscaffold.module.rule.exception import SERuleEnforcerRunError

TOOL = """\
import json
import os
import sys
from pathlib import Path

output, style = sys.argv[1], sys.argv[2]
name = sys.argv[3] if len(sys.argv) > 3 else os.environ["HSCAFFOLD_RULE_FILE"]
if "forbidden" not in Path(name).read_text(encoding="utf-8"):
    sys.exit(0)
shown = {
    "relative": name,
    "absolute": Path(name).resolve().as_posix(),
    "dotted": "./" + name,
    "backslash": name.replace("/", "\\\\"),
}[style]
if output == "sarif":
    uri = Path(shown).as_uri() if style == "absolute" else shown
    location = {"physicalLocation": {"artifactLocation": {"uri": uri}}}
    print(json.dumps({"runs": [{"results": [{"locations": [location]}]}]}))
elif output == "json":
    print(json.dumps({"issues": [{"file": shown, "message": "forbidden"}]}))
elif output == "line":
    print(f"{shown}:1: forbidden word")
sys.exit(1)
"""


class TestEnforcerJudge:
    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        root = tmp_path.resolve()
        (root / "tools").mkdir()
        (root / "tools" / "tool.py").write_text(TOOL, encoding="utf-8")
        (root / "src").mkdir()
        (root / "src" / "broken.txt").write_text("a forbidden word\n", encoding="utf-8")
        (root / "src" / "clean.txt").write_text("all good\n", encoding="utf-8")
        return root

    def _line(self, root: Path, output: str, style: str = "relative", file_argument: bool = True) -> str:
        python = shlex.quote(Path(sys.executable).as_posix())
        tool = shlex.quote((root / "tools" / "tool.py").as_posix())
        return f"{python} {tool} {output} {style}" + (" {file}" if file_argument else "")

    def _command(self, root: Path, output: OutputFormat, style: str = "relative") -> Enforcer:
        command = EnforcerCommand(
            line=self._line(root, output.value, style),
            output=output,
            file_pattern=r"^(?P<file>.+?):\d+:" if output == OutputFormat.LINE else None,
            file_key="file" if output == OutputFormat.JSON else None,
        )
        return Enforcer(kind=EnforcerKind.COMMAND, what="Refuses the forbidden word.", command=command)

    def _pattern(self, expression: str, presence: PatternPresence, target: PatternTarget) -> Enforcer:
        pattern = EnforcerPattern(expression=expression, presence=presence, target=target)
        return Enforcer(kind=EnforcerKind.PATTERN, what="Matches a pattern.", pattern=pattern)

    def test_the_environment_variable_is_named_after_the_rule_file(self) -> None:
        assert EnforcerJudge.ENVIRONMENT_VARIABLE == "HSCAFFOLD_RULE_FILE"

    @pytest.mark.parametrize(
        ("expression", "presence", "target"),
        [
            ("forbidden", PatternPresence.FORBIDDEN, PatternTarget.TEXT),
            ("good", PatternPresence.REQUIRED, PatternTarget.TEXT),
            ("broken", PatternPresence.FORBIDDEN, PatternTarget.PATH),
            ("clean", PatternPresence.REQUIRED, PatternTarget.PATH),
        ],
    )
    def test_a_pattern_is_judged_on_the_text_or_the_path(
        self, root: Path, expression: str, presence: PatternPresence, target: PatternTarget
    ) -> None:
        enforcer = self._pattern(expression, presence, target)
        judge = EnforcerJudge()
        broken = run(judge.judge(enforcer, root, "src/broken.txt"))
        clean = run(judge.judge(enforcer, root, "src/clean.txt"))
        assert (broken.failed, broken.files) == (True, ["src/broken.txt"])
        assert (clean.failed, clean.files) == (False, [])

    def test_a_command_with_exit_code_output_fails_on_a_non_zero_exit(self, root: Path) -> None:
        enforcer = self._command(root, OutputFormat.EXIT_CODE)
        judge = EnforcerJudge()
        broken = run(judge.judge(enforcer, root, "src/broken.txt"))
        clean = run(judge.judge(enforcer, root, "src/clean.txt"))
        assert (broken.failed, broken.files) == (True, ["src/broken.txt"])
        assert (clean.failed, clean.files) == (False, [])

    @pytest.mark.parametrize("output", [OutputFormat.SARIF, OutputFormat.JSON, OutputFormat.LINE])
    def test_a_command_names_the_file_in_its_output(self, root: Path, output: OutputFormat) -> None:
        enforcer = self._command(root, output)
        judge = EnforcerJudge()
        broken = run(judge.judge(enforcer, root, "src/broken.txt"))
        clean = run(judge.judge(enforcer, root, "src/clean.txt"))
        assert broken.failed is True
        assert broken.names("src/broken.txt")
        assert clean.failed is False
        assert clean.files == []

    @pytest.mark.parametrize("output", [OutputFormat.SARIF, OutputFormat.JSON, OutputFormat.LINE])
    @pytest.mark.parametrize("style", ["absolute", "dotted", "backslash"])
    def test_a_path_in_the_output_is_normalised_to_the_project_relative_path(
        self, root: Path, output: OutputFormat, style: str
    ) -> None:
        enforcer = self._command(root, output, style)
        outcome = run(EnforcerJudge().judge(enforcer, root, "src/broken.txt"))
        assert outcome.failed is True
        assert outcome.files == ["src/broken.txt"]

    def test_a_test_enforcer_reads_the_file_from_the_environment(self, root: Path) -> None:
        command = EnforcerCommand(line=self._line(root, "exit-code", file_argument=False))
        enforcer = Enforcer(kind=EnforcerKind.TEST, path="tools/tool.py", what="Runs the tool.", command=command)
        judge = EnforcerJudge()
        broken = run(judge.judge(enforcer, root, "src/broken.txt"))
        clean = run(judge.judge(enforcer, root, "src/clean.txt"))
        assert (broken.failed, broken.files) == (True, ["src/broken.txt"])
        assert (clean.failed, clean.files) == (False, [])

    def test_a_review_enforcer_cannot_be_judged(self, root: Path) -> None:
        enforcer = Enforcer(kind=EnforcerKind.REVIEW, path="docs/review.md", what="A person reads it.")
        with pytest.raises(SERuleEnforcerRunError):
            run(EnforcerJudge().judge(enforcer, root, "src/broken.txt"))

    def test_a_missing_executable_cannot_be_judged(self, root: Path) -> None:
        command = EnforcerCommand(line="no-such-tool-for-hscaffold {file}")
        enforcer = Enforcer(kind=EnforcerKind.COMMAND, what="Runs a tool.", command=command)
        with pytest.raises(SERuleEnforcerRunError):
            run(EnforcerJudge().judge(enforcer, root, "src/broken.txt"))

    def test_a_pattern_on_a_missing_file_cannot_be_judged(self, root: Path) -> None:
        enforcer = self._pattern("forbidden", PatternPresence.FORBIDDEN, PatternTarget.TEXT)
        with pytest.raises(SERuleEnforcerRunError):
            run(EnforcerJudge().judge(enforcer, root, "src/missing.txt"))

    def test_an_output_that_cannot_be_read_cannot_be_judged(self, root: Path) -> None:
        script = root / "tools" / "garbage.py"
        script.write_text("import sys\nprint('not json')\nsys.exit(1)\n", encoding="utf-8")
        python = shlex.quote(Path(sys.executable).as_posix())
        line = f"{python} {shlex.quote(script.as_posix())} {{file}}"
        command = EnforcerCommand(line=line, output=OutputFormat.SARIF)
        enforcer = Enforcer(kind=EnforcerKind.COMMAND, what="Prints garbage.", command=command)
        with pytest.raises(SERuleEnforcerRunError):
            run(EnforcerJudge().judge(enforcer, root, "src/broken.txt"))
