# 🎫 T8.01: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Models are Pydantic, frozen where they must not change, with no `@classmethod` and no logging, and they follow the six model tests (D21, D37, [`AGENT.md`](../../../AGENT.md)).
- Models sit in `model/module/qa/`, mirroring the code folders (D54, [repository layout](../../specs/03-technical/repository-layout.md)).
- One class per file, five files per folder, nothing at module level, no `Any` or `object` in annotations ([`AGENT.md`](../../../AGENT.md)).
- A refusal names the field and never quotes a secret or a target (PLAN, entity pages E-F8-01 to E-F8-04).
- YAML lives only in `conf/`, so examples cannot be YAML files (data-placement rule of [`AGENT.md`](../../../AGENT.md)).
- [`pyproject.toml`](../../../pyproject.toml) and [`uv.lock`](../../../uv.lock) were held by other tickets, so no new dependency (review note).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Validating JSON Schema in tests | Own `SchemaChecker` | Add `jsonschema` | Only known keywords are supported |
| [📜 D2](#d2) | Shared validation helpers | `@staticmethod` on `QaModel` | Plain functions | Nothing is private to the base |
| [📜 D3](#d3) | Nested models in verdict and bug report | Build by hand, re-raise the parent's exception | Let pydantic build them | Nested cause kept only as `__cause__` |
| [📜 D4](#d4) | Keeping secrets out of messages | Before-model scan, no input in messages | Check per field | One recursive scan of all data |
| [📜 D5](#d5) | Known specification IDs | Only with a `known-ids` context | Always check | Form only without the context |
| [📜 D6](#d6) | Cross-field rules | `model_validator(mode="after")` with `noqa: N804` | Name the argument `cls` | A lint suppression, as the repository does |
| [📜 D7](#d7) | Fingerprint prefixes | `PREFIXES` dict by kind | `match`/`case` | Small deviation from AGENT.md |
| [📜 D8](#d8) | Examples format and reading | JSON files, JSON and YAML read | YAML examples | Examples are JSON |
| [📜 D9](#d9) | Test helpers | Inline per test file | Shared `helpers.py` | Some duplication |
| [📜 D10](#d10) | Schema rules | Only checker keywords, `anyOf` with null, patterns | `oneOf`, no limit in schema | Looser typing, long patterns |
| [📜 D11](#d11) | Test-environment contract | Documented, Proposed | Code for it | No code calls it |

## <a id="d1"></a>📜 D1: Validating JSON Schema in tests

**Chosen:** a standard-library checker · **Where:** [`tests/contract/qa/checker.py:11`](../../../tests/contract/qa/checker.py#L11) · **Source:** PLAN, K08, K22

| Option | For | Against |
| --- | --- | --- |
| ✅ `SchemaChecker`, one small method per keyword family | No dependency to add to [`pyproject.toml`](../../../pyproject.toml), which other tickets held; it flags any keyword it does not know | It supports a subset of draft 2020-12 |
| Add `jsonschema` | Full draft support | The brief forbade it, and [`pyproject.toml`](../../../pyproject.toml) and [`uv.lock`](../../../uv.lock) were held |

**Trade-off:** a schema using a new keyword fails a test until the checker learns it.

**Revisit when:** the schemas need more keywords, or a ticket may change [`pyproject.toml`](../../../pyproject.toml).

## <a id="d2"></a>📜 D2: Shared validation helpers

**Chosen:** `@staticmethod` helpers on `QaModel`, called as `QaModel._x` · **Where:** [`src/hscaffold/model/module/qa/model.py:52`](../../../src/hscaffold/model/module/qa/model.py#L52) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Static methods | A subclass validator can call `cls._text(value)`; module level stays empty | Nothing is private to the base |
| Plain module functions | Simple | Module-level code is forbidden |
| Classmethods | Natural for validators | Forbidden by D37 |

**Trade-off:** underscore names are used across classes.

**Revisit when:** D37 changes.

## <a id="d3"></a>📜 D3: Nested models in verdict and bug report

**Chosen:** build the nested items in before validators and re-raise as the parent's exception · **Where:** [`src/hscaffold/model/module/qa/verdict/verdict.py:77`](../../../src/hscaffold/model/module/qa/verdict/verdict.py#L77), [`bug.py:488`](../../../src/hscaffold/model/module/qa/bug/bug.py#L488) · **Source:** K13, K14 (and K11, K12 for the opposite choice)

| Option | For | Against |
| --- | --- | --- |
| ✅ Validate by hand, raise `SERunVerdictInvalidScriptResults`, `SEBugReportInvalidOccurrences` | The tests and entity pages need the parent's exception | Items are validated twice, and the nested message is kept only as `__cause__` |
| Return mappings and let pydantic build them | Nested errors keep their own exceptions and locations | The parent's exception would never be raised |

Persona device and scenario ambiguity use the second option ([`persona.py:177`](../../../src/hscaffold/model/module/qa/persona/persona.py#L177)), so there a bad nested value raises the nested exception. The two styles coexist, each chosen for the exception its tests expect.

**Trade-off:** the models are not uniform in this respect.

**Revisit when:** a ticket settles one rule for nested errors.

## <a id="d4"></a>📜 D4: Keeping secrets out of messages

**Chosen:** a before-model scan, no input in messages · **Where:** [`bug.py:129-151`](../../../src/hscaffold/model/module/qa/bug/bug.py#L129-L151), [`event.py:104`](../../../src/hscaffold/model/module/qa/release/event/event.py#L104), [`contract.py:129`](../../../src/hscaffold/module/qa/contract/contract.py#L129) · **Source:** K14, K15, K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Recursive `_holds_credential` scan, a target message that omits the value, `include_input=False` | The top-level key is kept for the message; no secret leaks in any URL form | The target message is less helpful |
| Search the JSON dump | Simple | Loses the key to name |
| Check each field separately | Local | A field validator could quote the value first |
| Mask the user information and quote the rest | More help | Risk of a leak in some URL form |

**Trade-off:** pydantic's generic messages instead of quoting input.

**Revisit when:** a new secret form must be recognised (the patterns are model constants).

## <a id="d5"></a>📜 D5: Known specification IDs

**Chosen:** check only when a `known-ids` context is given · **Where:** [`model.py:194`](../../../src/hscaffold/model/module/qa/model.py#L194) · **Source:** PLAN, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Context-driven | A model reads no configuration, so it can stay in `model/`; T8.02 and T8.03 supply the catalogue | Without the context only the form is checked |
| Always check | Stricter | No catalogue exists in the model layer |

**Trade-off:** a caller that forgets the context gets a weaker check.

**Revisit when:** T8.02 or T8.03 make the context mandatory.

## <a id="d6"></a>📜 D6: Cross-field rules

**Chosen:** `@model_validator(mode="after")` with `# noqa: N804` · **Where:** [`verdict/model.py:157`](../../../src/hscaffold/model/module/qa/verdict/model.py#L157), [`bug.py:572`](../../../src/hscaffold/model/module/qa/bug/bug.py#L572) · **Source:** K11, K13, K14, K15

| Option | For | Against |
| --- | --- | --- |
| ✅ After validator named `self` with the suppression | Follows `AgentResult.validate_times` and `ScopeSpec`; one pass | A lint suppression |
| Name the argument `cls` | No suppression | Wrong at runtime |
| One validator per rule | Smaller methods | More passes, and `ValidationInfo` repeated (bug report) |

**Trade-off:** one suppression per validator.

**Revisit when:** the N804 rule is configured for `model_validator`.

## <a id="d7"></a>📜 D7: Fingerprint prefixes

**Chosen:** a `PREFIXES` `ClassVar` dict · **Where:** [`bug.py:81`](../../../src/hscaffold/model/module/qa/bug/bug.py#L81) · **Source:** K14, review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Dict by kind | Four prefixes of not-yet-delivered stay in one place | [`AGENT.md`](../../../AGENT.md) prefers `match`/`case` on an enum |
| `match`/`case` | Follows the rule | Longer |

**Trade-off:** a small deviation, accepted by the reviewer.

**Revisit when:** the kinds change, or the next pass over the bug report.

## <a id="d8"></a>📜 D8: Examples format and reading

**Chosen:** JSON examples, read by `json.loads` for `.json` and `yaml.safe_load` otherwise · **Where:** [`contract.py:208`](../../../src/hscaffold/module/qa/contract/contract.py#L208) · **Source:** PLAN, K17

| Option | For | Against |
| --- | --- | --- |
| ✅ JSON files, two parsers | JSON is valid YAML; data-placement keeps YAML in `conf/`; exact JSON errors | Two parsing paths |
| YAML examples | Closer to the entity pages | Forbidden outside `conf/` |
| `yaml.safe_load` for both | One path | Vaguer JSON errors |

**Trade-off:** examples are not written in YAML.

**Revisit when:** `conf/` can hold the examples.

## <a id="d9"></a>📜 D9: Test helpers

**Chosen:** each test file builds its own valid data · **Where:** [`tests/model/module/qa/bug/test_bug.py`](../../../tests/model/module/qa/bug/test_bug.py) and the other test files · **Source:** K02 to K07, K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline helpers | Stays inside each task's files; folders keep five files | Duplication |
| Shared `helpers.py` | No duplication | Outside the task file lists, and a sixth file in some folders |

**Trade-off:** the review follow-up asks to regroup the bug tests under `bug/bug/` with one `helpers.py`.

**Revisit when:** that follow-up is done.

## <a id="d10"></a>📜 D10: Schema rules

**Chosen:** only the keywords the checker supports · **Where:** [`scenario.json`](../../../src/hscaffold/module/qa/contract/schema/scenario.json), [`verdict.json`](../../../src/hscaffold/module/qa/contract/schema/verdict.json), [`bug-report.json`](../../../src/hscaffold/module/qa/contract/schema/bug-report.json) · **Source:** K18, K19

| Option | For | Against |
| --- | --- | --- |
| ✅ `anyOf` with null, `allOf` with `if`/`then`, a word-count pattern | Supported keywords; the quote limit is checked in the schema | Longer patterns and `[type, null]` is looser |
| `oneOf`, no limit in the schema | Shorter | `oneOf` unsupported; the limit left to the model |

The "judge needs ux" rule is written as "if kind is not ux then oracle is not judge", so the problem names `/oracle`.

**Trade-off:** schemas are stricter in places and looser in typing.

**Revisit when:** D1 changes.

## <a id="d11"></a>📜 D11: Test-environment contract

**Chosen:** documented as Proposed, in its own section · **Where:** [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) · **Source:** PLAN, K20

| Option | For | Against |
| --- | --- | --- |
| ✅ A section with a table of five operations | The roadmap calls it Proposed and optional | No code uses it |
| Fold into the contracts section | Shorter | Hides the status |

**Trade-off:** callers are read as engine only, the conservative reading.

**Revisit when:** T8.04 settles the callers.

## 🧐 Assumptions behind the choices

- The models live in `model/module/qa/`: supports [D2](#d2).
- No jsonschema dependency: supports [D1](#d1).
- Examples ship as JSON: supports [D8](#d8).
- Unknown IDs are refused only with the context: supports [D5](#d5).
- Messages never quote a target or credential value: supports [D4](#d4).
- The test-environment contract is documentation only: supports [D11](#d11).
