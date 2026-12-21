from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.kind.kind import SpecKind
from hscaffold.model.module.spec.page.enums import SpecPageVariant
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.spec.exception import SESpecInterfaceMissing, SESpecPageRequestInvalid
from hscaffold.module.spec.page.kind.kind import SpecKindCatalog
from hscaffold.module.spec.page.template.template import SpecPageTemplate
from hscaffold.module.spec.screen.screen import SpecScreenTemplate


class TestSpecScreenTemplate:
    HEADER: ClassVar[str] = (
        "| State | What it shows | Personas | Entities | Entity states | Devices | Images | Source |"
    )
    SCREEN: ClassVar[List[str]] = [
        "## Purpose",
        "## Personas",
        "## Entry points",
        "## Wireframe",
        "## Fields and columns",
        "## Actions",
        "## States",
        "## Responsive behaviour",
        "## Accessibility",
        "## Components",
        "## Shown in",
        "## Open questions",
    ]
    LIST: ClassVar[List[str]] = [
        "## Purpose",
        "## Personas",
        "## Entry points",
        "## Wireframe",
        "## Columns",
        "## Filters",
        "## Sorting",
        "## Bulk actions",
        "## Actions",
        "## States",
        "## Responsive behaviour",
        "## Accessibility",
        "## Components",
        "## Shown in",
        "## Open questions",
    ]
    SHIPPED: ClassVar[List[Tuple[str, str, str, List[str]]]] = [
        ("gui-screen", "pages/gui-screen.md", "_templates/gui-screen.md", SCREEN),
        ("gui-list", "pages/gui-list.md", "_templates/gui-list.md", LIST),
    ]

    ############################
    # Internal Helpers Methods #
    ############################

    def _config(self, interfaces: Optional[List[Dict[str, JsonValue]]] = None, gui: bool = True) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        if gui:
            data["gui"] = {"interfaces": list(interfaces or [])}
        return HarnessConfig.model_validate(data)

    def _web(self) -> HarnessConfig:
        return self._config([{"name": "backoffice", "kind": "web", "devices": ["desktop", "mobile"]}])

    def _kind(self, code: str) -> SpecKind:
        return SpecKindCatalog().find(code)

    ############################
    # Publicly Exposed Methods #
    ############################

    def test_the_two_entries_come_in_order_with_their_fields(self) -> None:
        entries = SpecScreenTemplate().entries()

        actual = [(e.id, e.file, e.target, e.kind.value, list(e.required_sections), e.version) for e in entries]
        expected = [(i, f, t, "page", ["## States"], "1") for i, f, t, _ in self.SHIPPED]
        assert actual == expected

    def test_the_constants_are_pinned(self) -> None:
        assert SpecScreenTemplate.SECTION == "spec-screen-templates"
        assert SpecScreenTemplate.KIND_CODE == "s"
        assert SpecScreenTemplate.SCREEN_ID == "gui-screen"
        assert SpecScreenTemplate.LIST_ID == "gui-list"

    def test_every_shipped_file_exists(self) -> None:
        template_set = SpecScreenTemplate()

        for entry in template_set.entries():
            assert (template_set.folder / entry.file).is_file()

    def test_every_shipped_template_renders(self) -> None:
        template_set = SpecScreenTemplate()
        renderer = TemplateRenderer(template_set.templates())

        for entry in template_set.entries():
            rendered = renderer.render(entry.id, self._web())
            assert rendered.text.strip()
            assert rendered.template_id == entry.id

    @pytest.mark.parametrize(("template_id", "expected"), [("gui-screen", SCREEN), ("gui-list", LIST)])
    def test_the_sections_of_a_template_are_those_of_the_interface_in_order(
        self, template_id: str, expected: List[str]
    ) -> None:
        template_set = SpecScreenTemplate()
        text = TemplateRenderer(template_set.templates()).render(template_id, self._web()).text
        found = template_set.sections(template_set.icons.fill(text))

        assert [DocumentHeading().words(line) for line in found] == expected

    @pytest.mark.parametrize("template_id", ["gui-screen", "gui-list"])
    def test_the_states_table_has_its_header(self, template_id: str) -> None:
        template_set = SpecScreenTemplate()
        text = template_set.icons.fill(TemplateRenderer(template_set.templates()).render(template_id, self._web()).text)

        after = text.split("States", 1)[1].split("\n## ", 1)[0]
        assert self.HEADER in after.splitlines()

    def test_no_target_and_no_id_is_shared_with_the_page_templates(self) -> None:
        screen = SpecScreenTemplate().entries()
        pages = SpecPageTemplate().entries()

        assert {e.id for e in screen}.isdisjoint({e.id for e in pages})
        assert {e.target for e in screen}.isdisjoint({e.target for e in pages})

    def test_it_is_a_page_template_set(self) -> None:
        assert isinstance(SpecScreenTemplate(), SpecPageTemplate)

    @pytest.mark.parametrize(
        ("interfaces", "gui", "declared"),
        [
            (None, False, False),
            ([], True, False),
            ([{"name": "backoffice", "kind": "web", "devices": ["desktop"]}], True, True),
        ],
    )
    def test_an_interface_is_declared_only_when_the_config_lists_one(
        self, interfaces: Optional[List[Dict[str, JsonValue]]], gui: bool, declared: bool
    ) -> None:
        template_set = SpecScreenTemplate()
        config = self._config(interfaces, gui)

        assert template_set.is_declared(config) is declared
        entries = template_set.declared_entries(config)
        assert [e.id for e in entries] == (["gui-screen", "gui-list"] if declared else [])

    def test_the_report_says_the_capability_is_off_without_a_gui_key(self) -> None:
        report = SpecScreenTemplate().report(self._config(gui=False))

        assert report == "Graphical interfaces: off, none is declared in harness.yaml."

    def test_the_report_says_the_capability_is_off_for_an_empty_list(self) -> None:
        report = SpecScreenTemplate().report(self._config([]))

        assert report == "Graphical interfaces: off, none is declared in harness.yaml."

    def test_the_report_lists_the_interfaces_and_the_command_to_make_a_screen(self) -> None:
        config = self._config(
            [
                {"name": "backoffice", "kind": "web", "devices": ["desktop", "mobile"]},
                {"name": "app", "kind": "mobile", "devices": ["mobile"]},
            ]
        )

        report = SpecScreenTemplate().report(config)

        assert report == (
            "Graphical interfaces: backoffice (web), app (mobile). "
            "Make a screen page with hscaffold spec new s, and add --variant list for a list view."
        )

    def test_kinds_are_two_copies_of_the_kind_with_the_two_templates(self) -> None:
        kind = self._kind("s")

        kinds = SpecScreenTemplate().kinds(kind)

        assert [k.template for k in kinds] == ["gui-screen", "gui-list"]
        assert all(k.code == kind.code and k.prefix == kind.prefix for k in kinds)

    @pytest.mark.parametrize("code", ["uc", "br"])
    def test_a_kind_other_than_the_screen_is_returned_unchanged_without_a_variant(self, code: str) -> None:
        kind = self._kind(code)

        result = SpecScreenTemplate().kind_for(kind, None, self._web())

        assert result == kind

    @pytest.mark.parametrize("config_gui", [True, False])
    def test_a_kind_other_than_the_screen_is_refused_with_a_variant(self, config_gui: bool) -> None:
        config = self._web() if config_gui else self._config(gui=False)

        with pytest.raises(SESpecPageRequestInvalid):
            SpecScreenTemplate().kind_for(self._kind("uc"), SpecPageVariant.LIST, config)

    @pytest.mark.parametrize("variant", [None, SpecPageVariant.LIST])
    def test_the_screen_kind_without_an_interface_is_refused(self, variant: Optional[SpecPageVariant]) -> None:
        for config in (self._config(gui=False), self._config([])):
            with pytest.raises(SESpecInterfaceMissing) as raised:
                SpecScreenTemplate().kind_for(self._kind("s"), variant, config)

            assert raised.value.cause.startswith("No graphical interface declared")
            assert "gui.interfaces" in raised.value.action
            assert "harness.yaml" in raised.value.action

    def test_the_missing_interface_exits_with_the_usage_code(self) -> None:
        assert SESpecInterfaceMissing.EXIT_CODE == ExitCode.USAGE

    @pytest.mark.parametrize(
        ("variant", "template"),
        [(None, "gui-screen"), (SpecPageVariant.LIST, "gui-list")],
    )
    def test_the_screen_kind_takes_the_template_of_its_variant(
        self, variant: Optional[SpecPageVariant], template: str
    ) -> None:
        kind = self._kind("s")

        result = SpecScreenTemplate().kind_for(kind, variant, self._web())

        assert result.template == template
        assert result.code == kind.code
