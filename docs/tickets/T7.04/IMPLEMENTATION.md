# 🎫 T7.04: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A rule cites its file and line, or its host resource ([BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)).
- A source that cannot be read is listed, and never guessed ([BR-F2-04](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), criteria 2, 6 and 7 of [TICKET.md](TICKET.md)).
- No output holds a token ([REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), criterion 5).
- A CI job and a linter setting of the same tool give one rule with both sources (criterion 3, [BR-F2-05](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)).
- The layers and the pack-adapter rule of [AGENT.md](../../../AGENT.md): an adapter never imports another adapter, and the convention tests read every folder under `extension/adapter/git/` as one.
- The registry finds each stage's step in `hscaffold.module.adoption.<stage>.step.step`, so the ticket changes no shared registry file (PLAN.md).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the shared protection reader lives | A file `protection.py` beside `host.py` | A folder `protection/` of the adapter layer | The base sits beside the host interface, not in its own folder |
| [📜 D2](#d2) | Where the sources not read are kept | `AdoptState.not_read`, a list of `ScanGap` | A new report model | The state grows one field before the report of T7.07 |
| [📜 D3](#d3) | How a CI rule joins a linter rule | Join on the same tool only | The full BR-F2-05 merge | The full merge waits for T7.06 and relies on T7.03 setting the tool |
| [📜 D4](#d4) | A host adapter that cannot be built | A gap for each branch, with the type name logged | Let the exception stop `adopt` | Two exception kinds are caught, and the cause is not shown |
| [📜 D5](#d5) | How the step finds the host readers | Import `protection.protection` of each registered adapter | Name the three readers in the step | The module name is a convention |
| [📜 D6](#d6) | What a rule is made of for protection | A rule per present setting, none for an unprotected branch | A rule per branch, or the default values | A default value is never reported as a rule |
| [📜 D7](#d7) | The tools that make a command a check | A `ClassVar` of `CheckCommand` | `conf/app.yaml` | A new tool is a code change |
| [📜 D8](#d8) | How a secret is hidden | The variable name, else `${SECRET}` | Dropping the command or its line | A rule keeps the command, masked |

## <a id="d1"></a>📜 D1: Where the shared protection reader lives

**Chosen:** one file, [`src/hscaffold/extension/adapter/git/protection.py`](../../../src/hscaffold/extension/adapter/git/protection.py) · **Where:** [`src/hscaffold/extension/adapter/git/protection.py:27`](../../../src/hscaffold/extension/adapter/git/protection.py#L27) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ A file beside `host.py` | The `pack-adapter-imports` scanner reads a folder under `extension/adapter/git/` as an adapter, so the per-host readers would import another adapter. | The base is not in a folder of its own. |
| A folder `protection/` | Matches the layout of the per-host folders. | The per-host readers would import another adapter, which the convention test refuses. |

**Trade-off:** the base class shares a folder level with the host interface, so the layout is less regular.

**Revisit when:** the scanner learns that a folder of the layer is a shared base, not an adapter.

## <a id="d2"></a>📜 D2: Where the sources not read are kept

**Chosen:** `not_read: List[ScanGap]` on the state · **Where:** [`src/hscaffold/model/module/adoption/state/state.py:45`](../../../src/hscaffold/model/module/adoption/state/state.py#L45) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ A field of the state, reusing `ScanGap` with `GapKind.NOT_READ` | The existing gap model already holds a subject and a reason, and the state is what the steps share. | Branch protection uses `ScanPart.GIT_HOST`, since `ScanPart` has no member of its own. |
| A new report model | Would fit the adoption report better. | The specifications give no model for it before the report of T7.07 (PLAN.md). |

**Trade-off:** the report of T7.07 may map these gaps into its own shape.

**Revisit when:** T7.07 defines the adoption report.

## <a id="d3"></a>📜 D3: How a CI rule joins a linter rule

**Chosen:** join a CI rule into the linter rule whose source has the same tool · **Where:** [`src/hscaffold/module/adoption/pipeline/join/join.py:35`](../../../src/hscaffold/module/adoption/pipeline/join/join.py#L35) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Same tool only | Meets criterion 3 and stays inside the ticket. | Depends on T7.03 setting `RuleSource.tool` to the tool id (an assumption of PLAN.md). |
| The full BR-F2-05 merge | Would join any rule stated twice. | [TICKET.md](TICKET.md) leaves it to T7.06. |

**Trade-off:** a rule stated twice in other ways stays two rules for now.

**Revisit when:** T7.06 builds the review of rules.

## <a id="d4"></a>📜 D4: A host adapter that cannot be built

**Chosen:** catch `(SEError, SEInvalidModelException)`, log the type name at WARNING, list `main` and `develop` as not read · **Where:** [`src/hscaffold/module/adoption/pipeline/step/step.py:128`](../../../src/hscaffold/module/adoption/pipeline/step/step.py#L128) · **Source:** review (round 1 finding)

| Option | For | Against |
| --- | --- | --- |
| ✅ Catch the two families | `github.com/foo` cannot become a `GitConfig`; criteria 2 and 6 say a host that cannot be read is listed, never fatal. The log holds the type only, so no address or token leaks. | Two exception types are caught, and the cause is not shown to the person. |
| Catch only `SEError` (the first version) | Narrower. | `hscaffold adopt` stopped with a traceback on that address. |

**Trade-off:** the reader's reason is generic. Two step tests cover this path through the real registry ([`tests/module/adoption/pipeline/step/test_step.py:131`](../../../tests/module/adoption/pipeline/step/test_step.py#L131) and [`:139`](../../../tests/module/adoption/pipeline/step/test_step.py#L139)).

**Revisit when:** the adoption report shows a reason per gap.

## <a id="d5"></a>📜 D5: How the step finds the host readers

**Chosen:** import `protection.protection` below each registered Git host adapter's package · **Where:** [`src/hscaffold/module/adoption/pipeline/step/step.py:81`](../../../src/hscaffold/module/adoption/pipeline/step/step.py#L81) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Discover through the registry | The step names no adapter, and a new host's reader is found when it ships the module. | The module name `protection.protection` is a convention, kept in `READER_MODULE`. |
| Import the three readers by name | Simple. | The module layer would import three adapters, and a new host would need a change to the step. |

**Trade-off:** a mistyped module name makes a reader silently absent (a debug log only).

**Revisit when:** the registry gains a capability for readers.

## <a id="d6"></a>📜 D6: What a protection rule is made of

**Chosen:** one rule per setting present, none for an unprotected branch, and a force-push rule only when another setting exists · **Where:** [`src/hscaffold/module/adoption/pipeline/protection/protection.py:108`](../../../src/hscaffold/module/adoption/pipeline/protection/protection.py#L108) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Per present setting | Nothing is guessed from the default `force_push_allowed` (BR-F2-04). | A branch with only that default gives nothing. |
| One rule per branch | Fewer rules. | Would state more than the host said. |

**Trade-off:** a reader may see no line for an unprotected branch, and no gap either.

**Revisit when:** the report of T7.07 needs to say a branch is unprotected.

## <a id="d7"></a>📜 D7: The tools that make a command a check

**Chosen:** a `ClassVar` of `CheckCommand` · **Where:** [`src/hscaffold/module/adoption/pipeline/check/check.py:25`](../../../src/hscaffold/module/adoption/pipeline/check/check.py#L25) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ A `ClassVar` | The rule "data goes in YAML catalogues" is kept by review, and the file `conf/app.yaml` is held by T3.33 and T5.11 (PLAN.md). | A new tool is a code change. |
| `conf/app.yaml` section | Follows AGENT.md's catalogue rule. | Two other tickets own that file. |

**Trade-off:** the list moves to the YAML later.

**Revisit when:** T3.33 and T5.11 are merged. The same applies to the unclaimed CI file names ([`src/hscaffold/module/adoption/pipeline/ci/ci.py:41`](../../../src/hscaffold/module/adoption/pipeline/ci/ci.py#L41)).

## <a id="d8"></a>📜 D8: How a secret is hidden

**Chosen:** replace it by `${NAME}`, or `${SECRET}` when no variable holds it · **Where:** [`src/hscaffold/extension/adapter/git/protection.py:128`](../../../src/hscaffold/extension/adapter/git/protection.py#L128) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Mask in the command | REQ-T08-03 asks for the variable name, and the rule still shows what runs. | A secret-looking word that is not one is masked too. |
| Drop the command | Nothing can leak. | The rule would lose its enforcer. |

**Trade-off:** an over-masked word loses a little detail.

**Revisit when:** a false positive appears in a real project.

## 🧐 Assumptions behind the choices

- The tool id of a linter rule is its `RuleSource.tool` (T7.03): supports [D3](#d3).
- `ScanPart.GIT_HOST` stands for branch protection, as `ScanPart` has no member of its own: supports [D2](#d2).
- The branches read are `main` and `develop`, since `adopt` has no `harness.yaml` yet ([`src/hscaffold/module/adoption/pipeline/step/step.py:22`](../../../src/hscaffold/module/adoption/pipeline/step/step.py#L22)): supports [D4](#d4) and [D6](#d6).
