from __future__ import annotations

import ast
from pathlib import Path
from typing import Callable, List, Tuple

import pytest

from hscaffold.models.registry.enums import RegistryKind
from hscaffold.models.setup.language_choices.language_choice import LanguageChoice
from hscaffold.models.setup.wizard_answers.wizard_answers import WizardAnswers
from hscaffold.modules.setup.languages.language_step import LanguageStep
from hscaffold.registry.entry_point import EntryPointScanner
from hscaffold.registry.registry import Registry
from hscaffold.terminal.consoles.console import TerminalConsole
from tests.lifecycle.tty import TtyProbe
from tests.registry.throw_away_package import ThrowAwayPackage

THIRD_PARTY = """\
from hscaffold.models.language_packs.descriptions.description import PackDescription
from tests.setup.languages.fakes.single_toolchain_pack import SingleToolchainPack


class Pack(SingleToolchainPack):
    def describe(self):
        return PackDescription(id="cobol", name="Cobol", extensions=[".cob"], interface_version="1")
"""

ENGINE = Path(__file__).resolve().parents[3] / "src" / "hscaffold" / "modules" / "setup"
FORBIDDEN = ("python", "typescript")


def strings_of(path: Path) -> List[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    docstrings = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            first = node.body[0] if node.body else None
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                docstrings.add(id(first.value))
    return [
        node.value.lower()
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docstrings
    ]


class TestLanguageRegistration:
    def test_a_pack_of_a_third_party_package_is_listed_with_no_change_to_the_engine(self, site: Path) -> None:
        module = f"{site.parent.name}_cobol_pack"
        group = RegistryKind.LANGUAGE_PACK.group
        ThrowAwayPackage(site, "third-party-cobol").module(module, THIRD_PARTY).declare(
            group, "cobol", f"{module}:Pack"
        ).install()
        registry = Registry(scanner=EntryPointScanner(paths=[str(site)]))
        step = LanguageStep(TerminalConsole(probe=TtyProbe()), registry, environment={"PATH": ""})
        assert registry.names(RegistryKind.LANGUAGE_PACK) == ["cobol"]
        assert [pack.describe().id for pack in step.packs()] == ["cobol"]

    def test_a_third_party_pack_is_chosen_like_the_others(
        self, site: Path, console_for: Callable[[str], Tuple[TerminalConsole, TtyProbe]]
    ) -> None:
        module = f"{site.parent.name}_cobol_chosen"
        group = RegistryKind.LANGUAGE_PACK.group
        ThrowAwayPackage(site, "third-party-chosen").module(module, THIRD_PARTY).declare(
            group, "cobol", f"{module}:Pack"
        ).install()
        registry = Registry(scanner=EntryPointScanner(paths=[str(site)]))
        console, probe = console_for("1\n")
        step = LanguageStep(console, registry, environment={"PATH": ""})
        result = step.answer(WizardAnswers())
        assert result.languages == [LanguageChoice(id="cobol")]
        assert "Cobol" in probe.output.getvalue()

    @pytest.mark.parametrize("file", ["languages/language_step.py", "toolchains/toolchain_question.py"])
    def test_the_engine_holds_no_pack_name(self, file: str) -> None:
        literals = strings_of(ENGINE / file)
        assert [text for text in literals if any(name in text for name in FORBIDDEN)] == []
