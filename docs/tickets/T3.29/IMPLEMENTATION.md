# 🎫 T3.29: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- An overlap is never resolved silently, and `--yes` keeps the team's text, names the file and exits `1` ([TICKET.md](TICKET.md), acceptance criteria 2 and 4).
- The override file is never written, and a file with no three-way override upgrades as before ([TICKET.md](TICKET.md), criteria 5 and 7).
- Nothing is written without the person's approval, and a declined merge lists the engine's unmerged changes (criterion 6).
- Layers and file shape of [`AGENT.md`](../../../AGENT.md): one class per file, `match`/`case` on enums, `model` imports only `model` and `exception`.
- The existing `ScopeRender.render` output stays byte for byte the same.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | When an already-chosen merge is asked again | Taken only with no overlap and resolution equal to disk | The brief's literal rule | An overlap is re-asked on each run |
| [📜 D2](#d2) | How the upgrade code is split | Private helpers in `Upgrade` | Inline, or a new question class | `_apply` takes two more parameters |
| [📜 D3](#d3) | How the raw render is exposed | `_raw` shared by `render` and `render_raw` | Duplicate the loop | The scope is rendered twice per upgrade |
| [📜 D4](#d4) | Where a `.json` override is validated | In `UpgradeMerge` | Rely on `OverrideFolder.read`, or `ThreeWayMerge` | A small duplicated check |
| [📜 D5](#d5) | How the mode is tested | `match`/`case` on `override.mode` | `if` | A little more verbose |
| [📜 D6](#d6) | Test expectations of the team overlap case | Reuse `TEAM_BODY`, drop one case | New constant | Fewer parametrised cases |
| [📜 D7](#d7) | How the READMEs present the merge | Extended in place, one flow, honest status | Separate sections, future-tense notes | Longer step lists, notes to remove later |

## <a id="d1"></a>📜 D1: When an already-chosen merge is asked again

**Chosen:** a merge counts as taken only when it has no overlap and its resolution equals the text on disk · **Where:** [`upgrade.py:183`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L183) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ No overlap and resolution equals disk | The tests passed | A merge with an overlap is asked again on each run |
| Brief's literal rule (overlap-only merges also taken) | Follows the brief | It hid every overlap-only merge, because the disk holds the override, and the tests failed |

**Trade-off:** the person is re-asked at an overlap. This is recorded as the first follow-up in [EXPLAIN.md](EXPLAIN.md).

**Revisit when:** the answer at an overlap is recorded (base moved forward or choice stored).

## <a id="d2"></a>📜 D2: How the upgrade code is split

**Chosen:** private helpers `_on_disk`, `_offered`, `_choices`, `_resolved`, `_team_side`, with `merged` and `raw` passed to [`_apply`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L292) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Helpers in `Upgrade` | [`_upgrade_scope`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L344) stays short, one file touched | `_apply` takes two more parameters |
| Inline in `_upgrade_scope` | No new parameters | A long method |
| A new class for the questions | Separate concern | More files and more surface for the same flow |

**Trade-off:** a wider `_apply` signature for a short main method.

**Revisit when:** the generation also merges three ways and the questions are shared.

## <a id="d3"></a>📜 D3: How the raw render is exposed

**Chosen:** a private [`_raw`](../../../src/hscaffold/module/lifecycle/upgrade/scope_render.py#L100) returning texts and origins, used by [`render_raw`](../../../src/hscaffold/module/lifecycle/upgrade/scope_render.py#L137) and `render` · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Shared `_raw` | `render` needs the origins too, and stays byte for byte the same | `_upgrade_scope` still calls both, so templates render twice |
| Duplicate the loop in `render_raw` | Independent | Two copies of the loop |
| `render` calls `render_raw` | Simple | `render` loses the origins it needs |

**Trade-off:** the double render is a known cost, listed as a follow-up.

**Revisit when:** the follow-up on a single `_raw` pass is done.

## <a id="d4"></a>📜 D4: Where a `.json` override is validated

**Chosen:** [`UpgradeMerge._parsable`](../../../src/hscaffold/module/lifecycle/upgrade/merge/merge.py#L73) runs `json.loads` itself · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ In `UpgradeMerge` | No change to files outside the brief | A small duplicated check |
| Rely on `OverrideFolder.read` to raise `SEOverrideInvalid` | No duplication | Not relied on by the worker; the reason is not recorded |
| In `ThreeWayMerge` | Close to the merge | Not given a reason by the worker |

**Trade-off:** a few duplicated lines for a bounded change set.

**Revisit when:** the override folder validates the content of a three-way override itself.

## <a id="d5"></a>📜 D5: How the mode is tested

**Chosen:** `match`/`case` in [`_three_way`](../../../src/hscaffold/module/lifecycle/upgrade/merge/merge.py#L92) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `match`/`case` | Follows the AGENT.md rule on enums | Slightly more verbose |
| `if override.mode == OverrideMode.THREE_WAY` | Shorter | Against that rule |

**Trade-off:** verbosity for consistency.

**Revisit when:** the rule changes.

## <a id="d6"></a>📜 D6: Test expectations of the team overlap case

**Chosen:** the team case expects `TEAM_BODY` ([`test_merge.py:89`](../../../tests/lifecycle/upgrade/upgrade/test_merge.py#L89)) and the byte-identical `('y\ny\n', False, True)` case is removed ([`test_merge.py:154-164`](../../../tests/lifecycle/upgrade/upgrade/test_merge.py#L154-L164)) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse `TEAM_BODY`, remove the case | `TEAM_BODY` holds the right text; the accept, decline, `--yes` and non-interactive paths stay covered | Fewer parametrised cases |
| New `TEAM_OVERLAP_BODY` constant | Explicit | A constant with text that already exists |
| Keep `TEAM_KEPT_BODY` and change the template | Keeps the case | `TEAM_KEPT_BODY` stays for the `--yes` test, where the engine does change the tail line |

**Trade-off:** one case less.

**Revisit when:** a no-overlap template is added for the byte-identical case.

## <a id="d7"></a>📜 D7: How the READMEs present the merge

**Chosen:** extend the existing sections of the [lifecycle](../../../src/hscaffold/module/lifecycle/README.md) and [managed](../../../src/hscaffold/managed/README.md) READMEs, one flowchart in lifecycle, a separate subsection with its own flow in managed ([`README.md:389`](../../../src/hscaffold/managed/README.md#L389)), and a note that the generation does not yet merge three ways · **Source:** K14, K16

| Option | For | Against |
| --- | --- | --- |
| ✅ In place, one flowchart, present-tense status | Small diff, flow in order, true to the code | Longer step list, a flowchart shows question order less well than a sequence diagram, a note to remove later, the header dispatch is shown twice |
| Separate section or sequence diagram | More precise on question order | Larger diff |
| Describe the intended flow as wired, or omit the status | Shorter | Untrue today, or silent about it |

Round 2 of the review required two corrections: only three-way overrides are merged, and without a terminal nothing is written (only `--yes` keeps the team's text and exits `1`).

**Trade-off:** README text that must change when the wiring lands.

**Revisit when:** the generation merges three ways, and the two follow-ups on README wording are done.

## 🧐 Assumptions behind the choices

None.
