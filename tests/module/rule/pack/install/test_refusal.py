from __future__ import annotations

import json
from asyncio import run
from pathlib import Path
from typing import Callable, ClassVar, Dict, List

import pytest
import yaml

from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.registry.source.exception import SEPackSourceEngineRangeError, SEPackSourceWriteError
from hscaffold.module.rule.pack.exception import (
    SERulePackAlreadyAddedError,
    SERulePackRuleTakenError,
    SERulePackUnprovedError,
)
from hscaffold.module.rule.pack.install.install import RulePackInstall
from tests.extension.registry.source.local_source import LocalSource
from tests.module.rule.pack.project import RulePackProject


class TestRefusal:
    PAGE: ClassVar[str] = '# <a id="rule-1"></a>RULE-1: Own rule\n\n## Rule\n\nA.\n\n## Why\n\nB.\n\n## Check\n\nC.\n'
    INDEX: ClassVar[str] = '# Rules\n\n- <a id="rule-1"></a>[**RULE-1**](pages/RULE-1.md) **Own rule.** A statement.\n'
    WORDS: ClassVar[Dict[str, str]] = {"TEAM-1": "wombat", "TEAM-2": "quokka"}

    def project(self, tmp_path: Path, rules: str = "") -> RulePackProject:
        project = RulePackProject(tmp_path / "project", rules)
        project.write(".harness/rules/index.md", self.INDEX)
        project.write(".harness/rules/pages/RULE-1.md", self.PAGE)
        own = {
            "id": "RULE-1",
            "severity": "error",
            "examples": {
                "broken": ".harness/rules/examples/own-broken.txt",
                "clean": ".harness/rules/examples/own-clean.txt",
            },
            "enforcers": [{"kind": "pattern", "pattern": "ibex", "what": "No ibex."}],
        }
        project.write(".harness/rules/pages/RULE-1.yaml", yaml.safe_dump(own, sort_keys=False))
        project.write(".harness/rules/examples/own-broken.txt", "ibex\n")
        project.write(".harness/rules/examples/own-clean.txt", "fine\n")
        project.write(".harness/rules/enforcement.json", json.dumps({"rules": {}}))
        project.write("src/a.py", "wombat\n")
        return project

    def assert_untouched(self, project: RulePackProject, before: Dict[str, bytes]) -> None:
        assert project.snapshot() == before
        store = project.root / ".hscaffold"
        assert not store.exists() or not [path for path in store.iterdir() if path.name.startswith("pack-")]

    def test_a_rule_whose_broken_example_passes_is_refused_and_named(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        source = RulePackProject.fill(pack_source("rules"), self.WORDS, unproved=["TEAM-2"]).tag("1.0.0")
        before = project.snapshot()
        console, _ = project.console()
        with pytest.raises(SERulePackUnprovedError) as refusal:
            run(RulePackInstall(project.root, console).add(source.url, assume_yes=True))
        assert "TEAM-2" in refusal.value.cause
        assert "TEAM-1" not in refusal.value.cause
        self.assert_untouched(project, before)

    @pytest.mark.parametrize("stray", ["index", "page"])
    def test_a_rule_id_the_project_already_has_is_refused(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource], stray: str
    ) -> None:
        project = self.project(tmp_path)
        taken = "RULE-1" if stray == "index" else "TEAM-2"
        if stray == "page":
            project.write(".harness/rules/pages/TEAM-2.md", self.PAGE)
        source = RulePackProject.fill(pack_source("rules"), {"TEAM-1": "wombat", taken: "quokka"}).tag("1.0.0")
        before = project.snapshot()
        console, _ = project.console()
        with pytest.raises(SERulePackRuleTakenError):
            run(RulePackInstall(project.root, console).add(source.url, assume_yes=True))
        self.assert_untouched(project, before)

    def test_a_pack_name_already_added_is_refused(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        source = RulePackProject.fill(pack_source("rules"), self.WORDS).tag("1.0.0")
        console, _ = project.console()
        assert run(RulePackInstall(project.root, console).add(source.url, assume_yes=True)) == ExitCode.SUCCESS
        before = project.snapshot()
        console, _ = project.console()
        with pytest.raises(SERulePackAlreadyAddedError):
            run(RulePackInstall(project.root, console).add(source.url, assume_yes=True))
        self.assert_untouched(project, before)

    def test_a_pack_named_like_a_language_of_the_project_is_refused(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        source = RulePackProject.fill(pack_source("rules"), self.WORDS, name="python").tag("1.0.0")
        before = project.snapshot()
        console, _ = project.console()
        with pytest.raises(SERulePackAlreadyAddedError):
            run(RulePackInstall(project.root, console).add(source.url, assume_yes=True))
        self.assert_untouched(project, before)

    def test_an_engine_range_that_does_not_fit_is_refused(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        source = RulePackProject.fill(pack_source("rules"), self.WORDS, engine="<0.0.1").tag("1.0.0")
        before = project.snapshot()
        console, _ = project.console()
        with pytest.raises(SEPackSourceEngineRangeError):
            run(RulePackInstall(project.root, console).add(source.url, assume_yes=True))
        self.assert_untouched(project, before)

    def test_nobody_to_answer_and_no_yes_option_prints_the_preview_and_fails(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        source = RulePackProject.fill(pack_source("rules"), self.WORDS).tag("1.0.0")
        before = project.snapshot()
        console, stream = project.console(attended=False)
        assert run(RulePackInstall(project.root, console).add(source.url)) == ExitCode.FAILURE
        output = stream.getvalue()
        assert "team-rules" in output
        assert "TEAM-1" in output
        assert "TEAM-2" in output
        self.assert_untouched(project, before)

    def test_an_answer_of_no_succeeds_and_writes_nothing(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        source = RulePackProject.fill(pack_source("rules"), self.WORDS).tag("1.0.0")
        before = project.snapshot()
        console, stream = project.console(answers=["n"], attended=True)
        assert run(RulePackInstall(project.root, console).add(source.url)) == ExitCode.SUCCESS
        assert "TEAM-1" in stream.getvalue()
        self.assert_untouched(project, before)

    @pytest.mark.parametrize(
        ("attended", "answers"),
        [(False, []), (True, ["another-name"])],
        ids=["nobody-to-answer", "wrong-name"],
    )
    def test_an_unsigned_pack_is_refused_when_its_name_is_not_typed_and_no_enforcer_runs(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource], attended: bool, answers: List[str]
    ) -> None:
        project = self.project(tmp_path)
        source = RulePackProject.fill(pack_source("rules"), self.WORDS, unproved=["TEAM-1"])
        source.tag("1.0.0", signing="none")
        before = project.snapshot()
        console, _ = project.console(answers=answers, attended=attended)
        code = run(RulePackInstall(project.root, console).add(source.url, assume_yes=True))
        assert code == ExitCode.FAILURE
        self.assert_untouched(project, before)

    def test_a_failure_of_the_last_step_gives_back_every_file(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        project.write(".hscaffold/packs", "not a folder\n")
        source = RulePackProject.fill(pack_source("rules"), self.WORDS).tag("1.0.0")
        before = project.snapshot()
        console, _ = project.console()
        with pytest.raises(SEPackSourceWriteError):
            run(RulePackInstall(project.root, console).add(source.url, assume_yes=True))
        self.assert_untouched(project, before)
