from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.module.document.catalog.catalog import DocumentIconCatalog
from hscaffold.model.module.document.icon.enums import DocumentIconGroup
from hscaffold.model.module.document.icon.icon import DocumentIcon
from hscaffold.module.document.exception import (
    SEDocumentIconListInvalid,
    SEDocumentIconListUnreadable,
    SEDocumentIconUnknown,
    SEDocumentIconWordUnknown,
)
from hscaffold.module.document.icon.icon import DocumentIcons

SHIPPED_NAMES = [
    "not-started",
    "running",
    "done",
    "awaiting",
    "approved",
    "backlog",
    "planned",
    "in-review",
    "merged",
    "failed",
    "blocked",
    "waiting",
    "skipped",
    "warning",
    "information",
    "next-step",
    "refused",
    "out-of-scope",
    "home",
    "specifications",
    "vision",
    "persona",
    "team",
    "functional-capability",
    "technical-capability",
    "non-functional",
    "use-case",
    "flow",
    "rule",
    "entity",
    "screen",
    "requirement",
    "interface",
    "decision",
    "question",
    "template",
    "phase",
    "epic",
    "sprint",
    "ticket",
    "wave",
    "task",
    "interview",
    "summary",
    "contents",
    "statement",
    "why",
    "context",
    "purpose",
    "options",
    "choice",
    "decided-by",
    "consequences",
    "examples",
    "exceptions",
    "configurable",
    "fields",
    "relations",
    "lifecycle",
    "format",
    "applies-to",
    "used-by",
    "trigger",
    "frequency",
    "preconditions",
    "postconditions",
    "main-flow",
    "alternative-flows",
    "errors",
    "sequence-diagram",
    "operations",
    "implementations",
    "versioning",
    "ai-involvement",
    "files",
    "acceptance-criteria",
    "measure",
    "priority",
    "tests",
    "mock-up",
    "non-interactive",
    "narrow-terminals",
    "accessibility",
    "pains",
    "daily-tasks",
    "occasional-tasks",
    "environment",
    "skill-level",
    "scope",
    "dependencies",
    "exit-criteria",
    "demo",
    "risks",
    "how-to-read",
    "icon-legend",
    "delivers",
    "what-changed",
    "builds-on",
    "assumptions",
    "dependency-graph",
    "events",
    "timings",
    "tokens",
    "evidence",
    "look-first",
    "follow-ups",
    "rework",
    "levers",
    "enforcement",
    "review",
    "previous",
    "up",
    "next",
]


def small_catalog() -> DocumentIconCatalog:
    return DocumentIconCatalog(
        icons=[
            DocumentIcon(name="done", group=DocumentIconGroup.STATE, icon="✅", words=["done", "passed"]),
            DocumentIcon(name="summary", group=DocumentIconGroup.SECTION, icon="📑", words=["summary"]),
            DocumentIcon(name="next", group=DocumentIconGroup.NAVIGATION, icon="➡️", words=["next"]),
        ]
    )


def write_app(folder: Path, content: str) -> AppConfigFile:
    path = folder / "app.yaml"
    path.write_text(content, encoding="utf-8")
    return AppConfigFile(path)


def entry_yaml(**fields: str) -> str:
    base: Dict[str, str] = {"name": "done", "group": "state", "icon": "✅", "words": '["done"]'}
    base.update(fields)
    return "  - " + "\n    ".join(f"{key}: {value}" for key, value in base.items() if value != "") + "\n"


def app_text(entries: List[str]) -> str:
    return "document-icons:\n  icons:\n" + "".join(entries)


