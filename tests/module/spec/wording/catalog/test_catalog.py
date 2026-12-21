from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.module.spec.wording.catalog.catalog import WordingCatalogSection
from hscaffold.module.spec.wording.exception import SEWordingCatalogUnreadable

SECTION_LINES = """spec-wording:
  requirement-kinds: [req]
  statement-heading: Statement
  scenario-headings: [Acceptance criteria]
  empty-bodies: ["None", "None."]
  requirement-words: [SHALL, MUST]
  placeholders: [TBD]
  vague-words: [{vague}]
  quality-words: [fast, secure, reliable]
  statement-length-words: {limit}
"""
VAGUE = "quickly, user-friendly, etc., as appropriate"


def _write(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "app.yaml"
    path.write_text(text, encoding="utf-8")
    return path


class TestWordingCatalogSection:
    def test_the_shipped_app_yaml_gives_the_defaults(self) -> None:
        catalog = WordingCatalogSection().catalog()
        assert catalog.statement_length_words == 60
        assert catalog.vague_words == ["quickly", "user-friendly", "etc.", "as appropriate"]
        assert catalog.quality_words == ["fast", "secure", "reliable"]
        assert catalog.requirement_words == ["SHALL", "MUST"]
        assert catalog.placeholders == ["TBD"]
        assert catalog.requirement_kinds == ["req"]
        assert catalog.statement_heading == "Statement"
        assert catalog.scenario_headings == ["Acceptance criteria"]
        assert catalog.empty_bodies == ["None", "None."]

    def test_the_length_limit_is_data(self, tmp_path: Path) -> None:
        path = _write(tmp_path, SECTION_LINES.format(vague=VAGUE, limit=5))
        assert WordingCatalogSection(path).catalog().statement_length_words == 5

    @pytest.mark.parametrize(
        "text",
        [
            "other-section:\n  key: value\n",
            "key: [unclosed\n  : : :\n",
            SECTION_LINES.format(vague="quickly, quickly", limit=60),
        ],
        ids=["section-missing", "not-yaml", "word-named-twice"],
    )
    def test_an_unusable_app_yaml_is_refused_and_keeps_its_cause(self, tmp_path: Path, text: str) -> None:
        with pytest.raises(SEWordingCatalogUnreadable) as raised:
            WordingCatalogSection(_write(tmp_path, text)).catalog()
        assert raised.value.__cause__ is not None
