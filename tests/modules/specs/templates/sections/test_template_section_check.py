from __future__ import annotations

from typing import List

import pytest

from hscaffold.models.specs.spec_templates.enums import SpecTemplateKind
from hscaffold.models.specs.spec_templates.spec_template import SpecTemplate
from hscaffold.modules.specs.exceptions import SESpecTemplateNoSection, SESpecTemplateSectionRemoved
from hscaffold.modules.specs.templates.sections.template_section_check import TemplateSectionCheck


class TestTemplateSectionCheck:
    SOURCE = ".hscaffold/overrides/docs/specs/_templates/use-case.md"
    REQUIRED = ["## Flowchart", "## Sequence diagram"]

    def _template(self, required: List[str]) -> SpecTemplate:
        return SpecTemplate(
            id="use-case",
            version="1",
            kind=SpecTemplateKind.PAGE,
            file="use-case.md",
            target="docs/specs/02-functional/use-cases",
            **{"required-sections": required},
        )

    def test_sections_lists_the_level_two_headings_in_order(self) -> None:
        text = "# Title\n\n## Summary\n\ntext\n\n## Flowchart\n"
        assert TemplateSectionCheck().sections(text) == ["## Summary", "## Flowchart"]

    def test_sections_ignores_levels_one_and_three(self) -> None:
        text = "# One\n### Three\n## Two\n#### Four\n"
        assert TemplateSectionCheck().sections(text) == ["## Two"]

    def test_sections_ignores_lines_inside_code_fences(self) -> None:
        text = "## Real\n```\n## Fenced\n```\n## After\n"
        assert TemplateSectionCheck().sections(text) == ["## Real", "## After"]

    def test_sections_right_strips_the_headings(self) -> None:
        assert TemplateSectionCheck().sections("## Flowchart   \t\n") == ["## Flowchart"]

    def test_sections_of_a_text_without_heading_is_empty(self) -> None:
        assert TemplateSectionCheck().sections("just text\n") == []

    def test_a_template_that_keeps_the_required_sections_passes(self) -> None:
        text = "## Summary\n## Flowchart\n## Sequence diagram\n## Extra\n"
        TemplateSectionCheck().check(self._template(self.REQUIRED), text, self.SOURCE)

    @pytest.mark.parametrize(
        ("text", "missing"),
        [
            ("## Sequence diagram\n## Other\n", "## Flowchart"),
            ("## Flowchart\n## Other\n", "## Sequence diagram"),
            ("## Other\n", "## Flowchart"),
        ],
    )
    def test_a_removed_required_section_is_refused(self, text: str, missing: str) -> None:
        with pytest.raises(SESpecTemplateSectionRemoved) as raised:
            TemplateSectionCheck().check(self._template(self.REQUIRED), text, self.SOURCE)
        assert self.SOURCE in raised.value.cause
        assert missing in raised.value.cause

    def test_a_text_without_any_section_is_refused_even_when_nothing_is_required(self) -> None:
        with pytest.raises(SESpecTemplateNoSection) as raised:
            TemplateSectionCheck().check(self._template([]), "# Title only\n", self.SOURCE)
        assert self.SOURCE in raised.value.cause

    def test_a_section_only_inside_a_code_fence_does_not_count(self) -> None:
        text = "## Summary\n## Sequence diagram\n```\n## Flowchart\n```\n"
        with pytest.raises(SESpecTemplateSectionRemoved) as raised:
            TemplateSectionCheck().check(self._template(self.REQUIRED), text, self.SOURCE)
        assert "## Flowchart" in raised.value.cause
