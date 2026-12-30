from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import List, Sequence, Tuple, Union

import pytest

from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.brief.render.render import BriefRenderer
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.ticket.explanation.answer.answer import ExplanationAnswer
from hscaffold.module.ticket.exception import SETicketAgentAnswerInvalid
from hscaffold.module.ticket.explanation.exception import (
    SETicketExplanationLinkBroken,
    SETicketExplanationNoAnswer,
)
from hscaffold.module.ticket.explanation.explanation import TicketExplanation
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.review.diff.diff import ReviewDiff
from tests.module.ticket.explanation.stand_in_explainer import StandInExplainer
from tests.module.ticket.review.review.helpers import OWN_FILES, a_repository, ticket_folder
from tests.module.ticket.run.helpers import TICKET

GOOD_LINK = "[app](../../../src/app.py#L1)"
BROKEN_LINK = "[gone](../../../src/gone.py)"
BROKEN_EXPLAIN = "- docs/tickets/T1.01/EXPLAIN.md:1 The link ../../../src/gone.py does not resolve."
BROKEN_IMPLEMENTATION = "- docs/tickets/T1.01/IMPLEMENTATION.md:3 The link ../../../src/gone.py does not resolve."
DOCUMENTS = ["EXPLAIN.md", "IMPLEMENTATION.md"]


