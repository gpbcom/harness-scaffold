<p align="center">
  <h1 align="center">🧭 <code>model/adoption/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The models of <code>adopt</code></b>: the <b>rules</b> extracted from an existing project, each with the <b>sources</b>
  it comes from, the <b>scan</b> that finds what the project already uses, the <b>decisions</b> the person takes on each
  rule in the review and the <b>state</b> the steps share, each a
  <b>Pydantic model</b> that <b>refuses</b> a bad field and says <b>which field</b> is wrong and <b>what it must be</b>.
</p>

> [!NOTE]
> **Status:** the models `ExtractedRule` with its enums `ExtractedRuleOrigin` and `ExtractedRuleStatus`, `RuleSource` with
> `RuleSourceKind`, the scan models `ScanResult`, `FileFinding`, `HostFinding`, `LanguageFinding`, `ToolFinding` and
> `ScanGap` with `GapKind` and `ScanPart`, the review models `ReviewDecision` with `DecisionStatus`, `ReviewOutcome`,
> and the enums `ReviewAction` and `ReviewGroup`, the linter models `LinterOutcome` and `UnreadFile` with
> `UnreadFileReason` (T7.03), `AdoptState`, with its `not_read` list of the sources the extraction steps could not read,
> and the enum `AdoptStage` are written, with their exceptions. The instruction step's models `InstructionExtraction`
> and `InstructionGap`, with its enum `InstructionGapReason`, are written too. The import's models `ImportSource`,
> `ImportItem`, `ImportedChange`, `ImportReading`, `ImportMap` and `ImportPlan` (T7.11) are written too, with the stage
> `AdoptStage.IMPORTER` and the field `AdoptState.import_from`. The drawing's models `DraftCause`, `DraftOutcome`,
> `DraftFinding`, `DraftResult`, `DraftRecord` and `DraftEntry` (T7.10) are written too, with the stage
> `AdoptStage.DRAW`. The inference's models `InferenceConfig` (T7.05), `InferredConvention` and
> `ConventionEvidence` are written too, with the field `AdoptState.inference`, and `OwnerScreens` of the screen
> coverage. The installation's models are written too (T7.07): `AdoptOptions`, the options `--yes` and `--dry-run`
> ([`step/option/`](step/option/option.py)); `AdoptionReport`, with its enum `ReportOutcome` and its parts `ReportBackup`,
> `ReportCount`, `ReportDoctor` and `ReportScan` ([`report/`](report/report.py)); and `RenderedRuleFiles`, the rule files
> rendered and not yet written ([`install/rendering/`](install/rendering/rendering.py)). The steps that read the project, merge
> and review the rules and install the harness are not written here: their logic is in
> [`module/adoption/`](../../../module/adoption/README.md), and this folder holds only their data.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🧪 Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`hscaffold adopt` takes a project that already exists, reads what its people have already written down, and proposes a
harness that keeps those rules. This folder holds the data of that flow, one entity per folder, as the
[one class per entity](../../../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)
rule asks:

