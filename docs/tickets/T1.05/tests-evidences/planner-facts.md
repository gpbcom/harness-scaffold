# 🧭 Planner facts: T1.05

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `9a47f96` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

- None: no other ticket is open or waiting to be merged.

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/adapters/README.md` | free |
| `src/hscaffold/adapters/ai/README.md` | free |
| `src/hscaffold/adapters/git/README.md` | free |
| `src/hscaffold/adapters/pm/README.md` | free |
| `src/hscaffold/models/README.md` | free |
| `src/hscaffold/modules/README.md` | free |
| `src/hscaffold/packs/README.md` | free |
| `uv.lock` | free |

The other 2 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/adapters/ai, tests/contracts). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T0.09

Commits on `origin/develop`: `c09de1e30` T0.09: the byte test of the console pins its line ending; `655f7ac03` T0.09: plain help under GitHub Actions; `6b2062449` T0.09: Terminal kit: theme, prompts, progress bars, plain and non-interactive output.

- `hscaffold.commands.hscaffold_command`: class `HscaffoldCommand`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `VERSION_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, probe: Optional[ModeProbe]=None, logger: Optional[Logger]=None) -> None`
  - `def application(self) -> typer.Typer`
  - `def main() -> None`
- `hscaffold.terminal.consoles.console`: class `TerminalConsole`
  - `RULE_MAX: ClassVar[int]`
  - `TABLE_WIDTH_COLS_MIN: ClassVar[int]`
  - `INPUT_MARKER: ClassVar[str]`
  - `RICH_RULE: ClassVar[str]`
  - `PLAIN_RULE: ClassVar[str]`
  - `def __init__(self, probe: Optional[ModeProbe]=None, theme: Optional[Theme]=None, wrapper: Optional[LineWrapper]=None, logger: Optional[Logger]=None) -> None`
  - `def renderer(self) -> Console`
  - `def write(self, text: str) -> None`
  - `def header(self, command: str, title: str) -> None`
  - `def line(self, kind: LineKind, text: str) -> None`
  - `def text(self, text: str, role: Optional[ThemeRole]=None) -> None`
  - `def table(self, rows: Sequence[Tuple[str, str]], headers: Tuple[str, str]) -> None`
  - `def read(self, question: str) -> Optional[str]`
- `hscaffold.terminal.exceptions`: re-exports `SETerminalError`, `SETerminalNonInteractiveError`, `SETerminalProgressError`, `SETerminalUnknownIconError`
- `hscaffold.terminal.exceptions.terminal_errors`: class `SETerminalError(SEError)`; class `SETerminalNonInteractiveError(SETerminalError)`; class `SETerminalProgressError(SETerminalError)`; class `SETerminalUnknownIconError(SETerminalError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.terminal.lines.line_wrapper`: class `LineWrapper`
  - `VARIATION_SELECTOR: ClassVar[str]`
  - `GLUE: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def cell_width(self, text: str) -> int`
  - `def wrap(self, text: str, width_cols: Optional[int], indent: int=0, keep: Optional[str]=None) -> List[str]`
- `hscaffold.terminal.modes.mode_probe`: class `ModeProbe`
  - `NO_COLOR_VARIABLE: ClassVar[str]`
  - `TERM_VARIABLE: ClassVar[str]`
  - `DUMB_TERM: ClassVar[str]`
  - `CI_VARIABLE: ClassVar[str]`
  - `COLUMNS_VARIABLE: ClassVar[str]`
  - `WIDTH_COLS_MIN: ClassVar[int]`
  - `RICH_MARKUP: ClassVar[Literal['rich']]`
  - `def __init__(self, environment: Optional[Mapping[str, str]]=None, stdout: Optional[TextIO]=None, stdin: Optional[TextIO]=None, plain: bool=False, non_interactive: bool=False, logger: Optional[Logger]=None) -> None`
  - `def out_stream(self) -> TextIO`
  - `def in_stream(self) -> TextIO`
  - `def encoding(self) -> str`
  - `def is_interactive(self) -> bool`
  - `def is_plain(self) -> bool`
  - `def width(self) -> Optional[int]`
  - `def help_markup(self) -> Optional[Literal['rich']]`
- `hscaffold.terminal.progress.enums`: class `StepState(StrEnum)`
- `hscaffold.terminal.progress.progress_tracker`: class `ProgressTracker`
  - `REFRESH_PER_SECOND: ClassVar[int]`
  - `TERMINAL_WIDTH_COLS_MIN: ClassVar[int]`
  - `BAR_WIDTH_COLS: ClassVar[int]`
  - `INDENT: ClassVar[int]`
  - `STATE_KINDS: ClassVar[Dict[StepState, LineKind]]`
  - `def __init__(self, console: TerminalConsole, total_steps: int, clock: Optional[Callable[[], float]]=None, logger: Optional[Logger]=None) -> None`
  - `def begin_step(self, name: str, total: Optional[int]=None, unit: str='files') -> None`
  - `def advance(self, amount: int=1) -> None`
  - `def end_step(self, state: StepState=StepState.DONE, detail: Optional[str]=None) -> None`
- `hscaffold.terminal.prompts.choices.prompt_choice`: class `ChoicePrompt(Prompt[str])`
  - `def __init__(self, console: TerminalConsole, question: str, answer_from: str, choices: Sequence[str], default: Optional[str]=None, help_text: Optional[str]=None, logger: Optional[Logger]=None) -> None`
- `hscaffold.terminal.prompts.choices.prompt_multiple_choice`: class `MultipleChoicePrompt(Prompt[List[str]])`
  - `def __init__(self, console: TerminalConsole, question: str, answer_from: str, choices: Sequence[str], defaults: Sequence[str]=(), help_text: Optional[str]=None, logger: Optional[Logger]=None) -> None`
- `hscaffold.terminal.prompts.enums`: class `ConfirmAnswer(StrEnum)`
- `hscaffold.terminal.prompts.prompt`: class `Prompt(ABC, Generic[AnswerT])`
  - `HELP_KEY: ClassVar[str]`
  - `HELP_HINT: ClassVar[str]`
  - `def __init__(self, console: TerminalConsole, question: str, answer_from: str, help_text: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def ask(self) -> AnswerT`
- `hscaffold.terminal.prompts.prompt_confirm`: class `ConfirmPrompt(Prompt[ConfirmAnswer])`
  - `def __init__(self, console: TerminalConsole, question: str, answer_from: str, default: bool=True, help_text: Optional[str]=None, logger: Optional[Logger]=None) -> None`
- `hscaffold.terminal.prompts.prompt_text`: class `TextPrompt(Prompt[str])`
  - `def __init__(self, console: TerminalConsole, question: str, answer_from: str, default: Optional[str]=None, help_text: Optional[str]=None, logger: Optional[Logger]=None) -> None`
- `hscaffold.terminal.summaries.summary_table`: class `SummaryTable`
  - `ANSWERS_TITLE: ClassVar[str]`
  - `FILES_TITLE: ClassVar[str]`
  - `KEY_HEADERS: ClassVar[Tuple[str, str]]`
  - `FILE_HEADERS: ClassVar[Tuple[str, str]]`
  - `def __init__(self, console: TerminalConsole, title: str, logger: Optional[Logger]=None) -> None`
  - `def answer(self, key: str, value: str) -> None`
  - `def file_group(self, name: str, count: int) -> None`
  - `def show(self) -> None`
- `hscaffold.terminal.themes.enums`: class `LineKind(StrEnum)`; class `ThemeRole(StrEnum)`

### T0.10

Commits on `origin/develop`: `a3bf157ee` T0.10: First frozen binary built by cx_Freeze on the three operating systems.

- No Python or TypeScript source module: nothing to pin.

### T0.11

Commits on `origin/develop`: `4bb9b8cea` T0.11: README skeleton with the logo placeholder, and the MkDocs Material site skeleton.

- No Python or TypeScript source module: nothing to pin.
