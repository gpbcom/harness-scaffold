from __future__ import annotations

# Standard library imports
import ast
from logging import Logger, getLogger
from operator import attrgetter
from typing import ClassVar, Dict, List, Optional, Tuple, Union

# First-party imports
from hscaffold.extension.pack.python.route.route import PythonRouteScanner
from hscaffold.extension.pack.scanner import CodeItemScanner
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.enums import CodeItemKind


class PythonCodeItemScanner(CodeItemScanner):
    """Find the routes, screens, jobs, events and states of a Python source file, on its syntax tree.

    Attributes:
        KINDS (ClassVar[Tuple[CodeItemKind, ...]]): The kinds of item the scanner finds.
        EXTENSIONS (ClassVar[Tuple[str, ...]]): The file extensions the scanner reads, lower case.
        ROUTE_METHODS (ClassVar[Tuple[str, ...]]): The decorator names that declare a route of the same HTTP method.
        API_ROUTE (ClassVar[str]): The decorator name that declares a route with a list of methods.
        WEBSOCKET (ClassVar[str]): The decorator name that declares a WebSocket route.
        DEFAULT_METHOD (ClassVar[str]): The method of an ``api_route`` that lists none.
        ROUTER_CLASS (ClassVar[str]): The name of the class whose ``prefix`` is put before the paths.
        JOB_DECORATORS (ClassVar[Tuple[str, ...]]): The last names of the decorators that declare a job.
        EVENT_SUFFIX (ClassVar[str]): The end of the last name of a base that makes a class an event.
        STATE_SUFFIXES (ClassVar[Tuple[str, ...]]): The ends of the name of a state class.
        ENUM_BASES (ClassVar[Tuple[str, ...]]): The last names of the bases that make a class an enumeration.
        routes (PythonRouteScanner): The scanner of the page routes and their screens.
        logger (Logger): The logger of the scanner.

    Notes:
        - The tree is read, never run: nothing of the scanned code is imported.
        - The tree is walked once, then the nodes it gathered are turned into items.
        - The page routes and screens come from ``routes``, which reads the file a second time.
    """

    KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (
        CodeItemKind.EVENT,
        CodeItemKind.JOB,
        CodeItemKind.ROUTE,
        CodeItemKind.SCREEN,
        CodeItemKind.STATE,
    )
    EXTENSIONS: ClassVar[Tuple[str, ...]] = (".py",)
    ROUTE_METHODS: ClassVar[Tuple[str, ...]] = ("get", "post", "put", "patch", "delete", "options", "head")
    API_ROUTE: ClassVar[str] = "api_route"
    WEBSOCKET: ClassVar[str] = "websocket"
    DEFAULT_METHOD: ClassVar[str] = "GET"
    ROUTER_CLASS: ClassVar[str] = "APIRouter"
    JOB_DECORATORS: ClassVar[Tuple[str, ...]] = (
        "cron",
        "job",
        "periodic_task",
        "scheduled_job",
        "shared_task",
        "task",
    )
    EVENT_SUFFIX: ClassVar[str] = "Event"
    STATE_SUFFIXES: ClassVar[Tuple[str, ...]] = ("State", "Status")
    ENUM_BASES: ClassVar[Tuple[str, ...]] = ("Enum", "StrEnum", "IntEnum")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the scanner.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.routes = PythonRouteScanner()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _last_name(self, node: ast.expr) -> str:
        """Give the last name of a decorator or a base.

        Args:
            node (ast.expr): The expression, such as ``queue.task(1)`` or ``events.DomainEvent``.

        Returns:
            str: The last name (``task``, ``DomainEvent``), or an empty string when there is none.
        """
        if isinstance(node, ast.Call):
            return self._last_name(node.func)
        if isinstance(node, ast.Subscript):
            return self._last_name(node.value)
        if isinstance(node, ast.Attribute):
            return node.attr
        if isinstance(node, ast.Name):
            return node.id
        self.logger.debug("No last name for a %s.", type(node).__name__)
        return ""

    def _text_of(self, node: Optional[ast.expr]) -> Optional[str]:
        """Give the text of a string literal.

        Args:
            node (Optional[ast.expr]): The expression, or ``None``.

        Returns:
            Optional[str]: The text, or ``None`` when the expression is no string literal.
        """
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return node.value
        self.logger.debug("Not a string literal: %s.", type(node).__name__)
        return None

    def _argument(self, call: ast.Call, keyword: str) -> Optional[ast.expr]:
        """Find the first positional argument of a call, or else its keyword.

        Args:
            call (ast.Call): The call.
            keyword (str): The keyword that stands for the first argument.

        Returns:
            Optional[ast.expr]: The argument, or ``None`` when the call gives none.
        """
        if call.args:
            return call.args[0]
        for given in call.keywords:
            if given.arg == keyword:
                return given.value
        self.logger.debug("No %s argument in the call.", keyword)
        return None

    def _prefix_of(self, node: ast.Assign) -> Dict[str, str]:
        """Read the literal prefix of a router assigned to names.

        Args:
            node (ast.Assign): The assignment, such as ``router = APIRouter(prefix="/api")``.

        Returns:
            Dict[str, str]: The prefix of each assigned name, empty when the value is no router with a literal prefix.
        """
        value = node.value
        if not isinstance(value, ast.Call) or self._last_name(value.func) != self.ROUTER_CLASS:
            self.logger.debug("The assignment at line %d is no router.", node.lineno)
            return {}
        for given in value.keywords:
            text = self._text_of(given.value) if given.arg == "prefix" else None
            if text is not None:
                return {target.id: text for target in node.targets if isinstance(target, ast.Name)}
        return {}

    def _methods_of(self, call: ast.Call) -> List[str]:
        """Read the HTTP methods an ``api_route`` decorator lists.

        Args:
            call (ast.Call): The decorator call.

        Returns:
            List[str]: The upper-case methods, ``GET`` when the call lists none, none when the list is no literal.
        """
        for given in call.keywords:
            if given.arg != "methods":
                continue
            if not isinstance(given.value, (ast.List, ast.Tuple, ast.Set)):
                self.logger.debug("Skipped an api_route whose methods are no literal.")
                return []
            texts = [self._text_of(element) for element in given.value.elts]
            return [text.upper() for text in texts if text]
        return [self.DEFAULT_METHOD]

    def _route_names(self, decorator: ast.expr, prefixes: Dict[str, str]) -> List[str]:
        """Name the routes one decorator declares.

        Args:
            decorator (ast.expr): The decorator.
            prefixes (Dict[str, str]): The literal prefix of each router of the module.

        Returns:
            List[str]: The names, such as ``GET /api/items``, empty when the decorator is no route.
        """
        if not isinstance(decorator, ast.Call) or not isinstance(decorator.func, ast.Attribute):
            self.logger.debug("The decorator at line %d is no call of a method.", decorator.lineno)
            return []
        verb = decorator.func.attr
        if verb not in self.ROUTE_METHODS and verb not in (self.API_ROUTE, self.WEBSOCKET):
            return []
        path = self._text_of(self._argument(decorator, "path"))
        if path is None or (path and not path.startswith("/")):
            return []
        owner = decorator.func.value
        prefix = prefixes.get(owner.id, "") if isinstance(owner, ast.Name) else ""
        if verb == self.API_ROUTE:
            methods = self._methods_of(decorator)
        elif verb == self.WEBSOCKET:
            methods = ["WEBSOCKET"]
        else:
            methods = [verb.upper()]
        return [f"{method} {prefix}{path}" for method in methods]

    def _function_items(
        self,
        node: Union[ast.FunctionDef, ast.AsyncFunctionDef],
        file: str,
        prefixes: Dict[str, str],
    ) -> List[CodeItem]:
        """List the routes and jobs of one function.

        Args:
            node (Union[ast.FunctionDef, ast.AsyncFunctionDef]): The function.
            file (str): The relative POSIX path of the file.
            prefixes (Dict[str, str]): The literal prefix of each router of the module.

        Returns:
            List[CodeItem]: One item per route and per job decorator.
        """
        last = node.end_lineno or node.lineno
        items: List[CodeItem] = []
        self.logger.debug("Reading the %d decorators of %s.", len(node.decorator_list), node.name)
        for decorator in node.decorator_list:
            for name in self._route_names(decorator, prefixes):
                items.append(
                    CodeItem(kind=CodeItemKind.ROUTE, name=name, file=file, line=decorator.lineno, last_line=last)
                )
            if self._last_name(decorator) in self.JOB_DECORATORS:
                items.append(
                    CodeItem(kind=CodeItemKind.JOB, name=node.name, file=file, line=decorator.lineno, last_line=last)
                )
        return items

    def _state_items(self, node: ast.ClassDef, file: str) -> List[CodeItem]:
        """List the members of a state enumeration.

        Args:
            node (ast.ClassDef): The class.
            file (str): The relative POSIX path of the file.

        Returns:
            List[CodeItem]: One item per member, empty when the class is no state enumeration.
        """
        if not node.name.endswith(self.STATE_SUFFIXES):
            self.logger.debug("The class %s is no state class.", node.name)
            return []
        if not any(self._last_name(base) in self.ENUM_BASES for base in node.bases):
            return []
        items: List[CodeItem] = []
        for statement in node.body:
            names: List[str] = []
            if isinstance(statement, ast.Assign):
                names = [target.id for target in statement.targets if isinstance(target, ast.Name)]
            elif isinstance(statement, ast.AnnAssign) and statement.value is not None:
                names = [statement.target.id] if isinstance(statement.target, ast.Name) else []
            for member in names:
                if member.startswith("_"):
                    continue
                items.append(
                    CodeItem(
                        kind=CodeItemKind.STATE,
                        name=f"{node.name}.{member}",
                        file=file,
                        line=statement.lineno,
                        last_line=statement.end_lineno or statement.lineno,
                    )
                )
        return items

    def _class_items(self, node: ast.ClassDef, file: str) -> List[CodeItem]:
        """List the event and the states of one class.

        Args:
            node (ast.ClassDef): The class.
            file (str): The relative POSIX path of the file.

        Returns:
            List[CodeItem]: The event when a base ends with ``Event``, then the members of a state enumeration.
        """
        items: List[CodeItem] = []
        self.logger.debug("Reading the class %s.", node.name)
        if any(self._last_name(base).endswith(self.EVENT_SUFFIX) for base in node.bases):
            items.append(
                CodeItem(
                    kind=CodeItemKind.EVENT,
                    name=node.name,
                    file=file,
                    line=node.lineno,
                    last_line=node.end_lineno or node.lineno,
                )
            )
        items.extend(self._state_items(node, file))
        return items

    def _page_items(self, path: str, source: str, items: List[CodeItem]) -> List[CodeItem]:
        """List the page items of a file that the other items do not already hold.

        Args:
            path (str): The path of the file, relative to the project.
            source (str): The text of the file.
            items (List[CodeItem]): The items found so far.

        Returns:
            List[CodeItem]: The screens, and the routes whose decorator line has no route yet.

        Notes:
            - A route already found at the same line is the same decorator, and its name holds the router prefix.
        """
        lines = {item.line for item in items if item.kind == CodeItemKind.ROUTE}
        pages = [
            item
            for item in self.routes.items_of(path, source)
            if item.kind != CodeItemKind.ROUTE or item.line not in lines
        ]
        self.logger.debug("Added %d page items to %s.", len(pages), path)
        return pages

    ############################
    # Publicly Exposed Methods #
    ############################

    def items_of(self, path: str, source: str) -> List[CodeItem]:
        """Find the code items of one file.

        Args:
            path (str): The path of the file, relative to the project.
            source (str): The text of the file.

        Returns:
            List[CodeItem]: The items sorted by line, kind then name, or one gap if the file cannot be parsed.

        Notes:
            - A file that cannot be parsed is reported as a gap and logged at ``WARNING``, never raised.
            - A file that is not Python gives nothing.
        """
        file = path.replace("\\", "/")
        if not file.lower().endswith(self.EXTENSIONS):
            self.logger.debug("Skipped %s, which is no Python file.", file)
            return []
        try:
            tree = ast.parse(source.replace("\r\n", "\n"), filename=file)
        except (SyntaxError, ValueError, RecursionError) as error:
            line = error.lineno if isinstance(error, SyntaxError) and error.lineno else 1
            self.logger.warning("Cannot parse %s at line %d: %s", file, line, type(error).__name__)
            return [CodeItem(kind=CodeItemKind.GAP, name=file, file=file, line=line)]
        prefixes: Dict[str, str] = {}
        functions: List[Union[ast.FunctionDef, ast.AsyncFunctionDef]] = []
        classes: List[ast.ClassDef] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                prefixes.update(self._prefix_of(node))
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                functions.append(node)
            elif isinstance(node, ast.ClassDef):
                classes.append(node)
        items: List[CodeItem] = []
        for function in functions:
            items.extend(self._function_items(function, file, prefixes))
        for class_node in classes:
            items.extend(self._class_items(class_node, file))
        items.extend(self._page_items(path, source, items))
        items.sort(key=attrgetter("line", "kind.value", "name"))
        self.logger.info("Found %d code items in %s.", len(items), file)
        return items
