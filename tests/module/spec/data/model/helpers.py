from __future__ import annotations

# Standard library imports
import asyncio
from datetime import date
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.enums import RecordStatus
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart, TopicState
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic
from hscaffold.model.module.spec.data.model.draft.draft import DataModelDraft
from hscaffold.model.module.spec.data.model.entity.entity import DataEntity
from hscaffold.module.setup.interview.record.record import InterviewRecordFile
from hscaffold.module.spec.data.model.agent.agent import DataModelAgent
from hscaffold.module.spec.data.model.gate.gate import StorageGate
from hscaffold.module.spec.data.model.model import DataModelFlow
from hscaffold.module.spec.folder.folder import SpecFolder
from tests.module.lifecycle.tty import TtyProbe


class DataModelProject:
    """A project in ``tmp_path`` with an interview record and a specifications folder made by ``spec init``.

    The record names the personas Ada and Bob (FT-06) and the entities Invoice and Customer (FT-11). The owner folder
    of the entity pages, ``F11``, exists with its README.

    Attributes:
        TODAY (date): The date the flow writes.
        PERSON (str): The person who answers.
        OWNER (str): The owner of the entity pages.
        DATA_FOLDER (str): The folder of the entity pages, relative to the project.
        root (Path): The project root.
        home (Path): The home folder.
        probe (TtyProbe): The streams of the console, with the keys the person types.
        console (TerminalConsole): The console, plain and 120 columns wide.
    """

    TODAY = date(2026, 12, 22)
    PERSON = "Ada"
    OWNER = "F11"
    FEATURE = "docs/specs/02-functional/f11-requirements-interview"
    DATA_FOLDER = f"{FEATURE}/data"
    CONFIG_TEXT = (
        "project:\n"
        "  name: demo\n"
        "languages:\n"
        "- python\n"
        "git:\n"
        "  host: github\n"
        "project-management:\n"
        "  tool: none\n"
        "ai-tools:\n"
        "- id: claude-code\n"
        "  scope: project\n"
        "modules:\n"
        "  specs: true\n"
    )

    def __init__(
        self,
        tmp_path: Path,
        keys: str = "",
        personas: bool = True,
        entities: bool = True,
        confirmed: bool = True,
        interactive: bool = True,
    ) -> None:
        self.root = tmp_path / "project"
        self.home = tmp_path / "home"
        self.root.mkdir()
        self.home.mkdir()
        (self.root / "harness.yaml").write_text(self.CONFIG_TEXT, encoding="utf-8")
        self.probe = TtyProbe(keys, interactive)
        self.console = TerminalConsole(self.probe)
        SpecFolder(self.roots(), "1.0.0", assume_yes=True, console=TerminalConsole(TtyProbe(interactive=False))).init()
        self._write_owner_folder()
        record = self.sample(personas, entities)
        if confirmed:
            record = StorageGate().confirm(record, self.PERSON, self.TODAY)
        InterviewRecordFile().write(self.root / InterviewRecordFile.RECORD_PATH, record)

    ############################
    # Internal Helpers Methods #
    ############################

    def _write_owner_folder(self) -> None:
        feature = self.root / self.FEATURE
        (feature / "data").mkdir(parents=True)
        (feature / "README.md").write_text("# 📚 F11 Requirements interview\n", encoding="utf-8")
        contents = "| | ID | Page | Status |\n| --- | --- | --- | --- |\n"
        (feature / "data" / "README.md").write_text(f"# 🗄️ Data\n\n## Contents\n\n{contents}", encoding="utf-8")

    def _topic(self, topic_id: str, title: str, part: InterviewPart, answered: Optional[str]) -> InterviewTopic:
        if answered is None:
            return InterviewTopic(id=topic_id, title=title, part=part)
        answer = InterviewAnswer(
            id=f"{topic_id}.1",
            question=f"What are the {title.lower()}?",
            answer=answered,
            state=AnswerState.ANSWERED,
            given_by=self.PERSON,
            on=self.TODAY,
        )
        return InterviewTopic(id=topic_id, title=title, part=part, state=TopicState.ANSWERED, answers=[answer])

    ############################
    # Publicly Exposed Methods #
    ############################

    def sample(self, personas: bool = True, entities: bool = True) -> InterviewRecord:
        """Build a record whose personas and entities are answered or pending, and storage pending.

        Args:
            personas (bool): Whether FT-06 is answered.
            entities (bool): Whether FT-11 is answered.

        Returns:
            InterviewRecord: The record, with no confirmation of the gate.
        """
        topics = [
            self._topic(
                "FT-06",
                "Personas",
                InterviewPart.FUNCTIONAL,
                "Ada the accountant. Bob the buyer." if personas else None,
            ),
            self._topic("FT-11", "Entities", InterviewPart.FUNCTIONAL, "Invoice and Customer." if entities else None),
            self._topic("TT-34", "Storage", InterviewPart.TECHNICAL, None),
            self._topic("TT-35", "Data model", InterviewPart.TECHNICAL, None),
        ]
        return InterviewRecord(
            project_name="demo",
            status=RecordStatus.DRAFT,
            catalogue_version="1",
            started=self.TODAY,
            ai_tool="claude-code",
            topics=topics,
        )

    def invoice(self, extra_field: Optional[str] = None) -> DataEntity:
        """Build the entity Invoice, known to the record.

        Args:
            extra_field (Optional[str]): The name of one more field, ``None`` for none.

        Returns:
            DataEntity: The entity.
        """
        fields = [{"name": "number", "type": "string"}, {"name": "total", "type": "decimal", "required": False}]
        if extra_field is not None:
            fields.append({"name": extra_field, "type": "date"})
        return DataEntity.model_validate(
            {
                "name": "Invoice",
                "fields": fields,
                "relations": [{"target": "Customer", "description": "is billed to"}],
                "states": ["draft", "paid"],
                "invariants": ["The total is never negative."],
            }
        )

    def customer(self) -> DataEntity:
        """Build the entity Customer, known to the record.

        Returns:
            DataEntity: The entity.
        """
        return DataEntity.model_validate(
            {
                "name": "Customer",
                "fields": [{"name": "email", "type": "string"}],
                "states": ["active", "closed"],
                "invariants": ["The email is unique."],
            }
        )

    def refund(self) -> DataEntity:
        """Build the entity Refund, which the record does not name.

        Returns:
            DataEntity: The entity, a proposal to add.
        """
        return DataEntity.model_validate(
            {"name": "Refund", "fields": [{"name": "amount", "type": "decimal"}], "states": ["issued"]}
        )

    def draft(self, *entities: DataEntity) -> DataModelDraft:
        """Build a draft.

        Args:
            *entities (DataEntity): Its entities, Invoice and Customer when none is given.

        Returns:
            DataModelDraft: The draft.
        """
        return DataModelDraft(entities=list(entities) if entities else [self.invoice(), self.customer()])

    def roots(self) -> ScopeRoots:
        """Give the roots of the project.

        Returns:
            ScopeRoots: The roots.
        """
        return ScopeRoots(project=self.root, home=self.home)

    def flow(
        self, agent: DataModelAgent, folder: Optional[str] = None, given: Optional[DataModelDraft] = None
    ) -> DataModelFlow:
        """Build the flow over the project.

        Args:
            agent (DataModelAgent): The agent.
            folder (Optional[str]): The specifications folder, the default when ``None``.
            given (Optional[DataModelDraft]): The person's own model, ``None`` for none.

        Returns:
            DataModelFlow: The flow.
        """
        return DataModelFlow(
            self.roots(),
            agent,
            self.OWNER,
            self.PERSON,
            folder=folder,
            today=self.TODAY,
            console=self.console,
            given=given,
        )

    def run(self, agent: DataModelAgent, given: Optional[DataModelDraft] = None) -> ExitCode:
        """Run the flow to its end.

        Args:
            agent (DataModelAgent): The agent.
            given (Optional[DataModelDraft]): The person's own model, ``None`` for none.

        Returns:
            ExitCode: The result of the flow.
        """
        flow = self.flow(agent, given=given)
        asyncio.run(flow.execute())
        assert flow.exit_code is not None
        return flow.exit_code

    def record(self) -> InterviewRecord:
        """Read the interview record from the disk.

        Returns:
            InterviewRecord: The record.
        """
        return InterviewRecordFile().read(self.root / InterviewRecordFile.RECORD_PATH)

    def output(self) -> str:
        """Give what the console wrote.

        Returns:
            str: The output.
        """
        return self.probe.output.getvalue()

    def pages(self) -> List[str]:
        """List the entity pages of the data folder.

        Returns:
            List[str]: The paths relative to the project, sorted.
        """
        folder = self.root / self.DATA_FOLDER
        return sorted(path.relative_to(self.root).as_posix() for path in folder.glob("e-*.md"))

    def page_text(self, name: str) -> str:
        """Read the page of an entity.

        Args:
            name (str): The entity's name, whose lower case ends the file's name.

        Returns:
            str: The text of the page.
        """
        (path,) = [page for page in self.pages() if page.endswith(f"-{name.lower()}.md")]
        return (self.root / path).read_text(encoding="utf-8")

    def snapshot(self) -> Dict[str, Optional[bytes]]:
        """Read the bytes of every file of the project, and ``None`` for every folder.

        Returns:
            Dict[str, Optional[bytes]]: The bytes by relative path.
        """
        result: Dict[str, Optional[bytes]] = {}
        for path in sorted(self.root.rglob("*")):
            result[path.relative_to(self.root).as_posix()] = path.read_bytes() if path.is_file() else None
        return result
