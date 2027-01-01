from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.model.module.qa.scenario.answer.answer import ScenarioAnswer
from hscaffold.model.module.qa.scenario.answer.rule.rule import ScenarioRuleAnswer
from hscaffold.module.qa.scenario.agent.agent import ScenarioCompilerAgent
from hscaffold.module.qa.scenario.exception import SEScenarioAnswerInvalid


class StandInCompilerAgent(ScenarioCompilerAgent):
    """A compiler agent that answers from canned answers and records every call, so that no AI tool runs."""

    def __init__(
        self,
        spec_folder: Path,
        answers: Dict[str, ScenarioAnswer],
        refuse_first: Optional[Dict[str, int]] = None,
        fail_first: Optional[Dict[str, int]] = None,
    ) -> None:
        super().__init__(spec_folder)
        self.answers = answers
        self.fail_first = dict(fail_first) if fail_first else {}
        self.refuse_first = dict(refuse_first) if refuse_first else {}
        self.calls: List[Tuple[str, str, str, List[str]]] = []

    def called(self) -> List[str]:
        """Give the specification IDs asked about, sorted, once per call."""
        return sorted(call[1] for call in self.calls)

    def count(self, spec_id: str) -> int:
        """Give the number of calls made for one specification ID."""
        return sum(1 for call in self.calls if call[1] == spec_id)

    def uncited(self, answer: ScenarioAnswer) -> ScenarioAnswer:
        """Give the answer with the citation of every ``then`` line of its positive scenarios taken away."""
        rules = [
            ScenarioRuleAnswer(
                rule=rule.rule,
                forbids=rule.forbids,
                positive=[
                    JsonEntry(key=item.key, value=["Nothing is cited here"]) if item.key == "then" else item
                    for item in rule.positive
                ],
                negative=rule.negative,
            )
            for rule in answer.rules
        ]
        return ScenarioAnswer(rules=rules, ambiguity=answer.ambiguity)

    async def ask(
        self, config: HarnessConfig, release: str, spec_id: str, text: str, personas: Sequence[QaPersona]
    ) -> ScenarioAnswer:
        self.calls.append((release, spec_id, text, [persona.id for persona in personas]))
        if self.count(spec_id) <= self.fail_first.get(spec_id, 0):
            raise SEScenarioAnswerInvalid("The agent gave no usable answer.", "Run the command again.")
        answer = self.answers[spec_id]
        if self.count(spec_id) <= self.refuse_first.get(spec_id, 0):
            return self.uncited(answer)
        return answer
