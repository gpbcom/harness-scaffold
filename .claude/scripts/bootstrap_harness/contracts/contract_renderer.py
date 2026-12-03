from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


class ContractRenderer:
    r"""Render a work contract as the Markdown comment of its ticket, and read it back.

    Attributes:
        MARKER (str): The line that opens the machine-readable copy of the contract.
        CLOSER (str): The text that closes the marker.
        OPENER (str): The text that opens a comment.
        logger (Logger): Logger instance.

    Notes:
        - The comment shows the contract to a person (UC-F25-30) and ends with a marker holding the whole contract as
          JSON (UC-F25-29, E-F25-19), so that the comment is the copy the ticket keeps.
        - **Escaping.** The JSON is written with the comment opener as ``<\u0021--`` and the comment closer as
          ``--\u003e``. Both are valid JSON string escapes, so ``json.loads`` gives back the original text, while the
          marker can neither be closed early nor be reopened by text inside the contract.
        - The contract holds no customer data (E-F25-19).
    """

    MARKER: ClassVar[str] = "<!-- work-contract"
    CLOSER: ClassVar[str] = "-->"
    OPENER: ClassVar[str] = "<!--"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the renderer.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _cell(self, value: JsonTypes.Value) -> str:
        """Make a value safe for a Markdown table cell.

        Args:
            value (JsonTypes.Value): The value to show.

        Returns:
            str: The text, with the pipe escaped and line breaks folded.
        """
        return str(value).replace("|", "\\|").replace("\n", " ")

    def _names(self, value: JsonTypes.Value) -> List[str]:
        """Read a list of strings from a contract field.

        Args:
            value (JsonTypes.Value): A list, or anything else.

        Returns:
            List[str]: The items as text, empty when the value is no list.
        """
        return [str(item) for item in value] if isinstance(value, list) else []

    def _records(self, value: JsonTypes.Value) -> List[JsonTypes.Object]:
        """Read a list of records from a contract field.

        Args:
            value (JsonTypes.Value): A list of dictionaries, or anything else.

        Returns:
            List[JsonTypes.Object]: The dictionaries, empty when the value is no list.
        """
        return [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []

    def _bullets(self, items: List[str]) -> List[str]:
        """Write items as a bullet list.

        Args:
            items (List[str]): The items.

        Returns:
            List[str]: One line per item, or a line saying there is none.
        """
        return [f"- {item}" for item in items] if items else ["- None."]

    def _file_rows(self, contract: JsonTypes.Object) -> List[str]:
        """Write one table row per file of the study note and of the ownership map.

        Args:
            contract (JsonTypes.Object): The contract.

        Returns:
            List[str]: The rows, files sorted, each with its owner, its gap or its overlap.
        """
        self.logger.debug("Write one table row per file of the study note and of the ownership map.")
        owners: Dict[str, List[str]] = {}
        ownership = contract.get("file_ownership")
        if isinstance(ownership, dict):
            for role, files in ownership.items():
                for path in self._names(files):
                    owners.setdefault(path, []).append(str(role))
        study = contract.get("study_note")
        if isinstance(study, dict):
            for path in self._names(study.get("files")):
                owners.setdefault(path, [])
        rows: List[str] = []
        for path in sorted(owners):
            roles = owners[path]
            if not roles:
                status = "no owner (gap)"
            elif len(roles) > 1:
                status = "overlap: " + ", ".join(roles)
            else:
                status = roles[0]
            rows.append(f"| {self._cell(path)} | {self._cell(status)} |")
        return rows

    def _flag_line(self, flag: JsonTypes.Object) -> str:
        """Write one flag as a bullet.

        Args:
            flag (JsonTypes.Object): The flag.

        Returns:
            str: The bullet, with the acceptance and its reason when the flag is accepted.
        """
        self.logger.debug("Write one flag as a bullet.")
        accepted = flag.get("accepted")
        line = f"- {flag.get('kind')} `{flag.get('code')}`: {flag.get('message')}"
        if isinstance(accepted, dict):
            return f"{line} Accepted by {accepted.get('by')} on {accepted.get('on')}: {accepted.get('reason')}"
        return f"{line} Not accepted."

    ############################
    # Publicly Exposed Methods #
    ############################

    def render_markdown(self, contract: JsonTypes.Object) -> str:
        """Render a contract as the Markdown comment of its ticket.

        Args:
            contract (JsonTypes.Object): The contract.

        Returns:
            str: The comment, ending with the work-contract marker that holds the contract as JSON.
        """
        lines: List[str] = [
            f"## Work contract of {contract.get('ticket')}",
            "",
            f"- State: {contract.get('state')}",
            f"- Version: {contract.get('version')}",
            f"- Starting commit: {contract.get('starting_commit')}",
            "",
            "### Acceptance criteria",
            "",
        ]
        criteria = []
        for criterion in self._records(contract.get("acceptance_criteria")):
            tasks = ", ".join(self._names(criterion.get("tasks")))
            criteria.append(
                f"{criterion.get('id')}: {criterion.get('text')} Check: `{criterion.get('check')}`. Tasks: {tasks}."
            )
        lines += self._bullets(criteria)
        lines += ["", "### Shared contracts", ""]
        shared = [
            f"{item.get('name')} ({item.get('kind')}): {item.get('shape')}. "
            f"Roles: {', '.join(self._names(item.get('roles')))}."
            for item in self._records(contract.get("shared_contracts"))
        ]
        lines += self._bullets(shared)
        lines += ["", "### Files and their owners", "", "| File | Owner |", "| --- | --- |", *self._file_rows(contract)]
        lines += ["", "### Tasks, in order", ""]
        tasks_out = []
        for task in self._records(contract.get("tasks")):
            deps = ", ".join(self._names(task.get("depends_on"))) or "none"
            files = ", ".join(self._names(task.get("files")))
            tasks_out.append(
                f"{task.get('id')} {task.get('title')} ({task.get('role')}). Depends on: {deps}. "
                f"Files: {files}. Check: `{task.get('check')}`."
            )
        lines += self._bullets(tasks_out)
        lines += [
            "",
            "### Required checks",
            "",
            *self._bullets([f"`{check}`" for check in self._names(contract.get("required_checks"))]),
        ]
        lines += ["", "### Handoff evidence", "", *self._bullets(self._names(contract.get("handoff_evidence")))]
        flags = [self._flag_line(flag)[2:] for flag in self._records(contract.get("flags"))]
        lines += ["", "### Flags", "", *self._bullets(flags)]
        body = json.dumps(contract, indent=2, ensure_ascii=False)
        body = body.replace(self.OPENER, "<\\u0021--").replace(self.CLOSER, "--\\u003e")
        lines += ["", self.MARKER, body, self.CLOSER, ""]
        self.logger.debug("Rendered the contract of ticket %s in %d lines.", contract.get("ticket"), len(lines))
        return "\n".join(lines)

    def read_markdown(self, text: str) -> Optional[JsonTypes.Object]:
        """Read the contract back from the comment that holds it.

        Args:
            text (str): The text of a comment.

        Returns:
            Optional[JsonTypes.Object]: The contract, or None when the text has no marker or its JSON is unreadable.
        """
        start = text.rfind(self.MARKER + "\n")
        if start < 0:
            self.logger.debug("The comment holds no work-contract marker.")
            return None
        rest = text[start + len(self.MARKER) :]
        end = rest.rfind(self.CLOSER)
        if end < 0:
            self.logger.info("The work-contract marker of the comment is not closed.")
            return None
        try:
            value = json.loads(rest[:end])
        except json.JSONDecodeError:
            self.logger.info("The JSON of the work-contract marker does not parse.")
            return None
        return value if isinstance(value, dict) else None