| Folder | Entity | Holds |
| --- | --- | --- |
| [`rule/`](rule/) | `ExtractedRule`, `ExtractedRuleOrigin`, `ExtractedRuleStatus` | One rule read from the project, its origin, its review status and its sources |
| [`rule/source/`](rule/source/) | `RuleSource`, `RuleSourceKind` | One file and line, one host setting or one piece of inferred evidence a rule comes from |
| [`rule/secret/`](rule/secret/) | `SecretText` | The checker that tells whether a text holds a credential, so that no secret reaches a rule |
| [`linter/file/`](linter/file/) | `UnreadFile`, `UnreadFileReason` | One configuration file the linter step found and did not read, and why |
| [`linter/outcome/`](linter/outcome/) | `LinterOutcome` | What the linter step extracted: its rules and the files it did not read |
| [`importer/`](importer/) | `ImportSource` | The kind of project `adopt --from` imports, BMAD or OpenSpec (T7.11) |
| [`importer/item/`](importer/item/) | `ImportItem` | One item a source states, with its source ID, its kind, its owner, its line and its reason when it is not imported |
| [`importer/change/`](importer/change/) | `ImportedChange` | One OpenSpec change read as a delta: its ADDED, MODIFIED and REMOVED requirements |
| [`importer/reading/`](importer/reading/) | `ImportReading` | What a source reader found, nothing decided: the items and the changes |
| [`importer/map/`](importer/map/) | `ImportMap` | The content of `.hscaffold/imports/<source>.json`: which page took each source ID |
| [`importer/plan/`](importer/plan/) | `ImportPlan` | What an import would do, decided and not yet written: create, replace, unchanged and not imported |
| [`review/`](review/) | `ReviewAction`, `ReviewGroup` | The actions the person takes on a rule, and the groups the rules are shown in |
| [`review/decision/`](review/decision/) | `ReviewDecision`, `DecisionStatus` | What the person decided about one rule, kept in the review file |
| [`review/outcome/`](review/outcome/) | `ReviewOutcome` | What the review gives: every rule after the review, the accepted ones and the count still waiting |
| [`screen/`](screen/) | `ScreenOrigin` | How a screen was found: by a link from a page, or from a route a language pack scanned |
| [`screen/answer/`](screen/answer/) | `DrawingAnswer` | The structured answer of the screen drawer, asked through the one-shot call: the page it drew, stripped (REQ-T06-20) |
| [`screen/found/`](screen/found/) | `FoundScreen` | One screen found in an existing application, Proposed until a person confirms it, with its route and its source |
| [`screen/miss/`](screen/miss/) | `ScreenMiss` | One screen or state that was not reached, with its account and its cause |
| [`screen/inventory/`](screen/inventory/) | `ScreenInventory` | The content of `screen-inventory.json`: the screens found and the misses |
| [`screen/draft/`](screen/draft/) | `DraftOutcome`, `DraftCause` | What the drawing of one screen specification did, and why a statement of a drawn page is a finding (T7.10) |
| [`screen/draft/result/`](screen/draft/result/) | `DraftResult` | The outcome of one screen of the drawing: its page, the statements that wait and its findings |
| [`screen/draft/finding/`](screen/draft/finding/) | `DraftFinding` | One statement of a drawn page that cannot be accepted as it is, with its line and its cause |
| [`screen/draft/record/`](screen/draft/record/) | `DraftRecord` | The content of `screen-drawing.json`: one entry per screen the drawing wrote |
| [`screen/draft/record/entry/`](screen/draft/record/entry/) | `DraftEntry` | What the drawing remembers about one screen specification it wrote: its interface, route, page, digest and whether it is a skeleton |
| [`screen/owner/`](screen/owner/) | `OwnerScreens` | The screen items of one owner, a feature, a ticket or unowned, sorted by file and line |
| [`capture/`](capture/) | `ApplicationShotOutcome` | What one run did with one shot of a running application: taken, unchanged, failed, not reached, refused or not captured (T7.09) |
| [`capture/target/`](capture/target/) | `ApplicationTarget` | One screen of a running application to reach, with its route, state, test account and interface |
| [`capture/shot/`](capture/shot/) | `ApplicationShot` | One PNG to take of a running application, with its path, device, theme and sources digest |
| [`capture/result/`](capture/result/) | `ApplicationShotResult` | What the run did with one shot: its outcome, and its cause when no new PNG is written |
| [`scan/`](scan/) | `ScanGap`, `GapKind`, `ScanPart` | The parts of the project the scan could not read or did not scan |
| [`scan/result/`](scan/result/) | `ScanResult` | Everything one scan found in one project |
| [`scan/file/`](scan/file/) | `FileFinding` | One file or folder the scan found |
| [`scan/host/`](scan/host/) | `HostFinding` | The Git host the scan found, or plain Git with no remote |
| [`scan/language/`](scan/language/) | `LanguageFinding` | One language the scan found, with its folders and its package manager |
| [`scan/tool/`](scan/tool/) | `ToolFinding` | One AI tool the scan found, with the files that show it |
| [`inference/config/`](inference/config/) | `InferenceConfig` | The settings of the inference: whether it runs, the AI tool that runs it and its timeout (T7.05) |
| [`inference/convention/`](inference/convention/) | `InferredConvention` | One convention an agent infers from the code, with its reason and the evidence that shows it (T7.05) |
| [`inference/convention/evidence/`](inference/convention/evidence/) | `ConventionEvidence` | One file and line that show an inferred convention |
| [`inference/answer/`](inference/answer/) | `InferenceAnswer` | The structured answer of the convention analyst, asked through the one-shot call (REQ-T06-20) |
| [`inference/digest/`](inference/digest/) | `FileDigest` | The digest of one file of the project, which the throwaway area of the orchestrator takes before and after a run |
| [`instruction/gap/`](instruction/gap/) | `InstructionGap`, `InstructionGapReason` | One instruction file not read, or one include not followed, with its reason |
| [`instruction/extraction/`](instruction/extraction/) | `InstructionExtraction` | What the instruction step found: the files read, the rules, the context and the gaps |
| [`state/`](state/) | `AdoptState` | What the steps of `adopt` share while they run, and the sources they could not read |
| [`step/`](step/) | `AdoptStage` | The steps of `adopt`, in the order of the flow, including `SCREEN` for the screen step (T7.08), `CAPTURE` for the capture step (T7.09) and `DRAW` for the draw step (T7.10) |

The enums are in each folder's `enums.py`: `ExtractedRuleOrigin` and `ExtractedRuleStatus` in
[`rule/enums.py`](rule/enums.py), `RuleSourceKind` in [`rule/source/enums.py`](rule/source/enums.py), `ReviewAction` and
`ReviewGroup` in [`review/enums.py`](review/enums.py), `DecisionStatus` in [`review/decision/enums.py`](review/decision/enums.py),
`UnreadFileReason` in [`linter/file/enums.py`](linter/file/enums.py), `GapKind` and `ScanPart` in
[`scan/enums.py`](scan/enums.py), `InstructionGapReason` in [`instruction/gap/enums.py`](instruction/gap/enums.py), `ApplicationShotOutcome` in [`capture/enums.py`](capture/enums.py), and
`DraftOutcome` and `DraftCause` in [`screen/draft/enums.py`](screen/draft/enums.py), and `AdoptStage` in
[`step/enums.py`](step/enums.py). The models deliver the following specifications:

