# 🎫 T1.11: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A second upgrade writes nothing and a refusal writes nothing (NFR-REL-01, NFR-REL-07, [TICKET.md](TICKET.md)).
- The team's keys survive every upgrade, and a drifted harness key is named ([TICKET.md](TICKET.md) criteria 1 and 2).
- [`AGENT.md`](../../../AGENT.md) rules: one class per file, no nested functions, `match`/`case` on enums, models never log, no hard-coded data ([`AGENT.md`](../../../AGENT.md)).
- Hooks and the hook catalogue are out of scope (REQ-T13-01, P3), so no claim that a hook runs ([TICKET.md](TICKET.md)).
- The three adapters registered here must pass the contract suite ([TICKET.md](TICKET.md) criterion 7).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How `DriftReport` holds per-key findings | One state per path, no repeated (path, detail) | One finding per file with keys joined | A model change the plan did not foresee, with no model test yet |
| [📜 D2](#d2) | When a settings file is written | Compare normalised text, write only on a difference | Compare the merged dict | A reformatted file is rewritten once |
| [📜 D3](#d3) | Missing file | `Path.exists` before reading | Catch the unreadable error | Two steps instead of one |
| [📜 D4](#d4) | Merge recursion | Three private recursive helpers | One walker with a mode | Some duplicated branching |
| [📜 D5](#d5) | List membership | `==` through `in`, new lists | Hash by `json.dumps`, mutate | O(n*m) on small lists |
| [📜 D6](#d6) | [`.gitignore`](../../../.gitignore) matching | Exact line, `entry` or `/entry` | Parse gitignore patterns | Equivalent wildcards not recognised |
| [📜 D7](#d7) | Walking a tool folder | `os.walk` with `onerror` logging | `rglob` or `Path.walk` | Excepted folders still walked |
| [📜 D8](#d8) | Managed paths and exceptions | `frozenset`, prefix `/` or equality | Globs | No glob support |
| [📜 D9](#d9) | Base declaration methods | Concrete, return `[]` | Abstract | An adapter can forget an override |
| [📜 D10](#d10) | Per-adapter declarations | `match`/`case` on scope with constants | `if/else` or literals | A few extra lines |
| [📜 D11](#d11) | CI deny list | 12 entries, `git merge` dropped | 13 entries | CI file alone misses branch merge |
| [📜 D12](#d12) | Wide allow patterns | One tuple, prefix match | Exact and prefix tuples, regexes | Wildcard forms missed |
| [📜 D13](#d13) | Hook command collection | Defensive helper walking the dict | A Pydantic model | Several `isinstance` checks |
| [📜 D14](#d14) | Cursor rule file | One pointer line | Copy rule text, new template | The brief forbade a second template |
| [📜 D15](#d15) | Tests of the four adapters | One file per adapter, helpers repeated | Shared helper or base class | Duplication |
| [📜 D16](#d16) | Reading templates in tests | Through `templates.yaml` or `templates()` | Render, or pin `templates()` | Tests depend on the catalogue layout |
| [📜 D17](#d17) | Hook guard check in tests | Collect every `command` and test the prefix | One JSON path per tool | Looser about the event |
| [📜 D18](#d18) | README claims about refusals | Say hooks come with REQ-T13-01 | Describe hooks as working | A forward reference |
| [📜 D19](#d19) | README placement of new material | Keep shape, correct only wrong statements | Rewrite from the template | Older prose not fully re-audited |
| [📜 D20](#d20) | Settings digest | Digest of the harness's part only | Digest of the whole file | Differs from other managed files |
| [📜 D21](#d21) | Building findings in the `DriftReport` tests | `a_finding` helper with an optional `detail` | Build `DriftFinding` inline in each test | One more optional argument |

## <a id="d1"></a>📜 D1: How `DriftReport` holds per-key findings

**Chosen:** one state per path and no repeated (path, detail) pair · **Where:** [`drift_report.py:34`](../../../src/hscaffold/models/managed/drift/reports/drift_report.py#L34) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Relax the rule | Brief and tests need one DRIFTED finding per key under one path; still refuses two states for a path and exact repeats | Changes a model the plan did not list |
| One finding per file, keys joined in the detail | Keeps the model unchanged | The doctor could not name each key as separate findings |
| Keep distinct paths | No change | Cannot express a finding per key |

**Trade-off:** a model change for one finding per key. No model test covers it yet (follow-up).

**Revisit when:** the report format gains a key field.

## <a id="d2"></a>📜 D2: When a settings file is written

**Chosen:** one `_load` returns the text and the object; write only if the new text differs · **Where:** [`settings_file.py:70`](../../../src/hscaffold/managed/settings/settings_file.py#L70) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare exact text | One read; a second run writes nothing (NFR-REL-01) | A reformatted file is rewritten once |
| Compare the merged dict with the current dict | Ignores formatting | A hand-reformatted file stays unformatted |
| Read the file again to compare bytes | Simple | A second read |

**Trade-off:** one rewrite of a reformatted file for byte-exact idempotence.

**Revisit when:** teams complain about the rewrite.

## <a id="d3"></a>📜 D3: Missing file

**Chosen:** test `path.exists()` before reading, so a folder at the path becomes `SESettingsFileUnreadable` · **Where:** [`settings_file.py:236`](../../../src/hscaffold/managed/settings/settings_file.py#L236) (`key_report`), [`git_ignore_file.py:41`](../../../src/hscaffold/managed/git_ignores/git_ignore_file.py#L41) · **Source:** K10, K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Check existence first | An unreadable existing file still raises; absence is no error | Check and read are two steps |
| Catch the unreadable error as absence | One step | It would hide a real unreadable file |

**Trade-off:** two steps for a correct distinction.

**Revisit when:** `TextFile` gains a distinct missing-file error.

## <a id="d4"></a>📜 D4: Merge recursion

**Chosen:** `_merge_dicts`, `_remove_dicts`, `_compare` behind three public methods · **Where:** [`settings_merge.py:35-112`](../../../src/hscaffold/managed/settings/merges/settings_merge.py#L35-L112) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Three private helpers | Nested functions are forbidden; public methods log once, not per level | Dict/list branching is duplicated |
| One walker with a mode | Less duplication | A mode parameter makes each branch harder to read |
| Public methods recursing | Fewer methods | Logs `INFO` at every level |

**Trade-off:** duplication for simple helpers.

**Revisit when:** a fourth operation needs the same walk.

## <a id="d5"></a>📜 D5: List membership

**Chosen:** `==` through `in`, new lists per call · **Where:** [`settings_merge.py:47-51`](../../../src/hscaffold/managed/settings/merges/settings_merge.py#L47-L51) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ `in` | Works for unhashable dict items; never mutates arguments | O(n*m) |
| Hash via `json.dumps` | Linear | Extra serialisation; key order concerns |
| In-place mutation | No copy | Mutates the caller's data |

**Trade-off:** quadratic cost on small settings lists.

**Revisit when:** a settings list reaches thousands of items. No measurement was made.

## <a id="d6"></a>📜 D6: [`.gitignore`](../../../.gitignore) matching

**Chosen:** strip each line and compare with `entry` or `/entry` · **Where:** [`git_ignore_file.py:56`](../../../src/hscaffold/managed/git_ignores/git_ignore_file.py#L56) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact text | Simple, predictable | A wildcard covering the entry is not recognised, so the entry is added |
| Parse gitignore patterns | Recognises equivalents | Much more code for a small gain |

**Trade-off:** a possible redundant line.

**Revisit when:** duplicates reported.

## <a id="d7"></a>📜 D7: Walking a tool folder

**Chosen:** `os.walk(followlinks=False)` with an `onerror` that logs a warning · **Where:** [`tool_folder.py:72-100`](../../../src/hscaffold/managed/tool_folders/tool_folder.py#L72-L100) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `os.walk` | Reports unlistable folders through `onerror`; nothing raises | Excepted folders are walked before filtering (follow-up) |
| `Path.rglob` | Short | Swallows errors silently |
| `Path.walk` | Modern | Not chosen; no reason recorded (open point) |

**Trade-off:** `.claude/worktrees/` is walked in full.

**Revisit when:** the follow-up prunes dirnames.

## <a id="d8"></a>📜 D8: Managed paths and exceptions

**Chosen:** `frozenset` of managed paths; exception ending `/` is a prefix, else equality · **Where:** [`tool_folder.py:34`](../../../src/hscaffold/managed/tool_folders/tool_folder.py#L34), [`:61`](../../../src/hscaffold/managed/tool_folders/tool_folder.py#L61) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Prefix or equality | Cheap; the exact semantics of the interface | No globs |
| `fnmatch` | Flexible | Not required by the interface |
| `relative_to` | Path-aware | More code |

**Trade-off:** no glob exceptions.

**Revisit when:** an adapter needs a pattern.

## <a id="d9"></a>📜 D9: Base declaration methods

**Chosen:** concrete, empty lists · **Where:** [`ai_tool_adapter.py:266`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L266) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Concrete | Adapters owning no folder need no change | A forgotten override is not caught by mypy |
| Abstract | Forces every adapter to decide | Touches every adapter and contract-suite stand-in |

**Trade-off:** safety of override for no churn.

**Revisit when:** an adapter forgets its folder.

## <a id="d10"></a>📜 D10: Per-adapter declarations

**Chosen:** `match`/`case` on scope, with `TOOL_FOLDER`-style constants, `[]` outside project scope · **Where:** [`codex_adapter.py:273`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L273), [`gemini_adapter.py:261`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L261), [`cursor_adapter.py:248`](../../../src/hscaffold/adapters/ai/cursor/cursor_adapter.py#L248), [`antigravity_adapter.py:222`](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py#L222), [`claude_code_adapter.py:414`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L414) · **Source:** K15 to K19

| Option | For | Against |
| --- | --- | --- |
| ✅ `match`/`case` | Follows [`AGENT.md`](../../../AGENT.md); explicit for future scopes; no hard-coded data | A few more lines |
| `if/else` | Shorter | Against the `match`/`case` rule |
| Literals or unconditional return | No constant | Hard-coded data; wrong at global scope |

Cursor reuses `EDITOR_FOLDER` and `COMMAND_LINE_FOLDER`; Codex declares `.codex` only, because `.agents/` is shared with Antigravity (PLAN.md).

**Trade-off:** verbosity for consistency. **Revisit when:** a scope is added.

## <a id="d11"></a>📜 D11: CI deny list

**Chosen:** 12 entries without `Bash(git merge:*)` · **Where:** [`claude_code_adapter.py:94`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L94) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ 12 entries | The K06 test asserts 12 | REQ-T13-05 names branch merges; the CI file alone does not deny them |
| 13 entries | Matches REQ-T13-05 | Fails the count test |
| Drop `gh pr merge` instead | Keeps `git merge` | Drops a merge the requirement names |

**Trade-off:** git merge stays denied by the project settings, which `claude --settings` adds to. The reviewer logged this as a follow-up.

**Revisit when:** the follow-up is done (it should win).

## <a id="d12"></a>📜 D12: Wide allow patterns

**Chosen:** one tuple, exact for `Bash`, prefix otherwise · **Where:** [`claude_code_adapter.py:81`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L81) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ One tuple | The interface names one constant | Misses `Bash(git *)`, `Bash(gh *)` forms |
| Two tuples | Clear split | Two constants |
| Regexes | Cover wildcards | Harder to read |

**Trade-off:** deny wins over allow, so this is no hole today. **Revisit when:** the follow-up is done.

## <a id="d13"></a>📜 D13: Hook command collection

**Chosen:** private `_hook_commands` walking the dict defensively · **Where:** [`claude_code_adapter.py:267`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L267) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Defensive walk | Pure; tolerates any team shape | Several `isinstance` checks |
| Pydantic model | Typed | Would refuse a team's own shapes |
| Inline loops | No helper | Harder to read |

**Trade-off:** a verbose helper. **Revisit when:** a settings model exists.

## <a id="d14"></a>📜 D14: Cursor rule file

**Chosen:** one pointer line to `AGENTS.md` · **Where:** [`hscaffold.mdc:5`](../../../src/hscaffold/adapters/ai/cursor/templates/cursor/rules/hscaffold.mdc#L5) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Pointer line | The brief forbade a second template and any new rule | Little content |
| Copy the Grok rule text | Richer | Forbidden |
| New template | Separation | Forbidden |

**Trade-off:** minimal rule. **Revisit when:** the rules catalogue (P3) lands.

## <a id="d15"></a>📜 D15: Tests of the four adapters

**Chosen:** one test file per adapter, same helpers repeated · **Where:** [`test_codex_adapter_surfaces.py`](../../../tests/adapters/ai/codex/codex_adapter/surfaces/test_codex_adapter_surfaces.py) and its three siblings · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Repeat | The brief lists only four files; a new shared file would break the files allowed | Duplication |
| Shared helper module | One copy | Needs a new file |
| Shared base test class | One copy | Same, and [`AGENT.md`](../../../AGENT.md) asks for one `Test` class per file |

**Trade-off:** duplication. **Revisit when:** a fifth adapter appears.

## <a id="d16"></a>📜 D16: Reading templates in tests

**Chosen:** through each adapter's `templates.yaml` (Gemini, Cursor, Antigravity) or `CodexAdapter.templates()` · **Where:** `_template_file` in each surfaces test · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Catalogue or `templates()` | The brief asks for the template's bytes | Depends on the `templates.yaml` layout |
| Render with `TemplateRenderer` | Real output | Tests the renderer too |
| Pin `templates()` on every adapter | Uniform | An interface nobody pinned |

**Trade-off:** coupling to the catalogue. **Revisit when:** all adapters expose `templates()`.

## <a id="d17"></a>📜 D17: Hook guard check in tests

**Chosen:** collect every `command` value and test the prefix `hscaffold hook guard` · **Where:** `_commands` in each surfaces test · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Recursive collector | Survives different event names (Cursor `beforeShellExecution`, Antigravity `BeforeTool`) | Looser about which event |
| One JSON path per tool | Strict | Breaks when a tool renames events |

**Trade-off:** looseness. **Revisit when:** the hook catalogue (REQ-T13-01) fixes events.

## <a id="d18"></a>📜 D18: README claims about refusals

**Chosen:** state real refusals (Codex prefix rules, Gemini `tools.exclude`, hook files) and say the hook commands come with REQ-T13-01 (P3) · **Where:** [`codex/README.md:61-65`](../../../src/hscaffold/adapters/ai/codex/README.md#L61-L65), [`gemini/README.md:67-71`](../../../src/hscaffold/adapters/ai/gemini/README.md#L67-L71) · **Source:** K22, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Accurate wording | No `hscaffold hook` command and no Git hook installer exist | A forward reference |
| Describe hooks as working | Matches the spec's end state | The code does not support it (TKT-8) |
| Remove the sentence | Short | Loses the plan |

**Trade-off:** three rows still say hooks refuse now (follow-ups). **Revisit when:** P3 lands.

## <a id="d19"></a>📜 D19: README placement

**Chosen:** keep each README's shape, correct only the contradicted statements, add a Business logic bullet; demote the Claude Code "Paths, models and tools" section to a subsection of "How it works" · **Where:** [`claude_code/README.md`](../../../src/hscaffold/adapters/ai/claude_code/README.md) · **Source:** K21, K22

| Option | For | Against |
| --- | --- | --- |
| ✅ Targeted edits | Smaller diffs; the section order `readmes.py check` wants holds | Older prose not fully re-audited |
| Rewrite from the template | Uniform | Risk of losing correct content |

**Trade-off:** less audit. **Revisit when:** a README is next reworked.

## <a id="d20"></a>📜 D20: Settings digest

**Chosen:** sha256 of the harness's part in canonical JSON, sorted keys, no spaces · **Where:** [`settings_file.py:160`](../../../src/hscaffold/managed/settings/settings_file.py#L160) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Harness's part | A team edit of its own keys never reads as drift | Differs from whole-file digests of other managed files |
| Whole file | Uniform | Team edits would be drift |

**Trade-off:** `doctor` and `uninstall` are not wired to it yet (follow-up). **Revisit when:** they are.

## <a id="d21"></a>📜 D21: Building findings in the `DriftReport` tests

**Chosen:** extend the `a_finding` helper with an optional `detail` argument · **Where:** [`test_drift_report.py:19`](../../../tests/models/managed/drift/reports/test_drift_report.py#L19) · **Source:** K23

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional `detail` on `a_finding` | The helper stays small and shared by every test of the file, and the new tests for several details on one path read in one line | The signature gets one more optional argument |
| Build `DriftFinding` inline in each test | No change to the helper | Each new test repeats the construction |

**Trade-off:** one optional argument on a test helper. **Revisit when:** the helper needs more than one optional field.

## 🧐 Assumptions behind the choices

None.
