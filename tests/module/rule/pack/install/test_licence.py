from __future__ import annotations

from asyncio import run
from pathlib import Path
from typing import Callable, ClassVar, Dict

from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.module.rule.pack.install.install import RulePackInstall
from tests.extension.registry.source.local_source import LocalSource
from tests.module.rule.pack.project import RulePackProject


class TestRulePackLicence:
    WORDS: ClassVar[Dict[str, str]] = {"TEAM-1": "wombat", "TEAM-2": "quokka"}
    HOMEPAGE: ClassVar[str] = "https://example.invalid/team-rules"

    def project(self, tmp_path: Path) -> RulePackProject:
        project = RulePackProject(tmp_path / "project")
        project.write(".harness/rules/index.md", "# Rules\n")
        project.write("src/a.py", "wombat\n")
        return project

    def release(self, source: LocalSource, version: str, terms: str) -> LocalSource:
        RulePackProject.fill(source, self.WORDS)
        source.manifest_text += terms
        return source.tag(version)

    def preview(self, project: RulePackProject, source: LocalSource) -> str:
        console, stream = project.console()
        code = run(RulePackInstall(project.root, console).add(source.url, assume_yes=True))
        assert code == ExitCode.SUCCESS
        return " ".join(stream.getvalue().split())

    def licence(self, project: RulePackProject) -> str:
        pin = PackSource(project.root).lock.read(project.root).find(PackKind.RULE, "team-rules")
        assert pin is not None
        return str(pin.licence)

    def test_the_preview_shows_the_source_licence_and_homepage_before_the_rules(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        terms = f"licence: Apache-2.0\nhomepage: {self.HOMEPAGE}\n"
        source = self.release(pack_source("rules"), "1.0.0", terms)
        output = self.preview(project, source)
        first_rule = output.index("TEAM-1")
        for line in (f"source: {source.url}", "licence: Apache-2.0", f"homepage: {self.HOMEPAGE}"):
            assert line in output
            assert output.index(line) < first_rule
        assert "licence changed:" not in output
        assert self.licence(project) == "Apache-2.0"

    def test_a_pack_that_states_no_licence_is_shown_as_not_stated(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        source = self.release(pack_source("rules"), "1.0.0", "")
        output = self.preview(project, source)
        assert f"source: {source.url}" in output
        assert "licence: not stated" in output
        assert "homepage:" not in output

    def test_a_licence_change_is_shown_before_the_question_and_a_no_writes_nothing(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = self.project(tmp_path)
        source = self.release(pack_source("rules"), "1.0.0", "licence: MIT\n")
        self.preview(project, source)
        self.release(source, "2.0.0", "licence: Apache-2.0\n")
        before = project.snapshot()
        console, stream = project.console(answers=["n"], attended=True)
        code = run(RulePackInstall(project.root, console).update("team-rules"))
        assert code == ExitCode.SUCCESS
        output = " ".join(stream.getvalue().split())
        assert "licence changed: MIT -> Apache-2.0" in output
        assert output.index("licence changed: MIT -> Apache-2.0") < output.index(RulePackInstall.QUESTION)
        assert project.snapshot() == before
