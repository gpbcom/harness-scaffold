# 🎫 T7.06: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Every bad value of a model raises its own `SE` exception, and no class holds more than one entity per file ([`AGENT.md`](../../../AGENT.md)).
- A raise is preceded by an ERROR log, and only `_unsupported` is exempt from that scanner ([`AGENT.md`](../../../AGENT.md)).
- `[x]` belongs to `Theme.MARKERS`, which only `core/terminal` may own ([`src/hscaffold/module/adoption/review/view/view.py`](../../../src/hscaffold/module/adoption/review/view/view.py)).
- An invalid review file is never overwritten, and its error names the field and the line (AC 9 of [TICKET.md](TICKET.md)).
- Non-interactive mode asks nothing, and a rule with no decision stays proposed and out (AC 3).
- The review must not leak a secret, so statements are never logged ([`src/hscaffold/module/adoption/review/interaction/statement.py`](../../../src/hscaffold/module/adoption/review/interaction/statement.py)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Reading the review file with lines | Compose YAML nodes, then construct values per node | A custom Loader that stores lines | Values are built node by node |
| [📜 D2](#d2) | Writing the review file | `mkstemp` in the target folder, then `os.replace` | `Path.write_text` | Manual cleanup of the temporary file |
| [📜 D3](#d3) | Locating a model error | A `FIELD_BY_ERROR` map | Parse the field out of the message | The map follows the model's exceptions by hand |
| [📜 D4](#d4) | Model validation | Own before-mode checks and an after validator for cross-field rules | Pydantic coercion | The config block is repeated |
| [📜 D5](#d5) | Rebuilding rules | Validate `model_dump` with the changed fields | `model_copy(update=...)` | Every field is re-validated |
| [📜 D6](#d6) | What counts as waiting | Total minus accepted minus rejected | Count rules without a decision | A confirmed rule held by a conflict counts as waiting |
| [📜 D7](#d7) | ReviewView and the marker | Plain class, `(x)` marker | A `TerminalView` subclass and `[x]` | The marker differs from the screen page |
| [📜 D8](#d8) | Logging before raising | ERROR inline at each raise | A helper that logs and returns | The logging is repeated |
| [📜 D9](#d9) | Conflict round | One `_ask_rule` helper and a recheck before each rule | Duplicate the key handling | One extra ledger call per rule |
| [📜 D10](#d10) | Review step structure | One helper per branch | One long `review()` | More methods |
| [📜 D11](#d11) | Conflict line input | Accepts rules or ids | Rules only | A vaguer contract and "unknown" citations |
| [📜 D12](#d12) | README diagrams | Dashed links in the flow, prose steps, one class diagram | Separate diagrams or a table | A larger diagram and more prose |

## <a id="d1"></a>📜 D1: Reading the review file with lines

**Chosen:** `yaml.compose` for nodes and lines, then `SafeLoader.construct_object` per node · **Where:** [`src/hscaffold/module/adoption/review/file/file.py:110`](../../../src/hscaffold/module/adoption/review/file/file.py#L110) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Compose, then construct per node | No custom Loader class, one class per file | Two passes |
| `safe_load` plus a line-tracking loader | Simple values | A second loader to keep in step |
| Custom Loader subclass | One pass | A second class in the file, against one class per file |

**Trade-off:** values are built node by node, which is enough for a small file.

**Revisit when:** the review file grows large enough for two passes to matter. No measurement was made.

## <a id="d2"></a>📜 D2: Writing the review file

**Chosen:** `tempfile.mkstemp` in the target folder, `os.replace`, temporary file removed on `OSError` · **Where:** [`src/hscaffold/module/adoption/review/file/file.py:222`](../../../src/hscaffold/module/adoption/review/file/file.py#L222) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `mkstemp` and replace | Exclusive file, explicit encoding and newline, the old file survives a failure | Manual cleanup |
| `Path.write_text` | Shortest | A failed write can truncate saved decisions, which the review resumes from |
| `NamedTemporaryFile(delete=False)` | Standard helper | Less control of encoding and newline, per the worker |

**Trade-off:** a few more lines for a file that is never half written.

**Revisit when:** a shared atomic-write helper exists in `core`.

## <a id="d3"></a>📜 D3: Locating a model error

**Chosen:** a `ClassVar` map from error class to kebab-case key · **Where:** [`src/hscaffold/module/adoption/review/file/file.py:53`](../../../src/hscaffold/module/adoption/review/file/file.py#L53) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `FIELD_BY_ERROR` | Explicit, robust to message changes | Must follow the model's exceptions |
| Parse the message | No map | Breaks when a message is reworded |

**Trade-off:** one map to maintain for a line number that AC 9 requires.

**Revisit when:** the model exceptions carry their field name.

## <a id="d4"></a>📜 D4: Model validation

**Chosen:** mirror `ExtractedRule`: before-mode validators per field, the status-dependent rules in an after validator · **Where:** [`src/hscaffold/model/module/adoption/review/decision/decision.py:173`](../../../src/hscaffold/model/module/adoption/review/decision/decision.py#L173) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Own validators, after validator for edited-statement | Own exception with cause and action per value; the after validator sees both fields | The edited-statement before validator cannot know the status; `model_config` repeated |
| Pydantic coercion | Less code | A generic `ValidationError`, which the tests do not accept |
| A shared base for the config | No repetition | A shared base the model was kept free of |
| Status check inside the validator via `ValidationInfo` | One place | Field order dependent |

The outcome's accepted check ([`outcome.py:133`](../../../src/hscaffold/model/module/adoption/review/outcome/outcome.py#L133)) raises on the first offending rule and names its id, rather than collecting all ids.

**Trade-off:** repeated config and only the first problem reported, for specific messages.

**Revisit when:** a second review model needs the same config.

## <a id="d5"></a>📜 D5: Rebuilding rules

**Chosen:** `_rebuilt` validates `model_dump(by_alias=False)` with the changed fields · **Where:** [`src/hscaffold/module/adoption/review/ledger/ledger.py:47`](../../../src/hscaffold/module/adoption/review/ledger/ledger.py#L47) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Validate a dump | A new field needs no code change, and the edit is validated again | Re-validates every field, secrets included |
| `model_copy(update=...)` | Cheap | Forbidden by the brief, and it skips validation |
| Field by field | Explicit | Breaks when `ExtractedRule` grows |

**Trade-off:** a small cost per rule for safety.

**Revisit when:** a rule list is large enough for validation to show in a profile.

## <a id="d6"></a>📜 D6: What counts as waiting

**Chosen:** `waiting = total - accepted - rejected` · **Where:** [`src/hscaffold/module/adoption/review/ledger/ledger.py:218`](../../../src/hscaffold/module/adoption/review/ledger/ledger.py#L218) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Neither accepted nor rejected | Matches the brief, and a confirmed rule held by a conflict is not lost | Applies the rules several times |
| Rules without a decision | Cheaper | A confirmed rule held by a conflict would be neither kept nor counted |

**Trade-off:** repeated work for a count that matches AC 3.

**Revisit when:** the review of a large rule set is slow.

## <a id="d7"></a>📜 D7: ReviewView and the marker

**Chosen:** a plain class with a `console` attribute, `write` for the help line when it fits, and `(x)` for confirmed and edited · **Where:** [`src/hscaffold/module/adoption/review/view/view.py:117`](../../../src/hscaffold/module/adoption/review/view/view.py#L117) · **Source:** K13, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain class, `console.write`, `(x)` | The interface needs a console and several display methods; `write` keeps the double spaces of [`HELP_LINE`](../../../src/hscaffold/module/adoption/review/view/view.py#L56); `(x)` is not a `Theme` marker | `(x)` differs from S-F2-02 and from the `[-]` and `[ ]` brackets |
| `TerminalView` subclass like `ScanView` | Same base | One `display()` does not fit |
| `console.text` always | Wraps | Collapses runs of spaces |
| Keep `[x]` and exempt the file | Matches the page | Forbidden: `[x]` is Theme's FAILED marker |

**Trade-off:** a visible gap with the screen page, recorded as a follow-up.

**Revisit when:** the owner of S-F2-02 rules on the marker, or `core/terminal` gets a check-box marker.

## <a id="d8"></a>📜 D8: Logging before raising

**Chosen:** an ERROR log inline at each raise, `_error` only builds the exception · **Where:** [`src/hscaffold/module/adoption/review/file/file.py:75`](../../../src/hscaffold/module/adoption/review/file/file.py#L75) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline log | Passes the raise-log scanner honestly | Repeated at each site |
| A `_fail` helper | Less repetition | Not recognised by the scanner |
| A helper named `_unsupported` | Exempt | Dodges the rule, so rejected |

**Trade-off:** repetition for a scanner that stays unbent.

**Revisit when:** the scanner learns another exempt helper.

## <a id="d9"></a>📜 D9: Conflict round

**Chosen:** `_ask_rule` shared by both passes, with `unresolved_conflicts` rechecked before each rule · **Where:** [`src/hscaffold/module/adoption/review/interaction/interaction.py:196`](../../../src/hscaffold/module/adoption/review/interaction/interaction.py#L196) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Shared helper and recheck | One `match`/`case`; asking order unchanged; a resolved pair is not asked again | An extra ledger call per rule |
| Duplicate the key handling | Independent passes | Two copies of the keys |
| Restart the pass after each decision | Simple | Changes the order |
| Ask only the first rule of a pair | Fewer questions | Needs a recompute |

Group confirmation ([`_confirm_group`](../../../src/hscaffold/module/adoption/review/interaction/interaction.py#L113)) decides in memory and writes once, and `StatementPrompt` logs only lengths and reasons, never the text, as it may hold a secret.

**Trade-off:** an extra call per rule for a loop that ends when a pair is resolved.

**Revisit when:** a rule set with many conflicts makes the recheck slow.

## <a id="d10"></a>📜 D10: Review step structure

**Chosen:** one helper per branch (`_unattended`, `_interactive`, `_cancelled`, `_applied`), so that `review()` only dispatches; the non-interactive warnings map ids back to rules · **Where:** [`src/hscaffold/module/adoption/review/review.py:74`](../../../src/hscaffold/module/adoption/review/review.py#L74) · **Source:** K15, K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Helpers per branch | Each has one outcome and a docstring | More methods |
| One long `review()` | One place | Hard to log and read |

`ReviewStep` follows `MergeStep` ([`step.py:53`](../../../src/hscaffold/module/adoption/review/step/step.py#L53)) and logs counts only.

**Trade-off:** more methods for readable branches.

**Revisit when:** a branch grows.

## <a id="d11"></a>📜 D11: Conflict line input

**Chosen:** `conflict_line(Union[ExtractedRule, str], ...)` · **Where:** [`src/hscaffold/module/adoption/review/view/view.py:254`](../../../src/hscaffold/module/adoption/review/view/view.py#L254) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Rules or ids | Satisfies the interaction test's typing | Vaguer contract; "unknown" citations |
| `ExtractedRule` only, as the interface pins | Precise | The interaction test then fails mypy |

**Trade-off:** working code now with a vague signature, accepted by the reviewer.

**Revisit when:** the first follow-up of EXPLAIN.md is done.

## <a id="d12"></a>📜 D12: README diagrams

**Chosen:** dashed links from the extraction stages to merge and review, a cancelled exit node, prose steps linked to files, and one class diagram for the review models · **Where:** [`src/hscaffold/module/adoption/README.md`](../../../src/hscaffold/module/adoption/README.md) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Flowchart, numbered prose, one class diagram | The whole flow in one picture, links to each file | The per-key interaction is only in prose; the diagram grows |
| A sequence diagram of the review | Shows the keys | Loses the flow |
| A table of keys | Compact | No links in the code order |

**Trade-off:** length in the README for a flow that stays readable.

**Revisit when:** T7.07 adds the installation step.

## 🧐 Assumptions behind the choices

- A conflict pair is resolved once one rule is rejected and the other decided: supports [D6](#d6) and [D9](#d9).
- A model error is located at its key's line, else the entry's: supports [D1](#d1) and [D3](#d3).
- `(x)` replaces `[x]` because `[x]` is Theme's FAILED marker: supports [D7](#d7).
- `conflict_line` accepts ids: supports [D11](#d11).
- The README describes the code as it stands: supports [D12](#d12).
