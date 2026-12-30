from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest
from pydantic import JsonValue

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.managed.exception import SETemplateNotFound
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.managed.override.exception import SEOverrideInvalid
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.engine.managed.render.render import AdapterFileRender
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.extension.registry.enums import RegistryKind

ADAPTER_IDS = ["claude-code", "codex"]
TEMPLATE_TEXT = (
    "---\nname: board\ndescription: Shows the board. Use when asked for it.\nside-effects: false\n---\n\n"
    "The board of {{ project.name }}.\n"
)
ADDED_TEXT = "Read the ticket twice before you answer.\n"


class TestAdapterFileRender:
    def _adapter(self, adapter_id: str) -> AiToolAdapter:
        return Registry().get(RegistryKind.AI_TOOL, adapter_id)()

    def _config(self, adapter_id: str) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": adapter_id, "scope": "project"}],
        }
        return HarnessConfigFile().validate(data)

    def _spec(self, kind: FileKind, template: str) -> FileSpec:
        return FileSpec(kind=kind, path="demo/file.md", template=template, template_version="1")

    def _templates(self, folder: Path, template_id: str) -> List[Template]:
        path = folder / "template.md"
        path.write_text(TEMPLATE_TEXT, encoding="utf-8")
        return [Template(id=template_id, version="1", path=path)]

    def _project(self, folder: Path) -> Path:
        root = folder / "project"
        root.mkdir()
        return root

    def _override(self, root: Path, target: str, data: bytes) -> None:
        path = root / OverrideFolder.DEFAULT_FOLDER / target
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def _extend(self, root: Path, target: str) -> None:
        header = OverrideFolder(root).header(target)
        self._override(root, target, f"{header}\n{ADDED_TEXT}".encode())

    def _merged(self, root: Path, target: str, generated: str) -> str:
        folder = OverrideFolder(root)
        override = folder.read(target)
        assert override is not None
        return folder.merge_override(generated, override)

    def test_the_agent_pack_is_read_once(self, tmp_path: Path) -> None:
        render = AdapterFileRender(self._project(tmp_path))

        pack = render.pack()

        assert pack.agent(AgentKind.PLANNER) is not None
        assert render.pack() is pack

    @pytest.mark.parametrize("adapter_id", ADAPTER_IDS)
    @pytest.mark.parametrize("kind", [AgentKind.PLANNER, AgentKind.IMPLEMENTER])
    def test_an_agent_spec_is_rendered_by_the_adapter_from_the_neutral_pack(
        self, tmp_path: Path, adapter_id: str, kind: AgentKind
    ) -> None:
        adapter = self._adapter(adapter_id)
        render = AdapterFileRender(self._project(tmp_path))
        spec = self._spec(FileKind.AGENT, f"agent/{kind.value}")

        text = render.render(adapter, spec, [], self._config(adapter_id))

        definition = render.pack().agent(kind)
        assert definition is not None
        assert text == adapter.finish_file(spec, adapter.render_agent(definition))

    @pytest.mark.parametrize("adapter_id", ADAPTER_IDS)
    def test_a_neutral_planner_override_reaches_the_text_of_the_agent(self, tmp_path: Path, adapter_id: str) -> None:
        adapter = self._adapter(adapter_id)
        root = self._project(tmp_path)
        self._extend(root, "agent/planner.md")
        render = AdapterFileRender(root)
        spec = self._spec(FileKind.AGENT, "agent/planner")

        text = render.render(adapter, spec, [], self._config(adapter_id))

        definition = render.pack().agent(AgentKind.PLANNER)
        assert definition is not None
        instructions = self._merged(root, "agent/planner.md", definition.instructions)
        overridden = definition.model_copy(update={"instructions": instructions})
        assert ADDED_TEXT.strip() in text
        assert text == adapter.finish_file(spec, adapter.render_agent(overridden))

    @pytest.mark.parametrize("adapter_id", ADAPTER_IDS)
    def test_a_skill_spec_goes_through_the_template_then_the_neutral_override_then_the_adapter(
        self, tmp_path: Path, adapter_id: str
    ) -> None:
        adapter = self._adapter(adapter_id)
        root = self._project(tmp_path)
        self._extend(root, "skill/board/SKILL.md")
        templates = self._templates(tmp_path, "skill/board")
        spec = self._spec(FileKind.SKILL, "skill/board")
        config = self._config(adapter_id)

        text = AdapterFileRender(root).render(adapter, spec, templates, config)

        rendered = TemplateRenderer(templates).render("skill/board", config).text
        merged = self._merged(root, "skill/board/SKILL.md", rendered)
        assert text == adapter.finish_file(spec, merged)
        assert "The board of demo." in text
        assert ADDED_TEXT.strip() in text
        assert "side-effects:" not in text

    @pytest.mark.parametrize("adapter_id", ADAPTER_IDS)
    def test_the_adapter_shapes_the_skill_that_an_override_replaced(self, tmp_path: Path, adapter_id: str) -> None:
        adapter = self._adapter(adapter_id)
        root = self._project(tmp_path)
        replacement = TEMPLATE_TEXT.replace("The board of {{ project.name }}.", "The board of the team.")
        self._override(root, "skill/board/SKILL.md", replacement.encode())
        templates = self._templates(tmp_path, "skill/board")
        spec = self._spec(FileKind.SKILL, "skill/board")

        text = AdapterFileRender(root).render(adapter, spec, templates, self._config(adapter_id))

        assert text == adapter.finish_file(spec, replacement)
        assert "The board of the team." in text
        assert "side-effects:" not in text

    @pytest.mark.parametrize("adapter_id", ADAPTER_IDS)
    @pytest.mark.parametrize(
        ("kind", "template_id"),
        [
            (FileKind.COMMAND, "demo/board"),
            (FileKind.INSTRUCTIONS, "demo/instructions"),
            (FileKind.AGENT, "demo-agent-planner"),
        ],
    )
    def test_any_other_spec_is_the_text_of_its_template_shaped_by_the_adapter(
        self, tmp_path: Path, adapter_id: str, kind: FileKind, template_id: str
    ) -> None:
        adapter = self._adapter(adapter_id)
        root = self._project(tmp_path)
        self._extend(root, "skill/board/SKILL.md")
        self._extend(root, "agent/planner.md")
        templates = self._templates(tmp_path, template_id)
        spec = self._spec(kind, template_id)
        config = self._config(adapter_id)

        text = AdapterFileRender(root).render(adapter, spec, templates, config)

        rendered = TemplateRenderer(templates).render(template_id, config).text
        assert text == adapter.finish_file(spec, rendered)
        assert "The board of demo." in text
        assert ADDED_TEXT.strip() not in text

    def test_a_template_that_is_not_given_is_refused(self, tmp_path: Path) -> None:
        adapter = self._adapter("claude-code")
        render = AdapterFileRender(self._project(tmp_path))
        spec = self._spec(FileKind.INSTRUCTIONS, "demo/absent")

        with pytest.raises(SETemplateNotFound):
            render.render(adapter, spec, [], self._config("claude-code"))

    def test_an_override_of_an_agent_that_is_not_utf_8_is_refused(self, tmp_path: Path) -> None:
        adapter = self._adapter("claude-code")
        root = self._project(tmp_path)
        self._override(root, "agent/planner.md", b"\xff\xfe\xfa")
        spec = self._spec(FileKind.AGENT, "agent/planner")

        with pytest.raises(SEOverrideInvalid):
            AdapterFileRender(root).render(adapter, spec, [], self._config("claude-code"))
