from __future__ import annotations

# Standard library imports
import argparse
import json
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple, cast

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.answers.answer_journal import AnswerJournal
from bootstrap_harness.plans.answers.answer_waves import AnswerWaves
from bootstrap_harness.plans.answers.planner_answer import PlannerAnswer
from bootstrap_harness.plans.models.exceptions import SEPlanError
from bootstrap_harness.plans.rendering.plan_page import PlanPage
from bootstrap_harness.plans.rendering.plan_reader import PlanReader
from bootstrap_harness.plans.rendering.plan_writer import PlanWriter


class PlanCommand(HarnessCommand):
    """The command ``plan.py render|check|outline|task|write --ticket <ID>``: a task graph (TKT-3).

    Attributes:
        DESCRIPTION (str): The description ``--help`` prints.
        COMMANDS (Tuple[str, ...]): The sub-commands.
        TICKET_PATTERN (re.Pattern[str]): A ticket ID, such as ``T1.07``.
        OUTLINE_LEFT_OUT (Tuple[str, ...]): The fields ``outline`` leaves out: the long texts the run gate never reads.
        PART_PATTERN (re.Pattern[str]): A part of the outline, such as ``2/3``.
        root (Path): The root of the repository whose plans are read.
        reader (PlanReader): Reads the task graph.
        page (PlanPage): Renders the page.
        answers (PlannerAnswer): Checks the planner's answer.
        journal (AnswerJournal): Finds the planner's latest answer in the workflow journals.
        waves (AnswerWaves): Measures the graph written.
        writer (PlanWriter): Writes the page from the answer.
        logger (Logger): Logger instance.

    Notes:
        Usage, from the repository root: ``python3 .claude/scripts/tickets/plan.py render --ticket T1.07`` writes
        the readable view of ``docs/tickets/<ID>/PLAN.md`` from its json block and folds the block; ``check`` prints
        a problem and exits 1 when the view is out of date; ``outline`` prints the graph as JSON without the briefs,
        done-whens and interfaces; ``task --id K07`` prints the brief and done-when of one task; ``write
        [--answer <file>]`` writes the plan from the planner's answer, read from the JSON file or else from the
        latest journal of the workflow, and prints ``{"tasks", "waves", "widest"}`` as its last line (an answer
        with a problem prints each one, writes nothing and exits 1). A plan that cannot
        be read prints its problem and exits 1, and wrong arguments exit 2. The work is ``PlanPage`` and
        ``PlanReader`` of ``bootstrap_harness.plans``.

        - ``render`` writes the page only when it changes, so that a plan already rendered keeps its file untouched.
        - **The outline travels through the run gate's one runner step (TKT-7), which a haiku agent must relay whole.**
          **A field of unbounded length left in it overflows the runner**: a pinned ``interface`` made T1.19's outline
          33 KB, 27.7 KB of it interfaces, and the gate ended without a result. The gate reads only ``id``,
          ``title``, ``agent``, ``files`` and ``wave``.
        - **The outline stays under the runner's 30,000-character limit (TKT-7)**: each task's ``files`` are grouped by
          folder (``{"src/a/": ["x.py", "y.py"]}``) and the JSON is compact. ``ticket-run.js`` expands them again.
        - **``--part I/N`` prints only the I-th of N slices of the outline, in plan order (TKT-7).** A haiku runner
          does not relay a 28.6 KB line word for word: T1.44's 83 tasks stopped its run three times at the gate. The
          run reads the outline in parts, each in its own runner call, and joins them.
        - A worker loses nothing: a task's interface is already inside its brief (``check_plan.py`` refuses a plan
          whose brief lacks it, LV-P0-03), and ``task`` prints that brief.
    """

    DESCRIPTION: ClassVar[str] = "Render the task graph of a PLAN.md for people."
    COMMANDS: ClassVar[Tuple[str, ...]] = ("render", "check", "outline", "task", "write")
    TICKET_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"T\d{1,2}\.\d{2}")
    OUTLINE_LEFT_OUT: ClassVar[Tuple[str, ...]] = ("brief", "done_when", "interface")
    PART_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"([1-9]\d*)/([1-9]\d*)")

    def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            root (Optional[Path]): The root of the repository. Defaults to the one that holds the harness.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.root = root if root else self.REPOSITORY
        self.reader = PlanReader()
        self.page = PlanPage(self.reader)
        self.answers = PlannerAnswer()
        self.journal = AnswerJournal()
        self.waves = AnswerWaves()
        self.writer = PlanWriter(self.page, self.waves)

    ############################
    # Internal Helpers Methods #
    ############################

    def _parser(self) -> argparse.ArgumentParser:
        """Return the parser of the command line.

        Returns:
            argparse.ArgumentParser: The parser.
        """
        parser = argparse.ArgumentParser(description=self.DESCRIPTION)
        parser.add_argument("command", choices=self.COMMANDS)
        parser.add_argument("--ticket", required=True)
        parser.add_argument("--id", help="The task id, for the task command.")
        parser.add_argument("--answer", help="The JSON file of the planner's answer, for the write command.")
        parser.add_argument("--part", help="The slice I/N of the outline to print, such as 2/3.")
        self.logger.debug("Built the parser of plan.py.")
        return parser

    def _part(self, text: Optional[str]) -> Optional[Tuple[int, int]]:
        """Read the slice ``I/N`` of ``--part``.

        Args:
            text (Optional[str]): The value of ``--part``, or None.

        Returns:
            Optional[Tuple[int, int]]: The slice and the number of slices, or None for the whole outline or an invalid
            value (I above N, or not ``I/N``).
        """
        found = self.PART_PATTERN.fullmatch(text) if text else None
        if found is None or int(found.group(1)) > int(found.group(2)):
            self.logger.debug("The part is absent or invalid: the whole outline.")
            return None
        return int(found.group(1)), int(found.group(2))

    def _group_files(self, files: List[JsonTypes.Value]) -> Dict[str, List[str]]:
        """Group file paths by folder, keeping the order of the files.

        Args:
            files (List[JsonTypes.Value]): The paths of a task.

        Returns:
            Dict[str, List[str]]: The file names by folder, the folder with its trailing slash and ``""`` for a file
            at the root.
        """
        grouped: Dict[str, List[str]] = {}
        for path in files:
            folder, separator, name = str(path).rpartition("/")
            grouped.setdefault(folder + separator, []).append(name)
        self.logger.debug("Grouped %d files into %d folders.", len(files), len(grouped))
        return grouped

    def _show(
        self,
        graph: List[JsonTypes.Object],
        command: str,
        task_id: Optional[str],
        part: Optional[Tuple[int, int]] = None,
    ) -> int:
        """Print the outline of the graph, or one slice of it, or the brief and done-when of one task.

        Args:
            graph (List[JsonTypes.Object]): The tasks.
            command (str): ``outline`` or ``task``.
            task_id (Optional[str]): The task, for ``task``.
            part (Optional[Tuple[int, int]]): The slice I of N slices of the outline to print, or None for all of it.

        Returns:
            int: 0 when printed, 1 for an unknown task.
        """
        if command == "outline":
            shown = graph
            if part is not None:
                index, count = part
                shown = graph[(index - 1) * len(graph) // count : index * len(graph) // count]
                self.logger.debug("Outline part %d of %d: %d of %d tasks.", index, count, len(shown), len(graph))
            outline = [
                {key: value for key, value in task.items() if key not in self.OUTLINE_LEFT_OUT} for task in shown
            ]
            for entry in outline:
                files = entry.get("files")
                if isinstance(files, list):
                    entry["files"] = cast(JsonTypes.Value, self._group_files(files))
            print(json.dumps(outline, ensure_ascii=False, separators=(",", ":")))
            return 0
        task = next((task for task in graph if task["id"] == task_id), None)
        if task is None:
            self.logger.info("Unknown task %r.", task_id)
            print(f"Unknown task: {task_id!r}. Known: {', '.join(str(t['id']) for t in graph)}.")
            return 1
        print(f"# {task['id']}: {task['title']}\n\n## Brief\n\n{task['brief']}\n\n## Done when\n\n{task['done_when']}")
        return 0

    def _write(self, ticket: str, answer_path: Optional[str]) -> int:
        """Write the plan of a ticket from the planner's answer.

        Args:
            ticket (str): The ticket ID.
            answer_path (Optional[str]): The JSON file of the answer, or None for the latest of the journals.

        Returns:
            int: 0 when written, 1 when the answer cannot be read, is invalid or cannot be rendered.
        """
        try:
            if answer_path:
                loaded = json.loads(Path(answer_path).read_text(encoding="utf-8"))
            else:
                loaded = self.journal.latest(self.root, ticket)
        except (OSError, json.JSONDecodeError, SEPlanError) as error:
            self.logger.info("The answer for %s cannot be read (%s).", ticket, type(error).__name__)
            print(f"The planner's answer cannot be read: {error}")
            return 1
        problems = self.answers.problems(loaded)
        if problems:
            self.logger.info("The answer for %s has %d problems.", ticket, len(problems))
            print("\n".join(problems))
            return 1
        try:
            graph = self.writer.write(self.root, ticket, loaded)
        except SEPlanError as error:
            self.logger.info("The plan of %s cannot be written (%s).", ticket, type(error).__name__)
            print(f"The plan cannot be written: {error}")
            return 1
        waves, widest = self.waves.widths(graph)
        print(json.dumps({"tasks": len(graph), "waves": waves, "widest": widest}))
        return 0

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Run ``render``, ``check``, ``outline`` or ``task`` on the ``PLAN.md`` of the ticket named.

        Args:
            argv (List[str]): ``<command> --ticket <ID>`` with ``--id``, ``--part`` or ``--answer``.

        Returns:
            int: 0 when done, 1 when the plan cannot be read, its view is out of date or the task is unknown.
        """
        parser = self._parser()
        arguments = parser.parse_args(argv)
        if not self.TICKET_PATTERN.fullmatch(arguments.ticket):
            self.logger.info("Refused the ticket %r.", arguments.ticket)
            parser.error(f"Invalid ticket: {arguments.ticket!r}. Must look like T1.07.")
        if arguments.command == "task" and not arguments.id:
            self.logger.info("Refused the task command without --id.")
            parser.error("The task command needs --id, such as --id K07.")
        part = self._part(arguments.part)
        if arguments.part is not None and (arguments.command != "outline" or part is None):
            self.logger.info("Refused the part %r for %s.", arguments.part, arguments.command)
            parser.error(f"Invalid part: {arguments.part!r}. Must be I/N with 1 <= I <= N, for the outline command.")
        if arguments.command == "write":
            return self._write(arguments.ticket, arguments.answer)
        path = self.root / "docs" / "tickets" / arguments.ticket / "PLAN.md"
        relative = path.relative_to(self.root)
        try:
            text = path.read_text(encoding="utf-8")
            if arguments.command in ("outline", "task"):
                return self._show(self.reader.read_graph(text)[1], arguments.command, arguments.id, part)
            rendered = self.page.render(text)
        except (OSError, SEPlanError) as error:
            self.logger.info("The plan %s cannot be read (%s).", relative, type(error).__name__)
            print(f"{relative}: {error}")
            return 1
        if arguments.command == "check":
            if not self.page.same_view(text, rendered):
                self.logger.info("The view of %s is out of date.", relative)
                print(f"{relative}: the readable view is out of date. Run plan.py render --ticket {arguments.ticket}.")
                return 1
            return 0
        if rendered != text:
            path.write_text(rendered, encoding="utf-8")
            self.logger.info("Rendered %s.", relative)
        return 0
