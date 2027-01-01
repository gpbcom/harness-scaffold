<p align="center">
  <h1 align="center">🏷️ <code>model/module/board/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The models of the board module</b>: the <b>verdict</b> given to each branch of the repository, the <b>report</b> that
  lists the verdicts of one survey, and the four enums they use. Each is a <b>Pydantic model</b> that <b>refuses</b> a bad
  field and says <b>which field</b> is wrong and <b>what it must be</b>, and a verdict refuses an <b>action</b> that does not
  fit its kind. It also holds the **claim** of a ticket: the person who works on it, and the **conflict** shown when
  another person holds it.
</p>

> [!NOTE]
> **Status:** T6.05 writes the models `BranchVerdict` and `BranchReport`, with the enums `BranchAction`, `BranchLocation`,
> `BranchReason` and `BranchVerdictKind` of [`branch/enums.py`](branch/enums.py), and their exceptions. The survey, the
> judge and the prune that build and use them are in [`module/board/`](../../../module/board/README.md).
>
> T6.01 writes the models of the board creation: `BoardRecord`, one item of the board, and `BoardRegister`, the content of
> `.hscaffold/board.json`, with their exceptions. The creation that builds and writes them is in
> [`module/board/board/`](../../../module/board/board/).
>
> T6.06 writes the models of the release: `ReleaseChange`, `SuiteResult` and `ReleaseRecord`, with the enums `ChangeKind`,
> `ReleaseOutcome` and `ReleaseState` of [`release/enums.py`](release/enums.py), and their exceptions. The release flow that
> builds them is in [`module/board/release/`](../../../module/board/release/).
>
> T6.09 writes the models of the claims: `ClaimRecord`, the claim of one ticket, and `ClaimRegister`, the content of the
> untracked claims file, with `ClaimConflict`, the screen of a refused claim, and the enums `ClaimReleaseReason` and
> `ClaimVerification` of [`claim/enums.py`](claim/enums.py), with their exceptions. The flow that builds them is in
> [`module/board/claim/`](../../../module/board/claim/README.md) (the README of that folder is written by the
> ticket that owns it).
>
> T9.65 writes the model `ArtefactFile` of [`release/artefact/file/`](release/artefact/file/file.py), with its
> exceptions. The steps that build the artefacts and write their checksums are in
> [`module/board/release/artefact/`](../../../module/board/release/artefact/).
>
> T6.07 writes the models of the customer issues: `CustomerIssueKind` in [`issue/enums.py`](issue/enums.py),
> `IssueLabels` ([`issue/label/`](issue/label/label.py)), `FiledCustomerIssue` ([`issue/filed/`](issue/filed/filed.py))
> and `IssueFormReport` ([`issue/report/`](issue/report/report.py)), with their exceptions. The forms, the filing and the
> approval that build them are in [`module/board/issue/`](../../../module/board/issue/README.md).
>
> T9.64 writes the models of the release definition: `ReleaseRow`, one raw row of the releases table, `ReleaseDefinition`, one
> valid release, and `ReleaseStatus`, a release with its state, with the enums `ReleaseDefinitionState` and `ReleaseStepKind`
> of [`release/definition/enums.py`](release/definition/enums.py), and their exceptions. The reader of the releases page that
> builds them is not in this folder yet.

> The pull request watch writes the models `PullRequestWatch`, the watch of one open pull request, `WatchedComment`, one
> comment of it without its body, `FixRound`, one round of fixes, `WatchTable`, the table of one reading,
> `CommentClassification`, the classifier's answer, and `BoardWatchCatalog`, the data of the watch, with the enums
> `CommentOutcome`, `CommentVerdict`, `MergeStatus` and `RoundGate` of [`watch/enums.py`](watch/enums.py), `WatchReason`
> of [`watch/catalog/enums.py`](watch/catalog/enums.py) and `ClassifierReason` and `ClassifierVerdict` of
> [`watch/classification/enums.py`](watch/classification/enums.py), and their exceptions. The round that builds them is
> in [`module/board/watch/`](../../../module/board/watch/watch.py).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🧪 Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The board module reads the branches of the repository and decides what to do with each. This folder holds the data
those decisions are made of, one entity per folder, as the
[one class per entity](../../../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)
rule asks:

