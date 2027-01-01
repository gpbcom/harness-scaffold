# 🎫 T9.75: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A file inside the ticket's areas goes to the blocked task with no stop; an unowned importer inside them refuses the plan, outside them it warns ([REQ-T06-35](../../specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md), [D67](../../specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)).
- A blocker claim is proved before a file changes hands ([BR-F5-15](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md)).
- The importers are listed by a script, never a model ([TICKET.md](TICKET.md), criterion 1).
- Layers, one class per file, no public raw dictionary, no command logic ([`AGENT.md`](../../../AGENT.md)).
- The same tree gives the same bytes on three platforms ([platforms](../../specs/05-non-functional/platforms.md#measure)).
- The plan stayed off the code files that [T9.71](../T9.71/TICKET.md) held, and changed no existing public signature but by adding optional parameters ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How a pack lists importers | Optional `ImporterScanner` matched by pack id | An operation of `LanguagePack` | A second interface to keep |
| [📜 D2](#d2) | How a plan says what it changes | `changes` field of a task | Read it from the free text of `interface` | The planner must fill it |
| [📜 D3](#d3) | Keep old digests | Wrap serialiser drops empty `changes` | `Field(exclude_if=...)` | One serialiser method |
| [📜 D4](#d4) | What the ticket's areas are | The `Where` paths; none known, all stop | No areas means no limit | Unknown rows stop runs |
| [📜 D5](#d5) | How areas match | Exact path, or prefix ending `/` | `FileOwnership.matches` | Stricter matching |
| [📜 D6](#d6) | Own path normalisation | Private one in `TicketArea` | `FileOwnership.normalise` | Some repeated lines |
| [📜 D7](#d7) | No areas in `ClaimJudge` | `area` is `None` | Empty list means unlimited | One optional attribute |
| [📜 D8](#d8) | Test-writer source claim | BR-F5-15 rule unchanged | Apply the outside stop too | Areas do not bound it |
| [📜 D9](#d9) | How the outside stop reaches the person | Existing stopping path | Change the wave code | Shared error type |
| [📜 D10](#d10) | When areas are read | Lazily, on first judgement | In the constructor | Not re-read in a run |
| [📜 D11](#d11) | What is a public name | Module-level classes and functions | Not recorded | Constants and methods not listed |
| [📜 D12](#d12) | Walking the tree | `os.walk` with pruning | `Path.rglob` | `os.walk` beside `pathlib` |
| [📜 D13](#d13) | Reading a file | `ast.parse` of bytes | `read_text` in UTF-8 | None noted |
| [📜 D14](#d14) | Caching | None | Cache per root | Repeated parsing |
| [📜 D15](#d15) | Same module name twice | Both files listed | Last one wins | Possible extra importer |
| [📜 D16](#d16) | Path checks of `NameImporters` | Direct checks in validators | `RelativePath().is_relative` | Rule not shared |
| [📜 D17](#d17) | Matching the name | `re.fullmatch` | `re.match` | Redundant anchors |
| [📜 D18](#d18) | Repeated names in `changes` | Dropped | Refused | Differs from other lists |
| [📜 D19](#d19) | Sharing the findings | One private `_findings` | Cache or model | Tree parsed again |
| [📜 D20](#d20) | Matching a changed name | Exact, then `Class.method` | Two module depths | Re-exports missed |
| [📜 D21](#d21) | Plan with no `changes` | Return before parsing | Always list | One more branch |
| [📜 D22](#d22) | Unknown changed name | Warning | Refusal | A typo passes |
| [📜 D23](#d23) | Reading areas in the facts | Private helper | Import `StartArea` | Reading exists twice |
| [📜 D24](#d24) | Order of tickets in a sentence | Reading order | Pattern order or by ID | One sort per sentence |
| [📜 D25](#d25) | What a wait warning says | Task and ticket only | Quote the words | No pointer to the sentence |
| [📜 D26](#d26) | Where warnings are printed | Inside `_show`, now async | After each `_present` | git runs again |
| [📜 D27](#d27) | Keeping warnings | Recomputed, not in the plan file | Store them | No record |
| [📜 D28](#d28) | Building the importer check | A helper, where needed | One instance passed down | Built several times |
| [📜 D29](#d29) | Where the refusal happens | Inside `_arrange` | A call in `_plan` | `_arrange` also validates |
| [📜 D30](#d30) | Older claim tests | Pass `areas=["src/"]` | Write roadmap rows | They skip the row reading |
| [📜 D31](#d31) | Tests before the code | Names used in bodies only | Parametrise on them | Longer tests |
| [📜 D32](#d32) | Expected sentences in tests | Literals or class constants, by file | One style | Two styles |
| [📜 D33](#d33) | Pinning the task model | Full dump and pattern equality | Looser checks | Updates on change |
| [📜 D34](#d34) | Scanner test trees | Written into `tmp_path` | Committed fixtures | Longer tests |
| [📜 D35](#d35) | Scanner assertions | Whole model lists | Fields or sets | Depends on equality |
| [📜 D36](#d36) | Judge test set-up | Repeated in its own class | Shared helpers or subclass | Duplication |
| [📜 D37](#d37) | `PlanTask` objects in tests | Local `_task` helper | Shared helper or `model_copy` | Repeated fields |
| [📜 D38](#d38) | `check()` in tests | Bare statement | `assert ... is None` with ignore | No explicit assert |
| [📜 D39](#d39) | Refusal in the planning test | `SETicketPlanInvalid` and cause | Assert the `__cause__` type | Subclass not checked there |
| [📜 D40](#d40) | Extra test cases | Added beyond the briefs | Only the listed cases | Slightly slower |
| [📜 D41](#d41) | Roadmap stand-in | Reuse `write_roadmap` | Other helper or new page | Depends on row text |
| [📜 D42](#d42) | Areas in the orchestrator README | A separate paragraph | An eighth rule | Less tidy list |
| [📜 D43](#d43) | Linking instead of repeating | Links to the code | Repeat the spec sentence | Reader opens the module |
| [📜 D44](#d44) | Scanner in the pack README | Own subsection | Row in the class table | README depends on engine modules |
| [📜 D45](#d45) | Facts line in the ticket README | Describe what is written | Write task owners | No owner shown |
| [📜 D46](#d46) | Ticket README tree | Add the two folders | Leave it | Two more lines |
| [📜 D47](#d47) | Parity page | New section beyond the checklist | A checklist row | No test state |
| [📜 D48](#d48) | Interface page | Companion section | Folded into operations | Separate block |

## <a id="d1"></a>📜 D1: How a language pack lists importers

**Chosen:** an optional companion interface, matched by `PACK_ID` · **Where:** [`src/hscaffold/extension/pack/importer.py:13`](../../../src/hscaffold/extension/pack/importer.py#L13) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional `ImporterScanner` | The same pattern as the packs' linter and settings readers; a pack may leave it out (criterion 4); T9.71 held the pack interface | `PlanImporters` names the scanner classes in `SCANNERS` ([`src/hscaffold/module/ticket/plan/importer/importer.py:41`](../../../src/hscaffold/module/ticket/plan/importer/importer.py#L41)) |
| An operation of `LanguagePack` | One interface | No page names such an operation, and every pack would have to answer it |

**Trade-off:** a new pack with a scanner must be added to `SCANNERS`.

**Revisit when:** a second pack gets a scanner, or a specification names the operation.

## <a id="d2"></a>📜 D2: How a plan states the names it changes

**Chosen:** a `changes` field on a task · **Where:** [`src/hscaffold/model/engine/orchestrator/run/graph/task/task.py:76`](../../../src/hscaffold/model/engine/orchestrator/run/graph/task/task.py#L76) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ `changes` field | A script can read it; the bootstrap harness does the same (D63) | The check only sees what the planner lists |
| Read the free text of `interface` | No new key | A script cannot tell from free text that an existing name changes |

**Trade-off:** a plan that omits a changed name is not refused.

**Revisit when:** a script can derive the changed names from the code.

## <a id="d3"></a>📜 D3: Keeping the digest of existing plans

**Chosen:** a wrap `model_serializer` drops `changes` while empty · **Where:** [`src/hscaffold/model/engine/orchestrator/run/graph/task/task.py:294-310`](../../../src/hscaffold/model/engine/orchestrator/run/graph/task/task.py#L294-L310) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Wrap serialiser | Every old digest and approval stands; no caller changes; matches the journal and workflow step models | A method on the model |
| `Field(exclude_if=...)` | Declarative | The reason it lost was not recorded beyond matching the other models |
| `exclude` at each dump call | No serialiser | Every caller must remember it |

**Trade-off:** one more method for stable plans.

**Revisit when:** the digest no longer depends on the dumped keys.

## <a id="d4"></a>📜 D4: What the ticket's areas are

**Chosen:** the paths between backticks in the row's `Where` column, as `StartArea` reads them; with no known row, nothing lies inside · **Where:** [`src/hscaffold/module/ticket/run/claim/claim.py:84-96`](../../../src/hscaffold/module/ticket/run/claim/claim.py#L84-L96) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ `Where` paths, empty stops | The conservative reading (TKT-8, D47); no page defines the term further | A ticket with no row stops on every unowned file |
| No areas means no limit in `TicketClaims` | Keeps old behaviour | Gives files away without knowing the areas |

**Trade-off:** more stops where the row is unknown.

**Revisit when:** a specification defines the areas.

## <a id="d5"></a>📜 D5: How an area holds a path

**Chosen:** exact path, or case-sensitive prefix for an area ending with `/`; `*` and empty entries are dropped · **Where:** [`src/hscaffold/engine/orchestrator/fix/area/area.py:64-65`](../../../src/hscaffold/engine/orchestrator/fix/area/area.py#L64-L65) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Strict match | A doubtful case stops the run rather than giving a file away | A folder written without `/` holds nothing below it |
| [`FileOwnership.matches`](../../../src/hscaffold/engine/orchestrator/worktree/ownership/ownership.py#L226) | Globs, folders without `/`, case folding, already used for tasks | Looser: it would hold more |

**Trade-off:** stricter than task ownership.

**Revisit when:** rows written without `/` cause needless stops.

## <a id="d6"></a>📜 D6: Normalising paths

**Chosen:** a private method of `TicketArea` · **Where:** [`src/hscaffold/engine/orchestrator/fix/area/area.py:36`](../../../src/hscaffold/engine/orchestrator/fix/area/area.py#L36) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Own method | Keeps the trailing `/` that marks a folder | A few similar lines |
| [`FileOwnership.normalise`](../../../src/hscaffold/engine/orchestrator/worktree/ownership/ownership.py#L196) | Written once | Strips the trailing `/` and spaces |

**Trade-off:** small duplication.

**Revisit when:** one path class serves both.

## <a id="d7"></a>📜 D7: A judge with no areas

**Chosen:** `ClaimJudge.area` is `None` · **Where:** [`src/hscaffold/engine/orchestrator/fix/judge/judge.py:85`](../../../src/hscaffold/engine/orchestrator/fix/judge/judge.py#L85) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `None` | Existing callers keep working; an empty area list still gives nothing away | One optional attribute |
| Empty list means unlimited | One type | A ticket with no usable area would give everything away |

**Trade-off:** two states to read.

**Revisit when:** every caller passes areas.

## <a id="d8"></a>📜 D8: A source file claimed by a test-writer

**Chosen:** BR-F5-15's rule whatever the areas · **Where:** [`src/hscaffold/engine/orchestrator/fix/judge/judge.py:139-150`](../../../src/hscaffold/engine/orchestrator/fix/judge/judge.py#L139-L150) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Unchanged rule | Criterion 7 asks for it | The coding task may get a file outside the areas |
| Apply the outside stop too | One rule for all unowned files | Contradicts criterion 7 |

**Trade-off:** the areas bound only the plain give to the blocked task.

**Revisit when:** REQ-T06-35, still proposed, changes criterion 7.

## <a id="d9"></a>📜 D9: How the outside stop reaches the person

**Chosen:** a new decision `STOP_OUTSIDE` with a reason naming the file, on the wave's existing path for stopping judgements, which raises `SETicketRunTaskFailed` · **Where:** [`src/hscaffold/engine/orchestrator/fix/judge/judge.py:142-144`](../../../src/hscaffold/engine/orchestrator/fix/judge/judge.py#L142-L144) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Existing path | The wave code is unchanged, which T9.71 held | Shares the error type of other stops |
| A separate handling in the wave code | Its own error | Touches a held file |

**Trade-off:** the reason, not the type, tells this stop apart.

**Revisit when:** a caller needs to react to it alone.

## <a id="d10"></a>📜 D10: When the claims read the areas

**Chosen:** lazily, on the first judgement, kept on the instance · **Where:** [`src/hscaffold/module/ticket/run/claim/claim.py:90-96`](../../../src/hscaffold/module/ticket/run/claim/claim.py#L90-L96) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Lazy | A run with no claim never reads the roadmap | `areas` is `None` until then; a roadmap change during a run is not seen |
| In the constructor | Always set | Reads the roadmap for every run |

**Trade-off:** one read per run.

**Revisit when:** the roadmap can change during a run.

## <a id="d11"></a>📜 D11: What counts as a public name

**Chosen:** module-level classes and functions with no leading underscore, imported by `from X import Y`; a leading `src/` is dropped · **Where:** [`src/hscaffold/extension/pack/python/importer/importer.py:216-220`](../../../src/hscaffold/extension/pack/python/importer/importer.py#L216-L220) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Classes and functions, `from` imports | `from` is the form [`AGENT.md`](../../../AGENT.md) prescribes | Module constants, type aliases and `import x` use are not listed |

Open point: no rejected alternative was recorded.

**Trade-off:** a narrower listing for a simple scanner.

**Revisit when:** a missed importer of another kind blocks a run.

## <a id="d12"></a>📜 D12: How the tree is walked

**Chosen:** `os.walk`, pruning hidden and skipped folders, then sorting · **Where:** [`src/hscaffold/extension/pack/python/importer/importer.py:62-68`](../../../src/hscaffold/extension/pack/python/importer/importer.py#L62-L68) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ `os.walk` | Never enters `node_modules` or virtual environments; sorted output | Sits beside `pathlib` |
| `Path.rglob` then filter | Pure `pathlib` | Descends into skipped folders |
| `Path.walk` | Prunes too | Needs Python 3.12; the project supports 3.11 |

**Trade-off:** a second path style.

**Revisit when:** 3.11 support ends.

## <a id="d13"></a>📜 D13: How a file is read

**Chosen:** `ast.parse` of the bytes; a file that fails is skipped · **Where:** [`src/hscaffold/extension/pack/python/importer/importer.py:73-76`](../../../src/hscaffold/extension/pack/python/importer/importer.py#L73-L76) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Bytes | Honours a BOM or coding cookie as Python does | An unreadable file is silent but for a `DEBUG` line |
| `read_text` in UTF-8, as [`source_importers.py`](../../../.claude/scripts/bootstrap_harness/plans/importer/source_importers.py) does | Explicit encoding | Ignores the cookie |

**Trade-off:** none noted by the worker.

**Revisit when:** a skipped file hides an importer.

## <a id="d14"></a>📜 D14: Caching the parsed tree

**Chosen:** no cache · **Where:** [`src/hscaffold/extension/pack/python/importer/importer.py:208`](../../../src/hscaffold/extension/pack/python/importer/importer.py#L208) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Parse each call | Never stale | Each call parses the whole tree; a follow-up |
| Cache per root, as the harness does | Faster | Can go stale after the tree changes |

**Trade-off:** time for freshness. No measure of the cost was made.

**Revisit when:** planning time shows the parsing.

## <a id="d15"></a>📜 D15: Two files with one module name

**Chosen:** collect definitions per file · **Where:** [`src/hscaffold/extension/pack/python/importer/importer.py:223`](../../../src/hscaffold/extension/pack/python/importer/importer.py#L223) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Both files listed | No file is silently lost | Possibly an extra importer |
| One defining file per module, last wins | Simpler map | Loses a file |

**Trade-off:** a possible false positive over a false negative.

**Revisit when:** extra importers cause wrong refusals.

## <a id="d16"></a>📜 D16: Checking the paths of `NameImporters`

**Chosen:** direct checks with the interface's rules · **Where:** [`src/hscaffold/model/extension/pack/importer/importer.py:64-106`](../../../src/hscaffold/model/extension/pack/importer/importer.py#L64-L106) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Direct checks | Match the approved interface | Not shared with other pack models |
| [`RelativePath`](../../../src/hscaffold/model/extension/pack/relative/path/path.py), as `ToolchainCommand` does | Written once | Its rules are not the interface's |

**Trade-off:** a second path rule.

**Revisit when:** the interface's rules and `RelativePath` agree.

## <a id="d17"></a>📜 D17: Matching a name against its pattern

**Chosen:** `fullmatch` on the stripped name · **Where:** [`src/hscaffold/model/extension/pack/importer/importer.py:57`](../../../src/hscaffold/model/extension/pack/importer/importer.py#L57) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `fullmatch` | Does not depend on how `$` treats a trailing newline | The anchors are redundant |
| `re.match` with the anchors | Uses the pattern as written | Depends on `$` |

**Trade-off:** redundant anchors.

**Revisit when:** not needed.

## <a id="d18"></a>📜 D18: Repeated names in `changes`

**Chosen:** stripped of backticks, then dropped after the first · **Where:** [`src/hscaffold/model/engine/orchestrator/run/graph/task/task.py:287-292`](../../../src/hscaffold/model/engine/orchestrator/run/graph/task/task.py#L287-L292) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Drop repeats | Follows the interface; a repeat costs no second planner call | Differs from `covers`, `files` and `depends_on` |
| Refuse duplicates | Consistent with those fields | Refuses a harmless answer |

**Trade-off:** one field behaves differently.

**Revisit when:** the list rules are made uniform.

## <a id="d19"></a>📜 D19: Sharing the findings

**Chosen:** one private `_findings` called by `problems`, `warnings` and `check` · **Where:** [`src/hscaffold/module/ticket/plan/importer/importer.py:115`](../../../src/hscaffold/module/ticket/plan/importer/importer.py#L115) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Recompute | No stale state; no file outside the task | The tree is read again on each call; a follow-up |
| Cache on the instance | One parse | Stale state |
| A findings model in `model/` | One public call | A file outside the task |

**Trade-off:** parsing twice.

**Revisit when:** a caller needs both lists (follow-up).

## <a id="d20"></a>📜 D20: Matching a changed name

**Chosen:** exact match, then `Class.method`, counting only importers that write the method · **Where:** [`src/hscaffold/module/ticket/plan/importer/importer.py:104-113`](../../../src/hscaffold/module/ticket/plan/importer/importer.py#L104-L113) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact then method | Uses only the listing | A re-exported name matches nothing and only warns (follow-up) |
| Two module depths, as the bootstrap harness | Handles more forms | More logic |

**Trade-off:** a missed refusal for re-exported names.

**Revisit when:** the follow-up is done.

## <a id="d21"></a>📜 D21: A plan with no changed name

**Chosen:** return before parsing · **Where:** [`src/hscaffold/module/ticket/plan/importer/importer.py:129-131`](../../../src/hscaffold/module/ticket/plan/importer/importer.py#L129-L131) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Early return | No parsing cost for plans that change no name | One more branch |
| Always list | One path | Parses for nothing |

**Trade-off:** one branch.

**Revisit when:** not needed.

## <a id="d22"></a>📜 D22: A changed name that no scanner lists

**Chosen:** a warning · **Where:** [`src/hscaffold/module/ticket/plan/importer/importer.py:140-144`](../../../src/hscaffold/module/ticket/plan/importer/importer.py#L140-L144) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Warning | A pack with no scanner must refuse nothing (criterion 4); new names are not blocked | A mistyped name passes |
| Refusal | Catches typos | Refuses plans the script cannot judge |

**Trade-off:** typos are only warned about.

**Revisit when:** every pack lists importers.

## <a id="d23"></a>📜 D23: Reading the areas in the planner facts

**Chosen:** a private helper of `PlannerFacts`; the folders section unchanged · **Where:** [`src/hscaffold/module/ticket/plan/fact/fact.py:134-150`](../../../src/hscaffold/module/ticket/plan/fact/fact.py#L134-L150) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Private helper | Avoids an import cycle; the existing section's bytes do not change | The reading exists twice and differs on odd rows (follow-up) |
| Import [`StartArea`](../../../src/hscaffold/module/ticket/start/rule/area/area.py) | One reading | A cycle |
| Use the helper for the folders section too | Less repetition | Changes that section's output |

**Trade-off:** duplication.

**Revisit when:** the follow-up's shared area reader is written.

## <a id="d24"></a>📜 D24: Order of the tickets a brief waits for

**Chosen:** reading order within a sentence · **Where:** [`src/hscaffold/module/ticket/plan/wait/wait.py:76-80`](../../../src/hscaffold/module/ticket/plan/wait/wait.py#L76-L80) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Position in the text | Follows the brief as a person reads it | One sort per sentence |
| Order of the patterns | No sort | Order looks arbitrary |
| By ticket ID, as [`plan_stale_waits.py`](../../../.claude/scripts/bootstrap_harness/plans/wait/plan_stale_waits.py) | Same as the harness | Not the order first found |

**Trade-off:** a small sort.

**Revisit when:** not needed.

## <a id="d25"></a>📜 D25: What a wait warning says

**Chosen:** the task and the ticket only; the caller picks the tasks and gives the done tickets · **Where:** [`src/hscaffold/module/ticket/plan/wait/wait.py:84-102`](../../../src/hscaffold/module/ticket/plan/wait/wait.py#L84-L102) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Ids only | No brief text reaches a warning or log; the class runs no git | Does not show which sentence to edit |
| Quote the words, as the harness does | Easier to fix | Puts brief text in output |
| Skip integrated tasks inside the class | Fewer stale warnings | Needs task state |

**Trade-off:** less help to the editor.

**Revisit when:** people cannot find the sentence.

## <a id="d26"></a>📜 D26: Where the warnings are printed

**Chosen:** inside `_show`, which became async with `_present` · **Where:** [`src/hscaffold/module/ticket/plan/planning.py:221-241`](../../../src/hscaffold/module/ticket/plan/planning.py#L221-L241) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ In `_show` | No view misses its warnings | git runs again when the view is shown a second time |
| After each `_present` call | Fewer git calls possible | A view could be missed |
| Read done tickets once and pass them down | One git run | Longer signatures |

**Trade-off:** a repeated git run.

**Revisit when:** showing the view is slow.

## <a id="d27"></a>📜 D27: Keeping the warnings

**Chosen:** computed each time the view is shown, not stored · **Where:** [`src/hscaffold/module/ticket/plan/planning.py:236-241`](../../../src/hscaffold/module/ticket/plan/planning.py#L236-L241) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Recompute | Always current; the plan file is unchanged | No record of what was shown |
| Store them in the plan file | A record | Goes stale when a ticket is done |

**Trade-off:** no history.

**Revisit when:** a screen or audit needs the warnings.

## <a id="d28"></a>📜 D28: Building the importer check

**Chosen:** a private `_importers(config)` helper · **Where:** [`src/hscaffold/module/ticket/plan/planning.py:164-175`](../../../src/hscaffold/module/ticket/plan/planning.py#L164-L175) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Helper | Shorter signatures; `_plan`'s signature unchanged | Builds a cheap stateless object several times |
| One instance passed down | One build | Longer signatures |

**Trade-off:** repeated construction.

**Revisit when:** the check holds a cache.

## <a id="d29"></a>📜 D29: Where the plan is refused

**Chosen:** `importers.check` inside `_arrange`, in the answer loop's existing `try` · **Where:** [`src/hscaffold/module/ticket/plan/planning.py:193-194`](../../../src/hscaffold/module/ticket/plan/planning.py#L193-L194) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ In `_arrange` | Same path as any other graph refusal, no new `except` | `_arrange` also validates |
| A call in `_plan` after `_arrange` | Names stay clear | Another step in the loop |

**Trade-off:** a method with two jobs.

**Revisit when:** more plan checks join the loop.

## <a id="d30"></a>📜 D30: The older claim tests

**Chosen:** pass `areas=["src/"]` · **Where:** [`tests/module/ticket/run/claim/test_claim.py:47`](../../../tests/module/ticket/run/claim/test_claim.py#L47), [`tests/module/ticket/run/wave/test_claim.py:57`](../../../tests/module/ticket/run/wave/test_claim.py#L57) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Pass areas | One line each; keeps the stop when no row is known | These two tests do not read the roadmap ([`tests/module/ticket/run/claim/test_area.py`](../../../tests/module/ticket/run/claim/test_area.py) does) |
| Write a roadmap row in each test repository | Covers the reading | More set-up |
| Make no areas mean no limit | No test change | Weakens the specified stop |

**Trade-off:** narrower coverage in two tests.

**Revisit when:** not needed.

## <a id="d31"></a>📜 D31: Tests written before the code

**Chosen:** new members and types are named inside test bodies only · **Where:** [`tests/model/engine/orchestrator/fix/judgement/test_judgement.py:135-148`](../../../tests/model/engine/orchestrator/fix/judgement/test_judgement.py#L135-L148), [`tests/engine/orchestrator/fix/judge/test_area.py:28`](../../../tests/engine/orchestrator/fix/judge/test_area.py#L28) · **Source:** K02, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ In bodies; `area` checked through its `areas` field, no `TicketArea` import | The file is collected and fails test by test (TKT-4) | The parametrize lists do not show every stop; the exact type is not asserted |
| Parametrize on the member, or `isinstance` | Tighter | Collection fails before the code exists |

**Trade-off:** looser shape for a clean hand-off.

**Revisit when:** the tests are next edited, now that the code exists.

## <a id="d32"></a>📜 D32: Expected sentences in tests

**Chosen:** literal sentences for the wait and planning tests; lines formatted from class constants for the importer check tests · **Where:** [`tests/module/ticket/plan/wait/test_wait.py:75`](../../../tests/module/ticket/plan/wait/test_wait.py#L75), [`tests/module/ticket/plan/planning/importer/test_importer.py:55`](../../../tests/module/ticket/plan/planning/importer/test_importer.py#L55), [`tests/module/ticket/plan/importer/test_importer.py:44`](../../../tests/module/ticket/plan/importer/test_importer.py#L44) · **Source:** K04, K05, K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Literals (K05, K06) | Pin what the person reads; collect before the modules exist | A wording change edits tests |
| ✅ Class constants, whole lists (K04) | Pin order and de-duplication | The wording is not re-asserted there |
| Substring checks of path and name | Robust | Weak |

**Trade-off:** two styles.

**Revisit when:** wording changes often.

## <a id="d33"></a>📜 D33: Pinning the task model

**Chosen:** compare the whole dump of a task without changes, and `CHANGE_PATTERN` by equality · **Where:** [`tests/model/engine/orchestrator/run/graph/task/test_task.py:211-224`](../../../tests/model/engine/orchestrator/run/graph/task/test_task.py#L211-L224) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Full dump, pattern equality | Catches added or renamed keys; follows the file's `ID_PATTERN` test | Must change with new fields or an equivalent pattern |
| Absent key only, a digest string, or accepted values only | Less brittle | Misses changes; a digest is hard to read |

**Trade-off:** brittleness for protection of old approvals.

**Revisit when:** `PlanTask` gains a field.

## <a id="d34"></a>📜 D34: Source trees of the scanner tests

**Chosen:** a dictionary of path to source written into `tmp_path` · **Where:** [`tests/extension/pack/python/importer/test_importer.py:19`](../../../tests/extension/pack/python/importer/test_importer.py#L19) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ In the test | Each case shows its tree beside its assertion | Longer tests |
| Committed fixture trees, or helpers and fixtures files | Shorter tests | The tree is away from the assertion |

**Trade-off:** length.

**Revisit when:** several test classes share trees.

## <a id="d35"></a>📜 D35: Assertions of the scanner tests

**Chosen:** compare whole lists of `NameImporters`; names only for path selection · **Where:** [`tests/extension/pack/python/importer/test_importer.py:46`](../../../tests/extension/pack/python/importer/test_importer.py#L46) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Whole lists | Asserts order, POSIX paths and no extra entry | Depends on model equality |
| Single fields or sets | Looser | Misses extra or unsorted entries |

**Trade-off:** stricter tests.

**Revisit when:** the model gains fields.

## <a id="d36"></a>📜 D36: Set-up of the judge areas test

**Chosen:** repeat the small set-up in its own class · **Where:** [`tests/engine/orchestrator/fix/judge/test_area.py:28`](../../../tests/engine/orchestrator/fix/judge/test_area.py#L28) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Repeat | [`tests/engine/orchestrator/fix/judge/test_judge.py`](../../../tests/engine/orchestrator/fix/judge/test_judge.py) stays untouched | Duplication |
| A shared helpers file | Written once | Not among the task's files |
| Subclass `TestClaimJudge` | Reuse | Runs every existing test twice |

**Trade-off:** duplication.

**Revisit when:** a third class needs it.

## <a id="d37"></a>📜 D37: Building tasks in the importer check tests

**Chosen:** a local `_task` helper · **Where:** [`tests/module/ticket/plan/importer/test_importer.py:32`](../../../tests/module/ticket/plan/importer/test_importer.py#L32) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Local helper | `changes` is validated; no other file touched | Repeated fields |
| Extend `a_task` in [`tests/module/ticket/plan/helpers.py`](../../../tests/module/ticket/plan/helpers.py) | Shared | Read-only for the task |
| `model_copy(update=...)` | Short | Skips validation |

**Trade-off:** repetition.

**Revisit when:** more tests need `changes`.

## <a id="d38"></a>📜 D38: Calling `check()` in tests

**Chosen:** a bare statement where it must not refuse · **Where:** [`tests/module/ticket/plan/importer/test_importer.py:81`](../../../tests/module/ticket/plan/importer/test_importer.py#L81) · **Source:** K04 (fix)

| Option | For | Against |
| --- | --- | --- |
| ✅ Bare call | mypy passes with no suppression; the tests still assert `problems()` or `warnings()` | No explicit assert on the call |
| `assert ... is None` with a `type: ignore` | Explicit | A suppression |
| Change the signature | No ignore | The plan pins it |

**Trade-off:** an implicit assertion.

**Revisit when:** not needed.

## <a id="d39"></a>📜 D39: Proving the refusal in the planning test

**Chosen:** assert `SETicketPlanInvalid` and its cause text · **Where:** [`tests/module/ticket/plan/planning/importer/test_importer.py:55`](../../../tests/module/ticket/plan/planning/importer/test_importer.py#L55) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Cause text | No collection error before the module exists | The subclass is left to the check's own tests |
| Assert the `__cause__` type | Stronger | Fails collection first |

**Trade-off:** weaker type check here.

**Revisit when:** the test is next edited.

## <a id="d40"></a>📜 D40: Cases beyond the briefs

**Chosen:** add a logging test (brief text is never logged), a re-shown plan warned again, a file changed on the development branch, and pair the open-ticket case with a done one · **Where:** [`tests/module/ticket/plan/wait/test_wait.py:108`](../../../tests/module/ticket/plan/wait/test_wait.py#L108), [`tests/module/ticket/plan/planning/wait/test_wait.py:59-67`](../../../tests/module/ticket/plan/planning/wait/test_wait.py#L59-L67), [`tests/module/ticket/run/claim/test_area.py:220`](../../../tests/module/ticket/run/claim/test_area.py#L220) · **Source:** K05, K06, K07

The samples of sentences that only state an order also match a wait pattern, so that each fails without the `ORDERED` filter ([`tests/module/ticket/plan/wait/test_wait.py:40`](../../../tests/module/ticket/plan/wait/test_wait.py#L40)).

| Option | For | Against |
| --- | --- | --- |
| ✅ Added and sharpened cases | Cover pinned rules; no vacuous pass | Contrived samples; one slower test; the log test looks for one marker word; the open case is not isolated |
| Only the listed cases, or plain samples | Smaller | Would pass without the feature or leave rules to review |

**Trade-off:** more tests to keep.

**Revisit when:** not needed.

## <a id="d41"></a>📜 D41: The roadmap of the claim areas test

**Chosen:** reuse `write_roadmap` and rewrite the `Where` cell · **Where:** [`tests/module/ticket/run/claim/test_area.py:58`](../../../tests/module/ticket/run/claim/test_area.py#L58) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ [`tests/module/ticket/group/run/helpers.py`](../../../tests/module/ticket/group/run/helpers.py) | The same set-up as the `StartArea` tests | Depends on the row text |
| `RoadmapProject` of [`tests/module/ticket/opening/roadmap/helpers.py`](../../../tests/module/ticket/opening/roadmap/helpers.py), or a new page | Independent | Another set-up |

**Trade-off:** coupling to a helper's text.

**Revisit when:** that helper's row changes.

## <a id="d42"></a>📜 D42: The areas rule in the orchestrator README

**Chosen:** a separate paragraph after the rule list · **Where:** [`src/hscaffold/engine/orchestrator/README.md:908`](../../../src/hscaffold/engine/orchestrator/README.md#L908) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Paragraph | The seven rules stay as in the code; says the areas touch only some branches | A less tidy list |
| An eighth rule, or extending rules 5 and 7 | One list | Suggests it applies everywhere |

**Trade-off:** layout.

**Revisit when:** the rules are renumbered in code.

## <a id="d43"></a>📜 D43: Linking the plan check from the orchestrator README

**Chosen:** link `PlanImporters.check` · **Where:** [`src/hscaffold/engine/orchestrator/README.md:918-920`](../../../src/hscaffold/engine/orchestrator/README.md#L918-L920) · **Source:** K18 (fix)

| Option | For | Against |
| --- | --- | --- |
| ✅ Link | No duplicate of the code | The reader opens the module for details |
| Repeat the spec sentence, or describe in full | Self-contained | Goes stale |

**Trade-off:** one more click.

**Revisit when:** readers need the rule there.

## <a id="d44"></a>📜 D44: The scanner in the Python pack README

**Chosen:** its own subsection and a tree line, with links to `PlannerFacts` and `PlanImporters` · **Where:** [`src/hscaffold/extension/pack/python/README.md:317-332`](../../../src/hscaffold/extension/pack/python/README.md#L317-L332) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Subsection with links | `PythonPack` does not expose the scanner; links are checked | The pack README depends on two engine modules |
| A row in the class table, or under the code scanner | Compact | Misleading |
| No links, or move it to the orchestrator README | No dependency | Unchecked or away from the code |

**Trade-off:** cross-layer links in documentation.

**Revisit when:** the pack exposes the scanner.

## <a id="d45"></a>📜 D45: The Importers line in the ticket README

**Chosen:** say each file is listed between backticks · **Where:** [`src/hscaffold/module/ticket/README.md:412-414`](../../../src/hscaffold/module/ticket/README.md#L412-L414) · **Source:** K17 (fix)

| Option | For | Against |
| --- | --- | --- |
| ✅ Describe the output | Matches [`src/hscaffold/module/ticket/plan/fact/fact.py:167`](../../../src/hscaffold/module/ticket/plan/fact/fact.py#L167); facts precede any plan | No owner shown |
| Write task owners in code | Keeps the old text | No plan exists yet |
| Remove the phrase | Shorter | The line stays undescribed |

**Trade-off:** none for the code.

**Revisit when:** not needed.

## <a id="d46"></a>📜 D46: The Structure tree of the ticket README

**Chosen:** add `importer/` and `wait/` · **Where:** [`src/hscaffold/module/ticket/README.md:1788-1789`](../../../src/hscaffold/module/ticket/README.md#L1788-L1789) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Add | The tree matches the code | Two more lines |
| Leave it | No change | Out of date |

**Trade-off:** none of substance.

**Revisit when:** not needed.

## <a id="d47"></a>📜 D47: Recording T9.75 in the parity page

**Chosen:** a section "Built beyond the checklist" · **Where:** [`docs/technical/parity.md:145`](../../../docs/technical/parity.md#L145) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ New section | The checklist stays honest and the behaviour is described | No test or state per item |
| A checklist row | Tracked | A row needs a test and a state reserved for bootstrap items |
| A built marker in the speed-ups list | Small | Mixes built and unbuilt |

**Trade-off:** untracked items.

**Revisit when:** more speed-ups are built.

## <a id="d48"></a>📜 D48: Documenting the companion interface

**Chosen:** a companion section with its own signature block · **Where:** [`docs/technical/interfaces/language-pack.md:146`](../../../docs/technical/interfaces/language-pack.md#L146) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Section | The `LanguagePack` blocks the interface test compares stay exact | Outside the ordered headings |
| A row of the operations table | One table | Breaks that comparison |
| A separate page | Clean | A page and a link to maintain |

**Trade-off:** a section apart.

**Revisit when:** more companion interfaces appear.

## 🧐 Assumptions behind the choices

None.