| Delivers | Specification |
| --- | --- |
| An extracted rule, with its origin, its status and its sources | [E-F2-01](../../../../../docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md) |
| A rule source: one file and line, one host setting, or inferred evidence | [E-F2-02](../../../../../docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md) |
| The review of the proposed rules: the actions, the decisions and the outcome | [UC-F2-06](../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md) |
| The steps of the flow of an existing project, from the scan to the installation | [FL-F2-01](../../../../../docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md) |
| The screen specification drawn for each screen, its outcome, its findings and the record of what was written | [UC-F10-08](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md) |
| The sources the extraction could not read, with the reason and the token to give, listed in the report | [UC-F2-04](../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md) |
| The adoption report, which lists the sources that could not be read | [E-F2-03](../../../../../docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md) |

## 💼 Business logic

- **Every rule says where it comes from.** An `ExtractedRule` has at least one `RuleSource`, and each source names a file
  and its lines, a host setting or inferred evidence, so that the person can check the rule against the project
  ([BR-F2-02](../../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)).
- **One rule, all its sources.** The same rule read from several places is one `ExtractedRule` that lists all of them
  ([BR-F2-05](../../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)).
- **The review status is kept on the rule.** An `ExtractedRule` carries one of the statuses `extracted`, `proposed`,
  `confirmed`, `edited` and `rejected`, so that an inferred convention can be shown as proposed until the person confirms
  it ([BR-F2-03](../../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md)).
  This folder stores the status; the review of [`module/adoption/`](../../../module/adoption/README.md) keeps an inferred
  rule proposed until a decision is made, and the inference that produces such rules comes with T7.05.
- **A rule is enforced only by a named tool.** A rule may be marked `enforced` only when it lists at least one enforcer,
  so a rule that no tool checks is not claimed as enforced
  ([BR-F2-04](../../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)).
- **A decision is one of three.** A `ReviewDecision` says that the person confirmed, edited or rejected a rule. An edited
  statement is stripped, is at most 200 characters, and is refused when it holds a secret.
- **An accepted rule was decided and is among the rules.** A `ReviewOutcome` accepts only rules that are `confirmed` or
  `edited`, and only rules of the review, so that nothing rejected or undecided reaches the installation.
- **A file that was not read is listed with its reason.** An `UnreadFile` names the file, the pack that found it, and
  why it was not read: `no-reader` when no reader of the pack reads it, `unparsable` when a reader cannot parse it. Its
  message names the file and, when there is one, the line, and it is refused when it holds a credential.
- **No secret reaches a rule or a log.** The statement, the original statement, the edited statement and the text fields of
  a source (its path, setting, excerpt, reader and tool) are refused when they hold something that looks like an access
  token.
- **The instruction step says what it could not read.** An `InstructionGap` gives the reason a file was not read
  (binary, not UTF-8, too large, unreadable, or an include that is missing or points outside the project), so that
  the view never presents a partial reading as a full one.
- **The scan says what it could not see.** A `ScanGap` names a part of the project the scan could not read
  (`not-read`) or did not look at (`not-scanned`), so that the report never presents a partial scan as a full one.
- **The extraction says what it could not read.** The sources the extraction steps could not read ([UC-F2-04](../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md)) are kept as `ScanGap` items in `AdoptState.not_read`, each with its reason and the token to give. The adoption report ([E-F2-03](../../../../../docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md)) lists them under `not-read`.

Rules: [D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) (Pydantic
models, no `@classmethod`, and the layers of `model/`).

## ⚙️ How it works

The models are plain data with validation. Each one is a Pydantic model that forbids unknown keys and reads and writes its
keys in kebab-case (D38), by their Python names too. Each field has a `mode="before"` validator that accepts the raw input,
checks it and raises its own `SE` exception. The enums are `StrEnum`s marked `@unique`.