| Folder | Entity | Holds |
| --- | --- | --- |
| [`branch/verdict/`](branch/verdict/) | `BranchVerdict` | The verdict of one branch against the base branch, with its reason and its action |
| [`branch/reference/`](branch/reference/) | `BranchReference` | A branch of the repository, its name without its reference prefix and the full hash of its commit |
| [`branch/worktree/`](branch/worktree/) | `BranchWorktree` | A branch checked out in a worktree, with the absolute folder of that worktree |
| [`branch/report/`](branch/report/) | `BranchReport` | The verdicts of one survey, with the base, the remote and the notes |
| [`branch/`](branch/) | `BranchAction`, `BranchLocation`, `BranchReason`, `BranchVerdictKind` | The enums, in [`branch/enums.py`](branch/enums.py) |
| [`release/change/`](release/change/) | `ReleaseChange` | One change a release carries: its pull request number, title, branch and kind |
| [`release/artefact/file/`](release/artefact/file/) | `ArtefactFile` | One built file of a release's artefact, with its SHA-256 checksum |
| [`release/suite/`](release/suite/) | `SuiteResult` | The result of one test suite: its name, its test count and its time |
| [`record/`](record/) | `BoardRecord` | One item of the board: its roadmap id, kind, title, tool id, address, parent, prerequisites and milestone |
| [`register/`](register/) | `BoardRegister` | The tracked file `.hscaffold/board.json`: the board's address and its items, one per roadmap id |
| [`release/record/`](release/record/) | `ReleaseRecord` | One release: its version, tag, branch, verdict, changes, documents and state |
| [`release/`](release/) | `ChangeKind`, `ReleaseOutcome`, `ReleaseState` | The enums, in [`release/enums.py`](release/enums.py) |
| [`release/definition/`](release/definition/definition.py) | `ReleaseDefinition` | One valid release of the releases page: its version, name, step, artefacts and line |
| [`release/definition/row/`](release/definition/row/row.py) | `ReleaseRow` | One raw row of the releases table, its cells as written |
| [`release/definition/status/`](release/definition/status/status.py) | `ReleaseStatus` | One release with its state, computed and never stored, and the tickets left before it is reached |
| [`release/definition/`](release/definition/enums.py) | `ReleaseDefinitionState`, `ReleaseStepKind` | The enums, in [`release/definition/enums.py`](release/definition/enums.py) |
| [`issue/label/`](issue/label/) | `IssueLabels` | The labels and colours of the customer issues: the kind labels and the approval label |
| [`issue/filed/`](issue/filed/) | `FiledCustomerIssue` | One customer issue filed on the host, with its kind, labels, approval flag and board state |
| [`issue/report/`](issue/report/) | `IssueFormReport` | What rendering the issue forms of a host gave: the paths, the skipped forms and any degradation |
| [`claim/record/`](claim/record/) | `ClaimRecord` | The claim of one ticket: its roadmap id, the person, how the person was verified, when it was claimed and last active, and who handed it over |
| [`claim/register/`](claim/register/) | `ClaimRegister` | The untracked claims file of the Git folder: one claim per ticket |
| [`claim/conflict/`](claim/conflict/) | `ClaimConflict` | The screen of a refused claim: who holds the ticket, since when, its state and pull request, and whether the caller may take it over |
| [`claim/`](claim/) | `ClaimReleaseReason`, `ClaimVerification` | The enums, in [`claim/enums.py`](claim/enums.py) |
| [`issue/`](issue/) | `CustomerIssueKind` | The enum of the kind of an issue, `bug` or `feature`, in [`issue/enums.py`](issue/enums.py) |
| [`cache/`](cache/cache.py) | `BoardCache` | The untracked cache of the board: each item's column and closed flag, and the pending moves, in `<git-dir>/hscaffold/board-items.json` |
| [`cache/entry/`](cache/entry/entry.py) | `CacheEntry` | What the cache knows about one item: its roadmap id, its column and whether it is closed |
| [`cache/pending/`](cache/pending/pending.py) | `PendingMove` | A move of a card the board tool has not received yet, one per roadmap id |
| [`move/`](move/enums.py) | `BoardMoveOutcome`, `TicketStep` | The enums of a card move and of the ticket steps that move a card, in [`move/enums.py`](move/enums.py) |
| [`watch/watch.py`](watch/watch.py) | `PullRequestWatch` | What the engine read of one open pull request: its CI, review and merge status, its comments, its fix round and when it was read |
| [`watch/comment/`](watch/comment/comment.py) | `WatchedComment` | One comment of a watched pull request, without its body: its author, its file and line, the SHA-256 of its body, its verdict and its outcome |
| [`watch/round/`](watch/round/round.py) | `FixRound` | One round of fixes on a watched pull request: the comments it fixes, its gate, its reason and its QA run |
| [`watch/table/`](watch/table/table.py) | `WatchTable` | The watched pull requests after one reading, with the closed and set-aside files, the held lines and whether the host answered |
| [`watch/classification/`](watch/classification/classification.py) | `CommentClassification` | The typed answer of the classifier for one comment: whether it is simple and why |
| [`watch/catalog/`](watch/catalog/catalog.py) | `BoardWatchCatalog` | The data of the watch: the marker of its own answers, the protected paths and names, the reserved words and the sentences of the reasons, in `WatchReasonTexts` |
| [`watch/catalog/reason/`](watch/catalog/reason/reason.py) | `WatchReasonTexts` | The sentence of each `WatchReason`, one field per reason, as the `reasons` field of `BoardWatchCatalog` |
| [`watch/answer/`](watch/answer/answer.py) | `GateAnswer` | The person's answer at one gate of a fix round: the pull request number and the decision, `approved`, `declined` or `waiting` |
| [`watch/diff/`](watch/diff/diff.py) | `FixDiff` | The size of the diff of a fix round, checked against bound 5 of BR-F6-08: the paths changed and the lines changed |
| [`watch/`](watch/enums.py) | `CommentOutcome`, `CommentVerdict`, `GateDecision`, `MergeStatus`, `RoundGate` | The enums of a watch, in [`watch/enums.py`](watch/enums.py) |
| [`watch/catalog/`](watch/catalog/enums.py) | `WatchReason` | Why a comment or a pull request is treated as it is, in [`watch/catalog/enums.py`](watch/catalog/enums.py) |
| [`watch/classification/`](watch/classification/enums.py) | `ClassifierReason`, `ClassifierVerdict` | The classifier's verdict and reason, in [`watch/classification/enums.py`](watch/classification/enums.py) |

The models deliver the following specification:

| Delivers | Specification |
| --- | --- |
| The verdict of each branch, live, merged, abandoned or to keep, and the action `prune` takes | [UC-F6-05](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [E-F6-02](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md) |
| The prune deletes a branch only after its backup | [BR-F6-04](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md) |
| The board items, one per phase, epic and ticket, and the file that records them | [E-F6-01](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md), [UC-F6-01](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) |
| The release record: its version, its tag, its branch, its suites and its verdict | [E-F6-03](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md), [UC-F6-06](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md) |
| The release definition: its version, its name, the step that reaches it and its artefacts, and its state | [E-F6-05](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md), [BR-F6-10](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md), [D62](../../../../../docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md) |
| The customer issue, its kind and its labels, and the report of its forms | [UC-F6-07](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md), [BR-F6-05](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md) |
| The watch of the open pull requests: their status, their comments, their verdicts, their fix rounds and the table | [E-F6-04](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-04-pull-request-watch.md), [UC-F6-08](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md), [BR-F6-08](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md) |

## 💼 Business logic

- **A verdict says what the branch is.** `BranchVerdictKind` is one of `keep`, `live`, `merged` or `abandoned`. A
  `merged` branch is in the base branch already, and an `abandoned` one holds only commits of done tickets. A `keep`
  branch is never touched, and a `live` branch holds commits of its own that are not in the base.
- **A verdict gives a reason.** `BranchReason` names the check that decided it (`protected`, `open`, `ancestor`,
  `integrated`, `superseded`, `own-commits` or `not-comparable`), so that a person can read why a branch stays.
- **Deletion is allowed only for what is merged or abandoned.** `BranchVerdict` allows the action `delete` for a
  `merged` or an `abandoned` verdict and for no other. A protected or open branch can never be deleted by a verdict.
- **A board item is one roadmap item.** `BoardRecord` accepts a roadmap id of a phase (`P6`), an epic (`E6.1`) or a
  ticket (`T6.01`), and its kind must match that id. An epic names its phase as parent, and a ticket its epic. A
  ticket's prerequisites are ticket ids.
- **The register holds each item once.** `BoardRegister` refuses two items with one roadmap id, and an item with no
  tool id, so that a second creation finds what the first one made (BR-F6-05).
- **Only a live branch is rebased.** The action `rebase` is allowed for `live` only, and a `live` verdict may also carry
  the action `none`. A branch that cannot be compared is `live` with no rebase, so that nothing is moved blindly.
- **A report is the survey of one run.** `BranchReport` lists the verdicts sorted by name, the base branch and its
  reference, the remote read, and the notes, such as a missing development branch or a shallow clone.

- **An issue's approval label is never a kind label.** `IssueLabels` refuses an approval label equal to the bug or the
  feature label (`SEIssueLabelsDuplicateLabel`), and a colour that is not six hexadecimal digits. An issue on the board
  carries no `board_problem`: `FiledCustomerIssue` refuses both together (`SEFiledCustomerIssueBoardMismatch`).
- **A claim names its person and how they were verified.** `ClaimRecord` takes the person's id, and `verified` is
  `host-credential` or `stated`, as `ClaimVerification` gives it (E-F9-03). A claim never carries a secret or an email.
- **A claim is released with its reason.** `ClaimReleaseReason` is one of `done`, `handed-over`, `idle` or `manual`, and
  a record that was released names it in `release_reason`.
- **One claim per ticket.** `ClaimRegister` gives each ticket one claim, so that a second claim of the same ticket
  replaces the first one.
- **A conflict says who holds the ticket.** `ClaimConflict` names the holder and the account, and whether the caller may
  take it over, so that the screen can show the way out (S-F9-02).

- **A card moves without touching a tracked file.** `BoardCache` keeps each item's column and closed flag, and the moves
  still waiting for the board tool, in the untracked cache. Moving a card never changes `.hscaffold/board.json`
  (BR-F6-02), and a `PendingMove` keeps a move that could not be made now, so that it is made later.
- **A cache holds each item once.** `BoardCache` refuses two entries, or two pending moves, for one roadmap id, and a
  cache entry names its roadmap id in the form `P6`, `E6.1` or `T6.01`.
- **A card move has an outcome and a ticket step.** `BoardMoveOutcome` says what came of a move (moved, unchanged,
  pending, degraded...), and `TicketStep` names the step of a ticket that moves its card (UC-F6-02).

- **A report names what was not rendered.** `IssueFormReport` gives every skipped form a reason, and its `off` property is
  true for plain Git, which has no issue forms.

- **A release is optional, and its state is never stored.** A release definition is written in the releases page only when
  the project defines one (BR-F6-10, D62). `ReleaseDefinition` has no `state` field and refuses a `state` key, so a page
  that stores one is refused. `ReleaseStatus` pairs a definition with the state that a reader computes from the roadmap,
  the development branch and the tags, and `left` lists the tickets still to merge only while the release is pending.
- **A release has one step of one kind.** `ReleaseStepKind` is `epic`, `phase` or `tickets`: a phase step holds one phase
  id, an epic step one epic id, and a tickets step a list of distinct ticket ids. Mixed kinds are refused
  (`SEReleaseDefinitionMixedStep`).
- **A release has one version and one tag.** The version is `x.y.z`, and the tag of the release is `v` followed by it
  (`ReleaseDefinition.tag`).

Rules: [D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) (Pydantic
models, no `@classmethod`, and the layers of `model/`).

- **A watch holds no comment body.** `WatchedComment` keeps the SHA-256 of the body, in hexadecimal, and never the body,
  so that a watch file cannot leak the text of a comment.
- **A comment is acted on only when its author is allowed.** `WatchedComment.allowed` records whether its author may ask
  for changes (BR-F6-08). A comment of any other author carries the verdict `not-allowed` and is reported.
- **A round names its comments and its gate.** `FixRound` lists the ids of the comments it fixes, and its gate is one of
  the `RoundGate` values, from `plan-approval` to `stopped`.
- **A watch reads only well-formed ids.** `PullRequestWatch` refuses a ticket that is not a roadmap id `T<phase>.<nn>` and
  a commit id that is not 7 to 40 lowercase hexadecimal digits. Each rule has its own `SEPullRequestWatch` exception.
- **The catalogue holds every sentence.** `BoardWatchCatalog` keeps the sentences of the `WatchReason`s in its `reasons` field,
  a `WatchReasonTexts` model with one sentence per reason, so that the table never invents one. The `board-watch` section
  of `app.yaml` keeps its shape.

## ⚙️ How it works

Each model is a frozen Pydantic model that forbids unknown fields. Each field has a `mode="before"` validator that accepts
the raw input and raises its own `SE` exception, which names the field, the value it was given and what it must be. The
enums are `StrEnum`s marked `@unique`, and a validator also accepts an enum's exact value as a string.

The rule between a verdict and its action is checked after the fields, in `validate_action_for_verdict`, against the
table `ALLOWED_ACTIONS` of `BranchVerdict`:

| Verdict | Allowed actions |
| --- | --- |
| `keep` | `none` |
| `merged` | `delete` |
| `abandoned` | `delete` |
| `live` | `rebase` or `none` |

A pair outside this table raises `SEBranchVerdictActionMismatch`. `BranchReport` gives the two lists that the prune uses:
`doomed()` returns the verdicts whose action is `delete`, and `live()` those whose action is `rebase`.

```mermaid
classDiagram
    direction LR
    class BranchVerdict {
        +str branch
        +BranchLocation location
        +BranchVerdictKind verdict
        +BranchReason reason
        +str base
        +Optional~Path~ worktree
        +Optional~str~ ticket
        +BranchAction action
    }
    class BranchReport {
        +str base
        +str base_reference
        +Optional~str~ remote
        +List~str~ notes
        +List~BranchVerdict~ verdicts
        +doomed() List~BranchVerdict~
        +live() List~BranchVerdict~
    }
    class BranchVerdictKind {
        <<enumeration>>
        ABANDONED
        KEEP
        LIVE
        MERGED
    }
    class BranchAction {
        <<enumeration>>
        DELETE
        NONE
        REBASE
    }
    class BranchLocation {
        <<enumeration>>
        BOTH
        LOCAL
        REMOTE
    }
    class BranchReason {
        <<enumeration>>
        ANCESTOR
        INTEGRATED
        NOT_COMPARABLE
        OPEN
        OWN_COMMITS
        PROTECTED
        SUPERSEDED
    }
    BranchReport --> BranchVerdict
    BranchVerdict --> BranchVerdictKind
    BranchVerdict --> BranchAction
    BranchVerdict --> BranchLocation
    BranchVerdict --> BranchReason
```

1. **Fields.** `branch` must be a name with no space, no control character and none of `~ ^ : ? * [` or a backslash.
   `ticket` must match `T<phase>.<nn>`, as `T6.05`. `worktree` is a non-empty path, or nothing.
2. **Missing fields.** A missing required field is set to `None` before its validator runs, so that the refusal names it.
3. **Action.** The rule of the table above, after the fields.
4. **Report.** `BranchReport` checks its base, its base reference, its remote and its notes, then its verdicts, and
   takes them in the order they are given.

The enums are in [`branch/enums.py`](branch/enums.py). The judge that gives the verdicts is
[`judge/judge.py`](../../../module/board/branch/judge/judge.py), and the survey that builds the report is
[`survey/survey.py`](../../../module/board/branch/survey/survey.py).

### The board cache and the moves

A board item is split in two. The fields every clone shares sit in the tracked file `.hscaffold/board.json`, read by
`BoardRecord` and `BoardRegister` below: the roadmap id, the kind, the title, the tool id, the address, the parent, the
prerequisites and the milestone. The fields that differ from one clone to another sit in the untracked cache
`<git-dir>/hscaffold/board-items.json`, which Git never tracks (E-F6-01): the column each item is in and whether it is
closed, held by `CacheEntry`, and the moves still waiting to reach the board tool, held by `PendingMove`. `BoardCache`
holds both lists together. Moving a card updates the cache and never the tracked file (BR-F6-02).

```mermaid
classDiagram
    direction LR
    class BoardCache {
        +entries: List~CacheEntry~
        +pending: List~PendingMove~
    }
    class CacheEntry {
        +roadmap_id: str
        +column: Optional~TicketState~
        +closed: bool
    }
    class PendingMove {
        +roadmap_id: str
        +state: TicketState
    }
    class BoardMoveOutcome {
        <<enumeration>>
        COLUMN_MISSING
        DEGRADED
        MOVED
        NO_ITEM
        NO_TOOL
        OFF
        PENDING
        UNCHANGED
    }
    class TicketStep {
        <<enumeration>>
        MERGED
        PLAN_WRITTEN
        PULL_REQUEST_OPEN
        RUN_STARTED
    }
    BoardCache "1" o-- "*" CacheEntry
    BoardCache "1" o-- "*" PendingMove
```

The enums `BoardMoveOutcome` and `TicketStep` are in [`move/enums.py`](move/enums.py). They are not stored in the cache:
the outcome is what a move reports back, and the step is the point of a ticket at which its card moves (UC-F6-02). The
exceptions of the cache are in [`cache/exception/`](cache/exception/board_cache_exceptions.py), with
[`cache/entry/exception/`](cache/entry/exception/cache_entry_exceptions.py) and
[`cache/pending/exception/`](cache/pending/exception/pending_move_exceptions.py).

### The claim records

`ClaimRecord` and `ClaimRegister` read and write the untracked claims file `<git-dir>/hscaffold/claims.json`, which
the Git folder holds and Git never tracks. The times are timezone-aware, in UTC, and the claim keeps the person's id,
never a value of `git config`. `ClaimRecord` is frozen, and `ClaimRegister` is the list of one claim per ticket, read
back after each write.

```mermaid
classDiagram
    direction LR
    class ClaimRegister {
        +claims: List~ClaimRecord~
        +of(ticket) ClaimRecord
        +with_claim(record) ClaimRegister
        +without(ticket) ClaimRegister
    }
    class ClaimRecord {
        +ticket: str
        +person: str
        +verified: ClaimVerification
        +claimed_at: datetime
        +last_activity_at: datetime
        +handed_over_from: str
        +release_reason: ClaimReleaseReason
    }
    class ClaimConflict {
        +ticket: str
        +holder_account: str
        +idle_days: int
        +can_take_over: bool
    }
    ClaimRegister "1" o-- "*" ClaimRecord
    ClaimConflict ..> ClaimRecord : describes the holder of
```

The enums are in [`claim/enums.py`](claim/enums.py). Their exceptions are in
[`claim/record/exception/`](claim/record/exception/claim_record_exceptions.py),
[`claim/register/exception/`](claim/register/exception/claim_register_exceptions.py) and
[`claim/conflict/exception/`](claim/conflict/exception/claim_conflict_exceptions.py).

### The board records

`BoardRecord` and `BoardRegister` read and write kebab-case keys, as `.hscaffold/board.json` holds them (E-F6-01). Each
model forbids any other key, and accepts the field name as well as its key.

| Model | Key | Field | Meaning |
| --- | --- | --- | --- |
| `BoardRecord` | `roadmap-id` | `roadmap_id` | The roadmap id: `P6`, `E6.1` or `T6.01` (required) |
| `BoardRecord` | `kind` | `kind` | `phase`, `epic` or `ticket`, as `BoardItemKind` (required) |
| `BoardRecord` | `title` | `title` | The title of the item (required) |
| `BoardRecord` | `tool-id` | `tool_id` | The id of the item in the board tool, once it is created |
| `BoardRecord` | `url` | `url` | The address of the item in the board tool |
| `BoardRecord` | `parent` | `parent` | The roadmap id of the parent: `P` for an epic, `E` for a ticket |
| `BoardRecord` | `blocked-by` | `blocked_by` | The ticket ids that block the item |
| `BoardRecord` | `milestone` | `milestone` | The milestone of the item, when the tool has milestones |
| `BoardRegister` | `url` | `url` | The address of the board |
| `BoardRegister` | `items` | `items` | The items, one per roadmap id |

`BoardRegister.replaced(record)` builds a new register in which the record with the same roadmap id takes the place of
the registered item, in the same position. A register with no item of that id comes back equal. The refresh of the
board ([`board/creation/`](../../../module/board/board/creation/creation.py)) uses it to update one item, so the file
keeps the order of the roadmap and the item keeps its tool id and its address. The result is validated, so a duplicate
id is still refused.

Their exceptions are in [`record/exception/`](record/exception/board_record_exceptions.py), with the base
`SEInvalidBoardRecordException`, and in [`register/exception/`](register/exception/board_register_exceptions.py), with
the base `SEInvalidBoardRegisterException`. A register refuses a duplicate roadmap id (`SEBoardRegisterDuplicateItem`)
and an item without a tool id (`SEBoardRegisterItemWithoutToolId`).

### The board screen models

The `view/` models are what `hscaffold board` prints and what its `--json` option writes (UC-F6-03, S-F6-01). They are
built by the flow of [`module/board/view/`](../../../module/board/view/README.md) and printed by the terminal view of
[`core/terminal/output/view/board/`](../../../core/terminal/output/view/board/board.py). Each is a frozen model that
forbids unknown keys, and each has the kebab-case aliases of its fields, so the JSON is kebab-case.

```mermaid
classDiagram
    class BoardScreen {
        +str project
        +Optional~str~ tool
        +BoardDataSource source
        +Optional~int~ data_age_s
        +bool tool_unread
        +List~BoardPhaseBlock~ phases
        +List~str~ warnings
        +List~str~ advice
    }
    class BoardPhaseBlock {
        +str roadmap_id
        +str title
        +List~BoardTicketLine~ tickets
    }
    class BoardTicketLine {
        +str roadmap_id
        +str title
        +TicketState state
        +Optional~str~ assignee
        +List~str~ blocked_by
        +BoardLink link
    }
    class BoardLink {
        +Optional~str~ worktree
        +Optional~str~ branch
        +Optional~int~ pull_request
        +PullRequestCell cell
        +int checks_failed
    }
    BoardScreen "1" *-- "many" BoardPhaseBlock
    BoardPhaseBlock "1" *-- "many" BoardTicketLine
    BoardTicketLine "1" *-- "1" BoardLink
```

- [`BoardScreen`](view/screen/screen.py) is the whole screen. Its `source` is a `BoardDataSource`: `cache`, `files` or
  `live`. `data-age-s` is the age of the cached columns, and `tool-unread` is set when `--sync` could not read the tool.
  Its `advice` holds at most three lines (`ADVICE_MAX`).
- [`BoardPhaseBlock`](view/phase/phase.py) is one phase of the roadmap, with its tickets in order.
- [`BoardTicketLine`](view/ticket/ticket.py) is one ticket, in the column of its `state` (a `TicketState` of the
  project-management adapter, such as `in-review`).
- [`BoardLink`](view/link/link.py) is the worktree, branch and pull request of a ticket. Its `cell` is a
  `PullRequestCell`: `found`, `none`, `plain-git` or `unknown`. A `found` cell must come with a pull request, the other
  cells must not, and `plain-git` must come with a branch (`SEBoardLinkCellMismatch`).
- The enums are in [`view/enums.py`](view/enums.py): `BoardDataSource` and `PullRequestCell`.

**The reading results.** The readers of the board flow return two models, so that no public method hands back a raw
dictionary or a mapping:

- [`BoardStates`](view/state/state.py) is the column of each ticket of the board, in the order of the records. Its
  `entries` are [`StateEntry`](view/state/entry/entry.py) models, one `roadmap_id` and one `state` (a `TicketState`)
  each. A second entry for the same ticket is refused (`SEBoardStatesDuplicateTicket`). `state_of` gives the state of a
  ticket, or `None` when it has no entry, and `ticket_ids` gives the ids in their order.
- [`LinkReading`](view/link/reading/reading.py) is the links read for the board, with the warnings of that reading. Its
  `entries` are [`LinkEntry`](view/link/reading/entry/entry.py) models, one `roadmap_id` and one `link` (a `BoardLink`)
  each, and a second entry for the same ticket is refused (`SELinkReadingDuplicateTicket`). `link_of` gives the link of
  a ticket, or an empty `BoardLink` when it has no entry. Each warning is stripped, and an empty one is refused.

> [!NOTE]
> No public method of `view/` returns a `Dict` or a `Mapping`, nor a tuple that holds one. The screen builder reads
> `BoardStates` and `LinkReading` through their methods only.

**The `--json` document.** `BoardView` writes the screen with `model_dump(mode="json", by_alias=True)`, sorted by key and
indented by two spaces. A short document, with one phase and one ticket, looks like this:

```json
{
  "advice": [],
  "data-age-s": null,
  "phases": [
    {
      "roadmap-id": "P6",
      "tickets": [
        {
          "assignee": null,
          "blocked-by": [],
          "link": {
            "branch": null,
            "cell": "none",
            "checks-failed": 0,
            "pull-request": null,
            "worktree": null
          },
          "roadmap-id": "T6.03",
          "state": "backlog",
          "title": "The board in the terminal"
        }
      ],
      "title": "Board, GitFlow and release"
    }
  ],
  "project": "example",
  "source": "files",
  "tool": null,
  "tool-unread": false,
  "warnings": []
}
```

> [!NOTE]
> The models never log and never read a file: they raise their `SE` exception when a value is not valid. The classes
> that build them are in [`module/board/view/`](../../../module/board/view/README.md).

### The release definitions

A release definition is one planned release of the roadmap: its version, the step of the roadmap that reaches it and its
artefacts ([E-F6-05](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md)).
Three models hold it, each for one stage of reading the releases page:

- [`ReleaseRow`](release/definition/row/row.py) is one raw row of the table, its cells as written. It checks the line, an
  integer from 1 that is not a bool, and keeps each other cell as a stripped string, empty when missing.
- [`ReleaseDefinition`](release/definition/definition.py) is one valid release. It checks each field, then the step against
  its kind.
- [`ReleaseStatus`](release/definition/status/status.py) pairs a definition with its state and the tickets left before it
  is reached.

```mermaid
classDiagram
    class ReleaseRow {
        +int line
        +str version
        +str name
        +str reached_when
        +str artefacts
    }
    class ReleaseDefinition {
        +str version
        +str name
        +ReleaseStepKind step_kind
        +List~str~ step
        +List~str~ artefacts
        +int line
        +str tag
    }
    class ReleaseStatus {
        +ReleaseDefinition definition
        +ReleaseDefinitionState state
        +List~str~ left
    }
    class ReleaseStepKind {
        <<enumeration>>
        epic
        phase
        tickets
    }
    class ReleaseDefinitionState {
        <<enumeration>>
        pending
        reached
        released
    }
    ReleaseStatus "1" *-- "1" ReleaseDefinition
    ReleaseDefinition --> ReleaseStepKind
    ReleaseStatus --> ReleaseDefinitionState
```

The checks of a `ReleaseDefinition`:

| Field | Rule | Refused with |
| --- | --- | --- |
| `version` | `x.y.z`, stripped. Its `tag` property is `v` followed by it | `SEReleaseDefinitionInvalidVersion` |
| `name` | A non-empty string, stripped | `SEReleaseDefinitionInvalidName` |
| `step_kind` | `epic`, `phase` or `tickets`, the exact values of `ReleaseStepKind` | `SEReleaseDefinitionInvalidStepKind` |
| `step` | A non-empty list of distinct ids: `P<n>` for a phase, `E<n>.<m>` for an epic, `T<n>.<nn>` for a ticket | `SEReleaseDefinitionInvalidStep` |
| `step` with `step_kind` | A phase or epic step holds one id of its kind, a tickets step only ticket ids | `SEReleaseDefinitionMixedStep` |
| `artefacts` | A list of distinct non-empty names, stripped. Missing or `None` gives the empty list, which means every artefact declared | `SEReleaseDefinitionInvalidArtefacts` |
| `line` | An integer from 1, not a bool | `SEReleaseDefinitionInvalidLine` |

The model keeps the artefact names as written: it does not expand the words `all` and `none` of the page, whose constants
are `ALL` and `NONE`. A field missing from the mapping is given the value `None`, so that its own check refuses it.

**The state is computed, never stored.** `ReleaseDefinitionState` has five values:

| Value | Meaning | Set by |
| --- | --- | --- |
| `pending` | The step is not reached: its tickets left are listed in `left` | [`ReleaseStateReader`](../../../module/board/release/definition/state/state.py) |
| `reached` | The step holds tickets and none is left open | `ReleaseStateReader` |
| `released` | The tag `v<version>` exists | `ReleaseStateReader`, and the flow when it prints the end of a release |
| `failed` | The last release run failed before its tag | The flow, when it prints the end of a failed run; a failed release is `reached` again at the next listing |
| `releasing` | A release run is going on | Not set by any code yet |

`ReleaseStatus` refuses `left` for a release that is not pending (`SEReleaseStatusLeftMismatch`), and sorts the ticket ids of
`left` by phase, then by ticket number. `ReleaseChoice` treats a `failed` release as blocking the releases after it, as a
`reached` one is.

**The exceptions.** The errors of a definition are in [`release/definition/exception/`](release/definition/exception/release_definition_exceptions.py),
with the base `SEInvalidReleaseDefinitionException`. The errors of a row are in [`release/definition/row/exception/`](release/definition/row/exception/release_row_exceptions.py),
with the base `SEInvalidReleaseRowException`, and those of a status in [`release/definition/status/exception/`](release/definition/status/exception/release_status_exceptions.py),
with the base `SEInvalidReleaseStatusException`.

### The artefact file

Each built file of a release's artefact is an `ArtefactFile`: the name of its artefact, its relative POSIX path and its
SHA-256 digest in lower case ([REQ-T02-07](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md),
[BR-F6-11](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)).
The model is frozen and forbids unknown keys, as the other models of the folder. Its validators:

- `artefact` is a non-empty string, stripped, or `SEArtefactFileInvalidArtefact` is raised;
- `path` is a relative POSIX path of a file, never the root, or `SEArtefactFileInvalidPath` is raised;
- `sha256` is 64 hexadecimal characters, stored in lower case, or `SEArtefactFileInvalidSha256` is raised.

The checksum step, [`ArtefactChecksums`](../../../module/board/release/artefact/checksum/checksum.py), builds one
`ArtefactFile` per built file and writes it as one line of `sha256sums.txt`. The errors are in
[`release/artefact/file/exception/`](release/artefact/file/exception/artefact_file_exceptions.py).

### The release record and its artefacts

A release run writes one `ReleaseRecord` ([`release/record/record.py`](release/record/record.py)), which holds the version,
the verdict, the suites and its `artefacts`: a list of `ReleaseArtefactRecord`, each
built file of a release's artefacts, kept once per file ([E-F6-03](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md),
[BR-F6-11](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)).

