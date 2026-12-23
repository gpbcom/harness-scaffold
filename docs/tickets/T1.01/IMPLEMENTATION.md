# 🎫 T1.01: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The same template and configuration give the same bytes on every system, written as UTF-8 with `\n` and no byte order mark (REQ-T07-01 and REQ-T07-05, in [TICKET.md](TICKET.md)).
- A missing variable names the variable and the template, and nothing is written (I-T07-01, in [TICKET.md](TICKET.md)).
- Models are Pydantic, in `models/<domain>/<entity>/`, never log, and have no `@classmethod` (D37, in [AGENT.md](../../../AGENT.md)).
- One class per file, no module-level code, no nested function or state hidden on `self`, a log before each `raise` (AGENT.md rules).
- The specifications name no template engine and no name beyond the Proposed ones, so nothing new is invented (TKT-8, see [PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How placeholders are found | Standard library `re`, syntax picked by the planner | A template engine library | A small own syntax, no escape for a literal double brace yet |
| [📜 D2](#d2) | What `render` is given | A list of `Template` models | Reading `templates.yaml` | The caller builds the list for now |
| [📜 D3](#d3) | How files are read and written | Bytes, strict UTF-8, normalise after decoding | `read_text` and `write_text` | A few more lines |
| [📜 D4](#d4) | Read and write errors | One wrapper for `OSError` and `UnicodeDecodeError`, `mkdir` inside the `try` | A separate missing-file error, `mkdir` outside | A failing `mkdir` reads as unwritable |
| [📜 D5](#d5) | Error families | Two families under `SEError` | One managed-files family | One more base class |
| [📜 D6](#d6) | Substitution loop | `finditer` and join | `re.sub` with a callback | A longer loop |
| [📜 D7](#d7) | Structure of the renderer | Three private helpers | One long `render` | More methods |
| [📜 D8](#d8) | Substituted text | Normalised again | Trust the template's text | A little extra work |
| [📜 D9](#d9) | `Template` validators | Inline checks, `validate_path` returns `Union[Path, str]` | Shared `_stripped` helper, return `Path` | Some repeated code, a return type unlike the interface |
| [📜 D10](#d10) | Model tests | Models have no defaults, so None is refused, and round trip in two modes | Registry entry test where None becomes a default | One more assertion |
| [📜 D11](#d11) | Test shape | Parametrized cases and a factory fixture | One test per case, one fixture per template | Failures show as ids, one indirection |
| [📜 D12](#d12) | README diagrams | Data-flow flowchart, renderer shown as later in the models README | Class diagram | The exception hierarchy is in tables only |

## <a id="d1"></a>📜 D1: How placeholders are found

**Chosen:** `re` with the dotted kebab-case path syntax · **Where:** [`src/hscaffold/managed/templates/template_renderer.py:40-42`](../../../src/hscaffold/managed/templates/template_renderer.py#L40-L42) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ `re` and an own syntax | No new dependency, so [`pyproject.toml`](../../../pyproject.toml) and [`uv.lock`](../../../uv.lock) stay unchanged. Keys are kebab-case as D38 says | The syntax is the planner's, not the specifications' |
| A template engine library | Escapes and filters come ready | The specifications name none (TKT-8) |

**Trade-off:** no escape for a literal double brace, left to the first template that needs one (T1.05 or later, see PLAN.md).

**Revisit when:** a template needs an escape, a condition or a loop.

## <a id="d2"></a>📜 D2: What `render` is given

**Chosen:** the caller gives `TemplateRenderer` a sequence of `Template` models · **Where:** [`src/hscaffold/managed/templates/template_renderer.py:46-61`](../../../src/hscaffold/managed/templates/template_renderer.py#L46-L61) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ A list of models | Keeps the ticket to the names the specifications state | The caller must build the list |
| Read `templates.yaml` | I-T07-01 describes it | Its names are Proposed, and its fields belong to the adapter and pack tickets |

**Trade-off:** no catalogue reading yet.

**Revisit when:** the adapter and pack tickets bring `templates.yaml`.

## <a id="d3"></a>📜 D3: How files are read and written

**Chosen:** bytes, strict UTF-8, normalise after decoding · **Where:** [`src/hscaffold/managed/texts/text_file.py:56-101`](../../../src/hscaffold/managed/texts/text_file.py#L56-L101) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ `read_bytes` and `write_bytes` | Identical output on every system, and the BOM stays visible to `normalise` | A few more lines |
| `read_text` and `write_text` with `newline="\n"` | Shorter | Leaves the BOM and the translation to the system |

**Trade-off:** more code for the same bytes on Windows, macOS and Linux (acceptance criterion 1).

**Revisit when:** a file that is not text must be managed (REQ-T07-05, Proposed).

## <a id="d4"></a>📜 D4: Read and write errors

**Chosen:** one `except (OSError, UnicodeDecodeError)` on read, one `except OSError` on write with `mkdir` inside the `try` · **Where:** [`src/hscaffold/managed/texts/text_file.py:70-77`](../../../src/hscaffold/managed/texts/text_file.py#L70-L77) and [`:92-101`](../../../src/hscaffold/managed/texts/text_file.py#L92-L101) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Two exceptions, `mkdir` inside | Matches the brief's two errors, and no other path escapes | A failing `mkdir` is reported as unwritable |
| A separate `SETextFileMissing` | Tells a missing file apart | A third exception nobody asked for |
| `mkdir` outside the `try` | The error is more exact | A raw `OSError` would escape |

**Trade-off:** less precise cause, in the type name logged only.

**Revisit when:** a caller needs to react differently to a missing file.

## <a id="d5"></a>📜 D5: Error families

**Chosen:** `SETemplateError` and `SETextFileError`, both under `SEError` · **Where:** [`src/hscaffold/managed/exceptions/template_errors.py`](../../../src/hscaffold/managed/exceptions/template_errors.py) and [`src/hscaffold/managed/exceptions/text_file_errors.py`](../../../src/hscaffold/managed/exceptions/text_file_errors.py) · **Source:** K07 (documented), read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Two families | One family per file, as AGENT.md asks, and a caller can catch template problems alone | Two base classes to know |
| One managed-files family | One concept | Mixes file errors and template errors |

**Trade-off:** one more concept in the README.

**Revisit when:** a caller always catches both together.

## <a id="d6"></a>📜 D6: Substitution loop

**Chosen:** loop over `finditer` and join the pieces · **Where:** [`src/hscaffold/managed/templates/template_renderer.py:166-175`](../../../src/hscaffold/managed/templates/template_renderer.py#L166-L175) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ `finditer` loop | No hidden state | Longer |
| `re.sub` with a callback | Shorter | Needs a nested function or per-call state on `self`, which AGENT.md forbids |

**Trade-off:** a few more lines. **Revisit when:** the syntax grows past one pattern.

## <a id="d7"></a>📜 D7: Structure of the renderer

**Chosen:** `_find`, `_lookup` and `_text_of` · **Where:** [`src/hscaffold/managed/templates/template_renderer.py:67-142`](../../../src/hscaffold/managed/templates/template_renderer.py#L67-L142) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Three helpers | Each failure logs ERROR before its `raise` in one place, and `render` stays short | More methods |
| One long `render` | One place | Several failure paths mixed in one body |

**Trade-off:** more methods. **Revisit when:** none foreseen.

## <a id="d8"></a>📜 D8: Substituted text is normalised again

**Chosen:** `normalise` on the joined text · **Where:** [`src/hscaffold/managed/templates/template_renderer.py:177`](../../../src/hscaffold/managed/templates/template_renderer.py#L177) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Normalise the result | A value holding a CR or a BOM cannot reach the output (criterion 5) | A little extra work |
| Trust the template's text | Nothing extra | Values come from `harness.yaml`, not the template |

**Trade-off:** one more pass. **Revisit when:** a measure shows it costs anything.

## <a id="d9"></a>📜 D9: `Template` validators

**Chosen:** inline checks, and `validate_path` returns the stripped string for string input · **Where:** [`src/hscaffold/models/managed/templates/template.py:37-91`](../../../src/hscaffold/models/managed/templates/template.py#L37-L91) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline, `Union[Path, str]` | No underscore attribute and no type-ignore, and the JSON round trip passes | Repeated code, and a return type unlike the interface's `Path` |
| The registry entry's `_stripped` helper | One helper | Needs `type: ignore` |
| Return `Path(value.strip())` | As the interface says | Reason not recorded beyond the round trip test (open point) |

**Trade-off:** a little repetition. **Revisit when:** a third model repeats the same checks.

## <a id="d10"></a>📜 D10: Model tests

**Chosen:** `None` is refused with the field's own exception, and the round trip runs in Python and JSON modes · **Where:** [`tests/models/managed/templates/test_template.py`](../../../tests/models/managed/templates/test_template.py) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Required fields, two round trips | The models have no defaults, and JSON mode checks that `Path` serialises to a string and validates back | One extra assertion |
| The registry entry test (None becomes a default, `model_dump` only) | Same shape as the existing models | No default exists here, and it would not cover `Path` |

**Trade-off:** the six-test pattern of AGENT.md is adapted. **Revisit when:** a field gets a default.

## <a id="d11"></a>📜 D11: Test shape

**Chosen:** parametrized cases and a factory fixture `a_template` · **Where:** [`tests/managed/templates/conftest.py`](../../../tests/managed/templates/conftest.py), [`tests/managed/texts/test_text_file.py`](../../../tests/managed/texts/test_text_file.py) and [`tests/managed/exceptions/test_template_errors.py`](../../../tests/managed/exceptions/test_template_errors.py) · **Source:** K02, K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Parametrize and one factory | AGENT.md asks for `parametrize`. The exact bytes (CRLF, BOM, invalid UTF-8) stay in the test. The config goes through `HarnessConfigFile().validate`, the real path, as a `Dict[str, JsonValue]` | A failing case shows as an id, and the factory is an indirection |
| One test or fixture per case | Clear names | Longer files |
| Error tests copying the sorted `__all__` equality | Same as the terminal tests | A new error would break them |

**Trade-off:** membership, not order, is asserted for the exports. **Revisit when:** a bug appears in the order.

## <a id="d12"></a>📜 D12: README diagrams

**Chosen:** a data-flow flowchart, TemplateRenderer linked by path in the models README, `managed/` added as step 7 of the root README · **Where:** [`src/hscaffold/models/managed/README.md`](../../../src/hscaffold/models/managed/README.md), [`src/hscaffold/managed/README.md`](../../../src/hscaffold/managed/README.md) and [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) · **Source:** K07, K08, fixes

| Option | For | Against |
| --- | --- | --- |
| ✅ Flowchart and prose | Shows how the renderer uses the two models, as the brief asks | The exception hierarchy appears in tables only |
| A `classDiagram`, as `config/README.md` | Shows the exceptions | Does not show the data flow |

**Trade-off:** one diagram style differs from `config/`. **Revisit when:** another `models/` folder adopts one style.

## 🧐 Assumptions behind the choices

- No template engine library is picked: supports [D1](#d1).
- The names of I-T07-01 and `templates.yaml` are Proposed and no further name is picked: supports [D2](#d2) and [D5](#d5).
- Non-text managed files are left out (REQ-T07-05, Proposed): supports [D3](#d3).
- The tests run on any system, and the three-system matrix belongs to P0: supports [D3](#d3).
