from __future__ import annotations

# Standard library imports
import posixpath
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.order.task_order import TaskOrder


class PlanGraph:
    """The check of the task graph of one ``PLAN.md``: its tasks, their fields, dependencies and waves (TKT-3, TKT-4).

    Attributes:
        TASK_ID_PATTERN (re.Pattern[str]): A task ID, ``K`` and two or more digits, such as ``K01`` or ``K100``.
        TEXT_FIELDS (Tuple[str, ...]): The fields every task writes as a non-empty text.
        AGENTS (Tuple[str, ...]): The agents a task may be given.
        IMPLEMENTERS (Tuple[str, ...]): The agents that write code, each after the tests of a test-writer.
        TEST_AGENT (str): The agent that writes the tests, in the first wave.
        ODD_SEGMENTS (Tuple[str, ...]): The segments a normalised path never holds: empty (``//``), ``.`` and ``..``.
        order (TaskOrder): The order of the task IDs, ``K99`` before ``K100``.
        logger (Logger): Logger instance.

    Notes:
        - Tests come first (TKT-4): a test-writer task is in wave 1, and every implementer depends, directly or not,
          on a test-writer task.
        - **Within a wave, a file belongs to one task only**, so that the hand-offs of a wave never conflict.
        - **Each ``files`` entry is a normalised path from the repository root** (L-149): no ``.`` or ``..`` segment,
          no ``//``, no leading ``/`` or ``./`` and no backslash, a folder's trailing ``/`` allowed. Two spellings of
          one file would escape the one owner per wave, the start rule's file locks and the run gate's paths, which
          refused T8.05's approved plan for ``src/hscaffold/model/module/qa/../../../module/qa/...``.
        - A task is a JSON object read from the plan, so its fields are checked for their type before use.
        - **A task ID is ``K`` and two or more digits** (``K01`` to ``K99``, then ``K100``...), so that a plan can grow
          past 99 tasks, as T7.05's did on 2026-12-23. ``K1``, ``K``, ``k01`` and ``T01`` are refused.
    """

    TASK_ID_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"^K\d{2,}$")
    TEXT_FIELDS: ClassVar[Tuple[str, ...]] = ("title", "brief", "done_when")
    AGENTS: ClassVar[Tuple[str, ...]] = ("test-writer", "implementer", "frontend-implementer", "doc-writer")
    IMPLEMENTERS: ClassVar[Tuple[str, ...]] = ("implementer", "frontend-implementer")
    TEST_AGENT: ClassVar[str] = "test-writer"
    ODD_SEGMENTS: ClassVar[Tuple[str, ...]] = ("", ".", "..")

    def __init__(self, order: Optional[TaskOrder] = None, logger: Optional[Logger] = None) -> None:
        """Create the check of a task graph.

        Args:
            order (Optional[TaskOrder]): The order of the task IDs. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.order = order if order else TaskOrder()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_wave(self, value: JsonTypes.Value) -> bool:
        """Tell whether a value is a wave number: an integer of 1 or more, booleans refused.

        Args:
            value (JsonTypes.Value): The value of a task's ``wave``.

        Returns:
            bool: ``True`` for a valid wave.
        """
        return isinstance(value, int) and not isinstance(value, bool) and value >= 1

    def _check_path(self, path: str, label: str) -> List[str]:
        """Check that one ``files`` entry is a normalised path from the repository root.

        Args:
            path (str): The entry.
            label (str): How the problem names the task.

        Returns:
            List[str]: The problem found, with the normal form when there is one, or nothing.

        Notes:
            - A folder's trailing ``/`` is kept (``src/hscaffold/pack/.graphify/``): only the segments before it count.
            - The normal form is the path with its backslashes turned to ``/`` and its segments resolved; an absolute
              path, or one that leaves the repository, has none.
        """
        segments = (path[:-1] if path.endswith("/") else path).split("/")
        if "\\" not in path and not any(segment in self.ODD_SEGMENTS for segment in segments):
            return []
        slashed = path.replace("\\", "/")
        normal = posixpath.normpath(slashed) + ("/" if slashed.endswith("/") else "")
        self.logger.debug("Task %s lists a path not in normal form: %r.", label, path)
        problem = (
            f"task {label}: files entry {path!r} is not a normalised path from the repository root "
            "(no '.', '..' or empty segment, no leading '/' or './', no backslash)"
        )
        if slashed.startswith("/") or normal.split("/")[0] in self.ODD_SEGMENTS:
            return [f"{problem}: write it from the repository root."]
        return [f"{problem}: write {normal!r}."]

    def _check_fields(self, task: JsonTypes.Object, label: str, known: Set[str]) -> List[str]:
        """Check the fields of one task.

        Args:
            task (JsonTypes.Object): The task.
            label (str): How the problems name the task.
            known (Set[str]): The IDs of every task of the plan.

        Returns:
            List[str]: The problems found.
        """
        problems: List[str] = []
        for key in self.TEXT_FIELDS:
            value = task.get(key)
            if not isinstance(value, str) or not value.strip():
                problems.append(f"task {label}: missing or empty {key}: {value!r}.")
        agent = task.get("agent")
        if agent not in self.AGENTS:
            problems.append(f"task {label}: unknown agent: {agent!r}.")
        deps = task.get("depends_on")
        if not isinstance(deps, list):
            problems.append(f"task {label}: depends_on must be a list: {deps!r}.")
        else:
            for dep in deps:
                if not isinstance(dep, str) or dep not in known:
                    problems.append(f"task {label}: unknown dependency: {dep!r}.")
        files = task.get("files")
        if not isinstance(files, list) or not files or not all(isinstance(f, str) and f for f in files):
            problems.append(f"task {label}: files must be a non-empty list of strings: {files!r}.")
        else:
            for path in files:
                problems.extend(self._check_path(str(path), label))
        wave = task.get("wave")
        if not self._is_wave(wave):
            problems.append(f"task {label}: wave must be an integer of 1 or more: {wave!r}.")
        self.logger.debug("Checked the fields of task %s: %d problems.", label, len(problems))
        return problems

    def _find_cycle(self, graph: Dict[str, List[str]]) -> List[str]:
        """Return the IDs of the tasks that sit on a cycle.

        Args:
            graph (Dict[str, List[str]]): The dependencies of each task.

        Returns:
            List[str]: The IDs on a cycle, in their order, or nothing.
        """
        on_cycle: Set[str] = set()
        for start, first in graph.items():
            stack = [(start, iter(first))]
            path = [start]
            while stack:
                children = stack[-1][1]
                child = next(children, None)
                if child is None:
                    stack.pop()
                    path.pop()
                elif child in path:
                    on_cycle.update(path[path.index(child) :])
                elif child in graph:
                    stack.append((child, iter(graph[child])))
                    path.append(child)
        self.logger.debug("Searched %d tasks for a cycle: %d on one.", len(graph), len(on_cycle))
        return sorted(on_cycle, key=self.order.key)

    def _ancestors(self, task_id: str, graph: Dict[str, List[str]]) -> Set[str]:
        """Return every transitive dependency of a task.

        Args:
            task_id (str): The task.
            graph (Dict[str, List[str]]): The dependencies of each task.

        Returns:
            Set[str]: The IDs of the tasks it depends on, directly or not.
        """
        seen: Set[str] = set()
        todo = list(graph.get(task_id, []))
        while todo:
            current = todo.pop()
            if current not in seen:
                seen.add(current)
                todo.extend(graph.get(current, []))
        self.logger.debug("Task %s has %d ancestors.", task_id, len(seen))
        return seen

    def _check_ids(self, tasks: List[JsonTypes.Object]) -> Tuple[List[str], List[str]]:
        """Check the ID of every task.

        Args:
            tasks (List[JsonTypes.Object]): The tasks of the plan.

        Returns:
            Tuple[List[str], List[str]]: The valid IDs once each, in order, and the problems found.
        """
        problems: List[str] = []
        ids: List[str] = []
        for task in tasks:
            task_id = task.get("id")
            if not isinstance(task_id, str) or not self.TASK_ID_PATTERN.match(task_id):
                problems.append(f"task id must match K followed by two or more digits: {task_id!r}.")
            elif task_id in ids:
                problems.append(f"duplicate task id: {task_id!r}.")
            else:
                ids.append(task_id)
        self.logger.debug("Checked %d task ids: %d problems.", len(tasks), len(problems))
        return ids, problems

    def _check_shared_files(self, valid: List[JsonTypes.Object], waves: Dict[str, int]) -> List[str]:
        """Check that no two tasks of one wave change the same file.

        Args:
            valid (List[JsonTypes.Object]): The tasks with a valid ID.
            waves (Dict[str, int]): The wave of each task that has a valid one.

        Returns:
            List[str]: The problems found.
        """
        problems: List[str] = []
        owners: Dict[Tuple[int, str], str] = {}
        for task in valid:
            task_id = str(task["id"])
            files = task.get("files")
            if task_id not in waves or not isinstance(files, list):
                continue
            for path in files:
                if not isinstance(path, str):
                    continue
                key = (waves[task_id], path)
                if key in owners and owners[key] != task_id:
                    problems.append(f"tasks {owners[key]} and {task_id} share {path!r} in wave {waves[task_id]}.")
                else:
                    owners[key] = task_id
        self.logger.debug("Checked the files of %d tasks: %d problems.", len(valid), len(problems))
        return problems

    def _check_width(self, waves: Dict[str, int], min_parallel: int) -> List[str]:
        """Check that the widest wave holds the number of tasks required.

        Args:
            waves (Dict[str, int]): The wave of each task that has a valid one.
            min_parallel (int): The number of tasks the widest wave must hold.

        Returns:
            List[str]: The problem found, or nothing.
        """
        self.logger.debug("Checking the width of %d waved tasks against %d.", len(waves), min_parallel)
        if waves:
            counts: Dict[int, int] = {}
            for wave in waves.values():
                counts[wave] = counts.get(wave, 0) + 1
            widest = max(counts.values())
            if widest < min_parallel:
                return [f"the widest wave holds {widest} tasks, fewer than the {min_parallel} required."]
        elif min_parallel > 1:
            return [f"no wave holds the {min_parallel} tasks required."]
        return []

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_graph(self, tasks: List[JsonTypes.Object], min_parallel: int) -> List[str]:
        """Check the plan as a whole.

        Args:
            tasks (List[JsonTypes.Object]): The tasks of the json block of ``PLAN.md``.
            min_parallel (int): The number of tasks the widest wave must hold.

        Returns:
            List[str]: The problems found, in the order of the checks.
        """
        ids, problems = self._check_ids(tasks)
        known = set(ids)
        for task in tasks:
            task_id = task.get("id")
            label = repr(task_id) if not isinstance(task_id, str) else task_id
            problems.extend(self._check_fields(task, label, known))
        valid = [t for t in tasks if isinstance(t.get("id"), str) and t["id"] in known]
        graph: Dict[str, List[str]] = {}
        agents: JsonTypes.Object = {}
        waves: Dict[str, int] = {}
        for task in valid:
            task_id = str(task["id"])
            deps = task.get("depends_on")
            graph[task_id] = [d for d in deps if isinstance(d, str) and d in known] if isinstance(deps, list) else []
            agents[task_id] = task.get("agent")
            wave = task.get("wave")
            if isinstance(wave, int) and self._is_wave(wave):
                waves[task_id] = wave
        for task_id in self._find_cycle(graph):
            problems.append(f"task {task_id}: depends_on forms a cycle.")
        for task_id, dependencies in graph.items():
            for dep in dependencies:
                if task_id in waves and dep in waves and waves[task_id] <= waves[dep]:
                    problems.append(f"task {task_id}: wave {waves[task_id]} is not after {dep} in wave {waves[dep]}.")
        problems.extend(self._check_shared_files(valid, waves))
        for task_id, agent in agents.items():
            if agent == self.TEST_AGENT and task_id in waves and waves[task_id] != 1:
                problems.append(f"task {task_id}: test-writer must be in wave 1, not {waves[task_id]}.")
            if agent in self.IMPLEMENTERS and not any(
                agents.get(a) == self.TEST_AGENT for a in self._ancestors(task_id, graph)
            ):
                problems.append(f"task {task_id}: {agent} has no test-writer among its dependencies.")
        problems.extend(self._check_width(waves, min_parallel))
        self.logger.debug("Checked a graph of %d tasks: %d problems.", len(tasks), len(problems))
        return problems
