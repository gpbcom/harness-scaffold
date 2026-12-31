# 🎫 T9.45: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Extensions hold only their changes, are merged three ways when the base changes, and lose no non-overlapping change of either side ([REQ-T06-26](../../specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md), [BR-F3-10](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md)).
- No pack removes a control of the person ([BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)).
- Nothing is written without approval ([BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
- A pack copied before the ticket runs unchanged ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- Layers, models, one class per file and five files per folder ([`AGENT.md`](../../../AGENT.md)).
- Files and READMEs held by other open tickets are left alone (TKT-16, [`docs/harness/rules/tkt-16.md`](../../harness/rules/tkt-16.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Format of an extension | One list of changes for all kinds | A format per kind | One model carries operations that some kinds refuse |
| [📜 D2](#d2) | Where the base version is kept | The team file, and the pin for fetched packs | The lock for every pack | Two places to read |
| [📜 D3](#d3) | Where the layering lives | A generic engine beside the override merge | Code in each module | Rule packs not wired yet |
| [📜 D4](#d4) | Changes the merge left out | Dropped whatever the answer | Offer only "take the base's" | "Keep" can drop a change |
| [📜 D5](#d5) | An add both sides now hold | Becomes a replace where allowed | Always take the base | The rule is written twice |
| [📜 D6](#d6) | Overlap with `--yes` | Write nothing and fail | Keep the team's text | No unattended update |
| [📜 D7](#d7) | Ancestor of the merge | The pinned pack in the store | The version `base` records | Wrong overlaps when they differ |
| [📜 D8](#d8) | Keeping the controls | Protect the control steps and validate the whole result | Validate only the result | Stricter than the result check alone |
| [📜 D9](#d9) | Rule pack wiring | Engine only | Wire the rule commands now | Criteria 4, 6 and 10 met partly |
| [📜 D10](#d10) | Several team agent packs | They must form one chain | Apply several chains | Independent extensions are refused |
| [📜 D11](#d11) | Writing pins and extensions | One write with put-back | Write extensions after the install | More failure handling |
| [📜 D12](#d12) | Range written by `new` | From the shipped version to the next major | An open range | A new major needs an edit |
| [📜 D13](#d13) | How `explain` says what is extended | A plain line before the diagram | A Mermaid comment | Output is no longer pure Mermaid |
| [📜 D14](#d14) | Raw input in model tests | `model_validate` | `type: ignore` | Field names not type checked |
| [📜 D15](#d15) | Base value in layering tests | Build `PackBase` first | A string with `type: ignore` | Text parsing not exercised there |
| [📜 D16](#d16) | Testing the abstract base | `isabstract` and the method set | Instantiate with `type: ignore` | Instantiation not run |
| [📜 D17](#d17) | Update regression test | Offer a base with a step removed | Test the merge only | Depends on the shipped pack |
| [📜 D18](#d18) | README bullet on team extension | Extension is the default | Keep "never a copy" | Intent is a default, not a rule |
| [📜 D19](#d19) | README bullet on visibility | Name `workflow explain` only | Name rule packs too | Says less |
| [📜 D20](#d20) | Manual transcript of `workflow new` | Left as it was | Show an extension | `--copy` shown in prose only |
| [📜 D21](#d21) | Manual note on `explain` | One sentence added | No change | None of note |

## <a id="d1"></a>📜 D1: The format of an extension

**Chosen:** one `PackExtension` with a list of changes, each an operation on a key, with the allowed operations set per kind · **Where:** [`src/hscaffold/model/engine/managed/layer/extension/extension.py:37-70`](../../../src/hscaffold/model/engine/managed/layer/extension/extension.py#L37-L70) · **Source:** plan (REQ-T06-26 gives no file format)

| Option | For | Against |
| --- | --- | --- |
| ✅ One change list | One application and one merge serve three kinds | The policy must refuse operations a kind does not use |
| A format per kind | Each could be narrower | Three models and three merges (the duplication [`AGENT.md`](../../../AGENT.md) "Similar logic is written once" forbids) |

**Trade-off:** the kind's limits are checked at application time, not by the model. It is the right price because team files are a public format and costly to change later.

**Revisit when:** a kind needs an operation that does not fit a keyed item.

## <a id="d2"></a>📜 D2: Where the base version of an extension is recorded

**Chosen:** a team file keeps it in its own `base` key, and a fetched extension's pin records `base: <name>@<version>` · **Where:** [`src/hscaffold/extension/registry/source/source.py:192-228`](../../../src/hscaffold/extension/registry/source/source.py#L192-L228) and [`src/hscaffold/model/engine/managed/layer/extension/extension.py:69`](../../../src/hscaffold/model/engine/managed/layer/extension/extension.py#L69) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Team file and pin | A team file is not in the lock, and it travels with its pull request (BR-F9-05) | Two places to read |
| The lock for every pack | One place | The lock lists fetched packs only, and the team's packs would need entries |

**Trade-off:** two records of the same idea.

**Revisit when:** team packs are listed in the lock.

## <a id="d3"></a>📜 D3: Where the layering lives

**Chosen:** a generic `PackLayering` in the engine, with one subclass per kind · **Where:** [`src/hscaffold/engine/managed/layer/base.py:22`](../../../src/hscaffold/engine/managed/layer/base.py#L22) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `engine/managed/layer/` | Beside the override merge (REQ-T07-07), in a README no other ticket held | Commands must be wired separately |
| In each module that uses a kind | Closer to the commands | The orchestrator and rule READMEs were held by T9.29, T9.30 and T9.23, so the ticket would have waited |

**Trade-off:** the wiring of rule packs is deferred, see [D9](#d9).

**Revisit when:** a kind needs a flow the generic base cannot express.

## <a id="d4"></a>📜 D4: A change the merge left out

**Chosen:** `settle` drops every change, or appended field, that the merged items left out, whatever the person answers · **Where:** [`src/hscaffold/engine/managed/layer/merge/merge.py:162-182`](../../../src/hscaffold/engine/managed/layer/merge/merge.py#L162-L182) and [`src/hscaffold/engine/managed/layer/merge/merge.py:275-278`](../../../src/hscaffold/engine/managed/layer/merge/merge.py#L275-L278) · **Source:** FIX-K21+K06+K14, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Drop it, worked out from the merged items | No model or flow change, and the written file resolves to the merge shown | Keeping the extension on a removed item drops the team's change |
| Record dropped changes on `PackMerge` | Explicit | That model was outside the fix task's files |
| Offer only "take the base's" | The question matches the effect | Needs [`update.py`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py), outside the fix |
| Resolve the settled file on the new base and refuse before writing | No change silently dropped | Needs `WorkflowUpdate`, and the update would fail |

**Trade-off:** a question that can have no effect, listed as a follow-up in [EXPLAIN.md](EXPLAIN.md).

**Revisit when:** the prompt is reworked to show these overlaps as information.

## <a id="d5"></a>📜 D5: An item both sides added

**Chosen:** merged as a `replace` where the policy allows it and the key is not protected, and written as one by `settle` · **Where:** [`src/hscaffold/engine/managed/layer/merge/merge.py:142-145`](../../../src/hscaffold/engine/managed/layer/merge/merge.py#L142-L145) and [`src/hscaffold/engine/managed/layer/merge/merge.py:184-201`](../../../src/hscaffold/engine/managed/layer/merge/merge.py#L184-L201) · **Source:** FIX-K21+K06+K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Turn it into a replace | The extension's content survives for workflow and rule packs, and the control check applies | Agent packs keep the base's item |
| Always take the base | Simplest | Loses the team's content |
| For agent packs, change the allowed settings | Keeps agent content too | A second rule for one kind |
| Let `LayerApplication` accept an add of a held key | No rewriting | Weakens the refusal for every apply |

**Trade-off:** the rule is written in two places.

**Revisit when:** `_applicable` and `_replacing` are shared, as the follow-up says.

## <a id="d6"></a>📜 D6: An overlap with `--yes` or no terminal

**Chosen:** write nothing, exit 1, keep the old base pinned · **Where:** [`src/hscaffold/module/lifecycle/workflow/update/update.py:384-386`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L384-L386) and [`src/hscaffold/module/lifecycle/workflow/update/update.py:455-458`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L455-L458) · **Source:** plan and [TICKET.md](TICKET.md) assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Wait for the person | REQ-T06-26 criterion 5 keeps the old base until the person confirms (TKT-8, most conservative) | An unattended update cannot pass an overlap |
| Keep the team's text | BR-F3-10 allows it for managed files with `--yes` | The specifications do not settle it for packs |

**Trade-off:** automation stops at the first overlap.

**Revisit when:** the owner settles `--yes` for packs.

## <a id="d7"></a>📜 D7: The base the merge compares with

**Chosen:** the pinned pack held in the store · **Where:** [`src/hscaffold/module/lifecycle/workflow/extension/extension.py:507-509`](../../../src/hscaffold/module/lifecycle/workflow/extension/extension.py#L507-L509) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The stored pin | Already on disk, no extra fetch | Differs from the extension's `base` key if the two drift |
| The version `base` records | Compares with what the team really merged against | Needs a fetch, and it may not be available |

**Trade-off:** possible missed or invented overlaps when the two versions differ.

**Revisit when:** the follow-up on `base` is done. An extension of a shipped pack has no update step: it is applied on the shipped pack in force, and its range is checked against that version.

## <a id="d8"></a>📜 D8: How the person's controls are kept

**Chosen:** the stop, gate and commit steps of the base cannot be removed or replaced, and the whole result is also validated as a `WorkflowPack` · **Where:** [`src/hscaffold/engine/managed/layer/workflow/workflow.py:93-105`](../../../src/hscaffold/engine/managed/layer/workflow/workflow.py#L93-L105) and [`src/hscaffold/engine/managed/layer/workflow/workflow.py:127-140`](../../../src/hscaffold/engine/managed/layer/workflow/workflow.py#L127-L140) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Both checks | Added or moved steps cannot lose a control, and a direct removal is named clearly | Replacing a control step with an equal or stronger one is refused |
| Validate only the result | Allows any harmless replacement | Relies on the pack check to see every weakening |

**Trade-off:** a control step can only be left as the base has it.

**Revisit when:** a team needs to strengthen a control step by replacing it.

## <a id="d9"></a>📜 D9: Rule pack extensions

**Chosen:** build and test `RulePackLayering` in the engine, without reading `.hscaffold/rule-packs/` or wiring the rule commands · **Where:** [`src/hscaffold/engine/managed/layer/rule/rule.py:24`](../../../src/hscaffold/engine/managed/layer/rule/rule.py#L24) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Engine only | The ticket did not wait for T9.23 and T9.30 | Criteria 4, 6 and 10 are met for rule packs at the engine level only |
| Wire [`install.py`](../../../src/hscaffold/module/rule/pack/install/install.py) now | Meets the criteria fully | Its READMEs were held by T9.23 and T9.30 |

**Trade-off:** the team cannot use a rule pack extension yet.

**Revisit when:** T9.23 and T9.30 have merged.

## <a id="d10"></a>📜 D10: Several team agent packs

**Chosen:** they must form one chain above the shipped and pinned packs · **Where:** [`src/hscaffold/engine/managed/agent/agent.py:141-150`](../../../src/hscaffold/engine/managed/agent/agent.py#L141-L150) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ One chain | The result does not depend on a file order | Two independent extensions are refused |
| Apply several chains one after another | More freedom | The specifications give no order between them |

**Trade-off:** a team must make one pack the base of the next. An agent pack has no version, so a range over `default` is checked against the engine's version ([`src/hscaffold/engine/managed/agent/agent.py:152-175`](../../../src/hscaffold/engine/managed/agent/agent.py#L152-L175)).

**Revisit when:** the owner states an order for independent extensions.

## <a id="d11"></a>📜 D11: Writing pins and extensions together

**Chosen:** install the pins, write the extensions, and put both back if either fails · **Where:** [`src/hscaffold/module/lifecycle/workflow/update/update.py:317-354`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L317-L354) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ One write with put-back | A pin never moves without its extension's base | More failure paths, such as a file that cannot be put back |
| Write extensions after the install, apart | Simpler | A failure leaves a new pin with an old extension |

**Trade-off:** extra code for restoring the files.

**Revisit when:** the lock and the team files get a shared transaction.

## <a id="d12"></a>📜 D12: The range a new extension declares

**Chosen:** from the shipped pack's version up to the next major, and the shipped version as the extension's own · **Where:** [`src/hscaffold/module/lifecycle/workflow/extension/extension.py:377-387`](../../../src/hscaffold/module/lifecycle/workflow/extension/extension.py#L377-L387) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Up to the next major | Follows the shape of the specification's example `default@>=1,<2` | A new major needs the person to change `extends` |
| An open range | Never needs editing | A breaking base would be applied without a word |

**Trade-off:** one edit per major version.

**Revisit when:** the owner states how ranges are chosen.

## <a id="d13"></a>📜 D13: How `explain` says what a pack extends

**Chosen:** a plain line, `Extends ...`, before the diagram, and `set by <pack>` in the step labels · **Where:** [`src/hscaffold/module/lifecycle/workflow/custom/custom.py:339-345`](../../../src/hscaffold/module/lifecycle/workflow/custom/custom.py#L339-L345) · **Source:** read from the diff, raised by the review

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain line | Readable in a terminal | The output is no longer pure Mermaid |
| A Mermaid comment | Keeps the text valid Mermaid | Less visible when rendered |

**Trade-off:** a person piping the output into a renderer must drop the first line.

**Revisit when:** the follow-up is taken.

## <a id="d14"></a>📜 D14: Raw input in the model tests

**Chosen:** build with `model_validate` where a test passes an operation as text or `extends` as a mapping · **Where:** [`tests/model/engine/managed/layer/change/test_change.py:33`](../../../tests/model/engine/managed/layer/change/test_change.py#L33), [`tests/model/engine/managed/layer/change/test_change.py:102`](../../../tests/model/engine/managed/layer/change/test_change.py#L102) and [`tests/model/engine/managed/layer/extension/test_extension.py:56`](../../../tests/model/engine/managed/layer/extension/test_extension.py#L56) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_validate` | The raw forms are still tested and mypy passes without suppression | Field names are not checked statically |
| `type: ignore[arg-type]` | Keeps the constructor | Suppressions |
| Typed values (`LayerOperation`, `PackBase`) | Type checked | Stops testing that raw values are accepted |
| The pydantic mypy plugin in [`pyproject.toml`](../../../pyproject.toml) | Fixes the cause | Outside the task's files |

**Trade-off:** weaker static checking in a few tests.

**Revisit when:** the mypy plugin is enabled.

## <a id="d15"></a>📜 D15: The base value in the layering tests

**Chosen:** build `PackBase` with `model_validate` before passing it to `PackExtension` · **Where:** [`tests/engine/managed/layer/test_base.py:21`](../../../tests/engine/managed/layer/test_base.py#L21) and [`tests/engine/managed/layer/workflow/test_workflow.py:28`](../../../tests/engine/managed/layer/workflow/test_workflow.py#L28) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Build the base first | Type checked, like the sibling tests | These two files do not test that `extends` parses a text |
| A string with `type: ignore[arg-type]` | Shorter | A suppression |
| Build the whole extension from a mapping | Exercises parsing | Loses the typed constructor |

**Trade-off:** one more import and line per helper.

**Revisit when:** the model tests no longer cover the text form.

## <a id="d16"></a>📜 D16: Testing that the base is abstract

**Chosen:** `inspect.isabstract` and the exact set of abstract methods · **Where:** [`tests/engine/managed/layer/test_base.py:31-32`](../../../tests/engine/managed/layer/test_base.py#L31-L32) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Inspect | Says which methods are abstract, no suppression | Does not run the instantiation, which Python's ABC refuses |
| `PackLayering()` under `pytest.raises(TypeError)` with a `type: ignore[abstract]` | Runs it | A suppression |

**Trade-off:** none that matters in practice.

**Revisit when:** a suppression is acceptable in this test.

## <a id="d17"></a>📜 D17: The update-flow regression test

**Chosen:** offer a newer base with the explain step removed, through `offer_without` · **Where:** [`tests/module/lifecycle/workflow/update/update/extension/helpers.py:55`](../../../tests/module/lifecycle/workflow/update/update/extension/helpers.py#L55) and [`tests/module/lifecycle/workflow/update/update/extension/test_overlap.py:83`](../../../tests/module/lifecycle/workflow/update/update/extension/test_overlap.py#L83) · **Source:** FIX-K21+K06+K14

| Option | For | Against |
| --- | --- | --- |
| ✅ End to end | Checks the written file with resolve | Depends on the shipped default pack having a removable explain step |
| Merge level only | Independent of the shipped pack | Does not check the written file through the flow |

**Trade-off:** a change to the shipped pack may break the test.

**Revisit when:** the default pack loses its explain step.

## <a id="d18"></a>📜 D18: The README bullet on team extension

**Chosen:** say that extension is the default of `workflow new`, `--copy` stays possible and a file without `extends` runs unchanged · **Where:** [`src/hscaffold/engine/managed/README.md:254-256`](../../../src/hscaffold/engine/managed/README.md#L254-L256) · **Source:** K31

| Option | For | Against |
| --- | --- | --- |
| ✅ State what the code does | Readers are not misled | D61's intent reads as a default, not a rule |
| Keep "never a copy" with a qualifier | Keeps the wording of intent | Easy to misread |
| Remove the bullet | No risk of being wrong | Loses the information |

**Trade-off:** the intent is weaker on the page.

**Revisit when:** `--copy` is removed.

## <a id="d19"></a>📜 D19: The README bullet on visibility

**Chosen:** name only `workflow explain` as showing the origin of each step · **Where:** [`src/hscaffold/engine/managed/README.md:252-253`](../../../src/hscaffold/engine/managed/README.md#L252-L253) · **Source:** K31

| Option | For | Against |
| --- | --- | --- |
| ✅ `workflow explain` only | Accurate: nothing reads, resolves or shows rule pack extensions yet | Says less |
| Name rule packs too | Fuller | False today, see [D9](#d9) |
| Drop the bullet | Nothing to keep up to date | Loses the point |

**Trade-off:** the bullet must grow when rule packs are wired.

**Revisit when:** the rule pack wiring lands.

## <a id="d20"></a>📜 D20: The manual transcript of `workflow new`

**Chosen:** keep the transcript and change the prose and options list around it · **Where:** [`docs/manual/f03-harness-lifecycle.md:137-139`](../../../docs/manual/f03-harness-lifecycle.md#L137-L139) · **Source:** K37

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep it | It already matched real output, and `--copy` is named in the list and prose, as `test_coverage` requires | No example of `--copy` |
| Rewrite it to show an extension of the pack | More explicit | Would invent output |
| Add a second block for `--copy` | Shows the option | More output to keep true |

**Trade-off:** `--copy` has no transcript.

**Revisit when:** a real transcript of `--copy` is captured.

## <a id="d21"></a>📜 D21: The manual note on `explain`

**Chosen:** add one sentence saying the first line names the pack that the one explained extends · **Where:** [`docs/manual/f03-harness-lifecycle.md:176-177`](../../../docs/manual/f03-harness-lifecycle.md#L176-L177) · **Source:** K37

| Option | For | Against |
| --- | --- | --- |
| ✅ A short note | Keeps the page's shape and says what "Extends nothing." means | One more line |
| Leave the note unchanged | No work | The new first line is unexplained |
| A new paragraph on the base | More detail | Changes the page's shape |

**Trade-off:** brevity over detail.

**Revisit when:** D13 changes the line.

## 🧐 Assumptions behind the choices

- When a team's change targets a step or item the newer base removed, the change is dropped from the settled extension whatever the person answers (the conservative choice of TKT-8, accepted by the reviewer): supports [D4](#d4).
