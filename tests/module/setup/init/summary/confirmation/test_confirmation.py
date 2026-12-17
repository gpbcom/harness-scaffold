from __future__ import annotations

# Standard library imports
import io
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional, Tuple, Union

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileUnwritable
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.language.exception import SELanguageConfigUnknownToolchain
from hscaffold.model.module.setup.summary.clash.clash import SummaryClash
from hscaffold.model.module.setup.summary.enums import SummaryChoice, SummaryGroupKind, SummaryStep
from hscaffold.model.module.setup.summary.file.group.group import SummaryFileGroup
from hscaffold.model.module.setup.summary.summary import SetupSummary
from hscaffold.module.setup.init.summary.confirmation.confirmation import SummaryConfirmation

Language = Union[str, Dict[str, str]]
Terminal = Callable[..., Tuple[TerminalConsole, io.StringIO]]


class TestSummaryConfirmation:
    TOOLCHAINS: ClassVar[Dict[str, List[str]]] = {
        "python": ["default", "poetry"],
        "typescript": ["default", "npm", "jest"],
    }

    @pytest.fixture
    def terminal(self, monkeypatch: pytest.MonkeyPatch) -> Terminal:
        def build(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO]:
            out = io.StringIO()
            keys = io.StringIO("".join(line + "\n" for line in lines))
            monkeypatch.setattr(out, "isatty", lambda: True)
            monkeypatch.setattr(keys, "isatty", lambda: True)
            environment = {"TERM": "xterm-256color", "COLUMNS": "120", "NO_COLOR": "1"}
            probe = ModeProbe(environment=environment, stdout=out, stdin=keys, non_interactive=not interactive)
            return TerminalConsole(probe), out

        return build

    def config(self, languages: Optional[List[Language]] = None) -> HarnessConfig:
        chosen: List[Language] = [{"id": "python", "toolchain": "default"}] if languages is None else languages
        return HarnessConfig.model_validate(
            {
                "project": {"name": "acme-api", "description": "Billing API for Acme"},
                "languages": chosen,
                "git": {"host": "github", "main-branch": "main", "development-branch": "develop"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
                "modules": {},
            }
        )

    def summary(self, folder: Path, clashes: Optional[List[SummaryClash]] = None) -> SetupSummary:
        return SetupSummary(
            folder=str(folder),
            answers={"project": "acme-api", "languages": "python"},
            groups=[
                SummaryFileGroup(
                    kind=SummaryGroupKind.HARNESS,
                    source="harness",
                    step=SummaryStep.PROJECT,
                    paths=["harness.yaml"],
                )
            ],
            clashes=clashes or [],
            skipped=[],
            warnings=[],
        )

    def clash(self) -> SummaryClash:
        return SummaryClash(
            path="CLAUDE.md",
            sources=["python", "claude-code"],
            steps=[SummaryStep.LANGUAGES, SummaryStep.AI_TOOLS],
        )

    def keys_of(self, node: JsonValue) -> List[str]:
        found: List[str] = []
        if isinstance(node, dict):
            for key, value in node.items():
                found.append(str(key))
                found.extend(self.keys_of(value))
        elif isinstance(node, list):
            for item in node:
                found.extend(self.keys_of(item))
        return found

    @pytest.mark.parametrize("answer", ["n", ""])
    def test_no_or_an_empty_line_writes_nothing_and_says_so(
        self, tmp_path: Path, terminal: Terminal, answer: str
    ) -> None:
        console, out = terminal([answer])
        result = SummaryConfirmation(console).confirm(self.summary(tmp_path), self.config(), self.TOOLCHAINS)
        assert result == (SummaryChoice.NO, None)
        assert "Nothing was written." in out.getvalue()
        assert list(tmp_path.iterdir()) == []

    def test_the_summary_is_shown_before_the_question_is_asked(self, tmp_path: Path, terminal: Terminal) -> None:
        console, out = terminal(["n"])
        SummaryConfirmation(console).confirm(self.summary(tmp_path), self.config(), self.TOOLCHAINS)
        text = out.getvalue()
        assert text.index("acme-api") < text.index(SummaryConfirmation.QUESTION)

    def test_yes_writes_harness_yaml_that_loads_and_dumps_back_to_itself(
        self, tmp_path: Path, terminal: Terminal
    ) -> None:
        console, out = terminal(["y"])
        result = SummaryConfirmation(console).confirm(self.summary(tmp_path), self.config(), self.TOOLCHAINS)
        path = tmp_path / "harness.yaml"
        file = HarnessConfigFile()
        assert result == (SummaryChoice.YES, None)
        assert "".join(f"Wrote {path}.".split()) in "".join(out.getvalue().split())
        assert file.dump(file.load(path)) == path.read_text(encoding="utf-8")

    def test_no_key_of_the_written_file_is_a_credential(self, tmp_path: Path, terminal: Terminal) -> None:
        console, _ = terminal(["y"])
        SummaryConfirmation(console).confirm(self.summary(tmp_path), self.config(), self.TOOLCHAINS)
        data = yaml.safe_load((tmp_path / "harness.yaml").read_text(encoding="utf-8"))
        keys = self.keys_of(data)
        assert keys
        assert [key for key in keys if HarnessSection.is_credential(key)] == []

    @pytest.mark.parametrize("step", list(SummaryStep))
    def test_edit_returns_the_chosen_step_and_writes_nothing(
        self, tmp_path: Path, terminal: Terminal, step: SummaryStep
    ) -> None:
        console, _ = terminal(["e", step.value])
        result = SummaryConfirmation(console).confirm(self.summary(tmp_path), self.config(), self.TOOLCHAINS)
        assert result == (SummaryChoice.EDIT, step)
        assert list(tmp_path.iterdir()) == []

    def test_an_unwritable_harness_yaml_is_refused_and_leaves_no_partial_file(
        self, tmp_path: Path, terminal: Terminal
    ) -> None:
        (tmp_path / "harness.yaml").mkdir()
        console, _ = terminal(["y"])
        with pytest.raises(SEHarnessFileUnwritable) as raised:
            SummaryConfirmation(console).confirm(self.summary(tmp_path), self.config(), self.TOOLCHAINS)
        assert str(tmp_path / "harness.yaml") in str(raised.value)
        assert [entry.name for entry in tmp_path.iterdir()] == ["harness.yaml"]
        assert list((tmp_path / "harness.yaml").iterdir()) == []

    @pytest.mark.parametrize(
        ("languages", "expected"),
        [
            (
                [{"id": "python", "toolchain": "default"}, {"id": "typescript", "toolchain": "npm"}],
                ["python", {"id": "typescript", "toolchain": "npm"}],
            ),
            (
                [{"id": "python", "toolchain": "poetry"}, {"id": "typescript", "toolchain": "default"}],
                [{"id": "python", "toolchain": "poetry"}, "typescript"],
            ),
            (
                ["python", {"id": "typescript", "toolchain": "jest"}],
                ["python", {"id": "typescript", "toolchain": "jest"}],
            ),
        ],
    )
    def test_the_default_toolchain_is_written_as_a_bare_pack_id(
        self, tmp_path: Path, terminal: Terminal, languages: List[Language], expected: List[Language]
    ) -> None:
        console, _ = terminal(["y"])
        SummaryConfirmation(console).confirm(self.summary(tmp_path), self.config(languages), self.TOOLCHAINS)
        data = yaml.safe_load((tmp_path / "harness.yaml").read_text(encoding="utf-8"))
        assert data["languages"] == expected

    def test_an_undeclared_toolchain_is_refused_before_anything_is_shown_or_written(
        self, tmp_path: Path, terminal: Terminal
    ) -> None:
        console, out = terminal(["y"])
        config = self.config([{"id": "python", "toolchain": "cargo"}])
        with pytest.raises(SELanguageConfigUnknownToolchain) as raised:
            SummaryConfirmation(console).confirm(self.summary(tmp_path), config, self.TOOLCHAINS)
        assert "poetry" in str(raised.value)
        assert out.getvalue() == ""
        assert list(tmp_path.iterdir()) == []

    def test_a_clash_returns_to_its_first_step_without_asking_and_writes_nothing(
        self, tmp_path: Path, terminal: Terminal
    ) -> None:
        console, out = terminal([])
        summary = self.summary(tmp_path, [self.clash()])
        result = SummaryConfirmation(console).confirm(summary, self.config(), self.TOOLCHAINS)
        assert result == (SummaryChoice.EDIT, SummaryStep.LANGUAGES)
        assert SummaryConfirmation.QUESTION not in out.getvalue()
        assert list(tmp_path.iterdir()) == []

    def test_a_non_interactive_console_is_refused_and_writes_nothing(self, tmp_path: Path, terminal: Terminal) -> None:
        console, _ = terminal(["y"], interactive=False)
        with pytest.raises(SETerminalNonInteractiveError):
            SummaryConfirmation(console).confirm(self.summary(tmp_path), self.config(), self.TOOLCHAINS)
        assert list(tmp_path.iterdir()) == []
