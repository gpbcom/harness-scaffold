from __future__ import annotations

# Standard library imports
import io
from datetime import UTC, datetime
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.board.watch.answer.answer import GateAnswer
from hscaffold.model.module.board.watch.enums import GateDecision, RoundGate
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.babysit.approval.approval import RoundApproval
from hscaffold.module.ticket.push.approval.gate import PushApprovalGate


class TestRoundApproval:
    NUMBERS: ClassVar[Tuple[int, ...]] = (7, 12)
    GATES: ClassVar[Tuple[RoundGate, ...]] = (RoundGate.PLAN_APPROVAL, RoundGate.CODE_REVIEW)
    OFFERED: ClassVar[str] = "(all/none/one-by-one)"

    def a_terminal(
        self,
        monkeypatch: pytest.MonkeyPatch,
        lines: List[str],
        mode: str = "plain",
        agent: str = "",
    ) -> Tuple[TerminalConsole, io.StringIO, io.StringIO]:
        out = io.StringIO()
        keys = io.StringIO("".join(line + "\n" for line in lines))
        monkeypatch.setattr(out, "isatty", lambda: True)
        monkeypatch.setattr(keys, "isatty", lambda: mode != "stdin-not-tty")
        environment: Dict[str, str] = {"NO_COLOR": "1", "COLUMNS": "120"}
        if mode == "ci":
            environment["CI"] = "1"
        environment[PushApprovalGate.AGENT_VARIABLE] = agent
        probe = ModeProbe(environment=environment, stdout=out, stdin=keys, non_interactive=mode == "flag")
        return TerminalConsole(probe), out, keys

    def a_watch(self, number: int, gate: RoundGate) -> PullRequestWatch:
        return PullRequestWatch.model_validate(
            {
                "number": number,
                "url": f"https://host.example/pull/{number}",
                "ticket": f"T9.{number:02d}",
                "head": f"feature/T9.{number:02d}",
                "base": "develop",
                "draft": False,
                "automerge": True,
                "checks": "success",
                "review": "changes-requested",
                "merge": "waits-for-approval",
                "comments": [
                    {
                        "id": "c1",
                        "author": "ben-stone",
                        "allowed": True,
                        "body-sha": "a" * 64,
                        "verdict": "simple",
                        "outcome": "planned",
                    }
                ],
                "round": {"id": f"T9.{number:02d}-r{number}", "comments": ["c1"], "gate": gate.value},
                "read-at": datetime(2026, 12, 1, 12, 5, 0, tzinfo=UTC),
            }
        )

    def the_watches(self, gate: RoundGate) -> List[PullRequestWatch]:
        return [self.a_watch(number, gate) for number in self.NUMBERS]

    def the_answers(self, *decisions: GateDecision) -> List[GateAnswer]:
        return [
            GateAnswer(number=number, decision=decision)
            for number, decision in zip(self.NUMBERS, decisions, strict=True)
        ]

    def a_screen(self, out: io.StringIO) -> str:
        return "".join(out.getvalue().split())

    def test_the_answers_offered_are_all_none_and_one_by_one(self) -> None:
        assert (RoundApproval.ALL, RoundApproval.NONE, RoundApproval.EACH) == ("all", "none", "one-by-one")

    def test_the_two_gates_have_their_own_question(self, monkeypatch: pytest.MonkeyPatch) -> None:
        screens = []
        for gate in self.GATES:
            console, out, _ = self.a_terminal(monkeypatch, [RoundApproval.NONE])
            RoundApproval(console).ask(gate, self.the_watches(gate))
            screens.append(out.getvalue())

        assert RoundApproval.PLAN_QUESTION != RoundApproval.PUSH_QUESTION
        assert screens[0] != screens[1]

    @pytest.mark.timeout(10)
    @pytest.mark.parametrize("gate", GATES)
    @pytest.mark.parametrize(
        ("typed", "decision"),
        [(RoundApproval.ALL, GateDecision.APPROVED), (RoundApproval.NONE, GateDecision.DECLINED)],
    )
    def test_one_answer_settles_every_watch(
        self, monkeypatch: pytest.MonkeyPatch, gate: RoundGate, typed: str, decision: GateDecision
    ) -> None:
        console, out, keys = self.a_terminal(monkeypatch, [typed])

        answers = RoundApproval(console).ask(gate, self.the_watches(gate))

        assert answers == self.the_answers(decision, decision)
        assert self.a_screen(out).count(self.OFFERED) == 1
        assert keys.read() == ""

    def test_the_question_names_every_pull_request_and_its_round(self, monkeypatch: pytest.MonkeyPatch) -> None:
        console, out, _ = self.a_terminal(monkeypatch, [RoundApproval.ALL])

        RoundApproval(console).ask(RoundGate.PLAN_APPROVAL, self.the_watches(RoundGate.PLAN_APPROVAL))

        screen = self.a_screen(out)
        for name in ("#7", "T9.07-r7", "#12", "T9.12-r12"):
            assert name in screen

    @pytest.mark.timeout(10)
    @pytest.mark.parametrize("gate", GATES)
    @pytest.mark.parametrize(
        ("typed", "decisions"),
        [
            (["y", "n"], (GateDecision.APPROVED, GateDecision.DECLINED)),
            (["n", "y"], (GateDecision.DECLINED, GateDecision.APPROVED)),
        ],
    )
    def test_one_by_one_gives_each_watch_its_own_answer(
        self,
        monkeypatch: pytest.MonkeyPatch,
        gate: RoundGate,
        typed: List[str],
        decisions: Tuple[GateDecision, GateDecision],
    ) -> None:
        console, out, keys = self.a_terminal(monkeypatch, [RoundApproval.EACH, *typed])

        answers = RoundApproval(console).ask(gate, self.the_watches(gate))

        assert answers == self.the_answers(*decisions)
        assert self.a_screen(out).lower().count("[y/n]") == len(self.NUMBERS)
        assert keys.read() == ""

    @pytest.mark.timeout(10)
    @pytest.mark.parametrize("gate", GATES)
    @pytest.mark.parametrize("mode", ["stdin-not-tty", "flag", "ci"])
    def test_without_a_terminal_every_watch_waits_and_nothing_is_asked(
        self, monkeypatch: pytest.MonkeyPatch, gate: RoundGate, mode: str
    ) -> None:
        console, out, keys = self.a_terminal(monkeypatch, [RoundApproval.ALL], mode)

        answers = RoundApproval(console).ask(gate, self.the_watches(gate))

        assert answers == self.the_answers(GateDecision.WAITING, GateDecision.WAITING)
        assert self.OFFERED not in self.a_screen(out)
        assert keys.tell() == 0

    @pytest.mark.timeout(10)
    @pytest.mark.parametrize("gate", GATES)
    def test_a_process_started_for_an_agent_waits_and_asks_nothing(
        self, monkeypatch: pytest.MonkeyPatch, gate: RoundGate
    ) -> None:
        console, out, keys = self.a_terminal(monkeypatch, [RoundApproval.ALL], agent="1")

        answers = RoundApproval(console).ask(gate, self.the_watches(gate))

        assert answers == self.the_answers(GateDecision.WAITING, GateDecision.WAITING)
        assert self.OFFERED not in self.a_screen(out)
        assert keys.tell() == 0

    @pytest.mark.parametrize("gate", GATES)
    def test_no_watch_gives_no_answer_and_asks_nothing(self, monkeypatch: pytest.MonkeyPatch, gate: RoundGate) -> None:
        console, out, keys = self.a_terminal(monkeypatch, [RoundApproval.ALL])

        assert RoundApproval(console).ask(gate, []) == []
        assert out.getvalue() == ""
        assert keys.tell() == 0
