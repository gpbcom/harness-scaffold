from __future__ import annotations

# Standard library imports
import json
from datetime import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.progress.models.transcripts.agent_stats import AgentStats
from bootstrap_harness.reports.progress.models.transcripts.agent_window import AgentWindow
from bootstrap_harness.reports.progress.models.transcripts.api_call import ApiCall


class TranscriptReader:
    """The journals and the transcripts of a workflow's agents: their rows, their API calls, their time and tokens.

    Attributes:
        TOKEN_KINDS (Tuple[Tuple[str, str], ...]): Each usage field of a transcript with its short name.
        CONTEXT_KINDS (Tuple[str, ...]): The usage fields a call reads before it answers: the context it starts from.
        logger (Logger): Logger instance.

    Notes:
        - **A transcript writes one row per content block of a reply, each with the reply's whole usage**: the rows
          of one message id are counted once, and a row without an id is a call of its own. Summing the rows counted a
          reply two or three times (2.4 times on average over 200 transcripts of P0).
        - The class is silent, because it reads every row of every transcript.
    """

    TOKEN_KINDS: ClassVar[Tuple[Tuple[str, str], ...]] = (
        ("input_tokens", "in"),
        ("output_tokens", "out"),
        ("cache_creation_input_tokens", "cache_write"),
        ("cache_read_input_tokens", "cache_read"),
    )
    CONTEXT_KINDS: ClassVar[Tuple[str, ...]] = (
        "input_tokens",
        "cache_creation_input_tokens",
        "cache_read_input_tokens",
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _model_of(self, run: Path, agent_id: str) -> str:
        """Return the model an agent's meta file names, empty when it has none.

        Args:
            run (Path): The folder of the run.
            agent_id (str): The ID of the agent.

        Returns:
            str: The model named, or an empty string.

        Notes:
            - Runs for every event: its outcome is logged one level up by ``agent_stats`` and ``agent_window``.
        """
        meta_file = run / f"agent-{agent_id}.meta.json"
        return json.loads(meta_file.read_text(encoding="utf-8")).get("model", "") if meta_file.exists() else ""

    def _rows_of(self, run: Path, agent_id: str) -> List[JsonTypes.Object]:
        """Return the rows of an agent's transcript, none when it has no transcript.

        Args:
            run (Path): The folder of the run.
            agent_id (str): The ID of the agent.

        Returns:
            List[JsonTypes.Object]: The rows of the transcript, none without one.

        Notes:
            - Runs for every event: its outcome is logged one level up by ``read_jsonl``.
        """
        transcript = run / f"agent-{agent_id}.jsonl"
        return self.read_jsonl(transcript) if transcript.exists() else []

    ############################
    # Publicly Exposed Methods #
    ############################

    def read_jsonl(self, path: Path) -> List[JsonTypes.Object]:
        """Read a JSON lines file, leaving out the lines that are not JSON.

        Args:
            path (Path): The file.

        Returns:
            List[JsonTypes.Object]: One entry per readable line.
        """
        self.logger.debug("Reading a JSON lines file, leaving out the lines that are not JSON.")
        rows: List[JsonTypes.Object] = []
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return rows

    def stamp_of(self, row: JsonTypes.Object) -> Optional[float]:
        """Return the moment of a transcript row.

        Args:
            row (JsonTypes.Object): The row.

        Returns:
            Optional[float]: Its timestamp in seconds since the epoch, ``None`` when it has no readable one.

        Notes:
            - Runs for every event: its outcome is logged one level up by ``agent_window``.
        """
        stamp = row.get("timestamp")
        if not isinstance(stamp, str):
            return None
        try:
            return datetime.fromisoformat(stamp).timestamp()
        except ValueError:
            return None

    def new_call(self, row: JsonTypes.Object, seen: Set[str]) -> Optional[Tuple[Dict[str, int], str]]:
        """Return the usage and the model of a row's API call when no earlier row counted it, and note it.

        Args:
            row (JsonTypes.Object): The row.
            seen (Set[str]): The message ids already counted, changed in place.

        Returns:
            Optional[Tuple[Dict[str, int], str]]: The usage by kind and the model, ``None`` for a row with no usage
                or whose reply was counted.

        Notes:
            - Runs for every event: its outcome is logged one level up by ``api_calls``.
        """
        message = row.get("message")
        usage = message.get("usage") if isinstance(message, dict) else None
        if not isinstance(message, dict) or not isinstance(usage, dict):
            return None
        ident = str(message.get("id") or "")
        if ident and ident in seen:
            return None
        if ident:
            seen.add(ident)
        return {key: int(usage.get(key, 0) or 0) for key, _ in self.TOKEN_KINDS}, str(message.get("model") or "")  # type: ignore

    def api_calls(self, rows: List[JsonTypes.Object]) -> List[ApiCall]:
        """Return each API call of a transcript once, in order.

        Args:
            rows (List[JsonTypes.Object]): The rows of the transcript.

        Returns:
            List[ApiCall]: The moment, the usage and the model of each call.
        """
        self.logger.debug("Returning each API call of a transcript once, in order.")
        found: List[ApiCall] = []
        seen: Set[str] = set()
        for row in rows:
            call = self.new_call(row, seen)
            if call is not None:
                found.append(ApiCall(self.stamp_of(row), call[0], call[1]))
        return found

    def agent_stats(self, run: Path, agent_id: str) -> AgentStats:
        """Return the model, the tokens and the duration of an agent of a run.

        Args:
            run (Path): The folder of the run.
            agent_id (str): The agent.

        Returns:
            AgentStats: Its model, its input and output tokens and the seconds between its first and last row.
        """
        self.logger.debug("Returning the model, the tokens and the duration of an agent of a run.")
        rows = self._rows_of(run, agent_id)
        moments = [moment for moment in (self.stamp_of(row) for row in rows) if moment is not None]
        used = sum(call.usage["input_tokens"] + call.usage["output_tokens"] for call in self.api_calls(rows))
        duration = (max(moments) - min(moments)) if moments else None
        return AgentStats(self._model_of(run, agent_id), used, duration)

    def agent_window(self, run: Path, agent_id: str) -> AgentWindow:
        """Return a step's first and last moment, its tokens by kind, its model and the context of its first call.

        Args:
            run (Path): The folder of the run.
            agent_id (str): The agent.

        Returns:
            AgentWindow: The window of the step.

        Notes:
            The context of the first call (input, cache write and cache read) is what the step pays before it does
            anything: the system prompt, the tools, the instruction files and the brief. Its smallest value over the
            steps measures the fixed context every step loads (LV-P0-15).
        """
        self.logger.debug(
            "Returning a step's first and last moment, its tokens by kind, its model and the context of its first call."
        )
        model = self._model_of(run, agent_id)
        rows = self._rows_of(run, agent_id)
        moments = [moment for moment in (self.stamp_of(row) for row in rows) if moment is not None]
        used = {short_name: 0 for _, short_name in self.TOKEN_KINDS}
        calls = self.api_calls(rows)
        for call in calls:
            for key, short_name in self.TOKEN_KINDS:
                used[short_name] += call.usage[key]
        first_context = sum(calls[0].usage[key] for key in self.CONTEXT_KINDS) if calls else 0
        return AgentWindow(
            min(moments) if moments else None, max(moments) if moments else None, used, model, first_context
        )
