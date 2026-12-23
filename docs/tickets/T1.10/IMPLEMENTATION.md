# 🎫 T1.10: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- An upgrade shows its changes before it writes, and `--dry-run` changes no byte (acceptance criterion 1 of [TICKET.md](TICKET.md), BR-F3-07).
- Without a terminal nothing is asked, and `--yes` is the only way to write (acceptance criterion 2, REQ-T09-02).
- Only the files of the manifest are removed, and a file edited by hand is never overwritten or removed silently (BR-F3-03, BR-F3-06).
- A second run changes nothing, and a file is written whole or not at all (NFR-REL-01, NFR-REL-03, REQ-T01-03).
- A command class holds no logic and calls a module, and a folder holds at most five Python files ([`AGENT.md`](../../../AGENT.md)).
- The adapters of T1.06 to T1.09 are not all registered yet, so the ticket cannot depend on them ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the three commands write | Preview, then confirm, then write | Write, then report | One more question per scope |
| [📜 D2](#d2) | Which scopes `--scope` upgrades | Every tool at the chosen scope | Only the tools configured at it | No `--scope all` |
| [📜 D3](#d3) | A file on disk that is not in the manifest | Listed as drifted and skipped | Overwrite it | A stale file is never replaced by itself |
| [📜 D4](#d4) | `uninstall --yes` and an edited file | Keep it, keep its manifest entry, exit 1 | Remove it | `--yes` cannot clear a scope that has edits |
| [📜 D5](#d5) | Where adapter templates are found | Beside the adapter module | Wait for a registry of templates | Convention only, no adapter proves it yet |
| [📜 D6](#d6) | Atomic writes | Reuse `Generation` unchanged | Write them again in the upgrade | Dropped entries leave the manifest first |
| [📜 D7](#d7) | Version-only changes | "Already up to date.", manifest kept | Rewrite the manifest for the new version | Manifest keeps the earlier engine version |
| [📜 D8](#d8) | Doctor scope of delivery | `--scope` and `--drift-only`, no `--json` | Also `--json` | No machine-readable report yet |
| [📜 D9](#d9) | No manifest on uninstall | Exit 0 with a sentence | Exit 2 | A repeat and a never-installed scope look alike |
| [📜 D10](#d10) | Where the tests live | `tests/lifecycle/` and `tests/models/lifecycle/` | `tests/commands/` | None |

## <a id="d1"></a>📜 D1: How the three commands write

**Chosen:** preview, confirm, write · **Where:** [`src/hscaffold/modules/lifecycle/upgrades/upgrade.py:246-291`](../../../src/hscaffold/modules/lifecycle/upgrades/upgrade.py#L246-L291) · **Source:** [PLAN.md](PLAN.md), BR-F3-07

| Option | For | Against |
| --- | --- | --- |
| ✅ Preview, then ask once (and once per drifted file), then write | BR-F3-07 requires it. `--dry-run` stops after the preview, and no terminal prints the preview, names `--yes` and writes nothing | One more prompt in interactive use |
| Write, then report | Fewer prompts | Breaks acceptance criteria 1 and 2 |

**Trade-off:** a person always sees the change before it happens.

**Revisit when:** the specifications drop BR-F3-07.

## <a id="d2"></a>📜 D2: Which scopes `--scope` upgrades

**Chosen:** with `--scope`, every configured tool at that scope · **Where:** [`src/hscaffold/modules/lifecycle/toolsets/toolset.py:69-102`](../../../src/hscaffold/modules/lifecycle/toolsets/toolset.py#L69-L102) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Every tool at the chosen scope | UC-F3-01 step 1 says `--scope` is given when the scope is not the one of `harness.yaml`. Without it, each tool keeps its configured scope, one preview and one manifest per scope | `--scope all`, Proposed in the use case, is not delivered |
| Only the tools configured at that scope | Simpler | Cannot move a tool to another scope |

**Trade-off:** `--scope all` is left out because it is Proposed.

**Revisit when:** the use case makes `--scope all` firm.

## <a id="d3"></a>📜 D3: A file on disk that is not in the manifest

**Chosen:** listed as drifted, "not a managed file, skipped" · **Where:** [`src/hscaffold/modules/lifecycle/upgrades/upgrade_diff.py:106-134`](../../../src/hscaffold/modules/lifecycle/upgrades/upgrade_diff.py#L106-L134) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Skip it, ask before replacing, back it up | UC-F3-01 forbids overwriting a file that is not in the manifest, and BR-F3-03 forbids a silent overwrite | The person must confirm each one |
| Overwrite it | No questions | Loses a person's file |

**Trade-off:** more prompts for safety.

**Revisit when:** a specification says a missing manifest entry may be adopted.

## <a id="d4"></a>📜 D4: `uninstall --yes` and a file edited by hand

**Chosen:** keep the file and its manifest entry, exit 1 · **Where:** [`src/hscaffold/modules/lifecycle/uninstalls/uninstall.py:197-217`](../../../src/hscaffold/modules/lifecycle/uninstalls/uninstall.py#L197-L217) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep it | Mirrors S-F3-01, where `--yes` answers every drifted-file question with no. BR-F3-06 removes only what the manifest owns, untouched | Scope is not cleared in one non-interactive run |
| Remove it, with a backup | Clears the scope | `--yes` would destroy edits unasked |

**Trade-off:** safety over completeness, signalled by exit 1 and a `Kept` line.

**Revisit when:** a flag to force removal of edited files is specified.

## <a id="d5"></a>📜 D5: Where adapter templates are found

**Chosen:** `<adapter module folder>/templates/<FileSpec.template>` · **Where:** [`src/hscaffold/modules/lifecycle/toolsets/toolset.py:104`](../../../src/hscaffold/modules/lifecycle/toolsets/toolset.py#L104) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Beside the adapter | Follows the layout page's Proposed "templates live beside the pack or adapter". Tests use stand-ins ([`tests/lifecycle/echo_adapter.py`](../../../tests/lifecycle/echo_adapter.py)) | Unproven by a real adapter, as T1.06 to T1.09 run in the same sprint |
| A central templates registry | One lookup | Nothing in the specifications describes it |

**Trade-off:** a Proposed convention is relied on.

**Revisit when:** an adapter lands that puts its templates elsewhere.

## <a id="d6"></a>📜 D6: Writing files whole or not at all

**Chosen:** reuse `Generation` of T1.02 unchanged · **Where:** [`src/hscaffold/modules/lifecycle/upgrades/upgrade.py:202-244`](../../../src/hscaffold/modules/lifecycle/upgrades/upgrade.py#L202-L244) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Hand the batch to `Generation` | NFR-REL-03 (Proposed) is left to the code that already owns writing and the manifest, so there is one writer | Obsolete entries leave the manifest before `Generation` merges in the batch |
| A second writer in the upgrade | Single transaction | Duplicates `Generation` |

**Trade-off:** a failure between the two steps leaves a manifest without the dropped entries, which is a safe direction.

**Revisit when:** `Generation` offers one call for both.

## <a id="d7"></a>📜 D7: A version change with no file change

**Chosen:** "Already up to date.", nothing written · **Where:** [`src/hscaffold/modules/lifecycle/upgrades/upgrade.py:266-268`](../../../src/hscaffold/modules/lifecycle/upgrades/upgrade.py#L266-L268) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Write nothing | REQ-T01-03: nothing done twice, no churn | The manifest keeps its earlier `engine-version` |
| Rewrite the manifest | Records the new version | A change with no content change |

**Trade-off:** a stale recorded version.

**Revisit when:** a rule needs the manifest version to follow the engine.

## <a id="d8"></a>📜 D8: What `doctor` delivers

**Chosen:** `--scope` and `--drift-only`, a missing `harness.yaml` is not an error · **Where:** [`src/hscaffold/modules/lifecycle/doctors/doctor.py:234-288`](../../../src/hscaffold/modules/lifecycle/doctors/doctor.py#L234-L288) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ No `--json` | `--json` is Proposed in UC-F3-05 A2. Orphan overrides and unreadable manifests are FAIL, warnings alone exit 0 | No machine-readable output |
| Add `--json` | Scriptable | Not firm in the specifications, so it would be invented |

**Trade-off:** human output only.

**Revisit when:** UC-F3-05 A2 becomes firm.

## <a id="d9"></a>📜 D9: Uninstall with no manifest

**Chosen:** exit 0 and "Nothing is installed in the <scope> scope." · **Where:** [`src/hscaffold/modules/lifecycle/uninstalls/uninstall.py:356`](../../../src/hscaffold/modules/lifecycle/uninstalls/uninstall.py#L356) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Exit 0 | REQ-T01-03: a repeat does nothing and succeeds. The engine cannot tell a repeat from a scope never installed | Never-installed is not flagged |
| Exit 2 (UC-F3-06 E2, Proposed) | Flags a mistake | Makes a repeat fail |

**Trade-off:** a typo in the scope reads as success.

**Revisit when:** the engine records that a scope was once installed.

## <a id="d10"></a>📜 D10: Where the tests live

**Chosen:** [`tests/lifecycle/`](../../../tests/lifecycle/echo_adapter.py) and [`tests/models/lifecycle/`](../../../tests/models/lifecycle/changes/test_change.py) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ A folder per module | TICKET.md names `tests/lifecycle/`, and `tests/commands/` already holds five Python files | None known |
| `tests/commands/` | Beside other commands | Over the five-file limit |

**Trade-off:** none.

**Revisit when:** the folder rule changes.

## 🔜 Open points

- The command classes end with `ctx.exit(int(code))` ([`src/hscaffold/commands/upgrade_command.py:81`](../../../src/hscaffold/commands/upgrade_command.py#L81)). The plan sketched `raise typer.Exit(...)`. No reason for the change is recorded.

## 🧐 Assumptions behind the choices

None.
