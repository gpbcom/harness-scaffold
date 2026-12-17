from __future__ import annotations

import shlex
import sys
from asyncio import run
from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.enforcer.command.command import EnforcerCommand
from hscaffold.model.module.rule.enforcer.command.enums import OutputFormat
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enforcer.pattern.pattern import EnforcerPattern
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.enums import EnforcerKind, FindingKind
from hscaffold.model.module.rule.example.example import RuleExamples
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.report.report import RuleReport
from hscaffold.module.rule.enforcer.enforcer import EnforcerJudge
from hscaffold.module.rule.enforcer.proof import RuleProof

TOOL = """\
import os
import sys
from pathlib import Path

name = sys.argv[1] if len(sys.argv) > 1 else os.environ["HSCAFFOLD_RULE_FILE"]
if "forbidden" not in Path(name).read_text(encoding="utf-8"):
    sys.exit(0)
print(name)
sys.exit(1)
"""

BROKEN = "examples/broken.txt"
CLEAN = "examples/clean.txt"
RULE_FILE = ".harness/rules/pages/RULE-1.yaml"


class TestRuleProof:
    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        root = tmp_path.resolve()
        (root / "tools").mkdir()
        (root / "tools" / "tool.py").write_text(TOOL, encoding="utf-8")
        (root / "examples").mkdir()
        (root / BROKEN).write_text("a forbidden word\n", encoding="utf-8")
        (root / CLEAN).write_text("all good\n", encoding="utf-8")
        return root

    def _line(self, root: Path, file_argument: bool) -> str:
        python = shlex.quote(Path(sys.executable).as_posix())
        tool = shlex.quote((root / "tools" / "tool.py").as_posix())
        return f"{python} {tool}" + (" {file}" if file_argument else "")

    def _enforcer(self, root: Path, kind: str) -> Enforcer:
        match kind:
            case "command":
                command = EnforcerCommand(line=self._line(root, True), output=OutputFormat.EXIT_CODE)
                return Enforcer(kind=EnforcerKind.COMMAND, what="Refuses the forbidden word.", command=command)
            case "test":
                command = EnforcerCommand(line=self._line(root, False))
                return Enforcer(kind=EnforcerKind.TEST, path="tools/tool.py", what="Runs the tool.", command=command)
            case _:
                pattern = EnforcerPattern(expression="forbidden")
                return Enforcer(kind=EnforcerKind.PATTERN, what="Refuses the forbidden word.", pattern=pattern)

    def _report(
        self, enforcers: List[Enforcer], retired: bool = False, findings: Optional[List[RuleFinding]] = None
    ) -> RuleReport:
        definition = RuleDefinition(id="RULE-1", examples=RuleExamples(broken=BROKEN, clean=CLEAN), enforcers=enforcers)
        entry = RuleEntry(id="RULE-1", title="No forbidden word", statement="No forbidden word.", retired=retired)
        return RuleReport(
            registry_path="registry.yaml", entries=[entry], definitions=[definition], findings=findings or []
        )

    def _prove(self, root: Path, report: RuleReport) -> RuleReport:
        return run(RuleProof().prove(root, RulesConfig(), report))

    @pytest.mark.parametrize("kind", ["command", "pattern", "test"])
    def test_a_rule_that_fails_on_its_broken_example_naming_it_adds_no_finding(self, root: Path, kind: str) -> None:
        enforcer = self._enforcer(root, kind)
        outcome = run(EnforcerJudge().judge(enforcer, root, BROKEN))
        assert outcome.failed is True
        assert outcome.names(BROKEN)
        proved = self._prove(root, self._report([enforcer]))
        assert proved.findings == []

    @pytest.mark.parametrize("kind", ["command", "pattern", "test"])
    def test_a_rule_that_passes_on_its_clean_example_adds_no_finding(self, root: Path, kind: str) -> None:
        outcome = run(EnforcerJudge().judge(self._enforcer(root, kind), root, CLEAN))
        assert outcome.failed is False
        proved = self._prove(root, self._report([self._enforcer(root, kind)]))
        assert proved.findings == []

    def test_an_enforcer_that_passes_on_its_broken_example_is_reported(self, root: Path) -> None:
        pattern = EnforcerPattern(expression="never-present")
        enforcer = Enforcer(kind=EnforcerKind.PATTERN, what="Matches nothing.", pattern=pattern)
        proved = self._prove(root, self._report([enforcer]))
        assert proved.findings == [
            RuleFinding(kind=FindingKind.BROKEN_EXAMPLE_PASSES, rule_id="RULE-1", subject=BROKEN, file=RULE_FILE)
        ]

    def test_an_enforcer_that_fails_on_its_clean_example_is_reported_with_the_file_flagged(self, root: Path) -> None:
        pattern = EnforcerPattern(expression=r"\w")
        enforcer = Enforcer(kind=EnforcerKind.PATTERN, what="Matches any word.", pattern=pattern)
        proved = self._prove(root, self._report([enforcer]))
        assert proved.findings == [
            RuleFinding(kind=FindingKind.CLEAN_EXAMPLE_FLAGGED, rule_id="RULE-1", subject=CLEAN, file=RULE_FILE)
        ]

    def test_a_clean_example_flagged_names_the_first_file_the_tool_named(self, root: Path) -> None:
        script = root / "tools" / "other.py"
        script.write_text("import sys\nprint('elsewhere.txt:1: no')\nsys.exit(1)\n", encoding="utf-8")
        python = shlex.quote(Path(sys.executable).as_posix())
        line = f"{python} {shlex.quote(script.as_posix())} {{file}}"
        command = EnforcerCommand(line=line, output=OutputFormat.LINE, file_pattern=r"^(?P<file>.+?):\d+:")
        enforcer = Enforcer(kind=EnforcerKind.COMMAND, what="Always fails.", command=command)
        proved = self._prove(root, self._report([enforcer]))
        assert [(finding.kind, finding.subject) for finding in proved.findings] == [
            (FindingKind.BROKEN_EXAMPLE_PASSES, BROKEN),
            (FindingKind.CLEAN_EXAMPLE_FLAGGED, "elsewhere.txt"),
        ]

    def test_a_command_that_fails_without_naming_the_broken_file_is_reported(self, root: Path) -> None:
        script = root / "tools" / "other.py"
        script.write_text('import sys\nprint(\'{"issues": [{"file": "x.txt"}]}\')\nsys.exit(1)\n', encoding="utf-8")
        python = shlex.quote(Path(sys.executable).as_posix())
        line = f"{python} {shlex.quote(script.as_posix())} {{file}}"
        command = EnforcerCommand(line=line, output=OutputFormat.JSON, file_key="file")
        enforcer = Enforcer(kind=EnforcerKind.COMMAND, what="Names another file.", command=command)
        proved = self._prove(root, self._report([enforcer]))
        kinds = [finding.kind for finding in proved.findings]
        assert kinds[0] == FindingKind.BROKEN_EXAMPLE_PASSES
        assert proved.findings[0].subject == BROKEN
        assert proved.findings[0].file == RULE_FILE

    def test_a_missing_tool_makes_the_enforcer_unrunnable(self, root: Path) -> None:
        command = EnforcerCommand(line="no-such-tool-for-hscaffold {file}")
        enforcer = Enforcer(kind=EnforcerKind.COMMAND, what="Runs a missing tool.", command=command)
        proved = self._prove(root, self._report([enforcer]))
        assert proved.findings == [
            RuleFinding(
                kind=FindingKind.ENFORCER_UNRUNNABLE,
                rule_id="RULE-1",
                subject="Runs a missing tool.",
                file=RULE_FILE,
            )
        ]

    def test_a_rule_with_no_enforcer_that_runs_is_unrunnable(self, root: Path) -> None:
        enforcer = Enforcer(kind=EnforcerKind.SCRIPT, path="tools/tool.py", what="Checks it.")
        proved = self._prove(root, self._report([enforcer]))
        assert proved.findings == [
            RuleFinding(
                kind=FindingKind.ENFORCER_UNRUNNABLE,
                rule_id="RULE-1",
                subject="no enforcer runs on the examples",
                file=RULE_FILE,
            )
        ]

    def test_a_review_enforcer_beside_a_pattern_is_never_run(self, root: Path) -> None:
        review = Enforcer(kind=EnforcerKind.REVIEW, path="docs/review.md", what="A person reads it.")
        proved = self._prove(root, self._report([review, self._enforcer(root, "pattern")]))
        assert proved.findings == []

    @pytest.mark.parametrize("kind", [EnforcerKind.REVIEW, EnforcerKind.AGENT])
    def test_a_rule_with_only_readings_is_not_run(self, root: Path, kind: EnforcerKind) -> None:
        reading = Enforcer(kind=kind, path="docs/review.md", what="A reader reads it.")
        proved = self._prove(root, self._report([reading]))
        assert proved.findings == []

    @pytest.mark.parametrize(
        "earlier",
        [
            RuleFinding(kind=FindingKind.PATH_NOT_FOUND, rule_id="RULE-1", subject=BROKEN),
            RuleFinding(kind=FindingKind.PATH_NOT_FOUND, rule_id="RULE-1", subject=CLEAN),
            RuleFinding(kind=FindingKind.RULE_FILE_INVALID, rule_id="RULE-1", file=RULE_FILE),
        ],
    )
    def test_a_rule_with_a_missing_example_or_an_invalid_file_is_skipped(
        self, root: Path, earlier: RuleFinding
    ) -> None:
        pattern = EnforcerPattern(expression="never-present")
        enforcer = Enforcer(kind=EnforcerKind.PATTERN, what="Matches nothing.", pattern=pattern)
        proved = self._prove(root, self._report([enforcer], findings=[earlier]))
        assert proved.findings == [earlier]

    def test_a_retired_rule_is_skipped(self, root: Path) -> None:
        pattern = EnforcerPattern(expression="never-present")
        enforcer = Enforcer(kind=EnforcerKind.PATTERN, what="Matches nothing.", pattern=pattern)
        proved = self._prove(root, self._report([enforcer], retired=True))
        assert proved.findings == []

    def test_a_rule_without_a_definition_is_skipped(self, root: Path) -> None:
        entry = RuleEntry(id="RULE-1", title="No forbidden word", statement="No forbidden word.")
        proved = self._prove(root, RuleReport(registry_path="registry.yaml", entries=[entry]))
        assert proved.findings == []

    def test_the_proof_findings_follow_the_earlier_ones_and_the_rest_is_unchanged(self, root: Path) -> None:
        pattern = EnforcerPattern(expression="never-present")
        enforcer = Enforcer(kind=EnforcerKind.PATTERN, what="Matches nothing.", pattern=pattern)
        earlier = RuleFinding(kind=FindingKind.PATH_NOT_FOUND, rule_id="RULE-2", subject="docs/missing.md")
        question = RuleFinding(kind=FindingKind.EXAMPLES_MISSING, rule_id="RULE-2")
        base = self._report([enforcer], findings=[earlier])
        report = base.model_copy(update={"questions": [question]})
        proved = self._prove(root, report)
        assert [finding.kind for finding in proved.findings] == [
            FindingKind.PATH_NOT_FOUND,
            FindingKind.BROKEN_EXAMPLE_PASSES,
        ]
        assert proved.findings[0] == earlier
        assert proved.questions == [question]
        assert proved.definitions == report.definitions
        assert proved.entries == report.entries
        assert report.findings == [earlier]

    def test_the_proof_goes_rule_by_rule_in_the_order_of_the_entries(self, root: Path) -> None:
        pattern = EnforcerPattern(expression="never-present")
        enforcer = Enforcer(kind=EnforcerKind.PATTERN, what="Matches nothing.", pattern=pattern)
        examples = RuleExamples(broken=BROKEN, clean=CLEAN)
        ids = ["RULE-2", "RULE-1"]
        report = RuleReport(
            registry_path="registry.yaml",
            entries=[RuleEntry(id=rule_id, title="Title", statement="Statement.") for rule_id in ids],
            definitions=[RuleDefinition(id=rule_id, examples=examples, enforcers=[enforcer]) for rule_id in ids],
        )
        proved = self._prove(root, report)
        assert [finding.rule_id for finding in proved.findings] == ids
