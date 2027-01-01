from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.engine.brief.check.check import BriefTemplateCheck
from hscaffold.engine.brief.render.render import BriefRenderer
from hscaffold.model.engine.brief.violation.enums import BriefViolationKind


class TestBriefTemplates:
    WORKER = "ticket/run/worker.md"
    TEMPLATES = Path(__file__).resolve().parents[3] / "src" / "hscaffold" / "conf" / "templates"

    def test_every_shipped_brief_template_holds_its_untrusted_texts_in_blocks(self) -> None:
        assert BriefTemplateCheck().check_all() == []

    def test_the_catalogue_holds_the_shipped_templates_and_their_untrusted_fields(self) -> None:
        review = ["diff", "assumptions", "findings"]

        assert {entry.path: entry.fields for entry in BriefRenderer().catalog().templates} == {
            self.WORKER: ["instruction"],
            "ticket/planner.md": ["problem"],
            "ticket/review/full.md": review,
            "ticket/review/confirm.md": review,
            "adoption/screen/brief.md": ["states"],
            "board/watch/classifier.md": ["comment", "files"],
        }

    def test_a_field_moved_out_of_its_block_is_named_with_its_template(self, tmp_path: Path) -> None:
        text = (self.TEMPLATES / self.WORKER).read_text(encoding="utf-8")
        assert "{{instruction}}" in text
        copy = tmp_path / "worker.md"
        copy.write_text(text.replace("{{instruction}}", "") + "\n{{instruction}}\n", encoding="utf-8")

        violations = BriefTemplateCheck().check(self.WORKER, copy.read_text(encoding="utf-8"), ["instruction"])

        assert [violation.kind for violation in violations] == [BriefViolationKind.OUTSIDE_BLOCK]
        assert self.WORKER in violations[0].message
        assert "instruction" in violations[0].message
