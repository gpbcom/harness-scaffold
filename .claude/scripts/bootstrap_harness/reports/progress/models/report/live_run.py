from __future__ import annotations

# Standard library imports
from dataclasses import dataclass
from typing import Optional, Tuple

# First-party imports
from bootstrap_harness.reports.progress.models.report.run_agent import RunAgent


@dataclass(frozen=True)
class LiveRun:
    """One workflow run, as its journal and its agents' transcripts tell it (TKT-9).

    Attributes:
        run_id (str): The folder name of the run, such as ``wf_1a2b``.
        workflow (str): The workflow it runs, such as ``ticket-run``.
        tickets (Tuple[str, ...]): The tickets its agents' labels name, sorted.
        elapsed_s (float): The seconds since it started.
        last_change (float): When a file of the run last changed, in seconds since the epoch.
        ended (str): Its end event (``completed`` when every agent returned and the journal went quiet), empty while it
            runs.
        failed (bool): Whether its end event says it failed or was stopped.
        phases (Tuple[Tuple[str, str], ...]): Each phase of the workflow with its icon: ``✅`` done, ``🔄`` running,
            ``⬜`` waiting.
        agents (Tuple[RunAgent, ...]): Its agents, in the order they started.
        by_model (Tuple[Tuple[str, int], ...]): Its tokens by model, each model with its icon.
        stopped (bool): Whether the person stopped the run by hand.
        stop_reason (str): Why the person stopped it, as ``progress.py stop --reason`` recorded it, empty when they did
            not.
        waiting_until (Optional[float]): The latest call deadline of its agents still working while it has not ended,
            in seconds since the epoch, ``None`` otherwise.
    """

    run_id: str
    workflow: str
    tickets: Tuple[str, ...]
    elapsed_s: float
    last_change: float
    ended: str
    failed: bool
    phases: Tuple[Tuple[str, str], ...]
    agents: Tuple[RunAgent, ...]
    by_model: Tuple[Tuple[str, int], ...]
    stopped: bool = False
    stop_reason: str = ""
    waiting_until: Optional[float] = None

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def tokens(self) -> int:
        """Return the input and output tokens of every agent of the run.

        Returns:
            int: The tokens.
        """
        return sum(agent.tokens for agent in self.agents)
