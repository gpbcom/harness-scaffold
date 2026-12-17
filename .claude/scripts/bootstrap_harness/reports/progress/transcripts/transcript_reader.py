from __future__ import annotations

# Standard library imports
import json
import re
from datetime import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Pattern, Set, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.progress.models.transcripts.agent_activity import AgentActivity
from bootstrap_harness.reports.progress.models.transcripts.agent_stats import AgentStats
from bootstrap_harness.reports.progress.models.transcripts.agent_window import AgentWindow
from bootstrap_harness.reports.progress.models.transcripts.api_call import ApiCall


class TranscriptReader:
    """The journals and the transcripts of a workflow's agents: their rows, their API calls, their time and tokens.

    Attributes:
        TOKEN_KINDS (Tuple[Tuple[str, str], ...]): Each usage field of a transcript with its short name.
        CONTEXT_KINDS (Tuple[str, ...]): The usage fields a call reads before it answers: the context it starts from.
        COPIED_ATTACHMENT (str): The type of the attachment rows copied from the conversation into a transcript.
        COPIED_REQUEST (Pattern[str]): How the row that relays the person's request to an agent starts.
        logger (Logger): Logger instance.

    Notes:
        - **A transcript writes one row per content block of a reply, each with the reply's whole usage**: the rows
          of one message id are counted once, and a row without an id is a call of its own. Summing the rows counted a
          reply two or three times (2.4 times on average over 200 transcripts of P0).
        - **A transcript may start with rows copied from the conversation**, stamped when the person wrote them, hours
          before the agent: the messages they queued and the request the workflow relays. An agent's moments leave
          them out, so its time starts at its own task (L-96).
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
    COPIED_ATTACHMENT: ClassVar[str] = "queued_command"
    COPIED_REQUEST: ClassVar[Pattern[str]] = re.compile(r"\[Workflow harness \S+ user request\]")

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

    def _type_of(self, run: Path, agent_id: str) -> str:
        """Return the agent type an agent's meta file names, empty when it has none.

        Args:
            run (Path): The folder of the run.
            agent_id (str): The ID of the agent.

        Returns:
            str: The ``agentType`` named, or an empty string.

        Notes:
            - Runs for every event: its outcome is logged one level up by ``agent_activity``.
        """
        meta_file = run / f"agent-{agent_id}.meta.json"
        if not meta_file.exists():
            return ""
        try:
            meta = json.loads(meta_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return ""
        agent_type = meta.get("agentType") if isinstance(meta, dict) else None
        return agent_type if isinstance(agent_type, str) else ""

    def _blocks_of(self, row: JsonTypes.Object) -> List[JsonTypes.Object]:
        """Return the content blocks of a row, none when its content is not a list.

        Args:
            row (JsonTypes.Object): The row.

        Returns:
            List[JsonTypes.Object]: The blocks that are objects.

        Notes:
            - Runs for every event: its outcome is logged one level up by ``agent_activity``.
        """
        message = row.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        return [block for block in content if isinstance(block, dict)] if isinstance(content, list) else []

    def _is_copied(self, row: JsonTypes.Object) -> bool:
        """Tell whether a row was copied from the conversation, so that its moment is not the agent's.

        Args:
            row (JsonTypes.Object): The row.

        Returns:
            bool: ``True`` for a message the person queued and for the request the workflow relays.

        Notes:
            - Runs for every event: its outcome is logged one level up by ``agent_stats`` and ``agent_window``.
        """
        attachment = row.get("attachment")
        if isinstance(attachment, dict) and attachment.get("type") == self.COPIED_ATTACHMENT:
            return True
        message = row.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        texts = [content] if isinstance(content, str) else [block.get("text") for block in self._blocks_of(row)[:1]]
        return row.get("type") == "user" and any(
            isinstance(text, str) and self.COPIED_REQUEST.match(text) is not None for text in texts
        )

    def _span_of(self, rows: List[JsonTypes.Object]) -> Tuple[Optional[float], Optional[float]]:
        """Return an agent's first and last moment, from its task on.

        Args:
            rows (List[JsonTypes.Object]): The rows of its transcript.

        Returns:
            Tuple[Optional[float], Optional[float]]: The earliest and the latest moment of its own rows, ``None`` twice
                when none has one.

        Notes:
            - Runs for every event: its outcome is logged one level up by ``agent_stats`` and ``agent_window``.
        """
        stamps = [self.stamp_of(row) for row in rows if not self._is_copied(row)]
        moments = [moment for moment in stamps if moment is not None]
        return (min(moments), max(moments)) if moments else (None, None)

    def _timeout_of(self, tool_input: JsonTypes.Value) -> Optional[float]:
        """Return a tool call's timeout in seconds.

        Args:
            tool_input (JsonTypes.Value): The input of the call.

        Returns:
            Optional[float]: Its ``timeout`` in seconds, ``None`` when absent, not a number or a bool.

        Notes:
            - Runs for every event: its outcome is logged one level up by ``agent_activity``.
        """
        timeout = tool_input.get("timeout") if isinstance(tool_input, dict) else None
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)):
            return None
        return timeout / 1000

    def _pending_of(self, rows: List[JsonTypes.Object]) -> Tuple[str, Optional[float], Optional[float]]:
        """Return the last tool call of a transcript that no later result answers.

        Args:
            rows (List[JsonTypes.Object]): The rows of the transcript.

        Returns:
            Tuple[str, Optional[float], Optional[float]]: Its name, its moment and its timeout in seconds, an empty
                name and no moments when none is pending.

        Notes:
            - Runs for every event: its outcome is logged one level up by ``agent_activity``.
        """
        pending: Dict[str, Tuple[str, Optional[float], Optional[float]]] = {}
        for row in rows:
            for block in self._blocks_of(row):
                ident = str(block.get("id") or "")
                if block.get("type") == "tool_use":
                    pending.pop(ident, None)
                    pending[ident] = (
                        str(block.get("name") or ""),
                        self.stamp_of(row),
                        self._timeout_of(block.get("input")),
                    )
                elif block.get("type") == "tool_result":
                    pending.pop(str(block.get("tool_use_id") or ""), None)
        return list(pending.values())[-1] if pending else ("", None, None)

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
            AgentStats: Its model, its input and output tokens and the seconds between its first and last own row.
        """
        self.logger.debug("Returning the model, the tokens and the duration of an agent of a run.")
        rows = self._rows_of(run, agent_id)
        first_at, last_at = self._span_of(rows)
        used = sum(call.usage["input_tokens"] + call.usage["output_tokens"] for call in self.api_calls(rows))
        duration = last_at - first_at if first_at is not None and last_at is not None else None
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
        first_at, last_at = self._span_of(rows)
        used = {short_name: 0 for _, short_name in self.TOKEN_KINDS}
        calls = self.api_calls(rows)
        for call in calls:
            for key, short_name in self.TOKEN_KINDS:
                used[short_name] += call.usage[key]
        first_context = sum(calls[0].usage[key] for key in self.CONTEXT_KINDS) if calls else 0
        return AgentWindow(first_at, last_at, used, model, first_context)

    def agent_activity(self, run: Path, agent_id: str) -> AgentActivity:
        """Return the type, the moments, the turns and the pending tool call of an agent of a run.

        Args:
            run (Path): The folder of the run.
            agent_id (str): The agent.

        Returns:
            AgentActivity: What its transcript and meta file tell of its activity.
        """
        self.logger.debug("Returning the type, the moments, the turns and the pending tool call of an agent.")
        rows = self._rows_of(run, agent_id)
        first_at, last_at = self._span_of(rows)
        name, since, timeout_s = self._pending_of(rows)
        return AgentActivity(
            self._type_of(run, agent_id),
            first_at,
            last_at,
            len(self.api_calls(rows)),
            name,
            since,
            timeout_s,
        )