class TestDocumentIconList:
    def test_the_shipped_list_loads_and_holds_every_entry_of_the_interface(self) -> None:
        names = [entry.name for entry in DocumentIcons().catalog().icons]

        assert sorted(names) == sorted(SHIPPED_NAMES)

    def test_the_shipped_list_is_read_once(self) -> None:
        icons = DocumentIcons()

        assert icons.catalog() is icons.catalog()

    def test_a_catalog_given_to_the_constructor_is_used_as_it_is(self) -> None:
        catalog = small_catalog()

        assert DocumentIcons(catalog=catalog).catalog() is catalog

    def test_the_section_and_key_are_those_of_the_interface(self) -> None:
        assert DocumentIcons.SECTION == "document-icons"
        assert DocumentIcons.LIST_KEY == "icons"
        assert DocumentIcons.LEGEND_PLACEHOLDER == "{{legend:icon}}"

    def test_a_list_of_a_temporary_file_is_read(self, tmp_path: Path) -> None:
        app = write_app(tmp_path, app_text([entry_yaml(), entry_yaml(name="failed", icon="❌", words='["failed"]')]))

        names = [entry.name for entry in DocumentIcons(app_config=app).catalog().icons]

        assert names == ["done", "failed"]

    def test_an_icon_used_twice_is_refused_naming_the_entries(self, tmp_path: Path) -> None:
        app = write_app(tmp_path, app_text([entry_yaml(), entry_yaml(name="finished")]))

        with pytest.raises(SEDocumentIconListInvalid) as raised:
            DocumentIcons(app_config=app).catalog()

        assert "done" in str(raised.value)
        assert "finished" in str(raised.value)

    def test_an_entry_with_no_icon_is_refused_naming_it(self, tmp_path: Path) -> None:
        app = write_app(tmp_path, app_text([entry_yaml(name="lonely", icon="")]))

        with pytest.raises(SEDocumentIconListInvalid) as raised:
            DocumentIcons(app_config=app).catalog()

        assert "lonely" in str(raised.value)

    def test_an_entry_with_no_word_is_refused_naming_it(self, tmp_path: Path) -> None:
        app = write_app(tmp_path, app_text([entry_yaml(name="silent", words="[]")]))

        with pytest.raises(SEDocumentIconListInvalid) as raised:
            DocumentIcons(app_config=app).catalog()

        assert "silent" in str(raised.value)

    def test_an_entry_with_no_name_is_refused_naming_its_position(self, tmp_path: Path) -> None:
        app = write_app(tmp_path, app_text([entry_yaml(), entry_yaml(name="", icon="❌")]))

        with pytest.raises(SEDocumentIconListInvalid):
            DocumentIcons(app_config=app).catalog()

    def test_a_missing_section_is_refused(self, tmp_path: Path) -> None:
        app = write_app(tmp_path, "other:\n  key: value\n")

        with pytest.raises(SEDocumentIconListUnreadable):
            DocumentIcons(app_config=app).catalog()

    @pytest.mark.parametrize(
        "content",
        ["document-icons: text\n", "document-icons:\n  other: []\n", "document-icons:\n  icons: text\n"],
    )
    def test_a_section_that_holds_no_list_is_refused(self, tmp_path: Path, content: str) -> None:
        app = write_app(tmp_path, content)

        with pytest.raises(SEDocumentIconListUnreadable):
            DocumentIcons(app_config=app).catalog()

    def test_an_icon_is_given_by_its_name(self) -> None:
        assert DocumentIcons(catalog=small_catalog()).icon("summary") == "📑"

    def test_an_entry_is_given_by_its_name(self) -> None:
        assert DocumentIcons(catalog=small_catalog()).entry("done").icon == "✅"

    def test_a_word_is_the_first_of_the_entry(self) -> None:
        assert DocumentIcons(catalog=small_catalog()).word("done") == "done"

    def test_a_badge_has_the_icon_and_the_first_word_by_default(self) -> None:
        assert DocumentIcons(catalog=small_catalog()).badge("done") == "✅ done"

    def test_a_badge_has_the_icon_and_a_given_word(self) -> None:
        assert DocumentIcons(catalog=small_catalog()).badge("done", "passed") == "✅ passed"

    @pytest.mark.parametrize(("level", "prefix"), [(1, "#"), (2, "##"), (4, "####")])
    def test_a_heading_has_its_level_its_icon_and_its_text(self, level: int, prefix: str) -> None:
        heading = DocumentIcons(catalog=small_catalog()).heading(level, "summary", "Summary")

        assert heading == f"{prefix} 📑 Summary"

    def test_every_icon_is_given_in_list_order(self) -> None:
        assert DocumentIcons(catalog=small_catalog()).every_icon() == ["✅", "📑", "➡️"]

    def test_an_unknown_name_is_refused_naming_it(self) -> None:
        icons = DocumentIcons(catalog=small_catalog())

        with pytest.raises(SEDocumentIconUnknown) as raised:
            icons.icon("nowhere")

        assert "nowhere" in str(raised.value)

    @pytest.mark.parametrize("method", ["entry", "word", "badge"])
    def test_every_lookup_refuses_an_unknown_name(self, method: str) -> None:
        with pytest.raises(SEDocumentIconUnknown):
            getattr(DocumentIcons(catalog=small_catalog()), method)("nowhere")

    def test_a_heading_with_an_unknown_name_is_refused(self) -> None:
        with pytest.raises(SEDocumentIconUnknown):
            DocumentIcons(catalog=small_catalog()).heading(2, "nowhere", "Text")

    def test_an_unknown_word_is_refused(self) -> None:
        with pytest.raises(SEDocumentIconWordUnknown):
            DocumentIcons(catalog=small_catalog()).badge("done", "late")
