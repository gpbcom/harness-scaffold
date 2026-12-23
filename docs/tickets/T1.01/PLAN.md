# 🎫 T1.01 Plan: Template rendering

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T07-01](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)
- [🔌 I-T07-01](../../specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)
- [📌 REQ-T07-05](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)
- [🗃️ E-F3-01: Manifest of managed files](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)
- [📜 D15: Managed files plus overrides](../../specs/06-decisions/product/d15-managed-files-plus-overrides.md)
- [⚙️ T7 Templates and managed files](../../specs/03-technical/t07-templates-and-managed-files/README.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T1.01 builds template rendering in `src/hscaffold/managed/` without adding a dependency. Two Pydantic models go in `src/hscaffold/models/managed/`: `Template` (id, version, path) and `RenderedFile` (text, template_id, template_version), each with its own exceptions. `TextFile` (`src/hscaffold/managed/texts/`) reads templates as strict UTF-8 and writes text as UTF-8 with LF line endings and no byte order mark. The two error families `SETemplateError` and `SETextFileError` go in `src/hscaffold/managed/exceptions/`. `TemplateRenderer` (`src/hscaffold/managed/templates/`) replaces `{{ dotted.kebab.path }}` placeholders with values from the validated `HarnessConfig`. It raises `SETemplateNotFound` and `SETemplateVariableMissing`, and writes nothing when it refuses. The plan has three test-writer tasks first (models, text file and error families, renderer), then three implementer tasks (models, text file and errors, renderer), then two doc-writer tasks: one for the README and `.graphify/` of `src/hscaffold/managed`, one for the new `src/hscaffold/models/managed` package. No open ticket holds a file, so no task takes another ticket's file. `pyproject.toml`, `uv.lock` and the container READMEs (`src/hscaffold/README.md`, `src/hscaffold/models/README.md`) are left untouched. No folder comes near the five-file limit.

## 🧐 Assumptions

- The roadmap row names no use case, business rule or flow, so criteria cite technical requirements and the interface.
- The rule that a template reads only the configuration is Proposed in REQ-T07-01 and left out of the criteria.
- I-T07-01 names (`render`, `SETemplateVariableMissing`, `SETemplateNotFound`, `templates.yaml`) are Proposed; only behaviour is kept.
- Non-text managed files (REQ-T07-05, Proposed) are left out.
- The template engine library is not stated and none is picked.
- The three-system CI matrix belongs to P0; this ticket writes tests that run on whichever system runs them.
- No Bash tool was available, so `check_ticket.py` was not run and `PROGRESS.md` and `tests-evidences/` were created by hand (`tests-evidences` holds a `.gitkeep`).
- The specifications name no template engine (TICKET.md, Assumptions). The most conservative choice is taken: no new dependency, so `pyproject.toml` and `uv.lock` stay unchanged. `TemplateRenderer` finds placeholders with the standard library's `re`. The placeholder syntax `{{ dotted.kebab.path }}` is the planner's choice: kebab-case keys of the configuration (D38), with a decimal segment indexing a list. Escaping a literal `{{`, as in a CI workflow's `${{ }}`, is left to the ticket that brings the first template that needs it (T1.05 or later).
- I-T07-01 says that `templates.yaml` holds the metadata (Proposed), and the ticket picks no further names. So T1.01 reads no `templates.yaml`: the caller gives `TemplateRenderer` a list of `Template` models (id, version, path), and reading `templates.yaml` with its kind, target, scope and repository-only fields comes with the adapter and pack tickets.
- A template variable reads `config.model_dump(mode="json")`, the kebab-case keys of the validated `HarnessConfig`. Every section the model holds today (project, languages, git, project-management, ai-tools, modules) is among the sections I-T07-01 lets a template see.
- A value of `None` in the dumped configuration counts as a variable the configuration does not hold (`SETemplateVariableMissing`). A variable that resolves to a mapping or a list is refused with `SETemplateVariableInvalid`, which names the variable and the template: no specification says how to print a structure, and none is invented. A bool renders as `true` or `false`, and a number as `str(value)`.
- Reading a template that is not valid UTF-8 raises `SETextFileUnreadable`, which names the file (REQ-T07-05 criterion 6). It is not wrapped in a template error.
- `TextFile.normalise` removes one leading BOM and turns CRLF, then any lone CR, into LF. REQ-T07-05 criterion 2 names only CRLF for the hash. Turning a lone CR into LF too is the planner's reading of "a template with any line endings" (criterion 1). T1.02 uses this normalisation for the hash, so a file holding a lone CR hashes as if it were LF.
- When several templates share one id, `render` uses the first one given. Refusing duplicates belongs to the reading of `templates.yaml`, which is out of scope.
- `SETemplateNotFound` names the template id only. I-T07-01 also asks it to name the adapter, but the adapter is not known to the renderer before the adapter tickets (T1.05). The ticket's acceptance criterion 7 asks only for the template.
- The new errors keep `SEError`'s exit code, `ExitCode.FAILURE`: no specification sets another.
- `src/hscaffold/README.md` and `src/hscaffold/models/README.md` are container READMEs (shared files in planner-facts.md), so no task owns them, and the integration redraws them (TKT-29). The new package `src/hscaffold/models/managed/` gets its own README and `.graphify/` (K08).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03) | 3 of 3 |
| 2 | [K04](#k04), [K05](#k05) | 2 of 2 |
| 3 | [K06](#k06), [K08](#k08) | 2 of 2 |
| 4 | [K07](#k07) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the Template and RenderedFile models | 🧪 test-writer | none | [K04](#k04) |
| 1 | [K02](#k02) Tests of TextFile and the managed error families | 🧪 test-writer | none | [K05](#k05) |
| 1 | [K03](#k03) Tests of TemplateRenderer | 🧪 test-writer | none | [K06](#k06) |
| 2 | [K04](#k04) Template and RenderedFile models with their exceptions | 🐍 implementer | [K01](#k01) | [K06](#k06), [K08](#k08) |
| 2 | [K05](#k05) TextFile and the managed error families | 🐍 implementer | [K02](#k02) | [K06](#k06), [K07](#k07) |
| 3 | [K06](#k06) TemplateRenderer: render a template with harness.yaml and write it | 🐍 implementer | [K03](#k03), [K04](#k04), [K05](#k05) | [K07](#k07) |
| 3 | [K08](#k08) README and code graph of src/hscaffold/models/managed | 📝 doc-writer | [K04](#k04) | none |
| 4 | [K07](#k07) README and code graph of src/hscaffold/managed | 📝 doc-writer | [K05](#k05), [K06](#k06) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the Template and RenderedFile models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of TextFile and the managed error families"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of TemplateRenderer"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K04["K04 · 🐍 implementer<br/>Template and RenderedFile models with their exceptions"]:::implementer
    K05["K05 · 🐍 implementer<br/>TextFile and the managed error families"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K06["K06 · 🐍 implementer<br/>TemplateRenderer: render a template with harness.yaml and write it"]:::implementer
    K08["K08 · 📝 doc-writer<br/>README and code graph of src/hscaffold/models/managed"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K07["K07 · 📝 doc-writer<br/>README and code graph of src/hscaffold/managed"]:::doc_writer
  end
  K01 --> K04
  K02 --> K05
  K03 --> K06
  K04 --> K06
  K05 --> K06
  K04 --> K08
  K05 --> K07
  K06 --> K07
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the Template and RenderedFile models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K04](#k04) |

**Files** (only this task may change them in its wave):

- `tests/models/managed/templates/test_template.py`
- `tests/models/managed/rendered_files/test_rendered_file.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/models/managed/templates/test_template.py tests/models/managed/rendered_files/test_rendered_file.py` reports only the expected import errors of hscaffold.models.managed.* (not written yet), and `uv run ruff check tests/models/managed` passes.

**Brief:**

Write the tests of the two Pydantic models that template rendering uses (D37, AGENT.md 'Pydantic models' and 'Tests'). Template is the input: one template's id, version and file. RenderedFile is the output: the rendered text with its template id and version, for the manifest. Specifications: REQ-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md (criterion 4: the id and version are returned for the manifest), E-F3-01 docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (files[].template is the template id and its version), I-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md (the render output: the text, its template id and version), D37 docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md.

Write one Test&lt;Model> class per file, TestTemplate and TestRenderedFile, each with the six required tests: test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (use pytest.mark.parametrize, one case per field and bad value, and assert the specific exception), test_rejects_unknown_keys and test_round_trip. Both models have no default, so:
- test_defaults asserts that every field is required (Model.model_fields[name].is_required()).
- test_none_becomes_the_default asserts that None for each field is refused with that field's exception.

Keep RenderedFile.text byte for byte: a text with leading or trailing spaces, CRLF or an empty string comes back unchanged. Use the existing model tests as examples: tests/models/registry/entries/test_entry.py. Follow the test rules of AGENT.md: no __init__.py, test names written as sentences, no mocks.

Interface (the tests and the code meet on it): Module hscaffold.models.managed.templates.template
  class Template(pydantic.BaseModel)
    model_config = ConfigDict(extra="forbid", frozen=True)
    id: str = Field(description=...)        # required, no default
    version: str = Field(description=...)   # required, no default
    path: pathlib.Path = Field(description=...)  # required, no default; the template file on disk
    @field_validator("id", mode="before") validate_id(cls, value: JsonValue) -> str: a str, stripped, non-empty; else raises SETemplateInvalidId (None, bool, int, "", "   " refused)
    @field_validator("version", mode="before") validate_version(cls, value: JsonValue) -> str: a str, stripped, non-empty; else raises SETemplateInvalidVersion
    @field_validator("path", mode="before") validate_path(cls, value: JsonValue) -> Path: a pathlib.Path kept as it is, or a str stripped and non-empty returned as Path; else raises SETemplateInvalidPath (None, bool, int, "", "   " refused)
Module hscaffold.models.managed.templates.exceptions (its __init__.py re-exports, sorted __all__), defined in template_exceptions.py:
  class SEInvalidTemplateException(hscaffold.exceptions.SEInvalidModelException)
  class SETemplateInvalidId(SEInvalidTemplateException)
  class SETemplateInvalidPath(SEInvalidTemplateException)
  class SETemplateInvalidVersion(SEInvalidTemplateException)

Module hscaffold.models.managed.rendered_files.rendered_file
  class RenderedFile(pydantic.BaseModel)
    model_config = ConfigDict(extra="forbid", frozen=True)
    text: str = Field(description=...)              # required; any str kept byte for byte: not stripped, may be empty
    template_id: str = Field(description=...)       # required; a str, stripped, non-empty
    template_version: str = Field(description=...)  # required; a str, stripped, non-empty
    @field_validator("text", mode="before") validate_text(cls, value: JsonValue) -> str: else raises SERenderedFileInvalidText (None, bool, int refused)
    @field_validator("template_id", mode="before") validate_template_id(cls, value: JsonValue) -> str: else raises SERenderedFileInvalidTemplateId
    @field_validator("template_version", mode="before") validate_template_version(cls, value: JsonValue) -> str: else raises SERenderedFileInvalidTemplateVersion
Module hscaffold.models.managed.rendered_files.exceptions (its __init__.py re-exports, sorted __all__), defined in rendered_file_exceptions.py:
  class SEInvalidRenderedFileException(hscaffold.exceptions.SEInvalidModelException)
  class SERenderedFileInvalidTemplateId(SEInvalidRenderedFileException)
  class SERenderedFileInvalidTemplateVersion(SEInvalidRenderedFileException)
  class SERenderedFileInvalidText(SEInvalidRenderedFileException)

Every exception is built as Exception(cause: str, action: str), the constructor of SEException, and is raised directly by the validator, so it escapes model_validate unwrapped, as the models of models/registry do. An unknown key raises pydantic.ValidationError (extra="forbid"). Round trip: Model.model_validate(model.model_dump()) == model, and Model.model_validate_json(model.model_dump_json()) == model.

### <a id="k02"></a>K02: Tests of TextFile and the managed error families

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K05](#k05) |

**Files** (only this task may change them in its wave):

- `tests/managed/texts/test_text_file.py`
- `tests/managed/exceptions/test_template_errors.py`
- `tests/managed/exceptions/test_text_file_errors.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/managed/texts/test_text_file.py tests/managed/exceptions/test_template_errors.py tests/managed/exceptions/test_text_file_errors.py` reports only the expected import errors of hscaffold.managed.texts.text_file and hscaffold.managed.exceptions (not written yet), and `uv run ruff check tests/managed/texts tests/managed/exceptions` passes.

**Brief:**

Write the tests of TextFile, the one class that reads and writes the text of managed files and templates, and of the two error families of src/hscaffold/managed/exceptions/. Specifications: REQ-T07-05 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md (criterion 1: written with \n and as UTF-8 with no byte order mark; criterion 6: a text that is not valid UTF-8 is an error that names the file), REQ-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md (the same bytes on every system), I-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md (SETemplateVariableMissing, SETemplateNotFound), the Platforms budget docs/specs/05-non-functional/platforms.md (0 bytes differ between systems).

In tests/managed/texts/test_text_file.py, write one TestTextFile class, with real files in tmp_path and no mocks. Assert raw bytes with Path.read_bytes() so that the tests hold on Windows too. Cases:
- normalise turns CRLF, CR and LF into LF, removes one leading BOM, and changes nothing else: no strip, no newline added.
- write gives exactly normalise(text).encode('utf-8'): no b'\r', no b'\xef\xbb\xbf', non-ASCII text such as 'é' and '✓' kept. It creates the missing parent folders.
- write raises SETextFileUnwritable, with the path in error.cause, when the target is an existing folder.
- read returns the normalised text of a file written with CRLF and a BOM.
- read raises SETextFileUnreadable, with the path in error.cause, for: a missing file, a folder, and invalid UTF-8 such as b'\xff\xfe\x00bad'.
- Writing the same text twice gives identical bytes.

In tests/managed/exceptions/, write TestTemplateErrors and TestTextFileErrors. Assert:
- the hierarchy;
- that each class is exported by hscaffold.managed.exceptions;
- that EXIT_CODE is ExitCode.FAILURE;
- that message is the cause and the action, one per line.
Follow tests/terminal/exceptions/test_terminal_errors.py as an example. Follow the test rules of AGENT.md: no __init__.py, one Test class per file, test names written as sentences.

Interface (the tests and the code meet on it): Module hscaffold.managed.texts.text_file
  class TextFile
    BYTE_ORDER_MARK: ClassVar[str] = "﻿"
    ENCODING: ClassVar[str] = "utf-8"
    LINE_END: ClassVar[str] = "\n"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def normalise(self, text: str) -> str
        Removes one leading BOM ("﻿"), then turns "\r\n" into "\n", then any remaining "\r" into "\n". Nothing else changes: no strip, no trailing line end added.
    def read(self, path: Path) -> str
        Reads the bytes of path, decodes them as strict UTF-8 and returns normalise(text).
        Raises SETextFileUnreadable, its cause naming str(path), when the path does not exist, is a folder, cannot be read (OSError) or is not valid UTF-8 (UnicodeDecodeError), chained with `from error`.
    def write(self, path: Path, text: str) -> None
        Creates the missing parent folders, then writes normalise(text).encode("utf-8") as bytes: LF only, no BOM, no newline translation on any system.
        Raises SETextFileUnwritable, its cause naming str(path), on OSError (such as path being an existing folder), chained with `from error`.

Module hscaffold.managed.exceptions (its __init__.py re-exports every class below in a sorted __all__)
  template_errors.py:
    class SETemplateError(hscaffold.exceptions.SEError)                # base of the family
    class SETemplateNotFound(SETemplateError)          # a template id that no template given holds
    class SETemplateVariableInvalid(SETemplateError)   # a variable whose value is a mapping or a list, not a scalar
    class SETemplateVariableMissing(SETemplateError)   # a variable the configuration does not hold
  text_file_errors.py:
    class SETextFileError(hscaffold.exceptions.SEError)                # base of the family
    class SETextFileUnreadable(SETextFileError)
    class SETextFileUnwritable(SETextFileError)
Every class keeps SEError's constructor (cause: str, action: str), its message property (cause, then a line break, then action) and its EXIT_CODE, ExitCode.FAILURE (hscaffold.exceptions.enums.ExitCode).

### <a id="k03"></a>K03: Tests of TemplateRenderer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/managed/templates/test_template_renderer.py`
- `tests/managed/templates/conftest.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/managed/templates/test_template_renderer.py` reports only the expected import errors of hscaffold.managed.templates.template_renderer, hscaffold.managed.texts.text_file, hscaffold.managed.exceptions and hscaffold.models.managed.* (not written yet), and `uv run ruff check tests/managed/templates` passes.

**Brief:**

Write the tests of TemplateRenderer, which renders a template with the project's validated harness.yaml and can write the result. Specifications: REQ-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md, REQ-T07-05 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md, I-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md (the render operation and its errors), E-F3-01 docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md, D15 docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md, the Platforms budget docs/specs/05-non-functional/platforms.md. Acceptance criteria 1 to 7 of docs/tickets/T1.01/TICKET.md.

In tests/managed/templates/conftest.py, write a fixture that builds a valid HarnessConfig with HarnessConfigFile().validate(data) (src/hscaffold/config/harness_config_file.py). Take a valid data mapping from tests/config/test_harness_config_file.py and the models in src/hscaffold/models/config/. Write templates into tmp_path with Path.write_bytes, so that the line endings are exactly the ones a test chooses.

In test_template_renderer.py, write one TestTemplateRenderer class with these tests:
- (AC1, AC5) A template with placeholders such as {{ project.name }} and {{git.host}} (check the real keys of the models), written with CRLF and a BOM, gives a file whose bytes equal an expected bytes literal: UTF-8, \n only, no BOM. This holds on any system.
- (AC2) A placeholder whose key is absent, such as {{ project.missing-key }}, raises SETemplateVariableMissing, and error.cause holds both the variable name and the template id. write() with the same template leaves the target path and its parent folder absent. An optional key that is None in the dumped configuration is also missing.
- (AC3) render returns a RenderedFile whose template_id and template_version are those of the Template.
- (AC4) Two renders of the same input are equal, and two writes give identical bytes.
- (AC6) A template file holding invalid UTF-8 raises SETextFileUnreadable, with the template's path in error.cause.
- (AC7) An unknown template id raises SETemplateNotFound, with the id in error.cause, and write() creates nothing.
- A placeholder that resolves to a mapping or a list (such as {{ git }} or {{ languages }}) raises SETemplateVariableInvalid naming the variable and the template.
- A list index segment such as {{ languages.0 }} renders the first language.
- A boolean renders as true or false.
- Text that is no placeholder is kept unchanged.
Use real files and real classes, no unittest.mock. Follow the test rules of AGENT.md.

Interface (the tests and the code meet on it): Module hscaffold.managed.templates.template_renderer
  class TemplateRenderer
    VARIABLE_PATTERN: ClassVar[Pattern[str]] = re.compile(r"\{\{\s*([a-z0-9][a-z0-9-]*(?:\.[a-z0-9][a-z0-9-]*)*)\s*\}\}")
    TRUE_TEXT: ClassVar[str] = "true"
    FALSE_TEXT: ClassVar[str] = "false"
    def __init__(self, templates: Sequence[Template], text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
        text_file defaults to TextFile().
    def render(self, template_id: str, config: HarnessConfig) -> RenderedFile
        1. Takes the first Template of `templates` whose id == template_id. If there is none, raises SETemplateNotFound, its cause naming template_id.
        2. Reads its text with text_file.read(template.path). SETextFileUnreadable propagates unchanged, its cause naming the template's path.
        3. data = config.model_dump(mode="json") (kebab-case keys, as HarnessSection serialises them by alias). Each match of VARIABLE_PATTERN, such as "{{ project.name }}" or "{{git.host}}", is a dotted path: a segment is a mapping key, or a decimal index into a list. A key that is absent, an index out of range, or a value of None raises SETemplateVariableMissing; a value that is a mapping or a list raises SETemplateVariableInvalid. Both causes name the variable (the dotted path) and template_id. A str value is inserted as it is, a bool as TRUE_TEXT or FALSE_TEXT, an int or a float as str(value). Text that does not match the pattern is left unchanged.
        4. Returns RenderedFile(text=text_file.normalise(substituted), template_id=template.id, template_version=template.version).
        It writes no file and reads nothing but the template file and config: no environment variable, no clock, no command.
    def write(self, template_id: str, config: HarnessConfig, path: Path) -> RenderedFile
        Calls render, then text_file.write(path, rendered.text), and returns the RenderedFile. When render raises, nothing is created: neither path nor its parent folders.

Built on these modules (K04 and K05 write them in this ticket):
  hscaffold.models.managed.templates.template: class Template(BaseModel), frozen, extra="forbid"; fields id: str, version: str, path: pathlib.Path, all required.
  hscaffold.models.managed.rendered_files.rendered_file: class RenderedFile(BaseModel), frozen, extra="forbid"; fields text: str (kept byte for byte), template_id: str, template_version: str, all required.
  hscaffold.managed.texts.text_file: class TextFile with __init__(self, logger: Optional[Logger] = None) -> None; normalise(self, text: str) -> str, which removes one leading BOM and turns CRLF then CR into LF; read(self, path: Path) -> str, strict UTF-8 then normalised, which raises SETextFileUnreadable naming the path; write(self, path: Path, text: str) -> None, which creates the parent folders, writes normalise(text) as UTF-8 bytes and raises SETextFileUnwritable naming the path.
  hscaffold.managed.exceptions re-exports SETemplateError(SEError), SETemplateNotFound(SETemplateError), SETemplateVariableInvalid(SETemplateError), SETemplateVariableMissing(SETemplateError), SETextFileError(SEError), SETextFileUnreadable(SETextFileError) and SETextFileUnwritable(SETextFileError). Each is built as (cause: str, action: str).
  Existing, unchanged: hscaffold.models.config.harness_config.harness_config.HarnessConfig (the validated harness.yaml, a frozen HarnessSection that serialises kebab-case keys by alias) and hscaffold.config.harness_config_file.HarnessConfigFile, with validate(self, data: JsonValue) -> HarnessConfig.

### <a id="k04"></a>K04: Template and RenderedFile models with their exceptions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K06](#k06), [K08](#k08) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/managed/__init__.py`
- `src/hscaffold/models/managed/templates/__init__.py`
- `src/hscaffold/models/managed/templates/template.py`
- `src/hscaffold/models/managed/templates/exceptions/__init__.py`
- `src/hscaffold/models/managed/templates/exceptions/template_exceptions.py`
- `src/hscaffold/models/managed/rendered_files/__init__.py`
- `src/hscaffold/models/managed/rendered_files/rendered_file.py`
- `src/hscaffold/models/managed/rendered_files/exceptions/__init__.py`
- `src/hscaffold/models/managed/rendered_files/exceptions/rendered_file_exceptions.py`

**Done when:** `uv run pytest tests/models/managed -n 2` passes; `uv run pytest tests/conventions -n 2` and `uv run pytest tests/exceptions -n 2` pass; `uv run ruff check src/hscaffold/models/managed`, `uv run ruff format --check src/hscaffold/models/managed` and `uv run mypy src/hscaffold/models/managed` pass.

**Brief:**

Create the models package of the managed-files domain, src/hscaffold/models/managed/ (D37, AGENT.md 'Models (D37)', 'Pydantic models', 'Exceptions' and 'File shape'), so that the tests of K01 pass. Specifications: REQ-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md (criterion 4), E-F3-01 docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md, I-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md, D37 docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md, the repository layout docs/specs/03-technical/repository-layout.md.

Follow src/hscaffold/models/registry/entries/entry.py and its exceptions/ package as the example. Rules:
- One class per file, and every field with a Field(description=...).
- Each validator is mode="before", without @classmethod, and raises its field's exception with a message of the 'Invalid &lt;field>: {value!r}.' then 'Must be ...' shape.
- Google docstrings with Attributes:, Args:, Returns: and Raises:.
- The models import only hscaffold.models and hscaffold.exceptions, never log, and never print.
- Each exceptions/__init__.py re-exports its classes in a sorted __all__.
- The model base exception comes first in its file, then the others sorted by name.
- RenderedFile.text is content: it is never stripped, and an empty string is accepted.

Interface (the tests and the code meet on it): Module hscaffold.models.managed.templates.template
  class Template(pydantic.BaseModel)
    model_config = ConfigDict(extra="forbid", frozen=True)
    id: str = Field(description=...)        # required, no default
    version: str = Field(description=...)   # required, no default
    path: pathlib.Path = Field(description=...)  # required, no default; the template file on disk
    @field_validator("id", mode="before") validate_id(cls, value: JsonValue) -> str: a str, stripped, non-empty; else raises SETemplateInvalidId (None, bool, int, "", "   " refused)
    @field_validator("version", mode="before") validate_version(cls, value: JsonValue) -> str: a str, stripped, non-empty; else raises SETemplateInvalidVersion
    @field_validator("path", mode="before") validate_path(cls, value: JsonValue) -> Path: a pathlib.Path kept as it is, or a str stripped and non-empty returned as Path; else raises SETemplateInvalidPath (None, bool, int, "", "   " refused)
Module hscaffold.models.managed.templates.exceptions (its __init__.py re-exports, sorted __all__), defined in template_exceptions.py:
  class SEInvalidTemplateException(hscaffold.exceptions.SEInvalidModelException)
  class SETemplateInvalidId(SEInvalidTemplateException)
  class SETemplateInvalidPath(SEInvalidTemplateException)
  class SETemplateInvalidVersion(SEInvalidTemplateException)

Module hscaffold.models.managed.rendered_files.rendered_file
  class RenderedFile(pydantic.BaseModel)
    model_config = ConfigDict(extra="forbid", frozen=True)
    text: str = Field(description=...)              # required; any str kept byte for byte: not stripped, may be empty
    template_id: str = Field(description=...)       # required; a str, stripped, non-empty
    template_version: str = Field(description=...)  # required; a str, stripped, non-empty
    @field_validator("text", mode="before") validate_text(cls, value: JsonValue) -> str: else raises SERenderedFileInvalidText (None, bool, int refused)
    @field_validator("template_id", mode="before") validate_template_id(cls, value: JsonValue) -> str: else raises SERenderedFileInvalidTemplateId
    @field_validator("template_version", mode="before") validate_template_version(cls, value: JsonValue) -> str: else raises SERenderedFileInvalidTemplateVersion
Module hscaffold.models.managed.rendered_files.exceptions (its __init__.py re-exports, sorted __all__), defined in rendered_file_exceptions.py:
  class SEInvalidRenderedFileException(hscaffold.exceptions.SEInvalidModelException)
  class SERenderedFileInvalidTemplateId(SEInvalidRenderedFileException)
  class SERenderedFileInvalidTemplateVersion(SEInvalidRenderedFileException)
  class SERenderedFileInvalidText(SEInvalidRenderedFileException)

Every exception is built as Exception(cause: str, action: str), the constructor of SEException, and is raised directly by the validator, so it escapes model_validate unwrapped, as the models of models/registry do. An unknown key raises pydantic.ValidationError (extra="forbid"). Round trip: Model.model_validate(model.model_dump()) == model, and Model.model_validate_json(model.model_dump_json()) == model.

### <a id="k05"></a>K05: TextFile and the managed error families

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K06](#k06), [K07](#k07) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/managed/texts/__init__.py`
- `src/hscaffold/managed/texts/text_file.py`
- `src/hscaffold/managed/exceptions/__init__.py`
- `src/hscaffold/managed/exceptions/template_errors.py`
- `src/hscaffold/managed/exceptions/text_file_errors.py`

**Done when:** `uv run pytest tests/managed/texts tests/managed/exceptions -n 2` passes; `uv run pytest tests/conventions -n 2` and `uv run pytest tests/exceptions -n 2` pass; `uv run ruff check src/hscaffold/managed`, `uv run ruff format --check src/hscaffold/managed/texts src/hscaffold/managed/exceptions` and `uv run mypy src/hscaffold/managed` pass.

**Brief:**

Write TextFile, the one class that reads and writes the text of templates and managed files, and the two error families of the managed domain, so that the tests of K02 pass. Specifications: REQ-T07-05 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md (criteria 1 and 6), REQ-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md (the same bytes on every system), I-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md (SETemplateVariableMissing, SETemplateNotFound), the Platforms budget docs/specs/05-non-functional/platforms.md, the repository layout docs/specs/03-technical/repository-layout.md (managed/ holds templates, rendering, manifest, overrides and drift).

Follow src/hscaffold/config/harness_config_file.py and src/hscaffold/config/exceptions/harness_file_errors.py as examples. AGENT.md rules that apply:
- The class logs through its logger, its last constructor argument: DEBUG for the steps, INFO for what was written or read, ERROR just before each raise. Log only paths and type(error).__name__, never the text.
- Exceptions are raised with `from error`, and multi-sentence messages follow the 'Messages' rules.
- Read bytes and decode them as 'utf-8', and write bytes, so that no newline translation happens on Windows.
- Constants are ClassVars, and the file has the two banners.
- The family base comes first in its *_errors.py file, then the others sorted by name.
- exceptions/__init__.py re-exports every class in a sorted __all__.
- Nothing sits at module level.
- Docstrings are in British English ('normalise').
The test tests/exceptions/test_exception_catalog.py must keep passing.

Interface (the tests and the code meet on it): Module hscaffold.managed.texts.text_file
  class TextFile
    BYTE_ORDER_MARK: ClassVar[str] = "﻿"
    ENCODING: ClassVar[str] = "utf-8"
    LINE_END: ClassVar[str] = "\n"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def normalise(self, text: str) -> str
        Removes one leading BOM ("﻿"), then turns "\r\n" into "\n", then any remaining "\r" into "\n". Nothing else changes: no strip, no trailing line end added.
    def read(self, path: Path) -> str
        Reads the bytes of path, decodes them as strict UTF-8 and returns normalise(text).
        Raises SETextFileUnreadable, its cause naming str(path), when the path does not exist, is a folder, cannot be read (OSError) or is not valid UTF-8 (UnicodeDecodeError), chained with `from error`.
    def write(self, path: Path, text: str) -> None
        Creates the missing parent folders, then writes normalise(text).encode("utf-8") as bytes: LF only, no BOM, no newline translation on any system.
        Raises SETextFileUnwritable, its cause naming str(path), on OSError (such as path being an existing folder), chained with `from error`.

Module hscaffold.managed.exceptions (its __init__.py re-exports every class below in a sorted __all__)
  template_errors.py:
    class SETemplateError(hscaffold.exceptions.SEError)                # base of the family
    class SETemplateNotFound(SETemplateError)          # a template id that no template given holds
    class SETemplateVariableInvalid(SETemplateError)   # a variable whose value is a mapping or a list, not a scalar
    class SETemplateVariableMissing(SETemplateError)   # a variable the configuration does not hold
  text_file_errors.py:
    class SETextFileError(hscaffold.exceptions.SEError)                # base of the family
    class SETextFileUnreadable(SETextFileError)
    class SETextFileUnwritable(SETextFileError)
Every class keeps SEError's constructor (cause: str, action: str), its message property (cause, then a line break, then action) and its EXIT_CODE, ExitCode.FAILURE (hscaffold.exceptions.enums.ExitCode).

### <a id="k06"></a>K06: TemplateRenderer: render a template with harness.yaml and write it

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K04](#k04), [K05](#k05) | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/managed/templates/__init__.py`
- `src/hscaffold/managed/templates/template_renderer.py`

**Done when:** `uv run pytest tests/managed -n 2` passes; `uv run pytest tests/conventions -n 2` and `uv run pytest tests/exceptions -n 2` pass; `uv run ruff check src/hscaffold/managed/templates`, `uv run ruff format --check src/hscaffold/managed/templates` and `uv run mypy src/hscaffold/managed` pass.

**Brief:**

Write TemplateRenderer, the render operation of I-T07-01. It takes a template by its id, puts the values of the project's validated harness.yaml in its placeholders, returns the text with the template's id and version, and can write the result. Make the tests of K03 pass. Specifications: REQ-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md (criteria 1, 2, 4 and 6), REQ-T07-05 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md (criteria 1 and 6), I-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md (render, SETemplateVariableMissing, SETemplateNotFound), E-F3-01 docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md, D15 docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md, the repository layout docs/specs/03-technical/repository-layout.md, the Platforms budget docs/specs/05-non-functional/platforms.md.

Use only the standard library (re) for the placeholders: no new dependency, and pyproject.toml and uv.lock stay unchanged.

AGENT.md rules that apply:
- One class in the file, constants as ClassVars, and the two banners with sync methods before async ones.
- The logger is the last constructor argument, and src/ never passes a logger when it creates TextFile.
- Logs are lazy: DEBUG for the lookup and each variable decision (log the variable name, never its value), INFO for what was rendered and written, ERROR just before each raise.
- Messages name the variable and the template, one sentence per line.
- Exceptions are imported from hscaffold.managed.exceptions.
- Google docstrings in British English.
- No @classmethod, no print, nothing at module level.
The renderer reads nothing but the template file and the config: no environment variable, no clock, no command.

Interface (the tests and the code meet on it): Module hscaffold.managed.templates.template_renderer
  class TemplateRenderer
    VARIABLE_PATTERN: ClassVar[Pattern[str]] = re.compile(r"\{\{\s*([a-z0-9][a-z0-9-]*(?:\.[a-z0-9][a-z0-9-]*)*)\s*\}\}")
    TRUE_TEXT: ClassVar[str] = "true"
    FALSE_TEXT: ClassVar[str] = "false"
    def __init__(self, templates: Sequence[Template], text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
        text_file defaults to TextFile().
    def render(self, template_id: str, config: HarnessConfig) -> RenderedFile
        1. Takes the first Template of `templates` whose id == template_id. If there is none, raises SETemplateNotFound, its cause naming template_id.
        2. Reads its text with text_file.read(template.path). SETextFileUnreadable propagates unchanged, its cause naming the template's path.
        3. data = config.model_dump(mode="json") (kebab-case keys, as HarnessSection serialises them by alias). Each match of VARIABLE_PATTERN, such as "{{ project.name }}" or "{{git.host}}", is a dotted path: a segment is a mapping key, or a decimal index into a list. A key that is absent, an index out of range, or a value of None raises SETemplateVariableMissing; a value that is a mapping or a list raises SETemplateVariableInvalid. Both causes name the variable (the dotted path) and template_id. A str value is inserted as it is, a bool as TRUE_TEXT or FALSE_TEXT, an int or a float as str(value). Text that does not match the pattern is left unchanged.
        4. Returns RenderedFile(text=text_file.normalise(substituted), template_id=template.id, template_version=template.version).
        It writes no file and reads nothing but the template file and config: no environment variable, no clock, no command.
    def write(self, template_id: str, config: HarnessConfig, path: Path) -> RenderedFile
        Calls render, then text_file.write(path, rendered.text), and returns the RenderedFile. When render raises, nothing is created: neither path nor its parent folders.

Built on these modules (K04 and K05 write them in this ticket):
  hscaffold.models.managed.templates.template: class Template(BaseModel), frozen, extra="forbid"; fields id: str, version: str, path: pathlib.Path, all required.
  hscaffold.models.managed.rendered_files.rendered_file: class RenderedFile(BaseModel), frozen, extra="forbid"; fields text: str (kept byte for byte), template_id: str, template_version: str, all required.
  hscaffold.managed.texts.text_file: class TextFile with __init__(self, logger: Optional[Logger] = None) -> None; normalise(self, text: str) -> str, which removes one leading BOM and turns CRLF then CR into LF; read(self, path: Path) -> str, strict UTF-8 then normalised, which raises SETextFileUnreadable naming the path; write(self, path: Path, text: str) -> None, which creates the parent folders, writes normalise(text) as UTF-8 bytes and raises SETextFileUnwritable naming the path.
  hscaffold.managed.exceptions re-exports SETemplateError(SEError), SETemplateNotFound(SETemplateError), SETemplateVariableInvalid(SETemplateError), SETemplateVariableMissing(SETemplateError), SETextFileError(SEError), SETextFileUnreadable(SETextFileError) and SETextFileUnwritable(SETextFileError). Each is built as (cause: str, action: str).
  Existing, unchanged: hscaffold.models.config.harness_config.harness_config.HarnessConfig (the validated harness.yaml, a frozen HarnessSection that serialises kebab-case keys by alias) and hscaffold.config.harness_config_file.HarnessConfigFile, with validate(self, data: JsonValue) -> HarnessConfig.

### <a id="k08"></a>K08: README and code graph of src/hscaffold/models/managed

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K04](#k04) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/managed/README.md`
- `src/hscaffold/models/managed/.graphify/graph.svg`
- `src/hscaffold/models/managed/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models/managed` prints nothing.

**Brief:**

Write src/hscaffold/models/managed/README.md for the new models package of the managed-files domain, in the shape of the root README with the readme skill (.claude/skills/readme/), as src/hscaffold/models/config/README.md does (TKT-29). Describe the two models, Template (id, version, path) and RenderedFile (text, template_id, template_version), and their exceptions (SEInvalidTemplateException and SEInvalidRenderedFileException, with the field exceptions of each). Give:
- the rules of each field;
- a Mermaid diagram of how TemplateRenderer of src/hscaffold/managed/ uses them;
- the code graph, the structure tree, usage and testing (uv run pytest tests/models/managed -n 2).
Link the specifications: REQ-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md (criterion 4, the id and version for the manifest), E-F3-01 docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md, I-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md, D37 docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md.
Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/managed`. Do not change src/hscaffold/models/README.md or src/hscaffold/README.md: they are container READMEs, which the integration redraws. Read the code written by K04, and describe only what it does.

### <a id="k07"></a>K07: README and code graph of src/hscaffold/managed

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K05](#k05), [K06](#k06) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/managed/README.md`
- `src/hscaffold/managed/.graphify/graph.svg`
- `src/hscaffold/managed/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/managed` prints nothing.

**Brief:**

Rewrite src/hscaffold/managed/README.md, today a stub, in the shape of the root README with the readme skill (.claude/skills/readme/), as src/hscaffold/config/README.md does (TKT-29). It needs:
- the header with badges, a status note (T1.01 delivers rendering and the text file; the manifest, overrides, drift and adapter templates come with T1.02 to T1.05), a table of contents and an overview;
- a table of the specifications it delivers: REQ-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md, REQ-T07-05 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md, I-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md (render), E-F3-01 docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md, D15 docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md;
- the business logic: the same bytes on every system, a missing variable named with its template and nothing written, UTF-8 with LF and no BOM;
- 'How it works' with a Mermaid flowchart of TemplateRenderer.render and write, TextFile.read, normalise and write, and the two error families;
- the placeholder syntax {{ dotted.kebab.path }}, with its list index and its scalar rule;
- the code graph, the structure tree, usage, testing (uv run pytest tests/managed -n 2) and related documentation, linking ../models/managed/README.md.
Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/managed`. Do not change src/hscaffold/README.md or any other container README: the integration redraws them. Read the code written by K05 and K06, and describe only what it does.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the Template and RenderedFile models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/managed/templates/test_template.py",
      "tests/models/managed/rendered_files/test_rendered_file.py"
    ],
    "brief": "Write the tests of the two Pydantic models that template rendering uses (D37, AGENT.md 'Pydantic models' and 'Tests'). Template is the input: one template's id, version and file. RenderedFile is the output: the rendered text with its template id and version, for the manifest. Specifications: REQ-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md (criterion 4: the id and version are returned for the manifest), E-F3-01 docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (files[].template is the template id and its version), I-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md (the render output: the text, its template id and version), D37 docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md.\n\nWrite one Test<Model> class per file, TestTemplate and TestRenderedFile, each with the six required tests: test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (use pytest.mark.parametrize, one case per field and bad value, and assert the specific exception), test_rejects_unknown_keys and test_round_trip. Both models have no default, so:\n- test_defaults asserts that every field is required (Model.model_fields[name].is_required()).\n- test_none_becomes_the_default asserts that None for each field is refused with that field's exception.\n\nKeep RenderedFile.text byte for byte: a text with leading or trailing spaces, CRLF or an empty string comes back unchanged. Use the existing model tests as examples: tests/models/registry/entries/test_entry.py. Follow the test rules of AGENT.md: no __init__.py, test names written as sentences, no mocks.\n\nInterface (the tests and the code meet on it): Module hscaffold.models.managed.templates.template\n  class Template(pydantic.BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    id: str = Field(description=...)        # required, no default\n    version: str = Field(description=...)   # required, no default\n    path: pathlib.Path = Field(description=...)  # required, no default; the template file on disk\n    @field_validator(\"id\", mode=\"before\") validate_id(cls, value: JsonValue) -> str: a str, stripped, non-empty; else raises SETemplateInvalidId (None, bool, int, \"\", \"   \" refused)\n    @field_validator(\"version\", mode=\"before\") validate_version(cls, value: JsonValue) -> str: a str, stripped, non-empty; else raises SETemplateInvalidVersion\n    @field_validator(\"path\", mode=\"before\") validate_path(cls, value: JsonValue) -> Path: a pathlib.Path kept as it is, or a str stripped and non-empty returned as Path; else raises SETemplateInvalidPath (None, bool, int, \"\", \"   \" refused)\nModule hscaffold.models.managed.templates.exceptions (its __init__.py re-exports, sorted __all__), defined in template_exceptions.py:\n  class SEInvalidTemplateException(hscaffold.exceptions.SEInvalidModelException)\n  class SETemplateInvalidId(SEInvalidTemplateException)\n  class SETemplateInvalidPath(SEInvalidTemplateException)\n  class SETemplateInvalidVersion(SEInvalidTemplateException)\n\nModule hscaffold.models.managed.rendered_files.rendered_file\n  class RenderedFile(pydantic.BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    text: str = Field(description=...)              # required; any str kept byte for byte: not stripped, may be empty\n    template_id: str = Field(description=...)       # required; a str, stripped, non-empty\n    template_version: str = Field(description=...)  # required; a str, stripped, non-empty\n    @field_validator(\"text\", mode=\"before\") validate_text(cls, value: JsonValue) -> str: else raises SERenderedFileInvalidText (None, bool, int refused)\n    @field_validator(\"template_id\", mode=\"before\") validate_template_id(cls, value: JsonValue) -> str: else raises SERenderedFileInvalidTemplateId\n    @field_validator(\"template_version\", mode=\"before\") validate_template_version(cls, value: JsonValue) -> str: else raises SERenderedFileInvalidTemplateVersion\nModule hscaffold.models.managed.rendered_files.exceptions (its __init__.py re-exports, sorted __all__), defined in rendered_file_exceptions.py:\n  class SEInvalidRenderedFileException(hscaffold.exceptions.SEInvalidModelException)\n  class SERenderedFileInvalidTemplateId(SEInvalidRenderedFileException)\n  class SERenderedFileInvalidTemplateVersion(SEInvalidRenderedFileException)\n  class SERenderedFileInvalidText(SEInvalidRenderedFileException)\n\nEvery exception is built as Exception(cause: str, action: str), the constructor of SEException, and is raised directly by the validator, so it escapes model_validate unwrapped, as the models of models/registry do. An unknown key raises pydantic.ValidationError (extra=\"forbid\"). Round trip: Model.model_validate(model.model_dump()) == model, and Model.model_validate_json(model.model_dump_json()) == model.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/models/managed/templates/test_template.py tests/models/managed/rendered_files/test_rendered_file.py` reports only the expected import errors of hscaffold.models.managed.* (not written yet), and `uv run ruff check tests/models/managed` passes.",
    "interface": "Module hscaffold.models.managed.templates.template\n  class Template(pydantic.BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    id: str = Field(description=...)        # required, no default\n    version: str = Field(description=...)   # required, no default\n    path: pathlib.Path = Field(description=...)  # required, no default; the template file on disk\n    @field_validator(\"id\", mode=\"before\") validate_id(cls, value: JsonValue) -> str: a str, stripped, non-empty; else raises SETemplateInvalidId (None, bool, int, \"\", \"   \" refused)\n    @field_validator(\"version\", mode=\"before\") validate_version(cls, value: JsonValue) -> str: a str, stripped, non-empty; else raises SETemplateInvalidVersion\n    @field_validator(\"path\", mode=\"before\") validate_path(cls, value: JsonValue) -> Path: a pathlib.Path kept as it is, or a str stripped and non-empty returned as Path; else raises SETemplateInvalidPath (None, bool, int, \"\", \"   \" refused)\nModule hscaffold.models.managed.templates.exceptions (its __init__.py re-exports, sorted __all__), defined in template_exceptions.py:\n  class SEInvalidTemplateException(hscaffold.exceptions.SEInvalidModelException)\n  class SETemplateInvalidId(SEInvalidTemplateException)\n  class SETemplateInvalidPath(SEInvalidTemplateException)\n  class SETemplateInvalidVersion(SEInvalidTemplateException)\n\nModule hscaffold.models.managed.rendered_files.rendered_file\n  class RenderedFile(pydantic.BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    text: str = Field(description=...)              # required; any str kept byte for byte: not stripped, may be empty\n    template_id: str = Field(description=...)       # required; a str, stripped, non-empty\n    template_version: str = Field(description=...)  # required; a str, stripped, non-empty\n    @field_validator(\"text\", mode=\"before\") validate_text(cls, value: JsonValue) -> str: else raises SERenderedFileInvalidText (None, bool, int refused)\n    @field_validator(\"template_id\", mode=\"before\") validate_template_id(cls, value: JsonValue) -> str: else raises SERenderedFileInvalidTemplateId\n    @field_validator(\"template_version\", mode=\"before\") validate_template_version(cls, value: JsonValue) -> str: else raises SERenderedFileInvalidTemplateVersion\nModule hscaffold.models.managed.rendered_files.exceptions (its __init__.py re-exports, sorted __all__), defined in rendered_file_exceptions.py:\n  class SEInvalidRenderedFileException(hscaffold.exceptions.SEInvalidModelException)\n  class SERenderedFileInvalidTemplateId(SEInvalidRenderedFileException)\n  class SERenderedFileInvalidTemplateVersion(SEInvalidRenderedFileException)\n  class SERenderedFileInvalidText(SEInvalidRenderedFileException)\n\nEvery exception is built as Exception(cause: str, action: str), the constructor of SEException, and is raised directly by the validator, so it escapes model_validate unwrapped, as the models of models/registry do. An unknown key raises pydantic.ValidationError (extra=\"forbid\"). Round trip: Model.model_validate(model.model_dump()) == model, and Model.model_validate_json(model.model_dump_json()) == model.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of TextFile and the managed error families",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/managed/texts/test_text_file.py",
      "tests/managed/exceptions/test_template_errors.py",
      "tests/managed/exceptions/test_text_file_errors.py"
    ],
    "brief": "Write the tests of TextFile, the one class that reads and writes the text of managed files and templates, and of the two error families of src/hscaffold/managed/exceptions/. Specifications: REQ-T07-05 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md (criterion 1: written with \\n and as UTF-8 with no byte order mark; criterion 6: a text that is not valid UTF-8 is an error that names the file), REQ-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md (the same bytes on every system), I-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md (SETemplateVariableMissing, SETemplateNotFound), the Platforms budget docs/specs/05-non-functional/platforms.md (0 bytes differ between systems).\n\nIn tests/managed/texts/test_text_file.py, write one TestTextFile class, with real files in tmp_path and no mocks. Assert raw bytes with Path.read_bytes() so that the tests hold on Windows too. Cases:\n- normalise turns CRLF, CR and LF into LF, removes one leading BOM, and changes nothing else: no strip, no newline added.\n- write gives exactly normalise(text).encode('utf-8'): no b'\\r', no b'\\xef\\xbb\\xbf', non-ASCII text such as 'é' and '✓' kept. It creates the missing parent folders.\n- write raises SETextFileUnwritable, with the path in error.cause, when the target is an existing folder.\n- read returns the normalised text of a file written with CRLF and a BOM.\n- read raises SETextFileUnreadable, with the path in error.cause, for: a missing file, a folder, and invalid UTF-8 such as b'\\xff\\xfe\\x00bad'.\n- Writing the same text twice gives identical bytes.\n\nIn tests/managed/exceptions/, write TestTemplateErrors and TestTextFileErrors. Assert:\n- the hierarchy;\n- that each class is exported by hscaffold.managed.exceptions;\n- that EXIT_CODE is ExitCode.FAILURE;\n- that message is the cause and the action, one per line.\nFollow tests/terminal/exceptions/test_terminal_errors.py as an example. Follow the test rules of AGENT.md: no __init__.py, one Test class per file, test names written as sentences.\n\nInterface (the tests and the code meet on it): Module hscaffold.managed.texts.text_file\n  class TextFile\n    BYTE_ORDER_MARK: ClassVar[str] = \"﻿\"\n    ENCODING: ClassVar[str] = \"utf-8\"\n    LINE_END: ClassVar[str] = \"\\n\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def normalise(self, text: str) -> str\n        Removes one leading BOM (\"﻿\"), then turns \"\\r\\n\" into \"\\n\", then any remaining \"\\r\" into \"\\n\". Nothing else changes: no strip, no trailing line end added.\n    def read(self, path: Path) -> str\n        Reads the bytes of path, decodes them as strict UTF-8 and returns normalise(text).\n        Raises SETextFileUnreadable, its cause naming str(path), when the path does not exist, is a folder, cannot be read (OSError) or is not valid UTF-8 (UnicodeDecodeError), chained with `from error`.\n    def write(self, path: Path, text: str) -> None\n        Creates the missing parent folders, then writes normalise(text).encode(\"utf-8\") as bytes: LF only, no BOM, no newline translation on any system.\n        Raises SETextFileUnwritable, its cause naming str(path), on OSError (such as path being an existing folder), chained with `from error`.\n\nModule hscaffold.managed.exceptions (its __init__.py re-exports every class below in a sorted __all__)\n  template_errors.py:\n    class SETemplateError(hscaffold.exceptions.SEError)                # base of the family\n    class SETemplateNotFound(SETemplateError)          # a template id that no template given holds\n    class SETemplateVariableInvalid(SETemplateError)   # a variable whose value is a mapping or a list, not a scalar\n    class SETemplateVariableMissing(SETemplateError)   # a variable the configuration does not hold\n  text_file_errors.py:\n    class SETextFileError(hscaffold.exceptions.SEError)                # base of the family\n    class SETextFileUnreadable(SETextFileError)\n    class SETextFileUnwritable(SETextFileError)\nEvery class keeps SEError's constructor (cause: str, action: str), its message property (cause, then a line break, then action) and its EXIT_CODE, ExitCode.FAILURE (hscaffold.exceptions.enums.ExitCode).",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/managed/texts/test_text_file.py tests/managed/exceptions/test_template_errors.py tests/managed/exceptions/test_text_file_errors.py` reports only the expected import errors of hscaffold.managed.texts.text_file and hscaffold.managed.exceptions (not written yet), and `uv run ruff check tests/managed/texts tests/managed/exceptions` passes.",
    "interface": "Module hscaffold.managed.texts.text_file\n  class TextFile\n    BYTE_ORDER_MARK: ClassVar[str] = \"﻿\"\n    ENCODING: ClassVar[str] = \"utf-8\"\n    LINE_END: ClassVar[str] = \"\\n\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def normalise(self, text: str) -> str\n        Removes one leading BOM (\"﻿\"), then turns \"\\r\\n\" into \"\\n\", then any remaining \"\\r\" into \"\\n\". Nothing else changes: no strip, no trailing line end added.\n    def read(self, path: Path) -> str\n        Reads the bytes of path, decodes them as strict UTF-8 and returns normalise(text).\n        Raises SETextFileUnreadable, its cause naming str(path), when the path does not exist, is a folder, cannot be read (OSError) or is not valid UTF-8 (UnicodeDecodeError), chained with `from error`.\n    def write(self, path: Path, text: str) -> None\n        Creates the missing parent folders, then writes normalise(text).encode(\"utf-8\") as bytes: LF only, no BOM, no newline translation on any system.\n        Raises SETextFileUnwritable, its cause naming str(path), on OSError (such as path being an existing folder), chained with `from error`.\n\nModule hscaffold.managed.exceptions (its __init__.py re-exports every class below in a sorted __all__)\n  template_errors.py:\n    class SETemplateError(hscaffold.exceptions.SEError)                # base of the family\n    class SETemplateNotFound(SETemplateError)          # a template id that no template given holds\n    class SETemplateVariableInvalid(SETemplateError)   # a variable whose value is a mapping or a list, not a scalar\n    class SETemplateVariableMissing(SETemplateError)   # a variable the configuration does not hold\n  text_file_errors.py:\n    class SETextFileError(hscaffold.exceptions.SEError)                # base of the family\n    class SETextFileUnreadable(SETextFileError)\n    class SETextFileUnwritable(SETextFileError)\nEvery class keeps SEError's constructor (cause: str, action: str), its message property (cause, then a line break, then action) and its EXIT_CODE, ExitCode.FAILURE (hscaffold.exceptions.enums.ExitCode).",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of TemplateRenderer",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/managed/templates/test_template_renderer.py",
      "tests/managed/templates/conftest.py"
    ],
    "brief": "Write the tests of TemplateRenderer, which renders a template with the project's validated harness.yaml and can write the result. Specifications: REQ-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md, REQ-T07-05 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md, I-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md (the render operation and its errors), E-F3-01 docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md, D15 docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md, the Platforms budget docs/specs/05-non-functional/platforms.md. Acceptance criteria 1 to 7 of docs/tickets/T1.01/TICKET.md.\n\nIn tests/managed/templates/conftest.py, write a fixture that builds a valid HarnessConfig with HarnessConfigFile().validate(data) (src/hscaffold/config/harness_config_file.py). Take a valid data mapping from tests/config/test_harness_config_file.py and the models in src/hscaffold/models/config/. Write templates into tmp_path with Path.write_bytes, so that the line endings are exactly the ones a test chooses.\n\nIn test_template_renderer.py, write one TestTemplateRenderer class with these tests:\n- (AC1, AC5) A template with placeholders such as {{ project.name }} and {{git.host}} (check the real keys of the models), written with CRLF and a BOM, gives a file whose bytes equal an expected bytes literal: UTF-8, \\n only, no BOM. This holds on any system.\n- (AC2) A placeholder whose key is absent, such as {{ project.missing-key }}, raises SETemplateVariableMissing, and error.cause holds both the variable name and the template id. write() with the same template leaves the target path and its parent folder absent. An optional key that is None in the dumped configuration is also missing.\n- (AC3) render returns a RenderedFile whose template_id and template_version are those of the Template.\n- (AC4) Two renders of the same input are equal, and two writes give identical bytes.\n- (AC6) A template file holding invalid UTF-8 raises SETextFileUnreadable, with the template's path in error.cause.\n- (AC7) An unknown template id raises SETemplateNotFound, with the id in error.cause, and write() creates nothing.\n- A placeholder that resolves to a mapping or a list (such as {{ git }} or {{ languages }}) raises SETemplateVariableInvalid naming the variable and the template.\n- A list index segment such as {{ languages.0 }} renders the first language.\n- A boolean renders as true or false.\n- Text that is no placeholder is kept unchanged.\nUse real files and real classes, no unittest.mock. Follow the test rules of AGENT.md.\n\nInterface (the tests and the code meet on it): Module hscaffold.managed.templates.template_renderer\n  class TemplateRenderer\n    VARIABLE_PATTERN: ClassVar[Pattern[str]] = re.compile(r\"\\{\\{\\s*([a-z0-9][a-z0-9-]*(?:\\.[a-z0-9][a-z0-9-]*)*)\\s*\\}\\}\")\n    TRUE_TEXT: ClassVar[str] = \"true\"\n    FALSE_TEXT: ClassVar[str] = \"false\"\n    def __init__(self, templates: Sequence[Template], text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n        text_file defaults to TextFile().\n    def render(self, template_id: str, config: HarnessConfig) -> RenderedFile\n        1. Takes the first Template of `templates` whose id == template_id. If there is none, raises SETemplateNotFound, its cause naming template_id.\n        2. Reads its text with text_file.read(template.path). SETextFileUnreadable propagates unchanged, its cause naming the template's path.\n        3. data = config.model_dump(mode=\"json\") (kebab-case keys, as HarnessSection serialises them by alias). Each match of VARIABLE_PATTERN, such as \"{{ project.name }}\" or \"{{git.host}}\", is a dotted path: a segment is a mapping key, or a decimal index into a list. A key that is absent, an index out of range, or a value of None raises SETemplateVariableMissing; a value that is a mapping or a list raises SETemplateVariableInvalid. Both causes name the variable (the dotted path) and template_id. A str value is inserted as it is, a bool as TRUE_TEXT or FALSE_TEXT, an int or a float as str(value). Text that does not match the pattern is left unchanged.\n        4. Returns RenderedFile(text=text_file.normalise(substituted), template_id=template.id, template_version=template.version).\n        It writes no file and reads nothing but the template file and config: no environment variable, no clock, no command.\n    def write(self, template_id: str, config: HarnessConfig, path: Path) -> RenderedFile\n        Calls render, then text_file.write(path, rendered.text), and returns the RenderedFile. When render raises, nothing is created: neither path nor its parent folders.\n\nBuilt on these modules (K04 and K05 write them in this ticket):\n  hscaffold.models.managed.templates.template: class Template(BaseModel), frozen, extra=\"forbid\"; fields id: str, version: str, path: pathlib.Path, all required.\n  hscaffold.models.managed.rendered_files.rendered_file: class RenderedFile(BaseModel), frozen, extra=\"forbid\"; fields text: str (kept byte for byte), template_id: str, template_version: str, all required.\n  hscaffold.managed.texts.text_file: class TextFile with __init__(self, logger: Optional[Logger] = None) -> None; normalise(self, text: str) -> str, which removes one leading BOM and turns CRLF then CR into LF; read(self, path: Path) -> str, strict UTF-8 then normalised, which raises SETextFileUnreadable naming the path; write(self, path: Path, text: str) -> None, which creates the parent folders, writes normalise(text) as UTF-8 bytes and raises SETextFileUnwritable naming the path.\n  hscaffold.managed.exceptions re-exports SETemplateError(SEError), SETemplateNotFound(SETemplateError), SETemplateVariableInvalid(SETemplateError), SETemplateVariableMissing(SETemplateError), SETextFileError(SEError), SETextFileUnreadable(SETextFileError) and SETextFileUnwritable(SETextFileError). Each is built as (cause: str, action: str).\n  Existing, unchanged: hscaffold.models.config.harness_config.harness_config.HarnessConfig (the validated harness.yaml, a frozen HarnessSection that serialises kebab-case keys by alias) and hscaffold.config.harness_config_file.HarnessConfigFile, with validate(self, data: JsonValue) -> HarnessConfig.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/managed/templates/test_template_renderer.py` reports only the expected import errors of hscaffold.managed.templates.template_renderer, hscaffold.managed.texts.text_file, hscaffold.managed.exceptions and hscaffold.models.managed.* (not written yet), and `uv run ruff check tests/managed/templates` passes.",
    "interface": "Module hscaffold.managed.templates.template_renderer\n  class TemplateRenderer\n    VARIABLE_PATTERN: ClassVar[Pattern[str]] = re.compile(r\"\\{\\{\\s*([a-z0-9][a-z0-9-]*(?:\\.[a-z0-9][a-z0-9-]*)*)\\s*\\}\\}\")\n    TRUE_TEXT: ClassVar[str] = \"true\"\n    FALSE_TEXT: ClassVar[str] = \"false\"\n    def __init__(self, templates: Sequence[Template], text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n        text_file defaults to TextFile().\n    def render(self, template_id: str, config: HarnessConfig) -> RenderedFile\n        1. Takes the first Template of `templates` whose id == template_id. If there is none, raises SETemplateNotFound, its cause naming template_id.\n        2. Reads its text with text_file.read(template.path). SETextFileUnreadable propagates unchanged, its cause naming the template's path.\n        3. data = config.model_dump(mode=\"json\") (kebab-case keys, as HarnessSection serialises them by alias). Each match of VARIABLE_PATTERN, such as \"{{ project.name }}\" or \"{{git.host}}\", is a dotted path: a segment is a mapping key, or a decimal index into a list. A key that is absent, an index out of range, or a value of None raises SETemplateVariableMissing; a value that is a mapping or a list raises SETemplateVariableInvalid. Both causes name the variable (the dotted path) and template_id. A str value is inserted as it is, a bool as TRUE_TEXT or FALSE_TEXT, an int or a float as str(value). Text that does not match the pattern is left unchanged.\n        4. Returns RenderedFile(text=text_file.normalise(substituted), template_id=template.id, template_version=template.version).\n        It writes no file and reads nothing but the template file and config: no environment variable, no clock, no command.\n    def write(self, template_id: str, config: HarnessConfig, path: Path) -> RenderedFile\n        Calls render, then text_file.write(path, rendered.text), and returns the RenderedFile. When render raises, nothing is created: neither path nor its parent folders.\n\nBuilt on these modules (K04 and K05 write them in this ticket):\n  hscaffold.models.managed.templates.template: class Template(BaseModel), frozen, extra=\"forbid\"; fields id: str, version: str, path: pathlib.Path, all required.\n  hscaffold.models.managed.rendered_files.rendered_file: class RenderedFile(BaseModel), frozen, extra=\"forbid\"; fields text: str (kept byte for byte), template_id: str, template_version: str, all required.\n  hscaffold.managed.texts.text_file: class TextFile with __init__(self, logger: Optional[Logger] = None) -> None; normalise(self, text: str) -> str, which removes one leading BOM and turns CRLF then CR into LF; read(self, path: Path) -> str, strict UTF-8 then normalised, which raises SETextFileUnreadable naming the path; write(self, path: Path, text: str) -> None, which creates the parent folders, writes normalise(text) as UTF-8 bytes and raises SETextFileUnwritable naming the path.\n  hscaffold.managed.exceptions re-exports SETemplateError(SEError), SETemplateNotFound(SETemplateError), SETemplateVariableInvalid(SETemplateError), SETemplateVariableMissing(SETemplateError), SETextFileError(SEError), SETextFileUnreadable(SETextFileError) and SETextFileUnwritable(SETextFileError). Each is built as (cause: str, action: str).\n  Existing, unchanged: hscaffold.models.config.harness_config.harness_config.HarnessConfig (the validated harness.yaml, a frozen HarnessSection that serialises kebab-case keys by alias) and hscaffold.config.harness_config_file.HarnessConfigFile, with validate(self, data: JsonValue) -> HarnessConfig.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Template and RenderedFile models with their exceptions",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/models/managed/__init__.py",
      "src/hscaffold/models/managed/templates/__init__.py",
      "src/hscaffold/models/managed/templates/template.py",
      "src/hscaffold/models/managed/templates/exceptions/__init__.py",
      "src/hscaffold/models/managed/templates/exceptions/template_exceptions.py",
      "src/hscaffold/models/managed/rendered_files/__init__.py",
      "src/hscaffold/models/managed/rendered_files/rendered_file.py",
      "src/hscaffold/models/managed/rendered_files/exceptions/__init__.py",
      "src/hscaffold/models/managed/rendered_files/exceptions/rendered_file_exceptions.py"
    ],
    "brief": "Create the models package of the managed-files domain, src/hscaffold/models/managed/ (D37, AGENT.md 'Models (D37)', 'Pydantic models', 'Exceptions' and 'File shape'), so that the tests of K01 pass. Specifications: REQ-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md (criterion 4), E-F3-01 docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md, I-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md, D37 docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md, the repository layout docs/specs/03-technical/repository-layout.md.\n\nFollow src/hscaffold/models/registry/entries/entry.py and its exceptions/ package as the example. Rules:\n- One class per file, and every field with a Field(description=...).\n- Each validator is mode=\"before\", without @classmethod, and raises its field's exception with a message of the 'Invalid <field>: {value!r}.' then 'Must be ...' shape.\n- Google docstrings with Attributes:, Args:, Returns: and Raises:.\n- The models import only hscaffold.models and hscaffold.exceptions, never log, and never print.\n- Each exceptions/__init__.py re-exports its classes in a sorted __all__.\n- The model base exception comes first in its file, then the others sorted by name.\n- RenderedFile.text is content: it is never stripped, and an empty string is accepted.\n\nInterface (the tests and the code meet on it): Module hscaffold.models.managed.templates.template\n  class Template(pydantic.BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    id: str = Field(description=...)        # required, no default\n    version: str = Field(description=...)   # required, no default\n    path: pathlib.Path = Field(description=...)  # required, no default; the template file on disk\n    @field_validator(\"id\", mode=\"before\") validate_id(cls, value: JsonValue) -> str: a str, stripped, non-empty; else raises SETemplateInvalidId (None, bool, int, \"\", \"   \" refused)\n    @field_validator(\"version\", mode=\"before\") validate_version(cls, value: JsonValue) -> str: a str, stripped, non-empty; else raises SETemplateInvalidVersion\n    @field_validator(\"path\", mode=\"before\") validate_path(cls, value: JsonValue) -> Path: a pathlib.Path kept as it is, or a str stripped and non-empty returned as Path; else raises SETemplateInvalidPath (None, bool, int, \"\", \"   \" refused)\nModule hscaffold.models.managed.templates.exceptions (its __init__.py re-exports, sorted __all__), defined in template_exceptions.py:\n  class SEInvalidTemplateException(hscaffold.exceptions.SEInvalidModelException)\n  class SETemplateInvalidId(SEInvalidTemplateException)\n  class SETemplateInvalidPath(SEInvalidTemplateException)\n  class SETemplateInvalidVersion(SEInvalidTemplateException)\n\nModule hscaffold.models.managed.rendered_files.rendered_file\n  class RenderedFile(pydantic.BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    text: str = Field(description=...)              # required; any str kept byte for byte: not stripped, may be empty\n    template_id: str = Field(description=...)       # required; a str, stripped, non-empty\n    template_version: str = Field(description=...)  # required; a str, stripped, non-empty\n    @field_validator(\"text\", mode=\"before\") validate_text(cls, value: JsonValue) -> str: else raises SERenderedFileInvalidText (None, bool, int refused)\n    @field_validator(\"template_id\", mode=\"before\") validate_template_id(cls, value: JsonValue) -> str: else raises SERenderedFileInvalidTemplateId\n    @field_validator(\"template_version\", mode=\"before\") validate_template_version(cls, value: JsonValue) -> str: else raises SERenderedFileInvalidTemplateVersion\nModule hscaffold.models.managed.rendered_files.exceptions (its __init__.py re-exports, sorted __all__), defined in rendered_file_exceptions.py:\n  class SEInvalidRenderedFileException(hscaffold.exceptions.SEInvalidModelException)\n  class SERenderedFileInvalidTemplateId(SEInvalidRenderedFileException)\n  class SERenderedFileInvalidTemplateVersion(SEInvalidRenderedFileException)\n  class SERenderedFileInvalidText(SEInvalidRenderedFileException)\n\nEvery exception is built as Exception(cause: str, action: str), the constructor of SEException, and is raised directly by the validator, so it escapes model_validate unwrapped, as the models of models/registry do. An unknown key raises pydantic.ValidationError (extra=\"forbid\"). Round trip: Model.model_validate(model.model_dump()) == model, and Model.model_validate_json(model.model_dump_json()) == model.",
    "done_when": "`uv run pytest tests/models/managed -n 2` passes; `uv run pytest tests/conventions -n 2` and `uv run pytest tests/exceptions -n 2` pass; `uv run ruff check src/hscaffold/models/managed`, `uv run ruff format --check src/hscaffold/models/managed` and `uv run mypy src/hscaffold/models/managed` pass.",
    "interface": "Module hscaffold.models.managed.templates.template\n  class Template(pydantic.BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    id: str = Field(description=...)        # required, no default\n    version: str = Field(description=...)   # required, no default\n    path: pathlib.Path = Field(description=...)  # required, no default; the template file on disk\n    @field_validator(\"id\", mode=\"before\") validate_id(cls, value: JsonValue) -> str: a str, stripped, non-empty; else raises SETemplateInvalidId (None, bool, int, \"\", \"   \" refused)\n    @field_validator(\"version\", mode=\"before\") validate_version(cls, value: JsonValue) -> str: a str, stripped, non-empty; else raises SETemplateInvalidVersion\n    @field_validator(\"path\", mode=\"before\") validate_path(cls, value: JsonValue) -> Path: a pathlib.Path kept as it is, or a str stripped and non-empty returned as Path; else raises SETemplateInvalidPath (None, bool, int, \"\", \"   \" refused)\nModule hscaffold.models.managed.templates.exceptions (its __init__.py re-exports, sorted __all__), defined in template_exceptions.py:\n  class SEInvalidTemplateException(hscaffold.exceptions.SEInvalidModelException)\n  class SETemplateInvalidId(SEInvalidTemplateException)\n  class SETemplateInvalidPath(SEInvalidTemplateException)\n  class SETemplateInvalidVersion(SEInvalidTemplateException)\n\nModule hscaffold.models.managed.rendered_files.rendered_file\n  class RenderedFile(pydantic.BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    text: str = Field(description=...)              # required; any str kept byte for byte: not stripped, may be empty\n    template_id: str = Field(description=...)       # required; a str, stripped, non-empty\n    template_version: str = Field(description=...)  # required; a str, stripped, non-empty\n    @field_validator(\"text\", mode=\"before\") validate_text(cls, value: JsonValue) -> str: else raises SERenderedFileInvalidText (None, bool, int refused)\n    @field_validator(\"template_id\", mode=\"before\") validate_template_id(cls, value: JsonValue) -> str: else raises SERenderedFileInvalidTemplateId\n    @field_validator(\"template_version\", mode=\"before\") validate_template_version(cls, value: JsonValue) -> str: else raises SERenderedFileInvalidTemplateVersion\nModule hscaffold.models.managed.rendered_files.exceptions (its __init__.py re-exports, sorted __all__), defined in rendered_file_exceptions.py:\n  class SEInvalidRenderedFileException(hscaffold.exceptions.SEInvalidModelException)\n  class SERenderedFileInvalidTemplateId(SEInvalidRenderedFileException)\n  class SERenderedFileInvalidTemplateVersion(SEInvalidRenderedFileException)\n  class SERenderedFileInvalidText(SEInvalidRenderedFileException)\n\nEvery exception is built as Exception(cause: str, action: str), the constructor of SEException, and is raised directly by the validator, so it escapes model_validate unwrapped, as the models of models/registry do. An unknown key raises pydantic.ValidationError (extra=\"forbid\"). Round trip: Model.model_validate(model.model_dump()) == model, and Model.model_validate_json(model.model_dump_json()) == model.",
    "wave": 2
  },
  {
    "id": "K05",
    "title": "TextFile and the managed error families",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/managed/texts/__init__.py",
      "src/hscaffold/managed/texts/text_file.py",
      "src/hscaffold/managed/exceptions/__init__.py",
      "src/hscaffold/managed/exceptions/template_errors.py",
      "src/hscaffold/managed/exceptions/text_file_errors.py"
    ],
    "brief": "Write TextFile, the one class that reads and writes the text of templates and managed files, and the two error families of the managed domain, so that the tests of K02 pass. Specifications: REQ-T07-05 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md (criteria 1 and 6), REQ-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md (the same bytes on every system), I-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md (SETemplateVariableMissing, SETemplateNotFound), the Platforms budget docs/specs/05-non-functional/platforms.md, the repository layout docs/specs/03-technical/repository-layout.md (managed/ holds templates, rendering, manifest, overrides and drift).\n\nFollow src/hscaffold/config/harness_config_file.py and src/hscaffold/config/exceptions/harness_file_errors.py as examples. AGENT.md rules that apply:\n- The class logs through its logger, its last constructor argument: DEBUG for the steps, INFO for what was written or read, ERROR just before each raise. Log only paths and type(error).__name__, never the text.\n- Exceptions are raised with `from error`, and multi-sentence messages follow the 'Messages' rules.\n- Read bytes and decode them as 'utf-8', and write bytes, so that no newline translation happens on Windows.\n- Constants are ClassVars, and the file has the two banners.\n- The family base comes first in its *_errors.py file, then the others sorted by name.\n- exceptions/__init__.py re-exports every class in a sorted __all__.\n- Nothing sits at module level.\n- Docstrings are in British English ('normalise').\nThe test tests/exceptions/test_exception_catalog.py must keep passing.\n\nInterface (the tests and the code meet on it): Module hscaffold.managed.texts.text_file\n  class TextFile\n    BYTE_ORDER_MARK: ClassVar[str] = \"﻿\"\n    ENCODING: ClassVar[str] = \"utf-8\"\n    LINE_END: ClassVar[str] = \"\\n\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def normalise(self, text: str) -> str\n        Removes one leading BOM (\"﻿\"), then turns \"\\r\\n\" into \"\\n\", then any remaining \"\\r\" into \"\\n\". Nothing else changes: no strip, no trailing line end added.\n    def read(self, path: Path) -> str\n        Reads the bytes of path, decodes them as strict UTF-8 and returns normalise(text).\n        Raises SETextFileUnreadable, its cause naming str(path), when the path does not exist, is a folder, cannot be read (OSError) or is not valid UTF-8 (UnicodeDecodeError), chained with `from error`.\n    def write(self, path: Path, text: str) -> None\n        Creates the missing parent folders, then writes normalise(text).encode(\"utf-8\") as bytes: LF only, no BOM, no newline translation on any system.\n        Raises SETextFileUnwritable, its cause naming str(path), on OSError (such as path being an existing folder), chained with `from error`.\n\nModule hscaffold.managed.exceptions (its __init__.py re-exports every class below in a sorted __all__)\n  template_errors.py:\n    class SETemplateError(hscaffold.exceptions.SEError)                # base of the family\n    class SETemplateNotFound(SETemplateError)          # a template id that no template given holds\n    class SETemplateVariableInvalid(SETemplateError)   # a variable whose value is a mapping or a list, not a scalar\n    class SETemplateVariableMissing(SETemplateError)   # a variable the configuration does not hold\n  text_file_errors.py:\n    class SETextFileError(hscaffold.exceptions.SEError)                # base of the family\n    class SETextFileUnreadable(SETextFileError)\n    class SETextFileUnwritable(SETextFileError)\nEvery class keeps SEError's constructor (cause: str, action: str), its message property (cause, then a line break, then action) and its EXIT_CODE, ExitCode.FAILURE (hscaffold.exceptions.enums.ExitCode).",
    "done_when": "`uv run pytest tests/managed/texts tests/managed/exceptions -n 2` passes; `uv run pytest tests/conventions -n 2` and `uv run pytest tests/exceptions -n 2` pass; `uv run ruff check src/hscaffold/managed`, `uv run ruff format --check src/hscaffold/managed/texts src/hscaffold/managed/exceptions` and `uv run mypy src/hscaffold/managed` pass.",
    "interface": "Module hscaffold.managed.texts.text_file\n  class TextFile\n    BYTE_ORDER_MARK: ClassVar[str] = \"﻿\"\n    ENCODING: ClassVar[str] = \"utf-8\"\n    LINE_END: ClassVar[str] = \"\\n\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def normalise(self, text: str) -> str\n        Removes one leading BOM (\"﻿\"), then turns \"\\r\\n\" into \"\\n\", then any remaining \"\\r\" into \"\\n\". Nothing else changes: no strip, no trailing line end added.\n    def read(self, path: Path) -> str\n        Reads the bytes of path, decodes them as strict UTF-8 and returns normalise(text).\n        Raises SETextFileUnreadable, its cause naming str(path), when the path does not exist, is a folder, cannot be read (OSError) or is not valid UTF-8 (UnicodeDecodeError), chained with `from error`.\n    def write(self, path: Path, text: str) -> None\n        Creates the missing parent folders, then writes normalise(text).encode(\"utf-8\") as bytes: LF only, no BOM, no newline translation on any system.\n        Raises SETextFileUnwritable, its cause naming str(path), on OSError (such as path being an existing folder), chained with `from error`.\n\nModule hscaffold.managed.exceptions (its __init__.py re-exports every class below in a sorted __all__)\n  template_errors.py:\n    class SETemplateError(hscaffold.exceptions.SEError)                # base of the family\n    class SETemplateNotFound(SETemplateError)          # a template id that no template given holds\n    class SETemplateVariableInvalid(SETemplateError)   # a variable whose value is a mapping or a list, not a scalar\n    class SETemplateVariableMissing(SETemplateError)   # a variable the configuration does not hold\n  text_file_errors.py:\n    class SETextFileError(hscaffold.exceptions.SEError)                # base of the family\n    class SETextFileUnreadable(SETextFileError)\n    class SETextFileUnwritable(SETextFileError)\nEvery class keeps SEError's constructor (cause: str, action: str), its message property (cause, then a line break, then action) and its EXIT_CODE, ExitCode.FAILURE (hscaffold.exceptions.enums.ExitCode).",
    "wave": 2
  },
  {
    "id": "K06",
    "title": "TemplateRenderer: render a template with harness.yaml and write it",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K04",
      "K05"
    ],
    "files": [
      "src/hscaffold/managed/templates/__init__.py",
      "src/hscaffold/managed/templates/template_renderer.py"
    ],
    "brief": "Write TemplateRenderer, the render operation of I-T07-01. It takes a template by its id, puts the values of the project's validated harness.yaml in its placeholders, returns the text with the template's id and version, and can write the result. Make the tests of K03 pass. Specifications: REQ-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md (criteria 1, 2, 4 and 6), REQ-T07-05 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md (criteria 1 and 6), I-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md (render, SETemplateVariableMissing, SETemplateNotFound), E-F3-01 docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md, D15 docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md, the repository layout docs/specs/03-technical/repository-layout.md, the Platforms budget docs/specs/05-non-functional/platforms.md.\n\nUse only the standard library (re) for the placeholders: no new dependency, and pyproject.toml and uv.lock stay unchanged.\n\nAGENT.md rules that apply:\n- One class in the file, constants as ClassVars, and the two banners with sync methods before async ones.\n- The logger is the last constructor argument, and src/ never passes a logger when it creates TextFile.\n- Logs are lazy: DEBUG for the lookup and each variable decision (log the variable name, never its value), INFO for what was rendered and written, ERROR just before each raise.\n- Messages name the variable and the template, one sentence per line.\n- Exceptions are imported from hscaffold.managed.exceptions.\n- Google docstrings in British English.\n- No @classmethod, no print, nothing at module level.\nThe renderer reads nothing but the template file and the config: no environment variable, no clock, no command.\n\nInterface (the tests and the code meet on it): Module hscaffold.managed.templates.template_renderer\n  class TemplateRenderer\n    VARIABLE_PATTERN: ClassVar[Pattern[str]] = re.compile(r\"\\{\\{\\s*([a-z0-9][a-z0-9-]*(?:\\.[a-z0-9][a-z0-9-]*)*)\\s*\\}\\}\")\n    TRUE_TEXT: ClassVar[str] = \"true\"\n    FALSE_TEXT: ClassVar[str] = \"false\"\n    def __init__(self, templates: Sequence[Template], text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n        text_file defaults to TextFile().\n    def render(self, template_id: str, config: HarnessConfig) -> RenderedFile\n        1. Takes the first Template of `templates` whose id == template_id. If there is none, raises SETemplateNotFound, its cause naming template_id.\n        2. Reads its text with text_file.read(template.path). SETextFileUnreadable propagates unchanged, its cause naming the template's path.\n        3. data = config.model_dump(mode=\"json\") (kebab-case keys, as HarnessSection serialises them by alias). Each match of VARIABLE_PATTERN, such as \"{{ project.name }}\" or \"{{git.host}}\", is a dotted path: a segment is a mapping key, or a decimal index into a list. A key that is absent, an index out of range, or a value of None raises SETemplateVariableMissing; a value that is a mapping or a list raises SETemplateVariableInvalid. Both causes name the variable (the dotted path) and template_id. A str value is inserted as it is, a bool as TRUE_TEXT or FALSE_TEXT, an int or a float as str(value). Text that does not match the pattern is left unchanged.\n        4. Returns RenderedFile(text=text_file.normalise(substituted), template_id=template.id, template_version=template.version).\n        It writes no file and reads nothing but the template file and config: no environment variable, no clock, no command.\n    def write(self, template_id: str, config: HarnessConfig, path: Path) -> RenderedFile\n        Calls render, then text_file.write(path, rendered.text), and returns the RenderedFile. When render raises, nothing is created: neither path nor its parent folders.\n\nBuilt on these modules (K04 and K05 write them in this ticket):\n  hscaffold.models.managed.templates.template: class Template(BaseModel), frozen, extra=\"forbid\"; fields id: str, version: str, path: pathlib.Path, all required.\n  hscaffold.models.managed.rendered_files.rendered_file: class RenderedFile(BaseModel), frozen, extra=\"forbid\"; fields text: str (kept byte for byte), template_id: str, template_version: str, all required.\n  hscaffold.managed.texts.text_file: class TextFile with __init__(self, logger: Optional[Logger] = None) -> None; normalise(self, text: str) -> str, which removes one leading BOM and turns CRLF then CR into LF; read(self, path: Path) -> str, strict UTF-8 then normalised, which raises SETextFileUnreadable naming the path; write(self, path: Path, text: str) -> None, which creates the parent folders, writes normalise(text) as UTF-8 bytes and raises SETextFileUnwritable naming the path.\n  hscaffold.managed.exceptions re-exports SETemplateError(SEError), SETemplateNotFound(SETemplateError), SETemplateVariableInvalid(SETemplateError), SETemplateVariableMissing(SETemplateError), SETextFileError(SEError), SETextFileUnreadable(SETextFileError) and SETextFileUnwritable(SETextFileError). Each is built as (cause: str, action: str).\n  Existing, unchanged: hscaffold.models.config.harness_config.harness_config.HarnessConfig (the validated harness.yaml, a frozen HarnessSection that serialises kebab-case keys by alias) and hscaffold.config.harness_config_file.HarnessConfigFile, with validate(self, data: JsonValue) -> HarnessConfig.",
    "done_when": "`uv run pytest tests/managed -n 2` passes; `uv run pytest tests/conventions -n 2` and `uv run pytest tests/exceptions -n 2` pass; `uv run ruff check src/hscaffold/managed/templates`, `uv run ruff format --check src/hscaffold/managed/templates` and `uv run mypy src/hscaffold/managed` pass.",
    "interface": "Module hscaffold.managed.templates.template_renderer\n  class TemplateRenderer\n    VARIABLE_PATTERN: ClassVar[Pattern[str]] = re.compile(r\"\\{\\{\\s*([a-z0-9][a-z0-9-]*(?:\\.[a-z0-9][a-z0-9-]*)*)\\s*\\}\\}\")\n    TRUE_TEXT: ClassVar[str] = \"true\"\n    FALSE_TEXT: ClassVar[str] = \"false\"\n    def __init__(self, templates: Sequence[Template], text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n        text_file defaults to TextFile().\n    def render(self, template_id: str, config: HarnessConfig) -> RenderedFile\n        1. Takes the first Template of `templates` whose id == template_id. If there is none, raises SETemplateNotFound, its cause naming template_id.\n        2. Reads its text with text_file.read(template.path). SETextFileUnreadable propagates unchanged, its cause naming the template's path.\n        3. data = config.model_dump(mode=\"json\") (kebab-case keys, as HarnessSection serialises them by alias). Each match of VARIABLE_PATTERN, such as \"{{ project.name }}\" or \"{{git.host}}\", is a dotted path: a segment is a mapping key, or a decimal index into a list. A key that is absent, an index out of range, or a value of None raises SETemplateVariableMissing; a value that is a mapping or a list raises SETemplateVariableInvalid. Both causes name the variable (the dotted path) and template_id. A str value is inserted as it is, a bool as TRUE_TEXT or FALSE_TEXT, an int or a float as str(value). Text that does not match the pattern is left unchanged.\n        4. Returns RenderedFile(text=text_file.normalise(substituted), template_id=template.id, template_version=template.version).\n        It writes no file and reads nothing but the template file and config: no environment variable, no clock, no command.\n    def write(self, template_id: str, config: HarnessConfig, path: Path) -> RenderedFile\n        Calls render, then text_file.write(path, rendered.text), and returns the RenderedFile. When render raises, nothing is created: neither path nor its parent folders.\n\nBuilt on these modules (K04 and K05 write them in this ticket):\n  hscaffold.models.managed.templates.template: class Template(BaseModel), frozen, extra=\"forbid\"; fields id: str, version: str, path: pathlib.Path, all required.\n  hscaffold.models.managed.rendered_files.rendered_file: class RenderedFile(BaseModel), frozen, extra=\"forbid\"; fields text: str (kept byte for byte), template_id: str, template_version: str, all required.\n  hscaffold.managed.texts.text_file: class TextFile with __init__(self, logger: Optional[Logger] = None) -> None; normalise(self, text: str) -> str, which removes one leading BOM and turns CRLF then CR into LF; read(self, path: Path) -> str, strict UTF-8 then normalised, which raises SETextFileUnreadable naming the path; write(self, path: Path, text: str) -> None, which creates the parent folders, writes normalise(text) as UTF-8 bytes and raises SETextFileUnwritable naming the path.\n  hscaffold.managed.exceptions re-exports SETemplateError(SEError), SETemplateNotFound(SETemplateError), SETemplateVariableInvalid(SETemplateError), SETemplateVariableMissing(SETemplateError), SETextFileError(SEError), SETextFileUnreadable(SETextFileError) and SETextFileUnwritable(SETextFileError). Each is built as (cause: str, action: str).\n  Existing, unchanged: hscaffold.models.config.harness_config.harness_config.HarnessConfig (the validated harness.yaml, a frozen HarnessSection that serialises kebab-case keys by alias) and hscaffold.config.harness_config_file.HarnessConfigFile, with validate(self, data: JsonValue) -> HarnessConfig.",
    "wave": 3
  },
  {
    "id": "K08",
    "title": "README and code graph of src/hscaffold/models/managed",
    "agent": "doc-writer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/models/managed/README.md",
      "src/hscaffold/models/managed/.graphify/graph.svg",
      "src/hscaffold/models/managed/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Write src/hscaffold/models/managed/README.md for the new models package of the managed-files domain, in the shape of the root README with the readme skill (.claude/skills/readme/), as src/hscaffold/models/config/README.md does (TKT-29). Describe the two models, Template (id, version, path) and RenderedFile (text, template_id, template_version), and their exceptions (SEInvalidTemplateException and SEInvalidRenderedFileException, with the field exceptions of each). Give:\n- the rules of each field;\n- a Mermaid diagram of how TemplateRenderer of src/hscaffold/managed/ uses them;\n- the code graph, the structure tree, usage and testing (uv run pytest tests/models/managed -n 2).\nLink the specifications: REQ-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md (criterion 4, the id and version for the manifest), E-F3-01 docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md, I-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md, D37 docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md.\nDraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/managed`. Do not change src/hscaffold/models/README.md or src/hscaffold/README.md: they are container READMEs, which the integration redraws. Read the code written by K04, and describe only what it does.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models/managed` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K07",
    "title": "README and code graph of src/hscaffold/managed",
    "agent": "doc-writer",
    "depends_on": [
      "K05",
      "K06"
    ],
    "files": [
      "src/hscaffold/managed/README.md",
      "src/hscaffold/managed/.graphify/graph.svg",
      "src/hscaffold/managed/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Rewrite src/hscaffold/managed/README.md, today a stub, in the shape of the root README with the readme skill (.claude/skills/readme/), as src/hscaffold/config/README.md does (TKT-29). It needs:\n- the header with badges, a status note (T1.01 delivers rendering and the text file; the manifest, overrides, drift and adapter templates come with T1.02 to T1.05), a table of contents and an overview;\n- a table of the specifications it delivers: REQ-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md, REQ-T07-05 docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md, I-T07-01 docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md (render), E-F3-01 docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md, D15 docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md;\n- the business logic: the same bytes on every system, a missing variable named with its template and nothing written, UTF-8 with LF and no BOM;\n- 'How it works' with a Mermaid flowchart of TemplateRenderer.render and write, TextFile.read, normalise and write, and the two error families;\n- the placeholder syntax {{ dotted.kebab.path }}, with its list index and its scalar rule;\n- the code graph, the structure tree, usage, testing (uv run pytest tests/managed -n 2) and related documentation, linking ../models/managed/README.md.\nDraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/managed`. Do not change src/hscaffold/README.md or any other container README: the integration redraws them. Read the code written by K05 and K06, and describe only what it does.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/managed` prints nothing.",
    "interface": "",
    "wave": 4
  }
]
```

</details>
