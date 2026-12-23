# 🎫 T3.26: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A pack is added only after each rule proves itself on its examples, and refused with nothing written otherwise (AC-2, [BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)).
- A rule turned off loses its page, entry and enforcer together and keeps its reason (AC-3 and AC-4, [E-F7-04](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md)).
- A new rule on existing code starts as a warning with a backlog that only shrinks (AC-5 to AC-8, [BR-F7-08](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md)).
- A pack is pinned in the lock, and any install of a pin gets the same bytes ([REQ-T01-07](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md), [E-F3-04](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)).
- A project that chooses no pack sees no change ([BR-F7-05](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md)).
- Fetching, signing and pinning stay in T3.27's `PackSource`, and running an enforcer stays in T3.23's `RuleEnforcer` (out of scope in [TICKET.md](TICKET.md)).
- The layers and file rules of [`AGENT.md`](../../../AGENT.md): no logic in a command class, one class per file, async methods after sync ones.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | What `rule pack off` does to a Git pack's stored copy and lock pin | Remove only the project's copies, leave the stored copy and pin | Also delete the stored copy and re-pin | Stored copy keeps files of a rule that is off |
| [📜 D2](#d2) | Backlog of a new `warning` rule that breaks no file | Always write one, empty | Write one only when a file breaks the rule | One more small file per rule |
| [📜 D3](#d3) | Where a new rule's severity comes from | `rules.start-severity`, an error when its scope holds no file | Always a warning | A project with no code starts strict |
| [📜 D4](#d4) | Which rules have their backlog judged by `rule check` | Only the rules that have a backlog file | Judge every rule against every project file | A rule with no backlog is not judged on project files |
| [📜 D5](#d5) | A pack rule that cannot run on its examples | Refuse the pack | Accept it unproved | A review-only rule cannot ship in a pack |
| [📜 D6](#d6) | A rule of a language pack turned off | Recorded in a `rules.packs` entry named after the language | Refuse it | A pack entry that is not a Git pack |
| [📜 D7](#d7) | A failed write | Save the files first and give them back | Write in place | Extra reads before each change |
| [📜 D8](#d8) | Name confirmation of an unsigned pack | Typed even with `--yes` | `--yes` replaces it | One more step in scripts |

## <a id="d1"></a>📜 D1: What `rule pack off` does to a Git pack's stored copy and lock pin

**Chosen:** remove only the project's copies of the rule and record it in `off` · **Where:** [`src/hscaffold/module/rule/pack/removal/removal.py:175-203`](../../../src/hscaffold/module/rule/pack/removal/removal.py#L175-L203) · **Source:** reviewer, fixed in the last round

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave the stored copy and the lock hash as installed | Any install of that pin gets the same bytes, as REQ-T01-07 AC-4 and E-F3-04 ask. A hand edit of the stored copy is still reported as `pack-invalid` | The stored copy still holds files of a rule that is off |
| Delete the rule from the stored copy and re-pin | The stored copy matches what the project uses | The hash no longer matches the tag's bytes, so a fresh install of the pin differs. This was the defect the review found |

**Trade-off:** disk space and a stored copy that is wider than the project's rules, in return for a pin that stays reproducible.

**Revisit when:** a spec lets a pin name a subset of a pack's rules.

## <a id="d2"></a>📜 D2: Backlog of a new `warning` rule that breaks no file

**Chosen:** write an empty backlog · **Where:** [`src/hscaffold/module/rule/pack/install/install.py:384`](../../../src/hscaffold/module/rule/pack/install/install.py#L384) · **Source:** reviewer, fixed in the last round

| Option | For | Against |
| --- | --- | --- |
| ✅ Empty backlog when the rule is in scope and starts as a warning | `rule check` judges only rules with a backlog (D4), so a later break is reported as `rule-broken`, as BR-F7-08 asks | One extra file |
| Backlog only when files break it | Fewer files | The rule is never judged, so a later break goes unseen. This was the defect found |

An `error` rule gets none, since it already fails on every break.

**Trade-off:** a few empty files for the guarantee that a new break is never silent.

**Revisit when:** `rule check` judges every in-scope rule without a backlog file.

## <a id="d3"></a>📜 D3: Where a new rule's severity comes from

**Chosen:** `rules.start-severity`, and an error when no file of the project is in scope · **Where:** [`src/hscaffold/module/rule/pack/install/install.py:381`](../../../src/hscaffold/module/rule/pack/install/install.py#L381) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Configurable start, an error when nothing is in scope | Reads BR-F7-08 "a project with no code starts its rules as errors". The key is Proposed in I-T01-02 | Two paths to explain |
| Always a warning | Simpler | A project with no code would give no failure on the first break |

**Trade-off:** the key and its error branch are Proposed in the specifications and taken as written.

**Revisit when:** the owner confirms or changes the Proposed items of the pages.

## <a id="d4"></a>📜 D4: Which rules have their backlog judged by `rule check`

**Chosen:** only the rules with a backlog file · **Where:** [`src/hscaffold/module/rule/pack/backlog/backlog.py:348`](../../../src/hscaffold/module/rule/pack/backlog/backlog.py#L348) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Backlog files decide | A project with no pack pays nothing and sees today's report, since the files of the project are not even listed | A rule without a backlog is not judged on project files |
| Judge every rule on every file | Uniform | Changes the report and the cost of a project with no pack, against BR-F7-05 |

**Trade-off:** correctness depends on D2 always writing the file where it matters.

**Revisit when:** the check's cost on project files is measured and acceptable.

## <a id="d5"></a>📜 D5: A pack rule that cannot run on its examples

**Chosen:** refuse the pack with the rules named · **Where:** [`src/hscaffold/module/rule/pack/install/install.py:336`](../../../src/hscaffold/module/rule/pack/install/install.py#L336) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse | BR-F7-06 says every rule proves itself, and AC-2 asks for the refusal with nothing written | A rule enforced only by a review or an agent cannot be shipped in a pack |
| Accept it unproved | Wider range of rules | Breaks BR-F7-06 |

**Trade-off:** a narrower set of pack rules for the proof guarantee.

**Revisit when:** a spec says how a review-only rule proves itself.

## <a id="d6"></a>📜 D6: A rule of a language pack turned off

**Chosen:** a `rules.packs` entry named after the language, with the registry as source · **Where:** [`src/hscaffold/module/rule/pack/removal/removal.py:205`](../../../src/hscaffold/module/rule/pack/removal/removal.py#L205) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Record it like a pack rule | One place and one reason list for every rule turned off, and the check finds one that comes back | The entry is not a Git pack, so the code tells them apart with `is_language` |
| Refuse | No special case | BR-F7-05 and UC-F7-09 let a language rule be turned off with its reason |

**Trade-off:** its line in the AI tool's file leaves only at the next `hscaffold upgrade`, and its broken fixture stays.

**Revisit when:** language packs become Git packs with their own pins.

## <a id="d7"></a>📜 D7: A failed write

**Chosen:** save the files a step will touch, and give them back on an error · **Where:** [`src/hscaffold/module/rule/pack/file/file.py:225-259`](../../../src/hscaffold/module/rule/pack/file/file.py#L225-L259) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Save, then restore | A refusal or an error leaves the project as it was (AC-2) | Extra reads and a list of paths to keep exact |
| Write in place | Simpler | A failure could leave half a pack |

**Trade-off:** the saved list must match what is changed. The review fix for D1 narrowed it to `RulePackFiles.paths`.

**Revisit when:** the engine gets a shared transaction for file changes. The reason is not recorded in the plan.

## <a id="d8"></a>📜 D8: Name confirmation of an unsigned pack

**Chosen:** the person types the name, and `--yes` does not replace it · **Where:** [`src/hscaffold/module/rule/pack/install/install.py:108`](../../../src/hscaffold/module/rule/pack/install/install.py#L108) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Typed name | T3.27 asks the name to be confirmed for an unsigned pack | A script cannot add an unsigned pack with `--yes` alone |
| `--yes` replaces it | Easier scripting | Weakens the trust check |

**Trade-off:** convenience for the trust check.

**Revisit when:** a spec defines a non-interactive way to trust a pack.

## 🧐 Assumptions behind the choices

- The specifications do not give the layout of a rule pack's repository, so `hscaffold-pack.yaml`, `index.md`, `pages/<ID>.md`, `pages/<ID>.yaml` and other files are taken from the plan: supports [D5](#d5) and [D7](#d7).
- The command names and the keys `rules.packs`, `rules.dir` and `rules.start-severity` are Proposed and taken as written: supports [D3](#d3).
- The place and format of a backlog are not specified: supports [D2](#d2) and [D4](#d4).
