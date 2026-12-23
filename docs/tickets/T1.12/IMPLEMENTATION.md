# 🎫 T1.12: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The adapter implements the interface of I-T05-01 and passes the contract suite ([TICKET.md](TICKET.md), criterion 6).
- Repository-only files never reach the global scope (BR-F3-05, criterion 2); the user settings are never written (criterion 4).
- A pack or an adapter never imports another adapter (layout rule of [AGENT.md](../../../AGENT.md)), so the Codex reader cannot be shared.
- The specifications fix no model names and Q14 is open, so Antigravity stays Proposed (TKT-8).
- No agent content or secret in a log or a cause, and the convention rules of [AGENT.md](../../../AGENT.md) (one class per file, silent-function, no module-level code in `src/`).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where target paths come from | `_target_path` matches on the kind | A path in each `TEMPLATES` row | Paths are computed in code |
| [📜 D2](#d2) | Project and global tables | One table filtered by scope kinds | Two tables | The base `files()` guards the global scope |
| [📜 D3](#d3) | The CI sign-in lack | Separate `ci_lacks()` | In `lacks()` | A second public method |
| [📜 D4](#d4) | The output reader | Own small class, as the Codex one | Shared base reader | A little duplicated logic |
| [📜 D5](#d5) | What errors and logs say | Problem, exit code, stderr length | A truncated stdout | Less diagnostic detail |
| [📜 D6](#d6) | The rule check | `_reason` helper plus `unread_rules`, empty `ACCEPTED_KEYS` | One method | An unrecorded conservative reading |
| [📜 D7](#d7) | File reading in the rule check | `newline=""` and `splitlines()` | Default translation | A few more lines |
| [📜 D8](#d8) | Tier models and tool names | Copied from Gemini CLI | None fixed | Unverified values |
| [📜 D9](#d9) | Agent front matter and rule template | YAML list of tools; rule with no front matter | Comma string | Matches Gemini templates |
| [📜 D10](#d10) | Documentation | Tables and numbered steps in the READMEs | Prose only | May drift from templates |
| [📜 D11](#d11) | Test style | Literal expected rows, parametrised cases | Derived rows, one test per case | Less specific failure names |
| [📜 D12](#d12) | Stand-in `agy` | POSIX `sh` script | `sys.executable` or Python | Skipped on Windows |
| [📜 D13](#d13) | Test helpers and typing | Nested defs, per-class helpers, narrowing | Lambda, shared `helpers.py`, `cast` | Some repeated code |

## <a id="d1"></a>📜 D1: Where target paths come from

**Chosen:** `match` on `FileKind` · **Where:** [`antigravity_adapter.py:134`](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py#L134) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Match on the kind, with `PROJECT_PREFIX` | One rule gives project and global paths; fits the interface, whose `TEMPLATES` rows are 4-tuples with no path | Names and paths come from code, not data |
| A path per `TEMPLATES` row (as the Cursor adapter does) | Data in one place | The interface fixes the rows without a path |

**Trade-off:** paths are less visible in the table. **Revisit when:** the interface gains a path in the row.

## <a id="d2"></a>📜 D2: Project and global tables

**Chosen:** one table filtered by kind · **Where:** [`antigravity_adapter.py:164`](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py#L164) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ One `TEMPLATES` filtered by `scope.kinds` | No duplication; the base `files()` still refuses repository-only files at the global scope | The global content depends on `GLOBAL_KINDS` |
| Two tables | Each scope explicit | Duplicated rows that can drift |

**Trade-off:** safety of the global scope rests on kinds plus the base check. **Revisit when:** the scopes' contents diverge further.

## <a id="d3"></a>📜 D3: The CI sign-in lack

**Chosen:** `ci_lacks()` apart from `lacks()` · **Where:** [`antigravity_adapter.py:274`](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py#L274) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate method | `HEADLESS` stays a capability on a person's machine and `capability_gaps()` stays empty, as the brief fixes | A second public method the base does not know |
| In `lacks()` | One list | Contradicts `CAPABILITIES`, which declares `HEADLESS` |

**Trade-off:** a caller must ask for the CI lacks. **Revisit when:** the interface models a lack per environment.

## <a id="d4"></a>📜 D4: The output reader

**Chosen:** its own class on the Codex reader's structure · **Where:** [`output_reader.py:17`](../../../src/hscaffold/adapters/ai/antigravity/outputs/output_reader.py#L17) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Small private helpers and a public `read` | An adapter never imports another adapter | Some logic duplicated |
| One long `read` | Fewer methods | Harder to read and test |
| Shared base reader | No duplication | Out of scope, and the adapters must stay apart |

**Trade-off:** duplication. **Revisit when:** a third reader repeats the same logic and a place outside the adapters exists for a base.

## <a id="d5"></a>📜 D5: What errors and logs say

**Chosen:** the problem, the exit code and the stderr length only · **Where:** [`output_reader.py:150`](../../../src/hscaffold/adapters/ai/antigravity/outputs/output_reader.py#L150) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ No content | No leak of agent content or secrets | Less to diagnose with |
| A truncated stdout | Easier diagnosis | Could quote a secret |

**Trade-off:** diagnosis detail for safety. **Revisit when:** a redaction step exists.

## <a id="d6"></a>📜 D6: The rule check

**Chosen:** `_reason` returning `Optional[str]`, `unread_rules` logging the WARNING, empty `ACCEPTED_KEYS` · **Where:** [`rule_check.py:42`](../../../src/hscaffold/adapters/ai/antigravity/rules/rule_check.py#L42) · **Source:** K11, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Helper plus public method | The reason feeds the WARNING with no new model; a DEBUG line in `_reason` satisfies the silent-function rule | A plain string reason |
| One method with several returns | Smaller | Mixes finding and logging |
| A reason enum in `models` | Typed | A new model for one use |

**Trade-off:** with `ACCEPTED_KEYS` empty, any key is flagged: the most conservative reading of REQ-T05-08, never recorded as an assumption. **Revisit when:** the keys the tool reads are checked against its documentation (open point: the real list).

## <a id="d7"></a>📜 D7: File reading in the rule check

**Chosen:** `newline=""` and `splitlines()` · **Where:** [`rule_check.py:53`](../../../src/hscaffold/adapters/ai/antigravity/rules/rule_check.py#L53) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Explicit newline handling | CRLF and a byte order mark are judged like the plain file | More lines |
| Default translation or `Path.read_text` | Shorter | Hides the CRLF and BOM cases |

**Trade-off:** a few lines. **Revisit when:** a shared reader of front matter exists.

## <a id="d8"></a>📜 D8: Tier models, tool names and hook events

**Chosen:** values borrowed from Gemini CLI · **Where:** [`antigravity_adapter.py:99-110`](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py#L99-L110), [`hooks.json`](../../../src/hscaffold/adapters/ai/antigravity/templates/hooks.json) · **Source:** read from the diff, raised by the review

| Option | For | Against |
| --- | --- | --- |
| ✅ Gemini-derived defaults | A working command and agents; the Codex adapter set the same kind of default | In no specification, and TICKET.md says no model name is fixed |
| Fix none | Honest | No tier could map to a model |

The reason this was chosen is not recorded: it is an open point. **Trade-off:** unverified values. **Revisit when:** Q14 is answered (REQ-T13-09 asks for a new check at each adapter's ticket).

## <a id="d9"></a>📜 D9: Agent front matter and the rule template

**Chosen:** tools as a YAML list; `rules/hscaffold.md` with a project-name placeholder in its title and no front matter · **Where:** [`planner.md:5`](../../../src/hscaffold/adapters/ai/antigravity/templates/agents/planner.md#L5), [`hscaffold.md:1`](../../../src/hscaffold/adapters/ai/antigravity/templates/rules/hscaffold.md#L1) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ List, rule with no front matter | Matches the Gemini templates; the rule check finds nothing to list | The test must accept both forms |
| Comma-separated string | Compact | Harder to diff |

**Trade-off:** none costly. **Revisit when:** the tool's real format is checked.

## <a id="d10"></a>📜 D10: Documentation

**Chosen:** a files-per-scope table, numbered how-it-works steps, the adapter in the class diagram, Antigravity Proposed, the id and a Delivers row in the config README · **Where:** [`antigravity/README.md`](../../../src/hscaffold/adapters/ai/antigravity/README.md), [`ai/README.md`](../../../src/hscaffold/adapters/ai/README.md), [`config/README.md`](../../../src/hscaffold/models/config/README.md) · **Source:** K15, K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Tables and steps | A reader compares scopes at a glance | The table duplicates `templates.yaml` and may drift |
| Prose only | Nothing to drift | Hard to compare |
| Mark delivered | Simple | Q14 is open (TKT-8) |

**Trade-off:** drift risk. **Revisit when:** the templates change.

## <a id="d11"></a>📜 D11: Test style

**Chosen:** literal expected rows, parametrised refusals and cases, a token over the whole log · **Where:** [`test_antigravity_adapter_files.py:20`](../../../tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_files.py#L20), [`test_output_reader.py:84`](../../../tests/adapters/ai/antigravity/outputs/test_output_reader.py#L84) · **Source:** K02, K03, K04, K06, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Literal rows, parametrised tests | A wrong `TEMPLATES` row cannot pass by itself; less repetition; the token check covers the DEBUG lines | Rows duplicate the interface; failure ids less specific |
| Derived rows, one test per case | Precise names | Weaker or longer |

The home-untouched test builds paths from every kind of every scope, stricter than checking an empty home. **Trade-off:** failure names. **Revisit when:** a case needs its own explanation.

## <a id="d12"></a>📜 D12: The stand-in `agy`

**Chosen:** an `sh` script · **Where:** [`test_antigravity_adapter_headless.py:27`](../../../tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_headless.py#L27) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ `sh` script | Gives exactly `agy 1.2.3` and the exit codes | Needs POSIX, so skipped on Windows (CI runs windows-latest) |
| `sys.executable` or a Python script | Cross-platform | Did not give the exact output the brief asks for |

**Trade-off:** no Windows cover now. **Revisit when:** the follow-up makes it cross-platform, as T1.07 did.

## <a id="d13"></a>📜 D13: Test helpers and typing

**Chosen:** a nested `def` for the request builder, private methods per class in the template tests, `isinstance` narrowing, `Dict[str, JsonValue]` and `List[str]` · **Where:** [`test_antigravity_adapter_contract.py:36`](../../../tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_contract.py#L36), [`test_template_catalog.py:151-160`](../../../tests/adapters/ai/antigravity/templates/test_template_catalog.py#L151-L160), [`test_antigravity_adapter_lacks.py:92`](../../../tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_lacks.py#L92) · **Source:** K06, K07, K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Nested defs, per-class helpers, narrowing | Typed; pass the unannotated and module-level rules; folders stay within five files | Code repeated between the two template test files |
| Lambda, `cast`, `type: ignore`, `object` | Shorter | Fail the unannotated, any-object or mypy checks |
| Shared `helpers.py` | No repetition | Adds a file to a full folder |

Three other test files hold module-level helpers anyway (K02, K05, K07; see the follow-up). **Trade-off:** repetition. **Revisit when:** the follow-up moves the helpers into classes.

## 🧐 Assumptions behind the choices

- A non-null `error` is a failed run, a null one is not: supports [D4](#d4) and [D5](#d5).
- An empty or no-fence rule file is not listed and an unreadable one is listed by its exception type: supports [D6](#d6) and [D7](#d7).
- One `TEMPLATES` table, and `ci_lacks()` kept apart: supports [D2](#d2) and [D3](#d3).
- Generic agent and skill prose, Antigravity Proposed pending Q14: supports [D9](#d9) and [D10](#d10).
- The POSIX stand-in with a Windows skip is accepted for now: supports [D12](#d12).