```mermaid
classDiagram
    direction LR
    class ExtractedRule {
        +str id
        +str statement
        +Optional~str~ original_statement
        +ExtractedRuleOrigin origin
        +ExtractedRuleStatus status
        +List~RuleSource~ sources
        +List~str~ enforcers
        +bool enforced
        +List~str~ conflicts_with
    }
    class RuleSource {
        +RuleSourceKind kind
        +str path
        +Optional~int~ line_start
        +Optional~int~ line_end
        +Optional~str~ setting
        +Optional~str~ excerpt
        +str read_by
    }
    class ReviewDecision {
        +str id
        +str statement
        +DecisionStatus status
        +Optional~str~ edited_statement
        +Optional~str~ decided_by
    }
    class ReviewOutcome {
        +List~ExtractedRule~ rules
        +List~ExtractedRule~ accepted
        +int waiting_items
        +bool cancelled
    }
    class ReviewAction {
        <<enumeration>>
        CONFIRM
        CONFIRM_GROUP
        DETAILS
        EDIT
        QUIT
        REJECT
        SKIP
        SUMMARY
    }
    class ReviewGroup {
        <<enumeration>>
        AI_TOOL
        INFERRED
        LINTER
        PIPELINE
    }
    class ScanResult {
        +Path root
        +float duration_s
        +List~LanguageFinding~ languages
        +Optional~HostFinding~ host
        +List~FileFinding~ ci_files
        +List~FileFinding~ hooks
        +List~FileFinding~ code_owners
        +List~ToolFinding~ ai_tools
        +List~str~ specifications
        +List~str~ front_ends
        +List~ScanGap~ gaps
    }
    class FileFinding {
        +str path
        +int file_count
        +Optional~str~ found_by
    }
    class HostFinding {
        +Optional~str~ adapter_id
        +Optional~str~ remote
        +Optional~str~ address
    }
    class LanguageFinding {
        +str id
        +str name
        +List~str~ folders
        +Optional~str~ package_manager
    }
    class ToolFinding {
        +str id
        +str name
        +List~FileFinding~ files
    }
    class ScanGap {
        +GapKind kind
        +ScanPart part
        +str subject
        +str reason
    }
    class AdoptState {
        +Path root
        +Optional~ScanResult~ scan
        +List~ExtractedRule~ rules
        +List~ScanGap~ not_read
    }
    class LinterOutcome {
        +List~ExtractedRule~ rules
        +List~UnreadFile~ unread
    }
    class UnreadFile {
        +str path
        +str read_by
        +UnreadFileReason reason
        +str message
    }
    class AdoptStage {
        <<enumeration>>
        SCAN
        INSTRUCTION
        LINTER
        PIPELINE
        INFERENCE
        MERGE
        REVIEW
        INSTALL
    }
    ExtractedRule --> RuleSource
    ReviewOutcome --> ExtractedRule
    ReviewDecision ..> ExtractedRule : decides by id
    ScanResult --> FileFinding
    ScanResult --> HostFinding
    ScanResult --> LanguageFinding
    ScanResult --> ToolFinding
    ScanResult --> ScanGap
    ToolFinding --> FileFinding
    AdoptState --> ScanResult
    AdoptState --> ExtractedRule
    AdoptState --> ScanGap
    LinterOutcome --> ExtractedRule
    LinterOutcome --> UnreadFile
    class InstructionGap {
        +str path
        +InstructionGapReason reason
        +Optional~str~ read_by
        +Optional~int~ line
        +Optional~str~ target
        +Optional~int~ size_bytes
    }
    class InstructionExtraction {
        +List~str~ files_read
        +List~ExtractedRule~ rules
        +List~RuleSource~ context
        +List~InstructionGap~ gaps
    }
    InstructionExtraction --> ExtractedRule
    InstructionExtraction --> RuleSource
    InstructionExtraction --> InstructionGap
```

The mechanism, in the order the flow runs:

1. **A source is read.** [`RuleSource`](rule/source/source.py) validates its `kind` (a `RuleSourceKind` or its value), its
   `path` (relative, `/`-separated), its `line_start` and `line_end` (the second at least the first, from `LINE_MIN`), its
   `excerpt` (at most `EXCERPT_LENGTH_MAX` characters), and the `read_by` id of the pack or adapter that read it. Its
   `validate_source` check across fields is run after the field validators.
2. **A rule is extracted.** [`ExtractedRule`](rule/rule.py) validates its `id` against `ID_PATTERN` (`AR-` and two digits or
   more), its `statement`, its `origin` and `status`, and its `sources`, which must hold at least one. Its `enforced` flag
   needs an enforcer, and its `conflicts_with` list may never name the rule itself. Before a statement or a source text
   field is kept, [`SecretText`](rule/secret/secret.py) checks it for the prefixes of the usual access tokens and for long
   runs of letters and digits that look like a credential.
3. **A decision is recorded.** [`ReviewDecision`](review/decision/decision.py) names a rule by its `id`, with the same
   `ID_PATTERN` as a rule, and carries the `DecisionStatus` the person chose. Its `edited_statement` is checked for its
   length (`EDITED_STATEMENT_LENGTH_MAX`) and for a secret, and `decided_by` names who decided. Each field has its own
   validator and raises its own error, so the review file names the field that is wrong.
4. **The review gives its outcome.** [`ReviewOutcome`](review/outcome/outcome.py) holds every rule after the review, the
   accepted ones, the count of rules still waiting (at least `WAITING_ITEMS_MIN`) and whether the person cancelled. Its
   `validate_outcome` check across fields refuses an accepted rule that is neither `confirmed` nor `edited`, or that is not
   among the rules. [`ReviewAction`](review/enums.py) is what the person does on a rule, and
   [`ReviewGroup`](review/enums.py) is the group a rule is shown in.
5. **The scan records what it finds.** [`FileFinding`](scan/file/file.py) names one file or folder, with a path ending in `/`
   for a folder, [`HostFinding`](scan/host/host.py) names the Git host from its remote, and
   [`LanguageFinding`](scan/language/language.py) names a language with its folders and package manager.
   [`ToolFinding`](scan/tool/tool.py) groups the `FileFinding`s of one AI tool, and at least one is required.
6. **The scan gathers its findings.** [`ScanResult`](scan/result/result.py) keeps the absolute root, the duration, and the
   findings of every kind, and [`ScanGap`](scan/gap/gap.py) records each part that was not read or not scanned, with its
   `ScanPart` and the subject. Its `is_empty` method tells whether nothing was found.
