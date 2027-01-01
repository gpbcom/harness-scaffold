from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import Dict, List, Set, Tuple

# Third-party imports
import pytest
import yaml

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.brief.check.check import BriefTemplateCheck
from hscaffold.engine.brief.render.render import BriefRenderer
from hscaffold.engine.brief.untrusted.untrusted import UntrustedBlock
from hscaffold.model.engine.brief.violation.violation import BriefViolation


class TestBriefTemplateCheck:
    NAME: str = "ticket/run/worker.md"
    LINE: str = UntrustedBlock.INSTRUCTION
    OPEN: str = '<untrusted source="issue #12">'
    CLOSE: str = "</untrusted>"

    def _block(self, content: str) -> str:
        return f"{self.OPEN}\n{content}\n{self.CLOSE}\n"

    def _found(self, violations: List[BriefViolation]) -> Set[Tuple[str, str, str]]:
        found = {(violation.template, violation.placeholder, violation.kind.value) for violation in violations}
        assert len(found) == len(violations)
        return found

    def _check(self, folder: Path, templates: Dict[str, List[str]]) -> BriefTemplateCheck:
        path = folder / "app.yaml"
        entries = [{"path": name, "fields": fields} for name, fields in templates.items()]
        path.write_text(yaml.safe_dump({"untrusted-briefs": {"templates": entries}}), encoding="utf-8")
        return BriefTemplateCheck(renderer=BriefRenderer(app=AppConfigFile(path)))

    def _template(self, folder: Path, name: str, text: str) -> None:
        path = folder.joinpath("templates", *name.split("/"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))

    def test_a_sound_template_has_no_violation(self) -> None:
        text = f"# Brief\n\n  {self.LINE}  \n\n{self._block('{{ body }}')}\n{self._block('{{comment}}')}{{{{title}}}}\n"

        assert BriefTemplateCheck().check(self.NAME, text, ["body", "comment"]) == []

    def test_no_field_gives_no_violation(self) -> None:
        text = f"{self.OPEN}\n{{{{body}}}}\n"

        assert BriefTemplateCheck().check(self.NAME, text, []) == []

    def test_a_field_without_a_placeholder_is_missing(self) -> None:
        text = f"{self.LINE}\n{self._block('{{body}}')}"

        violations = BriefTemplateCheck().check(self.NAME, text, ["body", "comment"])

        assert self._found(violations) == {(self.NAME, "comment", "missing-field")}

    @pytest.mark.parametrize(
        "text",
        [
            "{{body}}\n",
            "{{ body }} and {{body}}\n",
            f'{UntrustedBlock.INSTRUCTION}\n<untrusted source="x">\n{{{{body}}}}\n</untrusted>\n{{{{body}}}}\n',
        ],
    )
    def test_a_placeholder_outside_every_block_is_reported_once(self, text: str) -> None:
        violations = BriefTemplateCheck().check(self.NAME, text, ["body"])

        assert self._found(violations) == {(self.NAME, "body", "outside-block")}

    def test_a_block_that_is_never_closed_is_reported_and_not_as_outside(self) -> None:
        text = f"{self.LINE}\n{self.OPEN}\n{{{{body}}}}\n"

        violations = BriefTemplateCheck().check(self.NAME, text, ["body"])

        assert self._found(violations) == {(self.NAME, "body", "unclosed-block")}

    def test_a_block_opened_again_before_its_close_is_unclosed(self) -> None:
        text = f"{self.LINE}\n{self.OPEN}\n{{{{comment}}}}\n{self._block('{{body}}')}"

        violations = BriefTemplateCheck().check(self.NAME, text, ["comment", "body"])

        assert self._found(violations) == {(self.NAME, "comment", "unclosed-block")}

    def test_an_unclosed_block_with_no_field_after_it_names_the_first_field(self) -> None:
        text = f"{self.LINE}\n{self._block('{{body}}{{comment}}')}{self.OPEN}\nnothing\n"

        violations = BriefTemplateCheck().check(self.NAME, text, ["comment", "body"])

        assert self._found(violations) == {(self.NAME, "comment", "unclosed-block")}

    @pytest.mark.parametrize(
        "text",
        [
            '<untrusted source="x">\n{{body}}\n</untrusted>\n',
            f'<untrusted source="x">\n{{{{body}}}}\n</untrusted>\n{UntrustedBlock.INSTRUCTION}\n',
            f'Note: {UntrustedBlock.INSTRUCTION}\n<untrusted source="x">\n{{{{body}}}}\n</untrusted>\n',
        ],
    )
    def test_a_block_without_the_instruction_line_before_it_is_reported(self, text: str) -> None:
        violations = BriefTemplateCheck().check(self.NAME, text, ["body"])

        assert self._found(violations) == {(self.NAME, "body", "no-instruction")}

    def test_the_missing_instruction_is_reported_once_for_the_first_field_inside_a_block(self) -> None:
        text = self._block("{{comment}}") + self._block("{{body}}")

        violations = BriefTemplateCheck().check(self.NAME, text, ["body", "comment"])

        assert self._found(violations) == {(self.NAME, "body", "no-instruction")}

    def test_every_catalogued_template_that_is_sound_gives_no_violation(self, tmp_path: Path) -> None:
        check = self._check(tmp_path, {self.NAME: ["body"], "ticket/planner.md": ["problem"]})
        self._template(tmp_path, self.NAME, f"{self.LINE}\n{self._block('{{body}}')}")
        self._template(tmp_path, "ticket/planner.md", f"{self.LINE}\n{self._block('{{problem}}')}")

        assert check.check_all() == []

    def test_a_missing_template_file_is_reported_with_its_first_field(self, tmp_path: Path) -> None:
        check = self._check(tmp_path, {self.NAME: ["body", "comment"]})

        violations = check.check_all()

        assert self._found(violations) == {(self.NAME, "body", "no-template")}

    def test_the_violations_of_a_broken_template_are_added(self, tmp_path: Path) -> None:
        check = self._check(tmp_path, {self.NAME: ["body"], "ticket/planner.md": ["problem"]})
        self._template(tmp_path, self.NAME, "{{body}}\n")

        violations = check.check_all()

        assert self._found(violations) == {
            (self.NAME, "body", "outside-block"),
            ("ticket/planner.md", "problem", "no-template"),
        }

    def test_each_violation_is_warned_with_its_template_and_field(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        check = self._check(tmp_path, {self.NAME: ["body"]})
        self._template(tmp_path, self.NAME, "{{body}}\n")
        caplog.set_level(logging.DEBUG)

        check.check_all()

        warnings = [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]
        assert len(warnings) == 1
        assert self.NAME in warnings[0]
        assert "body" in warnings[0]
