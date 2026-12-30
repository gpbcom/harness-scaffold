from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import ClassVar, Dict, List

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.agent.exception import (
    SEAgentPackBodyMissing,
    SEAgentPackFileInvalid,
    SEAgentPackFileUnreadable,
    SEAgentPackSectionInvalid,
)
from hscaffold.core.agent.pack.pack import AgentPackFile
from hscaffold.core.config.app.exception import SEAppConfigSectionMissing
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.core.agent.definition.definition import AgentDefinition
from hscaffold.model.core.agent.pack.pack import AgentPack
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool


class TestAgentPackFile:
    DESCRIPTION: ClassVar[str] = "Plans a ticket. Use when a ticket needs a plan."
    HANDOFF: ClassVar[str] = "The plan and its assumptions."
    LOGGER_NAME: ClassVar[str] = "hscaffold.core.agent.pack.pack"
    SHIPPED: ClassVar[List[AgentKind]] = [
        AgentKind.PLANNER,
        AgentKind.REVIEWER,
        AgentKind.EXPLAINER,
        AgentKind.IMPLEMENTER,
        AgentKind.TEST_WRITER,
        AgentKind.FRONTEND_IMPLEMENTER,
        AgentKind.DOC_WRITER,
    ]

    def _entry(self, **changes: JsonValue) -> Dict[str, JsonValue]:
        entry: Dict[str, JsonValue] = {
            "description": self.DESCRIPTION,
            "tier": "strong",
            "tools": ["read", "search"],
            "handoff": self.HANDOFF,
        }
        entry.update(changes)
        return entry

    def _app(self, tmp_path: Path, document: JsonValue) -> AppConfigFile:
        path = tmp_path / "app.yaml"
        path.write_text(yaml.safe_dump(document, sort_keys=False), encoding="utf-8")
        return AppConfigFile(path)

    def _pack_app(self, tmp_path: Path, kinds: JsonValue) -> AppConfigFile:
        return self._app(tmp_path, {"agent-pack": {"name": "default", "kinds": kinds}})

    def _body(self, tmp_path: Path, kind: str, text: str) -> Path:
        path = tmp_path / "templates" / "agent" / f"{kind}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def _text(self, instructions: str = "Do the work.", **changes: JsonValue) -> str:
        front = yaml.safe_dump(self._entry(**changes), sort_keys=False)
        return f"---\n{front}---\n{instructions}\n"

    def _agent_file(self, folder: Path, kind: str, text: str) -> Path:
        path = folder / "agent" / f"{kind}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_the_places_of_the_pack_are_named(self) -> None:
        assert AgentPackFile.SECTION == "agent-pack"
        assert AgentPackFile.BODY_OWNER == ("agent",)
        assert AgentPackFile.PACK_FOLDER == "agent"
        assert AgentPackFile.BODY_SUFFIX == ".md"

    def test_the_body_of_a_kind_is_in_the_agent_templates_beside_the_file(self, tmp_path: Path) -> None:
        reader = AgentPackFile(self._pack_app(tmp_path, {}))

        assert reader.body_path(AgentKind.TEST_WRITER) == tmp_path / "templates" / "agent" / "test-writer.md"

    def test_the_shipped_pack_is_the_default_one_with_its_kinds(self) -> None:
        pack = AgentPackFile().read()

        assert isinstance(pack, AgentPack)
        assert pack.name == AgentPack.DEFAULT_NAME
        assert sorted(pack.kinds) == sorted(self.SHIPPED)

    def test_every_shipped_kind_holds_the_text_of_its_body_file(self) -> None:
        reader = AgentPackFile()

        for agent in reader.read().agents:
            body = reader.body_path(agent.kind).read_text(encoding="utf-8")
            assert agent.instructions == body.strip()

    def test_a_section_and_its_bodies_read_into_a_pack(self, tmp_path: Path) -> None:
        app = self._pack_app(tmp_path, {"planner": self._entry()})
        self._body(tmp_path, "planner", "Plan the ticket.\n")

        pack = AgentPackFile(app).read()

        assert pack == AgentPack(
            name="default",
            agents=[
                AgentDefinition(
                    kind=AgentKind.PLANNER,
                    description=self.DESCRIPTION,
                    tier=AgentTier.STRONG,
                    tools=[AgentTool.READ, AgentTool.SEARCH],
                    handoff=self.HANDOFF,
                    instructions="Plan the ticket.",
                )
            ],
        )

    def test_the_default_pack_is_read_once(self, tmp_path: Path) -> None:
        app = self._pack_app(tmp_path, {"planner": self._entry()})
        body = self._body(tmp_path, "planner", "Plan the ticket.\n")
        reader = AgentPackFile(app)
        first = reader.read()

        body.unlink()

        assert reader.read() == first

    def test_a_file_without_the_section_is_refused_with_its_cause(self, tmp_path: Path) -> None:
        app = self._app(tmp_path, {"comment-styles": {}})

        with pytest.raises(SEAgentPackSectionInvalid) as caught:
            AgentPackFile(app).read()

        assert isinstance(caught.value.__cause__, SEAppConfigSectionMissing)

    @pytest.mark.parametrize("section", ["nothing", 3, ["planner"], None], ids=["text", "number", "list", "empty"])
    def test_a_section_that_is_not_a_mapping_is_refused(self, tmp_path: Path, section: JsonValue) -> None:
        app = self._app(tmp_path, {"agent-pack": section})

        with pytest.raises(SEAgentPackSectionInvalid):
            AgentPackFile(app).read()

    @pytest.mark.parametrize(
        ("kind", "changes"),
        [
            ("planner", {"tier": "huge"}),
            ("planner", {"description": "Plans a ticket."}),
            ("planner", {"tools": ["read", "edit"]}),
            ("planner", {"model": "any"}),
            ("robot", {}),
        ],
        ids=["unknown-tier", "no-use-when", "writing-planner", "unknown-key", "unknown-kind"],
    )
    def test_an_invalid_definition_is_refused_with_its_cause(
        self, tmp_path: Path, kind: str, changes: Dict[str, JsonValue]
    ) -> None:
        app = self._pack_app(tmp_path, {kind: self._entry(**changes)})
        self._body(tmp_path, kind, "Do the work.\n")

        with pytest.raises(SEAgentPackSectionInvalid) as caught:
            AgentPackFile(app).read()

        assert caught.value.__cause__ is not None

    def test_a_kind_without_a_body_file_is_refused(self, tmp_path: Path) -> None:
        app = self._pack_app(tmp_path, {"planner": self._entry(), "reviewer": self._entry()})
        self._body(tmp_path, "planner", "Plan the ticket.\n")

        with pytest.raises(SEAgentPackBodyMissing):
            AgentPackFile(app).read()

    def test_a_refusal_is_logged_at_error(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        app = self._pack_app(tmp_path, {"planner": self._entry()})

        with pytest.raises(SEAgentPackBodyMissing):
            AgentPackFile(app).read()

        assert (self.LOGGER_NAME, logging.ERROR) in [(record.name, record.levelno) for record in caplog.records]

    def test_a_markdown_text_parses_into_the_definition_of_its_kind(self) -> None:
        agent = AgentPackFile().parse("reviewer", self._text("Review the change.\n\n## Findings"))

        assert agent == AgentDefinition(
            kind=AgentKind.REVIEWER,
            description=self.DESCRIPTION,
            tier=AgentTier.STRONG,
            tools=[AgentTool.READ, AgentTool.SEARCH],
            handoff=self.HANDOFF,
            instructions="Review the change.\n\n## Findings",
        )

    @pytest.mark.parametrize(
        "text",
        [
            "Do the work.\n",
            "---\ndescription: Plans. Use when planning.\n",
            "---\n[unclosed\n---\nDo the work.\n",
            "---\njust text\n---\nDo the work.\n",
            "---\ndescription: Plans a ticket. Use when planning.\n---\nDo the work.\n",
        ],
        ids=["no-front-matter", "unclosed-front-matter", "not-yaml", "not-a-mapping", "missing-keys"],
    )
    def test_a_text_without_a_complete_front_matter_is_refused(self, text: str) -> None:
        with pytest.raises(SEAgentPackFileInvalid):
            AgentPackFile().parse("planner", text)

    @pytest.mark.parametrize(
        ("kind", "instructions", "changes"),
        [
            ("robot", "Do the work.", {}),
            ("planner", "", {}),
            ("planner", "Do the work.", {"tools": ["shell"]}),
            ("planner", "Do the work.", {"model": "any"}),
        ],
        ids=["unknown-kind", "no-instructions", "writing-planner", "unknown-key"],
    )
    def test_an_invalid_definition_text_is_refused(
        self, kind: str, instructions: str, changes: Dict[str, JsonValue]
    ) -> None:
        with pytest.raises(SEAgentPackFileInvalid):
            AgentPackFile().parse(kind, self._text(instructions, **changes))

    def test_a_folder_reads_into_a_pack_of_its_name_in_the_order_of_the_kinds(self, tmp_path: Path) -> None:
        folder = tmp_path / "acme-pack"
        self._agent_file(folder, "doc-writer", self._text("Write the documents."))
        self._agent_file(folder, "planner", self._text("Plan the ticket."))

        pack = AgentPackFile().read_folder(folder)

        assert pack.name == "acme-pack"
        assert pack.kinds == [AgentKind.PLANNER, AgentKind.DOC_WRITER]
        assert [agent.instructions for agent in pack.agents] == ["Plan the ticket.", "Write the documents."]

    def test_a_folder_that_does_not_exist_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEAgentPackFileUnreadable):
            AgentPackFile().read_folder(tmp_path / "absent")

    def test_a_file_that_is_not_utf_8_is_refused_as_unreadable(self, tmp_path: Path) -> None:
        folder = tmp_path / "acme"
        self._agent_file(folder, "planner", "").write_bytes(b"\xff\xfe\x00")

        with pytest.raises(SEAgentPackFileUnreadable):
            AgentPackFile().read_folder(folder)

    def test_a_folder_with_an_invalid_file_is_refused(self, tmp_path: Path) -> None:
        folder = tmp_path / "acme"
        self._agent_file(folder, "planner", "No front matter.\n")

        with pytest.raises(SEAgentPackFileInvalid):
            AgentPackFile().read_folder(folder)