7. **The state is shared.** [`AdoptState`](state/state.py) holds the root of the project, the `ScanResult` once the scan has
   run (`None` before), the list of `ExtractedRule`s extracted so far, and the `not_read` list of `ScanGap`s, one for each
   source the extraction steps could not read. It validates on assignment, so a step that sets its result is checked at once.
8. **The stages are ordered.** [`AdoptStage`](step/enums.py) lists the steps of `adopt` in the order of FL-F2-01: scan,
   instruction, linter, pipeline, inference, merge, review and install. `SCREEN` (T7.08) is the stage of the screen step,
   which runs only with a graphical interface. `CAPTURE` (T7.09) follows it, for the screenshots of the running
   application. `DRAW` (T7.10) follows `CAPTURE`, since it draws from the screenshots.
**The screens are proposed.** [`FoundScreen`](screen/found/found.py) is one screen of an existing application, with its
   route, its `ScreenOrigin` and, when a language pack found it, its file and line. [`ScreenMiss`](screen/miss/miss.py)
   records a screen or state that was not reached, with its account and its cause. [`ScreenInventory`](screen/inventory/inventory.py)
   gathers both, and is written to `screen-inventory.json` with every screen Proposed until a person confirms it
   (UC-F10-06, BR-F10-05).

**The captures are described.** [`ApplicationTarget`](capture/target/target.py) is one screen to reach, with its
   `route`, its `state`, an optional `account` and its `interface`. [`ApplicationShot`](capture/shot/shot.py) is one
   PNG of it, with its `path`, `device`, `theme` and `sources` digest. [`ApplicationShotResult`](capture/result/result.py)
   is what the run did with it: its `outcome`, an `ApplicationShotOutcome` (`taken`, `unchanged`, `failed`,
   `not-reached`, `refused` or `not-captured`), and its `cause` when no new PNG is written. The rows the screenshots
   leave in the manifest are described in the [spec models](../spec/README.md) (UC-F10-07).

9. **The instruction step reports what it extracted.** [`InstructionExtraction`](instruction/extraction/extraction.py)
   holds the paths of the files read, the `ExtractedRule`s, the `RuleSource`s of the paragraphs that state no behaviour
   (its `context`) and the `InstructionGap`s. Each [`InstructionGap`](instruction/gap/gap.py) names one file not read or
   one include not followed, with its `InstructionGapReason` (`binary`, `encoding`, `missing-include`,
   `outside-project`, `too-large`, `unclaimed`, `unparsable` or `unreadable`), the adapter that found it, and, when it is an include,
   the line and the target as written. Its size is kept for a file too large to read, and it never holds the content of
   the file.
10. **The linter step reports what it read.** [`UnreadFile`](linter/file/file.py) validates its `path` (relative, with `/`),
   its `read_by` pack id, its `reason` (an `UnreadFileReason`, `no-reader` or `unparsable`) and its `message`, which is
   refused when it holds a secret. [`LinterOutcome`](linter/outcome/outcome.py) holds the `ExtractedRule`s the step
   extracted and the `UnreadFile`s it did not read, and checks each list in its own validator.

11. **The import reads and plans.** [`ImportItem`](importer/item/item.py) holds one source ID with its title, its statement
   (`text`), its `file` and `line`, and, once the planner has placed it, its `kind` and `owner`. Its `reason` is set only
   when the item is not imported. [`ImportReading`](importer/reading/reading.py) holds the items and the
   [`ImportedChange`](importer/change/change.py)s that a reader found, and [`ImportPlan`](importer/plan/plan.py) splits the
   items into `create`, `replace`, `unchanged` and `not_imported`, with the changes read as deltas. The planner,
   not the model, refuses a source ID used twice.
12. **The import map remembers the pages.** [`ImportMap`](importer/map/map.py) holds the `source`, the `aliases` (a source
   ID to its page ID, such as `FR3` to `BR-F1-04`), the `pages` (a page ID to its path, with `/`) and the `changes` of the
   last import. Its validator refuses an alias that names a page missing from `pages`.
13. **The state knows the import.** `AdoptState.import_from` is the [`ImportSource`](importer/enums.py) given by `--from`,
   or `None`. `AdoptStage.IMPORTER` is the last stage of the flow, run only with that source.
```mermaid
classDiagram
    direction LR
    class ImportReading {
        +ImportSource source
        +List~ImportItem~ items
        +List~ImportedChange~ changes
    }
    class ImportPlan {
        +ImportSource source
        +List~ImportItem~ create
        +List~ImportItem~ replace
        +List~ImportItem~ unchanged
        +List~ImportItem~ not_imported
        +List~ImportedChange~ changes
    }
    class ImportMap {
        +ImportSource source
        +Dict~str,str~ aliases
        +Dict~str,str~ pages
        +List~ImportedChange~ changes
    }
    class ImportItem {
        +str source_id
        +Optional~str~ kind
        +Optional~str~ owner
        +str title
        +str text
        +str file
        +int line
        +Optional~str~ reason
    }
    class ImportedChange {
        +str name
        +str file
        +List~str~ added
        +List~str~ modified
        +List~str~ removed
    }
    class ImportSource {
        <<enumeration>>
        BMAD
        OPENSPEC
    }
    ImportReading --> ImportItem
    ImportReading --> ImportedChange
    ImportPlan --> ImportItem
    ImportPlan --> ImportedChange
    ImportMap --> ImportedChange
    ImportReading --> ImportSource
```

