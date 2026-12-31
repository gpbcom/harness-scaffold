from __future__ import annotations

import re
import shutil
import sys
import sysconfig
from pathlib import Path
from typing import Callable, Dict, Iterator, List, Tuple

import pytest

from tests.e2e.init.terminal_session import TerminalSession

PROJECT_NAME = "demo-project"
SUMMARY_QUESTION = "Write these files?"

Starter = Callable[..., TerminalSession]
Answerer = Callable[[TerminalSession], None]
Initialiser = Callable[[Path], Tuple[int, str]]
TreeReader = Callable[[Path], Dict[str, bytes]]
TreeComparer = Callable[[Path, Path], None]


def number_of(session: TerminalSession, name: str) -> str:
    """Find the number a multiple-choice list shows for a name, in what the terminal printed last."""
    found = re.findall(rf"(\d+)\. \[.\] {re.escape(name)}\b", session.output, flags=re.IGNORECASE)
    assert found, f"No choice named {name} in:\n{session.output}"
    return found[-1]


@pytest.fixture(autouse=True)
def tools_are_installed() -> None:
    if not sys.platform.startswith("linux"):
        pytest.skip("The pseudo-terminal tests run on Linux only.")
    for executable in ("git", "uv"):
        if shutil.which(executable) is None:
            pytest.skip(f"{executable} is not installed on this machine.")


@pytest.fixture
def console_script() -> str:
    found = shutil.which("hscaffold", path=str(Path(sys.executable).parent))
    if found is None:
        found = shutil.which("hscaffold", path=sysconfig.get_path("scripts"))
    if found is None:
        pytest.skip("The console script hscaffold is not installed.")
    return found


@pytest.fixture
def home(tmp_path: Path) -> Path:
    return tmp_path / "home"


@pytest.fixture
def start(console_script: str, home: Path) -> Iterator[Starter]:
    sessions: List[TerminalSession] = []

    def starter(cwd: Path, *arguments: str) -> TerminalSession:
        session = TerminalSession([console_script, *arguments], cwd, home)
        sessions.append(session)
        return session

    yield starter
    for session in sessions:
        session.close()


@pytest.fixture
def answer_wizard() -> Answerer:
    """Answer each prompt of the wizard when it appears, up to the question of the summary, which is left open."""
    prompts: List[Tuple[str, Callable[[TerminalSession], str]]] = [
        ("Press Enter to start", lambda session: ""),
        ("Project name [", lambda session: PROJECT_NAME),
        ("One-line description [", lambda session: "A project set up by the end-to-end tests"),
        ("Which languages does the project use? (", lambda session: number_of(session, "python")),
        ("Toolchain (", lambda session: ""),
        ("Which Git host? (", lambda session: "plain"),
        ("Main branch [", lambda session: ""),
        ("Development branch [", lambda session: ""),
        ("Which project-management tool? (", lambda session: "none"),
        ("AI coding tools to use (", lambda session: number_of(session, "claude")),
        ("scope (", lambda session: "project"),
        ("Modules to switch on (", lambda session: ""),
        ("Does your company have a shared configuration?", lambda session: "n"),
        (SUMMARY_QUESTION, lambda session: ""),
    ]
    texts = [text for text, _ in prompts]

    def answer(session: TerminalSession) -> None:
        while True:
            index = session.expect_any(texts, timeout_s=120)
            text, reply = prompts[index]
            if text == SUMMARY_QUESTION:
                return
            session.send(reply(session))

    return answer


@pytest.fixture
def init_project(start: Starter, answer_wizard: Answerer) -> Initialiser:
    """Run a whole interactive init in a folder, confirming the summary, and give its exit code and output."""

    def initialise(folder: Path) -> Tuple[int, str]:
        session = start(folder, "init")
        answer_wizard(session)
        session.send("y")
        session.expect("Setup finished", timeout_s=900)
        code = session.wait()
        return code, session.output

    return initialise


@pytest.fixture
def tree_of() -> TreeReader:
    def read(folder: Path) -> Dict[str, bytes]:
        return {
            path.relative_to(folder).as_posix(): path.read_bytes()
            for path in sorted(folder.rglob("*"))
            if path.is_file() and path.relative_to(folder).parts[0] != ".git"
        }

    return read


@pytest.fixture
def assert_same_tree(tree_of: TreeReader) -> TreeComparer:
    def compare(expected: Path, actual: Path) -> None:
        first, second = tree_of(expected), tree_of(actual)
        assert sorted(first) == sorted(second)
        different = [name for name in first if first[name] != second[name]]
        assert not different, f"These files differ: {different}"

    return compare