```mermaid
classDiagram
    class ReleaseRecord {
        +str version
        +ReleaseOutcome verdict
        +List~ReleaseArtefactRecord~ artefacts
    }
    class ReleaseArtefactRecord {
        +str name
        +ArtefactKind kind
        +str file
        +str sha256
        +Optional~str~ publish_to
        +Optional~str~ address
        +ArtefactState state
    }
    class ArtefactState {
        <<enumeration>>
        attached
        built
        failed
        published
    }
    class PublicationDecision {
        <<enumeration>>
        publish
        refuse
        skip
    }
    ReleaseRecord "1" *-- "0..*" ReleaseArtefactRecord
    ReleaseArtefactRecord --> ArtefactState
```

- **`ReleaseArtefactRecord`** is frozen and forbids unknown keys. `name` is the artefact's name, `kind` an `ArtefactKind`
  (`archive`, `binary`, `image` or `package`, from the configuration model), `file` the relative POSIX path of the built
  file and `sha256` its digest in lower case. `publish_to` is where the artefact is published, when it is, and `address` is
  where the file is attached or published. `state` is `built` when the record is made, then `attached`, `published` or
  `failed` as the release's host job updates it. A missing `state` is `built`.
- **Its checks** are one validator per field: a non-empty `name`, an `ArtefactKind` `kind`, a relative `file`, a 64
  character `sha256`, a `publish_to` and an `address` that are `None` or non-empty, and an `ArtefactState` `state`. They raise
  the errors of [`release/artefact/record/exception/`](release/artefact/record/exception/release_artefact_record_exceptions.py),
  under `SEInvalidReleaseArtefactRecordException`.