Nothing in this folder logs: the models raise, and the step that runs the flow logs the outcome. The folder imports only
`hscaffold.model` and `hscaffold.core.exception`, as the layer rule of D37 requires. `SecretText` is a plain class with
no validator of its own: the validators of `ExtractedRule`, `RuleSource` and `ReviewDecision` call it.

**The drawing describes what it wrote.** [`DraftResult`](screen/draft/result/result.py) is the outcome of one screen:
   its `interface`, its `route`, its `outcome` (a `DraftOutcome`: `written`, `skeleton`, `proposal`, `unchanged`,
   `refused` or `unowned`), its `page` (a root-relative path, or `None`), its `waiting_items` (the statements still marked
   `(Proposed)`) and its `findings`. Each [`DraftFinding`](screen/draft/finding/finding.py) is one statement that cannot
   be accepted as it is, with its `line`, its `statement` and its `cause` (a `DraftCause`: `missing-source`, `no-mark`,
   `no-source`, `section` or `unknown-state`). [`DraftRecord`](screen/draft/record/record.py) is the content of
   `screen-drawing.json`, a `version` and one [`DraftEntry`](screen/draft/record/entry/entry.py) per interface and route,
   with its `page`, its `digest` and whether it is a `skeleton`. Its validator refuses two entries for one screen.

```mermaid
classDiagram
    direction LR
    class DraftResult {
        +str interface
        +str route
        +DraftOutcome outcome
        +str page
        +int waiting_items
        +List findings
    }
    class DraftFinding {
        +int line
        +str statement
        +DraftCause cause
    }
    class DraftRecord {
        +int version
        +List entries
    }
    class DraftEntry {
        +str interface
        +str route
        +str page
        +str digest
        +bool skeleton
    }
    DraftResult "1" o-- "*" DraftFinding
    DraftRecord "1" o-- "*" DraftEntry
```

**The report of an installation (T7.07).** [`AdoptionReport`](report/report.py) is the content of the report an
   installation writes, `report.md` for people and `report.json` for tools, both in `.hscaffold/adoption/`. It holds the
   `run_id` (the UTC start time), the start and finish times, the `project_root`, the `tool_version`, the `ReportOutcome`
   (`installed`, `partial`, `failed` or `unchanged`), the `ReportScan`, the extracted rules, the `ReportCount` of rules by
   status and by origin, the unenforced rule ids, the `ScanGap` list of parts not read, the `ReportBackup` list of the
   replaced files and their copies, the installed files, the `clashes` list of each name clash with its `ClashChoice` (`override`, `rename` or `replace`, from
   [`model/module/lifecycle/own/clash/`](../lifecycle/own/clash/)), the `team_owned` list of the files kept as the team's
   (`owner: team` in the manifest, [BR-F2-08](../../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md)),
   the `ReportDoctor` outcome and a `failure` message. Each backup
   is kept in `.hscaffold/adoption/backups/<run id>/`, and its `original` and `backup` paths are relative to the project.
   The report is validated on read and on write, and refuses a value that holds a secret.

```mermaid
classDiagram
    direction LR
    class AdoptionReport {
        +str run_id
        +datetime started_at
        +datetime finished_at
        +ReportOutcome outcome
        +List backups
        +List installed
        +ReportDoctor doctor
    }
    class ReportBackup {
        +str original
        +str backup
    }
    class ReportDoctor {
        +bool passed
        +int problems
        +int warnings
    }
    class ReportCount {
        +Dict by_status
        +Dict by_origin
    }
    class ReportScan {
        +List languages
        +str git_host
    }
    AdoptionReport "1" o-- "*" ReportBackup
    AdoptionReport "1" o-- "0..1" ReportDoctor
    AdoptionReport "1" o-- "1" ReportCount
    AdoptionReport "1" o-- "1" ReportScan
```

### The carry-over models (T9.80)

The carry-over of the open tickets of another harness ([UC-F2-10](../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md))
has its models in `ticket/`, one folder per model, each with its exceptions in its own `exception/` package:

| Model | Folder | Holds |
| --- | --- | --- |
| `CarriedTicket` | [`ticket/carried/`](ticket/carried/carried.py) | One open ticket of the other harness, as read: its id, source, stage, title, folder, task counts, card check, done check, pull request and whether an earlier run carried it |
| `CarriedTask` | [`ticket/task/`](ticket/task/task.py) | One task object of the other harness's plan, kept whole and in its order |
| `LiveRun` | [`ticket/live/`](ticket/live/live.py) | One live run of a ticket in the other harness, as BR-F2-09 needs it |
| `CarryPreview` | [`ticket/preview/`](ticket/preview/preview.py) | What the preview shows: the tickets not done, each with what was found, and the live runs. A done ticket is left out |
| `CarryReport` | [`ticket/report/`](ticket/report/report.py) | The outcome of one applied carry-over: the carried and skipped tickets, the backup folder and the duration |

