# 🎫 T1.08: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Both scopes are declared, the project one wins on a clash, and nothing of one repository goes global (BR-F3-04, BR-F3-05, [PLAN.md](PLAN.md)).
- The adapter follows the T1.05 interface, and the shared contract suite must pass ([PLAN.md](PLAN.md), criterion 6).
- An adapter opens no file, and the code follows AGENT.md: one class per file, at most five Python files per folder, no module-level code, a `ClassVar` for constants.
- What a tool lacks is reported with what replaces it, never dropped silently (REQ-T05-07).
- The output of a run is never quoted in an error, since it may hold secrets ([`src/hscaffold/adapters/ai/gemini/outputs/output_reader.py:51-60`](../../../src/hscaffold/adapters/ai/gemini/outputs/output_reader.py#L51-L60)).
- The tests run on Windows, macOS and Linux ([PLAN.md](PLAN.md), assumptions).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the adapter keeps its data | `ClassVar`s in the adapter, repeated in `templates.yaml` | Load a YAML catalogue | Two lists to keep equal, held by a test |
| [📜 D2](#d2) | What goes to the global scope | Instructions, agents, skills, commands only | Also `settings.json` | No global hooks or permissions |
| [📜 D3](#d3) | How the project file wins over the global one | Same relative path under each root, `SCOPE_PRECEDENCE` | A public precedence method | The constant is read by no code |
| [📜 D4](#d4) | How Gemini's answer is read | Own `GeminiOutputReader` in `outputs/` | A method in the adapter | One more class and folder |
| [📜 D5](#d5) | Which lack is reported | Only `structured-output` | Also status line and trusted folder | Those two are left to T1.10 and T1.11 |
| [📜 D6](#d6) | How AC1 and AC2 are proved | Render and generate in a temporary tree | Run `hscaffold upgrade` | The command itself is not exercised |
| [📜 D7](#d7) | Who owns `ai/README.md` | T1.11 | T1.08 edits it | The README on develop understates the code until T1.11 |

## <a id="d1"></a>📜 D1: Where the adapter keeps its data

**Chosen:** `ClassVar` tables in the adapter · **Where:** [`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:55-116`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L55-L116) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ `ClassVar`s, plus `templates.yaml` repeating the list | The base `AiToolAdapter` says an adapter opens no file; AGENT.md wants constants as `ClassVar`s | The template list exists twice |
| A YAML catalogue the adapter loads | AGENT.md prefers data in YAML | Needs the loader of I-T07-01, which does not exist yet, and a file read the base class forbids |

**Trade-off:** a test ([`tests/adapters/ai/gemini/templates/test_template_catalog.py:1`](../../../tests/adapters/ai/gemini/templates/test_template_catalog.py#L1)) keeps the two lists equal.

**Revisit when:** the template loader of I-T07-01 exists.

## <a id="d2"></a>📜 D2: What goes to the global scope

**Chosen:** four kinds at `~/.gemini`, and `settings.json` marked repository-only · **Where:** [`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:74-79`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L74-L79), [`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:84`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L84) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Instructions, agents, skills, commands | BR-F3-05 keeps hooks in the project; `settings.json` is also the user's own file | No global hooks |
| Also the settings file | One more thing installed globally | Breaks BR-F3-05 and would overwrite the user's file |

**Trade-off:** hooks and permissions exist only at project scope. T1.11 merges `settings.json` key by key.

**Revisit when:** the owner settles Q10 on hooks at the global scope (open question, not decided here).

## <a id="d3"></a>📜 D3: How the project file wins

**Chosen:** the same relative path below each root, plus `SCOPE_PRECEDENCE` · **Where:** [`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:80`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L80), [`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:146-157`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L146-L157) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Same path under each root; a constant records the order | Gemini CLI reads the workspace before the user folder, so no code is needed; no public method beyond the T1.05 interface | `SCOPE_PRECEDENCE` is read by no code |
| A new public method | Makes the rule testable in code | Adds to the interface, which the contract suite fixes |

**Trade-off:** the rule is shown by a test that places both files, not enforced by the adapter.

**Revisit when:** T1.10 resolves the precedence itself.

## <a id="d4"></a>📜 D4: How the answer is read

**Chosen:** `GeminiOutputReader`, called by `read_output` · **Where:** [`src/hscaffold/adapters/ai/gemini/outputs/output_reader.py:17-158`](../../../src/hscaffold/adapters/ai/gemini/outputs/output_reader.py#L17-L158), [`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:276-287`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L276-L287) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ A class of its own in `outputs/` | One class per file; keeps `gemini/` under five Python files | A folder and a class more |
| Parse inside the adapter | One file less | Breaks the file-shape rules and the five-file limit |

**Trade-off:** a non-zero exit, a non-null `error` and a missing `response` all give `SEAdapterOutputUnreadable` with a fixed cause, never the text.

**Revisit when:** another adapter needs the same parsing, so a shared base would be written.

## <a id="d5"></a>📜 D5: Which lack is reported

**Chosen:** `structured-output` only · **Where:** [`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:261-274`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L261-L274), [`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:58-60`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L58-L60) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ One lack | Gemini CLI has no JSON-schema answer, and the status line and trusted folder (REQ-T13-09) are not capabilities of the interface | Two items of REQ-T13-09 are not reported here |
| Also those two | More complete report | They are not in `AdapterCapability` |

**Trade-off:** left to T1.10 and T1.11.

**Revisit when:** the interface adds capabilities for them.

## <a id="d6"></a>📜 D6: How AC1 and AC2 are proved

**Chosen:** render with `TemplateRenderer` and write with `Generation` in a temporary project and home · **Where:** [`tests/adapters/ai/gemini/templates/test_template_generation.py:43-57`](../../../tests/adapters/ai/gemini/templates/test_template_generation.py#L43-L57) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Simulated generation | `hscaffold upgrade` is T1.10, which does not exist yet | The command is not run; the review noted it |
| `hscaffold upgrade` | The real path | Not available |

**Trade-off:** the proof holds for the pieces, not for their wiring.

**Revisit when:** T1.10 lands. The follow-up of one way to resolve templates across adapters would let `upgrade` prove it.

## <a id="d7"></a>📜 D7: Who owns the ai/ README

**Chosen:** T1.11 · **Where:** [`src/hscaffold/adapters/ai/gemini/README.md`](../../../src/hscaffold/adapters/ai/gemini/README.md) is the only README written here · **Source:** the review, the owner's scope decision

| Option | For | Against |
| --- | --- | --- |
| ✅ T1.08 writes only `gemini/README.md` | Keeps parallel tickets off each other's files (TKT-16) | `ai/README.md` still calls `gemini/` a placeholder |
| T1.08 edits `ai/README.md` | README current at merge | It is T1.12's file; a clash under TKT-16 |

**Trade-off:** accepted by the owner. The fix is the follow-up for T1.11 in [EXPLAIN.md](EXPLAIN.md).

**Revisit when:** T1.11's plan gives the file to a task.

## 🧐 Assumptions behind the choices

- The README of `ai/` is T1.12's file and T1.11 names Gemini in it: supports [D7](#d7).
- The adapter opens no file, as the base class says: supports [D1](#d1).
