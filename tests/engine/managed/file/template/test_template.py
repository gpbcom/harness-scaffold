from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.engine.managed.exception import SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.engine.managed.rendered.file.file import RenderedFile

Build = Callable[..., Template]


class TestTemplateRenderer:
    def test_placeholders_are_filled_and_bytes_are_utf8_lf_without_bom(
        self, tmp_path: Path, config: HarnessConfig, a_template: Build
    ) -> None:
        source = "﻿# {{ project.name }}\r\nhost: {{git.host}}\rend\r\n".encode()
        template = a_template(source, "greeting", "1.0.0")
        target = tmp_path / "out" / "result.md"
        TemplateRenderer([template]).write("greeting", config, target)
        assert target.read_bytes() == b"# acme-api\nhost: github\nend\n"

    def test_render_text_has_no_bom_and_only_line_feeds(self, config: HarnessConfig, a_template: Build) -> None:
        template = a_template("﻿a\r\nb\r{{ project.name }}".encode())
        assert TemplateRenderer([template]).render("greeting", config).text == "a\nb\nacme-api"

    def test_a_missing_key_raises_with_the_variable_and_the_template(
        self, config: HarnessConfig, a_template: Build
    ) -> None:
        template = a_template(b"x {{ project.missing-key }}")
        with pytest.raises(SETemplateVariableMissing) as raised:
            TemplateRenderer([template]).render("greeting", config)
        assert "project.missing-key" in raised.value.cause
        assert "greeting" in raised.value.cause

    def test_a_failed_write_leaves_the_target_and_its_parent_absent(
        self, tmp_path: Path, config: HarnessConfig, a_template: Build
    ) -> None:
        template = a_template(b"x {{ project.missing-key }}")
        target = tmp_path / "new-folder" / "result.md"
        with pytest.raises(SETemplateVariableMissing):
            TemplateRenderer([template]).write("greeting", config, target)
        assert not target.exists()
        assert not target.parent.exists()

    def test_an_optional_key_that_is_none_is_missing(
        self, config_data: Dict[str, JsonValue], a_template: Build
    ) -> None:
        config_data["project"] = {"name": "acme-api"}
        config = HarnessConfigFile().validate(config_data)
        template = a_template(b"{{ project.description }}")
        with pytest.raises(SETemplateVariableMissing) as raised:
            TemplateRenderer([template]).render("greeting", config)
        assert "project.description" in raised.value.cause

    def test_an_index_out_of_range_is_missing(self, config: HarnessConfig, a_template: Build) -> None:
        template = a_template(b"{{ languages.5 }}")
        with pytest.raises(SETemplateVariableMissing):
            TemplateRenderer([template]).render("greeting", config)

    def test_the_rendered_file_carries_the_template_id_and_version(
        self, config: HarnessConfig, a_template: Build
    ) -> None:
        template = a_template(b"{{ project.name }}", "readme", "2.3.1")
        rendered = TemplateRenderer([template]).render("readme", config)
        assert isinstance(rendered, RenderedFile)
        assert (rendered.template_id, rendered.template_version) == ("readme", "2.3.1")

    def test_two_renders_are_equal_and_two_writes_give_identical_bytes(
        self, tmp_path: Path, config: HarnessConfig, a_template: Build
    ) -> None:
        renderer = TemplateRenderer([a_template(b"{{ project.name }}\r\n{{ git.host }}\r\n")])
        assert renderer.render("greeting", config) == renderer.render("greeting", config)
        first, second = tmp_path / "a" / "one.md", tmp_path / "b" / "two.md"
        renderer.write("greeting", config, first)
        renderer.write("greeting", config, second)
        assert first.read_bytes() == second.read_bytes()

    def test_a_template_with_invalid_utf8_is_unreadable(self, config: HarnessConfig, a_template: Build) -> None:
        template = a_template(b"ok \xff\xfe broken")
        with pytest.raises(SETextFileUnreadable) as raised:
            TemplateRenderer([template]).render("greeting", config)
        assert str(template.path) in raised.value.cause

    def test_an_unknown_template_id_raises_and_write_creates_nothing(
        self, tmp_path: Path, config: HarnessConfig, a_template: Build
    ) -> None:
        renderer = TemplateRenderer([a_template(b"x")])
        with pytest.raises(SETemplateNotFound) as raised:
            renderer.render("nothing", config)
        assert "nothing" in raised.value.cause
        target = tmp_path / "new-folder" / "result.md"
        with pytest.raises(SETemplateNotFound):
            renderer.write("nothing", config, target)
        assert not target.parent.exists()

    def test_with_no_templates_every_id_is_unknown(self, config: HarnessConfig, no_templates: List[Template]) -> None:
        with pytest.raises(SETemplateNotFound):
            TemplateRenderer(no_templates).render("greeting", config)

    @pytest.mark.parametrize("variable", ["git", "languages", "modules"])
    def test_a_mapping_or_a_list_is_invalid(self, variable: str, config: HarnessConfig, a_template: Build) -> None:
        template = a_template(("{{ " + variable + " }}").encode("utf-8"))
        with pytest.raises(SETemplateVariableInvalid) as raised:
            TemplateRenderer([template]).render("greeting", config)
        assert variable in raised.value.cause
        assert "greeting" in raised.value.cause

    def test_a_list_index_renders_the_first_language(self, config: HarnessConfig, a_template: Build) -> None:
        template = a_template(b"{{ languages.0 }} and {{ languages.1 }}")
        assert TemplateRenderer([template]).render("greeting", config).text == "python and typescript"

    def test_a_boolean_renders_as_true_or_false(self, config: HarnessConfig, a_template: Build) -> None:
        template = a_template(b"{{ modules.tickets }} {{ modules.qa }}")
        assert TemplateRenderer([template]).render("greeting", config).text == "true false"

    def test_text_that_is_no_placeholder_is_kept_unchanged(self, config: HarnessConfig, a_template: Build) -> None:
        text = "{ project.name } {{ Project.Name }} {{}} ${x} café {{ project.name"
        template = a_template(text.encode("utf-8"))
        assert TemplateRenderer([template]).render("greeting", config).text == text
