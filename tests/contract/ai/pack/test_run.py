from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable, Dict, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.engine.orchestrator.pack.check.exception import SEWorkflowPackCheckHeadlessMissing
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.engine.orchestrator.pack.run.factory.factory import WorkflowPackRunFactory
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.run.enums import AgentStatus
from tests.contract.ai.pack.fake.performer import StandInStepPerformer
from tests.contract.ai.pack.fake.tool import PackStandInTool


class TestShippedPackRun:
    @pytest.mark.parametrize("pack_name", ["default", "quick", "thorough"])
    def test_a_shipped_pack_gives_the_same_results_on_every_adapter(
        self,
        pack_name: str,
        adapter_names: List[str],
        stand_in_adapter: Callable[[str], AiToolAdapter],
        worktree_folder: Path,
    ) -> None:
        pack = WorkflowPackFile().read(pack_name)
        steps = [step.name for step in pack.steps]
        results: Dict[str, List[Tuple[str, str]]] = {}
        for name in adapter_names:
            where = f"Pack {pack_name!r} on adapter {name!r}"
            adapter = stand_in_adapter(name)
            performer = StandInStepPerformer(adapter, worktree_folder)
            run = WorkflowPackRunFactory(pack, {kind: performer for kind in StepKind}, adapter).create()
            if AdapterCapability.HEADLESS not in adapter.CAPABILITIES:
                with pytest.raises(SEWorkflowPackCheckHeadlessMissing):
                    asyncio.run(run.execute())
                assert (run.done, performer.results) == ([], []), f"{where}: a step ran without a headless mode."
                continue
            assert name in PackStandInTool.TOOLS, f"{where}: defect, the stand-in cannot answer this adapter."
            try:
                asyncio.run(run.execute())
            except SEError as error:
                pytest.fail(f"{where}: defect, the run failed with {type(error).__name__}: {error}")
            assert run.done == steps, f"{where}: not every step is done."
            assert performer.results == [(step, AgentStatus.DONE.value) for step in steps], (
                f"{where}: a step did not end as done."
            )
            results[name] = performer.results
        assert results, f"Pack {pack_name!r} ran on no adapter."
        reference = next(iter(results))
        for name, result in results.items():
            assert result == results[reference], (
                f"Pack {pack_name!r} on adapter {name!r}: defect, its results differ from those on {reference!r}."
            )
