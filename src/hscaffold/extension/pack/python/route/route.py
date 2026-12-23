from __future__ import annotations

# Standard library imports
import ast
from logging import Logger, getLogger
from operator import attrgetter
from typing import ClassVar, List, Optional, Tuple, Union

# First-party imports
from hscaffold.extension.pack.scanner import CodeItemScanner
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.enums import CodeItemKind


class PythonRouteScanner(CodeItemScanner):
    """Find the routes of a Python source file that serve a page, on its syntax tree.

    Attributes:
        KINDS (ClassVar[Tuple[CodeItemKind, ...]]): The kinds of item the scanner finds.
        EXTENSIONS (ClassVar[Tuple[str, ...]]): The file extensions the scanner reads, lower case.
        PAGE_CALLS (ClassVar[Tuple[str, ...]]): The last names of the calls that serve a page.
        PAGE_DECORATORS (ClassVar[Tuple[str, ...]]): The decorator names that can declare a page route.
        logger (Logger): The logger of the scanner.

    Notes:
        - The tree is read, never run: nothing of the scanned code is imported.
        - A page route answers ``GET``, with ``response_class=HTMLResponse`` or a page call in its body.
    """

    KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (CodeItemKind.ROUTE, CodeItemKind.SCREEN)
    EXTENSIONS: ClassVar[Tuple[str, ...]] = (".py",)
    PAGE_CALLS: ClassVar[Tuple[str, ...]] = ("TemplateResponse", "HTMLResponse", "render_template")
    PAGE_DECORATORS: ClassVar[Tuple[str, ...]] = ("get", "route")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the scanner.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _last_name(self, node: ast.expr) -> str:
        """Give the last name of a called or referred expression.

        Args:
            node (ast.expr): The expression, such as ``templates.TemplateResponse``.

        Returns:
            str: The last name (``TemplateResponse``), or an empty string when there is none.
        """
        if isinstance(node, ast.Attribute):
            return node.attr
        if isinstance(node, ast.Name):
            return node.id
        self.logger.debug("No last name for a %s.", type(node).__name__)
        return ""

    def _path_of(self, call: ast.Call) -> Optional[str]:
        """Read the literal path of a route decorator, its first argument or ``path=``.

        Args:
            call (ast.Call): The decorator call.

        Returns:
            Optional[str]: The path, or ``None`` when it is no string literal that is empty or starts with ``/``.
        """
        given = call.args[:1] or [keyword.value for keyword in call.keywords if keyword.arg == "path"]
        node = given[0] if given else None
        value = node.value if isinstance(node, ast.Constant) else None
        if isinstance(value, str) and (not value or value.startswith("/")):
            return value
        self.logger.debug("The decorator at line %d has no literal path.", call.lineno)
        return None

    def _answers_get(self, call: ast.Call) -> bool:
        """Tell whether a ``route`` decorator answers ``GET``.

        Args:
            call (ast.Call): The decorator call.

        Returns:
            bool: ``True`` when ``methods=`` is absent or is a literal that holds ``GET``.
        """
        for keyword in call.keywords:
            if keyword.arg != "methods":
                continue
            if not isinstance(keyword.value, (ast.List, ast.Tuple, ast.Set)):
                self.logger.debug("Skipped a route at line %d whose methods are no literal.", call.lineno)
                return False
            return any(
                isinstance(element, ast.Constant) and str(element.value).upper() == "GET"
                for element in keyword.value.elts
            )
        self.logger.debug("The route at line %d lists no method, so it answers GET.", call.lineno)
        return True

    def _calls_a_page(self, node: Union[ast.FunctionDef, ast.AsyncFunctionDef]) -> bool:
        """Tell whether the body of a function calls one of ``PAGE_CALLS``.

        Args:
            node (Union[ast.FunctionDef, ast.AsyncFunctionDef]): The function.

        Returns:
            bool: ``True`` when a call of the body is one of ``PAGE_CALLS``.
        """
        found = any(
            isinstance(inner, ast.Call) and self._last_name(inner.func) in self.PAGE_CALLS
            for statement in node.body
            for inner in ast.walk(statement)
        )
        self.logger.debug("The body of %s calls a page: %s.", node.name, found)
        return found

    def _function_items(self, node: Union[ast.FunctionDef, ast.AsyncFunctionDef], file: str) -> List[CodeItem]:
        """List the page routes of one function, each with its screen.

        Args:
            node (Union[ast.FunctionDef, ast.AsyncFunctionDef]): The function.
            file (str): The relative POSIX path of the file.

        Returns:
            List[CodeItem]: A route and a screen item per page route decorator, empty when there is none.
        """
        last = node.end_lineno or node.lineno
        items: List[CodeItem] = []
        for decorator in node.decorator_list:
            if not isinstance(decorator, ast.Call) or not isinstance(decorator.func, ast.Attribute):
                continue
            verb = decorator.func.attr
            if verb not in self.PAGE_DECORATORS or (verb == "route" and not self._answers_get(decorator)):
                continue
            path = self._path_of(decorator)
            if path is None:
                continue
            html = any(
                keyword.arg == "response_class" and self._last_name(keyword.value) == "HTMLResponse"
                for keyword in decorator.keywords
            )
            if not html and not self._calls_a_page(node):
                self.logger.debug("The route at line %d serves no page.", decorator.lineno)
                continue
            for kind, name in ((CodeItemKind.ROUTE, f"GET {path or '/'}"), (CodeItemKind.SCREEN, node.name)):
                items.append(CodeItem(kind=kind, name=name, file=file, line=decorator.lineno, last_line=last))
        return items

    ############################
    # Publicly Exposed Methods #
    ############################

    def items_of(self, path: str, source: str) -> List[CodeItem]:
        """Find the page routes and screens of one file.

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
            self.logger.warning("Cannot parse %s: %s", file, type(error).__name__)
            reason = f"Cannot parse the file: {type(error).__name__}."
            return [CodeItem(kind=CodeItemKind.GAP, name=reason, file=file, line=1)]
        items: List[CodeItem] = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                items.extend(self._function_items(node, file))
        items.sort(key=attrgetter("line", "kind.value", "name"))
        self.logger.info("Found %d page route items in %s.", len(items), file)
        return items