- **`ReleaseRecord.artefacts`** is empty when none is built, and its validator refuses a value that holds an item which is not
  an artefact record. Its own check requires the files of the artefacts to be distinct.
- **`PublicationDecision`** is what the publication of a built file decides: `publish` when no file is published under its
  name, `skip` when it is published with the same checksum, and `refuse` when another checksum is published under it. These
  are the values of [`ArtefactPublication.decide`](../../../module/board/release/publish/publish.py).

### The activity models

The `activity/` models are what `hscaffold board --team` prints and what its `--json` option writes (UC-F9-07,
S-F9-01). They are built by the flow of [`module/board/activity/`](../../../module/board/README.md) and printed
by [`core/terminal/output/view/activity/`](../../../core/terminal/output/view/activity/activity.py). They are frozen
Pydantic models, with the kebab-case aliases of their fields, so the JSON has dashes, and they refuse unknown keys:

| Model | JSON keys | Holds |
| --- | --- | --- |
| `ActivityScreen` | `project`, `tool`, `source`, `data-age-s`, `tool-unread`, `host-unread`, `people`, `unknown`, `approvals`, `may-start`, `warnings` | The whole screen: the data's source and age, whether the tool or the host could not be read, and the four lists below |
| `ActivityPersonBlock` | `person-id`, `name`, `roles`, `tickets` | One active person of the team, with the tickets they hold, in board order |
| `ActivityTicketLine` | `roadmap-id`, `title`, `state`, `claim-age-s`, `idle-left-s`, `link` | One claimed ticket: its column, the whole seconds since the claim, and the seconds left before an idle release, when it shows one |
| `ActivityUnknownLine` | `account`, `ticket` | A claim held by an account that is no active person, with its ticket |
| `ActivityApprovalLine` | `kind`, `ticket`, `author`, `roles`, `people` | A plan or push that waits for an approval, the person whose claim it is, and who may give it |