class TestTicketExplanation:
    def _an_answer(
        self,
        explain: str = f"# Explanation é\n\nSee {GOOD_LINK}.",
        implementation: str = f"# Implementation é\n\nSee {GOOD_LINK}.",
    ) -> ExplanationAnswer:
        return ExplanationAnswer(explain=explain, implementation=implementation)

    def _refusal(self) -> SETicketAgentAnswerInvalid:
        return SETicketAgentAnswerInvalid("The answer is refused.", "Run the command again.")

    def _an_explanation(
        self, tmp_path: Path, answers: Sequence[Union[ExplanationAnswer, SETicketAgentAnswerInvalid]]
    ) -> Tuple[Path, TicketExplanation, StandInExplainer]:
        root = a_repository(tmp_path)
        (root / "src" / "app.py").write_text("print('changed')\n", encoding="utf-8")
        agent = StandInExplainer(root, answers)
        return root, TicketExplanation(root, TICKET, list(OWN_FILES), agent=agent), agent

    def _written(self, root: Path) -> List[str]:
        return [name for name in DOCUMENTS if (ticket_folder(root) / name).exists()]

    def _events(self, root: Path) -> List[str]:
        return TicketProgressFile(ticket_folder(root)).events()

    def test_a_valid_answer_writes_both_documents_with_one_newline_at_the_end(self, tmp_path: Path) -> None:
        answer = self._an_answer()
        root, explanation, agent = self._an_explanation(tmp_path, [answer])

        asyncio.run(explanation.explain())

        folder = ticket_folder(root)
        assert (folder / "EXPLAIN.md").read_text(encoding="utf-8") == answer.explain + "\n"
        assert (folder / "IMPLEMENTATION.md").read_text(encoding="utf-8") == answer.implementation + "\n"
        assert len(agent.calls) == 1

    def test_the_paths_of_the_two_documents_are_returned(self, tmp_path: Path) -> None:
        root, explanation, _ = self._an_explanation(tmp_path, [self._an_answer()])

        paths = asyncio.run(explanation.explain())

        assert paths == [ticket_folder(root) / name for name in DOCUMENTS]

    def test_the_writing_is_an_event_of_the_progress_file(self, tmp_path: Path) -> None:
        root, explanation, _ = self._an_explanation(tmp_path, [self._an_answer()])

        asyncio.run(explanation.explain())

        assert TicketExplanation.EVENT in self._events(root)

    def test_the_explainer_is_asked_with_the_explanation_template_and_its_values(self, tmp_path: Path) -> None:
        root, explanation, agent = self._an_explanation(tmp_path, [self._an_answer()])
        diff = asyncio.run(ReviewDiff(root).text(OWN_FILES))

        asyncio.run(explanation.explain())

        kind, template, values = agent.calls[0]
        assert kind == AgentKind.EXPLAINER
        assert template == AppConfigFile().templates("ticket", "explanation") / "explain.md"
        assert values == {
            "ticket": TICKET,
            "ticket-file": f"docs/tickets/{TICKET}/TICKET.md",
            "review-file": f"docs/tickets/{TICKET}/REVIEW.md",
            "diff": diff,
            "broken": "None.",
        }
        assert "changed" in values["diff"]

    def test_the_template_fills_into_a_brief_of_the_explainer(self, tmp_path: Path) -> None:
        _, explanation, agent = self._an_explanation(tmp_path, [self._an_answer()])

        asyncio.run(explanation.explain())

        _, template, values = agent.calls[0]
        brief = BriefRenderer().fill(template, values)
        assert brief.splitlines()[:3] == ["Agent: explainer", f"Ticket: {TICKET}", "Task: explain"]

    @pytest.mark.parametrize("placeholder", ["ticket", "ticket-file", "review-file", "diff", "broken"])
    def test_the_template_holds_each_placeholder(self, placeholder: str) -> None:
        template = AppConfigFile().templates("ticket", "explanation") / "explain.md"

        assert "{{" + placeholder + "}}" in template.read_text(encoding="utf-8")

    def test_an_answer_with_a_broken_link_is_asked_again_with_the_link_named(self, tmp_path: Path) -> None:
        broken = self._an_answer(explain=f"See {BROKEN_LINK}.")
        good = self._an_answer()
        root, explanation, agent = self._an_explanation(tmp_path, [broken, good])

        asyncio.run(explanation.explain())

        assert [values["broken"] for _, _, values in agent.calls] == ["None.", BROKEN_EXPLAIN]
        assert (ticket_folder(root) / "EXPLAIN.md").read_text(encoding="utf-8") == good.explain + "\n"

    def test_the_broken_links_of_both_documents_are_named(self, tmp_path: Path) -> None:
        broken = self._an_answer(explain=f"See {BROKEN_LINK}.", implementation=f"# Choices\n\nSee {BROKEN_LINK}.")
        _, explanation, agent = self._an_explanation(tmp_path, [broken, self._an_answer()])

        asyncio.run(explanation.explain())

        assert agent.calls[1][2]["broken"].splitlines() == [BROKEN_EXPLAIN, BROKEN_IMPLEMENTATION]

    @pytest.mark.parametrize("document", ["explain", "implementation"])
    def test_a_link_still_broken_after_two_attempts_writes_no_document(self, tmp_path: Path, document: str) -> None:
        broken = self._an_answer().model_copy(update={document: f"See {BROKEN_LINK}."})
        root, explanation, agent = self._an_explanation(tmp_path, [broken, broken])

        with pytest.raises(SETicketExplanationLinkBroken):
            asyncio.run(explanation.explain())

        assert len(agent.calls) == TicketExplanation.ATTEMPTS_MAX
        assert self._written(root) == []
        assert TicketExplanation.EVENT not in self._events(root)

    def test_a_refused_answer_is_asked_again(self, tmp_path: Path) -> None:
        root, explanation, agent = self._an_explanation(tmp_path, [self._refusal(), self._an_answer()])

        asyncio.run(explanation.explain())

        assert len(agent.calls) == 2
        assert self._written(root) == DOCUMENTS

    def test_two_refused_answers_give_no_answer_and_write_nothing(self, tmp_path: Path) -> None:
        root, explanation, agent = self._an_explanation(tmp_path, [self._refusal(), self._refusal()])

        with pytest.raises(SETicketExplanationNoAnswer):
            asyncio.run(explanation.explain())

        assert len(agent.calls) == TicketExplanation.ATTEMPTS_MAX
        assert self._written(root) == []
        assert TicketExplanation.EVENT not in self._events(root)

    def test_a_link_to_an_existing_file_of_the_repository_is_kept(self, tmp_path: Path) -> None:
        answer = self._an_answer(explain="See [the read me](../../../README.md).")
        root, explanation, agent = self._an_explanation(tmp_path, [answer])

        asyncio.run(explanation.explain())

        assert len(agent.calls) == 1
        written = (ticket_folder(root) / "EXPLAIN.md").read_text(encoding="utf-8")
        assert written == "See [the read me](../../../README.md).\n"

    def test_the_text_of_a_document_is_never_logged(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        answer = self._an_answer(explain="SENTINEL-EXPLAIN", implementation="SENTINEL-IMPLEMENTATION")
        _, explanation, _ = self._an_explanation(tmp_path, [answer])

        with caplog.at_level(logging.DEBUG):
            asyncio.run(explanation.explain())

        assert "SENTINEL" not in caplog.text
