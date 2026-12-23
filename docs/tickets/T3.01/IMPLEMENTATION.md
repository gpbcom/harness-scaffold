# 🎫 T3.01: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- One class per file, no class method, no module-level code, logged ERROR before each raise, one sentence per message line ([`AGENT.md`](../../../AGENT.md), enforced by `tests/conventions/`).
- The models import only `hscaffold.models` and `hscaffold.exceptions` and never log (D37, [`AGENT.md`](../../../AGENT.md)).
- A write is whole or not at all, and a second run changes nothing (NFR-REL-01, NFR-REL-03 of [TICKET.md](TICKET.md)).
- The check of 200 rules takes under 2 seconds (NFR-PERF-02 of [TICKET.md](TICKET.md)).
- Data names are kebab-case (D38), so the configuration keys are `id-prefix`, `statement-lines-max` and so on.
- No invented command or fact (TKT-8).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Validating nested items | `model_validate` in a before-validator, re-raised as the field's exception | Let pydantic validate after a type check | More code per field |
| [📜 D2](#d2) | Changing the immutable registry | Build a new registry from copied lists | `model_copy(update=...)` | Validation runs again |
| [📜 D3](#d3) | Gap path validators | One written-out validator per field | A shared helper | Duplication |
| [📜 D4](#d4) | Parsing the index | Line by line, one regex, tolerant of the retired mark | A Markdown parser | Ignored lines decided by hand |
| [📜 D5](#d5) | A `- ` line of the index | Must be a valid entry | Skip non-entry bullets | Index prose cannot use bullets |
| [📜 D6](#d6) | Atomic write | Temporary file beside the target, then `os.replace` | `mkstemp` | Temporary name not unique |
| [📜 D7](#d7) | Registry loading | Each rule checked, then the document | Validate the whole registry at once | One extra pass |
| [📜 D8](#d8) | Refusal helpers | `_refuse` typed `NoReturn` logs then raises | `raise self._refuse(...)` at the caller | Caller loses the `raise` keyword |
| [📜 D9](#d9) | Errors file | One grouped `rule_errors.py` | One file per exception | Larger file |
| [📜 D10](#d10) | `rule new` order | Build models, write page, then index, roll back the page | Write the index first | Page may exist briefly |
| [📜 D11](#d11) | Check reads | Each file once, `only` filter applied after | Per-rule `exists`, inspect one entry | Other pages are read too |
| [📜 D12](#d12) | Report table | Padded text lines | `TerminalConsole.table` | No colour table, wraps when narrow |
| [📜 D13](#d13) | `rule enforce` order | Check the rule in the flow before the registry is loaded | Rely on `inspect(only=...)` | Index read by the flow itself |
| [📜 D14](#d14) | Command registration | Sub-Typer group with three commands | Three flat commands | Callback returns `check` |
| [📜 D15](#d15) | Documentation | Enforcer kinds as built, gap check shown as not wired, config keys in kebab-case | Roadmap's T3.23 kinds, an invented command | README differs from later tickets |

## <a id="d1"></a>📜 D1: Validating nested items

**Chosen:** `model_validate` inside a before-validator, its `SE` or `ValidationError` caught and re-raised as the field's own exception with the cause kept · **Where:** [`src/hscaffold/models/rules/registries/registry.py:35`](../../../src/hscaffold/models/rules/registries/registry.py#L35) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Validate in the before-validator | The interface demands a field-specific exception and the cause stays as `__cause__` | More code per field |
| Let pydantic validate after a type check | Less code | The error would be pydantic's, not the field's |
| Raise in a `model_validator` | One place | Not tied to a field |

**Trade-off:** a little more code for exact exceptions.

**Revisit when:** the models gain many more nested fields and a generic base class pays off.

## <a id="d2"></a>📜 D2: Changing the immutable registry

**Chosen:** `with_enforcer` and `without_path` build a new registry from copied lists, and a rule keeps an empty list after its last enforcer is removed · **Where:** [`src/hscaffold/models/rules/registries/registry.py:93-130`](../../../src/hscaffold/models/rules/registries/registry.py#L93-L130) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ New instance | The original is never shared or changed | Goes through validation again |
| `model_copy(update=...)` | Cheaper | Skips validation of the update |
| Mutate the frozen model's dict | No copy | Breaks immutability |

**Trade-off:** a small cost per change for a registry nobody can alter by side effect.

**Revisit when:** a registry of thousands of rules makes the re-validation measurable against NFR-PERF-02.

## <a id="d3"></a>📜 D3: Gap path validators

**Chosen:** each `GapChange` path field has its own validator written out · **Where:** [`src/hscaffold/models/rules/gaps/gap_change.py:44-140`](../../../src/hscaffold/models/rules/gaps/gap_change.py#L44-L140) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ One validator per field | Each names its own exception, no nested function, static or class method (forbidden by AGENT.md) | Duplicated logic |
| A shared private helper | No duplication | Needs a way to choose the exception |
| One validator choosing the exception from `info.field_name` | One body | Hides which exception each field raises |

**Trade-off:** duplication for explicit exceptions.

**Revisit when:** a fifth path field is added.

## <a id="d4"></a>📜 D4: Parsing the index

**Chosen:** line by line with one compiled regex, `ENTRY_PATTERN`, and a state over the open entry. The retired mark is read before or after the title (groups `early` and `retired`) · **Where:** [`src/hscaffold/modules/rules/indexes/index_file.py:40-42`](../../../src/hscaffold/modules/rules/indexes/index_file.py#L40-L42) and [`:117`](../../../src/hscaffold/modules/rules/indexes/index_file.py#L117) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Regex per line | No dependency, exact line numbers for the findings | Ignored lines are decided by hand |
| A Markdown parser | Standard | A dependency, and line numbers are harder to get |
| Split the file into blocks | Simple | Loses line numbers |
| Retired mark after the title only | Shorter regex | A test fixture put it before; render and parse would differ |

**Trade-off:** a longer regex for a tolerant parser, while `render_entry` still writes the mark after the title ([`index_file.py:175`](../../../src/hscaffold/modules/rules/indexes/index_file.py#L175)).

**Revisit when:** the index format gains nested structure.

## <a id="d5"></a>📜 D5: A `- ` line of the index

**Chosen:** every line starting with `- ` must match `ENTRY_PATTERN` (the `[**` guard was dropped) · **Where:** [`src/hscaffold/modules/rules/indexes/index_file.py:140`](../../../src/hscaffold/modules/rules/indexes/index_file.py#L140) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse a malformed bullet | A malformed entry is always caught | Index prose cannot use `- ` bullets |
| Skip non-entry bullets as prose | Free prose | A broken entry would vanish silently |

**Trade-off:** no bullets in index prose. The README says so.

**Revisit when:** the specifications allow prose bullets in the index.

## <a id="d6"></a>📜 D6: Atomic write

**Chosen:** write `<path>.hscaffold-tmp` beside the target, then `os.replace`, comparing bytes first · **Where:** [`src/hscaffold/modules/rules/rule_text.py:68`](../../../src/hscaffold/modules/rules/rule_text.py#L68) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Fixed temporary name | The interface fixes it, so tests check none is left | Not unique for concurrent writers |
| `mkstemp`, as `HarnessConfigFile` does | Unique name | Tests cannot name the temporary file |

**Trade-off:** concurrent writers of one file are not safe. Listed as a follow-up.

**Revisit when:** two commands can write the same rule file at once.

## <a id="d7"></a>📜 D7: Registry loading

**Chosen:** `_check_rule` per rule (kind pre-checked against `EnforcerKind`), then the whole document · **Where:** [`src/hscaffold/modules/rules/registries/registry_file.py:65`](../../../src/hscaffold/modules/rules/registries/registry_file.py#L65) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Rule by rule, then whole | The refusal names the rule and the unknown kind | One extra pass, a little duplicated kind check |
| Validate the whole registry once | One pass | The model's error names neither |
| Parse the JSON by hand | No model | Duplicates the model |

**Trade-off:** a second validation pass for useful messages. The line of the entry is still not reported (follow-up).

**Revisit when:** E-F7-01 and E-F7-02 line reporting is added.

## <a id="d8"></a>📜 D8: Refusal helpers

**Chosen:** `_refuse` typed `NoReturn` that logs ERROR and raises, in [`index_file.py:62`](../../../src/hscaffold/modules/rules/indexes/index_file.py#L62) and [`registry_file.py:51`](../../../src/hscaffold/modules/rules/registries/registry_file.py#L51) · **Source:** K15, K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Helper that raises | The raise-log scanner wants the log in the function that raises; one place for the log | Callers lose the visible `raise` |
| Helper returns the error, caller writes `raise` | Explicit `raise` | The log would live in the helper and the raise elsewhere |

**Trade-off:** less explicit control flow for one logging site.

**Revisit when:** the raise-log scanner accepts a returned error.

## <a id="d9"></a>📜 D9: Errors file

**Chosen:** one `rule_errors.py`, base class first, as `lifecycle_errors.py` does · **Where:** [`src/hscaffold/modules/rules/exceptions/rule_errors.py:1`](../../../src/hscaffold/modules/rules/exceptions/rule_errors.py#L1) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Grouped file | The grouped exceptions rule of AGENT.md | A longer file |
| One file per exception | Small files | Breaks the grouping rule and the five-file limit |

**Trade-off:** none beyond file length.

**Revisit when:** the family passes a size the scanners flag.

## <a id="d10"></a>📜 D10: `rule new` order

**Chosen:** build `RuleEntry` and `RulePage` before any write, use the entry's normalised title, write the page then the index, and remove the page if the index append raises a rule error · **Where:** [`src/hscaffold/modules/rules/indexes/index_creation.py:124`](../../../src/hscaffold/modules/rules/indexes/index_creation.py#L124) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Page first with rollback | The pinned order, and a refusal changes no file | The page exists for a moment |
| Index first | Index never lacks a page | A failed page write leaves an entry with no page |
| Catch every `Exception` | Simple | Hides bugs; AGENT.md wants specific types |

**Trade-off:** a rollback path to maintain. A malformed index is still read after the prompts (follow-up).

**Revisit when:** a transactional write of several files is added to `RuleText`.

## <a id="d11"></a>📜 D11: Check reads

**Chosen:** read each file once, test page existence by set lookup, and apply `only` after all findings are computed · **Where:** [`src/hscaffold/modules/rules/checks/check.py:164`](../../../src/hscaffold/modules/rules/checks/check.py#L164) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Read once, filter after | Fewer system calls for 200 rules (NFR-PERF-02), one code path | Only regular files count as pages; other pages are read for one rule |
| `Path.exists` per rule | Simple | A call per rule |
| Inspect the one entry only | Less work | A second code path |

**Trade-off:** a little extra reading for `--only`.

**Revisit when:** a measure shows the 2 second budget at risk.

## <a id="d12"></a>📜 D12: Report table

**Chosen:** space-padded lines through `TerminalConsole.text` · **Where:** [`src/hscaffold/modules/rules/checks/check_report_screen.py:116`](../../../src/hscaffold/modules/rules/checks/check_report_screen.py#L116) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Padded text | Keeps the pinned `RULE ENFORCERS VERDICT` header and rows | No rich table, no icons, wraps when narrow |
| `TerminalConsole.table` | Rich table | Two columns only, prints `name: value` in plain mode |
| Extend the console | Proper three columns | Outside this ticket |

**Trade-off:** a plainer report. The narrow mode and icons are a follow-up.

**Revisit when:** the console gets a three-column table.

## <a id="d13"></a>📜 D13: `rule enforce` order and the check class shape

**Chosen:** `_enforcer` validates only on the add branch in the order kind, path, existence, what; the flow reads the index and checks the rule before the registry is loaded. `RuleCheckFlow` stores the check as `checker` because `check` is its method · **Where:** [`registry_enforcement.py:78`](../../../src/hscaffold/modules/rules/registries/registry_enforcement.py#L78), [`registry_enforcement.py:120`](../../../src/hscaffold/modules/rules/registries/registry_enforcement.py#L120), [`check_flow.py:57`](../../../src/hscaffold/modules/rules/checks/check_flow.py#L57) · **Source:** K19, K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Validate first, check the rule in the flow | Nothing is written on refusal; `--path` and `--what` messages the `Enforcer` model lacks | The flow reads the index itself |
| Rely on `inspect(only=...)` to raise `SERuleUnknownError` | Reuses the check | Runs after the write |
| Validate only in the `Enforcer` model | Less code | No `--path` or `--what` messages |

**Trade-off:** one extra index read for a refusal before any write.

**Revisit when:** the check can run against an in-memory registry.

## <a id="d14"></a>📜 D14: Command registration

**Chosen:** a sub-Typer group with three commands, added with `app.add_typer`; `callback()` returns `check` to satisfy the base class · **Where:** [`src/hscaffold/commands/rules/rule.py:78`](../../../src/hscaffold/commands/rules/rule.py#L78) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Sub-Typer group | Gives `hscaffold rule new|enforce|check` | `callback` is a formality |
| Three flat commands named `rule new` | No group | Not a real group |
| A click group | Familiar | Typer is the only allowed command library here |

**Trade-off:** a callback that does nothing useful.

**Revisit when:** more commands join the group.

## <a id="d15"></a>📜 D15: Documentation choices

**Chosen:** the enforcer kinds as built (agent, ci, hook, script, test, workflow), the gap check shown as built and not wired, the configuration keys in kebab-case, and one README per layer with a table per entity folder · **Where:** [`src/hscaffold/modules/rules/README.md`](../../../src/hscaffold/modules/rules/README.md), [`src/hscaffold/models/rules/README.md`](../../../src/hscaffold/models/rules/README.md) · **Source:** K22, K23

| Option | For | Against |
| --- | --- | --- |
| ✅ Describe the code as built | TKT-8: no invented command; keys match what the config model accepts (D38) | A mismatch with the roadmap's T3.23 kinds, named in the Status line |
| List the T3.23 kinds, or a `rule gap` command | Matches the roadmap | Describes what does not exist |
| One README per entity folder | Smaller pages | Layer not seen at a glance |

**Trade-off:** the READMEs repeat code defaults, so a later change must update both.

**Revisit when:** T3.23 changes the enforcer kinds.

## 🧐 Assumptions behind the choices

None.
