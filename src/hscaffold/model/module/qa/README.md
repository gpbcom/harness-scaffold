<p align="center">
  <h1 align="center">🕵️ <code>model/module/qa/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The data models of the QA persona fleet</b>: the <b>persona</b> the fleet plays, its <b>scenarios</b>, the
  <b>verdicts</b> it concludes, its <b>bug reports</b> and the <b>release</b> files it reads. Each <b>Pydantic model</b>
  <b>refuses</b> a bad value, says <b>which field</b> is wrong and <b>what it must be</b>, and every citation of the
  product's specifications must name an item that exists.
</p>

> [!NOTE]
> **Status:** T8.01 writes the contracts of the fleet: the models `QaPersona`, `QaScenario`, `RunVerdict`, `ReleaseVerdict`,
> `BugReport` and the release models, with their enums and exceptions. T8.02 adds `PersonaInventory`, the content of
> `index.yaml`, with its exceptions. T8.03 adds the models that plan the scenarios of a release: `ReleaseDelta`,
> `ScenarioAnswer`, `ScenarioRuleAnswer`, `ScenarioFinding` and `ScenarioCompilation`. T7.05 adds `PersonaDraw`, `SpecText` and `FindingCount`, which the module returns in place of dictionaries, with their exceptions. T8.05 adds the models of the judge, in `judge/`, and the verdict
> computation, in the module. The filing of bugs came with T8.06: its entries and summary, in `bug/filing/`. The roadmap is in
> [the roadmap](../../../../../docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🚦 The commit models](#-the-commit-models)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The QA persona fleet plays the users of a product against its specifications, and reports what it finds. This folder holds
the models of what the fleet reads and writes, one entity per folder, as the one folder per entity rule asks (D580, a
decision of SimpleERP with no page here). It is a module of the engine, in the layer `model` of D54, and it imports only
`hscaffold.model` and `hscaffold.core.exception`, never a logger.

| Folder | Entity | Holds |
| --- | --- | --- |
| [`persona/draw/`](persona/draw/) | `PersonaDraw` | The personas a roster accepts from an agent's answer, with the refusals and the paths of the reads the tool denied |
| [`persona/answer/`](persona/answer/) | `PersonaAnswer` | The structured answer of the persona writer's one-off call: its persona records and the reads it was denied |
| [`persona/`](persona/) | `QaPersona`, `PersonaDevice`, `PersonaInventory` | One kind of user of the product, with its skill, surfaces and device, and the inventory of the personas drawn |
| [`scenario/text/`](scenario/text/) | `SpecText` | One specification ID and the text of the pages that carry it |
| [`scenario/`](scenario/) | `QaScenario`, `ScenarioAmbiguity`, `ScenarioAnswer`, `ScenarioRuleAnswer`, `ScenarioFinding`, `ScenarioCompilation` | One test design for one persona and one release, the question it leaves open, the answer of a compiler agent for one specification item, the rules of that answer, the findings of a compilation and the compilation's summary |
| [`verdict/count/`](verdict/count/) | `FindingCount`, `FindingCounts` | The number of findings of one kind and rating, and the list of those counts of a run |
| [`verdict/entry/`](verdict/entry/) | `PersonaVerdictEntry` | The verdict of one persona, as one entry of the run verdict's list, in place of a dictionary keyed by persona |
| [`verdict/`](verdict/) | `RunVerdict`, `VerdictModel`, `VerdictCoverage`, `ScriptResult` | What the fleet concludes of one run |
| [`runner/`](runner/) | `RunInput`, `RunRecord`, `RunnerSettings` | The inputs of one run, its record in the ledger, and the `qa-runner` settings that start it |
| [`bug/`](bug/) | `BugReport`, `BugOccurrence`, `BugReplay`, `FilingEntry`, `FilingSummary` | One finding of a run, once classified, the runs that saw it, the replays of the finding, and what the filing of a run did |
| [`release/`](release/) | `ReleaseEvent`, `ReleaseManifest`, `ReleaseDelta`, `ReleaseVerdict` | The event that announces a build, the list of what it delivers, the delta against the previous release, and the verdict sent to the release pipeline |

The base of every model is [`QaModel`](model.py), and the enums shared by several folders are in [`enums.py`](enums.py).
Each folder's own enums are in its `enums.py`, and its exceptions in its `exception/` folder. The models deliver the
following specifications:

| Delivers | Specification |
| --- | --- |
| The description of a persona, with its kind, surfaces, skill and device | [E-F8-01](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md) |
| The scenario: one rule, one persona, one release, what is given, done and expected | [E-F8-02](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md) |
| The verdict of a run: script results, persona verdicts, release status and counts | [E-F8-03](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md) |
| The judging of a run: an attempt, its re-run, a triage candidate, the agent's answer and the settled outcome | [BR-F8-02](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md) and [E-F8-03](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md) |
| The bug report: a classified finding, its citations, its replay and its occurrences | [E-F8-04](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md) |
| Every bug cites the specification it contradicts and quotes the line | [BR-F8-03](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md) |
| The layer rule of the models: Pydantic, never dataclasses, no class method | [D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) |

## 💼 Business logic

A team that reads a verdict or a bug report must be able to trust it. The models refuse what would make it unreliable:

| Rule | Refused by | Why it matters to a team |
| --- | --- | --- |
| A bug has a severity, at least one specification ID, a quotation and a script | `SEBugReportNoSeverity`, `SEBugReportNoSpecRefs`, `SEBugReportNoQuote`, `SEBugReportNoScript` | A bug without a specification line is an opinion ([BR-F8-03](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)), and a bug without a script cannot be replayed |
| The cited IDs of a bug exist in the specifications | `SEBugReportUnknownSpecRef` | A citation to a missing page sends the team to nothing |
| A quotation holds at most 25 words | `SEBugReportInvalidQuote` | The line is quoted, not copied: the team reads it in one glance |
| A usability issue has an impact | `SEBugReportNoImpact` | A struggle is ranked by how much it costs the persona |
| A fingerprint starts with the prefix of its kind, and the replay command names it | `SEBugReportFingerprintMismatch`, `SEBugReportReplayMismatch` | The same symptom is found once, and the replay command reproduces that finding |
| No string of a report holds a token, a cookie or an authorisation header | `SEBugReportCredential` | A report goes to a tracker: it must not leak a secret. The message names the key, never the value |
| A persona's surfaces are distinct and exist, and its spec-refs exist | `SEQaPersonaInvalidSurfaces`, `SEQaPersonaUnknownSpecRef` | A persona that uses a surface the product does not offer cannot be played |
| A persona gives a viewport or a terminal | `SEPersonaDeviceNoSize` | The fleet must know the screen it plays on |
| Every line of `then` ends with the IDs of the specifications it checks | `SEQaScenarioNoCitation`, `SEQaScenarioUnknownSpecRef` | An expected result without its specification cannot be judged ([BR-F8-03](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)) |
| A scenario's oracle is one of six, and its severity is S1 to S4 | `SEQaScenarioInvalidOracle`, `SEQaScenarioInvalidSeverityIfFailed` | The team knows how each outcome was judged and how much a failure costs |
| The options of an ambiguity are non-empty strings | `SEScenarioAmbiguityInvalidOptions` | An open question lists the readings the specifications allow, so that it is not decided by the agent |
| A release manifest lists each ID once, in `delivers` or in `later`, never both | `SEReleaseManifestOverlap`, `SEReleaseManifestUnknownSpecId` | A delivered item is never judged as not yet delivered, and the other way round |
| The spec checksum is 64 lower-case hexadecimal characters | `SEReleaseManifestInvalidSpecChecksum` | The team knows the specification export the run judged |
| The target of a release event is an HTTP or HTTPS address with no user information | `SEReleaseEventInvalidTarget` | A password in an address would be written in a report |
| A run ID reads `<release>-<12 hex>-a<attempt>` | `SEVerdictInvalidRunId`, `SERunVerdictRunKeyMismatch` | A run is identified and reproduced from its ID |
| A `pass` has no S1 bug, no not-usable persona and no persona with workarounds | `SEVerdictStatusMismatch` | A release is never passed while it is blocked |
| A `blocked` release has an S1 bug or a not-usable persona | `SEVerdictStatusMismatch` | A blocking status is never given without a reason |
| A `pass` is refused for a degraded run, which has no test-environment contract | `SERunVerdictDegradedPass` | Without a contract, the run cannot pass a release |
| A coverage counts at most the items it delivers | `SEVerdictCoverageExceeded` | A coverage above 100 per cent would hide a gap |
| A run's inputs are whole values: the checksum is 64 lower-case hexadecimal characters, the other fields hold no white space | `SERunInputInvalidSpecChecksum`, `SERunInputInvalidRelease` and the other input refusals | A run is identified by its inputs, so a loose value would give a different run for the same release |
| A run record's run ID is `<release>-<run-key>-a<attempt>` with the release, key and attempt of the record | `SERunRecordRunIdMismatch` | A run is found again from its ID, and its ledger entry cannot disagree with it |
| A run that aborted for isolation names its reason, and only that status has one | `SERunRecordNoReason`, `SERunRecordInvalidReason` | A breach of isolation is always explained by a reason and a file |
| The settings give a non-root `uid:gid`, a kebab-case network and upper-case credential variables | `SERunnerSettingsInvalidUser`, `SERunnerSettingsInvalidNetwork`, `SERunnerSettingsInvalidCredentialVariables` | The runner never starts as root, nor on a network it cannot name |
| A script that passed has no failed `then` index, and one that failed has it | `SEScriptResultFailedThenMismatch` | The team knows which line of the scenario broke |
| An answer holds at least one rule or an ambiguity, and names each rule once | `SEScenarioAnswerEmpty`, `SEScenarioAnswerDuplicateRule` | A compiler agent never returns an empty answer, nor one whose rules are ambiguous to read |
| A rule answer has a positive scenario, and a negative one when it forbids an action | `SEScenarioRuleAnswerInvalidPositive`, `SEScenarioRuleAnswerNoNegative` | A forbidden action is tested both ways, so that the refusal is itself checked |
| A release delta lists each specification ID in one of its four lists only | `SEReleaseDeltaOverlap` | An item is either added, changed, unchanged or not yet delivered, never two of them at once |
| A compilation has no more failed items than attempted ones | `SEScenarioCompilationFailedExceeded` | The failure share of a compilation is never above 100 per cent |
| A finding names a known kind, a specification ID, a question and its scenarios | `SEScenarioFindingInvalidKind`, `SEScenarioFindingInvalidSpecId`, `SEScenarioFindingInvalidQuestion`, `SEScenarioFindingInvalidScenarios` | An ambiguity is raised to the product owner with the specification it concerns, never as a silent choice |

The rules of the verdict itself, computed from the scripts, are in
[BR-F8-02](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md).
The models only check that a verdict is consistent: they do not compute it.

## ⚙️ How it works

```mermaid
classDiagram
    class QaModel {
        <<base>>
        kebab-case keys
        frozen, extra forbidden
        known-ids context
    }
    class QaPersona
    class PersonaDevice
    class QaScenario
    class ScenarioAmbiguity
    class BugReport
    class BugOccurrence
    class VerdictModel {
        <<base>>
        run-id
        persona-verdicts
        release-status
        counts
    }
    class RunVerdict
    class ReleaseVerdict
    class VerdictCoverage
    class ScriptResult
    class ReleaseEvent
    class ReleaseManifest
    class ReleaseDelta
    class ScenarioAnswer
    class ScenarioRuleAnswer
    class ScenarioFinding
    class ScenarioCompilation
    QaModel <|-- ReleaseDelta
    QaModel <|-- ScenarioAnswer
    QaModel <|-- ScenarioRuleAnswer
    QaModel <|-- ScenarioFinding
    QaModel <|-- ScenarioCompilation
    QaModel <|-- QaPersona
    QaModel <|-- QaScenario
    QaModel <|-- ScenarioAmbiguity
    QaModel <|-- BugReport
    QaModel <|-- BugOccurrence
    QaModel <|-- PersonaDevice
    QaModel <|-- VerdictModel
    QaModel <|-- VerdictCoverage
    QaModel <|-- ScriptResult
    QaModel <|-- ReleaseEvent
    QaModel <|-- ReleaseManifest
    VerdictModel <|-- RunVerdict
    VerdictModel <|-- ReleaseVerdict
    QaPersona --> PersonaDevice : device
    QaScenario --> ScenarioAmbiguity : ambiguity
    BugReport --> BugOccurrence : occurrences
    RunVerdict --> VerdictCoverage : coverage
    RunVerdict --> ScriptResult : script-results
    ScenarioAnswer --> ScenarioRuleAnswer : rules
    ScenarioAnswer --> ScenarioAmbiguity : ambiguity
    ScenarioCompilation --> ScenarioFinding : findings
```

### The base model

1. **Every model reads kebab-case keys.** [`QaModel`](model.py) generates each alias by replacing `_` with `-`, so
   `spec_refs` is read and written as `spec-refs`, as the files of the specifications spell it (D38). Fields keep their
   snake_case names in Python.
2. **Unknown keys are refused, and models are frozen.** `extra="forbid"` and `frozen=True` apply to every model, and
   `validate_default=True` checks the defaults too.
3. **Shared helpers strip and check.** The static helpers `_text`, `_matching`, `_texts`, `_spec_ids`, `_path`, `_link`,
   `_count` and `_member` strip a raw value and refuse it when it does not fit, so every validator refuses in the same way.
4. **The known IDs come from the context.** `_unknown_ids` reads the validation context, under the key `known-ids`
   (`KNOWN_IDS`). When the context lists the specification IDs that exist, a persona, a scenario or a bug citing another ID
   is refused. When the context holds no such key, nothing is checked, so a model can be read without the specifications.
   [T8.02](../../../../../docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md) (the personas read from the
   specifications) and T8.03 (the scenarios of a release) pass this context.

### Personas and scenarios

0. **The persona answer is read.** [`PersonaAnswer`](persona/answer/answer.py) is the typed answer of the persona writer's
   one-off call: a `personas` list of mappings and a `denied` list of strings, its refusals being
   `SEPersonaAnswerInvalidPersonas` and `SEPersonaAnswerInvalidDenied`, both under `SEInvalidPersonaAnswerException`. It
   forbids extra keys and is frozen. The records are validated later by the module's roster, not here.

1. **A persona is read.** [`QaPersona`](persona/persona.py) checks its slug, its spec-refs, its kind, its surfaces, its skill,
   its language tag and its device, which is a [`PersonaDevice`](persona/device/device.py). `PersonaDevice` needs a viewport
   or a terminal, each a pair of positive integers.
2. **A scenario is read.** [`QaScenario`](scenario/scenario.py) checks its ID, its persona, its release, its spec-refs and its
   rule-refs, the fixtures, the given, when and then lines, its oracle and its severity. Each `then` line must end with a
   citation in brackets, which the scenario parses with its citation pattern, and each citation must be a known ID.
3. **The inventory is read.** [`PersonaInventory`](persona/inventory/inventory.py) is the content of `index.yaml`, beside the
   persona records. Its `checksum` must be a SHA-256 checksum in lower-case hexadecimal, the checksum of the specification
   bundle the personas were drawn from, and its `personas` must be distinct persona IDs, which are sorted. Its refusals
   are `SEPersonaInventoryInvalidChecksum` and `SEPersonaInventoryInvalidPersonas`, both under
   `SEInvalidPersonaInventoryException`. The file name `index.yaml` is Proposed, as the [`qa/` module](../../../module/qa/README.md) says.
4. **An ambiguity is attached.** A scenario may hold a [`ScenarioAmbiguity`](scenario/ambiguity/ambiguity.py): the question the
   specifications leave open, the IDs that leave it open and the readings they allow.

### Verdicts

1. **The base is shared.** [`VerdictModel`](verdict/model.py) holds what both verdicts have: the run ID, the verdict of each
   persona, the release status and the counts by finding kind and by rating.
2. **The run verdict extends it.** [`RunVerdict`](verdict/verdict.py) adds the run key, the script results, the provisional
   personas, the degraded flag, the coverage and the cost. Its checks tie the run key to the run ID, refuse a `pass` on a
   degraded run, and refuse a provisional persona that the persona verdicts do not list. Its
   [`VerdictCoverage`](verdict/coverage/coverage.py) keeps `covered` at most `delivered`, and each
   [`ScriptResult`](verdict/result/result.py) keeps its failed `then` index in line with its status.
3. **The release verdict extends it too.** [`ReleaseVerdict`](release/verdict/verdict.py) adds the link to the report, which is
   a relative path or an HTTP or HTTPS address.
4. **The status is checked against the findings.** `VerdictModel.check_status` compares `release-status` with the S1 bugs
   and the not-usable personas, as the table above states. The rules that decide the status are not here: they are computed
   by the script runner and the triage of T8.05.

### Bugs

1. **An occurrence is read.** [`BugOccurrence`](bug/occurrence/occurrence.py) holds the run, the build and the day. A date
   is an ISO day `YYYY-MM-DD`, never a datetime.
2. **A report is checked field by field.** [`BugReport`](bug/bug.py) checks the fingerprint, the kind, the severity, the impact,
   the persona, the citations, the quotation, the steps, the script, the evidence, the occurrences, the replay and the state.
   Before the fields, `validate_credentials` scans every string of the raw data for a token, a cookie or an authorisation
   header, and names the key only.
3. **The rules of each kind are checked across fields.** `validate_rules` requires a severity, a citation, a quotation and a
   script from a bug, an impact from a usability issue, a fingerprint prefix that matches the kind (`bug`, `ux`, `amb` or
   `td`), a replay command that contains the fingerprint, and known IDs for a bug.
4. **The state is one of eight.** [`BugState`](bug/enums.py) holds the life cycle, from `new` to `duplicate`.
5. **A filing entry is checked.** [`FilingEntry`](bug/filing/entry/entry.py) holds one finding and what its filing did: its
   fingerprint, its kind, its status, its severity, its specification reference, its title, its reference in the tool and
   its replay command. The fingerprint must have the form of a bug fingerprint, and the replay command must name it
   (`SEFilingEntryReplayMismatch`). The status is one of eight, in [`FilingStatus`](bug/filing/enums.py).
6. **A run's filing is summarised and checked.** [`FilingSummary`](bug/filing/summary/summary.py) holds the sink, which is
   one of two kinds in [`SinkKind`](bug/filing/enums.py): `file` or `tool`. It also holds the cap, whether the cap held
   findings back, the dry run, the interruption, the entries and the unclassified findings. The filed entries never exceed
   the cap (`SEFilingSummaryCapExceeded`), and `cap_reached` must agree with the entries held back
   (`SEFilingSummaryCapMismatch`).

7. **A replay is checked.** [`BugReplay`](bug/replay/replay.py) holds one dated replay of a finding: its day, the build
   it ran against, its outcome, whether it was degraded, the index of the failed `then` line and its evidence. The
   outcome is one of two in [`ReplayOutcome`](bug/replay/enums.py): `not-reproduced` or `reproduced`. A reproduced
   replay has a failed `then` index and a passing one has none (`SEBugReplayFailedThenMismatch`). The replays of a
   finding are listed in `BugReport.replays`, oldest first, and empty by default.

### Releases

1. **The event is read.** [`ReleaseEvent`](release/event/event.py) holds the release, the build, the relative path of the
   manifest and an optional target address, which is refused when it holds user information.
2. **The manifest is read.** [`ReleaseManifest`](release/manifest/manifest.py) holds the release, the build, the SHA-256 of the
   specification export, the IDs it `delivers` and the `later` map of IDs to their release. `validate_overlap` refuses an ID
   listed in both.
3. **The delta is read.** [`ReleaseDelta`](release/delta/delta.py) compares a release with the previous one. It holds four
   sorted lists of specification IDs: `added`, `changed`, `unchanged` and `not_yet_delivered`. `validate_delta` refuses an
   ID listed in two of them. `to_compile` gives the IDs whose scenarios are compiled again, which are the added and the
   changed ones.

### Scenarios of a release

1. **A compiler answer is read.** [`ScenarioAnswer`](scenario/answer/answer.py) is the structured answer of one compiler agent
   for one specification item. It holds a list of [`ScenarioRuleAnswer`](scenario/answer/rule/rule.py) and an optional
   [`ScenarioAmbiguity`](scenario/ambiguity/ambiguity.py). An answer with no rule and no ambiguity is refused, and so is
   a rule name written twice. A rule answer holds a positive scenario, a mapping of scenario keys, and a negative one,
   which is required when the rule `forbids` an action.
2. **A finding is recorded.** [`ScenarioFinding`](scenario/finding/finding.py) is an ambiguity raised to the product owner:
   its kind, the specification ID concerned, the scenario IDs concerned and the question.
3. **A compilation is summarised.** [`ScenarioCompilation`](scenario/compilation/compilation.py) is the result of compiling
   the scenarios of one release: the number of delta items attempted, the scenarios written and kept, the items marked
   compile-failed and not yet delivered, and the findings. Its `failure_pct` gives the share of attempted items that
   failed, and `validate_compilation` refuses more failures than attempts.
4. **The delta feeds the compilation.** The IDs a [`ReleaseDelta`](release/delta/delta.py) lists in `to_compile` are the
   items a compilation attempts. The models only check the shape of each piece: which items are compiled is decided by the
   compiler of T8.03.

### Judging

1. **An attempt is read.** [`ScriptAttempt`](judge/attempt/attempt.py) is one play of a script: its scenario, whether it
   passed, the index of the failed `then` line, the business outcome it observed and its evidence. A scenario is a name
   without white space.
2. **A re-run is read.** [`ScriptRerun`](judge/rerun/rerun.py) holds the result of a failed script, its attempts, at least
   one, and the [`RerunOutcome`](judge/enums.py) they showed.
3. **A candidate is read.** [`TriageCandidate`](judge/candidate/candidate.py) is one script failure or agent finding sent to
   triage. Its persona is a slug, or `*` for every persona, and it holds whether its script reproduced it and whether it is
   intermittent.
4. **The triage answer is checked.** [`TriageAnswer`](judge/answer/answer.py) is the agent's answer for one candidate: its
   kind, impact, severity, specification IDs and quotation. **A bug answer must hold a severity, cite a specification ID
   and quote its line in at most 25 words**, and the cited IDs must exist when the known IDs are given.
5. **The outcome is checked.** [`TriageOutcome`](judge/outcome/outcome.py) is a settled candidate. A classified outcome has
   a kind and a failed one has none. A bug has a severity, a citation and a quotation, a usability issue has an impact,
   and only a bug may be intermittent.

The enums of [`judge/enums.py`](judge/enums.py) are `FindingSource` (`agent`, `script`), `MissionOutcome` (`blocked`,
`failed`, `partly`, `succeeded`), `RerunOutcome` (`flaky`, `intermittent`, `real-failure`) and `TriageStatus` (`classified`,
`triage-failed`). The kinds of finding and the severities are in the shared [`enums.py`](enums.py).

### What the models leave to later tickets

- **The fingerprint** is computed from the kind, the primary reference, the persona scope, the surface and the symptom class.
  The models only check its form, and T8.06 computes it.
- **The verdict** is computed by the judge of the module, from the rules of T8.05 ([UC-F8-04](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md)).
  The models refuse an inconsistent verdict, and never decide one.
- **The reading of the specifications**, the personas and the scenarios drawn from them, is in T8.02 and T8.03.

## 🚦 The commit models

The commit run of the QA module ([`module/qa/runner/commit/`](../../../module/qa/runner/commit/commit.py)) reads and
writes three models of the folder [`commit/`](commit/). They are the record of the test environment of a build, and the
verdict of the fleet on the fix of one commit (UC-F6-09, BR-F6-09).

| Model | File | What it holds |
| --- | --- | --- |
| [`BuildEnvironment`](commit/environment/environment.py) | `commit/environment/environment.py` | The one JSON line that the `qa.build-environment` command prints: the test environment of a build |
| [`CommitVerdict`](commit/verdict/verdict.py) | `commit/verdict/verdict.py` | The verdict of the fleet on one commit: whether the fix may go on, and why |
| [`CommitVerdictReason`](commit/enums.py) | `commit/enums.py` | The reasons of a commit verdict, as a `StrEnum` |

`BuildEnvironment` has three fields:

- **`address`**: the public address of the test environment, an HTTP or HTTPS URL without user information.
- **`build`**: the build identifier, a string without white space.
- **`contract`**: the URL of the test-environment contract, or nothing when the command gives none.

`CommitVerdict` has seven fields:

- **`commit`**: the commit, 7 to 40 lower-case hexadecimal characters.
- **`passed`**: whether the fix may go on to the push question (BR-F6-09).
- **`reason`**: why it may, or may not, as a `CommitVerdictReason`.
- **`release_status`**: the release status of the run, or nothing when no verdict was read.
- **`run_id`**: the ID of the isolated run, or nothing when there was none.
- **`build`**: the build identifier, or nothing.
- **`new_fingerprints`**: the fingerprints of the findings that the baseline run did not have, sorted. It is filled only
  for the reason `new-finding`.

`CommitVerdictReason` takes seven values: `pass`, `known-findings` (the run left only findings the baseline already
had), `new-finding`, `degraded`, `blocked`, `aborted` and `not-set-up`. The model refuses a reason that does not agree
with the release status: `pass` needs a `pass` status, `blocked` a `blocked` one, and `aborted` no status or an
`aborted` one. The rule that chooses the reason is in [`runner/commit/rule/`](../../../module/qa/runner/commit/rule/rule.py).

## 🕸️ Code graph

![graphify graph of model/module/qa](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are
`SEInvalidBugReportException` (31 edges), `QaModel` (30), `BugReport` (27), `SEInvalidQaScenarioException` (25),
`QaScenario` (24), `SEInvalidQaPersonaException` (17), `QaPersona` (17), `ScenarioCompilation` (15),
`SEInvalidRunVerdictException` (12) and `RunVerdict` (12).

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/qa
```

## 📁 Structure

```text
qa/
├── __init__.py            # Package marker
├── model.py               # QaModel, the base of every model, with its kebab-case keys and helpers
├── enums.py               # Enums shared by several folders: severity, surface, finding kind, verdicts
├── persona/               # QaPersona, PersonaDevice, PersonaInventory (index.yaml) and PersonaDraw, with their enums and exceptions
│   ├── answer/            # PersonaAnswer, the typed answer of the persona writer's one-off call
│   └── draw/              # PersonaDraw, the personas an agent's answer gives, with its refusals and denied reads
├── scenario/              # QaScenario and ScenarioAmbiguity, with their enums and exceptions
│   ├── answer/            # ScenarioAnswer, the answer of a compiler agent, with its rule/ sub-folder
│   │   └── rule/          # ScenarioRuleAnswer, one rule of an answer
│   ├── finding/           # ScenarioFinding, an ambiguity raised to the product owner
│   ├── text/              # SpecText, the text of the pages that carry one specification ID
│   └── compilation/       # ScenarioCompilation, the summary of one compilation
├── verdict/               # VerdictModel, RunVerdict, VerdictCoverage and ScriptResult
│   └── count/             # FindingCount, the number of findings of one kind and rating
├── judge/                 # The judging of a run, with enums.py (T8.05)
│   ├── answer/            # TriageAnswer, the triage agent's answer for one candidate
│   ├── attempt/           # ScriptAttempt, one play of a script
│   ├── candidate/         # TriageCandidate, one failure or finding sent to triage
│   ├── outcome/           # TriageOutcome, a settled candidate
│   └── rerun/             # ScriptRerun, a failed script and its attempts
├── runner/                # RunInput, RunRecord and RunnerSettings, with the enums IncidentReason and RunStatus
│   ├── run/               # RunInput (input/) and RunRecord (record/), with their exceptions
│   └── settings/          # RunnerSettings, with its exceptions
├── bug/                   # BugReport and BugOccurrence, with the state enum
│   ├── replay/            # BugReplay, with the enum ReplayOutcome and its exceptions (T8.07)
│   └── filing/            # FilingEntry, FilingSummary, with the enums FilingStatus and SinkKind (T8.06)
└── release/               # ReleaseEvent, ReleaseManifest, ReleaseVerdict
    └── delta/             # ReleaseDelta, the delta of a release against the previous one
```

## ✅ Testing

```bash
uv run pytest tests/model/module/qa -n 2
```

The tests of each folder are in the mirrored folder of [`tests/model/module/qa/`](../../../../../tests/model/module/qa/), and
the enums are checked by `test_enums.py`.

## 📖 Related documentation

- [UC-F8-01](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md) and
  [E-F8-01](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md): the draw of the personas, and the record of a persona.
- [UC-F8-02](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md):
  the use case that plans the scenarios of a release, which the delta and the compilation models serve.
- [E-F8-02](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md): the scenario, its answer and its compilation.
- [BR-F8-01](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md) and
  [BR-F8-03](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md): the fleet never sees the code,
  and every bug cites the specification it contradicts.
- [BR-F4-04](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md): nothing is
  invented, so an ambiguity is raised as a finding rather than decided.
- [REQ-T05-01](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md):
  one interface for every AI coding tool.
- [D14](../../../../../docs/specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md): the QA fleet module built with the harness.

- [E-F8-01](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md),
  [E-F8-02](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md),
  [E-F8-03](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md) and
  [E-F8-04](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md): the data of the fleet.
- [BR-F8-02](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md)
  and [BR-F8-03](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md): the business rules of the verdicts and of the citations.
- [D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md): the layer rule of the models.
- [The repository layout](../../../../../docs/specs/03-technical/repository-layout.md): where the models sit.
- [UC-F6-09](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md) and
  [BR-F6-09](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md):
  the fix that goes through the QA fleet, and the verdict that lets it go on.
- [UC-F8-03](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md) and
  [E-F8-03](../../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md): the run against a test environment, and its verdict file.
- [The roadmap of phase P8](../../../../../docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md): the phase that brings the fleet.

<p align="center"><sub>Part of <a href="../../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
