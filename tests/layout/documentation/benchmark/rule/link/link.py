from __future__ import annotations

# Standard library imports
import re
import subprocess
from pathlib import Path
from typing import ClassVar, List, Tuple

# Third-party imports
from pathspec.gitignore import GitIgnoreSpec

# First-party imports
from tests.layout.documentation.benchmark.rule.prose.prose import HandProse


class PrivateLink:
    """The rule that the page links no file a reader cannot open (REQ-T11-10, D64).

    Attributes:
        PRIVATE (ClassVar[Tuple[str, ...]]): The private pages, from the root of the repository.
        TARGET (ClassVar[str]): The pattern of the target of a link or image, inline or by reference.
        SKIPPED (ClassVar[Tuple[str, ...]]): The starts of the targets that are no file.
        root (Path): The root of the repository.
    """

    PRIVATE: ClassVar[Tuple[str, ...]] = ("docs/BENCHMARK.md", "docs/INTERVIEW.md", "docs/PAID-QUOTAS.md")
    TARGET: ClassVar[str] = r"(?m)(?:\]\(\s*|^ {0,3}\[[^\]^\n]+\]:[ \t]*)(?:<([^>\n]*)>|([^)\s]+))"
    SKIPPED: ClassVar[Tuple[str, ...]] = ("http://", "https://", "mailto:", "#")

    def __init__(self, root: Path) -> None:
        """Keep the root of the repository.

        Args:
            root (Path): The root of the repository.
        """
        self.root = root.resolve()

    ############################
    # Internal Helpers Methods #
    ############################

    def _resolve(self, page: Path, target: str) -> Path:
        """Resolve a target from the folder of its page.

        Args:
            page (Path): The page.
            target (str): The target, its fragment included.

        Returns:
            Path: The absolute path.
        """
        return (page.parent / target.split("#", 1)[0]).resolve()

    def _closed(self, path: Path) -> bool:
        """Tell whether a reader cannot open a path.

        Args:
            path (Path): The resolved path.

        Returns:
            bool: True when it is missing, outside the root, private or ignored.
        """
        if not path.exists() or not path.is_relative_to(self.root):
            return True
        return path.relative_to(self.root).as_posix() in self.PRIVATE or self.ignored(path)

    ############################
    # Publicly Exposed Methods #
    ############################

    def ignored(self, path: Path) -> bool:
        """Tell whether Git ignores a path.

        Args:
            path (Path): The path, under the root.

        Returns:
            bool: The answer of Git, or of ``.gitignore`` alone when the root is no Git tree.
        """
        if (self.root / ".git").exists():
            command = ["git", "check-ignore", "-q", str(path)]
            return subprocess.run(command, check=False, cwd=self.root).returncode == 0
        rules = self.root / ".gitignore"
        if not rules.is_file() or not path.resolve().is_relative_to(self.root):
            return False
        with open(rules, encoding="utf-8") as handle:
            spec = GitIgnoreSpec.from_lines(handle.read().splitlines())
        suffix = "/" if path.is_dir() else ""
        return spec.match_file(path.resolve().relative_to(self.root).as_posix() + suffix)

    def private(self, page: Path, text: str) -> List[str]:
        """List the targets and names of a page that a reader cannot open.

        Args:
            page (Path): The page.
            text (str): Its text.

        Returns:
            List[str]: The targets as written, in text order, then the private pages the text names, each once.
        """
        prose = re.sub(HandProse.FENCE, "", text)
        targets = (match.group(1) or match.group(2) or "" for match in re.finditer(self.TARGET, prose))
        problems = list(
            dict.fromkeys(
                target
                for target in targets
                if target and not target.startswith(self.SKIPPED) and self._closed(self._resolve(page, target))
            )
        )
        reported = [self._resolve(page, target) for target in problems]
        return problems + [
            name for name in self.PRIVATE if name in text and name not in problems and self.root / name not in reported
        ]
