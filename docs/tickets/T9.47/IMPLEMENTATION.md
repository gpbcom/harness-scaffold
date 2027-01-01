# 🎫 T9.47: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Packs are data, and no code of a pack is imported or run ([TICKET.md](TICKET.md) criterion 6, [D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)).
- Nothing is written without the person's confirmation ([BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), criterion 5).
- A pack may not replace, disable or run before a guard ([BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)), nor name a provider, tool or model ([BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)).
- What a tool lacks is reported, never silently dropped ([REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
- The existing pack mechanism (tag, signature, store, lock) is the way in ([REQ-T01-07](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)).
- A command holds no logic and layers only call downwards ([`AGENT.md`](../../../AGENT.md), D54).
- Files held by T9.30 and T9.22 could not be changed when the plan was written ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where a pack is pinned | The lock only | Also `harness.yaml` under `packs` | Criterion 1 is partly met |
| [📜 D2](#d2) | What a pack may hold | An allow-list per kind, one YAML file or skill folders | Refuse only scripts and binaries | New file types need a code change |
| [📜 D3](#d3) | How adapters write packs | Engine renders on the adapters' public surface | A method on each adapter | Tool tables live in the engine |
| [📜 D4](#d4) | Tool with no known hook time-out key | Do not write the hook, report a lack | Write without a time-out, or guess a key | Hooks reach Claude Code only |
| [📜 D5](#d5) | Where layouts and surfaces are declared | Class constants | [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) catalogues | Data sits in Python for now |
| [📜 D6](#d6) | How findings are passed | Accepted one by one at a terminal | `--yes` or a warning with no terminal | No unattended install of a pack with findings |
| [📜 D7](#d7) | How the guards are protected | Reserve names, refuse `hscaffold` hooks, append after | Inspect what each command does | Only the first word of a command is checked |
| [📜 D8](#d8) | When packs reach the tool files | At `upgrade` | Render inside `pack add` | A second command to run |
| [📜 D9](#d9) | Shape of the command | One `pack` group taking the kind | One group per kind, like `rule pack` | A second way of naming pack commands |
| [📜 D10](#d10) | Reading an installed pack | Check again on every read | Trust the install-time checks and the hash | Work repeated |
| [📜 D11](#d11) | Console block in the manual | Only the refusal of `remove` | A block for every command | Other commands are shown in prose |
| [📜 D12](#d12) | Documenting `add` and `update` | Prose and bullets | Blocks of their error output | No sample output |
| [📜 D13](#d13) | Registry diagram order | As the code runs | `PackClash` before the preview | One more node |

## <a id="d1"></a>📜 D1: Where a pack is pinned

**Chosen:** the lock and the pack store only · **Where:** [`src/hscaffold/module/lifecycle/pack/install/install.py:234`](../../../src/hscaffold/module/lifecycle/pack/install/install.py#L234) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Lock only | Uses `PackSource.install` unchanged, and touches no file another ticket held | Criterion 1 also asks for the pin in `harness.yaml` under `packs`, which is not done |
| Lock and `harness.yaml` | Meets criterion 1 in full | Needed the `harness.yaml` pack model, whose folder T9.30 held |

**Trade-off:** criterion 1 is met in the lock only, as the first follow-up records.

**Revisit when:** T9.30 has merged: record the `harness.yaml` pin then.

## <a id="d2"></a>📜 D2: What a pack may hold

**Chosen:** an allow-list of files for each kind, with `hooks.yaml`, `servers.yaml` or `skills/<name>/` folders · **Where:** [`src/hscaffold/extension/registry/source/layout/layout.py:117`](../../../src/hscaffold/extension/registry/source/layout/layout.py#L117) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Allow-list and content checks | Criterion 6 refuses any file outside the layout. The specifications gave no format for hooks or servers, and the plan proposed one that the person approved | Any new file type needs a change here |
| Refuse only scripts and binaries | Fewer refusals for pack authors | Does not refuse a file outside the layout, which criterion 6 asks for |

**Trade-off:** pack authors get a strict layout in exchange for a pack that is data only.

**Revisit when:** the owner settles REQ-T01-12, whose names and layouts are still marked Proposed.

## <a id="d3"></a>📜 D3: How adapters write the packs

**Chosen:** renders in the engine that use `target_path`, `hook_mapping`, `TOOL_NAMES` and `key_managed_paths` · **Where:** [`src/hscaffold/engine/managed/render/render.py:181`](../../../src/hscaffold/engine/managed/render/render.py#L181) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Engine renders | Changes no adapter file, several of which T9.30 held, and gives every adapter the same behaviour | The per-tool tables of [`src/hscaffold/engine/managed/pack/hook/hook.py:46`](../../../src/hscaffold/engine/managed/pack/hook/hook.py#L46) and [`src/hscaffold/engine/managed/pack/server/server.py:36`](../../../src/hscaffold/engine/managed/pack/server/server.py#L36) sit outside the adapters |
| A method on each adapter | Each tool's knowledge stays with its adapter | Needed the held adapter files |

**Trade-off:** a new adapter must also be added to these tables.

**Revisit when:** another adapter is added, or the adapter files are free and the tables drift from them.

## <a id="d4"></a>📜 D4: A tool with no known hook time-out key

**Chosen:** write no pack hook there and report each one as a lack · **Where:** [`src/hscaffold/engine/managed/pack/hook/hook.py:71`](../../../src/hscaffold/engine/managed/pack/hook/hook.py#L71) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Lack | Guesses no key ([TKT-8](../../harness/rules/tkt-8.md)), and REQ-T05-07 asks for the lack to be reported | Only Claude Code has a key in the table, so no other tool receives pack hooks |
| Write the hook with no time-out | The hook reaches more tools | Criterion 3 gives every hook a time-out |
| Guess each tool's key | The same | A wrong key would be silently ignored or break the file |

**Trade-off:** coverage of hooks is given up until the other keys are documented.

**Revisit when:** a file of the repository states another tool's key, as the second follow-up says.

## <a id="d5"></a>📜 D5: Where layouts, hook surfaces and MCP forms are declared

**Chosen:** `ClassVar` constants · **Where:** [`src/hscaffold/extension/registry/source/layout/layout.py:32-36`](../../../src/hscaffold/extension/registry/source/layout/layout.py#L32-L36) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Constants | Needs no change to the configuration folder that T9.30 held | [`AGENT.md`](../../../AGENT.md) says data goes in YAML catalogues |
| Sections of [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) | Follows that rule | The folder was locked by another ticket |

**Trade-off:** the tables move to a catalogue later.

**Revisit when:** T9.30 has merged. [PLAN.md](PLAN.md) records the move as a follow-up.

## <a id="d6"></a>📜 D6: How findings are passed

**Chosen:** each finding is accepted at a terminal, and with none the pack is refused. `--yes` confirms only the write · **Where:** [`src/hscaffold/engine/managed/generation/scan/pack/pack.py:236-243`](../../../src/hscaffold/engine/managed/generation/scan/pack/pack.py#L236-L243) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse without an answer | The most conservative reading of criterion 5 and BR-F3-08 | A pack with a finding cannot be installed in CI |
| Warn and write when there is no terminal | What REQ-T08-06 criterion 3 says of a finding elsewhere | Writes without the confirmation criterion 5 asks for |
| Let `--yes` accept findings | Allows unattended installs | `--yes` would then hide network access or commands |

**Trade-off:** unattended installs of packs with findings are given up.

**Revisit when:** the owner settles how REQ-T08-06 and REQ-T01-12 agree with no terminal.

## <a id="d7"></a>📜 D7: How the harness's guards are protected

**Chosen:** reserve the harness's names and the `hscaffold` prefix, refuse a hook whose program is `hscaffold`, and append pack hooks after the harness's entries · **Where:** [`src/hscaffold/extension/registry/source/clash/clash.py:106-113`](../../../src/hscaffold/extension/registry/source/clash/clash.py#L106-L113) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Names, program and order | Simple, and no pack hook can be placed before a guard | Only the first word is checked, so a wrapper or an `.exe` suffix passes this check |
| Check every word of the command | Catches more forms | Not built; it is the third follow-up |

**Trade-off:** the narrow check is accepted with the scan and its question behind it.

**Revisit when:** the third follow-up is taken.

## <a id="d8"></a>📜 D8: When packs reach the tool files

**Chosen:** `pack add` only pins and stores, and `upgrade` renders · **Where:** [`src/hscaffold/module/lifecycle/pack/install/install.py:236`](../../../src/hscaffold/module/lifecycle/pack/install/install.py#L236) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Render at `upgrade` | As rule packs are handled, and one place writes managed files, with its preview and scan | The person runs a second command. Pack skills are not written by `init` |
| Render inside `pack add` | One step | A second writer of managed files |

**Trade-off:** `init` writes pack hooks and servers through the shared render but no pack skill, because the setup module was held by T9.22.

**Revisit when:** `init` should give a new project its pack skills.

## <a id="d9"></a>📜 D9: The shape of the command

**Chosen:** one group, `hscaffold pack add|update|remove <kind>` · **Where:** [`src/hscaffold/command/pack.py:72-75`](../../../src/hscaffold/command/pack.py#L72-L75) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ One group with a kind argument | One flow serves the three kinds | The kind type lists every pack kind, so the flow must refuse the others |
| One group per kind, like [`src/hscaffold/command/rule/pack.py`](../../../src/hscaffold/command/rule/pack.py) | Follows the existing `rule pack` command | Three near-identical command classes |

**Trade-off:** the refusal of other kinds is done in [`src/hscaffold/module/lifecycle/pack/install/install.py:83`](../../../src/hscaffold/module/lifecycle/pack/install/install.py#L83).

**Revisit when:** one kind needs options the others do not have.

## <a id="d10"></a>📜 D10: Reading an installed pack

**Chosen:** the layout, neutral and clash checks run again every time the content is read · **Where:** [`src/hscaffold/extension/registry/source/content/content.py:97-98`](../../../src/hscaffold/extension/registry/source/content/content.py#L97-L98) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Check on every read | A newer engine with more harness names or vendor words applies them to packs already installed | The preview's layout and neutral checks run twice during `add`, and an upgrade may refuse a pack that installed before |
| Trust the install and the hash | Less work | The rules of the running engine would not be applied |

**Trade-off:** the repeated work. The reason for this choice was not written down; the effects above are read from the code.

**Revisit when:** reading the packs shows up in the timing of `upgrade`.

## <a id="d11"></a>📜 D11: The console block of the manual

**Chosen:** one block, the real refusal of `pack remove skill x` with its warning line · **Where:** [`docs/manual/f03-harness-lifecycle.md:202-206`](../../../docs/manual/f03-harness-lifecycle.md#L202-L206) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Only what the manual's run test can reproduce | The page stays verifiable | `add` and `update` have no sample |
| A block for every pack command | A fuller page | Not every output can be reproduced |
| The help output of each command | Lists the options | The options are already given in bullets |

**Trade-off:** fewer examples for a page that stays checked.

**Revisit when:** the run test can serve a sample pack source.

## <a id="d12"></a>📜 D12: Documenting `pack add` and `pack update`

**Chosen:** prose and bullets · **Where:** [`docs/manual/f03-harness-lifecycle.md:210-222`](../../../docs/manual/f03-harness-lifecycle.md#L210-L222) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Prose and bullets | Holds no output that depends on the machine | No sample output |
| Block of the unreachable-source error of `add`, or the not-pinned error of `update` | Shows a real refusal | Their output has ERROR log lines that depend on the machine's Git, which the run test would reject |

**Trade-off:** no sample output for these two commands.

**Revisit when:** that output no longer depends on the machine.

## <a id="d13"></a>📜 D13: The order in the registry diagram

**Chosen:** `PackClash` drawn after the item readers, before `PackContent` · **Where:** [`src/hscaffold/extension/registry/README.md:290-298`](../../../src/hscaffold/extension/registry/README.md#L290-L298) · **Source:** K15, confirmed by the review

| Option | For | Against |
| --- | --- | --- |
| ✅ Order of the code | Matches [`src/hscaffold/extension/registry/source/content/content.py:99-111`](../../../src/hscaffold/extension/registry/source/content/content.py#L99-L111) | One more node |
| `PackClash` before `PackPreview`, said to be run by `PackSource` | A shorter diagram | The code does not do that |
| A separate node for the clash run inside `PackContentFile` | Shows who runs it | Not chosen by the worker, who gave no further reason |

**Trade-off:** one extra node.

**Revisit when:** the order of the checks changes.

## 🧐 Assumptions behind the choices

None. The reviewer's note records no accepted assumption. The plan's own assumptions, which the person approved with the plan, are listed in [PLAN.md](PLAN.md).