- **Who may approve.** `kind` is an `ApprovalKind` (`plan` or `push`). `roles` are the roles that approve that kind in
  `team.approvers`, and `people` the ids of the active people who hold one of them (BR-F9-02).
- **Idle time.** `idle-left-s` is `null` for a claim that cannot go idle, and `ActivityTicketLine` exposes `idle`, true
  when the time left is shown (BR-F9-07).
- **Read only.** No model of this group is written to a tracked file. They are the answer of a read.

### The pull request watch

`PullRequestWatch` is the record of one open pull request, and `WatchTable` the list of them after one reading. A watch
holds its comments as `WatchedComment` records, and its fix round as `FixRound`. The classifier's answer is a
`CommentClassification` that a comment takes its verdict and reason from. `BoardWatchCatalog` holds the data the
bounds read.

```mermaid
classDiagram
    direction LR
    class PullRequestWatch {
        +int number
        +str url
        +Optional~str~ ticket
        +CheckState checks
        +ReviewState review
        +MergeStatus merge
        +List~WatchedComment~ comments
        +Optional~FixRound~ round
        +datetime read_at
    }
    class WatchedComment {
        +str id
        +str author
        +bool allowed
        +str body_sha
        +Optional~CommentVerdict~ verdict
        +CommentOutcome outcome
        +Optional~str~ fix_sha
    }
    class FixRound {
        +str id
        +List~str~ comments
        +RoundGate gate
        +Optional~str~ reason
        +Optional~str~ qa_run
    }
    class WatchTable {
        +List~PullRequestWatch~ watches
        +List~int~ closed
        +List~str~ set_aside
        +List~str~ held
        +bool reachable
    }
    class CommentClassification {
        +ClassifierVerdict verdict
        +ClassifierReason reason
    }
    class BoardWatchCatalog {
        +str own_marker
        +List~str~ protected_paths
        +List~str~ protected_names
        +List~str~ reserved_words
        +WatchReasonTexts reasons
    }
    PullRequestWatch "1" *-- "many" WatchedComment : comments
    PullRequestWatch "1" o-- "0..1" FixRound : round
    WatchTable "1" o-- "many" PullRequestWatch : watches
    CommentClassification ..> WatchedComment : gives verdict and reason
    class WatchReasonTexts {
        +str choice
        +str draft
        +str pending
        +str question
        +str no_ticket
    }
    BoardWatchCatalog *-- WatchReasonTexts : reasons
    BoardWatchCatalog ..> WatchedComment : judges with
```