Their enums are in [`ticket/enums.py`](ticket/enums.py), sorted by name as the file shape requires:

- `CardCheck`: what the board showed for a carried ticket (`found`, `missing`, `not-checked` or `several`).
- `DoneCheck`: whether a carried ticket is done, as the board and Git settled it (`done`, `open` or `not-checked`,
  TKT-23). A ticket that is done is left out of the preview.
- `CarrySource`: the harness a ticket is carried over from (`bootstrap` or `erp`).
- `CarryStage`: where an open ticket of the other harness stands, from `not-planned` to `pull-request`, as the state
  table of UC-F2-10 lists them.

Each model has an exception package, with its base `SEInvalid<Model>Exception` first:
`carried/exception/`, `live/exception/`, `preview/exception/`, `report/exception/` and `task/exception/`. A model
refuses a bad value with one of them, and never logs (D37).

```mermaid
classDiagram
    class CarriedTicket {
        +str ticket
        +CarrySource source
        +CarryStage stage
        +CardCheck card
        +DoneCheck done
        +bool carried
    }
    class CarriedTask
    class LiveRun
    class CarryPreview {
        +List tickets
        +List live_runs
    }
    class CarryReport {
        +List carried
        +List skipped
        +str backup_folder
        +int duration_ms
    }
    CarryPreview "1" o-- "*" CarriedTicket
    CarryPreview "1" o-- "*" LiveRun
    CarriedTicket "1" o-- "*" CarriedTask
    CarryReport ..> CarriedTicket : names
```

### Company answer

The adoption's state carries the `extends` answer of the company question (D61, [`REQ-T01-13`](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md)), so that the built
`harness.yaml` names the company it extends.

## 🕸️ Code graph

![Code graph of model/adoption](.graphify/graph.svg)

