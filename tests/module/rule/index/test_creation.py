from __future__ import annotations

import io
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.module.rule.exception import (
    SERuleIndexMalformedError,
    SERuleInputMissingError,
    SERulePageExistsError,
    SERuleStatementTooLongError,
)
from hscaffold.module.rule.index.index import RuleIndexFile


class TestCreation:
    INDEX_PATH: ClassVar[str] = ".harness/rules/index.md"
    PAGES_DIR: ClassVar[str] = ".harness/rules/pages"

    @staticmethod
    def entry(number: int, retired: bool = False, prefix: str = "RULE") -> str:
        mark = " *Retired.*" if retired else ""
        return (
            f'- <a id="{prefix.lower()}-{number}"></a>[**{prefix}-{number}**](pages/{prefix}-{number}.md){mark} '
            f"**Title {number}.** Statement {number}.\n"
        )

    def project(
        self,
        root: Path,
        entries: Optional[int] = None,
        retired_last: bool = False,
        rules_section: Optional[Dict[str, str]] = None,
    ) -> None:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "modules": {"rules": True},
        }
        if rules_section:
            rules_value: Dict[str, JsonValue] = {key: value for key, value in rules_section.items()}
            data["rules"] = rules_value
        (root / "harness.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
        if entries is not None:
            lines = ["# Rules\n", "\n"]
            for number in range(1, entries + 1):
                lines.append(self.entry(number, retired=retired_last and number == entries))
            index = root / self.INDEX_PATH
            index.parent.mkdir(parents=True, exist_ok=True)
            index.write_text("".join(lines), encoding="utf-8")

    @staticmethod
    def console(answers: str = "") -> Tuple[TerminalConsole, io.StringIO, io.StringIO]:
        out = io.StringIO()
        stdin = io.StringIO(answers)
        probe = ModeProbe(environment={"NO_COLOR": "1", "COLUMNS": "200"}, stdout=out, stdin=stdin, plain=True)
        return TerminalConsole(probe=probe), out, stdin

    @staticmethod
    def snapshot(root: Path) -> Dict[str, bytes]:
        return {str(path.relative_to(root)): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()}

    def test_a_new_rule_is_the_next_entry_with_its_page(self, tmp_path: Path) -> None:
        self.project(tmp_path, entries=12)
        console, _, _ = self.console()

        index = RuleIndexFile(tmp_path, console=console)
        code = index.create("Tests first", "Write tests first.", "Fewer bugs.", "CI.")

        assert code == ExitCode.SUCCESS
        lines = (tmp_path / self.INDEX_PATH).read_text(encoding="utf-8").splitlines()
        assert "**RULE-13**" in lines[-1]
        assert "Write tests first." in lines[-1]
        assert "**RULE-12**" in lines[-2]
        page = (tmp_path / self.PAGES_DIR / "RULE-13.md").read_text(encoding="utf-8")
        assert page.index("## 📏 Rule") < page.index("## 💭 Why") < page.index("## 🛡️ Check")
        assert "Fewer bugs." in page

    def test_a_retired_highest_rule_is_not_reused(self, tmp_path: Path) -> None:
        self.project(tmp_path, entries=5, retired_last=True)
        console, _, _ = self.console()

        RuleIndexFile(tmp_path, console=console).create("Next", "Statement.", "Why.", "Check.")

        assert (tmp_path / self.PAGES_DIR / "RULE-6.md").is_file()
        assert not (tmp_path / self.PAGES_DIR / "RULE-5.md").exists()

    def test_a_statement_over_the_line_limit_is_refused_and_nothing_is_written(self, tmp_path: Path) -> None:
        self.project(tmp_path, entries=2)
        console, _, _ = self.console()
        before = self.snapshot(tmp_path)

        with pytest.raises(SERuleStatementTooLongError) as caught:
            RuleIndexFile(tmp_path, console=console).create("Long", "a\nb\nc\nd", "Why.", "Check.")

        assert "4" in str(caught.value)
        assert "3" in str(caught.value)
        assert self.snapshot(tmp_path) == before

    def test_an_unlisted_existing_page_is_refused_and_nothing_is_written(self, tmp_path: Path) -> None:
        self.project(tmp_path, entries=12)
        page = tmp_path / self.PAGES_DIR / "RULE-13.md"
        page.parent.mkdir(parents=True)
        page.write_text("# stray\n", encoding="utf-8")
        console, _, _ = self.console()
        before = self.snapshot(tmp_path)

        with pytest.raises(SERulePageExistsError) as caught:
            RuleIndexFile(tmp_path, console=console).create("Stray", "Statement.", "Why.", "Check.")

        assert "RULE-13.md" in str(caught.value)
        assert self.snapshot(tmp_path) == before

    @pytest.mark.parametrize(
        ("missing", "flag"),
        [("statement", "--statement"), ("why", "--why"), ("check", "--check")],
    )
    def test_a_missing_input_is_refused_without_asking_when_non_interactive(
        self, tmp_path: Path, missing: str, flag: str
    ) -> None:
        self.project(tmp_path, entries=1)
        console, out, stdin = self.console("answer\nanswer\nanswer\n")
        values: Dict[str, Optional[str]] = {"statement": "S.", "why": "W.", "check": "C."}
        values[missing] = None
        before = self.snapshot(tmp_path)

        with pytest.raises(SERuleInputMissingError) as caught:
            RuleIndexFile(tmp_path, console=console).create(
                "Title",
                statement=values["statement"],
                why=values["why"],
                check=values["check"],
                non_interactive=True,
            )

        assert flag in str(caught.value)
        assert stdin.tell() == 0
        assert out.getvalue() == ""
        assert self.snapshot(tmp_path) == before

    def test_a_missing_input_is_asked_for_when_interactive(self, tmp_path: Path) -> None:
        self.project(tmp_path, entries=1)
        console, out, _ = self.console("Asked statement.\nAsked why.\nAsked check.\n")

        code = RuleIndexFile(tmp_path, console=console).create("Title")

        assert code == ExitCode.SUCCESS
        assert "Statement" in out.getvalue()
        page = (tmp_path / self.PAGES_DIR / "RULE-2.md").read_text(encoding="utf-8")
        assert "Asked why." in page

    def test_a_blank_answer_is_refused(self, tmp_path: Path) -> None:
        self.project(tmp_path, entries=1)
        console, _, _ = self.console("\n")

        with pytest.raises(SERuleInputMissingError):
            RuleIndexFile(tmp_path, console=console).create("Title")

    def test_a_malformed_index_is_refused_and_nothing_is_written(self, tmp_path: Path) -> None:
        self.project(tmp_path, entries=2)
        index = tmp_path / self.INDEX_PATH
        index.write_text(index.read_text(encoding="utf-8") + "- this is not an entry\n", encoding="utf-8")
        console, _, _ = self.console()
        before = self.snapshot(tmp_path)

        with pytest.raises(SERuleIndexMalformedError) as caught:
            RuleIndexFile(tmp_path, console=console).create("Title", "S.", "W.", "C.")

        assert "5" in str(caught.value)
        assert self.snapshot(tmp_path) == before

    def test_a_missing_index_is_created(self, tmp_path: Path) -> None:
        self.project(tmp_path)
        console, _, _ = self.console()

        RuleIndexFile(tmp_path, console=console).create("First", "S.", "W.", "C.")

        text = (tmp_path / self.INDEX_PATH).read_text(encoding="utf-8")
        assert text.startswith("# Rules")
        assert "**RULE-1**" in text

    def test_the_output_names_the_id_and_the_next_step(self, tmp_path: Path) -> None:
        self.project(tmp_path, entries=12)
        console, out, _ = self.console()

        RuleIndexFile(tmp_path, console=console).create("Tests first", "S.", "W.", "C.")

        printed = out.getvalue()
        assert "RULE-13" in printed
        assert "hscaffold rule enforce" in printed

    def test_the_id_prefix_of_the_configuration_is_used(self, tmp_path: Path) -> None:
        self.project(tmp_path, rules_section={"id-prefix": "TKT"})
        console, _, _ = self.console()

        RuleIndexFile(tmp_path, console=console).create("First", "S.", "W.", "C.")

        assert "**TKT-1**" in (tmp_path / self.INDEX_PATH).read_text(encoding="utf-8")
        assert (tmp_path / self.PAGES_DIR / "TKT-1.md").is_file()

    def test_a_statement_at_the_line_limit_is_accepted(self, tmp_path: Path) -> None:
        self.project(tmp_path, entries=1)
        console, _, _ = self.console()
        lines: List[str] = ["a", "b", "c"]

        code = RuleIndexFile(tmp_path, console=console).create("Three", "\n".join(lines), "W.", "C.")

        assert code == ExitCode.SUCCESS
