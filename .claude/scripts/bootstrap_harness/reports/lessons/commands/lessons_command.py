from __future__ import annotations

# Standard library imports
import argparse
import dataclasses
import datetime
import fcntl
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.reports.lessons.lessons_checker import LessonsChecker
from bootstrap_harness.reports.lessons.lessons_page import LessonsPage
from bootstrap_harness.reports.lessons.models.enums import LessonStatus
from bootstrap_harness.reports.lessons.models.exceptions import SELessonsPageUnreadable, SELessonUnknown
from bootstrap_harness.reports.lessons.models.lesson import Lesson


class LessonsCommand(HarnessCommand):
    """The command ``lessons.py add|update|list|check|format``: the harness's lessons (TKT-22).

    Attributes:
        DESCRIPTION (str): What the command prints with ``--help``.
        OPEN (Tuple[LessonStatus, ...]): The statuses ``list --open`` shows.
        root (Path): The root of the repository.
        page (LessonsPage): Reads and writes the page.
        checker (LessonsChecker): Checks the page.
        logger (Logger): Logger instance.

    Notes:
        Usage, from the root:

        - ``add --title <t> --seen <s> --what <w> --cause <c> [--fix <f>] [--status <s>] [--test <path>]...
          [--rule TKT-<n>]... [--date YYYY-MM-DD]`` records a lesson the day it is met and prints its ID. A lesson
          with the same title is not recorded twice: its ID is printed and nothing changes (TKT-23).
        - ``update <ID> [--status <s>] [--fix <f>] [--test <path>]... [--rule TKT-<n>]...`` changes a lesson:
          ``--test`` and ``--rule`` are added to those it has.
        - **A lesson is closed only with its proof**: ``add`` or ``update`` with ``--status closed`` exits 1 and
          changes nothing unless the lesson has a fix, an existing test and a rule whose enforcers list that test.
        - ``list [--open]`` prints one line per lesson, ``ID<TAB>status<TAB>title``: with ``--open``, only those
          still open or worked around, which the efficiency report of each phase ranks (TKT-30).
        - ``check`` prints one line per problem and exits 1 when there is one. CI runs it through the repository's
          tests.
        - ``format`` writes the page back in its shape.
        - The statuses are ``open``, ``worked-around``, ``closed`` and ``by-design``.
    """

    DESCRIPTION: ClassVar[str] = "Record, change, list and check the harness's lessons (docs/tickets/LESSONS.md)."
    OPEN: ClassVar[Tuple[LessonStatus, ...]] = (LessonStatus.OPEN, LessonStatus.WORKED_AROUND)

    def __init__(self, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            root (Optional[Path]): The root of the repository. Defaults to the one that holds the harness.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.root = root if root else self.REPOSITORY
        self.page = LessonsPage(self.logger)
        self.checker = LessonsChecker(self.root, self.page, self.logger)

    ############################
    # Internal Helpers Methods #
    ############################

    def _parser(self) -> argparse.ArgumentParser:
        """Build the parser of the command's arguments.

        Returns:
            argparse.ArgumentParser: The parser, one sub-command per action.
        """
        self.logger.debug("Building the parser of lessons.py.")
        parser = argparse.ArgumentParser(prog="lessons.py", description=self.DESCRIPTION)
        actions = parser.add_subparsers(dest="action", required=True)
        statuses = [status.value for status in LessonStatus]
        add = actions.add_parser("add", help="record a lesson")
        for name in ("--title", "--seen", "--what", "--cause"):
            add.add_argument(name, required=True)
        add.add_argument("--fix", default="")
        add.add_argument("--status", choices=statuses, default=LessonStatus.OPEN.value)
        add.add_argument("--date", default=datetime.date.today().isoformat())
        update = actions.add_parser("update", help="change a lesson")
        update.add_argument("ident")
        update.add_argument("--status", choices=statuses)
        update.add_argument("--fix")
        for action in (add, update):
            action.add_argument("--test", action="append", default=[])
            action.add_argument("--rule", action="append", default=[])
        listing = actions.add_parser("list", help="list the lessons")
        listing.add_argument("--open", action="store_true")
        actions.add_parser("check", help="check the page and the lessons the harness cites")
        actions.add_parser("format", help="write the page back in its shape")
        return parser

    def _find(self, lessons: List[Lesson], ident: str) -> Lesson:
        """Find a lesson by its ID.

        Args:
            lessons (List[Lesson]): The lessons of the page.
            ident (str): The ID, ``L-<nn>``.

        Returns:
            Lesson: The lesson.

        Raises:
            SELessonUnknown: When no lesson has that ID.
        """
        for lesson in lessons:
            if lesson.ident == ident.strip().upper() or f"L-{lesson.number}" == ident.strip().upper():
                return lesson
        self.logger.error("No lesson %s.", ident)
        raise SELessonUnknown(f"No lesson {ident} in {self.checker.PAGE}.")

    def _save(self, lessons: List[Lesson], lesson: Lesson) -> int:
        """Write a new or changed lesson, unless it is closed without its proof.

        Args:
            lessons (List[Lesson]): The other lessons of the page.
            lesson (Lesson): The lesson to write.

        Returns:
            int: 0 when written, 1 when refused.
        """
        problems = self.checker.proof_problems(lesson)
        if problems:
            self.logger.info("Refused to close %s without its proof.", lesson.ident)
            print("\n".join(problems))
            return 1
        self.page.write(self.root / self.checker.PAGE, [*lessons, lesson])
        print(lesson.ident)
        return 0

    def _add(self, arguments: argparse.Namespace, lessons: List[Lesson]) -> int:
        """Record a lesson, unless one has the same title.

        Args:
            arguments (argparse.Namespace): The parsed arguments.
            lessons (List[Lesson]): The lessons of the page.

        Returns:
            int: 0 when recorded or already there, 1 when refused.
        """
        title = " ".join(arguments.title.split())
        if "|" in title:
            self.logger.info("Refused a title with a vertical bar.")
            print("A lesson's title holds no '|': it is a cell of the summary.")
            return 1
        for lesson in lessons:
            if lesson.title == title:
                self.logger.info("%s already records this lesson.", lesson.ident)
                print(lesson.ident)
                return 0
        lesson = Lesson(
            number=max((lesson.number for lesson in lessons), default=0) + 1,
            title=title,
            date=arguments.date,
            status=LessonStatus(arguments.status),
            seen=arguments.seen,
            what=arguments.what,
            cause=arguments.cause,
            fix=arguments.fix,
            tests=tuple(dict.fromkeys(arguments.test)),
            rules=tuple(dict.fromkeys(rule.upper() for rule in arguments.rule)),
        )
        return self._save(lessons, lesson)

    def _update(self, arguments: argparse.Namespace, lessons: List[Lesson]) -> int:
        """Change a lesson.

        Args:
            arguments (argparse.Namespace): The parsed arguments.
            lessons (List[Lesson]): The lessons of the page.

        Returns:
            int: 0 when changed, 1 when refused.
        """
        lesson = self._find(lessons, arguments.ident)
        self.logger.info("Updating the lesson %s.", arguments.ident)
        changed = dataclasses.replace(
            lesson,
            status=LessonStatus(arguments.status) if arguments.status else lesson.status,
            fix=arguments.fix if arguments.fix is not None else lesson.fix,
            tests=tuple(dict.fromkeys([*lesson.tests, *arguments.test])),
            rules=tuple(dict.fromkeys([*lesson.rules, *(rule.upper() for rule in arguments.rule)])),
        )
        return self._save([other for other in lessons if other.number != lesson.number], changed)

    def _write_action(self, arguments: argparse.Namespace) -> int:
        """Run an action that writes the page, holding its lock.

        Args:
            arguments (argparse.Namespace): The parsed arguments.

        Returns:
            int: The action's exit code.

        Notes:
            Two sessions may record a lesson at once: the page is locked from its read to its write, so that
            neither loses the other's lesson.
        """
        self.logger.debug("Locking the lessons page for the action %s.", arguments.action)
        path = self.root / self.checker.PAGE
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a+", encoding="utf-8") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            lessons = self.page.read(path) if path.stat().st_size else []
            match arguments.action:
                case "add":
                    return self._add(arguments, lessons)
                case "update":
                    return self._update(arguments, lessons)
                case _:
                    self.page.write(path, lessons)
                    return 0

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Run the action the arguments name.

        Args:
            argv (List[str]): ``add``, ``update``, ``list``, ``check`` or ``format``, then its options.

        Returns:
            int: 0 when done, 1 when refused or when ``check`` found problems, 2 when the arguments are wrong.
        """
        try:
            arguments = self._parser().parse_args(argv)
        except SystemExit as error:
            self.logger.info("Refused the arguments of lessons.py.")
            return int(error.code or 0)
        try:
            match arguments.action:
                case "check":
                    problems = self.checker.check()
                    if problems:
                        print("\n".join(problems))
                    return 1 if problems else 0
                case "list":
                    for lesson in self.page.read(self.root / self.checker.PAGE):
                        if not arguments.open or lesson.status in self.OPEN:
                            print(f"{lesson.ident}\t{self.page.STATUS_LABELS[lesson.status]}\t{lesson.title}")
                    return 0
                case _:
                    return self._write_action(arguments)
        except (SELessonsPageUnreadable, SELessonUnknown) as error:
            self.logger.info("lessons.py %s refused: %s", arguments.action, type(error).__name__)
            print(error)
            return 1
