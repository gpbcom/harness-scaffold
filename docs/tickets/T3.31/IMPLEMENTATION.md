# 🎫 T3.31: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A tool with no adapter gets `AGENTS.md` and the skills, listed in the manifest ([REQ-T05-11](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), criterion 1 of [TICKET.md](TICKET.md)).
- What every session loads stays under its byte budget ([BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)).
- Each capability the layer cannot give is a lack with its replacement, reported by `doctor` ([REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
- Each skill calls `hscaffold`, never a copied script ([REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)).
- The files of the four full adapters and the existing tests stay as they are ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- The guard test [`test_name_list.py`](../../../tests/extension/registry/test_name_list.py) forbids the registry code from holding the name of a pack or an adapter, and [`AGENT.md`](../../../AGENT.md) allows one class per file and Markdown only in `conf/templates/`.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Folder of the layer | `adapter/ai/common/` | `adapter/ai/agent/md/` | The roadmap row had to be corrected |
| [📜 D2](#d2) | How the layer is reached | Named in the lookup, not registered | Registered as an entry point | The lookup names one adapter |
| [📜 D3](#d3) | Overlap with full adapters | The layer leaves their paths | The layer writes everything | The lookup computes the paths |
| [📜 D4](#d4) | Size of `AGENTS.md` | 12,000 bytes, rules left out | Refuse the file | A fixed number until T3.04 |
| [📜 D5](#d5) | Doctor line of the layer | Present, no program probe | Probe a program | The doctor names one adapter |
| [📜 D6](#d6) | A run | Both run entry points raise | Return an empty result | Two methods that only refuse |
| [📜 D7](#d7) | Moved README links | Resolve each link by script | Replace the old path as text | A one-off script |
| [📜 D8](#d8) | Where the exception is documented | Lookup intro, table row and a step | Table row only | Steps renumbered |
| [📜 D9](#d9) | Where the size limit is documented | Prose of the rule layouts | A column of the table | Prose beside a table |
| [📜 D10](#d10) | The layer in the tables of the `ai/` README | A row in each table | Prose only | A row with no executable |
| [📜 D11](#d11) | Flagged sentence of the `ai/` README | Rewritten to the real behaviour | Make the code refuse | Longer sentence |

## <a id="d1"></a>📜 D1: Folder of the layer

**Chosen:** `adapter/ai/common/` · **Where:** [`md.py`](../../../src/hscaffold/extension/adapter/ai/common/md.py) · **Source:** plan change K13, approved by the person on 2026-12-18; the reason is in [`PROGRESS.md`](PROGRESS.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ `adapter/ai/common/` | The ticket graph names it. `common` is one singular word and clashes with no pack kind. The guard test stays untouched | The roadmap row and [TICKET.md](TICKET.md) had to be corrected, and 12 finished tasks were moved by K13 |
| `adapter/ai/agent/md/` (the roadmap row) | The first plan followed it | `agent` became an adapter name, and `PackKind.AGENT` of the registry, a specified pack kind, broke the guard test [`test_name_list.py`](../../../tests/extension/registry/test_name_list.py) |

**Trade-off:** one more wave of work (K13, K14) to keep the guard test and the registry as they are.

**Revisit when:** a pack kind or adapter is named `common`.

## <a id="d2"></a>📜 D2: How the layer is reached

**Chosen:** the lookup returns it for the id `agents-md` · **Where:** [`lookup.py:69-72`](../../../src/hscaffold/extension/adapter/lookup/lookup.py#L69-L72) · **Source:** PLAN.md assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ Named in the lookup | The wizard of `init` is unchanged and so are the tests that count the registered tools | The lookup, which "names no adapter", now names one. It is stated in its `Notes:` at [`lookup.py:34-36`](../../../src/hscaffold/extension/adapter/lookup/lookup.py#L34-L36) |
| Register under `hscaffold.ai_tools` | One path for every adapter | It adds a choice to the wizard, shifts the numbering of its answers and breaks the existing tests (the PLAN's reason) |

**Trade-off:** one named exception in the lookup. **Revisit when:** the wizard is meant to offer the layer.

## <a id="d3"></a>📜 D3: Overlap with the full adapters

**Chosen:** the lookup gives the layer the paths the full adapters write, and the layer skips them · **Where:** [`lookup.py:82-108`](../../../src/hscaffold/extension/adapter/lookup/lookup.py#L82-L108), [`md.py:236`](../../../src/hscaffold/extension/adapter/ai/common/md.py#L236) · **Source:** K09, D47 and criterion 5

| Option | For | Against |
| --- | --- | --- |
| ✅ The layer leaves shared paths | Codex, Cursor and Antigravity write the same `AGENTS.md`, and their files stay unchanged (D47) | A full adapter counts only when its entry has the scope: forced `--scope project` on a home-only tool is not handled (a PLAN assumption) |
| The layer writes every file | No lookup logic | It would overwrite the full adapters' files, against criterion 5 |

**Trade-off:** the lookup does some computing. **Revisit when:** two adapters must be able to write one path by design.

## <a id="d4"></a>📜 D4: Size of `AGENTS.md`

**Chosen:** 12,000 bytes, with rules left out and named · **Where:** [`layout.py:21`](../../../src/hscaffold/extension/adapter/ai/common/rule/layout.py#L21), [`render.py:185-196`](../../../src/hscaffold/module/rule/render/render.py#L185-L196) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ 12,000 bytes, existing renderer | It is the source project's limit for the index in BR-F7-02, the smaller of two. The renderer already cuts and names | A number written in code |
| Refuse the file | Nothing silently missing | The reviewer's note shows the renderer cuts and never refuses, so it would need new code |

**Trade-off:** the limit is fixed here, as T3.04 has not set the limits of a new project. **Revisit when:** T3.04 makes them configurable.

## <a id="d5"></a>📜 D5: Doctor line of the layer

**Chosen:** present with a file count, no program probe · **Where:** [`doctor.py:383-391`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L383-L391) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Branch on the layer | The layer has no program, so a probe of `agents-md` would always say "not installed" | The doctor names one concrete adapter, noted as a follow-up |
| Probe a program | No special case | A false warning on every run |

**Trade-off:** a branch on a concrete class. **Revisit when:** a flag on `AiToolAdapter` replaces both `isinstance` tests (follow-up).

## <a id="d6"></a>📜 D6: A run

**Chosen:** [`_headless_command`](../../../src/hscaffold/extension/adapter/ai/common/md.py#L211) and [`_parse`](../../../src/hscaffold/extension/adapter/ai/common/output/output.py#L36) always raise · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Raise, after logging at `ERROR` | A ticket run on this layer fails loudly, as REQ-T05-07 asks for lacks never to be silent | Two methods that only refuse |
| Return an empty command or output | No exception | A run would seem to work |

**Trade-off:** none worth noting. **Revisit when:** a headless tool uses the layer.

## <a id="d7"></a>📜 D7: Moved README links

**Chosen:** resolve each relative link against the old folder, then express it from the new one · **Where:** [`common/README.md`](../../../src/hscaffold/extension/adapter/ai/common/README.md) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Script | Exact for every link | A one-off script, and links to a folder lose their trailing slash. It missed one HTML `href`, now a follow-up |
| Replace the old path as text | Simple | The depth of `../` stays wrong |
| Edit by hand | No script | Slow and error prone |

**Trade-off:** one missed link. **Revisit when:** `readmes.py check` can verify links.

## <a id="d8"></a>📜 D8: Where the exception is documented

**Chosen:** the lookup intro, the `ai_tools` row and the steps of [`adapter/README.md`](../../../src/hscaffold/extension/adapter/README.md), with a new step for leaving paths · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Three places | The reader meets it at each level | Steps are renumbered |
| Table row only | Small change | The flow hides the behaviour |
| Rewrite the lookup section | Fully consistent | Large diff |

**Trade-off:** repetition. **Revisit when:** the lookup stops naming the layer.

## <a id="d9"></a>📜 D9: Where the size limit is documented

**Chosen:** prose in the rule layouts section of [`ai/README.md`](../../../src/hscaffold/extension/adapter/ai/README.md) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Prose | The table keeps its shape and one layout has this limit | A reader of the table alone misses it |
| A byte column | Visible | Empty for the other layouts |

**Trade-off:** prose. **Revisit when:** a second layout sets a limit.

## <a id="d10"></a>📜 D10: The layer in the tables of the `ai/` README

**Chosen:** a row of the tool table, with Refused as its reader, and a row of the readers table · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Rows | The tables stay the list of what exists | One row has no executable, so its notes must be read |
| Prose only | Tables untouched | The layer looks absent from them |

**Trade-off:** six rows with one exception. **Revisit when:** the follow-up on the reader's format column is done.

## <a id="d11"></a>📜 D11: Flagged sentence of the `ai/` README

**Chosen:** the sentence at [`README.md:260-261`](../../../src/hscaffold/extension/adapter/ai/README.md#L260-L261) now says that a rule that does not fit is left out · **Source:** K14, review round 2

| Option | For | Against |
| --- | --- | --- |
| ✅ Describe the real behaviour | It matches [`render.py:185-196`](../../../src/hscaffold/module/rule/render/render.py#L185-L196) | The line runs past 120 characters (a follow-up) |
| Keep "refused" and change the code | None given | It would change the renderer |
| Point to `common/README.md` | Short | The page would not say it |

**Trade-off:** a longer line. **Revisit when:** the follow-up re-wraps it.

## 🧐 Assumptions behind the choices

None accepted by the reviewer. The PLAN's own assumptions, the Proposed id `agents-md` and the limit of 12,000 bytes, support [D2](#d2) and [D4](#d4).