- **Enums.** `CommentVerdict` is `simple`, `not-simple`, `not-allowed` or `own`; `CommentOutcome` is `pending`,
  `planned`, `fixed`, `pushed`, `answered`, `declined` or `reported`; `MergeStatus` names what holds a pull request, or
  `will-merge`; `RoundGate` is the gate of a round. `ClassifierVerdict` and `ClassifierReason` are the classifier's own
  answer, and `WatchReason` is the reason of a verdict or a hold.
- **Read only.** A watch is written to the untracked watch folder by the round, never to a tracked file, and no model of
  this group calls the host.

### The scheduled babysit task

`BoardScheduleCatalog` holds the data of the scheduled babysit task: its kebab-case `task_name`, its one-line `prompt`,
its `schedule`, the permission prompts its first run asks (`permissions`), the commands the person may always allow
(`always_allow`, where the whole `hscaffold` command is refused and a wildcard is too wide), and the `cloud_reason`
why a cloud run is refused (REQ-T13-12). `ScheduleGuide` is the guide of one app: the adapter `tool`, the app's
`display_name` and `scheduler`, its `steps`, the `folder` of the task, and the same task data. The guide is what the
`board-schedule` skill shows the person, so the engine never writes a scheduler's file.

```mermaid
classDiagram
    class BoardScheduleCatalog {
        +str task_name
        +str prompt
        +str schedule
        +List~str~ permissions
        +List~str~ always_allow
        +str cloud_reason
    }
    class ScheduleGuide {
        +str tool
        +str display_name
        +str scheduler
        +List~str~ steps
        +str folder
    }
    ScheduleGuide --> BoardScheduleCatalog : shows its task
```

The models refuse what the vendors would not accept: a task name that is not kebab-case, a prompt over one line, and
an always-allowed command that is the whole `hscaffold` command or ends with a wildcard. Each error names its field,
as the other board models do.