The graph draws every class and function of this folder as a node, grouped by community. A solid edge is a call or an
inheritance, and a dashed edge is a link the analysis infers. Among the most connected nodes are `ScanResult`,
`ExtractedRule`, `SEInvalidExtractedRuleException`, `SEInvalidScanResultException`, `RuleSource`, `ReviewDecision`,
`ReviewOutcome`, `UnreadFile`, and the instruction step's `InstructionGap` and `InstructionExtraction`. Redraw it with:

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/adoption
```

## 📁 Structure

```text
adoption/
├── __init__.py            # Package marker, no code
├── capture/               # The capture of the screenshots of a running application (T7.09)
│   ├── enums.py           # ApplicationShotOutcome: taken, unchanged, failed, not-reached, refused, not-captured
│   ├── target/            # ApplicationTarget: one screen to reach, with its route, state, account and interface
│   ├── shot/              # ApplicationShot: one PNG to take, with its device, theme and sources digest
│   └── result/            # ApplicationShotResult: the outcome of one shot, and its cause
├── importer/              # The import of a BMAD or OpenSpec project (T7.11)
│   ├── enums.py           # ImportSource: BMAD or OpenSpec
│   ├── change/            # ImportedChange: one OpenSpec change read as a delta
│   ├── item/              # ImportItem: one item a source states
│   ├── map/               # ImportMap: the import map of a source
│   ├── plan/              # ImportPlan: what an import would do
│   └── reading/           # ImportReading: what a source reader found
├── review/                # The review of the proposed rules (UC-F2-06)
│   ├── enums.py           # ReviewAction and ReviewGroup
│   ├── decision/          # ReviewDecision, the decision the person took on one rule
│   │   ├── decision.py    # Id, statement, status, edited statement and decided-by, with their validators
│   │   ├── enums.py       # DecisionStatus: confirmed, edited, rejected
│   │   └── exception/     # SEInvalidReviewDecisionException and its field errors
│   └── outcome/           # ReviewOutcome, what the review gives
│       ├── outcome.py     # Rules, accepted, waiting items and cancelled, with their validators
│       └── exception/     # SEInvalidReviewOutcomeException and its field errors
├── rule/                  # ExtractedRule, one rule read from the project
│   ├── rule.py            # Id, statement, origin, status, sources, enforcers and conflicts, with their validators
│   ├── enums.py           # ExtractedRuleOrigin and ExtractedRuleStatus
│   ├── exception/         # SEInvalidExtractedRuleException and its field errors
│   ├── secret/            # SecretText, the checker for credentials in a statement
│   └── source/            # RuleSource, one place a rule comes from
│       ├── source.py      # Kind, path, lines, setting, excerpt and reader, with their validators
│       ├── enums.py       # RuleSourceKind
│       └── exception/     # SEInvalidRuleSourceException and its field errors
├── scan/                  # The findings of the scan of an existing project
│   ├── enums.py           # GapKind and ScanPart
│   ├── gap/               # ScanGap, a part the scan could not read or did not scan
│   ├── file/              # FileFinding, one file or folder
│   ├── host/              # HostFinding, the Git host of the remote
│   ├── language/          # LanguageFinding, one language with its folders
│   ├── tool/              # ToolFinding, one AI tool with the files that show it
│   └── result/            # ScanResult, everything one scan found
├── install/               # The installation's rendered rule files (T7.07)
│   └── rendering/         # RenderedRuleFiles: the text of each rule file, by its project path
├── inference/             # The inference of the code conventions (T7.05)
│   ├── config/            # InferenceConfig: enabled, ai-tool and timeout-s
│   ├── answer/            # InferenceAnswer: the conventions of the convention analyst's answer
│   ├── convention/        # InferredConvention: a statement, its reason and its evidence
│   │   └── evidence/      # ConventionEvidence: one file and line that show a convention
│   └── digest/            # FileDigest: the digest of one file, before and after a run
├── instruction/           # The instruction step's models
│   ├── extraction/        # InstructionExtraction, what the step found
│   │   ├── extraction.py  # Files read, rules, context and gaps, with their validators
│   │   └── exception/     # SEInvalidInstructionExtractionException and its field errors
│   └── gap/               # InstructionGap, a file not read or an include not followed
│       ├── gap.py         # Path, reason, adapter, line, target and size, with their validators
│       ├── enums.py       # InstructionGapReason
│       └── exception/     # SEInvalidInstructionGapException and its field errors
├── linter/                # The linter step's data (T7.03)
│   ├── file/              # UnreadFile, a configuration file not read, with UnreadFileReason
│   │   ├── file.py        # Path, read by, reason and message, with their validators
│   │   ├── enums.py       # UnreadFileReason: no-reader and unparsable
│   │   └── exception/     # SEUnreadFileInvalid* and their field errors
│   └── outcome/           # LinterOutcome, the rules and the files the linter step found
│       ├── outcome.py     # Rules and unread files, with their validators
│       └── exception/     # SELinterOutcomeInvalid* and their field errors
├── screen/                # The screens of an existing application (T7.08), and their drawn specifications (T7.10)
│   ├── answer/            # DrawingAnswer: the page the screen drawer answers, stripped (REQ-T06-20)
│   ├── enums.py           # ScreenOrigin
│   ├── draft/             # The drawn screen specifications (T7.10)
│   │   ├── enums.py       # DraftCause and DraftOutcome
│   │   ├── finding/       # DraftFinding: one statement that cannot be accepted, with its cause
│   │   ├── record/        # DraftRecord: the content of screen-drawing.json
│   │   │   └── entry/     # DraftEntry: what the drawing remembers about one screen specification
│   │   └── result/        # DraftResult: the outcome of one screen, with its findings
│   ├── found/             # FoundScreen: one screen found, Proposed until confirmed
│   ├── inventory/         # ScreenInventory: the content of screen-inventory.json
│   ├── owner/             # OwnerScreens: the screen items of one owner, a feature, a ticket or unowned
│   └── miss/              # ScreenMiss: one screen or state that was not reached
├── pipeline/              # The pipeline models of the adoption, read by the checks of the CI
│   └── check/             # CheckTool: the CI check tools that adoption recognises in a shell command
│       └── enums.py       # CheckTool: black, eslint, flake8, isort, jest, mypy, playwright, prettier, pylint, pytest, reuse, ruff, tsc, vitest
├── report/                # The adoption report of an installation (T7.07)
│   ├── enums.py           # ReportOutcome: installed, partial, failed or unchanged
│   ├── backup/            # ReportBackup: a replaced file, its original path and its copy
│   ├── count/             # ReportCount: the rules per status and per origin
│   ├── doctor/            # ReportDoctor: whether the doctor passed, with its problems and warnings
│   ├── report.py          # AdoptionReport: the run, its rules, its name clashes, its team-owned files, its backups and its outcome
│   └── scan/              # ReportScan: what the scan of the project found
├── state/                 # AdoptState, what the steps of adopt share
│   ├── state.py           # Root, scan result, rules, sources not read, import and inference settings, with their validators
│   └── exception/         # SEInvalidAdoptStateException and its field errors
├── step/                  # The steps of adopt
└── ticket/            # The carry-over of the open tickets of another harness (T9.80)
    ├── carried/        # CarriedTicket: one open ticket of the other harness, as read
    ├── enums.py        # CardCheck, CarrySource, CarryStage and DoneCheck
    ├── live/           # LiveRun: one live run of a ticket in the other harness
    ├── preview/        # CarryPreview: what the preview of the carry-over shows
    ├── report/         # CarryReport: the outcome of one applied carry-over
    └── task/           # CarriedTask: one task object of the other harness's plan
    ├── enums.py           # AdoptStage, in the order of FL-F2-01
    └── option/            # AdoptOptions: --yes and --dry-run, given to every step
```

## 🧪 Testing

```bash
uv run pytest tests/model/module/adoption -n 2
```

## 📖 Related documentation

- [Lifecycle](../lifecycle/README.md), the models of the harness lifecycle, which the adopted installation later uses.
- [`module/adoption/`](../../../module/adoption/README.md), the steps that use these models: the scan, the merge and the review.
- [D37, Pydantic models, layers and no class methods](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).
- [D54, the engine's code in layers and one class per entity](../../../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md).
- [E-F2-01, extracted rule](../../../../../docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md),
  [E-F2-02, rule source](../../../../../docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md),
  [UC-F2-06, review and confirm the proposed rules](../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md) and
  [FL-F2-01, adopt an existing project](../../../../../docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md).

<p align="center"><sub>Part of <a href="../../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
