# 🧭 Planner facts: T4.16

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `86d8cf6` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/managed, tests/managed). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `src/hscaffold/managed/exceptions` | 5 of 5 | none |
| `tests/managed/exceptions` | 5 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T0.09

Commits on `origin/develop`: `c09de1e30` T0.09: the byte test of the console pins its line ending; `655f7ac03` T0.09: plain help under GitHub Actions; `6b2062449` T0.09: Terminal kit: theme, prompts, progress bars, plain and non-interactive output.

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
- `hscaffold.terminal.progress.enums`: class `StepState(StrEnum)`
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

### T1.01

Commits on `origin/develop`: `edfb5f5ff` T1.01: Template rendering.

- `hscaffold.managed.exceptions`: re-exports `SEGenerationError`, `SEGenerationFileUnwritable`, `SEGenerationPackClash`, `SEGenerationPackFolderClash`, `SEGenerationPackOutsideFolders`, `SEManifestFileError`, `SEManifestFileMissing`, `SEManifestFileUnparsable`, `SEManifestFileUnreadable`, `SEManifestFileUnwritable`, `SESettingsFileError`, `SESettingsFileUnparsable`, `SESettingsFileUnreadable`, `SESettingsFileUnwritable`, `SETemplateError`, `SETemplateNotFound`, `SETemplateVariableInvalid`, `SETemplateVariableMissing`, `SETextFileError`, `SETextFileUnreadable`, `SETextFileUnwritable`
- `hscaffold.managed.exceptions.template_errors`: class `SETemplateError(SEError)`; class `SETemplateNotFound(SETemplateError)`; class `SETemplateVariableInvalid(SETemplateError)`; class `SETemplateVariableMissing(SETemplateError)`
- `hscaffold.managed.exceptions.text_file_errors`: class `SETextFileError(SEError)`; class `SETextFileUnreadable(SETextFileError)`; class `SETextFileUnwritable(SETextFileError)`
- `hscaffold.managed.texts.text_file`: class `TextFile`
  - `BYTE_ORDER_MARK: ClassVar[str]`
  - `ENCODING: ClassVar[str]`
  - `LINE_END: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def normalise(self, text: str) -> str`
  - `def read(self, path: Path) -> str`
  - `def write(self, path: Path, text: str) -> None`
- `hscaffold.models.managed.rendered_files.exceptions`: re-exports `SEInvalidRenderedFileException`, `SERenderedFileInvalidTemplateId`, `SERenderedFileInvalidTemplateVersion`, `SERenderedFileInvalidText`
- `hscaffold.models.managed.rendered_files.exceptions.rendered_file_exceptions`: class `SEInvalidRenderedFileException(SEInvalidModelException)`; class `SERenderedFileInvalidTemplateId(SEInvalidRenderedFileException)`; class `SERenderedFileInvalidTemplateVersion(SEInvalidRenderedFileException)`; class `SERenderedFileInvalidText(SEInvalidRenderedFileException)`
- `hscaffold.models.managed.rendered_files.rendered_file`: class `RenderedFile(BaseModel)`
  - `text: str`
  - `template_id: str`
  - `template_version: str`
- `hscaffold.models.managed.templates.exceptions`: re-exports `SEInvalidTemplateException`, `SETemplateInvalidId`, `SETemplateInvalidPath`, `SETemplateInvalidVersion`
- `hscaffold.models.managed.templates.exceptions.template_exceptions`: class `SEInvalidTemplateException(SEInvalidModelException)`; class `SETemplateInvalidId(SEInvalidTemplateException)`; class `SETemplateInvalidPath(SEInvalidTemplateException)`; class `SETemplateInvalidVersion(SEInvalidTemplateException)`
- `hscaffold.models.managed.templates.template`: class `Template(BaseModel)`
  - `id: str`
  - `version: str`
  - `path: Path`

### T1.02

Commits on `origin/develop`: `5de9d2e83` T1.02: Manifest of managed files.

- `hscaffold.managed.digests.digest`: class `ContentDigest`
  - `ALGORITHM: ClassVar[str]`
  - `PREFIX: ClassVar[str]`
  - `BYTE_ORDER_MARK: ClassVar[bytes]`
  - `CHUNK_SIZE_BYTES: ClassVar[int]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def normalise(self, content: bytes) -> bytes`
  - `def of(self, content: bytes) -> str`
  - `def of_file(self, path: Path) -> str`