### The gate answers and the fix diff
A fix round stops at three gates of the person's (UC-F6-09): the plan, the code review and the push. The babysitting
round asks the person at each gate, in one answer for all the pull requests or one by one, and each answer is a
`GateAnswer`: the number of the pull request and a `GateDecision`. `FixDiff` is the size of the diff a round builds,
measured before the QA fleet runs, so that bound 5 of [BR-F6-08](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md)
can drop a fix past the line bound.
    direction LR
    class GateAnswer {
        +int number
        +GateDecision decision
    class GateDecision {
        <<enumeration>>
        approved
        declined
        waiting
    class FixDiff {
        +List~str~ files
        +int lines
        +int file_count
    class FixRound {
        +RoundGate gate
    GateAnswer ..> GateDecision : decides with
    FixRound ..> GateAnswer : answered at its gate
    FixDiff ..> FixRound : measures the fix of
- **Decisions are three.** `GateDecision` is `approved`, `declined` or `waiting`: `waiting` is what the person has not
  decided yet, and no decision is ever given by an agent.
- **Numbers start at one.** `GateAnswer` refuses a pull request number below `NUMBER_MIN`, a boolean, and any other
  decision than the three members.
- **Paths are normalised.** `FixDiff` keeps the paths with forward slashes, stripped and each once, in their order, and
  counts the lines added plus removed; a negative count is refused.
## 🕸️ Code graph

![graphify graph of this folder](.graphify/graph.svg)

The graph draws the models, their enums and their links. A node is a class or a function, and an edge a reference. The
most connected nodes are the ones the rest of the code depends on, as the command prints them.

The command that redraws it: `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/board`.

## 📁 Structure

```text
board/
├── .graphify/         # The graph of this folder
├── activity/          # Who works on what, the models of board --team
│   ├── approval/      # ActivityApprovalLine: a plan or push waiting for an approval
│   ├── person/        # ActivityPersonBlock: one active person and the tickets they hold
│   ├── screen/        # ActivityScreen: the whole team screen, with its exceptions
│   ├── ticket/        # ActivityTicketLine: one claimed ticket on the team screen
│   └── unknown/       # ActivityUnknownLine: a claim held by an account that is nobody's
├── branch/            # The branch verdicts, one entity per folder
│   ├── reference/     # BranchReference: a branch name and the hash of its commit
│   ├── report/        # BranchReport: the verdicts of one survey
│   ├── worktree/      # BranchWorktree: a branch and the folder of its worktree
│   │   ├── exception/ # The SEBranchReport errors
│   │   └── report.py  # The report model
│   ├── verdict/       # BranchVerdict: the verdict of one branch
│   │   ├── exception/ # The SEBranchVerdict errors, the action rule among them
│   │   └── verdict.py # The verdict model
│   └── enums.py       # BranchAction, BranchLocation, BranchReason, BranchVerdictKind
├── cache/             # The untracked cache of the board, one entity per folder
│   ├── entry/         # CacheEntry: the column and closed flag of one item
│   │   ├── exception/ # The SECacheEntry errors
│   │   └── entry.py   # The entry model
│   ├── exception/     # The SEBoardCache errors
│   ├── pending/       # PendingMove: a move the board tool has not received yet
│   │   ├── exception/ # The SEPendingMove errors
│   │   └── pending.py # The pending move model
│   └── cache.py       # BoardCache: the cache file of the clone
├── claim/             # The claims of tickets, one entity per folder
│   ├── conflict/      # ClaimConflict: the screen of a refused claim
│   │   ├── exception/ # The SEClaimConflict errors
│   │   └── conflict.py # The conflict model
│   ├── record/        # ClaimRecord: the claim of one ticket
│   │   ├── exception/ # The SEClaimRecord errors
│   │   └── record.py  # The record model
│   ├── register/      # ClaimRegister: the untracked claims file, one claim per ticket
│   │   ├── exception/ # The SEClaimRegister errors
│   │   └── register.py # The register model
│   └── enums.py       # ClaimReleaseReason, ClaimVerification
├── issue/             # The customer issues, one entity per folder
│   ├── filed/         # FiledCustomerIssue: one issue filed on the host
│   │   ├── exception/ # The SEFiledCustomerIssue errors
│   │   └── filed.py   # The filed issue model
│   ├── label/         # IssueLabels: the kind labels and the approval label
│   │   ├── exception/ # The SEIssueLabels errors
│   │   └── label.py   # The labels model
│   ├── report/        # IssueFormReport: what rendering the issue forms gave
│   │   ├── exception/ # The SEIssueFormReport errors
│   │   └── report.py  # The report model
│   └── enums.py       # CustomerIssueKind
├── record/            # BoardRecord: one item of the board, as it is recorded
│   ├── exception/     # The SEBoardRecord errors
│   └── record.py      # The record model
├── register/          # BoardRegister: the tracked file .hscaffold/board.json
│   ├── exception/     # The SEBoardRegister errors
│   └── register.py    # The register model
├── release/           # The release, one entity per folder
│   ├── change/        # ReleaseChange: one change a release carries
│   │   ├── exception/ # The SEReleaseChange errors
│   │   └── change.py  # The change model
│   ├── record/        # ReleaseRecord: one release, with its suites and documents
│   │   ├── exception/ # The SEReleaseRecord errors
│   │   └── record.py  # The record model
│   ├── suite/         # SuiteResult: the result of one test suite
│   │   ├── exception/ # The SESuiteResult errors
│   │   └── suite.py   # The suite model
│   ├── artefact/      # The release's artefacts, one entity per folder
│   │   └── file/      # ArtefactFile: one built file, with its SHA-256 checksum
│   │       └── exception/ # The SEArtefactFile errors
│   ├── definition/    # ReleaseDefinition: one valid release of the releases page
│   │   ├── exception/ # The SEReleaseDefinition errors
│   │   ├── row/       # ReleaseRow: one raw row of the releases table
│   │   │   ├── exception/ # The SEReleaseRow errors
│   │   │   └── row.py     # The row model
│   │   ├── status/    # ReleaseStatus: one release with its state and the tickets left
│   │   │   ├── exception/ # The SEReleaseStatus errors
│   │   │   └── status.py  # The status model
│   │   ├── definition.py # The definition model
│   │   └── enums.py   # ReleaseDefinitionState, ReleaseStepKind
│   └── enums.py       # ChangeKind, ReleaseOutcome, ReleaseState
├── move/              # The outcome of a card move and the steps that move it
│   └── enums.py       # BoardMoveOutcome, TicketStep
├── view/              # The board screen, as the terminal and the --json option print it
│   ├── link/          # BoardLink: the worktree, branch and pull request of a ticket
│   │   ├── exception/ # The SEBoardLink errors
│   │   └── link.py    # The link model
│   ├── link/reading/  # LinkReading: the links of the board, with its warnings
│   │   ├── entry/     # LinkEntry: the link of one ticket
│   │   └── exception/ # The SEBoardLinkReading errors
│   ├── phase/         # BoardPhaseBlock: one phase of the roadmap and its tickets
│   │   ├── exception/ # The SEBoardPhaseBlock errors
│   │   └── phase.py   # The phase model
│   ├── state/         # BoardStates: the column of each ticket of the board
│   │   ├── entry/     # StateEntry: the column of one ticket
│   │   └── exception/ # The SEBoardStates errors
│   ├── screen/        # BoardScreen: the whole board screen
│   │   ├── exception/ # The SEBoardScreen errors
│   │   └── screen.py  # The screen model
│   ├── ticket/        # BoardTicketLine: one ticket of the screen
│   │   ├── exception/ # The SEBoardTicketLine errors
│   │   └── ticket.py  # The ticket model
│   └── enums.py       # BoardDataSource, PullRequestCell
├── watch/             # The pull request watch: its models, one entity per folder
│   ├── answer/        # GateAnswer: the person's answer at one gate of a fix round
│   │   ├── exception/ # The SEGateAnswer errors
│   │   └── answer.py  # The answer model
│   ├── catalog/       # BoardWatchCatalog: the data of the watch, with its enums
│   │   ├── exception/ # The SEBoardWatchCatalog errors
│   │   ├── catalog.py # The catalogue model
│   │   └── enums.py   # WatchReason
│   ├── classification/ # CommentClassification: the classifier's typed answer
│   │   ├── exception/ # The SECommentClassification errors
│   │   ├── classification.py # The classification model
│   │   └── enums.py   # ClassifierReason, ClassifierVerdict
│   ├── comment/       # WatchedComment: one comment of a watched pull request, without its body
│   │   ├── exception/ # The SEWatchedComment errors
│   │   └── comment.py # The comment model
│   ├── diff/          # FixDiff: the size of the diff of a fix round
│   │   ├── exception/ # The SEFixDiff errors
│   │   └── diff.py    # The diff model
│   ├── exception/     # The SEPullRequestWatch errors
│   ├── round/         # FixRound: one round of fixes and its gate
│   │   ├── exception/ # The SEFixRound errors
│   │   └── round.py   # The round model
│   ├── table/         # WatchTable: the watched pull requests after one reading
│   │   ├── exception/ # The SEWatchTable errors
│   │   └── table.py   # The table model
│   ├── enums.py       # CommentOutcome, CommentVerdict, GateDecision, MergeStatus, RoundGate
│   └── watch.py       # PullRequestWatch: what the engine read of one open pull request
├── README.md          # This page
└── __init__.py        # The package
```

## 🧪 Testing

The tests of the folder are in `tests/model/module/board/`, one `Test<Model>` class per model, with `record/` and
`register/` beside `branch/` and `release/`. They run with:

```bash
uv run pytest tests/model/module/board -n 2
```

## 📖 Related documentation

- [E-F6-02, the branch verdict](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md)
  and [UC-F6-05, give each branch its verdict and prune](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md).
- [BR-F6-04, a branch is deleted only after a backup](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md).
- [REQ-T02-07, a language pack builds a release's artefacts](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md)
  and [BR-F6-11, every release produces its artefacts and its release note](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md).
- [E-F6-03, the release](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md) and
  [UC-F6-06, release a version](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md).
- [E-F6-05, the release definition](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md),
  [BR-F6-10, a release is optional and reached when its step is reached](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md)
  and [D62, optional releases defined in the roadmap](../../../../../docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md).
- [The module of the board](../../../module/board/README.md) and [the models of the modules](../../README.md).

<p align="center"><sub>Part of <a href="../../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
