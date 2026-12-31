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
        OUTLINE_KEY_ORDER (Tuple[str, ...]): The fields every task of ``outline`` opens with, in this order.
        PART_PATTERN (re.Pattern[str]): A part of the outline, such as ``2/3``.
        PART_SIZE_CHARS_MAX (int): The most characters a part of the outline holds, but a task larger alone.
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
        done-whens and interfaces, ``outline --parts`` the number of its parts and ``outline --part I/N`` the I-th
        of them; ``task --id K07`` prints the brief and done-when of one task; ``write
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
        - **Every task of the outline prints its keys in one order (TKT-7, L-215)**: ``OUTLINE_KEY_ORDER`` first,
          ``wave`` before the long ``depends_on`` and ``files``, then any other key in plan order. In T9.28 the
          haiku runner of part 1/2 dropped the ``wave`` of K14 at two runs in a row, the one task whose keys came in
          another order, ``wave`` after ``depends_on``; once the plan's keys were in one order, the waves ran.
        - **The outline stays under the runner's 30,000-character limit (TKT-7)**: each task's ``files`` are grouped by
          folder (``{"src/a/": ["x.py", "y.py"]}``) and the JSON is compact. ``ticket-run.js`` expands them again.
        - **``--part I/N`` prints only the I-th part of the outline, in plan order (TKT-7).** A haiku runner does not
          relay a 28.6 KB line word for word: T1.44's 83 tasks stopped its run three times at the gate. The run reads
          the outline in parts, each in its own runner call, and joins them.
        - **The parts are cut by size, never by task count (TKT-7)**: greedy in plan order, a new part as soon as the
          next task would take the part past ``PART_SIZE_CHARS_MAX``, and a task larger than that alone in its part.
          Three parts by count grew with the plan: T7.05's 117 tasks gave 22.5 KB, 25.9 KB and 29.0 KB, the runners
          of the last two summed them up, and the run stopped; eight parts by count still left one of 14.3 KB, as
          tasks differ in size. 8,000 characters stays well under every part a runner relayed whole.
        - ``--parts`` prints only the number of parts, which the run gate reads; ``--part I/N`` with ``I`` past that
          number prints ``[]``, and ``N`` below it is refused (exit 1), as the parts asked for would leave tasks out.
        - A worker loses nothing: a task's interface is already inside its brief (``check_plan.py`` refuses a plan
          whose brief lacks it, LV-P0-03), and ``task`` prints that brief.
    """

    DESCRIPTION: ClassVar[str] = "Render the task graph of a PLAN.md for people."
    COMMANDS: ClassVar[Tuple[str, ...]] = ("render", "check", "outline", "task", "write")
    TICKET_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"T\d{1,2}\.\d{2}")
    OUTLINE_LEFT_OUT: ClassVar[Tuple[str, ...]] = ("brief", "done_when", "interface")
    OUTLINE_KEY_ORDER: ClassVar[Tuple[str, ...]] = ("id", "title", "agent", "wave", "depends_on", "files")
    PART_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"([1-9]\d*)/([1-9]\d*)")
    PART_SIZE_CHARS_MAX: ClassVar[int] = 8_000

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
        parser.add_argument("--part", help="The part I/N of the outline to print, such as 2/3.")
        parser.add_argument("--parts", action="store_true", help="Print only the number of parts of the outline.")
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

    def _text(self, entries: List[JsonTypes.Object]) -> str:
        """Return the compact JSON of some entries of the outline, as ``outline`` prints them.

        Args:
            entries (List[JsonTypes.Object]): The entries.

        Returns:
            str: The JSON, on one line.
        """
        return json.dumps(entries, ensure_ascii=False, separators=(",", ":"))

    def _outline(self, graph: List[JsonTypes.Object]) -> List[JsonTypes.Object]:
        """Return the outline of the graph: each task without its long texts, its files grouped by folder.

        Args:
            graph (List[JsonTypes.Object]): The tasks.

        Returns:
            List[JsonTypes.Object]: The entries of the outline, in plan order, each with its keys in one order.
        """
        outline: List[JsonTypes.Object] = []
        for task in graph:
            kept = {key: value for key, value in task.items() if key not in self.OUTLINE_LEFT_OUT}
            first = {key: kept[key] for key in self.OUTLINE_KEY_ORDER if key in kept}
            outline.append({**first, **{key: value for key, value in kept.items() if key not in first}})
        for entry in outline:
            files = entry.get("files")
            if isinstance(files, list):
                entry["files"] = cast(JsonTypes.Value, self._group_files(files))
        self.logger.debug("Outlined %d tasks.", len(outline))
        return outline

    def _parts(self, outline: List[JsonTypes.Object]) -> List[List[JsonTypes.Object]]:
        """Cut the outline into parts of at most ``PART_SIZE_CHARS_MAX`` characters each, in plan order.

        Args:
            outline (List[JsonTypes.Object]): The entries of the outline.

        Returns:
            List[List[JsonTypes.Object]]: The parts, at least one, each joined as ``outline`` prints it.

        Notes:
            - A part's size is its JSON's: ``[``, ``]`` and a comma between two entries.
            - A task whose entry alone passes the bound gets a part of its own: it is never cut.
        """
        parts: List[List[JsonTypes.Object]] = [[]]
        size_chars = len(self._text([]))
        for entry in outline:
            entry_chars = len(self._text([entry])) - len(self._text([]))
            if parts[-1] and size_chars + 1 + entry_chars > self.PART_SIZE_CHARS_MAX:
                parts.append([])
                size_chars = len(self._text([]))
            size_chars += entry_chars + (1 if parts[-1] else 0)
            parts[-1].append(entry)
        self.logger.debug("Cut %d tasks into %d parts.", len(outline), len(parts))
        return parts

    def _print_outline(self, graph: List[JsonTypes.Object], part: Optional[Tuple[int, int]], counting: bool) -> int:
        """Print the outline of the graph, the number of its parts, or one part of it.

        Args:
            graph (List[JsonTypes.Object]): The tasks.
            part (Optional[Tuple[int, int]]): The part I of N to print, or None for all of it.
            counting (bool): Print only the number of parts.

        Returns:
            int: 0 when printed, 1 when ``N`` is below the number of parts.
        """
        outline = self._outline(graph)
        if not counting and part is None:
            print(self._text(outline))
            return 0
        parts = self._parts(outline)
        if counting:
            self.logger.info("The outline of %d tasks has %d parts.", len(graph), len(parts))
            print(len(parts))
            return 0
        index, count = cast(Tuple[int, int], part)
        if count < len(parts):
            self.logger.info("Refused %d parts of an outline of %d.", count, len(parts))
            print(
                f"The outline has {len(parts)} parts, not {count}. "  # noqa: E501
                "Read their number with plan.py outline --parts first."
            )
            return 1
        shown = parts[index - 1] if index <= len(parts) else []
        self.logger.debug("Outline part %d of %d: %d of %d tasks.", index, count, len(shown), len(graph))
        print(self._text(shown))
        return 0

    def _show(self, graph: List[JsonTypes.Object], task_id: Optional[str]) -> int:
        """Print the brief and done-when of one task.

        Args:
            graph (List[JsonTypes.Object]): The tasks.
            task_id (Optional[str]): The task.

        Returns:
            int: 0 when printed, 1 for an unknown task.
        """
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
            argv (List[str]): ``<command> --ticket <ID>`` with ``--id``, ``--part``, ``--parts`` or ``--answer``.

        Returns:
            int: 0 when done, 1 when the plan cannot be read, its view is out of date, the task is unknown or the
            parts asked for are fewer than the outline has.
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
        if arguments.parts and (arguments.command != "outline" or arguments.part is not None):
            self.logger.info("Refused --parts for %s.", arguments.command)
            parser.error("Invalid --parts. Must be given alone, for the outline command.")
        if arguments.command == "write":
            return self._write(arguments.ticket, arguments.answer)
        path = self.root / "docs" / "tickets" / arguments.ticket / "PLAN.md"
        relative = path.relative_to(self.root)
        try:
            text = path.read_text(encoding="utf-8")
            if arguments.command == "outline":
                return self._print_outline(self.reader.read_graph(text)[1], part, arguments.parts)
            if arguments.command == "task":
                return self._show(self.reader.read_graph(text)[1], arguments.id)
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
