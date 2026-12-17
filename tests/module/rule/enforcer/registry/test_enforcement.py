from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Dict, List, Tuple

import pytest
import yaml

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.module.rule.check.check import RuleCheck
from hscaffold.module.rule.enforcer.registry.file import EnforcementRegistryFile
from hscaffold.module.rule.enforcer.registry.registry import RuleEnforcement
from hscaffold.module.rule.exception import (
    SERuleEnforcerKindUnknownError,
    SERuleEnforcerPathMissingError,
    SERuleInputMissingError,
    SERuleRegistryOrphanError,
    SERuleRegistryUnreadableError,
    SERuleUnknownError,
)

REGISTRY = ".harness/rules/enforcement.json"


class TestRuleEnforcement:
    @staticmethod
    def project(root: Path) -> None:
        data = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "modules": {"rules": True},
        }
        (root / "harness.yaml").write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
        index = (
            "# Rules\n\n"
            '- <a id="rule-3"></a>[**RULE-3**](pages/RULE-3.md) **Tests come first.** Write tests before code.\n'
        )
        pages = root / ".harness" / "rules" / "pages"
        pages.mkdir(parents=True)
        (root / ".harness" / "rules" / "index.md").write_text(index, encoding="utf-8")
        page = (
            '# <a id="rule-3"></a>RULE-3: Tests come first\n\n'
            "## Rule\n\nWrite tests first.\n\n## Why\n\nIt proves the code.\n\n## Check\n\nA test.\n"
        )
        (pages / "RULE-3.md").write_text(page, encoding="utf-8")
        for relative in ("tests/rules/test_index.py", ".claude/agents/reviewer.md", ".claude/hooks/guard.py"):
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("content\n", encoding="utf-8")

    @staticmethod
    def console() -> Tuple[TerminalConsole, io.StringIO]:
        stream = io.StringIO()
        probe = ModeProbe(environment={"NO_COLOR": "1"}, stdout=stream, stdin=io.StringIO(""), non_interactive=True)
        return TerminalConsole(probe=probe), stream

    def flow(self, tmp_path: Path) -> Tuple[RuleEnforcement, io.StringIO]:
        self.project(tmp_path)
        console, stream = self.console()
        return RuleEnforcement(tmp_path, console=console), stream

    def test_a_test_enforcer_is_written_and_the_rule_passes(self, tmp_path: Path) -> None:
        flow, stream = self.flow(tmp_path)

        code = flow.enforce("RULE-3", kind="test", path="tests/rules/test_index.py", what="the index is checked")

        registry = EnforcementRegistryFile().load(tmp_path / REGISTRY)
        assert code == ExitCode.SUCCESS
        assert [(item.kind.value, item.path) for item in registry.enforcers("RULE-3")] == [
            ("test", "tests/rules/test_index.py")
        ]
        report = RuleCheck().inspect(tmp_path, RulesConfig(), only="RULE-3")
        assert report.passed
        rows = [line for line in stream.getvalue().splitlines() if line.startswith("RULE-3")]
        assert len(rows) == 1
        assert "FAIL" not in rows[0]
        assert " ".join(rows[0].split()).endswith("ASK no examples, add them?")

    def test_a_second_identical_run_changes_no_byte(self, tmp_path: Path) -> None:
        flow, _ = self.flow(tmp_path)
        arguments: Dict[str, str] = {"kind": "test", "path": "tests/rules/test_index.py", "what": "checked"}
        flow.enforce("RULE-3", **arguments)
        before = (tmp_path / REGISTRY).read_bytes()

        code = flow.enforce("RULE-3", **arguments)

        assert code == ExitCode.SUCCESS
        assert (tmp_path / REGISTRY).read_bytes() == before

    def test_an_agent_only_enforcer_is_written_and_reported_as_reading_only(self, tmp_path: Path) -> None:
        flow, stream = self.flow(tmp_path)

        code = flow.enforce("RULE-3", kind="agent", path=".claude/agents/reviewer.md", what="the reviewer reads")

        assert code == ExitCode.FAILURE
        assert "reading only" in stream.getvalue()
        registry = EnforcementRegistryFile().load(tmp_path / REGISTRY)
        assert len(registry.enforcers("RULE-3")) == 1

    def test_an_unknown_rule_is_refused(self, tmp_path: Path) -> None:
        flow, _ = self.flow(tmp_path)

        with pytest.raises(SERuleUnknownError) as caught:
            flow.enforce("RULE-99", kind="test", path="tests/rules/test_index.py", what="x")

        assert "RULE-99" in caught.value.cause
        assert not (tmp_path / REGISTRY).exists()

    def test_an_unknown_kind_is_refused_and_the_six_kinds_are_listed(self, tmp_path: Path) -> None:
        flow, _ = self.flow(tmp_path)

        with pytest.raises(SERuleEnforcerKindUnknownError) as caught:
            flow.enforce("RULE-3", kind="magic", path="tests/rules/test_index.py", what="x")

        assert "magic" in caught.value.cause
        for kind in ("agent", "ci", "hook", "script", "test", "workflow"):
            assert kind in caught.value.message
        assert not (tmp_path / REGISTRY).exists()

    def test_a_missing_path_is_refused_and_the_registry_is_unchanged(self, tmp_path: Path) -> None:
        flow, _ = self.flow(tmp_path)
        flow.enforce("RULE-3", kind="test", path="tests/rules/test_index.py", what="x")
        before = (tmp_path / REGISTRY).read_bytes()

        with pytest.raises(SERuleEnforcerPathMissingError) as caught:
            flow.enforce("RULE-3", kind="hook", path="hooks/absent.py", what="x")

        assert "hooks/absent.py" in caught.value.cause
        assert (tmp_path / REGISTRY).read_bytes() == before

    @pytest.mark.parametrize(
        ("arguments", "option"),
        [
            ({"kind": "test", "what": "x"}, "--path"),
            ({"kind": "test", "path": "tests/rules/test_index.py"}, "--what"),
            ({"kind": "test", "path": "tests/rules/test_index.py", "what": "  "}, "--what"),
        ],
    )
    def test_a_missing_option_is_named(self, tmp_path: Path, arguments: Dict[str, str], option: str) -> None:
        flow, _ = self.flow(tmp_path)

        with pytest.raises(SERuleInputMissingError) as caught:
            flow.enforce("RULE-3", **arguments)

        assert option in caught.value.cause
        assert not (tmp_path / REGISTRY).exists()

    def test_a_path_with_backslashes_is_stored_with_slashes(self, tmp_path: Path) -> None:
        flow, _ = self.flow(tmp_path)

        flow.enforce("RULE-3", kind="hook", path=".claude\\hooks\\guard.py", what="the guard runs")

        registry = EnforcementRegistryFile().load(tmp_path / REGISTRY)
        assert [item.path for item in registry.enforcers("RULE-3")] == [".claude/hooks/guard.py"]

    def test_a_registry_entry_for_a_rule_not_in_the_index_is_refused(self, tmp_path: Path) -> None:
        flow, _ = self.flow(tmp_path)
        orphan = {"rules": {"RULE-9": [{"kind": "test", "path": "tests/rules/test_index.py", "what": "x"}]}}
        registry_path = tmp_path / REGISTRY
        registry_path.write_text(json.dumps(orphan), encoding="utf-8")
        before = registry_path.read_bytes()

        with pytest.raises(SERuleRegistryOrphanError) as caught:
            flow.enforce("RULE-3", kind="test", path="tests/rules/test_index.py", what="x")

        assert "RULE-9" in caught.value.cause
        assert registry_path.read_bytes() == before

    def test_remove_drops_the_enforcer_and_the_rule_is_unenforced(self, tmp_path: Path) -> None:
        flow, _ = self.flow(tmp_path)
        flow.enforce("RULE-3", kind="test", path="tests/rules/test_index.py", what="x")

        flow.enforce("RULE-3", remove="tests/rules/test_index.py")

        registry = EnforcementRegistryFile().load(tmp_path / REGISTRY)
        assert registry.enforcers("RULE-3") == []
        report = RuleCheck().inspect(tmp_path, RulesConfig(), only="RULE-3")
        kinds: List[FindingKind] = [finding.kind for finding in report.findings]
        assert kinds == [FindingKind.UNENFORCED]

    def test_remove_returns_failure_and_reports_unenforced(self, tmp_path: Path) -> None:
        flow, stream = self.flow(tmp_path)
        flow.enforce("RULE-3", kind="test", path="tests/rules/test_index.py", what="x")

        code = flow.enforce("RULE-3", remove="tests/rules/test_index.py")

        assert code == ExitCode.FAILURE
        assert "unenforced" in stream.getvalue()

    def test_an_invalid_registry_is_refused(self, tmp_path: Path) -> None:
        flow, _ = self.flow(tmp_path)
        (tmp_path / REGISTRY).write_text("{not json", encoding="utf-8")

        with pytest.raises(SERuleRegistryUnreadableError):
            flow.enforce("RULE-3", kind="test", path="tests/rules/test_index.py", what="x")

    @pytest.mark.parametrize("kind", ["command", "pattern"])
    def test_a_kind_of_the_rule_file_is_refused_and_nothing_is_written(self, tmp_path: Path, kind: str) -> None:
        flow, _ = self.flow(tmp_path)

        with pytest.raises(SERuleEnforcerKindUnknownError) as caught:
            flow.enforce("RULE-3", kind=kind, path="tests/rules/test_index.py", what="x")

        assert kind in caught.value.cause
        assert "rule file" in caught.value.cause
        assert not (tmp_path / REGISTRY).exists()

    def test_a_review_with_an_existing_path_is_written_and_fails_when_alone(self, tmp_path: Path) -> None:
        flow, stream = self.flow(tmp_path)

        code = flow.enforce("RULE-3", kind="review", path=".claude/agents/reviewer.md", what="a person reads")

        registry = EnforcementRegistryFile().load(tmp_path / REGISTRY)
        assert [(item.kind.value, item.path) for item in registry.enforcers("RULE-3")] == [
            ("review", ".claude/agents/reviewer.md")
        ]
        assert code == ExitCode.FAILURE
        assert "reading only" in stream.getvalue()
        report = RuleCheck().inspect(tmp_path, RulesConfig(), only="RULE-3")
        assert [finding.kind for finding in report.findings] == [FindingKind.READING_ONLY]

    def test_a_review_beside_a_test_passes(self, tmp_path: Path) -> None:
        flow, _ = self.flow(tmp_path)
        flow.enforce("RULE-3", kind="review", path=".claude/agents/reviewer.md", what="a person reads")

        code = flow.enforce("RULE-3", kind="test", path="tests/rules/test_index.py", what="checked")

        assert code == ExitCode.SUCCESS
