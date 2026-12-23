# 🎫 T6.07: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Forms for each host, listed in the manifest, with a degradation for a host that offers less ([REQ-T03-04](../../specs/03-technical/t03-git-host-adapters/README.md) and [TICKET.md](TICKET.md)).
- An agent never removes the approval label ([REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
- `host.py` and the adapters belong to T6.08 and are not changed here ([PLAN.md](PLAN.md)).
- Data in YAML catalogues and the convention tests of [`AGENT.md`](../../../AGENT.md): one class per file, no `object` annotation, no two sibling classes differing in the last word.
- The Proposed keys and values of [UC-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where upgrade renders the issue forms | Inside `ScopeRender._pipeline`, under the pipeline gate | A sibling helper with its own manifest gate, or a gate on a manifest entry of the forms | A sibling helper or own gate: forms could be refreshed apart from the pipeline, but a second manifest read and gate for files that are listed as `ci` |
| [📜 D2](#d2) | Where the approval label guard lives | A stand-alone `ApprovalLabelGuard` that holds the adapter | A method on `GitHostAdapter`, or a subclass of the adapter | A method on `GitHostAdapter`: forbidden here, host.py belonged to T6.08 |
| [📜 D3](#d3) | What the guard compares and who it refuses | The stripped label against the stored label, refusing only `GitCaller.AGENT` | Refusing every caller but a person listed by name, or comparing exactly | Listing persons by name needs data the engine does not hold here; an exact compare would let ` label ` slip through |
| [📜 D4](#d4) | How a board failure is reported when filing | `_board` returns a problem string and never raises | Letting the exception propagate, or returning a tuple | Propagating the error hides a created issue |
| [📜 D5](#d5) | What the filing error carries | `SEIssueFilingFailed` has a fixed cause and action and keeps the host error through `raise from` | Copying the host error's cause into the message | Copying the cause gives detail but may leak content |
| [📜 D6](#d6) | How extra form files such as `config.yml` are found | List the folder of each listed template, one level deep, sorted | Change the GitHub adapter's `issue_form_files` (held by T6.08), or hard-code `config.yml` | Changing the adapter was another ticket's file; hard-coding adds a host branch |
| [📜 D7](#d7) | What a skipped form reports and what is caught | Only `SETemplateVariableMissing` is caught and its `error.cause` is kept | `str(error)`, or a broad `SEException` | `str(error)` adds the action sentence; a broad catch hides real faults |
| [📜 D8](#d8) | The site and repository defaults | Default the site to the first `REMOTE_HOSTS` entry of the adapter; leave an unset repository as a skip | Default the repository to the project name, or change the template to need no placeholder | A repository default was rejected for the reason above; the template is data outside the task's files |
| [📜 D9](#d9) | One `_collect` behind `render` and `report` | One private pass; both public methods call it | Two passes, or caching on the instance | Two passes could diverge; a cache adds state to a runnable-free class |
| [📜 D10](#d10) | How labels and flags are validated in the models | Shared `validate_label` and `validate_colour` (reading the field default through `ValidationInfo`) and a shared `validate_flag`, with explicit kebab-case aliases and `populate_by_name` | Six separate validators, a `ClassVar` default per field, or an `alias_generator` | Separate validators repeat the body; the AI instruction model uses `alias_generator` but the brief named the aliases |
| [📜 D11](#d11) | Where the issue forms go in setup | A separate `_issue_forms` helper after `_pipeline` in the CI case, and `render_issue_forms` mirroring `render_pipeline` | Folding forms into `_pipeline`, merging them into the pipeline texts, or a new `SetupStepKind` | A new step kind would change the setup plan |
| [📜 D12](#d12) | Which ticket's catalogue holds the board keys | An engine catalogue section `board-issue` in `app.yaml`, forms always on | Project keys in `harness.yaml`, as UC-F6-07 names them | `harness.yaml` keys would need a model change outside this ticket (the reason is not recorded: open point) |
| [📜 D13](#d13) | Test seams | Real `PlainGitAdapter` with the caller and `tmp_path`, and stand-ins named `HostStandIn` and `ToolStandIn` that subclass it | A stand-in implementing every abstract method, or names `StandInHost` and `StandInTool` | A full stand-in is longer; the first names fail the scanner |

## <a id="d1"></a>📜 D1: Where upgrade renders the issue forms

**Chosen:** Inside `ScopeRender._pipeline`, under the pipeline gate · **Where:** [`src/hscaffold/module/lifecycle/upgrade/render/render.py:139-162`](../../../src/hscaffold/module/lifecycle/upgrade/render/render.py#L139-L162) · **Source:** FIX-K15+K14 (review round 1)

| Option | For | Against |
| --- | --- | --- |
| ✅ Inside `ScopeRender._pipeline`, under the pipeline gate | One manifest read and one gate, forms and pipeline stay together; the forms are listed with a Git-host tool and kind `ci`, so they satisfy the gate; consistent with D15 and REQ-T07-02 | A project generated with a pipeline before T6.07 gets the forms on its first upgrade, unlike the D47 stance on pipelines |
| A sibling helper with its own manifest gate, or a gate on a manifest entry of the forms | Named by the worker, the specifications or the review. | Accepts that the first upgrade adds the forms (as it does for any new managed file) and that a manifest with forms but no pipeline gets none. |

**Trade-off:** A sibling helper or own gate: forms could be refreshed apart from the pipeline, but a second manifest read and gate for files that are listed as `ci`

**Revisit when:** the person wants forms refreshed without a pipeline, or a project must keep its old pipeline-only state (the open point of the review).

## <a id="d2"></a>📜 D2: Where the approval label guard lives

**Chosen:** A stand-alone `ApprovalLabelGuard` that holds the adapter · **Where:** [`src/hscaffold/extension/adapter/git/label/label.py:13-60`](../../../src/hscaffold/extension/adapter/git/label/label.py#L13-L60) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ A stand-alone `ApprovalLabelGuard` that holds the adapter | `host.py` and the adapters stay untouched (T6.08 held host.py); the guard reads the adapter's caller and ID | The guard runs only inside `IssueApproval.remove`: `remove_label` of the project tool is not guarded (a follow-up) |
| A method on `GitHostAdapter`, or a subclass of the adapter | Named by the worker, the specifications or the review. | One extra object to build, and a guard that is not on the adapters' own call path. |

**Trade-off:** A method on `GitHostAdapter`: forbidden here, host.py belonged to T6.08

**Revisit when:** T6.08 has merged host.py: move it into a reserved operation of the adapter or a caller on the PM adapter.

## <a id="d3"></a>📜 D3: What the guard compares and who it refuses

**Chosen:** The stripped label against the stored label, refusing only `GitCaller.AGENT` · **Where:** [`src/hscaffold/extension/adapter/git/label/label.py:53`](../../../src/hscaffold/extension/adapter/git/label/label.py#L53) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ The stripped label against the stored label, refusing only `GitCaller.AGENT` | Tolerates stray spaces; any caller but the agent passes, as `check_caller` does; REQ-T08-04 forbids the agent | A caller of another kind is never refused |
| Refusing every caller but a person listed by name, or comparing exactly | Named by the worker, the specifications or the review. | Trusts the caller kind set when the adapter is built. |

**Trade-off:** Listing persons by name needs data the engine does not hold here; an exact compare would let ` label ` slip through

**Revisit when:** a non-agent kind of caller needs refusing.

## <a id="d4"></a>📜 D4: How a board failure is reported when filing

**Chosen:** `_board` returns a problem string and never raises · **Where:** [`src/hscaffold/module/board/issue/filing/filing.py:75-100`](../../../src/hscaffold/module/board/issue/filing/filing.py#L75-L100) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `_board` returns a problem string and never raises | The issue already exists on the host (error flow 4a), so raising would hide a created issue; one `Optional[str]` keeps `on_board` derivable | `board sync` is not built, so a failed move is only reported |
| Letting the exception propagate, or returning a tuple | Named by the worker, the specifications or the review. | The caller must read `board_problem`. |

**Trade-off:** Propagating the error hides a created issue

**Revisit when:** a ticket builds `board sync`.

## <a id="d5"></a>📜 D5: What the filing error carries

**Chosen:** `SEIssueFilingFailed` has a fixed cause and action and keeps the host error through `raise from` · **Where:** [`src/hscaffold/module/board/issue/filing/filing.py:124-130`](../../../src/hscaffold/module/board/issue/filing/filing.py#L124-L130) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `SEIssueFilingFailed` has a fixed cause and action and keeps the host error through `raise from` | Avoids leaking host detail that may quote request content; the cause chain still holds it | The message gives less detail |
| Copying the host error's cause into the message | Named by the worker, the specifications or the review. | The person reads the chain for the detail. |

**Trade-off:** Copying the cause gives detail but may leak content

**Revisit when:** the host's messages are known to be safe.

## <a id="d6"></a>📜 D6: How extra form files such as `config.yml` are found

**Chosen:** List the folder of each listed template, one level deep, sorted · **Where:** [`src/hscaffold/module/board/issue/form/form.py:87-112`](../../../src/hscaffold/module/board/issue/form/form.py#L87-L112) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ List the folder of each listed template, one level deep, sorted | No host-name branch, and the adapter is not touched | Every file in the folder is rendered |
| Change the GitHub adapter's `issue_form_files` (held by T6.08), or hard-code `config.yml` | Named by the worker, the specifications or the review. | A stray file in a template folder would be rendered. |

**Trade-off:** Changing the adapter was another ticket's file; hard-coding adds a host branch

**Revisit when:** the adapter lists its extra templates itself.

## <a id="d7"></a>📜 D7: What a skipped form reports and what is caught

**Chosen:** Only `SETemplateVariableMissing` is caught and its `error.cause` is kept · **Where:** [`src/hscaffold/module/board/issue/form/form.py:139-143`](../../../src/hscaffold/module/board/issue/form/form.py#L139-L143) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Only `SETemplateVariableMissing` is caught and its `error.cause` is kept | A one-sentence reason naming the placeholder and file, never content; other failures still propagate | Only a missing placeholder is tolerated |
| `str(error)`, or a broad `SEException` | Named by the worker, the specifications or the review. | A person sees the skip in a WARNING log only (a follow-up). |

**Trade-off:** `str(error)` adds the action sentence; a broad catch hides real faults

**Revisit when:** `doctor` or the init summary shows the report.

## <a id="d8"></a>📜 D8: The site and repository defaults

**Chosen:** Default the site to the first `REMOTE_HOSTS` entry of the adapter; leave an unset repository as a skip · **Where:** [`src/hscaffold/module/board/issue/form/form.py:57-86`](../../../src/hscaffold/module/board/issue/form/form.py#L57-L86) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Default the site to the first `REMOTE_HOSTS` entry of the adapter; leave an unset repository as a skip | No host-name branch because the host's own data supplies the site; a guessed repository would put a wrong security-policy link in the file; a test requires the skip | Without a repository, blank issues stay on and the policy is not linked |
| Default the repository to the project name, or change the template to need no placeholder | Named by the worker, the specifications or the review. | The security feature is silently off without `git.repository`. |

**Trade-off:** A repository default was rejected for the reason above; the template is data outside the task's files

**Revisit when:** the project name is known to match the repository.

## <a id="d9"></a>📜 D9: One `_collect` behind `render` and `report`

**Chosen:** One private pass; both public methods call it · **Where:** [`src/hscaffold/module/board/issue/form/form.py:114-153`](../../../src/hscaffold/module/board/issue/form/form.py#L114-L153) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ One private pass; both public methods call it | No state, and the two answers cannot diverge | A render runs twice if both are called |
| Two passes, or caching on the instance | Named by the worker, the specifications or the review. | The work is repeated when both are called. |

**Trade-off:** Two passes could diverge; a cache adds state to a runnable-free class

**Revisit when:** rendering becomes costly.

## <a id="d10"></a>📜 D10: How labels and flags are validated in the models

**Chosen:** Shared `validate_label` and `validate_colour` (reading the field default through `ValidationInfo`) and a shared `validate_flag`, with explicit kebab-case aliases and `populate_by_name` · **Where:** [`src/hscaffold/model/module/board/issue/label/label.py:34-110`](../../../src/hscaffold/model/module/board/issue/label/label.py#L34-L110) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Shared `validate_label` and `validate_colour` (reading the field default through `ValidationInfo`) and a shared `validate_flag`, with explicit kebab-case aliases and `populate_by_name` | One rule written once; explicit aliases keep each key visible; matches the brief literally | Reads `model_fields[name].default`; `validate_flag` messages name the flag by value only; more verbose than an `alias_generator` |
| Six separate validators, a `ClassVar` default per field, or an `alias_generator` | Named by the worker, the specifications or the review. | Slightly indirect code. |

**Trade-off:** Separate validators repeat the body; the AI instruction model uses `alias_generator` but the brief named the aliases

**Revisit when:** a field needs its own rule.

## <a id="d11"></a>📜 D11: Where the issue forms go in setup

**Chosen:** A separate `_issue_forms` helper after `_pipeline` in the CI case, and `render_issue_forms` mirroring `render_pipeline` · **Where:** [`src/hscaffold/module/setup/generation/step/performer/performer.py:150-189`](../../../src/hscaffold/module/setup/generation/step/performer/performer.py#L150-L189) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ A separate `_issue_forms` helper after `_pipeline` in the CI case, and `render_issue_forms` mirroring `render_pipeline` | Keeps the pipeline's behaviour and its skip reason unchanged; keeps the overrides merge and the manifest origin per kind | Duplicates a few lines of `render_pipeline`; the step's skip reason reflects the pipeline only |
| Folding forms into `_pipeline`, merging them into the pipeline texts, or a new `SetupStepKind` | Named by the worker, the specifications or the review. | The step reason does not mention the forms. |

**Trade-off:** A new step kind would change the setup plan

**Revisit when:** the setup plan lists the forms as a step.

## <a id="d12"></a>📜 D12: Which ticket's catalogue holds the board keys

**Chosen:** An engine catalogue section `board-issue` in `app.yaml`, forms always on · **Where:** [`src/hscaffold/conf/app.yaml:7988-7996`](../../../src/hscaffold/conf/app.yaml#L7988-L7996) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ An engine catalogue section `board-issue` in `app.yaml`, forms always on | AGENT.md keeps data in YAML catalogues; the values are those Proposed by UC-F6-07 | The keys are not per-project, and `issue-forms` cannot be turned off |
| Project keys in `harness.yaml`, as UC-F6-07 names them | Named by the worker, the specifications or the review. | A project cannot change the labels. |

**Trade-off:** `harness.yaml` keys would need a model change outside this ticket (the reason is not recorded: open point)

**Revisit when:** UC-F6-07 is confirmed.

## <a id="d13"></a>📜 D13: Test seams

**Chosen:** Real `PlainGitAdapter` with the caller and `tmp_path`, and stand-ins named `HostStandIn` and `ToolStandIn` that subclass it · **Where:** [`tests/module/board/issue/filing/stand_in_host.py:20`](../../../tests/module/board/issue/filing/stand_in_host.py#L20) · **Source:** K02, K04, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Real `PlainGitAdapter` with the caller and `tmp_path`, and stand-ins named `HostStandIn` and `ToolStandIn` that subclass it | Building the real adapter runs no Git or network; less code; the `one-class-per-entity` scanner refuses two classes of a folder differing only in their last word | The stand-in depends on the plain adapter's constructor |
| A stand-in implementing every abstract method, or names `StandInHost` and `StandInTool` | Named by the worker, the specifications or the review. | Coupling to `PlainGitAdapter`. |

**Trade-off:** A full stand-in is longer; the first names fail the scanner

**Revisit when:** the plain adapter's constructor changes.

## 🧐 Assumptions behind the choices

- The Proposed keys and values of UC-F6-07 are followed: supports [D12](#d12).
- Per-host rendering with a degradation for Bitbucket: supports [D6](#d6).
- The label's colour and description are the ticket's choice: supports [D12](#d12).
- A board failure is reported and `board sync` is not built: supports [D4](#d4).
- The forms follow the pipeline on upgrade (D15, REQ-T07-02): supports [D1](#d1).