- `hscaffold.managed.exceptions`: re-exports `SEGenerationError`, `SEGenerationFileUnwritable`, `SEGenerationPackClash`, `SEGenerationPackFolderClash`, `SEGenerationPackOutsideFolders`, `SEManifestFileError`, `SEManifestFileMissing`, `SEManifestFileUnparsable`, `SEManifestFileUnreadable`, `SEManifestFileUnwritable`, `SESettingsFileError`, `SESettingsFileUnparsable`, `SESettingsFileUnreadable`, `SESettingsFileUnwritable`, `SETemplateError`, `SETemplateNotFound`, `SETemplateVariableInvalid`, `SETemplateVariableMissing`, `SETextFileError`, `SETextFileUnreadable`, `SETextFileUnwritable`
- `hscaffold.managed.exceptions.generation_errors`: class `SEGenerationError(SEError)`; class `SEGenerationFileUnwritable(SEGenerationError)`; class `SEGenerationPackClash(SEGenerationError)`; class `SEGenerationPackFolderClash(SEGenerationError)`; class `SEGenerationPackOutsideFolders(SEGenerationError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.managed.exceptions.manifest_file_errors`: class `SEManifestFileError(SEError)`; class `SEManifestFileMissing(SEManifestFileError)`; class `SEManifestFileUnparsable(SEManifestFileError)`; class `SEManifestFileUnreadable(SEManifestFileError)`; class `SEManifestFileUnwritable(SEManifestFileError)`
- `hscaffold.managed.generations.generation`: class `Generation`
  - `ROOT: ClassVar[str]`
  - `def __init__(self, scope_root: Path, scope: AiToolScope, engine_version: str, logger: Optional[Logger]=None) -> None`
  - `def generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`
- `hscaffold.managed.manifests.manifest_file`: class `ManifestFile`
  - `FOLDER_NAME: ClassVar[str]`
  - `FILE_NAME: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def location(self, scope_root: Path) -> Path`
  - `def read(self, scope_root: Path) -> Optional[Manifest]`
  - `def parse(self, path: Path) -> Manifest`
  - `def to_model(self, data: JsonValue) -> Manifest`
  - `def to_json(self, manifest: Manifest) -> str`
  - `def save(self, manifest: Manifest, path: Path) -> bool`
- `hscaffold.models.managed.enums`: class `ManagedFileKind(StrEnum)`
- `hscaffold.models.managed.managed_files.exceptions`: re-exports `SEInvalidManagedFileException`, `SEManagedFileInvalidKind`, `SEManagedFileInvalidOverride`, `SEManagedFileInvalidPath`, `SEManagedFileInvalidTemplate`, `SEManagedFileInvalidTool`
- `hscaffold.models.managed.managed_files.exceptions.managed_file_exceptions`: class `SEInvalidManagedFileException(SEInvalidModelException)`; class `SEManagedFileInvalidKind(SEInvalidManagedFileException)`; class `SEManagedFileInvalidOverride(SEInvalidManagedFileException)`; class `SEManagedFileInvalidPath(SEInvalidManagedFileException)`; class `SEManagedFileInvalidTemplate(SEInvalidManagedFileException)`; class `SEManagedFileInvalidTool(SEInvalidManagedFileException)`
- `hscaffold.models.managed.managed_files.managed_file`: class `ManagedFile(BaseModel)`
  - `PATH_SEPARATOR: ClassVar[str]`
  - `DRIVE_PATTERN: ClassVar[str]`
  - `path: str`
  - `tool: str`
  - `kind: ManagedFileKind`
  - `template: str`
  - `override: Optional[str]`
- `hscaffold.models.managed.manifests.exceptions`: re-exports `SEInvalidManifestException`, `SEManifestDuplicatePath`, `SEManifestInvalidEngineVersion`, `SEManifestInvalidFiles`, `SEManifestInvalidManifestVersion`, `SEManifestInvalidRoot`, `SEManifestInvalidScope`
- `hscaffold.models.managed.manifests.exceptions.manifest_exceptions`: class `SEInvalidManifestException(SEInvalidModelException)`; class `SEManifestDuplicatePath(SEInvalidManifestException)`; class `SEManifestInvalidEngineVersion(SEInvalidManifestException)`; class `SEManifestInvalidFiles(SEInvalidManifestException)`; class `SEManifestInvalidManifestVersion(SEInvalidManifestException)`; class `SEManifestInvalidRoot(SEInvalidManifestException)`; class `SEManifestInvalidScope(SEInvalidManifestException)`
- `hscaffold.models.managed.manifests.manifest`: class `Manifest(BaseModel)`
  - `SUPPORTED_VERSIONS: ClassVar[Tuple[int, ...]]`
  - `CURRENT_VERSION: ClassVar[int]`
  - `manifest_version: int`
  - `engine_version: str`
  - `scope: AiToolScope`
  - `root: str`
  - `files: List[ManifestEntry]`
  - `def entry(self, path: str) -> Optional[ManifestEntry]`
  - `def is_managed(self, path: str) -> bool`
