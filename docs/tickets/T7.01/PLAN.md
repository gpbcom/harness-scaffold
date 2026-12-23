# 🎫 T7.01: Scan of an existing project

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)
- [📌 REQ-T01-05](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [🖥️ S-F2-01](../../specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md)
- [🗃️ E-F2-01](../../specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md)
- [🗃️ E-F2-02](../../specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md)
- [🔀 FL-F2-01](../../specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md)
- [📏 BR-F2-01 Adoption changes no existing file without a backup and a confirmation](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md)
- [📏 BR-F2-02 Every extracted rule cites its source file and line](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [Platforms](../../specs/05-non-functional/platforms.md)
<!-- /ticket:specs -->

## 📑 Summary

`hscaffold adopt` starts with a read-only scan. It lists the languages, package managers, Git host, CI files, hooks, code owners, AI tool files and specifications of the current folder. Every pack and adapter is asked through the registry, and the result is printed as S-F2-01. The ticket also delivers the extracted-rule and rule-source models, and the registry of steps that later P7 tickets extend.

Order of the work:
- Wave 1: seventeen test tasks, K01 to K17.
- Models: rule source (K18), extracted rule (K19), findings (K20), scan result and state (K21).
- Extensions: Git host recognition (K22), Python recognition (K23).
- Scan: registry caller (K24), project tree (K25), finders (K26 to K28), whole scan (K29), view (K30).
- Flow: step base (K31), scan step and registry (K32), flow (K33), command (K34).
- READMEs: K35 to K41, after the code they describe.

BLOCKER TO DECIDE AT APPROVAL: acceptance criterion 1, for the Python sample, needs a small wiring in src/hscaffold/extension/pack/python/python.py, where `PythonPack.recognise` always answers None today. The open ticket T5.28 holds that file, so no task lists it. K23 reports it in `blocked_by` (TKT-19), and the run can adopt it only once T5.28 no longer holds it. K34 and the README tasks that depend on K23 or K34 wait for it. Running T7.01 after T5.28 is merged is the simplest order.

Shared files: several READMEs and `.graphify/` graphs are also held by T5.07 or T5.28, but they are mergeable (TKT-16). No task lists a non-mergeable file another ticket holds.

## 🧐 Assumptions

- The page of S-F2-01 is named `s-f2-01-scan-results.md`, which the ticket checker's screen pattern (`s-fNN-MM-*.md`) refuses, so "Screens touched" says no screen and S-F2-01 stays linked in the other sections; renaming the page is a change to the specifications.
- The flag `--scan-only` is Proposed in the specifications and named by the roadmap row; it is built as the row says.
- [`docs/technical/`](../../technical/README.md) holds no design page for adoption; the specification pages of F2, T1, T2, T3 and T5 are the technical pages.
- The pages of F2 and REQ-T01-05 are Proposed; the ticket builds them as the roadmap row says.
- The roadmap row says the scan "runs on Windows, macOS and Linux in CI"; this is taken as acceptance criterion 1 and linked to the Platforms page.
- The Git host adapters, language packs and AI coding tool adapters are built in earlier phases; the scan only asks them through the registry.
- The roadmap row names the folders `module/adoption/scan/` and `model/adoption/scan/` and `model/adoption/rule/` (singular) while the epic row lists plurals; the ticket row is followed.
- The convention tests (singular folder names, one class per file) apply to the new code; the plan decides the files.
- The structure of the "registry of steps" is not specified beyond "through which the later tickets add their step"; it is left to the plan.
- The `rules.adoption.inference.enabled` key and the `i` toggle of S-F2-01 belong to the inference (T7.05) and are not built here.
- BLOCKER, for the person at approval: PythonPack.recognise always answers None, and wiring the new recogniser needs a small change in src/hscaffold/extension/pack/python/python.py, which the open ticket T5.28 holds. No task lists that file. K23 reports it in blocked_by (TKT-19), and the run can adopt it only once T5.28 no longer holds it. Criterion 1 for the Python sample depends on it, and K34, K37 and K41 wait for K23. Running T7.01 after T5.28 is merged avoids the stop.
- The models go in src/hscaffold/model/module/adoption/ and not in the roadmap's src/hscaffold/model/adoption/: AGENT.md (D37, D54) places a model in model/<layer>/<folder>/<entity>/, as every sibling module does.
- The command goes in src/hscaffold/command/adoption/adopt.py and not in the roadmap's src/hscaffold/command/adopt.py: every command but the root one sits in a feature folder.
- The READMEs and .graphify/ graphs of command/, git/github/, git/gitlab/ and pack/python/ are also held by T5.07 or T5.28. They are mergeable files (TKT-16), so this plan owns its own changes to them. The README text of the container folders (model, module, extension, adapter, git, pack) belongs to no task (TKT-29).
- The Git host adapters have no operation to claim a remote or to name CI files. The plan adds two optional ones with a default in GitHostAdapter, outside OPERATIONS and the contract, so the interface version stays the same (I-T03-01, Versioning). The specification page is read-only here and does not list them yet.
- The plans of T4.07, T6.05 and T9.14 may change the same adapter files or src/hscaffold/command/hscaffold.py. The start rule (TKT-16) then makes one ticket wait for the other.
- A remote that no adapter claims, such as a self-managed site on its own domain, is shown as plain Git with its address. The scan never guesses a host. A remote claimed by two adapters is shown as not scanned.
- The project is the current folder, as for upgrade and doctor. The specifications name no folder argument for adopt.
- A folder that holds harness.yaml or the manifest counts as already managed: the command says so, names hscaffold upgrade and hscaffold doctor, scans nothing and exits with 0. The specifications give no exit code for this case.
- An empty folder exits with code 1, the engine's failure code. Criterion 3 only asks for a code that is not zero. A folder where the scan found nothing but a gap does not count as empty: the gap is shown.
- The question after the scan is asked only in an interactive terminal, without --scan-only, and when a later step is registered. No extraction step exists yet (T7.02 onwards), so today the command says so and exits with 0. Without a terminal, the flow goes on without asking.
- The specifications do not list where hooks, code owners, specifications and front ends are looked for. The plan takes the usual places: .pre-commit-config.yaml, .githooks/, .husky/ and .git/hooks; CODEOWNERS at the root, in docs/ or in a hidden top-level folder; docs/specs, docs/specifications, specs and specifications; and an index.html in a recognised language folder.
- Branch protection is shown as skipped, because the scan makes no network call (criterion 5). Reading it belongs to T7.04. The row Inferred conventions and its i key belong to T7.05.
- The registry of steps is ordered by the enum AdoptStage, which follows FL-F2-01, with one step per stage. A later ticket writes one step class and adds it to AdoptStepRegistry.STEPS. The scan is not changed. If a later ticket needs a stage that is not listed, it adds a member to the enum.
- The secret check of statements and excerpts uses the token prefixes the setup check knows, and any run of 32 letters and digits that mixes both. The model layer cannot import that check, so the list is written again. A full commit hash in a statement is therefore refused too.
- The Python recogniser repeats a little of the folder logic of the TypeScript pack: a pack may not import another, and typescript.py is held by T5.28.
- An AI tool file that several tools read, such as AGENTS.md, is reported for each tool and printed once. The scan does not say which of them the project really uses.
- Criterion 4 is tested with file permissions, which the root user and Windows ignore. The tests skip there, and the broken link case covers the same path where links can be made.
- The manual page docs/manual/f02-project-adoption.md is written in P9 and is not changed here.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) | 8 of 17 |
| 2 | [K18](#k18), [K22](#k22), [K23](#k23) | 3 of 3 |
| 3 | [K19](#k19), [K20](#k20), [K38](#k38), [K39](#k39), [K40](#k40), [K41](#k41) | 6 of 6 |
| 4 | [K21](#k21), [K24](#k24) | 2 of 2 |
| 5 | [K25](#k25), [K30](#k30), [K31](#k31), [K35](#k35) | 4 of 4 |
| 6 | [K26](#k26), [K27](#k27), [K28](#k28) | 3 of 3 |
| 7 | [K29](#k29) | 1 of 1 |
| 8 | [K32](#k32) | 1 of 1 |
| 9 | [K33](#k33) | 1 of 1 |
| 10 | [K34](#k34), [K36](#k36) | 2 of 2 |
| 11 | [K37](#k37) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the rule source model and the secret check | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K02](#k02) Tests of the extracted rule model | 🧪 test-writer | none | [K19](#k19) |
| 1 | [K03](#k03) Tests of the scan finding models | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K04](#k04) Tests of the scan result, the adopt state and the stages | 🧪 test-writer | none | [K21](#k21) |
| 1 | [K05](#k05) Tests of a Git host adapter claiming a remote and its CI files | 🧪 test-writer | none | [K22](#k22) |
| 1 | [K06](#k06) Tests of the recognition of a Python project | 🧪 test-writer | none | [K23](#k23) |
| 1 | [K07](#k07) Tests of the adoption errors and of the caller of packs and adapters | 🧪 test-writer | none | [K24](#k24) |
| 1 | [K08](#k08) Tests of the project tree | 🧪 test-writer | none | [K25](#k25) |
| 1 | [K09](#k09) Tests of the language finder and the AI tool finder | 🧪 test-writer | none | [K26](#k26) |
| 1 | [K10](#k10) Tests of the finder of hooks, code owners, specifications and front ends | 🧪 test-writer | none | [K27](#k27) |
| 1 | [K11](#k11) Tests of the remote reader and the Git host finder | 🧪 test-writer | none | [K28](#k28) |
| 1 | [K12](#k12) Tests of the whole scan | 🧪 test-writer | none | [K29](#k29) |
| 1 | [K13](#k13) Tests of the scan results screen | 🧪 test-writer | none | [K30](#k30) |
| 1 | [K14](#k14) Tests of the base and the factory of an adopt step | 🧪 test-writer | none | [K31](#k31) |
| 1 | [K15](#k15) Tests of the scan step and the registry of steps | 🧪 test-writer | none | [K32](#k32) |
| 1 | [K16](#k16) Tests of the adopt flow | 🧪 test-writer | none | [K33](#k33) |
| 1 | [K17](#k17) Acceptance tests of hscaffold adopt | 🧪 test-writer | none | [K34](#k34) |
| 2 | [K18](#k18) Rule source model and secret check | 🐍 implementer | [K01](#k01) | [K19](#k19), [K20](#k20), [K24](#k24) |
| 2 | [K22](#k22) Git host adapters claim a remote and name their CI files | 🐍 implementer | [K05](#k05) | [K38](#k38), [K39](#k39), [K40](#k40), [K28](#k28) |
| 2 | [K23](#k23) Recognition of a Python project | 🐍 implementer | [K06](#k06) | [K41](#k41), [K34](#k34) |
| 3 | [K19](#k19) Extracted rule model | 🐍 implementer | [K02](#k02), [K18](#k18) | [K21](#k21) |
| 3 | [K20](#k20) Scan finding models | 🐍 implementer | [K03](#k03), [K18](#k18) | [K21](#k21), [K24](#k24) |
| 3 | [K38](#k38) README of the GitHub adapter | 📝 doc-writer | [K22](#k22) | none |
| 3 | [K39](#k39) README of the GitLab adapter | 📝 doc-writer | [K22](#k22) | none |
| 3 | [K40](#k40) README of the Bitbucket adapter | 📝 doc-writer | [K22](#k22) | none |
| 3 | [K41](#k41) README of the Python pack | 📝 doc-writer | [K23](#k23) | none |
| 4 | [K21](#k21) Scan result, adopt state and stages | 🐍 implementer | [K04](#k04), [K19](#k19), [K20](#k20) | [K30](#k30), [K31](#k31), [K35](#k35), [K29](#k29) |
| 4 | [K24](#k24) Adoption errors and the caller of packs and adapters | 🐍 implementer | [K07](#k07), [K18](#k18), [K20](#k20) | [K25](#k25), [K30](#k30), [K26](#k26), [K28](#k28) |
| 5 | [K25](#k25) Project tree | 🐍 implementer | [K08](#k08), [K24](#k24) | [K26](#k26), [K27](#k27), [K28](#k28) |
| 5 | [K30](#k30) Scan results screen | 🐍 implementer | [K13](#k13), [K21](#k21), [K24](#k24) | [K32](#k32) |
| 5 | [K31](#k31) Base and factory of an adopt step | 🐍 implementer | [K14](#k14), [K21](#k21) | [K32](#k32) |
| 5 | [K35](#k35) README of the adoption models | 📝 doc-writer | [K21](#k21) | none |
| 6 | [K26](#k26) Language finder and AI tool finder | 🐍 implementer | [K09](#k09), [K24](#k24), [K25](#k25) | [K29](#k29) |
| 6 | [K27](#k27) Finder of hooks, code owners, specifications and front ends | 🐍 implementer | [K10](#k10), [K25](#k25) | [K29](#k29) |
| 6 | [K28](#k28) Remote reader and Git host finder | 🐍 implementer | [K11](#k11), [K22](#k22), [K24](#k24), [K25](#k25) | [K29](#k29) |
| 7 | [K29](#k29) Whole scan of a project | 🐍 implementer | [K12](#k12), [K21](#k21), [K26](#k26), [K27](#k27), [K28](#k28) | [K32](#k32) |
| 8 | [K32](#k32) Scan step and registry of steps | 🐍 implementer | [K15](#k15), [K29](#k29), [K30](#k30), [K31](#k31) | [K33](#k33) |
| 9 | [K33](#k33) Adopt flow | 🐍 implementer | [K16](#k16), [K32](#k32) | [K34](#k34), [K36](#k36) |
| 10 | [K34](#k34) The command hscaffold adopt | 🐍 implementer | [K17](#k17), [K23](#k23), [K33](#k33) | [K37](#k37) |
| 10 | [K36](#k36) README of the adoption module | 📝 doc-writer | [K33](#k33) | none |
| 11 | [K37](#k37) README of the commands | 📝 doc-writer | [K34](#k34) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the rule source model and the secret check"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the extracted rule model"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the scan finding models"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the scan result, the adopt state and the stages"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of a Git host adapter claiming a remote and its CI files"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the recognition of a Python project"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the adoption errors and of the caller of packs and adapters"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the project tree"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of the language finder and the AI tool finder"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests of the finder of hooks, code owners, specifications and front ends"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Tests of the remote reader and the Git host finder"]:::test_writer
    K12["K12 · 🧪 test-writer<br/>Tests of the whole scan"]:::test_writer
    K13["K13 · 🧪 test-writer<br/>Tests of the scan results screen"]:::test_writer
    K14["K14 · 🧪 test-writer<br/>Tests of the base and the factory of an adopt step"]:::test_writer
    K15["K15 · 🧪 test-writer<br/>Tests of the scan step and the registry of steps"]:::test_writer
    K16["K16 · 🧪 test-writer<br/>Tests of the adopt flow"]:::test_writer
    K17["K17 · 🧪 test-writer<br/>Acceptance tests of hscaffold adopt"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K18["K18 · 🐍 implementer<br/>Rule source model and secret check"]:::implementer
    K22["K22 · 🐍 implementer<br/>Git host adapters claim a remote and name their CI files"]:::implementer
    K23["K23 · 🐍 implementer<br/>Recognition of a Python project"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K19["K19 · 🐍 implementer<br/>Extracted rule model"]:::implementer
    K20["K20 · 🐍 implementer<br/>Scan finding models"]:::implementer
    K38["K38 · 📝 doc-writer<br/>README of the GitHub adapter"]:::doc_writer
    K39["K39 · 📝 doc-writer<br/>README of the GitLab adapter"]:::doc_writer
    K40["K40 · 📝 doc-writer<br/>README of the Bitbucket adapter"]:::doc_writer
    K41["K41 · 📝 doc-writer<br/>README of the Python pack"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K21["K21 · 🐍 implementer<br/>Scan result, adopt state and stages"]:::implementer
    K24["K24 · 🐍 implementer<br/>Adoption errors and the caller of packs and adapters"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K25["K25 · 🐍 implementer<br/>Project tree"]:::implementer
    K30["K30 · 🐍 implementer<br/>Scan results screen"]:::implementer
    K31["K31 · 🐍 implementer<br/>Base and factory of an adopt step"]:::implementer
    K35["K35 · 📝 doc-writer<br/>README of the adoption models"]:::doc_writer
  end
  subgraph W6["Wave 6"]
    direction TB
    K26["K26 · 🐍 implementer<br/>Language finder and AI tool finder"]:::implementer
    K27["K27 · 🐍 implementer<br/>Finder of hooks, code owners, specifications and front ends"]:::implementer
    K28["K28 · 🐍 implementer<br/>Remote reader and Git host finder"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K29["K29 · 🐍 implementer<br/>Whole scan of a project"]:::implementer
  end
  subgraph W8["Wave 8"]
    direction TB
    K32["K32 · 🐍 implementer<br/>Scan step and registry of steps"]:::implementer
  end
  subgraph W9["Wave 9"]
    direction TB
    K33["K33 · 🐍 implementer<br/>Adopt flow"]:::implementer
  end
  subgraph W10["Wave 10"]
    direction TB
    K34["K34 · 🐍 implementer<br/>The command hscaffold adopt"]:::implementer
    K36["K36 · 📝 doc-writer<br/>README of the adoption module"]:::doc_writer
  end
  subgraph W11["Wave 11"]
    direction TB
    K37["K37 · 📝 doc-writer<br/>README of the commands"]:::doc_writer
  end
  K01 --> K18
  K05 --> K22
  K06 --> K23
  K02 --> K19
  K18 --> K19
  K03 --> K20
  K18 --> K20
  K22 --> K38
  K22 --> K39
  K22 --> K40
  K23 --> K41
  K04 --> K21
  K19 --> K21
  K20 --> K21
  K07 --> K24
  K18 --> K24
  K20 --> K24
  K08 --> K25
  K24 --> K25
  K13 --> K30
  K21 --> K30
  K24 --> K30
  K14 --> K31
  K21 --> K31
  K21 --> K35
  K09 --> K26
  K24 --> K26
  K25 --> K26
  K10 --> K27
  K25 --> K27
  K11 --> K28
  K22 --> K28
  K24 --> K28
  K25 --> K28
  K12 --> K29
  K21 --> K29
  K26 --> K29
  K27 --> K29
  K28 --> K29
  K15 --> K32
  K29 --> K32
  K30 --> K32
  K31 --> K32
  K16 --> K33
  K32 --> K33
  K17 --> K34
  K23 --> K34
  K33 --> K34
  K33 --> K36
  K34 --> K37
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the rule source model and the secret check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/model/module/adoption/rule/source/test_enums.py`
- `tests/model/module/adoption/rule/source/test_source.py`
- `tests/model/module/adoption/rule/secret/test_secret.py`

**Done when:** `uv run pytest tests/model/module/adoption/rule/source tests/model/module/adoption/rule/secret -n 2` fails only because the modules of the interface do not exist yet, and `uv run ruff check tests/model/module/adoption` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests of the rule source model, before its code.

Specifications: [E-F2-02](docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), [BR-F2-02](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md). Rules: AGENT.md, Tests and Pydantic models.

Cover:
- `test_enums.py`: one `TestEnums` class, the members and kebab-case values.
- `test_source.py`: `TestRuleSource` with `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip` (kebab-case keys).
- Acceptance criterion 9: a `None` or empty path is refused with the word `path` in the message, and a missing `path` key gives pydantic's `ValidationError` naming `path`.
- An absolute path, a path with a backslash and a path with `..` are refused, but a branch-protection source accepts a host resource.
- `line_end` before `line_start`, or without it, is refused. A bool is no line number.
- An excerpt longer than 200 characters, or one that holds a token, is refused, and the message never quotes the token.
- `test_secret.py`: each token prefix, a long mixed word, and ordinary sentences and paths that hold no secret. Build fake tokens by joining two strings, so that no scanner takes the test file for a leak.

Interface (the tests and the code meet on it): Module hscaffold.model.module.adoption.rule.source.enums
  @unique class RuleSourceKind(StrEnum): AI_INSTRUCTION="ai-instruction", BRANCH_PROTECTION="branch-protection", CI="ci", CODEOWNERS="codeowners", HOOK="hook", INFERRED="inferred", LINTER_CONFIG="linter-config"

Module hscaffold.model.module.adoption.rule.secret.secret
  class SecretText (plain class, no logging)
    TOKEN_PREFIXES: ClassVar[Tuple[str, ...]] = ("ghp_", "gho_", "ghu_", "ghs_", "ghr_", "github_pat_", "glpat-", "xoxb-", "xoxp-", "ATATT")
    WORD_LENGTH_MIN: ClassVar[int] = 32
    def holds_secret(self, text: str) -> bool
      True when a word starts with a token prefix followed by at least one character, or when a run of letters and digits of WORD_LENGTH_MIN characters or more mixes both.

Module hscaffold.model.module.adoption.rule.source.source
  class RuleSource(BaseModel): extra="forbid", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too
    EXCERPT_LENGTH_MAX: ClassVar[int] = 200; LINE_MIN: ClassVar[int] = 1
    kind: RuleSourceKind (required)
    path: str (required: relative POSIX path, or the host resource when kind is BRANCH_PROTECTION)
    line_start: Optional[int] = None  (alias line-start)
    line_end: Optional[int] = None  (alias line-end, needs line_start and is >= it)
    setting: Optional[str] = None
    excerpt: Optional[str] = None
    read_by: str (required, alias read-by)
    tool: Optional[str] = None
  Texts are stripped, and an empty one is refused. A refusal of a text that holds a secret never quotes it.

Package hscaffold.model.module.adoption.rule.source.exception (file rule_source_exceptions.py)
  SEInvalidRuleSourceException(SEInvalidModelException), then its subclasses SERuleSourceInvalidExcerpt, SERuleSourceInvalidKind, SERuleSourceInvalidLineEnd, SERuleSourceInvalidLineStart, SERuleSourceInvalidPath, SERuleSourceInvalidReadBy, SERuleSourceInvalidSetting, SERuleSourceInvalidTool
  Each takes (cause: str, action: str), and the cause reads "Invalid &lt;kebab-case field>...". A missing required key gives pydantic's ValidationError.

### <a id="k02"></a>K02: Tests of the extracted rule model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/model/module/adoption/rule/test_enums.py`
- `tests/model/module/adoption/rule/test_rule.py`

**Done when:** `uv run pytest tests/model/module/adoption/rule/test_enums.py tests/model/module/adoption/rule/test_rule.py -n 2` fails only because the modules of the interface do not exist yet, and `uv run ruff check tests/model/module/adoption` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests of the extracted rule model, before its code.

Specifications: [E-F2-01](docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), [E-F2-02](docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), [BR-F2-02](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md). Rules: AGENT.md, Tests and Pydantic models.

Cover:
- `test_enums.py`: one `TestEnums` class for both enums.
- `test_rule.py`: `TestExtractedRule` with the six model tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip` (kebab-case keys).
- Acceptance criterion 9: no source (`[]` or `None`) is refused with the word `sources` in the message, and a missing `sources` key gives a `ValidationError` naming it.
- A statement that holds a token is refused, and its value is not in the message.
- `enforced=True` with no enforcer is refused. A rule in conflict with itself is refused.

Interface (the tests and the code meet on it): Module hscaffold.model.module.adoption.rule.enums
  @unique class ExtractedRuleOrigin(StrEnum): BRANCH_PROTECTION="branch-protection", CI="ci", CODEOWNERS="codeowners", HOOK="hook", INFERRED="inferred", INSTRUCTION="instruction", LINTER="linter"
  @unique class ExtractedRuleStatus(StrEnum): CONFIRMED="confirmed", EDITED="edited", EXTRACTED="extracted", PROPOSED="proposed", REJECTED="rejected"

Module hscaffold.model.module.adoption.rule.rule
  class ExtractedRule(BaseModel): extra="forbid", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too
    ID_PATTERN: ClassVar[str] = r"AR-\d{2,}" (full match)
    id: str (required)
    statement: str (required, stripped, not empty, refused when SecretText().holds_secret(value))
    original_statement: Optional[str] = None  (alias original-statement, same secret check)
    origin: ExtractedRuleOrigin (required)
    status: ExtractedRuleStatus = ExtractedRuleStatus.EXTRACTED
    sources: List[RuleSource] (required, at least one)
    enforcers: List[str] = []
    enforced: bool = False  (True with no enforcer is refused)
    language: Optional[str] = None
    conflicts_with: List[str] = []  (alias conflicts-with, ids of ID_PATTERN, never its own id)
    decided_by: Optional[str] = None  (alias decided-by)

Package hscaffold.model.module.adoption.rule.exception (file extracted_rule_exceptions.py)
  SEInvalidExtractedRuleException(SEInvalidModelException), then its subclasses SEExtractedRuleInvalidConflictsWith, SEExtractedRuleInvalidDecidedBy, SEExtractedRuleInvalidEnforced, SEExtractedRuleInvalidEnforcers, SEExtractedRuleInvalidId, SEExtractedRuleInvalidLanguage, SEExtractedRuleInvalidOrigin, SEExtractedRuleInvalidOriginalStatement, SEExtractedRuleInvalidSources, SEExtractedRuleInvalidStatement, SEExtractedRuleInvalidStatus
  Each takes (cause: str, action: str), and the cause reads "Invalid &lt;kebab-case field>...". A missing required key gives pydantic's ValidationError.

Used, built by another task
  hscaffold.model.module.adoption.rule.source.source.RuleSource(kind=RuleSourceKind.CI, path="ci.yml", line_start=3, read_by="ci"), with RuleSourceKind in hscaffold.model.module.adoption.rule.source.enums
  hscaffold.model.module.adoption.rule.secret.secret.SecretText().holds_secret(text: str) -> bool

### <a id="k03"></a>K03: Tests of the scan finding models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/model/module/adoption/scan/test_enums.py`
- `tests/model/module/adoption/scan/file/test_file.py`
- `tests/model/module/adoption/scan/gap/test_gap.py`
- `tests/model/module/adoption/scan/language/test_language.py`
- `tests/model/module/adoption/scan/host/test_host.py`
- `tests/model/module/adoption/scan/tool/test_tool.py`

**Done when:** `uv run pytest tests/model/module/adoption/scan/test_enums.py tests/model/module/adoption/scan/file tests/model/module/adoption/scan/gap tests/model/module/adoption/scan/language tests/model/module/adoption/scan/host tests/model/module/adoption/scan/tool -n 2` fails only because the modules of the interface do not exist yet, and `uv run ruff check tests/model/module/adoption` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests of the five models that hold what the scan finds, before their code.

Specifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md), [Platforms](docs/specs/05-non-functional/platforms.md) (paths with forward slashes). Rules: AGENT.md, Tests and Pydantic models.

Cover, with one `Test<Model>` class per file and the six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`):
- a path with a backslash, an absolute path and a path with `..` are refused;
- a bool or a number below 1 is no file count;
- a host address that holds a user, a password or a scheme is refused, and the message never quotes it;
- `HostFinding()` means plain Git with no remote;
- a tool with no file is refused;
- `test_enums.py`: one `TestEnums` class for both enums.

Interface (the tests and the code meet on it): Every model: BaseModel, extra="forbid", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too. Texts are stripped, and an empty one is refused. A None list becomes [].

Module hscaffold.model.module.adoption.scan.enums
  @unique class GapKind(StrEnum): NOT_READ="not-read", NOT_SCANNED="not-scanned"
  @unique class ScanPart(StrEnum): AI_TOOL="ai-tool", CI="ci", CODE_OWNER="code-owner", FILE="file", GIT_HOST="git-host", HOOK="hook", LANGUAGE="language"

Module hscaffold.model.module.adoption.scan.file.file
  class FileFinding: FILE_COUNT_MIN: ClassVar[int] = 1
    path: str (required, relative POSIX; a folder ends with "/")
    file_count: int = 1
    found_by: Optional[str] = None  (registered name of the adapter that named it)

Module hscaffold.model.module.adoption.scan.gap.gap
  class ScanGap: kind: GapKind (required), part: ScanPart (required), subject: str (required: a path, or the registered name of a pack or adapter), reason: str (required)

Module hscaffold.model.module.adoption.scan.language.language
  class LanguageFinding: id: str (required), name: str (required), folders: List[str] (required, at least one, relative POSIX, "." allowed), package_manager: Optional[str] = None, config_files: List[str] = [] (relative POSIX)

Module hscaffold.model.module.adoption.scan.host.host
  class HostFinding: adapter_id: Optional[str] = None, adapter_name: Optional[str] = None, remote: Optional[str] = None, address: Optional[str] = None ("&lt;host>/&lt;path>": no scheme, no "@", no port)
    HostFinding() means plain Git with no remote. With no adapter_id but an address, it is a remote no adapter claims.

Module hscaffold.model.module.adoption.scan.tool.tool
  class ToolFinding: id: str (required), name: str (required), files: List[FileFinding] (required, at least one)

Exceptions, each in the package `exception` of its model's folder, each taking (cause: str, action: str), the cause reading "Invalid &lt;kebab-case field>...", the base subclassing SEInvalidModelException:
  file/exception (file_finding_exceptions.py): SEInvalidFileFindingException, SEFileFindingInvalidFileCount, SEFileFindingInvalidFoundBy, SEFileFindingInvalidPath
  gap/exception (scan_gap_exceptions.py): SEInvalidScanGapException, SEScanGapInvalidKind, SEScanGapInvalidPart, SEScanGapInvalidReason, SEScanGapInvalidSubject
  language/exception (language_finding_exceptions.py): SEInvalidLanguageFindingException, SELanguageFindingInvalidConfigFiles, SELanguageFindingInvalidFolders, SELanguageFindingInvalidId, SELanguageFindingInvalidName, SELanguageFindingInvalidPackageManager
  host/exception (host_finding_exceptions.py): SEInvalidHostFindingException, SEHostFindingInvalidAdapterId, SEHostFindingInvalidAdapterName, SEHostFindingInvalidAddress, SEHostFindingInvalidRemote
  tool/exception (tool_finding_exceptions.py): SEInvalidToolFindingException, SEToolFindingInvalidFiles, SEToolFindingInvalidId, SEToolFindingInvalidName
A missing required key gives pydantic's ValidationError.

### <a id="k04"></a>K04: Tests of the scan result, the adopt state and the stages

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/model/module/adoption/scan/result/test_result.py`
- `tests/model/module/adoption/state/test_state.py`
- `tests/model/module/adoption/step/test_enums.py`

**Done when:** `uv run pytest tests/model/module/adoption/scan/result tests/model/module/adoption/state tests/model/module/adoption/step -n 2` fails only because the modules of the interface do not exist yet, and `uv run ruff check tests/model/module/adoption` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests of the model of a whole scan, of the state the steps of `adopt` share, and of the enum that orders the steps, before their code.

Specifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md) (order of the steps). Rules: AGENT.md, Tests and Pydantic models.

Cover:
- `TestScanResult` and `TestAdoptState`, each with `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`.
- `is_empty()`: true for a result with no finding and no gap, also with `HostFinding()`. False as soon as one language, file, tool, specification, front end, remote or gap is there.
- The state can be changed (`state.scan = result`), and an assignment is validated.
- `TestEnums` for `AdoptStage`: the members, in the order of the flow.

Interface (the tests and the code meet on it): Module hscaffold.model.module.adoption.scan.result.result
  class ScanResult(BaseModel): extra="forbid", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too. A None list becomes [].
    DURATION_S_MIN: ClassVar[float] = 0.0
    root: Path (required, absolute)
    duration_s: float = 0.0
    languages: List[LanguageFinding] = []
    host: Optional[HostFinding] = None  (None: the host could not be determined)
    ci_files: List[FileFinding] = []
    hooks: List[FileFinding] = []
    code_owners: List[FileFinding] = []
    ai_tools: List[ToolFinding] = []
    specifications: List[str] = []  (folders, relative POSIX)
    front_ends: List[str] = []  (folders, relative POSIX, "." allowed)
    gaps: List[ScanGap] = []
    def is_empty(self) -> bool: True when every list is empty and the host is None or has no remote
  Package ...scan.result.exception (scan_result_exceptions.py): SEInvalidScanResultException(SEInvalidModelException), SEScanResultInvalidAiTools, SEScanResultInvalidCiFiles, SEScanResultInvalidCodeOwners, SEScanResultInvalidDurationS, SEScanResultInvalidFrontEnds, SEScanResultInvalidGaps, SEScanResultInvalidHooks, SEScanResultInvalidHost, SEScanResultInvalidLanguages, SEScanResultInvalidRoot, SEScanResultInvalidSpecifications

Module hscaffold.model.module.adoption.state.state
  class AdoptState(BaseModel): extra="forbid", validate_default, validate_assignment, not frozen, kebab-case aliases
    root: Path (required, absolute)
    scan: Optional[ScanResult] = None
    rules: List[ExtractedRule] = []
  Package ...state.exception (adopt_state_exceptions.py): SEInvalidAdoptStateException(SEInvalidModelException), SEAdoptStateInvalidRoot, SEAdoptStateInvalidRules, SEAdoptStateInvalidScan

Module hscaffold.model.module.adoption.step.enums
  @unique class AdoptStage(StrEnum), members in the order of FL-F2-01: SCAN="scan", INSTRUCTION="instruction", LINTER="linter", PIPELINE="pipeline", INFERENCE="inference", MERGE="merge", REVIEW="review", INSTALL="install"

Every exception takes (cause: str, action: str). Used, built by other tasks, all under hscaffold.model.module.adoption:
  scan.enums: GapKind (NOT_READ, NOT_SCANNED), ScanPart (AI_TOOL, CI, CODE_OWNER, FILE, GIT_HOST, HOOK, LANGUAGE)
  scan.file.file.FileFinding(path, file_count=1, found_by=None); scan.gap.gap.ScanGap(kind, part, subject, reason); scan.language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[]); scan.host.host.HostFinding(adapter_id=None, adapter_name=None, remote=None, address=None); scan.tool.tool.ToolFinding(id, name, files)
  rule.rule.ExtractedRule(id="AR-01", statement, origin=ExtractedRuleOrigin.CI, sources=[RuleSource(kind=RuleSourceKind.CI, path="ci.yml", read_by="ci")]), enums in rule.enums and rule.source.enums, RuleSource in rule.source.source

### <a id="k05"></a>K05: Tests of a Git host adapter claiming a remote and its CI files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/test_recognition.py`

**Done when:** `uv run pytest tests/extension/adapter/git/test_recognition.py -n 2` loads and fails only on the missing members of the interface, and `uv run ruff check tests/extension/adapter/git` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests of the two new optional operations of the Git host adapters, before their code: which remote an adapter claims, and which CI files it knows.

Specifications: [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) (a new optional operation with a default keeps the version), [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).

One class `TestGitHostRecognition`. Cover:
- each of the three adapters claims its own host and a sub-domain of it, in any case, and none of `evilgithub.com`, `github.com.example.org` and the empty string;
- the plain adapter claims nothing and knows no CI file;
- `ci_files` gives existing files only, sorted, changes nothing, and gives `[]` in an empty folder;
- an adapter that declares nothing (the stand-in `FakeGitHost` of tests/contract/git/host/fake/host.py) keeps the defaults;
- `GitHostAdapter.OPERATIONS` and the contract version are unchanged.
Do not change tests/extension/adapter/git/test_host.py.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.git.host, class GitHostAdapter (existing, constructor (config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger=None)), new members, neither abstract nor listed in OPERATIONS or CONTRACT:
  DISPLAY_NAME: ClassVar[str] = ""
  REMOTE_HOSTS: ClassVar[Tuple[str, ...]] = ()
  CI_PATHS: ClassVar[Tuple[str, ...]] = ()  (glob patterns relative to the project root)
  def claims_remote(self, host: str) -> bool: True when host, lower-cased and stripped, is one of REMOTE_HOSTS or a sub-domain of one. Only the host name is given, never the address.
  def ci_files(self, root: Path) -> List[Path]: the existing files matching CI_PATHS, as root-joined paths, sorted, without duplicates. It reads no content and writes nothing.

Values
  hscaffold.extension.adapter.git.github.github.GitHubAdapter: DISPLAY_NAME="GitHub", REMOTE_HOSTS=("github.com",), CI_PATHS=(".github/workflows/*.yml", ".github/workflows/*.yaml")
  hscaffold.extension.adapter.git.gitlab.gitlab.GitLabAdapter: DISPLAY_NAME="GitLab", REMOTE_HOSTS=("gitlab.com",), CI_PATHS=(".gitlab-ci.yml",)
  hscaffold.extension.adapter.git.bitbucket.bitbucket.BitbucketAdapter (keep the existing class name of the file): DISPLAY_NAME="Bitbucket", REMOTE_HOSTS=("bitbucket.org",), CI_PATHS=("bitbucket-pipelines.yml",)
  The plain adapter is unchanged and inherits the defaults.

### <a id="k06"></a>K06: Tests of the recognition of a Python project

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `tests/extension/pack/python/recognition/test_recogniser.py`
- `tests/extension/pack/python/test_other_operations.py`

**Done when:** `uv run pytest tests/extension/pack/python/recognition tests/extension/pack/python/test_other_operations.py -n 2` fails only because the recogniser does not exist and `PythonPack.recognise` still answers `None`, and `uv run ruff check tests/extension/pack/python` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests of the recognition of a Python project, before its code.

Specifications: [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).

- `recognition/test_recogniser.py`, class `TestPythonRecogniser`: each marker file, the root and the sub-folder cases, each lock file, each `[tool.*]` table, the lock file winning over the table, `requirements.txt` giving `pip`, no manager found, an invalid TOML giving a recognition with no manager and a warning in `caplog` that never quotes the file, the skipped folders, and nothing written.
- `test_other_operations.py`: the test `test_recognise_finds_nothing_in_a_folder_with_a_pyproject_and_changes_nothing` asserts today's `None`. Replace it by one that expects `folders == ["."]` and the folder unchanged. Keep every other test.

`tests/extension/pack/python/` is at the five-file limit: add no file to it.

Interface (the tests and the code meet on it): Module hscaffold.extension.pack.python.recognition.recogniser
  class PythonRecogniser
    MARKERS: ClassVar[Tuple[str, ...]] = ("pyproject.toml", "setup.py", "requirements.txt", "Pipfile")
    SKIPPED: ClassVar[FrozenSet[str]] = frozenset({"node_modules", "venv", "__pycache__"})  (hidden folders are skipped too)
    LOCK_FILES: ClassVar[Dict[str, str]] = {"uv.lock": "uv", "poetry.lock": "poetry", "pdm.lock": "pdm", "Pipfile.lock": "pipenv"}
    TOOL_TABLES: ClassVar[Tuple[str, ...]] = ("uv", "poetry", "pdm")
    def __init__(self, logger: Optional[Logger] = None) -> None
    def recognise(self, folder: Path) -> Optional[PackRecognition]
      folders: ["."] when a marker is at the root, else the sorted names of the direct sub-folders that hold one. None when there is none.
      package_manager: from the first folder that tells it, root first: a lock file, then a [tool.&lt;name>] table of pyproject.toml, then "pipenv" for a Pipfile, then "pip" for requirements.txt, else None.
      An unreadable or invalid pyproject.toml is a WARNING that names only the error's type, and the folder stays recognised.

Existing: hscaffold.model.extension.pack.recognition.recognition.PackRecognition(folders: List[str], package_manager: Optional[str])

Module hscaffold.extension.pack.python.python, class PythonPack (existing)
  def recognise(self, folder: Path) -> Optional[PackRecognition]: gives PythonRecogniser().recognise(folder)

### <a id="k07"></a>K07: Tests of the adoption errors and of the caller of packs and adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/exception/test_adoption_errors.py`
- `tests/module/adoption/scan/plugin/test_plugin.py`

**Done when:** `uv run pytest tests/module/adoption/exception tests/module/adoption/scan/plugin -n 2` fails only because the modules of the interface do not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests of the adoption errors and of `PluginRoll`, the one place that calls packs and adapters, before their code.

Specifications: [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [BR-F2-02](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md).

Use real packages installed with `ThrowAwayPackage` of tests/extension/registry/throw_away_package.py and a real `Registry(paths=[str(site)])`, no mock. Read that helper and its present users first.

Cover acceptance criteria 7 and 8:
- an installed third-party plugin is asked with no change to the engine;
- one that fails at import, at construction or on the question gives one `not-scanned` gap with its name and the error, and the others are still asked;
- a plugin that failed once is not asked again;
- two packages declaring one name give a gap and no crash;
- an `SEException` gives its cause as reason, any other exception its type name only, and a cause that holds a token its type name only: the token is in neither the gap nor `caplog`;
- each error's exit code and its two sentences (`cause`, `action`).

Interface (the tests and the code meet on it): Package hscaffold.module.adoption.exception (file adoption_errors.py), each taking (cause: str, action: str)
  SEAdoptionError(SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  SEAdoptionDuplicateStepError(SEAdoptionError): two steps for one stage
  SEAdoptionNothingFoundError(SEAdoptionError): nothing to adopt

Module hscaffold.module.adoption.scan.plugin.plugin
  PluginT = TypeVar("PluginT"); AnswerT = TypeVar("AnswerT")
  class PluginRoll(Generic[PluginT])
    def __init__(self, registry: Registry, kind: RegistryKind, part: ScanPart, build: Callable[[str, Type[PluginT]], PluginT], logger: Optional[Logger] = None) -> None
    gaps: List[ScanGap]  (each with kind NOT_SCANNED, the part given, the registered name as subject, or the kind's value when the names cannot be listed)
    def ask(self, question: Callable[[str, PluginT], AnswerT]) -> List[Tuple[str, AnswerT]]
      For each registered name, in the registry's order: loads and builds the plugin once, calls question(name, plugin) and keeps (name, answer). Any Exception becomes one gap and a WARNING log, the plugin is left out from then on, and the next is asked. KeyboardInterrupt is never caught.
    The reason of a gap is error.cause for an SEException, unless SecretText().holds_secret(cause), else type(error).__name__.

Used
  hscaffold.extension.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, paths: Optional[List[str]] = None), .names(kind) -> List[str], .get(kind, name) -> type
  hscaffold.model.extension.registry.enums.RegistryKind (LANGUAGE_PACK, GIT_HOST, AI_TOOL...)
  hscaffold.core.exception: SEException(cause, action) with .cause, SEError; ExitCode in hscaffold.core.exception.enums
  Built by other tasks: hscaffold.model.module.adoption.scan.enums (GapKind.NOT_READ, GapKind.NOT_SCANNED, ScanPart.AI_TOOL, CI, CODE_OWNER, FILE, GIT_HOST, HOOK, LANGUAGE); hscaffold.model.module.adoption.scan.gap.gap.ScanGap(kind, part, subject, reason); hscaffold.model.module.adoption.rule.secret.secret.SecretText().holds_secret(text) -> bool

### <a id="k08"></a>K08: Tests of the project tree

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K25](#k25) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/scan/tree/test_tree.py`

**Done when:** `uv run pytest tests/module/adoption/scan/tree -n 2` fails only because the module of the interface does not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests of `ProjectTree`, which lists the names of the project's files without changing anything, before its code.

Specifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [BR-F2-01](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [Platforms](docs/specs/05-non-functional/platforms.md).

One class `TestProjectTree`. Cover:
- sorted POSIX paths, the skipped folders, spaces and accents in names;
- acceptance criterion 4: a file and a folder the process cannot read each give one `not-read` gap with a reason, and the walk ends. Use `chmod(0)` and restore it; skip when `os.access` still says readable (root user or Windows);
- a broken link, and a link that leaves the root, are gaps and are never followed. Skip when the system refuses to make a link;
- `finding` for a file, for a folder with its count, for a missing path, and for a path outside the root;
- nothing is written, and the same gap is never listed twice.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.tree.tree
  class ProjectTree
    SKIPPED: ClassVar[FrozenSet[str]] = frozenset({".git", ".venv", "__pycache__", "node_modules", "venv"})
    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
    root: Path  (resolved)
    gaps: List[ScanGap]  (kind NOT_READ, part FILE, the relative POSIX path as subject, no duplicate)
    def files(self) -> List[str]: every file below the root, relative POSIX, sorted. Walks once, then answers from memory. A file that cannot be read stays in the list and gives a gap.
    def relative(self, path: Path) -> Optional[str]: the relative POSIX path, "." for the root, None outside it.
    def finding(self, path: Path, found_by: Optional[str] = None) -> Optional[FileFinding]
      A file: its path, count 1. A folder: its path ending with "/", its number of files. None when it is missing, empty or outside the root. It opens a file to check that it can be read: one that cannot is a gap and gives None. It never keeps or logs the content.
  Reasons are short sentences: "Permission denied.", "Broken link.", "Link outside the project.", or "Cannot be read (&lt;error type>)."

Used, built by other tasks
  hscaffold.model.module.adoption.scan.enums (GapKind.NOT_READ, GapKind.NOT_SCANNED, ScanPart.FILE)
  hscaffold.model.module.adoption.scan.gap.gap.ScanGap(kind, part, subject, reason)
  hscaffold.model.module.adoption.scan.file.file.FileFinding(path, file_count=1, found_by=None)

### <a id="k09"></a>K09: Tests of the language finder and the AI tool finder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K26](#k26) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/scan/language/test_language.py`
- `tests/module/adoption/scan/tool/test_tool.py`

**Done when:** `uv run pytest tests/module/adoption/scan/language tests/module/adoption/scan/tool -n 2` fails only because the modules of the interface do not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests of the two finders that ask the language packs and the AI coding tool adapters, before their code.

Specifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).

Cover:
- `test_language.py`, `TestLanguageFinder`: a TypeScript project through the shipped pack (its name, folder and manager), a third-party pack installed with `ThrowAwayPackage` (tests/extension/registry/throw_away_package.py), a pack that raises (gap, the others still listed), an empty folder.
- `test_tool.py`, `TestToolFinder`: `CLAUDE.md` and a `.claude/` folder with its file count, a third-party adapter, an adapter that raises, an unreadable instruction file given as a gap, and a secret in an instruction file that is in neither the finding nor `caplog`.
Do not assert the Python pack here: its recognition is wired by another task.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.language.language
  class LanguageFinder
    def __init__(self, registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None) -> None
    gaps: List[ScanGap]  (property: the gaps of its packs, part LANGUAGE)
    def find(self) -> List[LanguageFinding]: one per pack whose recognise(tree.root) is not None. id is the registered name, name is describe().name, config_files are the files of the recognised folders whose name matches a pattern of config_files().

Module hscaffold.module.adoption.scan.tool.tool
  class ToolFinder
    def __init__(self, registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None) -> None
    gaps: List[ScanGap]  (property: the gaps of its adapters, part AI_TOOL; an unreadable file is a gap of the tree)
    def find(self) -> List[ToolFinding]: one per adapter with at least one existing path in instruction_files(tree.root). id is the registered name, name is DISPLAY_NAME, or the registered name when it is empty. Each path goes through tree.finding(path, name). Two files or more of one sub-folder become that one folder.

Used, existing
  hscaffold.extension.registry.registry.Registry(contracts=None, paths=None); RegistryKind.LANGUAGE_PACK and RegistryKind.AI_TOOL in hscaffold.model.extension.registry.enums
  LanguagePack (hscaffold.extension.pack.pack): describe() -> PackDescription, recognise(folder: Path) -> Optional[PackRecognition], config_files() -> List[str], CONTRACT
  AiToolAdapter (hscaffold.extension.adapter.ai.tool): DISPLAY_NAME, instruction_files(root: Path) -> List[Path], built with no argument
Used, built by other tasks
  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root: Path): root, gaps: List[ScanGap], files() -> List[str], finding(path: Path, found_by: Optional[str] = None) -> Optional[FileFinding] (a folder ends with "/")
  hscaffold.module.adoption.scan.plugin.plugin.PluginRoll(registry, kind, part, build: Callable[[str, Type[PluginT]], PluginT]): gaps, ask(question: Callable[[str, PluginT], AnswerT]) -> List[Tuple[str, AnswerT]]. A failing plugin is a ScanGap of kind NOT_SCANNED with its registered name as subject.
  Under hscaffold.model.module.adoption.scan: enums (GapKind.NOT_READ, GapKind.NOT_SCANNED, ScanPart.AI_TOOL, ScanPart.LANGUAGE, ScanPart.FILE), gap.gap.ScanGap(kind, part, subject, reason), language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[]), tool.tool.ToolFinding(id, name, files), file.file.FileFinding(path, file_count=1, found_by=None)

### <a id="k10"></a>K10: Tests of the finder of hooks, code owners, specifications and front ends

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K27](#k27) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/scan/place/test_place.py`

**Done when:** `uv run pytest tests/module/adoption/scan/place -n 2` fails only because the module of the interface does not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests of `PlaceFinder`, which looks in the usual places that belong to no pack or adapter, before its code.

Specifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md).

One class `TestPlaceFinder`. Cover each place of the interface, the `.sample` hooks of Git left out, `CODEOWNERS` at the root, in `docs/` and in a hidden top-level folder, a `docs/specs/` folder with and without a file, a front end at the root and in a recognised sub-folder, a language folder with no page, and nothing written.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.place.place
  class PlaceFinder
    HOOK_PLACES: ClassVar[Tuple[str, ...]] = (".pre-commit-config.yaml", ".githooks", ".husky")
    OWNER_FILE: ClassVar[str] = "CODEOWNERS"
    SPECIFICATION_FOLDERS: ClassVar[Tuple[str, ...]] = ("docs/specs", "docs/specifications", "specs", "specifications")
    PAGE_PLACES: ClassVar[Tuple[str, ...]] = ("index.html", "public/index.html", "src/index.html")
    def __init__(self, tree: ProjectTree, logger: Optional[Logger] = None) -> None
    def hooks(self) -> List[FileFinding]: the HOOK_PLACES that exist, then each file of .git/hooks that does not end with .sample
    def code_owners(self) -> List[FileFinding]: OWNER_FILE at the root, in docs/ and in each hidden top-level folder but .git
    def specifications(self) -> List[str]: the SPECIFICATION_FOLDERS that hold a file, relative POSIX, no trailing slash
    def front_ends(self, languages: List[LanguageFinding]) -> List[str]: the recognised folders that hold one of PAGE_PLACES, sorted, no duplicate

Used, built by other tasks
  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root: Path): root, gaps, files() -> List[str] (relative POSIX), finding(path: Path, found_by: Optional[str] = None) -> Optional[FileFinding] (a folder ends with "/" and holds its file count, None when missing or unreadable)
  hscaffold.model.module.adoption.scan.file.file.FileFinding(path, file_count=1, found_by=None)
  hscaffold.model.module.adoption.scan.language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[])

### <a id="k11"></a>K11: Tests of the remote reader and the Git host finder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K28](#k28) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/scan/host/remote/test_remote.py`
- `tests/module/adoption/scan/host/test_host.py`

**Done when:** `uv run pytest tests/module/adoption/scan/host -n 2` fails only because the modules and members of the interface do not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests of the reading of the Git remote and of the adapter that claims it, before their code.

Specifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).

Use real repositories made with the Git command in `tmp_path`, coroutines run with `asyncio.run`, and `ThrowAwayPackage` (tests/extension/registry/throw_away_package.py) for third-party adapters.

Cover:
- `TestRemoteReader`: https, ssh and scp-like addresses, a port, a trailing `.git`, `origin` preferred over another remote, a local path and a `file://` remote with no address;
- acceptance criterion 6: a user, a password or a token in the address is in neither the answer nor `caplog`;
- acceptance criterion 5: no remote, and no repository at all, both give `HostFinding()`;
- a broken repository (`.git` present, unusable) raises `SEGitError`;
- `TestHostFinder`: each shipped host claimed, an unclaimed host given with its address and no adapter, a third-party adapter claiming its host, an adapter that raises (gap, the others asked, host `None` when nobody else claims), two adapters claiming one remote (host `None` and a gap naming both), a failing Git (host `None` and a gap), and the CI files with the adapter that named them.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.host.remote.remote
  class RemoteReader
    PREFERRED: ClassVar[str] = "origin"
    def __init__(self, root: Path, process: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None
    async def read(self) -> HostFinding: adapter_id and adapter_name are None, remote is the remote's name (PREFERRED, else the first by name), address is "&lt;host>/&lt;path>" with no scheme, user, password, port, query or trailing ".git", None for a local or file:// remote. HostFinding() when the folder is no repository or has no remote.
      Runs local Git commands only (rev-parse, remote, config --get), never one that reaches the network.
      Raises SEGitError when Git is missing, or fails while the root holds a .git.

Module hscaffold.module.adoption.scan.host.host
  class HostFinder
    def __init__(self, registry: Registry, tree: ProjectTree, reader: Optional[RemoteReader] = None, logger: Optional[Logger] = None) -> None
    gaps: List[ScanGap]  (property: those of the adapters and of the remote, part GIT_HOST)
    def ci_files(self) -> List[FileFinding]: the ci_files(tree.root) of every adapter, through tree.finding(path, name), sorted by path, one entry per path
    async def host(self) -> Optional[HostFinding]
      The remote with the registered name and the DISPLAY_NAME (the name when empty) of the one adapter whose claims_remote(&lt;host name>) is True. With no remote or no host name, HostFinding as read. With no claim, the remote with no adapter. None, with a gap, when Git fails, when two adapters claim it, or when nobody claims it and an adapter failed.
    Adapters are built with (GitConfig(host=...), GitCaller.AGENT), the host being the registered name when GitHost knows it, else GitHost.PLAIN.

Used, existing
  hscaffold.core.git.process.process.GitProcess: async call(arguments, cwd) -> str, async probe(arguments, cwd) -> Tuple[int, str]; SEGitError
  GitConfig in hscaffold.model.core.config.git.config, GitHost in hscaffold.model.core.config.git.enums, GitCaller in hscaffold.model.extension.adapter.git.enums
  Registry(contracts=None, paths=None) in hscaffold.extension.registry.registry, RegistryKind.GIT_HOST in hscaffold.model.extension.registry.enums
Used, built by other tasks
  GitHostAdapter (hscaffold.extension.adapter.git.host): DISPLAY_NAME: ClassVar[str], claims_remote(host: str) -> bool, ci_files(root: Path) -> List[Path]
  hscaffold.module.adoption.scan.plugin.plugin.PluginRoll(registry, kind, part, build: Callable[[str, Type[PluginT]], PluginT]): gaps, ask(question: Callable[[str, PluginT], AnswerT]) -> List[Tuple[str, AnswerT]]
  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root: Path): root, gaps, files() -> List[str], finding(path: Path, found_by: Optional[str] = None) -> Optional[FileFinding]
  Under hscaffold.model.module.adoption.scan: enums (GapKind.NOT_SCANNED, ScanPart.GIT_HOST), gap.gap.ScanGap(kind, part, subject, reason), host.host.HostFinding(adapter_id=None, adapter_name=None, remote=None, address=None), file.file.FileFinding(path, file_count=1, found_by=None)

### <a id="k12"></a>K12: Tests of the whole scan

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K29](#k29) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/scan/test_scan.py`
- `tests/module/adoption/scan/test_neutrality.py`

**Done when:** `uv run pytest tests/module/adoption/scan/test_scan.py tests/module/adoption/scan/test_neutrality.py -n 2` fails only because the module of the interface does not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests of `ProjectScan`, which puts the finders together, before its code.

Specifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [BR-F2-01](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).

Cover:
- `test_scan.py`, `TestProjectScan`: a TypeScript project in a real Git repository with a remote, a CI file, a `CLAUDE.md`, a hook, a `CODEOWNERS` and a `docs/specs/` folder fills each field. The duration comes from the clock given. An empty folder gives an empty result. The names, bytes and modification times of the whole folder, `.git` included, are the same after the scan (criterion 2). The gaps of every finder are in the result, each once.
- `test_neutrality.py`, `TestScanNeutrality` (criterion 8): no file of src/hscaffold/module/adoption/ holds the registered name of a shipped pack or adapter as a string literal (read the names from `Registry`, parse with `ast`, leave docstrings out, and leave out the names `plain`, `generic` and `none`, which are ordinary words), and none imports `hscaffold.extension.pack.<name>` or `hscaffold.extension.adapter.<kind>.<name>`.
Run coroutines with `asyncio.run`.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.scan
  class ProjectScan
    def __init__(self, root: Path, registry: Optional[Registry] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None
      registry: a Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]) when None. clock: time.monotonic when None, read once before and once after the scan.
    async def scan(self) -> ScanResult: reads only, writes nothing, makes no network call, and never raises for a pack, an adapter, a file or Git that fails: each is a gap of the result.

Used, built by other tasks
  hscaffold.model.module.adoption.scan.result.result.ScanResult: root: Path, duration_s: float, languages: List[LanguageFinding], host: Optional[HostFinding], ci_files, hooks and code_owners: List[FileFinding], ai_tools: List[ToolFinding], specifications: List[str], front_ends: List[str], gaps: List[ScanGap], is_empty() -> bool
  Findings: LanguageFinding(id, name, folders, package_manager, config_files), HostFinding(adapter_id, adapter_name, remote, address), FileFinding(path, file_count, found_by), ToolFinding(id, name, files), ScanGap(kind, part, subject, reason)
  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root): root, gaps
  hscaffold.module.adoption.scan.language.language.LanguageFinder(registry, tree): find() -> List[LanguageFinding], gaps
  hscaffold.module.adoption.scan.tool.tool.ToolFinder(registry, tree): find() -> List[ToolFinding], gaps
  hscaffold.module.adoption.scan.place.place.PlaceFinder(tree): hooks(), code_owners() -> List[FileFinding], specifications() -> List[str], front_ends(languages) -> List[str]
  hscaffold.module.adoption.scan.host.host.HostFinder(registry, tree): ci_files() -> List[FileFinding], async host() -> Optional[HostFinding], gaps

### <a id="k13"></a>K13: Tests of the scan results screen

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K30](#k30) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/scan/view/test_view.py`

**Done when:** `uv run pytest tests/module/adoption/scan/view -n 2` fails only because the module of the interface does not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests of the scan results as the terminal shows them, before the code.

Specifications: [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md) (read every state it shows), [Platforms](docs/specs/05-non-functional/platforms.md).

One class `TestScanView`. Build `ScanResult` values by hand and read stdout in plain mode, as the tests of the other views do (see tests/core/terminal/output/ for how a plain console is made). Cover:
- a full result: every row, two languages with their managers, the Git host with its remote, a folder with its file count;
- `none` for each part with nothing, and no GUI row without a front end;
- `plain Git` with no remote, and `plain Git (origin: git.example.org/team/app)` for a remote no adapter claims;
- `not scanned` for a part that failed and found nothing, with the adapter and its reason under `Not read`;
- an unreadable file under `Not read` with its reason;
- an AI tool file shared by two tools printed once;
- forward slashes only.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.view.view
  class ScanView(TerminalView[ScanResult])  (constructor of the base: console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)
    def display(self, shown: ScanResult) -> None, which prints in this order:
      header("adopt", "&lt;name of the root folder>  [1/4 Scan]")
      "Scanned &lt;root, forward slashes> in &lt;duration with one decimal> s. Nothing was written."
      a table of two columns, the labels being: Languages, Git host, CI, Hooks, Code owners, AI tool files, Specifications, GUI
        Languages: "&lt;name> (&lt;manager>)", or "&lt;name>", joined by ", "
        Git host: "&lt;adapter name> (&lt;remote>: &lt;address>)", "plain Git (&lt;remote>: &lt;address>)" or "plain Git"
        file rows: the paths joined by ", ", a folder as "&lt;path>/ (&lt;n> files)"
        "none" when nothing was found, "not scanned" when nothing was found and the part has a NOT_SCANNED gap. The GUI row is left out when there is no front end. The CI row follows the gaps of GIT_HOST.
      the section "Will be read for rules": rows "AI tool instructions", "Linter and formatter" (the config files of the languages) and "CI, hooks, owners", then "Branch protection" with "skipped, the scan makes no network call"
      the section "Not read", only with a gap: one LineKind.WARNING line per gap, "&lt;subject>: &lt;reason>", with "not scanned: " before the reason for a NOT_SCANNED gap

Used, existing
  hscaffold.core.terminal.output.view.view.TerminalView; hscaffold.core.terminal.output.console.console.TerminalConsole(probe, theme): header(command, title), line(kind, text), text(text, role=None), table(rows, headers); LineKind in hscaffold.core.terminal.output.theme.enums
Used, built by other tasks, under hscaffold.model.module.adoption.scan
  result.result.ScanResult(root, duration_s=0.0, languages=[], host=None, ci_files=[], hooks=[], code_owners=[], ai_tools=[], specifications=[], front_ends=[], gaps=[])
  language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[]); host.host.HostFinding(adapter_id=None, adapter_name=None, remote=None, address=None); file.file.FileFinding(path, file_count=1, found_by=None); tool.tool.ToolFinding(id, name, files); gap.gap.ScanGap(kind, part, subject, reason); enums.GapKind (NOT_READ, NOT_SCANNED); enums.ScanPart (AI_TOOL, CI, CODE_OWNER, FILE, GIT_HOST, HOOK, LANGUAGE)

### <a id="k14"></a>K14: Tests of the base and the factory of an adopt step

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K31](#k31) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/step/test_step.py`
- `tests/module/adoption/step/recording_step.py`
- `tests/module/adoption/step/factory/test_factory.py`

**Done when:** `uv run pytest tests/module/adoption/step/test_step.py tests/module/adoption/step/factory -n 2` fails only because the modules of the interface do not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests of the base class of the steps of `adopt` and of their factory, before their code.

Specifications: [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md). Rules: AGENT.md, Lifecycle and factories.

- `recording_step.py`: a stand-in `RecordingStep(AdoptStep)`, alone in its file, with `STAGE = AdoptStage.INSTRUCTION`, whose `perform` notes in the state or on itself that it ran.
- `test_step.py`, `TestAdoptStep`: `execute()` runs `perform` once, `exit_code` starts at `SUCCESS`, `close` is safe without `initialize`, an error of `perform` passes through, and a step without `perform` cannot be created.
- `test_factory.py`, `TestAdoptStepFactory`: `create()` gives a new step of the class given, on the same state, console and registry.
Run coroutines with `asyncio.run`.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.step.step
  class AdoptStep(AsyncRunnable), abstract
    STAGE: ClassVar[AdoptStage]  (declared by each concrete step)
    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None
    exit_code: ExitCode = ExitCode.SUCCESS  (read after the run; any other value stops the flow)
    async def initialize(self) -> None: nothing to acquire by default
    async def run(self) -> None: awaits perform()
    async def close(self) -> None: nothing to release by default
    @abstractmethod async def perform(self) -> None: the work of one step

Module hscaffold.module.adoption.step.factory.factory
  class AdoptStepFactory(RunnableFactory[AdoptStep])
    def __init__(self, step_class: Type[AdoptStep], state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None
    def create(self) -> AdoptStep

Used, existing
  hscaffold.core.runnable.asynchronous.AsyncRunnable (execute()); hscaffold.core.runnable.factory.factory.RunnableFactory; hscaffold.core.terminal.output.console.console.TerminalConsole; hscaffold.extension.registry.registry.Registry; ExitCode in hscaffold.core.exception.enums
Used, built by other tasks
  hscaffold.model.module.adoption.state.state.AdoptState(root: Path, scan=None, rules=[])
  hscaffold.model.module.adoption.step.enums.AdoptStage: SCAN, INSTRUCTION, LINTER, PIPELINE, INFERENCE, MERGE, REVIEW, INSTALL

### <a id="k15"></a>K15: Tests of the scan step and the registry of steps

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K32](#k32) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/scan/step/test_step.py`
- `tests/module/adoption/step/registry/test_registry.py`
- `tests/module/adoption/step/registry/late_step.py`

**Done when:** `uv run pytest tests/module/adoption/scan/step tests/module/adoption/step/registry -n 2` fails only because the modules of the interface do not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests of the first step of `adopt` and of the registry through which the later tickets add theirs, before their code.

Specifications: [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md), [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).

- `scan/step/test_step.py`, `TestScanStep`: the result is put in the state and printed. An empty folder raises `SEAdoptionNothingFoundError`, whose cause names the folder and whose action names `hscaffold init`. A folder with nothing but a gap does not raise.
- `step/registry/late_step.py`: a stand-in step alone in its file, for the stage `INSTRUCTION`.
- `step/registry/test_registry.py`, `TestAdoptStepRegistry`: the default holds the scan step only. A step registered later comes after the scan, whatever the order of registration (criterion 10). A second step for one stage is refused and names the stage. Two registries share nothing.
Run coroutines with `asyncio.run`.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.step.step
  class ScanStep(AdoptStep): STAGE = AdoptStage.SCAN
    async def perform(self) -> None: runs ProjectScan(state.root, registry).scan(). When the result is_empty(), logs at ERROR and raises SEAdoptionNothingFoundError("Nothing found in &lt;root, forward slashes>.", 'Run "hscaffold init" to set up a new project.'). Else sets state.scan and displays it with ScanView(console).

Module hscaffold.module.adoption.step.registry.registry
  class AdoptStepRegistry
    STEPS: ClassVar[Tuple[Type[AdoptStep], ...]] = (ScanStep,)  (a later ticket adds its step here)
    def __init__(self, steps: Optional[Sequence[Type[AdoptStep]]] = None, logger: Optional[Logger] = None) -> None  (STEPS when None)
    def register(self, step_class: Type[AdoptStep]) -> None: raises SEAdoptionDuplicateStepError when its STAGE has a step already
    def steps(self) -> List[Type[AdoptStep]]: in the order of the members of AdoptStage

Used, built by other tasks
  hscaffold.module.adoption.step.step.AdoptStep(state: AdoptState, console: TerminalConsole, registry: Registry, logger=None): STAGE: ClassVar[AdoptStage], exit_code: ExitCode, abstract async perform() -> None, execute() of AsyncRunnable
  hscaffold.module.adoption.scan.scan.ProjectScan(root: Path, registry: Optional[Registry] = None): async scan() -> ScanResult
  hscaffold.module.adoption.scan.view.view.ScanView(console).display(result)
  hscaffold.module.adoption.exception: SEAdoptionDuplicateStepError, SEAdoptionNothingFoundError, each with .cause and .action
  hscaffold.model.module.adoption.state.state.AdoptState(root: Path, scan=None, rules=[]); hscaffold.model.module.adoption.step.enums.AdoptStage: SCAN, INSTRUCTION, LINTER, PIPELINE, INFERENCE, MERGE, REVIEW, INSTALL
Existing: hscaffold.extension.registry.registry.Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]); hscaffold.core.terminal.output.console.console.TerminalConsole

### <a id="k16"></a>K16: Tests of the adopt flow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K33](#k33) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/flow/test_flow.py`
- `tests/module/adoption/flow/following_step.py`
- `tests/module/adoption/flow/stopping_step.py`

**Done when:** `uv run pytest tests/module/adoption/flow -n 2` fails only because the module of the interface does not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests of the flow of `hscaffold adopt`, before its code.

Specifications: [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md), [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md), [BR-F2-01](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md).

`following_step.py` and `stopping_step.py` each hold one stand-in step: one that notes that it ran, and one that sets `exit_code` to `FAILURE`.

`test_flow.py`, `TestAdoptFlow`. Cover:
- `--scan-only` ends with 0 after the scan, asks nothing, and runs no later step;
- with no later step, the flow says so, asks nothing and ends with 0;
- criterion 10: a step registered later runs after the scan;
- an interactive terminal is asked once. `n` ends with 0 and runs nothing more; an empty line goes on. Feed the answers as tests/core/terminal/prompt/ does;
- a terminal that is not interactive goes on without a question;
- a step whose exit code is not 0 stops the flow with that code;
- a project that already holds `harness.yaml`, or `.hscaffold/manifest.json`, is not scanned: the output names `hscaffold upgrade` and `hscaffold doctor`, and the code is 0;
- an empty folder raises `SEAdoptionNothingFoundError`;
- nothing is written in any case.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.flow.flow
  class AdoptFlow
    QUESTION: ClassVar[str] = "continue to the extraction?"
    ANSWER_FROM: ClassVar[str] = "--scan-only"
    CANCELLED_LINE: ClassVar[str] = "Adoption cancelled. Nothing was written."
    MANAGED_LINE: ClassVar[str] = 'This project is already managed. Run "hscaffold upgrade" to update it, or "hscaffold doctor" to check it.'
    NO_STEP_LINE: ClassVar[str] = "The extraction of the rules is not built yet. Nothing was written."
    def __init__(self, folder: Optional[Path] = None, scan_only: bool = False, registry: Optional[Registry] = None, steps: Optional[AdoptStepRegistry] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
      folder: the current folder when None, resolved. registry: Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]) when None.
    async def adopt(self) -> ExitCode
      1. harness.yaml or .hscaffold/manifest.json in the folder: prints MANAGED_LINE, SUCCESS.
      2. Runs the steps in the order of steps.steps(), each built by AdoptStepFactory(...).create() and run by execute(), all on one AdoptState. A step whose exit_code is not SUCCESS ends the flow with it.
      3. After the scan: SUCCESS when scan_only. NO_STEP_LINE and SUCCESS when no step follows. Else, only when console.probe.is_interactive(), ConfirmPrompt(console, QUESTION, ANSWER_FROM).ask(): ConfirmAnswer.NO gives SUCCESS.
      4. KeyboardInterrupt: prints CANCELLED_LINE, ExitCode.CANCELLED. Errors of a step pass unchanged.

Used, existing
  TerminalConsole in hscaffold.core.terminal.output.console.console; ConfirmPrompt in hscaffold.core.terminal.prompt.confirm; ConfirmAnswer in hscaffold.core.terminal.prompt.enums; ExitCode in hscaffold.core.exception.enums; Registry in hscaffold.extension.registry.registry
Used, built by other tasks
  hscaffold.module.adoption.step.step.AdoptStep(state, console, registry, logger=None): STAGE: ClassVar[AdoptStage], exit_code: ExitCode, abstract async perform() -> None
  hscaffold.module.adoption.step.factory.factory.AdoptStepFactory(step_class, state, console, registry).create() -> AdoptStep
  hscaffold.module.adoption.step.registry.registry.AdoptStepRegistry(steps: Optional[Sequence[Type[AdoptStep]]] = None): register(step_class), steps() -> List[Type[AdoptStep]]; the default holds the scan step
  hscaffold.module.adoption.exception.SEAdoptionNothingFoundError
  hscaffold.model.module.adoption.state.state.AdoptState(root, scan=None, rules=[]); hscaffold.model.module.adoption.step.enums.AdoptStage: SCAN, INSTRUCTION, LINTER, PIPELINE, INFERENCE, MERGE, REVIEW, INSTALL

### <a id="k17"></a>K17: Acceptance tests of hscaffold adopt

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K34](#k34) |

**Files** (only this task may change them in its wave):

- `tests/command/adoption/test_adopt.py`
- `tests/command/adoption/test_failure.py`
- `tests/command/adoption/sample_project.py`
- `tests/command/test_hscaffold.py`

**Done when:** `uv run pytest tests/command/adoption tests/command/test_hscaffold.py -n 2` loads and fails only because the command `adopt` does not exist yet, and `uv run ruff check tests/command` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the acceptance tests of the command, run as a person runs it, before its code.

Specifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md), [BR-F2-01](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [BR-F2-02](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [Platforms](docs/specs/05-non-functional/platforms.md).

- `sample_project.py`: one class `SampleProject` that builds, in a folder given, a Python sample (uv) and a TypeScript sample (pnpm), each a real Git repository with a remote, a CI file and AI tool files. tests/core/git/sample_repository.py shows how.
- `test_adopt.py`, `TestAdoptCommand`, criteria 1, 2, 5 and 8: each sample's languages, managers, Git host, CI files and AI tool files are printed. The hash of the whole folder (names, bytes, `.git` included) is the same before and after. A repository with no remote prints `plain Git`. A pack installed with `ThrowAwayPackage` (tests/extension/registry/throw_away_package.py) is listed.
- `test_failure.py`, `TestAdoptFailure`, criteria 3, 4, 6 and 7: an empty folder exits with a code that is not 0, writes nothing and names `hscaffold init`. An unreadable file is listed with its reason (skip when `os.access` still says readable). A fake token in a scanned file and in the remote address is in neither stdout, stderr nor the log file at level `DEBUG`, while the file's path is printed. A throw-away pack that raises is named, its part is marked `not scanned`, and the exit code is 0.
- `tests/command/test_hscaffold.py`: add one test that `adopt` is registered with its help. Keep the others.

Run the installed console script as a child process, as tests/command/test_second_run.py does, so that the tests run the same on the three systems. Build fake tokens by joining two strings.

Interface (the tests and the code meet on it): Command line: hscaffold adopt [--scan-only], run in the project's folder
  Exit codes: 0 after the scan or for a project already managed, 1 when nothing is found, 2 for a usage error, 130 when cancelled.
  stdout holds "Scanned &lt;root> in &lt;n> s. Nothing was written.", then the rows Languages, Git host, CI, Hooks, Code owners, AI tool files and Specifications, for example "Python (uv)", "TypeScript (pnpm)", "GitHub (origin: github.com/acme/acme-api)", "plain Git", "not scanned" and "none". Gaps are under "Not read".
  stderr holds, for an empty folder, "Nothing found in &lt;path>." and 'Run "hscaffold init" to set up a new project.'

Module hscaffold.command.adoption.adopt
  class AdoptCommand(LifecycleCommand)
    NAME: ClassVar[str] = "adopt"; HELP: ClassVar[str]; SCAN_ONLY_HELP: ClassVar[str]
    def __init__(self, logger: Optional[Logger] = None) -> None
    def callback(self) -> Callable[..., None]: gives self.adopt
    def adopt(self, ctx: typer.Context, scan_only: bool = False) -> None  (option --scan-only): leaves with the code of asyncio.run(AdoptFlow(scan_only=scan_only).adopt())

Module hscaffold.command.hscaffold, HscaffoldCommand.application() registers AdoptCommand()

Used, built by another task: hscaffold.module.adoption.flow.flow.AdoptFlow(folder: Optional[Path] = None, scan_only: bool = False, registry=None, steps=None, console=None, logger=None), async adopt() -> ExitCode
Existing: hscaffold.command.lifecycle.lifecycle.LifecycleCommand (NAME, HELP, abstract callback(), register(app), _leave(ctx, code))

### <a id="k18"></a>K18: Rule source model and secret check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K19](#k19), [K20](#k20), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/adoption/__init__.py`
- `src/hscaffold/model/module/adoption/rule/__init__.py`
- `src/hscaffold/model/module/adoption/rule/secret/__init__.py`
- `src/hscaffold/model/module/adoption/rule/secret/secret.py`
- `src/hscaffold/model/module/adoption/rule/source/__init__.py`
- `src/hscaffold/model/module/adoption/rule/source/enums.py`
- `src/hscaffold/model/module/adoption/rule/source/source.py`
- `src/hscaffold/model/module/adoption/rule/source/exception/__init__.py`
- `src/hscaffold/model/module/adoption/rule/source/exception/rule_source_exceptions.py`

**Done when:** `uv run pytest tests/model/module/adoption/rule/source tests/model/module/adoption/rule/secret tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Write the model that says where an extracted rule comes from, and the check that keeps a secret out of it.

Specifications: [E-F2-02](docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), [BR-F2-02](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [repository layout](docs/specs/03-technical/repository-layout.md). Rules: AGENT.md, Pydantic models, Exceptions, Messages.

- Follow the shape of src/hscaffold/model/module/lifecycle/change/change.py and its `exception/` package. Take the kebab-case aliases from `HarnessSection` in src/hscaffold/model/core/config/.
- Every field has its description and its `mode="before"` validator with its own exception.
- `RelativePath` in src/hscaffold/model/extension/pack/relative/path/path.py checks a relative path.
- The check of `path` against `kind` and the order of the lines go in a `model_validator(mode="after")`.
- The model layer imports only `hscaffold.model` and `hscaffold.core.exception`, and never logs.
- This task owns the empty `__init__.py` of `adoption/` and of `rule/`.

Interface (the tests and the code meet on it): Module hscaffold.model.module.adoption.rule.source.enums
  @unique class RuleSourceKind(StrEnum): AI_INSTRUCTION="ai-instruction", BRANCH_PROTECTION="branch-protection", CI="ci", CODEOWNERS="codeowners", HOOK="hook", INFERRED="inferred", LINTER_CONFIG="linter-config"

Module hscaffold.model.module.adoption.rule.secret.secret
  class SecretText (plain class, no logging)
    TOKEN_PREFIXES: ClassVar[Tuple[str, ...]] = ("ghp_", "gho_", "ghu_", "ghs_", "ghr_", "github_pat_", "glpat-", "xoxb-", "xoxp-", "ATATT")
    WORD_LENGTH_MIN: ClassVar[int] = 32
    def holds_secret(self, text: str) -> bool
      True when a word starts with a token prefix followed by at least one character, or when a run of letters and digits of WORD_LENGTH_MIN characters or more mixes both.

Module hscaffold.model.module.adoption.rule.source.source
  class RuleSource(BaseModel): extra="forbid", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too
    EXCERPT_LENGTH_MAX: ClassVar[int] = 200; LINE_MIN: ClassVar[int] = 1
    kind: RuleSourceKind (required)
    path: str (required: relative POSIX path, or the host resource when kind is BRANCH_PROTECTION)
    line_start: Optional[int] = None  (alias line-start)
    line_end: Optional[int] = None  (alias line-end, needs line_start and is >= it)
    setting: Optional[str] = None
    excerpt: Optional[str] = None
    read_by: str (required, alias read-by)
    tool: Optional[str] = None
  Texts are stripped, and an empty one is refused. A refusal of a text that holds a secret never quotes it.

Package hscaffold.model.module.adoption.rule.source.exception (file rule_source_exceptions.py)
  SEInvalidRuleSourceException(SEInvalidModelException), then its subclasses SERuleSourceInvalidExcerpt, SERuleSourceInvalidKind, SERuleSourceInvalidLineEnd, SERuleSourceInvalidLineStart, SERuleSourceInvalidPath, SERuleSourceInvalidReadBy, SERuleSourceInvalidSetting, SERuleSourceInvalidTool
  Each takes (cause: str, action: str), and the cause reads "Invalid &lt;kebab-case field>...". A missing required key gives pydantic's ValidationError.

### <a id="k22"></a>K22: Git host adapters claim a remote and name their CI files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K38](#k38), [K39](#k39), [K40](#k40), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/host.py`
- `src/hscaffold/extension/adapter/git/github/github.py`
- `src/hscaffold/extension/adapter/git/gitlab/gitlab.py`
- `src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py`

**Done when:** `uv run pytest tests/extension/adapter/git tests/contract/git tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Give the Git host adapters two optional operations with a default, so that a scan can ask which adapter claims a remote and which CI files it knows.

Specifications: [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) (Versioning), [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).

- The two methods are written once, in the base. The three adapters only declare their values.
- Leave `OPERATIONS`, `CONTRACT` and the version as they are: tests/extension/adapter/git/test_host.py pins them.
- Keep the existing constant `CI_FOLDER` of the GitHub adapter.
- List each new constant under `Attributes:`.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.git.host, class GitHostAdapter (existing, constructor (config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger=None)), new members, neither abstract nor listed in OPERATIONS or CONTRACT:
  DISPLAY_NAME: ClassVar[str] = ""
  REMOTE_HOSTS: ClassVar[Tuple[str, ...]] = ()
  CI_PATHS: ClassVar[Tuple[str, ...]] = ()  (glob patterns relative to the project root)
  def claims_remote(self, host: str) -> bool: True when host, lower-cased and stripped, is one of REMOTE_HOSTS or a sub-domain of one. Only the host name is given, never the address.
  def ci_files(self, root: Path) -> List[Path]: the existing files matching CI_PATHS, as root-joined paths, sorted, without duplicates. It reads no content and writes nothing.

Values
  hscaffold.extension.adapter.git.github.github.GitHubAdapter: DISPLAY_NAME="GitHub", REMOTE_HOSTS=("github.com",), CI_PATHS=(".github/workflows/*.yml", ".github/workflows/*.yaml")
  hscaffold.extension.adapter.git.gitlab.gitlab.GitLabAdapter: DISPLAY_NAME="GitLab", REMOTE_HOSTS=("gitlab.com",), CI_PATHS=(".gitlab-ci.yml",)
  hscaffold.extension.adapter.git.bitbucket.bitbucket.BitbucketAdapter (keep the existing class name of the file): DISPLAY_NAME="Bitbucket", REMOTE_HOSTS=("bitbucket.org",), CI_PATHS=("bitbucket-pipelines.yml",)
  The plain adapter is unchanged and inherits the defaults.

### <a id="k23"></a>K23: Recognition of a Python project

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K06](#k06) | [K41](#k41), [K34](#k34) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/python/recognition/__init__.py`
- `src/hscaffold/extension/pack/python/recognition/recogniser.py`
- `src/hscaffold/extension/pack/python/python.py`

**Done when:** `uv run pytest tests/extension/pack/python/recognition tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass. Once the run has given the file of `PythonPack` to this task and the wiring is in, `uv run pytest tests/extension/pack/python tests/contract/language -n 2` passes too.

**Brief:**

Write the class that recognises a Python project from its marker files.

Specifications: [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).

- Read `recognise` of the TypeScript pack for the behaviour, and import nothing from it: a pack never imports another pack.
- Read TOML with `tomllib`. The engine supports Python 3.11, which has it.

THE WIRING IS IN A FILE THIS TASK DOES NOT OWN. `PythonPack.recognise` is in the module `python.py` of src/hscaffold/extension/pack/python/, which the open ticket T5.28 holds, so no task of this plan lists it. Finish and test the recogniser first. Then report that file in `blocked_by` (docs/harness/rules/tkt-19.md), with the change it needs: import `PythonRecogniser`, and make `recognise(folder)` return `PythonRecogniser().recognise(folder)`, with its docstring. Do not edit the file unless the run gives it to you, and do not work around it.

Interface (the tests and the code meet on it): Module hscaffold.extension.pack.python.recognition.recogniser
  class PythonRecogniser
    MARKERS: ClassVar[Tuple[str, ...]] = ("pyproject.toml", "setup.py", "requirements.txt", "Pipfile")
    SKIPPED: ClassVar[FrozenSet[str]] = frozenset({"node_modules", "venv", "__pycache__"})  (hidden folders are skipped too)
    LOCK_FILES: ClassVar[Dict[str, str]] = {"uv.lock": "uv", "poetry.lock": "poetry", "pdm.lock": "pdm", "Pipfile.lock": "pipenv"}
    TOOL_TABLES: ClassVar[Tuple[str, ...]] = ("uv", "poetry", "pdm")
    def __init__(self, logger: Optional[Logger] = None) -> None
    def recognise(self, folder: Path) -> Optional[PackRecognition]
      folders: ["."] when a marker is at the root, else the sorted names of the direct sub-folders that hold one. None when there is none.
      package_manager: from the first folder that tells it, root first: a lock file, then a [tool.&lt;name>] table of pyproject.toml, then "pipenv" for a Pipfile, then "pip" for requirements.txt, else None.
      An unreadable or invalid pyproject.toml is a WARNING that names only the error's type, and the folder stays recognised.

Existing: hscaffold.model.extension.pack.recognition.recognition.PackRecognition(folders: List[str], package_manager: Optional[str])

Module hscaffold.extension.pack.python.python, class PythonPack (existing)
  def recognise(self, folder: Path) -> Optional[PackRecognition]: gives PythonRecogniser().recognise(folder)

### <a id="k19"></a>K19: Extracted rule model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K18](#k18) | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/adoption/rule/enums.py`
- `src/hscaffold/model/module/adoption/rule/rule.py`
- `src/hscaffold/model/module/adoption/rule/exception/__init__.py`
- `src/hscaffold/model/module/adoption/rule/exception/extracted_rule_exceptions.py`

**Done when:** `uv run pytest tests/model/module/adoption/rule tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Write the model of a rule extracted from an existing project, which every extractor of P7 fills.

Specifications: [E-F2-01](docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), [BR-F2-02](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md). Rules: AGENT.md, Pydantic models, Exceptions, Messages.

- Follow src/hscaffold/model/module/adoption/rule/source/source.py, its sibling.
- Every field has its description and its `mode="before"` validator with its own exception. The check of `enforced` against `enforcers`, and of `conflicts_with` against `id`, go in a `model_validator(mode="after")`.
- The message of a refused statement never quotes it when it holds a secret.
- The model layer never logs.

Interface (the tests and the code meet on it): Module hscaffold.model.module.adoption.rule.enums
  @unique class ExtractedRuleOrigin(StrEnum): BRANCH_PROTECTION="branch-protection", CI="ci", CODEOWNERS="codeowners", HOOK="hook", INFERRED="inferred", INSTRUCTION="instruction", LINTER="linter"
  @unique class ExtractedRuleStatus(StrEnum): CONFIRMED="confirmed", EDITED="edited", EXTRACTED="extracted", PROPOSED="proposed", REJECTED="rejected"

Module hscaffold.model.module.adoption.rule.rule
  class ExtractedRule(BaseModel): extra="forbid", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too
    ID_PATTERN: ClassVar[str] = r"AR-\d{2,}" (full match)
    id: str (required)
    statement: str (required, stripped, not empty, refused when SecretText().holds_secret(value))
    original_statement: Optional[str] = None  (alias original-statement, same secret check)
    origin: ExtractedRuleOrigin (required)
    status: ExtractedRuleStatus = ExtractedRuleStatus.EXTRACTED
    sources: List[RuleSource] (required, at least one)
    enforcers: List[str] = []
    enforced: bool = False  (True with no enforcer is refused)
    language: Optional[str] = None
    conflicts_with: List[str] = []  (alias conflicts-with, ids of ID_PATTERN, never its own id)
    decided_by: Optional[str] = None  (alias decided-by)

Package hscaffold.model.module.adoption.rule.exception (file extracted_rule_exceptions.py)
  SEInvalidExtractedRuleException(SEInvalidModelException), then its subclasses SEExtractedRuleInvalidConflictsWith, SEExtractedRuleInvalidDecidedBy, SEExtractedRuleInvalidEnforced, SEExtractedRuleInvalidEnforcers, SEExtractedRuleInvalidId, SEExtractedRuleInvalidLanguage, SEExtractedRuleInvalidOrigin, SEExtractedRuleInvalidOriginalStatement, SEExtractedRuleInvalidSources, SEExtractedRuleInvalidStatement, SEExtractedRuleInvalidStatus
  Each takes (cause: str, action: str), and the cause reads "Invalid &lt;kebab-case field>...". A missing required key gives pydantic's ValidationError.

Used, built by another task
  hscaffold.model.module.adoption.rule.source.source.RuleSource(kind=RuleSourceKind.CI, path="ci.yml", line_start=3, read_by="ci"), with RuleSourceKind in hscaffold.model.module.adoption.rule.source.enums
  hscaffold.model.module.adoption.rule.secret.secret.SecretText().holds_secret(text: str) -> bool

### <a id="k20"></a>K20: Scan finding models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K18](#k18) | [K21](#k21), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/adoption/scan/__init__.py`
- `src/hscaffold/model/module/adoption/scan/enums.py`
- `src/hscaffold/model/module/adoption/scan/file/__init__.py`
- `src/hscaffold/model/module/adoption/scan/file/file.py`
- `src/hscaffold/model/module/adoption/scan/file/exception/__init__.py`
- `src/hscaffold/model/module/adoption/scan/file/exception/file_finding_exceptions.py`
- `src/hscaffold/model/module/adoption/scan/gap/__init__.py`
- `src/hscaffold/model/module/adoption/scan/gap/gap.py`
- `src/hscaffold/model/module/adoption/scan/gap/exception/__init__.py`
- `src/hscaffold/model/module/adoption/scan/gap/exception/scan_gap_exceptions.py`
- `src/hscaffold/model/module/adoption/scan/language/__init__.py`
- `src/hscaffold/model/module/adoption/scan/language/language.py`
- `src/hscaffold/model/module/adoption/scan/language/exception/__init__.py`
- `src/hscaffold/model/module/adoption/scan/language/exception/language_finding_exceptions.py`
- `src/hscaffold/model/module/adoption/scan/host/__init__.py`
- `src/hscaffold/model/module/adoption/scan/host/host.py`
- `src/hscaffold/model/module/adoption/scan/host/exception/__init__.py`
- `src/hscaffold/model/module/adoption/scan/host/exception/host_finding_exceptions.py`
- `src/hscaffold/model/module/adoption/scan/tool/__init__.py`
- `src/hscaffold/model/module/adoption/scan/tool/tool.py`
- `src/hscaffold/model/module/adoption/scan/tool/exception/__init__.py`
- `src/hscaffold/model/module/adoption/scan/tool/exception/tool_finding_exceptions.py`

**Done when:** `uv run pytest tests/model/module/adoption/scan/test_enums.py tests/model/module/adoption/scan/file tests/model/module/adoption/scan/gap tests/model/module/adoption/scan/language tests/model/module/adoption/scan/host tests/model/module/adoption/scan/tool tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Write the five small models that hold what the scan finds and what it could not read.

Specifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md), [Platforms](docs/specs/05-non-functional/platforms.md). Rules: AGENT.md, Pydantic models, Exceptions, Messages.

- Follow src/hscaffold/model/module/lifecycle/change/change.py, and the aliases of `HarnessSection` in src/hscaffold/model/core/config/.
- `RelativePath` in src/hscaffold/model/extension/pack/relative/path/path.py checks a relative path. A trailing `/` marks a folder in `FileFinding.path`.
- The refusal of a host address never quotes it, since it may hold a token.
- The model layer never logs.

Interface (the tests and the code meet on it): Every model: BaseModel, extra="forbid", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too. Texts are stripped, and an empty one is refused. A None list becomes [].

Module hscaffold.model.module.adoption.scan.enums
  @unique class GapKind(StrEnum): NOT_READ="not-read", NOT_SCANNED="not-scanned"
  @unique class ScanPart(StrEnum): AI_TOOL="ai-tool", CI="ci", CODE_OWNER="code-owner", FILE="file", GIT_HOST="git-host", HOOK="hook", LANGUAGE="language"

Module hscaffold.model.module.adoption.scan.file.file
  class FileFinding: FILE_COUNT_MIN: ClassVar[int] = 1
    path: str (required, relative POSIX; a folder ends with "/")
    file_count: int = 1
    found_by: Optional[str] = None  (registered name of the adapter that named it)

Module hscaffold.model.module.adoption.scan.gap.gap
  class ScanGap: kind: GapKind (required), part: ScanPart (required), subject: str (required: a path, or the registered name of a pack or adapter), reason: str (required)

Module hscaffold.model.module.adoption.scan.language.language
  class LanguageFinding: id: str (required), name: str (required), folders: List[str] (required, at least one, relative POSIX, "." allowed), package_manager: Optional[str] = None, config_files: List[str] = [] (relative POSIX)

Module hscaffold.model.module.adoption.scan.host.host
  class HostFinding: adapter_id: Optional[str] = None, adapter_name: Optional[str] = None, remote: Optional[str] = None, address: Optional[str] = None ("&lt;host>/&lt;path>": no scheme, no "@", no port)
    HostFinding() means plain Git with no remote. With no adapter_id but an address, it is a remote no adapter claims.

Module hscaffold.model.module.adoption.scan.tool.tool
  class ToolFinding: id: str (required), name: str (required), files: List[FileFinding] (required, at least one)

Exceptions, each in the package `exception` of its model's folder, each taking (cause: str, action: str), the cause reading "Invalid &lt;kebab-case field>...", the base subclassing SEInvalidModelException:
  file/exception (file_finding_exceptions.py): SEInvalidFileFindingException, SEFileFindingInvalidFileCount, SEFileFindingInvalidFoundBy, SEFileFindingInvalidPath
  gap/exception (scan_gap_exceptions.py): SEInvalidScanGapException, SEScanGapInvalidKind, SEScanGapInvalidPart, SEScanGapInvalidReason, SEScanGapInvalidSubject
  language/exception (language_finding_exceptions.py): SEInvalidLanguageFindingException, SELanguageFindingInvalidConfigFiles, SELanguageFindingInvalidFolders, SELanguageFindingInvalidId, SELanguageFindingInvalidName, SELanguageFindingInvalidPackageManager
  host/exception (host_finding_exceptions.py): SEInvalidHostFindingException, SEHostFindingInvalidAdapterId, SEHostFindingInvalidAdapterName, SEHostFindingInvalidAddress, SEHostFindingInvalidRemote
  tool/exception (tool_finding_exceptions.py): SEInvalidToolFindingException, SEToolFindingInvalidFiles, SEToolFindingInvalidId, SEToolFindingInvalidName
A missing required key gives pydantic's ValidationError.

### <a id="k38"></a>K38: README of the GitHub adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K22](#k22) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/github/README.md`
- `src/hscaffold/extension/adapter/git/github/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/github` prints nothing.

**Brief:**

Add to the README of src/hscaffold/extension/adapter/git/github/ that the adapter claims the remotes of its host and names its CI files, which `hscaffold adopt` asks through the registry. Use the `readme` skill and [TKT-29](docs/harness/rules/tkt-29.md), and change nothing else in the text. Read `claims_remote` and `ci_files` in src/hscaffold/extension/adapter/git/host.py first.

Link [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) and [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).

Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git/github`.

### <a id="k39"></a>K39: README of the GitLab adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K22](#k22) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/gitlab/README.md`
- `src/hscaffold/extension/adapter/git/gitlab/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/gitlab` prints nothing.

**Brief:**

Add to the README of src/hscaffold/extension/adapter/git/gitlab/ that the adapter claims the remotes of its host and names its CI file, which `hscaffold adopt` asks through the registry. Say that a self-managed site on another domain is not claimed. Use the `readme` skill and [TKT-29](docs/harness/rules/tkt-29.md), and change nothing else in the text. Read `claims_remote` and `ci_files` in src/hscaffold/extension/adapter/git/host.py first.

Link [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) and [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).

Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git/gitlab`.

### <a id="k40"></a>K40: README of the Bitbucket adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K22](#k22) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/bitbucket/README.md`
- `src/hscaffold/extension/adapter/git/bitbucket/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/bitbucket` prints nothing.

**Brief:**

Add to the README of src/hscaffold/extension/adapter/git/bitbucket/ that the adapter claims the remotes of its host and names its CI file, which `hscaffold adopt` asks through the registry. Use the `readme` skill and [TKT-29](docs/harness/rules/tkt-29.md), and change nothing else in the text. Read `claims_remote` and `ci_files` in src/hscaffold/extension/adapter/git/host.py first.

Link [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) and [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).

Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git/bitbucket`.

### <a id="k41"></a>K41: README of the Python pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K23](#k23) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/python/README.md`
- `src/hscaffold/extension/pack/python/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/python` prints nothing.

**Brief:**

Add to the README of src/hscaffold/extension/pack/python/ how the pack recognises a Python project: its marker files, the folders it looks in and how it tells the package manager. Correct any sentence that says the pack recognises nothing. Use the `readme` skill and [TKT-29](docs/harness/rules/tkt-29.md), and change nothing else in the text.

Link [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) and [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).

Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/pack/python`.

### <a id="k21"></a>K21: Scan result, adopt state and stages

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K19](#k19), [K20](#k20) | [K30](#k30), [K31](#k31), [K35](#k35), [K29](#k29) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/adoption/scan/result/__init__.py`
- `src/hscaffold/model/module/adoption/scan/result/result.py`
- `src/hscaffold/model/module/adoption/scan/result/exception/__init__.py`
- `src/hscaffold/model/module/adoption/scan/result/exception/scan_result_exceptions.py`
- `src/hscaffold/model/module/adoption/state/__init__.py`
- `src/hscaffold/model/module/adoption/state/state.py`
- `src/hscaffold/model/module/adoption/state/exception/__init__.py`
- `src/hscaffold/model/module/adoption/state/exception/adopt_state_exceptions.py`
- `src/hscaffold/model/module/adoption/step/__init__.py`
- `src/hscaffold/model/module/adoption/step/enums.py`

**Done when:** `uv run pytest tests/model/module/adoption tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Write the model of a whole scan, the state that the steps of `adopt` share, and the enum that orders the steps.

Specifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md). Rules: AGENT.md, Pydantic models, Exceptions, Messages.

- Follow the sibling models of src/hscaffold/model/module/adoption/scan/.
- The members of `AdoptStage` stay in the order of the flow: that order is the order of the steps. Say so in the `Notes:` of its docstring.
- The model layer never logs.

Interface (the tests and the code meet on it): Module hscaffold.model.module.adoption.scan.result.result
  class ScanResult(BaseModel): extra="forbid", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too. A None list becomes [].
    DURATION_S_MIN: ClassVar[float] = 0.0
    root: Path (required, absolute)
    duration_s: float = 0.0
    languages: List[LanguageFinding] = []
    host: Optional[HostFinding] = None  (None: the host could not be determined)
    ci_files: List[FileFinding] = []
    hooks: List[FileFinding] = []
    code_owners: List[FileFinding] = []
    ai_tools: List[ToolFinding] = []
    specifications: List[str] = []  (folders, relative POSIX)
    front_ends: List[str] = []  (folders, relative POSIX, "." allowed)
    gaps: List[ScanGap] = []
    def is_empty(self) -> bool: True when every list is empty and the host is None or has no remote
  Package ...scan.result.exception (scan_result_exceptions.py): SEInvalidScanResultException(SEInvalidModelException), SEScanResultInvalidAiTools, SEScanResultInvalidCiFiles, SEScanResultInvalidCodeOwners, SEScanResultInvalidDurationS, SEScanResultInvalidFrontEnds, SEScanResultInvalidGaps, SEScanResultInvalidHooks, SEScanResultInvalidHost, SEScanResultInvalidLanguages, SEScanResultInvalidRoot, SEScanResultInvalidSpecifications

Module hscaffold.model.module.adoption.state.state
  class AdoptState(BaseModel): extra="forbid", validate_default, validate_assignment, not frozen, kebab-case aliases
    root: Path (required, absolute)
    scan: Optional[ScanResult] = None
    rules: List[ExtractedRule] = []
  Package ...state.exception (adopt_state_exceptions.py): SEInvalidAdoptStateException(SEInvalidModelException), SEAdoptStateInvalidRoot, SEAdoptStateInvalidRules, SEAdoptStateInvalidScan

Module hscaffold.model.module.adoption.step.enums
  @unique class AdoptStage(StrEnum), members in the order of FL-F2-01: SCAN="scan", INSTRUCTION="instruction", LINTER="linter", PIPELINE="pipeline", INFERENCE="inference", MERGE="merge", REVIEW="review", INSTALL="install"

Every exception takes (cause: str, action: str). Used, built by other tasks, all under hscaffold.model.module.adoption:
  scan.enums: GapKind (NOT_READ, NOT_SCANNED), ScanPart (AI_TOOL, CI, CODE_OWNER, FILE, GIT_HOST, HOOK, LANGUAGE)
  scan.file.file.FileFinding(path, file_count=1, found_by=None); scan.gap.gap.ScanGap(kind, part, subject, reason); scan.language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[]); scan.host.host.HostFinding(adapter_id=None, adapter_name=None, remote=None, address=None); scan.tool.tool.ToolFinding(id, name, files)
  rule.rule.ExtractedRule(id="AR-01", statement, origin=ExtractedRuleOrigin.CI, sources=[RuleSource(kind=RuleSourceKind.CI, path="ci.yml", read_by="ci")]), enums in rule.enums and rule.source.enums, RuleSource in rule.source.source

### <a id="k24"></a>K24: Adoption errors and the caller of packs and adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K18](#k18), [K20](#k20) | [K25](#k25), [K30](#k30), [K26](#k26), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/exception/__init__.py`
- `src/hscaffold/module/adoption/exception/adoption_errors.py`
- `src/hscaffold/module/adoption/scan/__init__.py`
- `src/hscaffold/module/adoption/scan/plugin/__init__.py`
- `src/hscaffold/module/adoption/scan/plugin/plugin.py`

**Done when:** `uv run pytest tests/module/adoption/exception tests/module/adoption/scan/plugin tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Write the errors of `adopt` and `PluginRoll`, which asks every registered pack or adapter of one kind one question and turns any failure into a gap of the scan.

Specifications: [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md) (a pack or adapter that raises).

- Follow src/hscaffold/module/lifecycle/exception/lifecycle_errors.py for the errors.
- The broad `except Exception` is allowed here only, because any failure of a third-party plugin must be reported rather than end the scan. Say so under `Notes:`.
- **Never log or keep the message of an exception that is no `SEException`:** it may quote the content of a file.
- No name of a pack or adapter appears in the code.
- This task owns the empty `__init__.py` of `module/adoption/scan/`.

Interface (the tests and the code meet on it): Package hscaffold.module.adoption.exception (file adoption_errors.py), each taking (cause: str, action: str)
  SEAdoptionError(SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  SEAdoptionDuplicateStepError(SEAdoptionError): two steps for one stage
  SEAdoptionNothingFoundError(SEAdoptionError): nothing to adopt

Module hscaffold.module.adoption.scan.plugin.plugin
  PluginT = TypeVar("PluginT"); AnswerT = TypeVar("AnswerT")
  class PluginRoll(Generic[PluginT])
    def __init__(self, registry: Registry, kind: RegistryKind, part: ScanPart, build: Callable[[str, Type[PluginT]], PluginT], logger: Optional[Logger] = None) -> None
    gaps: List[ScanGap]  (each with kind NOT_SCANNED, the part given, the registered name as subject, or the kind's value when the names cannot be listed)
    def ask(self, question: Callable[[str, PluginT], AnswerT]) -> List[Tuple[str, AnswerT]]
      For each registered name, in the registry's order: loads and builds the plugin once, calls question(name, plugin) and keeps (name, answer). Any Exception becomes one gap and a WARNING log, the plugin is left out from then on, and the next is asked. KeyboardInterrupt is never caught.
    The reason of a gap is error.cause for an SEException, unless SecretText().holds_secret(cause), else type(error).__name__.

Used
  hscaffold.extension.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, paths: Optional[List[str]] = None), .names(kind) -> List[str], .get(kind, name) -> type
  hscaffold.model.extension.registry.enums.RegistryKind (LANGUAGE_PACK, GIT_HOST, AI_TOOL...)
  hscaffold.core.exception: SEException(cause, action) with .cause, SEError; ExitCode in hscaffold.core.exception.enums
  Built by other tasks: hscaffold.model.module.adoption.scan.enums (GapKind.NOT_READ, GapKind.NOT_SCANNED, ScanPart.AI_TOOL, CI, CODE_OWNER, FILE, GIT_HOST, HOOK, LANGUAGE); hscaffold.model.module.adoption.scan.gap.gap.ScanGap(kind, part, subject, reason); hscaffold.model.module.adoption.rule.secret.secret.SecretText().holds_secret(text) -> bool

### <a id="k25"></a>K25: Project tree

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K08](#k08), [K24](#k24) | [K26](#k26), [K27](#k27), [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/scan/tree/__init__.py`
- `src/hscaffold/module/adoption/scan/tree/tree.py`

**Done when:** `uv run pytest tests/module/adoption/scan/tree tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Write the class that lists the files of the project by name, and that says which it could not read.

Specifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [BR-F2-01](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [Platforms](docs/specs/05-non-functional/platforms.md).

- Walk with `os.walk(followlinks=False)` and its `onerror`, so that an unreadable folder is a gap and not a silence.
- The walk asks `os.access` for each file. `finding` opens the file, reads one byte and forgets it.
- Log the counts and the error types, never a content.
- Paths always use forward slashes (`PurePath.as_posix`).

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.tree.tree
  class ProjectTree
    SKIPPED: ClassVar[FrozenSet[str]] = frozenset({".git", ".venv", "__pycache__", "node_modules", "venv"})
    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
    root: Path  (resolved)
    gaps: List[ScanGap]  (kind NOT_READ, part FILE, the relative POSIX path as subject, no duplicate)
    def files(self) -> List[str]: every file below the root, relative POSIX, sorted. Walks once, then answers from memory. A file that cannot be read stays in the list and gives a gap.
    def relative(self, path: Path) -> Optional[str]: the relative POSIX path, "." for the root, None outside it.
    def finding(self, path: Path, found_by: Optional[str] = None) -> Optional[FileFinding]
      A file: its path, count 1. A folder: its path ending with "/", its number of files. None when it is missing, empty or outside the root. It opens a file to check that it can be read: one that cannot is a gap and gives None. It never keeps or logs the content.
  Reasons are short sentences: "Permission denied.", "Broken link.", "Link outside the project.", or "Cannot be read (&lt;error type>)."

Used, built by other tasks
  hscaffold.model.module.adoption.scan.enums (GapKind.NOT_READ, GapKind.NOT_SCANNED, ScanPart.FILE)
  hscaffold.model.module.adoption.scan.gap.gap.ScanGap(kind, part, subject, reason)
  hscaffold.model.module.adoption.scan.file.file.FileFinding(path, file_count=1, found_by=None)

### <a id="k30"></a>K30: Scan results screen

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K13](#k13), [K21](#k21), [K24](#k24) | [K32](#k32) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/scan/view/__init__.py`
- `src/hscaffold/module/adoption/scan/view/view.py`

**Done when:** `uv run pytest tests/module/adoption/scan/view tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Write the view that prints a scan result in the terminal.

Specifications: [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md), [Platforms](docs/specs/05-non-functional/platforms.md).

- Print only through `TerminalConsole`, as the other subclasses of `TerminalView` do. Read one of them first.
- The view decides nothing about the project: it only words what the result holds.
- Left out on purpose: the row "Inferred conventions" and its `i` key belong to T7.05, and the question that follows the screen is asked by the flow.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.view.view
  class ScanView(TerminalView[ScanResult])  (constructor of the base: console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)
    def display(self, shown: ScanResult) -> None, which prints in this order:
      header("adopt", "&lt;name of the root folder>  [1/4 Scan]")
      "Scanned &lt;root, forward slashes> in &lt;duration with one decimal> s. Nothing was written."
      a table of two columns, the labels being: Languages, Git host, CI, Hooks, Code owners, AI tool files, Specifications, GUI
        Languages: "&lt;name> (&lt;manager>)", or "&lt;name>", joined by ", "
        Git host: "&lt;adapter name> (&lt;remote>: &lt;address>)", "plain Git (&lt;remote>: &lt;address>)" or "plain Git"
        file rows: the paths joined by ", ", a folder as "&lt;path>/ (&lt;n> files)"
        "none" when nothing was found, "not scanned" when nothing was found and the part has a NOT_SCANNED gap. The GUI row is left out when there is no front end. The CI row follows the gaps of GIT_HOST.
      the section "Will be read for rules": rows "AI tool instructions", "Linter and formatter" (the config files of the languages) and "CI, hooks, owners", then "Branch protection" with "skipped, the scan makes no network call"
      the section "Not read", only with a gap: one LineKind.WARNING line per gap, "&lt;subject>: &lt;reason>", with "not scanned: " before the reason for a NOT_SCANNED gap

Used, existing
  hscaffold.core.terminal.output.view.view.TerminalView; hscaffold.core.terminal.output.console.console.TerminalConsole(probe, theme): header(command, title), line(kind, text), text(text, role=None), table(rows, headers); LineKind in hscaffold.core.terminal.output.theme.enums
Used, built by other tasks, under hscaffold.model.module.adoption.scan
  result.result.ScanResult(root, duration_s=0.0, languages=[], host=None, ci_files=[], hooks=[], code_owners=[], ai_tools=[], specifications=[], front_ends=[], gaps=[])
  language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[]); host.host.HostFinding(adapter_id=None, adapter_name=None, remote=None, address=None); file.file.FileFinding(path, file_count=1, found_by=None); tool.tool.ToolFinding(id, name, files); gap.gap.ScanGap(kind, part, subject, reason); enums.GapKind (NOT_READ, NOT_SCANNED); enums.ScanPart (AI_TOOL, CI, CODE_OWNER, FILE, GIT_HOST, HOOK, LANGUAGE)

### <a id="k31"></a>K31: Base and factory of an adopt step

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K14](#k14), [K21](#k21) | [K32](#k32) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/step/__init__.py`
- `src/hscaffold/module/adoption/step/step.py`
- `src/hscaffold/module/adoption/step/factory/__init__.py`
- `src/hscaffold/module/adoption/step/factory/factory.py`

**Done when:** `uv run pytest tests/module/adoption/step/test_step.py tests/module/adoption/step/factory tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Write the base class of the steps of `adopt`, and the factory that builds one.

Specifications: [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md), [repository layout](docs/specs/03-technical/repository-layout.md). Rules: AGENT.md, Lifecycle and factories.

- A step is an `AsyncRunnable`, one per run. `run` stays in the base and awaits `perform`, the one method a concrete step writes.
- The factory is the only place of `src/` that builds a step. See `GitCommandFactory` in src/hscaffold/core/git/ for the shape.
- The base stores its own logger and passes none on.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.step.step
  class AdoptStep(AsyncRunnable), abstract
    STAGE: ClassVar[AdoptStage]  (declared by each concrete step)
    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None
    exit_code: ExitCode = ExitCode.SUCCESS  (read after the run; any other value stops the flow)
    async def initialize(self) -> None: nothing to acquire by default
    async def run(self) -> None: awaits perform()
    async def close(self) -> None: nothing to release by default
    @abstractmethod async def perform(self) -> None: the work of one step

Module hscaffold.module.adoption.step.factory.factory
  class AdoptStepFactory(RunnableFactory[AdoptStep])
    def __init__(self, step_class: Type[AdoptStep], state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None
    def create(self) -> AdoptStep

Used, existing
  hscaffold.core.runnable.asynchronous.AsyncRunnable (execute()); hscaffold.core.runnable.factory.factory.RunnableFactory; hscaffold.core.terminal.output.console.console.TerminalConsole; hscaffold.extension.registry.registry.Registry; ExitCode in hscaffold.core.exception.enums
Used, built by other tasks
  hscaffold.model.module.adoption.state.state.AdoptState(root: Path, scan=None, rules=[])
  hscaffold.model.module.adoption.step.enums.AdoptStage: SCAN, INSTRUCTION, LINTER, PIPELINE, INFERENCE, MERGE, REVIEW, INSTALL

### <a id="k35"></a>K35: README of the adoption models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K21](#k21) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/adoption/README.md`
- `src/hscaffold/model/module/adoption/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/adoption` prints nothing.

**Brief:**

Write the README of the new folder src/hscaffold/model/module/adoption/, in the shape of src/hscaffold/model/module/lifecycle/README.md, with the `readme` skill and [TKT-29](docs/harness/rules/tkt-29.md).

Explain the extracted rule and its sources, the findings and gaps of a scan, the scan result, the state the steps share and the order of the stages. Add one Mermaid diagram of the models. Link [E-F2-01](docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), [E-F2-02](docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), [BR-F2-02](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md) and [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md).

Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/adoption`. Leave the README of the container folders above to the run. State only what the code does.

### <a id="k26"></a>K26: Language finder and AI tool finder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K09](#k09), [K24](#k24), [K25](#k25) | [K29](#k29) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/scan/language/__init__.py`
- `src/hscaffold/module/adoption/scan/language/language.py`
- `src/hscaffold/module/adoption/scan/tool/__init__.py`
- `src/hscaffold/module/adoption/scan/tool/tool.py`

**Done when:** `uv run pytest tests/module/adoption/scan/language tests/module/adoption/scan/tool tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Write the two finders that ask every language pack and every AI coding tool adapter what they recognise.

Specifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).

- Everything goes through `PluginRoll`. Build the finding inside the question, so that a plugin with an unusable answer is a gap too.
- Keep the packs and adapters unchanged, and write no name of one of them in this code.
- Patterns of configuration files are matched on the file's name with `fnmatch`, among the files of the recognised folders.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.language.language
  class LanguageFinder
    def __init__(self, registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None) -> None
    gaps: List[ScanGap]  (property: the gaps of its packs, part LANGUAGE)
    def find(self) -> List[LanguageFinding]: one per pack whose recognise(tree.root) is not None. id is the registered name, name is describe().name, config_files are the files of the recognised folders whose name matches a pattern of config_files().

Module hscaffold.module.adoption.scan.tool.tool
  class ToolFinder
    def __init__(self, registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None) -> None
    gaps: List[ScanGap]  (property: the gaps of its adapters, part AI_TOOL; an unreadable file is a gap of the tree)
    def find(self) -> List[ToolFinding]: one per adapter with at least one existing path in instruction_files(tree.root). id is the registered name, name is DISPLAY_NAME, or the registered name when it is empty. Each path goes through tree.finding(path, name). Two files or more of one sub-folder become that one folder.

Used, existing
  hscaffold.extension.registry.registry.Registry(contracts=None, paths=None); RegistryKind.LANGUAGE_PACK and RegistryKind.AI_TOOL in hscaffold.model.extension.registry.enums
  LanguagePack (hscaffold.extension.pack.pack): describe() -> PackDescription, recognise(folder: Path) -> Optional[PackRecognition], config_files() -> List[str], CONTRACT
  AiToolAdapter (hscaffold.extension.adapter.ai.tool): DISPLAY_NAME, instruction_files(root: Path) -> List[Path], built with no argument
Used, built by other tasks
  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root: Path): root, gaps: List[ScanGap], files() -> List[str], finding(path: Path, found_by: Optional[str] = None) -> Optional[FileFinding] (a folder ends with "/")
  hscaffold.module.adoption.scan.plugin.plugin.PluginRoll(registry, kind, part, build: Callable[[str, Type[PluginT]], PluginT]): gaps, ask(question: Callable[[str, PluginT], AnswerT]) -> List[Tuple[str, AnswerT]]. A failing plugin is a ScanGap of kind NOT_SCANNED with its registered name as subject.
  Under hscaffold.model.module.adoption.scan: enums (GapKind.NOT_READ, GapKind.NOT_SCANNED, ScanPart.AI_TOOL, ScanPart.LANGUAGE, ScanPart.FILE), gap.gap.ScanGap(kind, part, subject, reason), language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[]), tool.tool.ToolFinding(id, name, files), file.file.FileFinding(path, file_count=1, found_by=None)

### <a id="k27"></a>K27: Finder of hooks, code owners, specifications and front ends

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K10](#k10), [K25](#k25) | [K29](#k29) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/scan/place/__init__.py`
- `src/hscaffold/module/adoption/scan/place/place.py`

**Done when:** `uv run pytest tests/module/adoption/scan/place tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Write the finder of the parts of a project that belong to no pack or adapter: hooks, code owners, specifications and front ends.

Specifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md).

- It looks for names only, and reads no content.
- Write no name of a pack or adapter: the code owners file is looked for in every hidden top-level folder, not in one host's folder.
- `.git/hooks` is read directly, since the tree skips `.git`. When `.git` is a file (a worktree), it gives nothing and no error.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.place.place
  class PlaceFinder
    HOOK_PLACES: ClassVar[Tuple[str, ...]] = (".pre-commit-config.yaml", ".githooks", ".husky")
    OWNER_FILE: ClassVar[str] = "CODEOWNERS"
    SPECIFICATION_FOLDERS: ClassVar[Tuple[str, ...]] = ("docs/specs", "docs/specifications", "specs", "specifications")
    PAGE_PLACES: ClassVar[Tuple[str, ...]] = ("index.html", "public/index.html", "src/index.html")
    def __init__(self, tree: ProjectTree, logger: Optional[Logger] = None) -> None
    def hooks(self) -> List[FileFinding]: the HOOK_PLACES that exist, then each file of .git/hooks that does not end with .sample
    def code_owners(self) -> List[FileFinding]: OWNER_FILE at the root, in docs/ and in each hidden top-level folder but .git
    def specifications(self) -> List[str]: the SPECIFICATION_FOLDERS that hold a file, relative POSIX, no trailing slash
    def front_ends(self, languages: List[LanguageFinding]) -> List[str]: the recognised folders that hold one of PAGE_PLACES, sorted, no duplicate

Used, built by other tasks
  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root: Path): root, gaps, files() -> List[str] (relative POSIX), finding(path: Path, found_by: Optional[str] = None) -> Optional[FileFinding] (a folder ends with "/" and holds its file count, None when missing or unreadable)
  hscaffold.model.module.adoption.scan.file.file.FileFinding(path, file_count=1, found_by=None)
  hscaffold.model.module.adoption.scan.language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[])

### <a id="k28"></a>K28: Remote reader and Git host finder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K11](#k11), [K22](#k22), [K24](#k24), [K25](#k25) | [K29](#k29) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/scan/host/__init__.py`
- `src/hscaffold/module/adoption/scan/host/host.py`
- `src/hscaffold/module/adoption/scan/host/remote/__init__.py`
- `src/hscaffold/module/adoption/scan/host/remote/remote.py`

**Done when:** `uv run pytest tests/module/adoption/scan/host tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Write the reading of the project's Git remote, and the finder that asks the Git host adapters which one claims it and which CI files they know.

Specifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).

- Every Git command goes through `GitProcess` (src/hscaffold/core/git/process/process.py): read it first. Use only local commands that write nothing: `rev-parse`, `remote` and `config --get`.
- **The address may hold a password or a token.** Strip it before anything else, never log the raw address, and give an adapter the host name only.
- Adapters are asked through `PluginRoll`.
- Never guess a host: what cannot be decided is a gap.
- Write no name of an adapter in this code.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.host.remote.remote
  class RemoteReader
    PREFERRED: ClassVar[str] = "origin"
    def __init__(self, root: Path, process: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None
    async def read(self) -> HostFinding: adapter_id and adapter_name are None, remote is the remote's name (PREFERRED, else the first by name), address is "&lt;host>/&lt;path>" with no scheme, user, password, port, query or trailing ".git", None for a local or file:// remote. HostFinding() when the folder is no repository or has no remote.
      Runs local Git commands only (rev-parse, remote, config --get), never one that reaches the network.
      Raises SEGitError when Git is missing, or fails while the root holds a .git.

Module hscaffold.module.adoption.scan.host.host
  class HostFinder
    def __init__(self, registry: Registry, tree: ProjectTree, reader: Optional[RemoteReader] = None, logger: Optional[Logger] = None) -> None
    gaps: List[ScanGap]  (property: those of the adapters and of the remote, part GIT_HOST)
    def ci_files(self) -> List[FileFinding]: the ci_files(tree.root) of every adapter, through tree.finding(path, name), sorted by path, one entry per path
    async def host(self) -> Optional[HostFinding]
      The remote with the registered name and the DISPLAY_NAME (the name when empty) of the one adapter whose claims_remote(&lt;host name>) is True. With no remote or no host name, HostFinding as read. With no claim, the remote with no adapter. None, with a gap, when Git fails, when two adapters claim it, or when nobody claims it and an adapter failed.
    Adapters are built with (GitConfig(host=...), GitCaller.AGENT), the host being the registered name when GitHost knows it, else GitHost.PLAIN.

Used, existing
  hscaffold.core.git.process.process.GitProcess: async call(arguments, cwd) -> str, async probe(arguments, cwd) -> Tuple[int, str]; SEGitError
  GitConfig in hscaffold.model.core.config.git.config, GitHost in hscaffold.model.core.config.git.enums, GitCaller in hscaffold.model.extension.adapter.git.enums
  Registry(contracts=None, paths=None) in hscaffold.extension.registry.registry, RegistryKind.GIT_HOST in hscaffold.model.extension.registry.enums
Used, built by other tasks
  GitHostAdapter (hscaffold.extension.adapter.git.host): DISPLAY_NAME: ClassVar[str], claims_remote(host: str) -> bool, ci_files(root: Path) -> List[Path]
  hscaffold.module.adoption.scan.plugin.plugin.PluginRoll(registry, kind, part, build: Callable[[str, Type[PluginT]], PluginT]): gaps, ask(question: Callable[[str, PluginT], AnswerT]) -> List[Tuple[str, AnswerT]]
  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root: Path): root, gaps, files() -> List[str], finding(path: Path, found_by: Optional[str] = None) -> Optional[FileFinding]
  Under hscaffold.model.module.adoption.scan: enums (GapKind.NOT_SCANNED, ScanPart.GIT_HOST), gap.gap.ScanGap(kind, part, subject, reason), host.host.HostFinding(adapter_id=None, adapter_name=None, remote=None, address=None), file.file.FileFinding(path, file_count=1, found_by=None)

### <a id="k29"></a>K29: Whole scan of a project

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K12](#k12), [K21](#k21), [K26](#k26), [K27](#k27), [K28](#k28) | [K32](#k32) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/scan/scan.py`

**Done when:** `uv run pytest tests/module/adoption/scan/test_scan.py tests/module/adoption/scan/test_neutrality.py tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Write `ProjectScan`, which runs the finders on one folder and gives one result.

Specifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [BR-F2-01](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).

- One `ProjectTree` is shared by every finder. Call `files()` first, so that each unreadable file is listed.
- Read the gaps after every finder has run, the tree's included, and keep each once.
- The scan writes nothing, not even a cache, and reaches no network.
- Log the counts at `INFO`.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.scan
  class ProjectScan
    def __init__(self, root: Path, registry: Optional[Registry] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None
      registry: a Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]) when None. clock: time.monotonic when None, read once before and once after the scan.
    async def scan(self) -> ScanResult: reads only, writes nothing, makes no network call, and never raises for a pack, an adapter, a file or Git that fails: each is a gap of the result.

Used, built by other tasks
  hscaffold.model.module.adoption.scan.result.result.ScanResult: root: Path, duration_s: float, languages: List[LanguageFinding], host: Optional[HostFinding], ci_files, hooks and code_owners: List[FileFinding], ai_tools: List[ToolFinding], specifications: List[str], front_ends: List[str], gaps: List[ScanGap], is_empty() -> bool
  Findings: LanguageFinding(id, name, folders, package_manager, config_files), HostFinding(adapter_id, adapter_name, remote, address), FileFinding(path, file_count, found_by), ToolFinding(id, name, files), ScanGap(kind, part, subject, reason)
  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root): root, gaps
  hscaffold.module.adoption.scan.language.language.LanguageFinder(registry, tree): find() -> List[LanguageFinding], gaps
  hscaffold.module.adoption.scan.tool.tool.ToolFinder(registry, tree): find() -> List[ToolFinding], gaps
  hscaffold.module.adoption.scan.place.place.PlaceFinder(tree): hooks(), code_owners() -> List[FileFinding], specifications() -> List[str], front_ends(languages) -> List[str]
  hscaffold.module.adoption.scan.host.host.HostFinder(registry, tree): ci_files() -> List[FileFinding], async host() -> Optional[HostFinding], gaps

### <a id="k32"></a>K32: Scan step and registry of steps

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 8 | [K15](#k15), [K29](#k29), [K30](#k30), [K31](#k31) | [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/scan/step/__init__.py`
- `src/hscaffold/module/adoption/scan/step/step.py`
- `src/hscaffold/module/adoption/step/registry/__init__.py`
- `src/hscaffold/module/adoption/step/registry/registry.py`

**Done when:** `uv run pytest tests/module/adoption/scan tests/module/adoption/step tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Write the first step of `adopt`, and the registry through which the later tickets of P7 add theirs.

Specifications: [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md), [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [BR-F2-01](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md).

- The scan knows nothing of the registry of steps, so that a new step never changes it. Only the registry imports `ScanStep`.
- Say under `Notes:` of `AdoptStepRegistry` how a later ticket adds its step: one class with its `STAGE`, and one entry in `STEPS`.
- Log at `ERROR` just before each `raise`.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.step.step
  class ScanStep(AdoptStep): STAGE = AdoptStage.SCAN
    async def perform(self) -> None: runs ProjectScan(state.root, registry).scan(). When the result is_empty(), logs at ERROR and raises SEAdoptionNothingFoundError("Nothing found in &lt;root, forward slashes>.", 'Run "hscaffold init" to set up a new project.'). Else sets state.scan and displays it with ScanView(console).

Module hscaffold.module.adoption.step.registry.registry
  class AdoptStepRegistry
    STEPS: ClassVar[Tuple[Type[AdoptStep], ...]] = (ScanStep,)  (a later ticket adds its step here)
    def __init__(self, steps: Optional[Sequence[Type[AdoptStep]]] = None, logger: Optional[Logger] = None) -> None  (STEPS when None)
    def register(self, step_class: Type[AdoptStep]) -> None: raises SEAdoptionDuplicateStepError when its STAGE has a step already
    def steps(self) -> List[Type[AdoptStep]]: in the order of the members of AdoptStage

Used, built by other tasks
  hscaffold.module.adoption.step.step.AdoptStep(state: AdoptState, console: TerminalConsole, registry: Registry, logger=None): STAGE: ClassVar[AdoptStage], exit_code: ExitCode, abstract async perform() -> None, execute() of AsyncRunnable
  hscaffold.module.adoption.scan.scan.ProjectScan(root: Path, registry: Optional[Registry] = None): async scan() -> ScanResult
  hscaffold.module.adoption.scan.view.view.ScanView(console).display(result)
  hscaffold.module.adoption.exception: SEAdoptionDuplicateStepError, SEAdoptionNothingFoundError, each with .cause and .action
  hscaffold.model.module.adoption.state.state.AdoptState(root: Path, scan=None, rules=[]); hscaffold.model.module.adoption.step.enums.AdoptStage: SCAN, INSTRUCTION, LINTER, PIPELINE, INFERENCE, MERGE, REVIEW, INSTALL
Existing: hscaffold.extension.registry.registry.Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]); hscaffold.core.terminal.output.console.console.TerminalConsole

### <a id="k33"></a>K33: Adopt flow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 9 | [K16](#k16), [K32](#k32) | [K34](#k34), [K36](#k36) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/flow/__init__.py`
- `src/hscaffold/module/adoption/flow/flow.py`

**Done when:** `uv run pytest tests/module/adoption tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Write the flow of `hscaffold adopt`, which holds every branch so that the command holds none.

Specifications: [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md), [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md), [BR-F2-01](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md).

- Follow `InitFlow` in src/hscaffold/module/setup/init/init.py: it is no `Runnable`, and its public method is awaited by the one `asyncio.run` of the command.
- Like it, put `signal.default_int_handler` back, and ignore the `ValueError` outside the main thread. Otherwise Ctrl+C is not noticed while a question waits.
- The manifest's folder and file names come from `ManifestFile.FOLDER_NAME` and `ManifestFile.FILE_NAME` in src/hscaffold/engine/managed/file/manifest/manifest.py.
- Steps are built only by `AdoptStepFactory`.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.flow.flow
  class AdoptFlow
    QUESTION: ClassVar[str] = "continue to the extraction?"
    ANSWER_FROM: ClassVar[str] = "--scan-only"
    CANCELLED_LINE: ClassVar[str] = "Adoption cancelled. Nothing was written."
    MANAGED_LINE: ClassVar[str] = 'This project is already managed. Run "hscaffold upgrade" to update it, or "hscaffold doctor" to check it.'
    NO_STEP_LINE: ClassVar[str] = "The extraction of the rules is not built yet. Nothing was written."
    def __init__(self, folder: Optional[Path] = None, scan_only: bool = False, registry: Optional[Registry] = None, steps: Optional[AdoptStepRegistry] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
      folder: the current folder when None, resolved. registry: Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]) when None.
    async def adopt(self) -> ExitCode
      1. harness.yaml or .hscaffold/manifest.json in the folder: prints MANAGED_LINE, SUCCESS.
      2. Runs the steps in the order of steps.steps(), each built by AdoptStepFactory(...).create() and run by execute(), all on one AdoptState. A step whose exit_code is not SUCCESS ends the flow with it.
      3. After the scan: SUCCESS when scan_only. NO_STEP_LINE and SUCCESS when no step follows. Else, only when console.probe.is_interactive(), ConfirmPrompt(console, QUESTION, ANSWER_FROM).ask(): ConfirmAnswer.NO gives SUCCESS.
      4. KeyboardInterrupt: prints CANCELLED_LINE, ExitCode.CANCELLED. Errors of a step pass unchanged.

Used, existing
  TerminalConsole in hscaffold.core.terminal.output.console.console; ConfirmPrompt in hscaffold.core.terminal.prompt.confirm; ConfirmAnswer in hscaffold.core.terminal.prompt.enums; ExitCode in hscaffold.core.exception.enums; Registry in hscaffold.extension.registry.registry
Used, built by other tasks
  hscaffold.module.adoption.step.step.AdoptStep(state, console, registry, logger=None): STAGE: ClassVar[AdoptStage], exit_code: ExitCode, abstract async perform() -> None
  hscaffold.module.adoption.step.factory.factory.AdoptStepFactory(step_class, state, console, registry).create() -> AdoptStep
  hscaffold.module.adoption.step.registry.registry.AdoptStepRegistry(steps: Optional[Sequence[Type[AdoptStep]]] = None): register(step_class), steps() -> List[Type[AdoptStep]]; the default holds the scan step
  hscaffold.module.adoption.exception.SEAdoptionNothingFoundError
  hscaffold.model.module.adoption.state.state.AdoptState(root, scan=None, rules=[]); hscaffold.model.module.adoption.step.enums.AdoptStage: SCAN, INSTRUCTION, LINTER, PIPELINE, INFERENCE, MERGE, REVIEW, INSTALL

### <a id="k34"></a>K34: The command hscaffold adopt

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 10 | [K17](#k17), [K23](#k23), [K33](#k33) | [K37](#k37) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/adoption/__init__.py`
- `src/hscaffold/command/adoption/adopt.py`
- `src/hscaffold/command/hscaffold.py`

**Done when:** `uv run pytest tests/command tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass, and `uv run hscaffold adopt --help` lists `--scan-only`.

**Brief:**

Write the command `hscaffold adopt` and register it.

Specifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md), [repository layout](docs/specs/03-technical/repository-layout.md). Rules: the first section of AGENT.md (a command holds no branch, loop, `try`, `with` or comprehension).

- Follow src/hscaffold/command/setup/init.py line by line: the option is an `Annotated` with `typer.Option("--scan-only", help=AdoptCommand.SCAN_ONLY_HELP)`.
- In src/hscaffold/command/hscaffold.py, add the import, the registration and the command's name in the docstring of `application`.
- The Python sample of the acceptance tests needs `PythonPack.recognise`, which the recogniser's task wires. If it is not wired, report it in `blocked_by` (docs/harness/rules/tkt-19.md) and do not work around it.

Interface (the tests and the code meet on it): Command line: hscaffold adopt [--scan-only], run in the project's folder
  Exit codes: 0 after the scan or for a project already managed, 1 when nothing is found, 2 for a usage error, 130 when cancelled.
  stdout holds "Scanned &lt;root> in &lt;n> s. Nothing was written.", then the rows Languages, Git host, CI, Hooks, Code owners, AI tool files and Specifications, for example "Python (uv)", "TypeScript (pnpm)", "GitHub (origin: github.com/acme/acme-api)", "plain Git", "not scanned" and "none". Gaps are under "Not read".
  stderr holds, for an empty folder, "Nothing found in &lt;path>." and 'Run "hscaffold init" to set up a new project.'

Module hscaffold.command.adoption.adopt
  class AdoptCommand(LifecycleCommand)
    NAME: ClassVar[str] = "adopt"; HELP: ClassVar[str]; SCAN_ONLY_HELP: ClassVar[str]
    def __init__(self, logger: Optional[Logger] = None) -> None
    def callback(self) -> Callable[..., None]: gives self.adopt
    def adopt(self, ctx: typer.Context, scan_only: bool = False) -> None  (option --scan-only): leaves with the code of asyncio.run(AdoptFlow(scan_only=scan_only).adopt())

Module hscaffold.command.hscaffold, HscaffoldCommand.application() registers AdoptCommand()

Used, built by another task: hscaffold.module.adoption.flow.flow.AdoptFlow(folder: Optional[Path] = None, scan_only: bool = False, registry=None, steps=None, console=None, logger=None), async adopt() -> ExitCode
Existing: hscaffold.command.lifecycle.lifecycle.LifecycleCommand (NAME, HELP, abstract callback(), register(app), _leave(ctx, code))

### <a id="k36"></a>K36: README of the adoption module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 10 | [K33](#k33) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/README.md`
- `src/hscaffold/module/adoption/.graphify/`
- `src/hscaffold/module/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption` prints nothing.

**Brief:**

Rewrite the README of src/hscaffold/module/adoption/, which says today that its code is to come, with the `readme` skill and [TKT-29](docs/harness/rules/tkt-29.md).

Explain the flow, the scan and each finder, how a pack or adapter that fails becomes a gap, what is never written, sent or logged, and how a later ticket adds its step to the registry of steps. Add one Mermaid diagram of the flow. Say plainly that the extraction, the review and the installation are not built yet (T7.02 to T7.07). Link [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md), [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md), [BR-F2-01](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md) and [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).

Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/adoption`.

### <a id="k37"></a>K37: README of the commands

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 11 | [K34](#k34) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing, and the README names `hscaffold adopt`.

**Brief:**

Add `hscaffold adopt [--scan-only]` to the README of src/hscaffold/command/, beside the other commands and in the same form, with the `readme` skill and [TKT-29](docs/harness/rules/tkt-29.md): what it does, its option and its exit codes, the file that holds it, and its place in the diagram and the structure. Change nothing else in the text.

Link [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md) and [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md).

Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the rule source model and the secret check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/adoption/rule/source/test_enums.py",
      "tests/model/module/adoption/rule/source/test_source.py",
      "tests/model/module/adoption/rule/secret/test_secret.py"
    ],
    "brief": "Write the tests of the rule source model, before its code.\n\nSpecifications: [E-F2-02](docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), [BR-F2-02](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md). Rules: AGENT.md, Tests and Pydantic models.\n\nCover:\n- `test_enums.py`: one `TestEnums` class, the members and kebab-case values.\n- `test_source.py`: `TestRuleSource` with `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip` (kebab-case keys).\n- Acceptance criterion 9: a `None` or empty path is refused with the word `path` in the message, and a missing `path` key gives pydantic's `ValidationError` naming `path`.\n- An absolute path, a path with a backslash and a path with `..` are refused, but a branch-protection source accepts a host resource.\n- `line_end` before `line_start`, or without it, is refused. A bool is no line number.\n- An excerpt longer than 200 characters, or one that holds a token, is refused, and the message never quotes the token.\n- `test_secret.py`: each token prefix, a long mixed word, and ordinary sentences and paths that hold no secret. Build fake tokens by joining two strings, so that no scanner takes the test file for a leak.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.adoption.rule.source.enums\n  @unique class RuleSourceKind(StrEnum): AI_INSTRUCTION=\"ai-instruction\", BRANCH_PROTECTION=\"branch-protection\", CI=\"ci\", CODEOWNERS=\"codeowners\", HOOK=\"hook\", INFERRED=\"inferred\", LINTER_CONFIG=\"linter-config\"\n\nModule hscaffold.model.module.adoption.rule.secret.secret\n  class SecretText (plain class, no logging)\n    TOKEN_PREFIXES: ClassVar[Tuple[str, ...]] = (\"ghp_\", \"gho_\", \"ghu_\", \"ghs_\", \"ghr_\", \"github_pat_\", \"glpat-\", \"xoxb-\", \"xoxp-\", \"ATATT\")\n    WORD_LENGTH_MIN: ClassVar[int] = 32\n    def holds_secret(self, text: str) -> bool\n      True when a word starts with a token prefix followed by at least one character, or when a run of letters and digits of WORD_LENGTH_MIN characters or more mixes both.\n\nModule hscaffold.model.module.adoption.rule.source.source\n  class RuleSource(BaseModel): extra=\"forbid\", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too\n    EXCERPT_LENGTH_MAX: ClassVar[int] = 200; LINE_MIN: ClassVar[int] = 1\n    kind: RuleSourceKind (required)\n    path: str (required: relative POSIX path, or the host resource when kind is BRANCH_PROTECTION)\n    line_start: Optional[int] = None  (alias line-start)\n    line_end: Optional[int] = None  (alias line-end, needs line_start and is >= it)\n    setting: Optional[str] = None\n    excerpt: Optional[str] = None\n    read_by: str (required, alias read-by)\n    tool: Optional[str] = None\n  Texts are stripped, and an empty one is refused. A refusal of a text that holds a secret never quotes it.\n\nPackage hscaffold.model.module.adoption.rule.source.exception (file rule_source_exceptions.py)\n  SEInvalidRuleSourceException(SEInvalidModelException), then its subclasses SERuleSourceInvalidExcerpt, SERuleSourceInvalidKind, SERuleSourceInvalidLineEnd, SERuleSourceInvalidLineStart, SERuleSourceInvalidPath, SERuleSourceInvalidReadBy, SERuleSourceInvalidSetting, SERuleSourceInvalidTool\n  Each takes (cause: str, action: str), and the cause reads \"Invalid <kebab-case field>...\". A missing required key gives pydantic's ValidationError.",
    "done_when": "`uv run pytest tests/model/module/adoption/rule/source tests/model/module/adoption/rule/secret -n 2` fails only because the modules of the interface do not exist yet, and `uv run ruff check tests/model/module/adoption` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.model.module.adoption.rule.source.enums\n  @unique class RuleSourceKind(StrEnum): AI_INSTRUCTION=\"ai-instruction\", BRANCH_PROTECTION=\"branch-protection\", CI=\"ci\", CODEOWNERS=\"codeowners\", HOOK=\"hook\", INFERRED=\"inferred\", LINTER_CONFIG=\"linter-config\"\n\nModule hscaffold.model.module.adoption.rule.secret.secret\n  class SecretText (plain class, no logging)\n    TOKEN_PREFIXES: ClassVar[Tuple[str, ...]] = (\"ghp_\", \"gho_\", \"ghu_\", \"ghs_\", \"ghr_\", \"github_pat_\", \"glpat-\", \"xoxb-\", \"xoxp-\", \"ATATT\")\n    WORD_LENGTH_MIN: ClassVar[int] = 32\n    def holds_secret(self, text: str) -> bool\n      True when a word starts with a token prefix followed by at least one character, or when a run of letters and digits of WORD_LENGTH_MIN characters or more mixes both.\n\nModule hscaffold.model.module.adoption.rule.source.source\n  class RuleSource(BaseModel): extra=\"forbid\", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too\n    EXCERPT_LENGTH_MAX: ClassVar[int] = 200; LINE_MIN: ClassVar[int] = 1\n    kind: RuleSourceKind (required)\n    path: str (required: relative POSIX path, or the host resource when kind is BRANCH_PROTECTION)\n    line_start: Optional[int] = None  (alias line-start)\n    line_end: Optional[int] = None  (alias line-end, needs line_start and is >= it)\n    setting: Optional[str] = None\n    excerpt: Optional[str] = None\n    read_by: str (required, alias read-by)\n    tool: Optional[str] = None\n  Texts are stripped, and an empty one is refused. A refusal of a text that holds a secret never quotes it.\n\nPackage hscaffold.model.module.adoption.rule.source.exception (file rule_source_exceptions.py)\n  SEInvalidRuleSourceException(SEInvalidModelException), then its subclasses SERuleSourceInvalidExcerpt, SERuleSourceInvalidKind, SERuleSourceInvalidLineEnd, SERuleSourceInvalidLineStart, SERuleSourceInvalidPath, SERuleSourceInvalidReadBy, SERuleSourceInvalidSetting, SERuleSourceInvalidTool\n  Each takes (cause: str, action: str), and the cause reads \"Invalid <kebab-case field>...\". A missing required key gives pydantic's ValidationError.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the extracted rule model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/adoption/rule/test_enums.py",
      "tests/model/module/adoption/rule/test_rule.py"
    ],
    "brief": "Write the tests of the extracted rule model, before its code.\n\nSpecifications: [E-F2-01](docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), [E-F2-02](docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), [BR-F2-02](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md). Rules: AGENT.md, Tests and Pydantic models.\n\nCover:\n- `test_enums.py`: one `TestEnums` class for both enums.\n- `test_rule.py`: `TestExtractedRule` with the six model tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip` (kebab-case keys).\n- Acceptance criterion 9: no source (`[]` or `None`) is refused with the word `sources` in the message, and a missing `sources` key gives a `ValidationError` naming it.\n- A statement that holds a token is refused, and its value is not in the message.\n- `enforced=True` with no enforcer is refused. A rule in conflict with itself is refused.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.adoption.rule.enums\n  @unique class ExtractedRuleOrigin(StrEnum): BRANCH_PROTECTION=\"branch-protection\", CI=\"ci\", CODEOWNERS=\"codeowners\", HOOK=\"hook\", INFERRED=\"inferred\", INSTRUCTION=\"instruction\", LINTER=\"linter\"\n  @unique class ExtractedRuleStatus(StrEnum): CONFIRMED=\"confirmed\", EDITED=\"edited\", EXTRACTED=\"extracted\", PROPOSED=\"proposed\", REJECTED=\"rejected\"\n\nModule hscaffold.model.module.adoption.rule.rule\n  class ExtractedRule(BaseModel): extra=\"forbid\", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too\n    ID_PATTERN: ClassVar[str] = r\"AR-\\d{2,}\" (full match)\n    id: str (required)\n    statement: str (required, stripped, not empty, refused when SecretText().holds_secret(value))\n    original_statement: Optional[str] = None  (alias original-statement, same secret check)\n    origin: ExtractedRuleOrigin (required)\n    status: ExtractedRuleStatus = ExtractedRuleStatus.EXTRACTED\n    sources: List[RuleSource] (required, at least one)\n    enforcers: List[str] = []\n    enforced: bool = False  (True with no enforcer is refused)\n    language: Optional[str] = None\n    conflicts_with: List[str] = []  (alias conflicts-with, ids of ID_PATTERN, never its own id)\n    decided_by: Optional[str] = None  (alias decided-by)\n\nPackage hscaffold.model.module.adoption.rule.exception (file extracted_rule_exceptions.py)\n  SEInvalidExtractedRuleException(SEInvalidModelException), then its subclasses SEExtractedRuleInvalidConflictsWith, SEExtractedRuleInvalidDecidedBy, SEExtractedRuleInvalidEnforced, SEExtractedRuleInvalidEnforcers, SEExtractedRuleInvalidId, SEExtractedRuleInvalidLanguage, SEExtractedRuleInvalidOrigin, SEExtractedRuleInvalidOriginalStatement, SEExtractedRuleInvalidSources, SEExtractedRuleInvalidStatement, SEExtractedRuleInvalidStatus\n  Each takes (cause: str, action: str), and the cause reads \"Invalid <kebab-case field>...\". A missing required key gives pydantic's ValidationError.\n\nUsed, built by another task\n  hscaffold.model.module.adoption.rule.source.source.RuleSource(kind=RuleSourceKind.CI, path=\"ci.yml\", line_start=3, read_by=\"ci\"), with RuleSourceKind in hscaffold.model.module.adoption.rule.source.enums\n  hscaffold.model.module.adoption.rule.secret.secret.SecretText().holds_secret(text: str) -> bool",
    "done_when": "`uv run pytest tests/model/module/adoption/rule/test_enums.py tests/model/module/adoption/rule/test_rule.py -n 2` fails only because the modules of the interface do not exist yet, and `uv run ruff check tests/model/module/adoption` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.model.module.adoption.rule.enums\n  @unique class ExtractedRuleOrigin(StrEnum): BRANCH_PROTECTION=\"branch-protection\", CI=\"ci\", CODEOWNERS=\"codeowners\", HOOK=\"hook\", INFERRED=\"inferred\", INSTRUCTION=\"instruction\", LINTER=\"linter\"\n  @unique class ExtractedRuleStatus(StrEnum): CONFIRMED=\"confirmed\", EDITED=\"edited\", EXTRACTED=\"extracted\", PROPOSED=\"proposed\", REJECTED=\"rejected\"\n\nModule hscaffold.model.module.adoption.rule.rule\n  class ExtractedRule(BaseModel): extra=\"forbid\", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too\n    ID_PATTERN: ClassVar[str] = r\"AR-\\d{2,}\" (full match)\n    id: str (required)\n    statement: str (required, stripped, not empty, refused when SecretText().holds_secret(value))\n    original_statement: Optional[str] = None  (alias original-statement, same secret check)\n    origin: ExtractedRuleOrigin (required)\n    status: ExtractedRuleStatus = ExtractedRuleStatus.EXTRACTED\n    sources: List[RuleSource] (required, at least one)\n    enforcers: List[str] = []\n    enforced: bool = False  (True with no enforcer is refused)\n    language: Optional[str] = None\n    conflicts_with: List[str] = []  (alias conflicts-with, ids of ID_PATTERN, never its own id)\n    decided_by: Optional[str] = None  (alias decided-by)\n\nPackage hscaffold.model.module.adoption.rule.exception (file extracted_rule_exceptions.py)\n  SEInvalidExtractedRuleException(SEInvalidModelException), then its subclasses SEExtractedRuleInvalidConflictsWith, SEExtractedRuleInvalidDecidedBy, SEExtractedRuleInvalidEnforced, SEExtractedRuleInvalidEnforcers, SEExtractedRuleInvalidId, SEExtractedRuleInvalidLanguage, SEExtractedRuleInvalidOrigin, SEExtractedRuleInvalidOriginalStatement, SEExtractedRuleInvalidSources, SEExtractedRuleInvalidStatement, SEExtractedRuleInvalidStatus\n  Each takes (cause: str, action: str), and the cause reads \"Invalid <kebab-case field>...\". A missing required key gives pydantic's ValidationError.\n\nUsed, built by another task\n  hscaffold.model.module.adoption.rule.source.source.RuleSource(kind=RuleSourceKind.CI, path=\"ci.yml\", line_start=3, read_by=\"ci\"), with RuleSourceKind in hscaffold.model.module.adoption.rule.source.enums\n  hscaffold.model.module.adoption.rule.secret.secret.SecretText().holds_secret(text: str) -> bool",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the scan finding models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/adoption/scan/test_enums.py",
      "tests/model/module/adoption/scan/file/test_file.py",
      "tests/model/module/adoption/scan/gap/test_gap.py",
      "tests/model/module/adoption/scan/language/test_language.py",
      "tests/model/module/adoption/scan/host/test_host.py",
      "tests/model/module/adoption/scan/tool/test_tool.py"
    ],
    "brief": "Write the tests of the five models that hold what the scan finds, before their code.\n\nSpecifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md), [Platforms](docs/specs/05-non-functional/platforms.md) (paths with forward slashes). Rules: AGENT.md, Tests and Pydantic models.\n\nCover, with one `Test<Model>` class per file and the six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`):\n- a path with a backslash, an absolute path and a path with `..` are refused;\n- a bool or a number below 1 is no file count;\n- a host address that holds a user, a password or a scheme is refused, and the message never quotes it;\n- `HostFinding()` means plain Git with no remote;\n- a tool with no file is refused;\n- `test_enums.py`: one `TestEnums` class for both enums.\n\nInterface (the tests and the code meet on it): Every model: BaseModel, extra=\"forbid\", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too. Texts are stripped, and an empty one is refused. A None list becomes [].\n\nModule hscaffold.model.module.adoption.scan.enums\n  @unique class GapKind(StrEnum): NOT_READ=\"not-read\", NOT_SCANNED=\"not-scanned\"\n  @unique class ScanPart(StrEnum): AI_TOOL=\"ai-tool\", CI=\"ci\", CODE_OWNER=\"code-owner\", FILE=\"file\", GIT_HOST=\"git-host\", HOOK=\"hook\", LANGUAGE=\"language\"\n\nModule hscaffold.model.module.adoption.scan.file.file\n  class FileFinding: FILE_COUNT_MIN: ClassVar[int] = 1\n    path: str (required, relative POSIX; a folder ends with \"/\")\n    file_count: int = 1\n    found_by: Optional[str] = None  (registered name of the adapter that named it)\n\nModule hscaffold.model.module.adoption.scan.gap.gap\n  class ScanGap: kind: GapKind (required), part: ScanPart (required), subject: str (required: a path, or the registered name of a pack or adapter), reason: str (required)\n\nModule hscaffold.model.module.adoption.scan.language.language\n  class LanguageFinding: id: str (required), name: str (required), folders: List[str] (required, at least one, relative POSIX, \".\" allowed), package_manager: Optional[str] = None, config_files: List[str] = [] (relative POSIX)\n\nModule hscaffold.model.module.adoption.scan.host.host\n  class HostFinding: adapter_id: Optional[str] = None, adapter_name: Optional[str] = None, remote: Optional[str] = None, address: Optional[str] = None (\"<host>/<path>\": no scheme, no \"@\", no port)\n    HostFinding() means plain Git with no remote. With no adapter_id but an address, it is a remote no adapter claims.\n\nModule hscaffold.model.module.adoption.scan.tool.tool\n  class ToolFinding: id: str (required), name: str (required), files: List[FileFinding] (required, at least one)\n\nExceptions, each in the package `exception` of its model's folder, each taking (cause: str, action: str), the cause reading \"Invalid <kebab-case field>...\", the base subclassing SEInvalidModelException:\n  file/exception (file_finding_exceptions.py): SEInvalidFileFindingException, SEFileFindingInvalidFileCount, SEFileFindingInvalidFoundBy, SEFileFindingInvalidPath\n  gap/exception (scan_gap_exceptions.py): SEInvalidScanGapException, SEScanGapInvalidKind, SEScanGapInvalidPart, SEScanGapInvalidReason, SEScanGapInvalidSubject\n  language/exception (language_finding_exceptions.py): SEInvalidLanguageFindingException, SELanguageFindingInvalidConfigFiles, SELanguageFindingInvalidFolders, SELanguageFindingInvalidId, SELanguageFindingInvalidName, SELanguageFindingInvalidPackageManager\n  host/exception (host_finding_exceptions.py): SEInvalidHostFindingException, SEHostFindingInvalidAdapterId, SEHostFindingInvalidAdapterName, SEHostFindingInvalidAddress, SEHostFindingInvalidRemote\n  tool/exception (tool_finding_exceptions.py): SEInvalidToolFindingException, SEToolFindingInvalidFiles, SEToolFindingInvalidId, SEToolFindingInvalidName\nA missing required key gives pydantic's ValidationError.",
    "done_when": "`uv run pytest tests/model/module/adoption/scan/test_enums.py tests/model/module/adoption/scan/file tests/model/module/adoption/scan/gap tests/model/module/adoption/scan/language tests/model/module/adoption/scan/host tests/model/module/adoption/scan/tool -n 2` fails only because the modules of the interface do not exist yet, and `uv run ruff check tests/model/module/adoption` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Every model: BaseModel, extra=\"forbid\", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too. Texts are stripped, and an empty one is refused. A None list becomes [].\n\nModule hscaffold.model.module.adoption.scan.enums\n  @unique class GapKind(StrEnum): NOT_READ=\"not-read\", NOT_SCANNED=\"not-scanned\"\n  @unique class ScanPart(StrEnum): AI_TOOL=\"ai-tool\", CI=\"ci\", CODE_OWNER=\"code-owner\", FILE=\"file\", GIT_HOST=\"git-host\", HOOK=\"hook\", LANGUAGE=\"language\"\n\nModule hscaffold.model.module.adoption.scan.file.file\n  class FileFinding: FILE_COUNT_MIN: ClassVar[int] = 1\n    path: str (required, relative POSIX; a folder ends with \"/\")\n    file_count: int = 1\n    found_by: Optional[str] = None  (registered name of the adapter that named it)\n\nModule hscaffold.model.module.adoption.scan.gap.gap\n  class ScanGap: kind: GapKind (required), part: ScanPart (required), subject: str (required: a path, or the registered name of a pack or adapter), reason: str (required)\n\nModule hscaffold.model.module.adoption.scan.language.language\n  class LanguageFinding: id: str (required), name: str (required), folders: List[str] (required, at least one, relative POSIX, \".\" allowed), package_manager: Optional[str] = None, config_files: List[str] = [] (relative POSIX)\n\nModule hscaffold.model.module.adoption.scan.host.host\n  class HostFinding: adapter_id: Optional[str] = None, adapter_name: Optional[str] = None, remote: Optional[str] = None, address: Optional[str] = None (\"<host>/<path>\": no scheme, no \"@\", no port)\n    HostFinding() means plain Git with no remote. With no adapter_id but an address, it is a remote no adapter claims.\n\nModule hscaffold.model.module.adoption.scan.tool.tool\n  class ToolFinding: id: str (required), name: str (required), files: List[FileFinding] (required, at least one)\n\nExceptions, each in the package `exception` of its model's folder, each taking (cause: str, action: str), the cause reading \"Invalid <kebab-case field>...\", the base subclassing SEInvalidModelException:\n  file/exception (file_finding_exceptions.py): SEInvalidFileFindingException, SEFileFindingInvalidFileCount, SEFileFindingInvalidFoundBy, SEFileFindingInvalidPath\n  gap/exception (scan_gap_exceptions.py): SEInvalidScanGapException, SEScanGapInvalidKind, SEScanGapInvalidPart, SEScanGapInvalidReason, SEScanGapInvalidSubject\n  language/exception (language_finding_exceptions.py): SEInvalidLanguageFindingException, SELanguageFindingInvalidConfigFiles, SELanguageFindingInvalidFolders, SELanguageFindingInvalidId, SELanguageFindingInvalidName, SELanguageFindingInvalidPackageManager\n  host/exception (host_finding_exceptions.py): SEInvalidHostFindingException, SEHostFindingInvalidAdapterId, SEHostFindingInvalidAdapterName, SEHostFindingInvalidAddress, SEHostFindingInvalidRemote\n  tool/exception (tool_finding_exceptions.py): SEInvalidToolFindingException, SEToolFindingInvalidFiles, SEToolFindingInvalidId, SEToolFindingInvalidName\nA missing required key gives pydantic's ValidationError.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the scan result, the adopt state and the stages",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/adoption/scan/result/test_result.py",
      "tests/model/module/adoption/state/test_state.py",
      "tests/model/module/adoption/step/test_enums.py"
    ],
    "brief": "Write the tests of the model of a whole scan, of the state the steps of `adopt` share, and of the enum that orders the steps, before their code.\n\nSpecifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md) (order of the steps). Rules: AGENT.md, Tests and Pydantic models.\n\nCover:\n- `TestScanResult` and `TestAdoptState`, each with `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`.\n- `is_empty()`: true for a result with no finding and no gap, also with `HostFinding()`. False as soon as one language, file, tool, specification, front end, remote or gap is there.\n- The state can be changed (`state.scan = result`), and an assignment is validated.\n- `TestEnums` for `AdoptStage`: the members, in the order of the flow.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.adoption.scan.result.result\n  class ScanResult(BaseModel): extra=\"forbid\", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too. A None list becomes [].\n    DURATION_S_MIN: ClassVar[float] = 0.0\n    root: Path (required, absolute)\n    duration_s: float = 0.0\n    languages: List[LanguageFinding] = []\n    host: Optional[HostFinding] = None  (None: the host could not be determined)\n    ci_files: List[FileFinding] = []\n    hooks: List[FileFinding] = []\n    code_owners: List[FileFinding] = []\n    ai_tools: List[ToolFinding] = []\n    specifications: List[str] = []  (folders, relative POSIX)\n    front_ends: List[str] = []  (folders, relative POSIX, \".\" allowed)\n    gaps: List[ScanGap] = []\n    def is_empty(self) -> bool: True when every list is empty and the host is None or has no remote\n  Package ...scan.result.exception (scan_result_exceptions.py): SEInvalidScanResultException(SEInvalidModelException), SEScanResultInvalidAiTools, SEScanResultInvalidCiFiles, SEScanResultInvalidCodeOwners, SEScanResultInvalidDurationS, SEScanResultInvalidFrontEnds, SEScanResultInvalidGaps, SEScanResultInvalidHooks, SEScanResultInvalidHost, SEScanResultInvalidLanguages, SEScanResultInvalidRoot, SEScanResultInvalidSpecifications\n\nModule hscaffold.model.module.adoption.state.state\n  class AdoptState(BaseModel): extra=\"forbid\", validate_default, validate_assignment, not frozen, kebab-case aliases\n    root: Path (required, absolute)\n    scan: Optional[ScanResult] = None\n    rules: List[ExtractedRule] = []\n  Package ...state.exception (adopt_state_exceptions.py): SEInvalidAdoptStateException(SEInvalidModelException), SEAdoptStateInvalidRoot, SEAdoptStateInvalidRules, SEAdoptStateInvalidScan\n\nModule hscaffold.model.module.adoption.step.enums\n  @unique class AdoptStage(StrEnum), members in the order of FL-F2-01: SCAN=\"scan\", INSTRUCTION=\"instruction\", LINTER=\"linter\", PIPELINE=\"pipeline\", INFERENCE=\"inference\", MERGE=\"merge\", REVIEW=\"review\", INSTALL=\"install\"\n\nEvery exception takes (cause: str, action: str). Used, built by other tasks, all under hscaffold.model.module.adoption:\n  scan.enums: GapKind (NOT_READ, NOT_SCANNED), ScanPart (AI_TOOL, CI, CODE_OWNER, FILE, GIT_HOST, HOOK, LANGUAGE)\n  scan.file.file.FileFinding(path, file_count=1, found_by=None); scan.gap.gap.ScanGap(kind, part, subject, reason); scan.language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[]); scan.host.host.HostFinding(adapter_id=None, adapter_name=None, remote=None, address=None); scan.tool.tool.ToolFinding(id, name, files)\n  rule.rule.ExtractedRule(id=\"AR-01\", statement, origin=ExtractedRuleOrigin.CI, sources=[RuleSource(kind=RuleSourceKind.CI, path=\"ci.yml\", read_by=\"ci\")]), enums in rule.enums and rule.source.enums, RuleSource in rule.source.source",
    "done_when": "`uv run pytest tests/model/module/adoption/scan/result tests/model/module/adoption/state tests/model/module/adoption/step -n 2` fails only because the modules of the interface do not exist yet, and `uv run ruff check tests/model/module/adoption` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.model.module.adoption.scan.result.result\n  class ScanResult(BaseModel): extra=\"forbid\", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too. A None list becomes [].\n    DURATION_S_MIN: ClassVar[float] = 0.0\n    root: Path (required, absolute)\n    duration_s: float = 0.0\n    languages: List[LanguageFinding] = []\n    host: Optional[HostFinding] = None  (None: the host could not be determined)\n    ci_files: List[FileFinding] = []\n    hooks: List[FileFinding] = []\n    code_owners: List[FileFinding] = []\n    ai_tools: List[ToolFinding] = []\n    specifications: List[str] = []  (folders, relative POSIX)\n    front_ends: List[str] = []  (folders, relative POSIX, \".\" allowed)\n    gaps: List[ScanGap] = []\n    def is_empty(self) -> bool: True when every list is empty and the host is None or has no remote\n  Package ...scan.result.exception (scan_result_exceptions.py): SEInvalidScanResultException(SEInvalidModelException), SEScanResultInvalidAiTools, SEScanResultInvalidCiFiles, SEScanResultInvalidCodeOwners, SEScanResultInvalidDurationS, SEScanResultInvalidFrontEnds, SEScanResultInvalidGaps, SEScanResultInvalidHooks, SEScanResultInvalidHost, SEScanResultInvalidLanguages, SEScanResultInvalidRoot, SEScanResultInvalidSpecifications\n\nModule hscaffold.model.module.adoption.state.state\n  class AdoptState(BaseModel): extra=\"forbid\", validate_default, validate_assignment, not frozen, kebab-case aliases\n    root: Path (required, absolute)\n    scan: Optional[ScanResult] = None\n    rules: List[ExtractedRule] = []\n  Package ...state.exception (adopt_state_exceptions.py): SEInvalidAdoptStateException(SEInvalidModelException), SEAdoptStateInvalidRoot, SEAdoptStateInvalidRules, SEAdoptStateInvalidScan\n\nModule hscaffold.model.module.adoption.step.enums\n  @unique class AdoptStage(StrEnum), members in the order of FL-F2-01: SCAN=\"scan\", INSTRUCTION=\"instruction\", LINTER=\"linter\", PIPELINE=\"pipeline\", INFERENCE=\"inference\", MERGE=\"merge\", REVIEW=\"review\", INSTALL=\"install\"\n\nEvery exception takes (cause: str, action: str). Used, built by other tasks, all under hscaffold.model.module.adoption:\n  scan.enums: GapKind (NOT_READ, NOT_SCANNED), ScanPart (AI_TOOL, CI, CODE_OWNER, FILE, GIT_HOST, HOOK, LANGUAGE)\n  scan.file.file.FileFinding(path, file_count=1, found_by=None); scan.gap.gap.ScanGap(kind, part, subject, reason); scan.language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[]); scan.host.host.HostFinding(adapter_id=None, adapter_name=None, remote=None, address=None); scan.tool.tool.ToolFinding(id, name, files)\n  rule.rule.ExtractedRule(id=\"AR-01\", statement, origin=ExtractedRuleOrigin.CI, sources=[RuleSource(kind=RuleSourceKind.CI, path=\"ci.yml\", read_by=\"ci\")]), enums in rule.enums and rule.source.enums, RuleSource in rule.source.source",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of a Git host adapter claiming a remote and its CI files",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/test_recognition.py"
    ],
    "brief": "Write the tests of the two new optional operations of the Git host adapters, before their code: which remote an adapter claims, and which CI files it knows.\n\nSpecifications: [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) (a new optional operation with a default keeps the version), [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).\n\nOne class `TestGitHostRecognition`. Cover:\n- each of the three adapters claims its own host and a sub-domain of it, in any case, and none of `evilgithub.com`, `github.com.example.org` and the empty string;\n- the plain adapter claims nothing and knows no CI file;\n- `ci_files` gives existing files only, sorted, changes nothing, and gives `[]` in an empty folder;\n- an adapter that declares nothing (the stand-in `FakeGitHost` of tests/contract/git/host/fake/host.py) keeps the defaults;\n- `GitHostAdapter.OPERATIONS` and the contract version are unchanged.\nDo not change tests/extension/adapter/git/test_host.py.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.git.host, class GitHostAdapter (existing, constructor (config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger=None)), new members, neither abstract nor listed in OPERATIONS or CONTRACT:\n  DISPLAY_NAME: ClassVar[str] = \"\"\n  REMOTE_HOSTS: ClassVar[Tuple[str, ...]] = ()\n  CI_PATHS: ClassVar[Tuple[str, ...]] = ()  (glob patterns relative to the project root)\n  def claims_remote(self, host: str) -> bool: True when host, lower-cased and stripped, is one of REMOTE_HOSTS or a sub-domain of one. Only the host name is given, never the address.\n  def ci_files(self, root: Path) -> List[Path]: the existing files matching CI_PATHS, as root-joined paths, sorted, without duplicates. It reads no content and writes nothing.\n\nValues\n  hscaffold.extension.adapter.git.github.github.GitHubAdapter: DISPLAY_NAME=\"GitHub\", REMOTE_HOSTS=(\"github.com\",), CI_PATHS=(\".github/workflows/*.yml\", \".github/workflows/*.yaml\")\n  hscaffold.extension.adapter.git.gitlab.gitlab.GitLabAdapter: DISPLAY_NAME=\"GitLab\", REMOTE_HOSTS=(\"gitlab.com\",), CI_PATHS=(\".gitlab-ci.yml\",)\n  hscaffold.extension.adapter.git.bitbucket.bitbucket.BitbucketAdapter (keep the existing class name of the file): DISPLAY_NAME=\"Bitbucket\", REMOTE_HOSTS=(\"bitbucket.org\",), CI_PATHS=(\"bitbucket-pipelines.yml\",)\n  The plain adapter is unchanged and inherits the defaults.",
    "done_when": "`uv run pytest tests/extension/adapter/git/test_recognition.py -n 2` loads and fails only on the missing members of the interface, and `uv run ruff check tests/extension/adapter/git` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.extension.adapter.git.host, class GitHostAdapter (existing, constructor (config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger=None)), new members, neither abstract nor listed in OPERATIONS or CONTRACT:\n  DISPLAY_NAME: ClassVar[str] = \"\"\n  REMOTE_HOSTS: ClassVar[Tuple[str, ...]] = ()\n  CI_PATHS: ClassVar[Tuple[str, ...]] = ()  (glob patterns relative to the project root)\n  def claims_remote(self, host: str) -> bool: True when host, lower-cased and stripped, is one of REMOTE_HOSTS or a sub-domain of one. Only the host name is given, never the address.\n  def ci_files(self, root: Path) -> List[Path]: the existing files matching CI_PATHS, as root-joined paths, sorted, without duplicates. It reads no content and writes nothing.\n\nValues\n  hscaffold.extension.adapter.git.github.github.GitHubAdapter: DISPLAY_NAME=\"GitHub\", REMOTE_HOSTS=(\"github.com\",), CI_PATHS=(\".github/workflows/*.yml\", \".github/workflows/*.yaml\")\n  hscaffold.extension.adapter.git.gitlab.gitlab.GitLabAdapter: DISPLAY_NAME=\"GitLab\", REMOTE_HOSTS=(\"gitlab.com\",), CI_PATHS=(\".gitlab-ci.yml\",)\n  hscaffold.extension.adapter.git.bitbucket.bitbucket.BitbucketAdapter (keep the existing class name of the file): DISPLAY_NAME=\"Bitbucket\", REMOTE_HOSTS=(\"bitbucket.org\",), CI_PATHS=(\"bitbucket-pipelines.yml\",)\n  The plain adapter is unchanged and inherits the defaults.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the recognition of a Python project",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/pack/python/recognition/test_recogniser.py",
      "tests/extension/pack/python/test_other_operations.py"
    ],
    "brief": "Write the tests of the recognition of a Python project, before its code.\n\nSpecifications: [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).\n\n- `recognition/test_recogniser.py`, class `TestPythonRecogniser`: each marker file, the root and the sub-folder cases, each lock file, each `[tool.*]` table, the lock file winning over the table, `requirements.txt` giving `pip`, no manager found, an invalid TOML giving a recognition with no manager and a warning in `caplog` that never quotes the file, the skipped folders, and nothing written.\n- `test_other_operations.py`: the test `test_recognise_finds_nothing_in_a_folder_with_a_pyproject_and_changes_nothing` asserts today's `None`. Replace it by one that expects `folders == [\".\"]` and the folder unchanged. Keep every other test.\n\n`tests/extension/pack/python/` is at the five-file limit: add no file to it.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.pack.python.recognition.recogniser\n  class PythonRecogniser\n    MARKERS: ClassVar[Tuple[str, ...]] = (\"pyproject.toml\", \"setup.py\", \"requirements.txt\", \"Pipfile\")\n    SKIPPED: ClassVar[FrozenSet[str]] = frozenset({\"node_modules\", \"venv\", \"__pycache__\"})  (hidden folders are skipped too)\n    LOCK_FILES: ClassVar[Dict[str, str]] = {\"uv.lock\": \"uv\", \"poetry.lock\": \"poetry\", \"pdm.lock\": \"pdm\", \"Pipfile.lock\": \"pipenv\"}\n    TOOL_TABLES: ClassVar[Tuple[str, ...]] = (\"uv\", \"poetry\", \"pdm\")\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def recognise(self, folder: Path) -> Optional[PackRecognition]\n      folders: [\".\"] when a marker is at the root, else the sorted names of the direct sub-folders that hold one. None when there is none.\n      package_manager: from the first folder that tells it, root first: a lock file, then a [tool.<name>] table of pyproject.toml, then \"pipenv\" for a Pipfile, then \"pip\" for requirements.txt, else None.\n      An unreadable or invalid pyproject.toml is a WARNING that names only the error's type, and the folder stays recognised.\n\nExisting: hscaffold.model.extension.pack.recognition.recognition.PackRecognition(folders: List[str], package_manager: Optional[str])\n\nModule hscaffold.extension.pack.python.python, class PythonPack (existing)\n  def recognise(self, folder: Path) -> Optional[PackRecognition]: gives PythonRecogniser().recognise(folder)",
    "done_when": "`uv run pytest tests/extension/pack/python/recognition tests/extension/pack/python/test_other_operations.py -n 2` fails only because the recogniser does not exist and `PythonPack.recognise` still answers `None`, and `uv run ruff check tests/extension/pack/python` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.extension.pack.python.recognition.recogniser\n  class PythonRecogniser\n    MARKERS: ClassVar[Tuple[str, ...]] = (\"pyproject.toml\", \"setup.py\", \"requirements.txt\", \"Pipfile\")\n    SKIPPED: ClassVar[FrozenSet[str]] = frozenset({\"node_modules\", \"venv\", \"__pycache__\"})  (hidden folders are skipped too)\n    LOCK_FILES: ClassVar[Dict[str, str]] = {\"uv.lock\": \"uv\", \"poetry.lock\": \"poetry\", \"pdm.lock\": \"pdm\", \"Pipfile.lock\": \"pipenv\"}\n    TOOL_TABLES: ClassVar[Tuple[str, ...]] = (\"uv\", \"poetry\", \"pdm\")\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def recognise(self, folder: Path) -> Optional[PackRecognition]\n      folders: [\".\"] when a marker is at the root, else the sorted names of the direct sub-folders that hold one. None when there is none.\n      package_manager: from the first folder that tells it, root first: a lock file, then a [tool.<name>] table of pyproject.toml, then \"pipenv\" for a Pipfile, then \"pip\" for requirements.txt, else None.\n      An unreadable or invalid pyproject.toml is a WARNING that names only the error's type, and the folder stays recognised.\n\nExisting: hscaffold.model.extension.pack.recognition.recognition.PackRecognition(folders: List[str], package_manager: Optional[str])\n\nModule hscaffold.extension.pack.python.python, class PythonPack (existing)\n  def recognise(self, folder: Path) -> Optional[PackRecognition]: gives PythonRecogniser().recognise(folder)",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the adoption errors and of the caller of packs and adapters",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/exception/test_adoption_errors.py",
      "tests/module/adoption/scan/plugin/test_plugin.py"
    ],
    "brief": "Write the tests of the adoption errors and of `PluginRoll`, the one place that calls packs and adapters, before their code.\n\nSpecifications: [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [BR-F2-02](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md).\n\nUse real packages installed with `ThrowAwayPackage` of tests/extension/registry/throw_away_package.py and a real `Registry(paths=[str(site)])`, no mock. Read that helper and its present users first.\n\nCover acceptance criteria 7 and 8:\n- an installed third-party plugin is asked with no change to the engine;\n- one that fails at import, at construction or on the question gives one `not-scanned` gap with its name and the error, and the others are still asked;\n- a plugin that failed once is not asked again;\n- two packages declaring one name give a gap and no crash;\n- an `SEException` gives its cause as reason, any other exception its type name only, and a cause that holds a token its type name only: the token is in neither the gap nor `caplog`;\n- each error's exit code and its two sentences (`cause`, `action`).\n\nInterface (the tests and the code meet on it): Package hscaffold.module.adoption.exception (file adoption_errors.py), each taking (cause: str, action: str)\n  SEAdoptionError(SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  SEAdoptionDuplicateStepError(SEAdoptionError): two steps for one stage\n  SEAdoptionNothingFoundError(SEAdoptionError): nothing to adopt\n\nModule hscaffold.module.adoption.scan.plugin.plugin\n  PluginT = TypeVar(\"PluginT\"); AnswerT = TypeVar(\"AnswerT\")\n  class PluginRoll(Generic[PluginT])\n    def __init__(self, registry: Registry, kind: RegistryKind, part: ScanPart, build: Callable[[str, Type[PluginT]], PluginT], logger: Optional[Logger] = None) -> None\n    gaps: List[ScanGap]  (each with kind NOT_SCANNED, the part given, the registered name as subject, or the kind's value when the names cannot be listed)\n    def ask(self, question: Callable[[str, PluginT], AnswerT]) -> List[Tuple[str, AnswerT]]\n      For each registered name, in the registry's order: loads and builds the plugin once, calls question(name, plugin) and keeps (name, answer). Any Exception becomes one gap and a WARNING log, the plugin is left out from then on, and the next is asked. KeyboardInterrupt is never caught.\n    The reason of a gap is error.cause for an SEException, unless SecretText().holds_secret(cause), else type(error).__name__.\n\nUsed\n  hscaffold.extension.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, paths: Optional[List[str]] = None), .names(kind) -> List[str], .get(kind, name) -> type\n  hscaffold.model.extension.registry.enums.RegistryKind (LANGUAGE_PACK, GIT_HOST, AI_TOOL...)\n  hscaffold.core.exception: SEException(cause, action) with .cause, SEError; ExitCode in hscaffold.core.exception.enums\n  Built by other tasks: hscaffold.model.module.adoption.scan.enums (GapKind.NOT_READ, GapKind.NOT_SCANNED, ScanPart.AI_TOOL, CI, CODE_OWNER, FILE, GIT_HOST, HOOK, LANGUAGE); hscaffold.model.module.adoption.scan.gap.gap.ScanGap(kind, part, subject, reason); hscaffold.model.module.adoption.rule.secret.secret.SecretText().holds_secret(text) -> bool",
    "done_when": "`uv run pytest tests/module/adoption/exception tests/module/adoption/scan/plugin -n 2` fails only because the modules of the interface do not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Package hscaffold.module.adoption.exception (file adoption_errors.py), each taking (cause: str, action: str)\n  SEAdoptionError(SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  SEAdoptionDuplicateStepError(SEAdoptionError): two steps for one stage\n  SEAdoptionNothingFoundError(SEAdoptionError): nothing to adopt\n\nModule hscaffold.module.adoption.scan.plugin.plugin\n  PluginT = TypeVar(\"PluginT\"); AnswerT = TypeVar(\"AnswerT\")\n  class PluginRoll(Generic[PluginT])\n    def __init__(self, registry: Registry, kind: RegistryKind, part: ScanPart, build: Callable[[str, Type[PluginT]], PluginT], logger: Optional[Logger] = None) -> None\n    gaps: List[ScanGap]  (each with kind NOT_SCANNED, the part given, the registered name as subject, or the kind's value when the names cannot be listed)\n    def ask(self, question: Callable[[str, PluginT], AnswerT]) -> List[Tuple[str, AnswerT]]\n      For each registered name, in the registry's order: loads and builds the plugin once, calls question(name, plugin) and keeps (name, answer). Any Exception becomes one gap and a WARNING log, the plugin is left out from then on, and the next is asked. KeyboardInterrupt is never caught.\n    The reason of a gap is error.cause for an SEException, unless SecretText().holds_secret(cause), else type(error).__name__.\n\nUsed\n  hscaffold.extension.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, paths: Optional[List[str]] = None), .names(kind) -> List[str], .get(kind, name) -> type\n  hscaffold.model.extension.registry.enums.RegistryKind (LANGUAGE_PACK, GIT_HOST, AI_TOOL...)\n  hscaffold.core.exception: SEException(cause, action) with .cause, SEError; ExitCode in hscaffold.core.exception.enums\n  Built by other tasks: hscaffold.model.module.adoption.scan.enums (GapKind.NOT_READ, GapKind.NOT_SCANNED, ScanPart.AI_TOOL, CI, CODE_OWNER, FILE, GIT_HOST, HOOK, LANGUAGE); hscaffold.model.module.adoption.scan.gap.gap.ScanGap(kind, part, subject, reason); hscaffold.model.module.adoption.rule.secret.secret.SecretText().holds_secret(text) -> bool",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the project tree",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/scan/tree/test_tree.py"
    ],
    "brief": "Write the tests of `ProjectTree`, which lists the names of the project's files without changing anything, before its code.\n\nSpecifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [BR-F2-01](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [Platforms](docs/specs/05-non-functional/platforms.md).\n\nOne class `TestProjectTree`. Cover:\n- sorted POSIX paths, the skipped folders, spaces and accents in names;\n- acceptance criterion 4: a file and a folder the process cannot read each give one `not-read` gap with a reason, and the walk ends. Use `chmod(0)` and restore it; skip when `os.access` still says readable (root user or Windows);\n- a broken link, and a link that leaves the root, are gaps and are never followed. Skip when the system refuses to make a link;\n- `finding` for a file, for a folder with its count, for a missing path, and for a path outside the root;\n- nothing is written, and the same gap is never listed twice.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.tree.tree\n  class ProjectTree\n    SKIPPED: ClassVar[FrozenSet[str]] = frozenset({\".git\", \".venv\", \"__pycache__\", \"node_modules\", \"venv\"})\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    root: Path  (resolved)\n    gaps: List[ScanGap]  (kind NOT_READ, part FILE, the relative POSIX path as subject, no duplicate)\n    def files(self) -> List[str]: every file below the root, relative POSIX, sorted. Walks once, then answers from memory. A file that cannot be read stays in the list and gives a gap.\n    def relative(self, path: Path) -> Optional[str]: the relative POSIX path, \".\" for the root, None outside it.\n    def finding(self, path: Path, found_by: Optional[str] = None) -> Optional[FileFinding]\n      A file: its path, count 1. A folder: its path ending with \"/\", its number of files. None when it is missing, empty or outside the root. It opens a file to check that it can be read: one that cannot is a gap and gives None. It never keeps or logs the content.\n  Reasons are short sentences: \"Permission denied.\", \"Broken link.\", \"Link outside the project.\", or \"Cannot be read (<error type>).\"\n\nUsed, built by other tasks\n  hscaffold.model.module.adoption.scan.enums (GapKind.NOT_READ, GapKind.NOT_SCANNED, ScanPart.FILE)\n  hscaffold.model.module.adoption.scan.gap.gap.ScanGap(kind, part, subject, reason)\n  hscaffold.model.module.adoption.scan.file.file.FileFinding(path, file_count=1, found_by=None)",
    "done_when": "`uv run pytest tests/module/adoption/scan/tree -n 2` fails only because the module of the interface does not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.adoption.scan.tree.tree\n  class ProjectTree\n    SKIPPED: ClassVar[FrozenSet[str]] = frozenset({\".git\", \".venv\", \"__pycache__\", \"node_modules\", \"venv\"})\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    root: Path  (resolved)\n    gaps: List[ScanGap]  (kind NOT_READ, part FILE, the relative POSIX path as subject, no duplicate)\n    def files(self) -> List[str]: every file below the root, relative POSIX, sorted. Walks once, then answers from memory. A file that cannot be read stays in the list and gives a gap.\n    def relative(self, path: Path) -> Optional[str]: the relative POSIX path, \".\" for the root, None outside it.\n    def finding(self, path: Path, found_by: Optional[str] = None) -> Optional[FileFinding]\n      A file: its path, count 1. A folder: its path ending with \"/\", its number of files. None when it is missing, empty or outside the root. It opens a file to check that it can be read: one that cannot is a gap and gives None. It never keeps or logs the content.\n  Reasons are short sentences: \"Permission denied.\", \"Broken link.\", \"Link outside the project.\", or \"Cannot be read (<error type>).\"\n\nUsed, built by other tasks\n  hscaffold.model.module.adoption.scan.enums (GapKind.NOT_READ, GapKind.NOT_SCANNED, ScanPart.FILE)\n  hscaffold.model.module.adoption.scan.gap.gap.ScanGap(kind, part, subject, reason)\n  hscaffold.model.module.adoption.scan.file.file.FileFinding(path, file_count=1, found_by=None)",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of the language finder and the AI tool finder",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/scan/language/test_language.py",
      "tests/module/adoption/scan/tool/test_tool.py"
    ],
    "brief": "Write the tests of the two finders that ask the language packs and the AI coding tool adapters, before their code.\n\nSpecifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).\n\nCover:\n- `test_language.py`, `TestLanguageFinder`: a TypeScript project through the shipped pack (its name, folder and manager), a third-party pack installed with `ThrowAwayPackage` (tests/extension/registry/throw_away_package.py), a pack that raises (gap, the others still listed), an empty folder.\n- `test_tool.py`, `TestToolFinder`: `CLAUDE.md` and a `.claude/` folder with its file count, a third-party adapter, an adapter that raises, an unreadable instruction file given as a gap, and a secret in an instruction file that is in neither the finding nor `caplog`.\nDo not assert the Python pack here: its recognition is wired by another task.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.language.language\n  class LanguageFinder\n    def __init__(self, registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None) -> None\n    gaps: List[ScanGap]  (property: the gaps of its packs, part LANGUAGE)\n    def find(self) -> List[LanguageFinding]: one per pack whose recognise(tree.root) is not None. id is the registered name, name is describe().name, config_files are the files of the recognised folders whose name matches a pattern of config_files().\n\nModule hscaffold.module.adoption.scan.tool.tool\n  class ToolFinder\n    def __init__(self, registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None) -> None\n    gaps: List[ScanGap]  (property: the gaps of its adapters, part AI_TOOL; an unreadable file is a gap of the tree)\n    def find(self) -> List[ToolFinding]: one per adapter with at least one existing path in instruction_files(tree.root). id is the registered name, name is DISPLAY_NAME, or the registered name when it is empty. Each path goes through tree.finding(path, name). Two files or more of one sub-folder become that one folder.\n\nUsed, existing\n  hscaffold.extension.registry.registry.Registry(contracts=None, paths=None); RegistryKind.LANGUAGE_PACK and RegistryKind.AI_TOOL in hscaffold.model.extension.registry.enums\n  LanguagePack (hscaffold.extension.pack.pack): describe() -> PackDescription, recognise(folder: Path) -> Optional[PackRecognition], config_files() -> List[str], CONTRACT\n  AiToolAdapter (hscaffold.extension.adapter.ai.tool): DISPLAY_NAME, instruction_files(root: Path) -> List[Path], built with no argument\nUsed, built by other tasks\n  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root: Path): root, gaps: List[ScanGap], files() -> List[str], finding(path: Path, found_by: Optional[str] = None) -> Optional[FileFinding] (a folder ends with \"/\")\n  hscaffold.module.adoption.scan.plugin.plugin.PluginRoll(registry, kind, part, build: Callable[[str, Type[PluginT]], PluginT]): gaps, ask(question: Callable[[str, PluginT], AnswerT]) -> List[Tuple[str, AnswerT]]. A failing plugin is a ScanGap of kind NOT_SCANNED with its registered name as subject.\n  Under hscaffold.model.module.adoption.scan: enums (GapKind.NOT_READ, GapKind.NOT_SCANNED, ScanPart.AI_TOOL, ScanPart.LANGUAGE, ScanPart.FILE), gap.gap.ScanGap(kind, part, subject, reason), language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[]), tool.tool.ToolFinding(id, name, files), file.file.FileFinding(path, file_count=1, found_by=None)",
    "done_when": "`uv run pytest tests/module/adoption/scan/language tests/module/adoption/scan/tool -n 2` fails only because the modules of the interface do not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.adoption.scan.language.language\n  class LanguageFinder\n    def __init__(self, registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None) -> None\n    gaps: List[ScanGap]  (property: the gaps of its packs, part LANGUAGE)\n    def find(self) -> List[LanguageFinding]: one per pack whose recognise(tree.root) is not None. id is the registered name, name is describe().name, config_files are the files of the recognised folders whose name matches a pattern of config_files().\n\nModule hscaffold.module.adoption.scan.tool.tool\n  class ToolFinder\n    def __init__(self, registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None) -> None\n    gaps: List[ScanGap]  (property: the gaps of its adapters, part AI_TOOL; an unreadable file is a gap of the tree)\n    def find(self) -> List[ToolFinding]: one per adapter with at least one existing path in instruction_files(tree.root). id is the registered name, name is DISPLAY_NAME, or the registered name when it is empty. Each path goes through tree.finding(path, name). Two files or more of one sub-folder become that one folder.\n\nUsed, existing\n  hscaffold.extension.registry.registry.Registry(contracts=None, paths=None); RegistryKind.LANGUAGE_PACK and RegistryKind.AI_TOOL in hscaffold.model.extension.registry.enums\n  LanguagePack (hscaffold.extension.pack.pack): describe() -> PackDescription, recognise(folder: Path) -> Optional[PackRecognition], config_files() -> List[str], CONTRACT\n  AiToolAdapter (hscaffold.extension.adapter.ai.tool): DISPLAY_NAME, instruction_files(root: Path) -> List[Path], built with no argument\nUsed, built by other tasks\n  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root: Path): root, gaps: List[ScanGap], files() -> List[str], finding(path: Path, found_by: Optional[str] = None) -> Optional[FileFinding] (a folder ends with \"/\")\n  hscaffold.module.adoption.scan.plugin.plugin.PluginRoll(registry, kind, part, build: Callable[[str, Type[PluginT]], PluginT]): gaps, ask(question: Callable[[str, PluginT], AnswerT]) -> List[Tuple[str, AnswerT]]. A failing plugin is a ScanGap of kind NOT_SCANNED with its registered name as subject.\n  Under hscaffold.model.module.adoption.scan: enums (GapKind.NOT_READ, GapKind.NOT_SCANNED, ScanPart.AI_TOOL, ScanPart.LANGUAGE, ScanPart.FILE), gap.gap.ScanGap(kind, part, subject, reason), language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[]), tool.tool.ToolFinding(id, name, files), file.file.FileFinding(path, file_count=1, found_by=None)",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests of the finder of hooks, code owners, specifications and front ends",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/scan/place/test_place.py"
    ],
    "brief": "Write the tests of `PlaceFinder`, which looks in the usual places that belong to no pack or adapter, before its code.\n\nSpecifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md).\n\nOne class `TestPlaceFinder`. Cover each place of the interface, the `.sample` hooks of Git left out, `CODEOWNERS` at the root, in `docs/` and in a hidden top-level folder, a `docs/specs/` folder with and without a file, a front end at the root and in a recognised sub-folder, a language folder with no page, and nothing written.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.place.place\n  class PlaceFinder\n    HOOK_PLACES: ClassVar[Tuple[str, ...]] = (\".pre-commit-config.yaml\", \".githooks\", \".husky\")\n    OWNER_FILE: ClassVar[str] = \"CODEOWNERS\"\n    SPECIFICATION_FOLDERS: ClassVar[Tuple[str, ...]] = (\"docs/specs\", \"docs/specifications\", \"specs\", \"specifications\")\n    PAGE_PLACES: ClassVar[Tuple[str, ...]] = (\"index.html\", \"public/index.html\", \"src/index.html\")\n    def __init__(self, tree: ProjectTree, logger: Optional[Logger] = None) -> None\n    def hooks(self) -> List[FileFinding]: the HOOK_PLACES that exist, then each file of .git/hooks that does not end with .sample\n    def code_owners(self) -> List[FileFinding]: OWNER_FILE at the root, in docs/ and in each hidden top-level folder but .git\n    def specifications(self) -> List[str]: the SPECIFICATION_FOLDERS that hold a file, relative POSIX, no trailing slash\n    def front_ends(self, languages: List[LanguageFinding]) -> List[str]: the recognised folders that hold one of PAGE_PLACES, sorted, no duplicate\n\nUsed, built by other tasks\n  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root: Path): root, gaps, files() -> List[str] (relative POSIX), finding(path: Path, found_by: Optional[str] = None) -> Optional[FileFinding] (a folder ends with \"/\" and holds its file count, None when missing or unreadable)\n  hscaffold.model.module.adoption.scan.file.file.FileFinding(path, file_count=1, found_by=None)\n  hscaffold.model.module.adoption.scan.language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[])",
    "done_when": "`uv run pytest tests/module/adoption/scan/place -n 2` fails only because the module of the interface does not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.adoption.scan.place.place\n  class PlaceFinder\n    HOOK_PLACES: ClassVar[Tuple[str, ...]] = (\".pre-commit-config.yaml\", \".githooks\", \".husky\")\n    OWNER_FILE: ClassVar[str] = \"CODEOWNERS\"\n    SPECIFICATION_FOLDERS: ClassVar[Tuple[str, ...]] = (\"docs/specs\", \"docs/specifications\", \"specs\", \"specifications\")\n    PAGE_PLACES: ClassVar[Tuple[str, ...]] = (\"index.html\", \"public/index.html\", \"src/index.html\")\n    def __init__(self, tree: ProjectTree, logger: Optional[Logger] = None) -> None\n    def hooks(self) -> List[FileFinding]: the HOOK_PLACES that exist, then each file of .git/hooks that does not end with .sample\n    def code_owners(self) -> List[FileFinding]: OWNER_FILE at the root, in docs/ and in each hidden top-level folder but .git\n    def specifications(self) -> List[str]: the SPECIFICATION_FOLDERS that hold a file, relative POSIX, no trailing slash\n    def front_ends(self, languages: List[LanguageFinding]) -> List[str]: the recognised folders that hold one of PAGE_PLACES, sorted, no duplicate\n\nUsed, built by other tasks\n  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root: Path): root, gaps, files() -> List[str] (relative POSIX), finding(path: Path, found_by: Optional[str] = None) -> Optional[FileFinding] (a folder ends with \"/\" and holds its file count, None when missing or unreadable)\n  hscaffold.model.module.adoption.scan.file.file.FileFinding(path, file_count=1, found_by=None)\n  hscaffold.model.module.adoption.scan.language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[])",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Tests of the remote reader and the Git host finder",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/scan/host/remote/test_remote.py",
      "tests/module/adoption/scan/host/test_host.py"
    ],
    "brief": "Write the tests of the reading of the Git remote and of the adapter that claims it, before their code.\n\nSpecifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).\n\nUse real repositories made with the Git command in `tmp_path`, coroutines run with `asyncio.run`, and `ThrowAwayPackage` (tests/extension/registry/throw_away_package.py) for third-party adapters.\n\nCover:\n- `TestRemoteReader`: https, ssh and scp-like addresses, a port, a trailing `.git`, `origin` preferred over another remote, a local path and a `file://` remote with no address;\n- acceptance criterion 6: a user, a password or a token in the address is in neither the answer nor `caplog`;\n- acceptance criterion 5: no remote, and no repository at all, both give `HostFinding()`;\n- a broken repository (`.git` present, unusable) raises `SEGitError`;\n- `TestHostFinder`: each shipped host claimed, an unclaimed host given with its address and no adapter, a third-party adapter claiming its host, an adapter that raises (gap, the others asked, host `None` when nobody else claims), two adapters claiming one remote (host `None` and a gap naming both), a failing Git (host `None` and a gap), and the CI files with the adapter that named them.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.host.remote.remote\n  class RemoteReader\n    PREFERRED: ClassVar[str] = \"origin\"\n    def __init__(self, root: Path, process: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    async def read(self) -> HostFinding: adapter_id and adapter_name are None, remote is the remote's name (PREFERRED, else the first by name), address is \"<host>/<path>\" with no scheme, user, password, port, query or trailing \".git\", None for a local or file:// remote. HostFinding() when the folder is no repository or has no remote.\n      Runs local Git commands only (rev-parse, remote, config --get), never one that reaches the network.\n      Raises SEGitError when Git is missing, or fails while the root holds a .git.\n\nModule hscaffold.module.adoption.scan.host.host\n  class HostFinder\n    def __init__(self, registry: Registry, tree: ProjectTree, reader: Optional[RemoteReader] = None, logger: Optional[Logger] = None) -> None\n    gaps: List[ScanGap]  (property: those of the adapters and of the remote, part GIT_HOST)\n    def ci_files(self) -> List[FileFinding]: the ci_files(tree.root) of every adapter, through tree.finding(path, name), sorted by path, one entry per path\n    async def host(self) -> Optional[HostFinding]\n      The remote with the registered name and the DISPLAY_NAME (the name when empty) of the one adapter whose claims_remote(<host name>) is True. With no remote or no host name, HostFinding as read. With no claim, the remote with no adapter. None, with a gap, when Git fails, when two adapters claim it, or when nobody claims it and an adapter failed.\n    Adapters are built with (GitConfig(host=...), GitCaller.AGENT), the host being the registered name when GitHost knows it, else GitHost.PLAIN.\n\nUsed, existing\n  hscaffold.core.git.process.process.GitProcess: async call(arguments, cwd) -> str, async probe(arguments, cwd) -> Tuple[int, str]; SEGitError\n  GitConfig in hscaffold.model.core.config.git.config, GitHost in hscaffold.model.core.config.git.enums, GitCaller in hscaffold.model.extension.adapter.git.enums\n  Registry(contracts=None, paths=None) in hscaffold.extension.registry.registry, RegistryKind.GIT_HOST in hscaffold.model.extension.registry.enums\nUsed, built by other tasks\n  GitHostAdapter (hscaffold.extension.adapter.git.host): DISPLAY_NAME: ClassVar[str], claims_remote(host: str) -> bool, ci_files(root: Path) -> List[Path]\n  hscaffold.module.adoption.scan.plugin.plugin.PluginRoll(registry, kind, part, build: Callable[[str, Type[PluginT]], PluginT]): gaps, ask(question: Callable[[str, PluginT], AnswerT]) -> List[Tuple[str, AnswerT]]\n  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root: Path): root, gaps, files() -> List[str], finding(path: Path, found_by: Optional[str] = None) -> Optional[FileFinding]\n  Under hscaffold.model.module.adoption.scan: enums (GapKind.NOT_SCANNED, ScanPart.GIT_HOST), gap.gap.ScanGap(kind, part, subject, reason), host.host.HostFinding(adapter_id=None, adapter_name=None, remote=None, address=None), file.file.FileFinding(path, file_count=1, found_by=None)",
    "done_when": "`uv run pytest tests/module/adoption/scan/host -n 2` fails only because the modules and members of the interface do not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.adoption.scan.host.remote.remote\n  class RemoteReader\n    PREFERRED: ClassVar[str] = \"origin\"\n    def __init__(self, root: Path, process: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    async def read(self) -> HostFinding: adapter_id and adapter_name are None, remote is the remote's name (PREFERRED, else the first by name), address is \"<host>/<path>\" with no scheme, user, password, port, query or trailing \".git\", None for a local or file:// remote. HostFinding() when the folder is no repository or has no remote.\n      Runs local Git commands only (rev-parse, remote, config --get), never one that reaches the network.\n      Raises SEGitError when Git is missing, or fails while the root holds a .git.\n\nModule hscaffold.module.adoption.scan.host.host\n  class HostFinder\n    def __init__(self, registry: Registry, tree: ProjectTree, reader: Optional[RemoteReader] = None, logger: Optional[Logger] = None) -> None\n    gaps: List[ScanGap]  (property: those of the adapters and of the remote, part GIT_HOST)\n    def ci_files(self) -> List[FileFinding]: the ci_files(tree.root) of every adapter, through tree.finding(path, name), sorted by path, one entry per path\n    async def host(self) -> Optional[HostFinding]\n      The remote with the registered name and the DISPLAY_NAME (the name when empty) of the one adapter whose claims_remote(<host name>) is True. With no remote or no host name, HostFinding as read. With no claim, the remote with no adapter. None, with a gap, when Git fails, when two adapters claim it, or when nobody claims it and an adapter failed.\n    Adapters are built with (GitConfig(host=...), GitCaller.AGENT), the host being the registered name when GitHost knows it, else GitHost.PLAIN.\n\nUsed, existing\n  hscaffold.core.git.process.process.GitProcess: async call(arguments, cwd) -> str, async probe(arguments, cwd) -> Tuple[int, str]; SEGitError\n  GitConfig in hscaffold.model.core.config.git.config, GitHost in hscaffold.model.core.config.git.enums, GitCaller in hscaffold.model.extension.adapter.git.enums\n  Registry(contracts=None, paths=None) in hscaffold.extension.registry.registry, RegistryKind.GIT_HOST in hscaffold.model.extension.registry.enums\nUsed, built by other tasks\n  GitHostAdapter (hscaffold.extension.adapter.git.host): DISPLAY_NAME: ClassVar[str], claims_remote(host: str) -> bool, ci_files(root: Path) -> List[Path]\n  hscaffold.module.adoption.scan.plugin.plugin.PluginRoll(registry, kind, part, build: Callable[[str, Type[PluginT]], PluginT]): gaps, ask(question: Callable[[str, PluginT], AnswerT]) -> List[Tuple[str, AnswerT]]\n  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root: Path): root, gaps, files() -> List[str], finding(path: Path, found_by: Optional[str] = None) -> Optional[FileFinding]\n  Under hscaffold.model.module.adoption.scan: enums (GapKind.NOT_SCANNED, ScanPart.GIT_HOST), gap.gap.ScanGap(kind, part, subject, reason), host.host.HostFinding(adapter_id=None, adapter_name=None, remote=None, address=None), file.file.FileFinding(path, file_count=1, found_by=None)",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "Tests of the whole scan",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/scan/test_scan.py",
      "tests/module/adoption/scan/test_neutrality.py"
    ],
    "brief": "Write the tests of `ProjectScan`, which puts the finders together, before its code.\n\nSpecifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [BR-F2-01](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).\n\nCover:\n- `test_scan.py`, `TestProjectScan`: a TypeScript project in a real Git repository with a remote, a CI file, a `CLAUDE.md`, a hook, a `CODEOWNERS` and a `docs/specs/` folder fills each field. The duration comes from the clock given. An empty folder gives an empty result. The names, bytes and modification times of the whole folder, `.git` included, are the same after the scan (criterion 2). The gaps of every finder are in the result, each once.\n- `test_neutrality.py`, `TestScanNeutrality` (criterion 8): no file of src/hscaffold/module/adoption/ holds the registered name of a shipped pack or adapter as a string literal (read the names from `Registry`, parse with `ast`, leave docstrings out, and leave out the names `plain`, `generic` and `none`, which are ordinary words), and none imports `hscaffold.extension.pack.<name>` or `hscaffold.extension.adapter.<kind>.<name>`.\nRun coroutines with `asyncio.run`.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.scan\n  class ProjectScan\n    def __init__(self, root: Path, registry: Optional[Registry] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None\n      registry: a Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]) when None. clock: time.monotonic when None, read once before and once after the scan.\n    async def scan(self) -> ScanResult: reads only, writes nothing, makes no network call, and never raises for a pack, an adapter, a file or Git that fails: each is a gap of the result.\n\nUsed, built by other tasks\n  hscaffold.model.module.adoption.scan.result.result.ScanResult: root: Path, duration_s: float, languages: List[LanguageFinding], host: Optional[HostFinding], ci_files, hooks and code_owners: List[FileFinding], ai_tools: List[ToolFinding], specifications: List[str], front_ends: List[str], gaps: List[ScanGap], is_empty() -> bool\n  Findings: LanguageFinding(id, name, folders, package_manager, config_files), HostFinding(adapter_id, adapter_name, remote, address), FileFinding(path, file_count, found_by), ToolFinding(id, name, files), ScanGap(kind, part, subject, reason)\n  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root): root, gaps\n  hscaffold.module.adoption.scan.language.language.LanguageFinder(registry, tree): find() -> List[LanguageFinding], gaps\n  hscaffold.module.adoption.scan.tool.tool.ToolFinder(registry, tree): find() -> List[ToolFinding], gaps\n  hscaffold.module.adoption.scan.place.place.PlaceFinder(tree): hooks(), code_owners() -> List[FileFinding], specifications() -> List[str], front_ends(languages) -> List[str]\n  hscaffold.module.adoption.scan.host.host.HostFinder(registry, tree): ci_files() -> List[FileFinding], async host() -> Optional[HostFinding], gaps",
    "done_when": "`uv run pytest tests/module/adoption/scan/test_scan.py tests/module/adoption/scan/test_neutrality.py -n 2` fails only because the module of the interface does not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.adoption.scan.scan\n  class ProjectScan\n    def __init__(self, root: Path, registry: Optional[Registry] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None\n      registry: a Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]) when None. clock: time.monotonic when None, read once before and once after the scan.\n    async def scan(self) -> ScanResult: reads only, writes nothing, makes no network call, and never raises for a pack, an adapter, a file or Git that fails: each is a gap of the result.\n\nUsed, built by other tasks\n  hscaffold.model.module.adoption.scan.result.result.ScanResult: root: Path, duration_s: float, languages: List[LanguageFinding], host: Optional[HostFinding], ci_files, hooks and code_owners: List[FileFinding], ai_tools: List[ToolFinding], specifications: List[str], front_ends: List[str], gaps: List[ScanGap], is_empty() -> bool\n  Findings: LanguageFinding(id, name, folders, package_manager, config_files), HostFinding(adapter_id, adapter_name, remote, address), FileFinding(path, file_count, found_by), ToolFinding(id, name, files), ScanGap(kind, part, subject, reason)\n  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root): root, gaps\n  hscaffold.module.adoption.scan.language.language.LanguageFinder(registry, tree): find() -> List[LanguageFinding], gaps\n  hscaffold.module.adoption.scan.tool.tool.ToolFinder(registry, tree): find() -> List[ToolFinding], gaps\n  hscaffold.module.adoption.scan.place.place.PlaceFinder(tree): hooks(), code_owners() -> List[FileFinding], specifications() -> List[str], front_ends(languages) -> List[str]\n  hscaffold.module.adoption.scan.host.host.HostFinder(registry, tree): ci_files() -> List[FileFinding], async host() -> Optional[HostFinding], gaps",
    "wave": 1
  },
  {
    "id": "K13",
    "title": "Tests of the scan results screen",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/scan/view/test_view.py"
    ],
    "brief": "Write the tests of the scan results as the terminal shows them, before the code.\n\nSpecifications: [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md) (read every state it shows), [Platforms](docs/specs/05-non-functional/platforms.md).\n\nOne class `TestScanView`. Build `ScanResult` values by hand and read stdout in plain mode, as the tests of the other views do (see tests/core/terminal/output/ for how a plain console is made). Cover:\n- a full result: every row, two languages with their managers, the Git host with its remote, a folder with its file count;\n- `none` for each part with nothing, and no GUI row without a front end;\n- `plain Git` with no remote, and `plain Git (origin: git.example.org/team/app)` for a remote no adapter claims;\n- `not scanned` for a part that failed and found nothing, with the adapter and its reason under `Not read`;\n- an unreadable file under `Not read` with its reason;\n- an AI tool file shared by two tools printed once;\n- forward slashes only.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.view.view\n  class ScanView(TerminalView[ScanResult])  (constructor of the base: console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)\n    def display(self, shown: ScanResult) -> None, which prints in this order:\n      header(\"adopt\", \"<name of the root folder>  [1/4 Scan]\")\n      \"Scanned <root, forward slashes> in <duration with one decimal> s. Nothing was written.\"\n      a table of two columns, the labels being: Languages, Git host, CI, Hooks, Code owners, AI tool files, Specifications, GUI\n        Languages: \"<name> (<manager>)\", or \"<name>\", joined by \", \"\n        Git host: \"<adapter name> (<remote>: <address>)\", \"plain Git (<remote>: <address>)\" or \"plain Git\"\n        file rows: the paths joined by \", \", a folder as \"<path>/ (<n> files)\"\n        \"none\" when nothing was found, \"not scanned\" when nothing was found and the part has a NOT_SCANNED gap. The GUI row is left out when there is no front end. The CI row follows the gaps of GIT_HOST.\n      the section \"Will be read for rules\": rows \"AI tool instructions\", \"Linter and formatter\" (the config files of the languages) and \"CI, hooks, owners\", then \"Branch protection\" with \"skipped, the scan makes no network call\"\n      the section \"Not read\", only with a gap: one LineKind.WARNING line per gap, \"<subject>: <reason>\", with \"not scanned: \" before the reason for a NOT_SCANNED gap\n\nUsed, existing\n  hscaffold.core.terminal.output.view.view.TerminalView; hscaffold.core.terminal.output.console.console.TerminalConsole(probe, theme): header(command, title), line(kind, text), text(text, role=None), table(rows, headers); LineKind in hscaffold.core.terminal.output.theme.enums\nUsed, built by other tasks, under hscaffold.model.module.adoption.scan\n  result.result.ScanResult(root, duration_s=0.0, languages=[], host=None, ci_files=[], hooks=[], code_owners=[], ai_tools=[], specifications=[], front_ends=[], gaps=[])\n  language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[]); host.host.HostFinding(adapter_id=None, adapter_name=None, remote=None, address=None); file.file.FileFinding(path, file_count=1, found_by=None); tool.tool.ToolFinding(id, name, files); gap.gap.ScanGap(kind, part, subject, reason); enums.GapKind (NOT_READ, NOT_SCANNED); enums.ScanPart (AI_TOOL, CI, CODE_OWNER, FILE, GIT_HOST, HOOK, LANGUAGE)",
    "done_when": "`uv run pytest tests/module/adoption/scan/view -n 2` fails only because the module of the interface does not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.adoption.scan.view.view\n  class ScanView(TerminalView[ScanResult])  (constructor of the base: console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)\n    def display(self, shown: ScanResult) -> None, which prints in this order:\n      header(\"adopt\", \"<name of the root folder>  [1/4 Scan]\")\n      \"Scanned <root, forward slashes> in <duration with one decimal> s. Nothing was written.\"\n      a table of two columns, the labels being: Languages, Git host, CI, Hooks, Code owners, AI tool files, Specifications, GUI\n        Languages: \"<name> (<manager>)\", or \"<name>\", joined by \", \"\n        Git host: \"<adapter name> (<remote>: <address>)\", \"plain Git (<remote>: <address>)\" or \"plain Git\"\n        file rows: the paths joined by \", \", a folder as \"<path>/ (<n> files)\"\n        \"none\" when nothing was found, \"not scanned\" when nothing was found and the part has a NOT_SCANNED gap. The GUI row is left out when there is no front end. The CI row follows the gaps of GIT_HOST.\n      the section \"Will be read for rules\": rows \"AI tool instructions\", \"Linter and formatter\" (the config files of the languages) and \"CI, hooks, owners\", then \"Branch protection\" with \"skipped, the scan makes no network call\"\n      the section \"Not read\", only with a gap: one LineKind.WARNING line per gap, \"<subject>: <reason>\", with \"not scanned: \" before the reason for a NOT_SCANNED gap\n\nUsed, existing\n  hscaffold.core.terminal.output.view.view.TerminalView; hscaffold.core.terminal.output.console.console.TerminalConsole(probe, theme): header(command, title), line(kind, text), text(text, role=None), table(rows, headers); LineKind in hscaffold.core.terminal.output.theme.enums\nUsed, built by other tasks, under hscaffold.model.module.adoption.scan\n  result.result.ScanResult(root, duration_s=0.0, languages=[], host=None, ci_files=[], hooks=[], code_owners=[], ai_tools=[], specifications=[], front_ends=[], gaps=[])\n  language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[]); host.host.HostFinding(adapter_id=None, adapter_name=None, remote=None, address=None); file.file.FileFinding(path, file_count=1, found_by=None); tool.tool.ToolFinding(id, name, files); gap.gap.ScanGap(kind, part, subject, reason); enums.GapKind (NOT_READ, NOT_SCANNED); enums.ScanPart (AI_TOOL, CI, CODE_OWNER, FILE, GIT_HOST, HOOK, LANGUAGE)",
    "wave": 1
  },
  {
    "id": "K14",
    "title": "Tests of the base and the factory of an adopt step",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/step/test_step.py",
      "tests/module/adoption/step/recording_step.py",
      "tests/module/adoption/step/factory/test_factory.py"
    ],
    "brief": "Write the tests of the base class of the steps of `adopt` and of their factory, before their code.\n\nSpecifications: [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md). Rules: AGENT.md, Lifecycle and factories.\n\n- `recording_step.py`: a stand-in `RecordingStep(AdoptStep)`, alone in its file, with `STAGE = AdoptStage.INSTRUCTION`, whose `perform` notes in the state or on itself that it ran.\n- `test_step.py`, `TestAdoptStep`: `execute()` runs `perform` once, `exit_code` starts at `SUCCESS`, `close` is safe without `initialize`, an error of `perform` passes through, and a step without `perform` cannot be created.\n- `test_factory.py`, `TestAdoptStepFactory`: `create()` gives a new step of the class given, on the same state, console and registry.\nRun coroutines with `asyncio.run`.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.step.step\n  class AdoptStep(AsyncRunnable), abstract\n    STAGE: ClassVar[AdoptStage]  (declared by each concrete step)\n    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    exit_code: ExitCode = ExitCode.SUCCESS  (read after the run; any other value stops the flow)\n    async def initialize(self) -> None: nothing to acquire by default\n    async def run(self) -> None: awaits perform()\n    async def close(self) -> None: nothing to release by default\n    @abstractmethod async def perform(self) -> None: the work of one step\n\nModule hscaffold.module.adoption.step.factory.factory\n  class AdoptStepFactory(RunnableFactory[AdoptStep])\n    def __init__(self, step_class: Type[AdoptStep], state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    def create(self) -> AdoptStep\n\nUsed, existing\n  hscaffold.core.runnable.asynchronous.AsyncRunnable (execute()); hscaffold.core.runnable.factory.factory.RunnableFactory; hscaffold.core.terminal.output.console.console.TerminalConsole; hscaffold.extension.registry.registry.Registry; ExitCode in hscaffold.core.exception.enums\nUsed, built by other tasks\n  hscaffold.model.module.adoption.state.state.AdoptState(root: Path, scan=None, rules=[])\n  hscaffold.model.module.adoption.step.enums.AdoptStage: SCAN, INSTRUCTION, LINTER, PIPELINE, INFERENCE, MERGE, REVIEW, INSTALL",
    "done_when": "`uv run pytest tests/module/adoption/step/test_step.py tests/module/adoption/step/factory -n 2` fails only because the modules of the interface do not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.adoption.step.step\n  class AdoptStep(AsyncRunnable), abstract\n    STAGE: ClassVar[AdoptStage]  (declared by each concrete step)\n    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    exit_code: ExitCode = ExitCode.SUCCESS  (read after the run; any other value stops the flow)\n    async def initialize(self) -> None: nothing to acquire by default\n    async def run(self) -> None: awaits perform()\n    async def close(self) -> None: nothing to release by default\n    @abstractmethod async def perform(self) -> None: the work of one step\n\nModule hscaffold.module.adoption.step.factory.factory\n  class AdoptStepFactory(RunnableFactory[AdoptStep])\n    def __init__(self, step_class: Type[AdoptStep], state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    def create(self) -> AdoptStep\n\nUsed, existing\n  hscaffold.core.runnable.asynchronous.AsyncRunnable (execute()); hscaffold.core.runnable.factory.factory.RunnableFactory; hscaffold.core.terminal.output.console.console.TerminalConsole; hscaffold.extension.registry.registry.Registry; ExitCode in hscaffold.core.exception.enums\nUsed, built by other tasks\n  hscaffold.model.module.adoption.state.state.AdoptState(root: Path, scan=None, rules=[])\n  hscaffold.model.module.adoption.step.enums.AdoptStage: SCAN, INSTRUCTION, LINTER, PIPELINE, INFERENCE, MERGE, REVIEW, INSTALL",
    "wave": 1
  },
  {
    "id": "K15",
    "title": "Tests of the scan step and the registry of steps",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/scan/step/test_step.py",
      "tests/module/adoption/step/registry/test_registry.py",
      "tests/module/adoption/step/registry/late_step.py"
    ],
    "brief": "Write the tests of the first step of `adopt` and of the registry through which the later tickets add theirs, before their code.\n\nSpecifications: [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md), [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).\n\n- `scan/step/test_step.py`, `TestScanStep`: the result is put in the state and printed. An empty folder raises `SEAdoptionNothingFoundError`, whose cause names the folder and whose action names `hscaffold init`. A folder with nothing but a gap does not raise.\n- `step/registry/late_step.py`: a stand-in step alone in its file, for the stage `INSTRUCTION`.\n- `step/registry/test_registry.py`, `TestAdoptStepRegistry`: the default holds the scan step only. A step registered later comes after the scan, whatever the order of registration (criterion 10). A second step for one stage is refused and names the stage. Two registries share nothing.\nRun coroutines with `asyncio.run`.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.step.step\n  class ScanStep(AdoptStep): STAGE = AdoptStage.SCAN\n    async def perform(self) -> None: runs ProjectScan(state.root, registry).scan(). When the result is_empty(), logs at ERROR and raises SEAdoptionNothingFoundError(\"Nothing found in <root, forward slashes>.\", 'Run \"hscaffold init\" to set up a new project.'). Else sets state.scan and displays it with ScanView(console).\n\nModule hscaffold.module.adoption.step.registry.registry\n  class AdoptStepRegistry\n    STEPS: ClassVar[Tuple[Type[AdoptStep], ...]] = (ScanStep,)  (a later ticket adds its step here)\n    def __init__(self, steps: Optional[Sequence[Type[AdoptStep]]] = None, logger: Optional[Logger] = None) -> None  (STEPS when None)\n    def register(self, step_class: Type[AdoptStep]) -> None: raises SEAdoptionDuplicateStepError when its STAGE has a step already\n    def steps(self) -> List[Type[AdoptStep]]: in the order of the members of AdoptStage\n\nUsed, built by other tasks\n  hscaffold.module.adoption.step.step.AdoptStep(state: AdoptState, console: TerminalConsole, registry: Registry, logger=None): STAGE: ClassVar[AdoptStage], exit_code: ExitCode, abstract async perform() -> None, execute() of AsyncRunnable\n  hscaffold.module.adoption.scan.scan.ProjectScan(root: Path, registry: Optional[Registry] = None): async scan() -> ScanResult\n  hscaffold.module.adoption.scan.view.view.ScanView(console).display(result)\n  hscaffold.module.adoption.exception: SEAdoptionDuplicateStepError, SEAdoptionNothingFoundError, each with .cause and .action\n  hscaffold.model.module.adoption.state.state.AdoptState(root: Path, scan=None, rules=[]); hscaffold.model.module.adoption.step.enums.AdoptStage: SCAN, INSTRUCTION, LINTER, PIPELINE, INFERENCE, MERGE, REVIEW, INSTALL\nExisting: hscaffold.extension.registry.registry.Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]); hscaffold.core.terminal.output.console.console.TerminalConsole",
    "done_when": "`uv run pytest tests/module/adoption/scan/step tests/module/adoption/step/registry -n 2` fails only because the modules of the interface do not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.adoption.scan.step.step\n  class ScanStep(AdoptStep): STAGE = AdoptStage.SCAN\n    async def perform(self) -> None: runs ProjectScan(state.root, registry).scan(). When the result is_empty(), logs at ERROR and raises SEAdoptionNothingFoundError(\"Nothing found in <root, forward slashes>.\", 'Run \"hscaffold init\" to set up a new project.'). Else sets state.scan and displays it with ScanView(console).\n\nModule hscaffold.module.adoption.step.registry.registry\n  class AdoptStepRegistry\n    STEPS: ClassVar[Tuple[Type[AdoptStep], ...]] = (ScanStep,)  (a later ticket adds its step here)\n    def __init__(self, steps: Optional[Sequence[Type[AdoptStep]]] = None, logger: Optional[Logger] = None) -> None  (STEPS when None)\n    def register(self, step_class: Type[AdoptStep]) -> None: raises SEAdoptionDuplicateStepError when its STAGE has a step already\n    def steps(self) -> List[Type[AdoptStep]]: in the order of the members of AdoptStage\n\nUsed, built by other tasks\n  hscaffold.module.adoption.step.step.AdoptStep(state: AdoptState, console: TerminalConsole, registry: Registry, logger=None): STAGE: ClassVar[AdoptStage], exit_code: ExitCode, abstract async perform() -> None, execute() of AsyncRunnable\n  hscaffold.module.adoption.scan.scan.ProjectScan(root: Path, registry: Optional[Registry] = None): async scan() -> ScanResult\n  hscaffold.module.adoption.scan.view.view.ScanView(console).display(result)\n  hscaffold.module.adoption.exception: SEAdoptionDuplicateStepError, SEAdoptionNothingFoundError, each with .cause and .action\n  hscaffold.model.module.adoption.state.state.AdoptState(root: Path, scan=None, rules=[]); hscaffold.model.module.adoption.step.enums.AdoptStage: SCAN, INSTRUCTION, LINTER, PIPELINE, INFERENCE, MERGE, REVIEW, INSTALL\nExisting: hscaffold.extension.registry.registry.Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]); hscaffold.core.terminal.output.console.console.TerminalConsole",
    "wave": 1
  },
  {
    "id": "K16",
    "title": "Tests of the adopt flow",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/flow/test_flow.py",
      "tests/module/adoption/flow/following_step.py",
      "tests/module/adoption/flow/stopping_step.py"
    ],
    "brief": "Write the tests of the flow of `hscaffold adopt`, before its code.\n\nSpecifications: [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md), [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md), [BR-F2-01](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md).\n\n`following_step.py` and `stopping_step.py` each hold one stand-in step: one that notes that it ran, and one that sets `exit_code` to `FAILURE`.\n\n`test_flow.py`, `TestAdoptFlow`. Cover:\n- `--scan-only` ends with 0 after the scan, asks nothing, and runs no later step;\n- with no later step, the flow says so, asks nothing and ends with 0;\n- criterion 10: a step registered later runs after the scan;\n- an interactive terminal is asked once. `n` ends with 0 and runs nothing more; an empty line goes on. Feed the answers as tests/core/terminal/prompt/ does;\n- a terminal that is not interactive goes on without a question;\n- a step whose exit code is not 0 stops the flow with that code;\n- a project that already holds `harness.yaml`, or `.hscaffold/manifest.json`, is not scanned: the output names `hscaffold upgrade` and `hscaffold doctor`, and the code is 0;\n- an empty folder raises `SEAdoptionNothingFoundError`;\n- nothing is written in any case.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.flow.flow\n  class AdoptFlow\n    QUESTION: ClassVar[str] = \"continue to the extraction?\"\n    ANSWER_FROM: ClassVar[str] = \"--scan-only\"\n    CANCELLED_LINE: ClassVar[str] = \"Adoption cancelled. Nothing was written.\"\n    MANAGED_LINE: ClassVar[str] = 'This project is already managed. Run \"hscaffold upgrade\" to update it, or \"hscaffold doctor\" to check it.'\n    NO_STEP_LINE: ClassVar[str] = \"The extraction of the rules is not built yet. Nothing was written.\"\n    def __init__(self, folder: Optional[Path] = None, scan_only: bool = False, registry: Optional[Registry] = None, steps: Optional[AdoptStepRegistry] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n      folder: the current folder when None, resolved. registry: Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]) when None.\n    async def adopt(self) -> ExitCode\n      1. harness.yaml or .hscaffold/manifest.json in the folder: prints MANAGED_LINE, SUCCESS.\n      2. Runs the steps in the order of steps.steps(), each built by AdoptStepFactory(...).create() and run by execute(), all on one AdoptState. A step whose exit_code is not SUCCESS ends the flow with it.\n      3. After the scan: SUCCESS when scan_only. NO_STEP_LINE and SUCCESS when no step follows. Else, only when console.probe.is_interactive(), ConfirmPrompt(console, QUESTION, ANSWER_FROM).ask(): ConfirmAnswer.NO gives SUCCESS.\n      4. KeyboardInterrupt: prints CANCELLED_LINE, ExitCode.CANCELLED. Errors of a step pass unchanged.\n\nUsed, existing\n  TerminalConsole in hscaffold.core.terminal.output.console.console; ConfirmPrompt in hscaffold.core.terminal.prompt.confirm; ConfirmAnswer in hscaffold.core.terminal.prompt.enums; ExitCode in hscaffold.core.exception.enums; Registry in hscaffold.extension.registry.registry\nUsed, built by other tasks\n  hscaffold.module.adoption.step.step.AdoptStep(state, console, registry, logger=None): STAGE: ClassVar[AdoptStage], exit_code: ExitCode, abstract async perform() -> None\n  hscaffold.module.adoption.step.factory.factory.AdoptStepFactory(step_class, state, console, registry).create() -> AdoptStep\n  hscaffold.module.adoption.step.registry.registry.AdoptStepRegistry(steps: Optional[Sequence[Type[AdoptStep]]] = None): register(step_class), steps() -> List[Type[AdoptStep]]; the default holds the scan step\n  hscaffold.module.adoption.exception.SEAdoptionNothingFoundError\n  hscaffold.model.module.adoption.state.state.AdoptState(root, scan=None, rules=[]); hscaffold.model.module.adoption.step.enums.AdoptStage: SCAN, INSTRUCTION, LINTER, PIPELINE, INFERENCE, MERGE, REVIEW, INSTALL",
    "done_when": "`uv run pytest tests/module/adoption/flow -n 2` fails only because the module of the interface does not exist yet, and `uv run ruff check tests/module/adoption` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.adoption.flow.flow\n  class AdoptFlow\n    QUESTION: ClassVar[str] = \"continue to the extraction?\"\n    ANSWER_FROM: ClassVar[str] = \"--scan-only\"\n    CANCELLED_LINE: ClassVar[str] = \"Adoption cancelled. Nothing was written.\"\n    MANAGED_LINE: ClassVar[str] = 'This project is already managed. Run \"hscaffold upgrade\" to update it, or \"hscaffold doctor\" to check it.'\n    NO_STEP_LINE: ClassVar[str] = \"The extraction of the rules is not built yet. Nothing was written.\"\n    def __init__(self, folder: Optional[Path] = None, scan_only: bool = False, registry: Optional[Registry] = None, steps: Optional[AdoptStepRegistry] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n      folder: the current folder when None, resolved. registry: Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]) when None.\n    async def adopt(self) -> ExitCode\n      1. harness.yaml or .hscaffold/manifest.json in the folder: prints MANAGED_LINE, SUCCESS.\n      2. Runs the steps in the order of steps.steps(), each built by AdoptStepFactory(...).create() and run by execute(), all on one AdoptState. A step whose exit_code is not SUCCESS ends the flow with it.\n      3. After the scan: SUCCESS when scan_only. NO_STEP_LINE and SUCCESS when no step follows. Else, only when console.probe.is_interactive(), ConfirmPrompt(console, QUESTION, ANSWER_FROM).ask(): ConfirmAnswer.NO gives SUCCESS.\n      4. KeyboardInterrupt: prints CANCELLED_LINE, ExitCode.CANCELLED. Errors of a step pass unchanged.\n\nUsed, existing\n  TerminalConsole in hscaffold.core.terminal.output.console.console; ConfirmPrompt in hscaffold.core.terminal.prompt.confirm; ConfirmAnswer in hscaffold.core.terminal.prompt.enums; ExitCode in hscaffold.core.exception.enums; Registry in hscaffold.extension.registry.registry\nUsed, built by other tasks\n  hscaffold.module.adoption.step.step.AdoptStep(state, console, registry, logger=None): STAGE: ClassVar[AdoptStage], exit_code: ExitCode, abstract async perform() -> None\n  hscaffold.module.adoption.step.factory.factory.AdoptStepFactory(step_class, state, console, registry).create() -> AdoptStep\n  hscaffold.module.adoption.step.registry.registry.AdoptStepRegistry(steps: Optional[Sequence[Type[AdoptStep]]] = None): register(step_class), steps() -> List[Type[AdoptStep]]; the default holds the scan step\n  hscaffold.module.adoption.exception.SEAdoptionNothingFoundError\n  hscaffold.model.module.adoption.state.state.AdoptState(root, scan=None, rules=[]); hscaffold.model.module.adoption.step.enums.AdoptStage: SCAN, INSTRUCTION, LINTER, PIPELINE, INFERENCE, MERGE, REVIEW, INSTALL",
    "wave": 1
  },
  {
    "id": "K17",
    "title": "Acceptance tests of hscaffold adopt",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/adoption/test_adopt.py",
      "tests/command/adoption/test_failure.py",
      "tests/command/adoption/sample_project.py",
      "tests/command/test_hscaffold.py"
    ],
    "brief": "Write the acceptance tests of the command, run as a person runs it, before its code.\n\nSpecifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md), [BR-F2-01](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [BR-F2-02](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [Platforms](docs/specs/05-non-functional/platforms.md).\n\n- `sample_project.py`: one class `SampleProject` that builds, in a folder given, a Python sample (uv) and a TypeScript sample (pnpm), each a real Git repository with a remote, a CI file and AI tool files. tests/core/git/sample_repository.py shows how.\n- `test_adopt.py`, `TestAdoptCommand`, criteria 1, 2, 5 and 8: each sample's languages, managers, Git host, CI files and AI tool files are printed. The hash of the whole folder (names, bytes, `.git` included) is the same before and after. A repository with no remote prints `plain Git`. A pack installed with `ThrowAwayPackage` (tests/extension/registry/throw_away_package.py) is listed.\n- `test_failure.py`, `TestAdoptFailure`, criteria 3, 4, 6 and 7: an empty folder exits with a code that is not 0, writes nothing and names `hscaffold init`. An unreadable file is listed with its reason (skip when `os.access` still says readable). A fake token in a scanned file and in the remote address is in neither stdout, stderr nor the log file at level `DEBUG`, while the file's path is printed. A throw-away pack that raises is named, its part is marked `not scanned`, and the exit code is 0.\n- `tests/command/test_hscaffold.py`: add one test that `adopt` is registered with its help. Keep the others.\n\nRun the installed console script as a child process, as tests/command/test_second_run.py does, so that the tests run the same on the three systems. Build fake tokens by joining two strings.\n\nInterface (the tests and the code meet on it): Command line: hscaffold adopt [--scan-only], run in the project's folder\n  Exit codes: 0 after the scan or for a project already managed, 1 when nothing is found, 2 for a usage error, 130 when cancelled.\n  stdout holds \"Scanned <root> in <n> s. Nothing was written.\", then the rows Languages, Git host, CI, Hooks, Code owners, AI tool files and Specifications, for example \"Python (uv)\", \"TypeScript (pnpm)\", \"GitHub (origin: github.com/acme/acme-api)\", \"plain Git\", \"not scanned\" and \"none\". Gaps are under \"Not read\".\n  stderr holds, for an empty folder, \"Nothing found in <path>.\" and 'Run \"hscaffold init\" to set up a new project.'\n\nModule hscaffold.command.adoption.adopt\n  class AdoptCommand(LifecycleCommand)\n    NAME: ClassVar[str] = \"adopt\"; HELP: ClassVar[str]; SCAN_ONLY_HELP: ClassVar[str]\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]: gives self.adopt\n    def adopt(self, ctx: typer.Context, scan_only: bool = False) -> None  (option --scan-only): leaves with the code of asyncio.run(AdoptFlow(scan_only=scan_only).adopt())\n\nModule hscaffold.command.hscaffold, HscaffoldCommand.application() registers AdoptCommand()\n\nUsed, built by another task: hscaffold.module.adoption.flow.flow.AdoptFlow(folder: Optional[Path] = None, scan_only: bool = False, registry=None, steps=None, console=None, logger=None), async adopt() -> ExitCode\nExisting: hscaffold.command.lifecycle.lifecycle.LifecycleCommand (NAME, HELP, abstract callback(), register(app), _leave(ctx, code))",
    "done_when": "`uv run pytest tests/command/adoption tests/command/test_hscaffold.py -n 2` loads and fails only because the command `adopt` does not exist yet, and `uv run ruff check tests/command` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Command line: hscaffold adopt [--scan-only], run in the project's folder\n  Exit codes: 0 after the scan or for a project already managed, 1 when nothing is found, 2 for a usage error, 130 when cancelled.\n  stdout holds \"Scanned <root> in <n> s. Nothing was written.\", then the rows Languages, Git host, CI, Hooks, Code owners, AI tool files and Specifications, for example \"Python (uv)\", \"TypeScript (pnpm)\", \"GitHub (origin: github.com/acme/acme-api)\", \"plain Git\", \"not scanned\" and \"none\". Gaps are under \"Not read\".\n  stderr holds, for an empty folder, \"Nothing found in <path>.\" and 'Run \"hscaffold init\" to set up a new project.'\n\nModule hscaffold.command.adoption.adopt\n  class AdoptCommand(LifecycleCommand)\n    NAME: ClassVar[str] = \"adopt\"; HELP: ClassVar[str]; SCAN_ONLY_HELP: ClassVar[str]\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]: gives self.adopt\n    def adopt(self, ctx: typer.Context, scan_only: bool = False) -> None  (option --scan-only): leaves with the code of asyncio.run(AdoptFlow(scan_only=scan_only).adopt())\n\nModule hscaffold.command.hscaffold, HscaffoldCommand.application() registers AdoptCommand()\n\nUsed, built by another task: hscaffold.module.adoption.flow.flow.AdoptFlow(folder: Optional[Path] = None, scan_only: bool = False, registry=None, steps=None, console=None, logger=None), async adopt() -> ExitCode\nExisting: hscaffold.command.lifecycle.lifecycle.LifecycleCommand (NAME, HELP, abstract callback(), register(app), _leave(ctx, code))",
    "wave": 1
  },
  {
    "id": "K18",
    "title": "Rule source model and secret check",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/adoption/__init__.py",
      "src/hscaffold/model/module/adoption/rule/__init__.py",
      "src/hscaffold/model/module/adoption/rule/secret/__init__.py",
      "src/hscaffold/model/module/adoption/rule/secret/secret.py",
      "src/hscaffold/model/module/adoption/rule/source/__init__.py",
      "src/hscaffold/model/module/adoption/rule/source/enums.py",
      "src/hscaffold/model/module/adoption/rule/source/source.py",
      "src/hscaffold/model/module/adoption/rule/source/exception/__init__.py",
      "src/hscaffold/model/module/adoption/rule/source/exception/rule_source_exceptions.py"
    ],
    "brief": "Write the model that says where an extracted rule comes from, and the check that keeps a secret out of it.\n\nSpecifications: [E-F2-02](docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), [BR-F2-02](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [repository layout](docs/specs/03-technical/repository-layout.md). Rules: AGENT.md, Pydantic models, Exceptions, Messages.\n\n- Follow the shape of src/hscaffold/model/module/lifecycle/change/change.py and its `exception/` package. Take the kebab-case aliases from `HarnessSection` in src/hscaffold/model/core/config/.\n- Every field has its description and its `mode=\"before\"` validator with its own exception.\n- `RelativePath` in src/hscaffold/model/extension/pack/relative/path/path.py checks a relative path.\n- The check of `path` against `kind` and the order of the lines go in a `model_validator(mode=\"after\")`.\n- The model layer imports only `hscaffold.model` and `hscaffold.core.exception`, and never logs.\n- This task owns the empty `__init__.py` of `adoption/` and of `rule/`.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.adoption.rule.source.enums\n  @unique class RuleSourceKind(StrEnum): AI_INSTRUCTION=\"ai-instruction\", BRANCH_PROTECTION=\"branch-protection\", CI=\"ci\", CODEOWNERS=\"codeowners\", HOOK=\"hook\", INFERRED=\"inferred\", LINTER_CONFIG=\"linter-config\"\n\nModule hscaffold.model.module.adoption.rule.secret.secret\n  class SecretText (plain class, no logging)\n    TOKEN_PREFIXES: ClassVar[Tuple[str, ...]] = (\"ghp_\", \"gho_\", \"ghu_\", \"ghs_\", \"ghr_\", \"github_pat_\", \"glpat-\", \"xoxb-\", \"xoxp-\", \"ATATT\")\n    WORD_LENGTH_MIN: ClassVar[int] = 32\n    def holds_secret(self, text: str) -> bool\n      True when a word starts with a token prefix followed by at least one character, or when a run of letters and digits of WORD_LENGTH_MIN characters or more mixes both.\n\nModule hscaffold.model.module.adoption.rule.source.source\n  class RuleSource(BaseModel): extra=\"forbid\", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too\n    EXCERPT_LENGTH_MAX: ClassVar[int] = 200; LINE_MIN: ClassVar[int] = 1\n    kind: RuleSourceKind (required)\n    path: str (required: relative POSIX path, or the host resource when kind is BRANCH_PROTECTION)\n    line_start: Optional[int] = None  (alias line-start)\n    line_end: Optional[int] = None  (alias line-end, needs line_start and is >= it)\n    setting: Optional[str] = None\n    excerpt: Optional[str] = None\n    read_by: str (required, alias read-by)\n    tool: Optional[str] = None\n  Texts are stripped, and an empty one is refused. A refusal of a text that holds a secret never quotes it.\n\nPackage hscaffold.model.module.adoption.rule.source.exception (file rule_source_exceptions.py)\n  SEInvalidRuleSourceException(SEInvalidModelException), then its subclasses SERuleSourceInvalidExcerpt, SERuleSourceInvalidKind, SERuleSourceInvalidLineEnd, SERuleSourceInvalidLineStart, SERuleSourceInvalidPath, SERuleSourceInvalidReadBy, SERuleSourceInvalidSetting, SERuleSourceInvalidTool\n  Each takes (cause: str, action: str), and the cause reads \"Invalid <kebab-case field>...\". A missing required key gives pydantic's ValidationError.",
    "done_when": "`uv run pytest tests/model/module/adoption/rule/source tests/model/module/adoption/rule/secret tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Module hscaffold.model.module.adoption.rule.source.enums\n  @unique class RuleSourceKind(StrEnum): AI_INSTRUCTION=\"ai-instruction\", BRANCH_PROTECTION=\"branch-protection\", CI=\"ci\", CODEOWNERS=\"codeowners\", HOOK=\"hook\", INFERRED=\"inferred\", LINTER_CONFIG=\"linter-config\"\n\nModule hscaffold.model.module.adoption.rule.secret.secret\n  class SecretText (plain class, no logging)\n    TOKEN_PREFIXES: ClassVar[Tuple[str, ...]] = (\"ghp_\", \"gho_\", \"ghu_\", \"ghs_\", \"ghr_\", \"github_pat_\", \"glpat-\", \"xoxb-\", \"xoxp-\", \"ATATT\")\n    WORD_LENGTH_MIN: ClassVar[int] = 32\n    def holds_secret(self, text: str) -> bool\n      True when a word starts with a token prefix followed by at least one character, or when a run of letters and digits of WORD_LENGTH_MIN characters or more mixes both.\n\nModule hscaffold.model.module.adoption.rule.source.source\n  class RuleSource(BaseModel): extra=\"forbid\", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too\n    EXCERPT_LENGTH_MAX: ClassVar[int] = 200; LINE_MIN: ClassVar[int] = 1\n    kind: RuleSourceKind (required)\n    path: str (required: relative POSIX path, or the host resource when kind is BRANCH_PROTECTION)\n    line_start: Optional[int] = None  (alias line-start)\n    line_end: Optional[int] = None  (alias line-end, needs line_start and is >= it)\n    setting: Optional[str] = None\n    excerpt: Optional[str] = None\n    read_by: str (required, alias read-by)\n    tool: Optional[str] = None\n  Texts are stripped, and an empty one is refused. A refusal of a text that holds a secret never quotes it.\n\nPackage hscaffold.model.module.adoption.rule.source.exception (file rule_source_exceptions.py)\n  SEInvalidRuleSourceException(SEInvalidModelException), then its subclasses SERuleSourceInvalidExcerpt, SERuleSourceInvalidKind, SERuleSourceInvalidLineEnd, SERuleSourceInvalidLineStart, SERuleSourceInvalidPath, SERuleSourceInvalidReadBy, SERuleSourceInvalidSetting, SERuleSourceInvalidTool\n  Each takes (cause: str, action: str), and the cause reads \"Invalid <kebab-case field>...\". A missing required key gives pydantic's ValidationError.",
    "wave": 2
  },
  {
    "id": "K22",
    "title": "Git host adapters claim a remote and name their CI files",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/host.py",
      "src/hscaffold/extension/adapter/git/github/github.py",
      "src/hscaffold/extension/adapter/git/gitlab/gitlab.py",
      "src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py"
    ],
    "brief": "Give the Git host adapters two optional operations with a default, so that a scan can ask which adapter claims a remote and which CI files it knows.\n\nSpecifications: [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) (Versioning), [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).\n\n- The two methods are written once, in the base. The three adapters only declare their values.\n- Leave `OPERATIONS`, `CONTRACT` and the version as they are: tests/extension/adapter/git/test_host.py pins them.\n- Keep the existing constant `CI_FOLDER` of the GitHub adapter.\n- List each new constant under `Attributes:`.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.git.host, class GitHostAdapter (existing, constructor (config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger=None)), new members, neither abstract nor listed in OPERATIONS or CONTRACT:\n  DISPLAY_NAME: ClassVar[str] = \"\"\n  REMOTE_HOSTS: ClassVar[Tuple[str, ...]] = ()\n  CI_PATHS: ClassVar[Tuple[str, ...]] = ()  (glob patterns relative to the project root)\n  def claims_remote(self, host: str) -> bool: True when host, lower-cased and stripped, is one of REMOTE_HOSTS or a sub-domain of one. Only the host name is given, never the address.\n  def ci_files(self, root: Path) -> List[Path]: the existing files matching CI_PATHS, as root-joined paths, sorted, without duplicates. It reads no content and writes nothing.\n\nValues\n  hscaffold.extension.adapter.git.github.github.GitHubAdapter: DISPLAY_NAME=\"GitHub\", REMOTE_HOSTS=(\"github.com\",), CI_PATHS=(\".github/workflows/*.yml\", \".github/workflows/*.yaml\")\n  hscaffold.extension.adapter.git.gitlab.gitlab.GitLabAdapter: DISPLAY_NAME=\"GitLab\", REMOTE_HOSTS=(\"gitlab.com\",), CI_PATHS=(\".gitlab-ci.yml\",)\n  hscaffold.extension.adapter.git.bitbucket.bitbucket.BitbucketAdapter (keep the existing class name of the file): DISPLAY_NAME=\"Bitbucket\", REMOTE_HOSTS=(\"bitbucket.org\",), CI_PATHS=(\"bitbucket-pipelines.yml\",)\n  The plain adapter is unchanged and inherits the defaults.",
    "done_when": "`uv run pytest tests/extension/adapter/git tests/contract/git tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Module hscaffold.extension.adapter.git.host, class GitHostAdapter (existing, constructor (config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger=None)), new members, neither abstract nor listed in OPERATIONS or CONTRACT:\n  DISPLAY_NAME: ClassVar[str] = \"\"\n  REMOTE_HOSTS: ClassVar[Tuple[str, ...]] = ()\n  CI_PATHS: ClassVar[Tuple[str, ...]] = ()  (glob patterns relative to the project root)\n  def claims_remote(self, host: str) -> bool: True when host, lower-cased and stripped, is one of REMOTE_HOSTS or a sub-domain of one. Only the host name is given, never the address.\n  def ci_files(self, root: Path) -> List[Path]: the existing files matching CI_PATHS, as root-joined paths, sorted, without duplicates. It reads no content and writes nothing.\n\nValues\n  hscaffold.extension.adapter.git.github.github.GitHubAdapter: DISPLAY_NAME=\"GitHub\", REMOTE_HOSTS=(\"github.com\",), CI_PATHS=(\".github/workflows/*.yml\", \".github/workflows/*.yaml\")\n  hscaffold.extension.adapter.git.gitlab.gitlab.GitLabAdapter: DISPLAY_NAME=\"GitLab\", REMOTE_HOSTS=(\"gitlab.com\",), CI_PATHS=(\".gitlab-ci.yml\",)\n  hscaffold.extension.adapter.git.bitbucket.bitbucket.BitbucketAdapter (keep the existing class name of the file): DISPLAY_NAME=\"Bitbucket\", REMOTE_HOSTS=(\"bitbucket.org\",), CI_PATHS=(\"bitbucket-pipelines.yml\",)\n  The plain adapter is unchanged and inherits the defaults.",
    "wave": 2
  },
  {
    "id": "K23",
    "title": "Recognition of a Python project",
    "agent": "implementer",
    "depends_on": [
      "K06"
    ],
    "files": [
      "src/hscaffold/extension/pack/python/recognition/__init__.py",
      "src/hscaffold/extension/pack/python/recognition/recogniser.py",
      "src/hscaffold/extension/pack/python/python.py"
    ],
    "brief": "Write the class that recognises a Python project from its marker files.\n\nSpecifications: [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).\n\n- Read `recognise` of the TypeScript pack for the behaviour, and import nothing from it: a pack never imports another pack.\n- Read TOML with `tomllib`. The engine supports Python 3.11, which has it.\n\nTHE WIRING IS IN A FILE THIS TASK DOES NOT OWN. `PythonPack.recognise` is in the module `python.py` of src/hscaffold/extension/pack/python/, which the open ticket T5.28 holds, so no task of this plan lists it. Finish and test the recogniser first. Then report that file in `blocked_by` (docs/harness/rules/tkt-19.md), with the change it needs: import `PythonRecogniser`, and make `recognise(folder)` return `PythonRecogniser().recognise(folder)`, with its docstring. Do not edit the file unless the run gives it to you, and do not work around it.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.pack.python.recognition.recogniser\n  class PythonRecogniser\n    MARKERS: ClassVar[Tuple[str, ...]] = (\"pyproject.toml\", \"setup.py\", \"requirements.txt\", \"Pipfile\")\n    SKIPPED: ClassVar[FrozenSet[str]] = frozenset({\"node_modules\", \"venv\", \"__pycache__\"})  (hidden folders are skipped too)\n    LOCK_FILES: ClassVar[Dict[str, str]] = {\"uv.lock\": \"uv\", \"poetry.lock\": \"poetry\", \"pdm.lock\": \"pdm\", \"Pipfile.lock\": \"pipenv\"}\n    TOOL_TABLES: ClassVar[Tuple[str, ...]] = (\"uv\", \"poetry\", \"pdm\")\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def recognise(self, folder: Path) -> Optional[PackRecognition]\n      folders: [\".\"] when a marker is at the root, else the sorted names of the direct sub-folders that hold one. None when there is none.\n      package_manager: from the first folder that tells it, root first: a lock file, then a [tool.<name>] table of pyproject.toml, then \"pipenv\" for a Pipfile, then \"pip\" for requirements.txt, else None.\n      An unreadable or invalid pyproject.toml is a WARNING that names only the error's type, and the folder stays recognised.\n\nExisting: hscaffold.model.extension.pack.recognition.recognition.PackRecognition(folders: List[str], package_manager: Optional[str])\n\nModule hscaffold.extension.pack.python.python, class PythonPack (existing)\n  def recognise(self, folder: Path) -> Optional[PackRecognition]: gives PythonRecogniser().recognise(folder)",
    "done_when": "`uv run pytest tests/extension/pack/python/recognition tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass. Once the run has given the file of `PythonPack` to this task and the wiring is in, `uv run pytest tests/extension/pack/python tests/contract/language -n 2` passes too.",
    "interface": "Module hscaffold.extension.pack.python.recognition.recogniser\n  class PythonRecogniser\n    MARKERS: ClassVar[Tuple[str, ...]] = (\"pyproject.toml\", \"setup.py\", \"requirements.txt\", \"Pipfile\")\n    SKIPPED: ClassVar[FrozenSet[str]] = frozenset({\"node_modules\", \"venv\", \"__pycache__\"})  (hidden folders are skipped too)\n    LOCK_FILES: ClassVar[Dict[str, str]] = {\"uv.lock\": \"uv\", \"poetry.lock\": \"poetry\", \"pdm.lock\": \"pdm\", \"Pipfile.lock\": \"pipenv\"}\n    TOOL_TABLES: ClassVar[Tuple[str, ...]] = (\"uv\", \"poetry\", \"pdm\")\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def recognise(self, folder: Path) -> Optional[PackRecognition]\n      folders: [\".\"] when a marker is at the root, else the sorted names of the direct sub-folders that hold one. None when there is none.\n      package_manager: from the first folder that tells it, root first: a lock file, then a [tool.<name>] table of pyproject.toml, then \"pipenv\" for a Pipfile, then \"pip\" for requirements.txt, else None.\n      An unreadable or invalid pyproject.toml is a WARNING that names only the error's type, and the folder stays recognised.\n\nExisting: hscaffold.model.extension.pack.recognition.recognition.PackRecognition(folders: List[str], package_manager: Optional[str])\n\nModule hscaffold.extension.pack.python.python, class PythonPack (existing)\n  def recognise(self, folder: Path) -> Optional[PackRecognition]: gives PythonRecogniser().recognise(folder)",
    "wave": 2
  },
  {
    "id": "K19",
    "title": "Extracted rule model",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K18"
    ],
    "files": [
      "src/hscaffold/model/module/adoption/rule/enums.py",
      "src/hscaffold/model/module/adoption/rule/rule.py",
      "src/hscaffold/model/module/adoption/rule/exception/__init__.py",
      "src/hscaffold/model/module/adoption/rule/exception/extracted_rule_exceptions.py"
    ],
    "brief": "Write the model of a rule extracted from an existing project, which every extractor of P7 fills.\n\nSpecifications: [E-F2-01](docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), [BR-F2-02](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md). Rules: AGENT.md, Pydantic models, Exceptions, Messages.\n\n- Follow src/hscaffold/model/module/adoption/rule/source/source.py, its sibling.\n- Every field has its description and its `mode=\"before\"` validator with its own exception. The check of `enforced` against `enforcers`, and of `conflicts_with` against `id`, go in a `model_validator(mode=\"after\")`.\n- The message of a refused statement never quotes it when it holds a secret.\n- The model layer never logs.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.adoption.rule.enums\n  @unique class ExtractedRuleOrigin(StrEnum): BRANCH_PROTECTION=\"branch-protection\", CI=\"ci\", CODEOWNERS=\"codeowners\", HOOK=\"hook\", INFERRED=\"inferred\", INSTRUCTION=\"instruction\", LINTER=\"linter\"\n  @unique class ExtractedRuleStatus(StrEnum): CONFIRMED=\"confirmed\", EDITED=\"edited\", EXTRACTED=\"extracted\", PROPOSED=\"proposed\", REJECTED=\"rejected\"\n\nModule hscaffold.model.module.adoption.rule.rule\n  class ExtractedRule(BaseModel): extra=\"forbid\", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too\n    ID_PATTERN: ClassVar[str] = r\"AR-\\d{2,}\" (full match)\n    id: str (required)\n    statement: str (required, stripped, not empty, refused when SecretText().holds_secret(value))\n    original_statement: Optional[str] = None  (alias original-statement, same secret check)\n    origin: ExtractedRuleOrigin (required)\n    status: ExtractedRuleStatus = ExtractedRuleStatus.EXTRACTED\n    sources: List[RuleSource] (required, at least one)\n    enforcers: List[str] = []\n    enforced: bool = False  (True with no enforcer is refused)\n    language: Optional[str] = None\n    conflicts_with: List[str] = []  (alias conflicts-with, ids of ID_PATTERN, never its own id)\n    decided_by: Optional[str] = None  (alias decided-by)\n\nPackage hscaffold.model.module.adoption.rule.exception (file extracted_rule_exceptions.py)\n  SEInvalidExtractedRuleException(SEInvalidModelException), then its subclasses SEExtractedRuleInvalidConflictsWith, SEExtractedRuleInvalidDecidedBy, SEExtractedRuleInvalidEnforced, SEExtractedRuleInvalidEnforcers, SEExtractedRuleInvalidId, SEExtractedRuleInvalidLanguage, SEExtractedRuleInvalidOrigin, SEExtractedRuleInvalidOriginalStatement, SEExtractedRuleInvalidSources, SEExtractedRuleInvalidStatement, SEExtractedRuleInvalidStatus\n  Each takes (cause: str, action: str), and the cause reads \"Invalid <kebab-case field>...\". A missing required key gives pydantic's ValidationError.\n\nUsed, built by another task\n  hscaffold.model.module.adoption.rule.source.source.RuleSource(kind=RuleSourceKind.CI, path=\"ci.yml\", line_start=3, read_by=\"ci\"), with RuleSourceKind in hscaffold.model.module.adoption.rule.source.enums\n  hscaffold.model.module.adoption.rule.secret.secret.SecretText().holds_secret(text: str) -> bool",
    "done_when": "`uv run pytest tests/model/module/adoption/rule tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Module hscaffold.model.module.adoption.rule.enums\n  @unique class ExtractedRuleOrigin(StrEnum): BRANCH_PROTECTION=\"branch-protection\", CI=\"ci\", CODEOWNERS=\"codeowners\", HOOK=\"hook\", INFERRED=\"inferred\", INSTRUCTION=\"instruction\", LINTER=\"linter\"\n  @unique class ExtractedRuleStatus(StrEnum): CONFIRMED=\"confirmed\", EDITED=\"edited\", EXTRACTED=\"extracted\", PROPOSED=\"proposed\", REJECTED=\"rejected\"\n\nModule hscaffold.model.module.adoption.rule.rule\n  class ExtractedRule(BaseModel): extra=\"forbid\", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too\n    ID_PATTERN: ClassVar[str] = r\"AR-\\d{2,}\" (full match)\n    id: str (required)\n    statement: str (required, stripped, not empty, refused when SecretText().holds_secret(value))\n    original_statement: Optional[str] = None  (alias original-statement, same secret check)\n    origin: ExtractedRuleOrigin (required)\n    status: ExtractedRuleStatus = ExtractedRuleStatus.EXTRACTED\n    sources: List[RuleSource] (required, at least one)\n    enforcers: List[str] = []\n    enforced: bool = False  (True with no enforcer is refused)\n    language: Optional[str] = None\n    conflicts_with: List[str] = []  (alias conflicts-with, ids of ID_PATTERN, never its own id)\n    decided_by: Optional[str] = None  (alias decided-by)\n\nPackage hscaffold.model.module.adoption.rule.exception (file extracted_rule_exceptions.py)\n  SEInvalidExtractedRuleException(SEInvalidModelException), then its subclasses SEExtractedRuleInvalidConflictsWith, SEExtractedRuleInvalidDecidedBy, SEExtractedRuleInvalidEnforced, SEExtractedRuleInvalidEnforcers, SEExtractedRuleInvalidId, SEExtractedRuleInvalidLanguage, SEExtractedRuleInvalidOrigin, SEExtractedRuleInvalidOriginalStatement, SEExtractedRuleInvalidSources, SEExtractedRuleInvalidStatement, SEExtractedRuleInvalidStatus\n  Each takes (cause: str, action: str), and the cause reads \"Invalid <kebab-case field>...\". A missing required key gives pydantic's ValidationError.\n\nUsed, built by another task\n  hscaffold.model.module.adoption.rule.source.source.RuleSource(kind=RuleSourceKind.CI, path=\"ci.yml\", line_start=3, read_by=\"ci\"), with RuleSourceKind in hscaffold.model.module.adoption.rule.source.enums\n  hscaffold.model.module.adoption.rule.secret.secret.SecretText().holds_secret(text: str) -> bool",
    "wave": 3
  },
  {
    "id": "K20",
    "title": "Scan finding models",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K18"
    ],
    "files": [
      "src/hscaffold/model/module/adoption/scan/__init__.py",
      "src/hscaffold/model/module/adoption/scan/enums.py",
      "src/hscaffold/model/module/adoption/scan/file/__init__.py",
      "src/hscaffold/model/module/adoption/scan/file/file.py",
      "src/hscaffold/model/module/adoption/scan/file/exception/__init__.py",
      "src/hscaffold/model/module/adoption/scan/file/exception/file_finding_exceptions.py",
      "src/hscaffold/model/module/adoption/scan/gap/__init__.py",
      "src/hscaffold/model/module/adoption/scan/gap/gap.py",
      "src/hscaffold/model/module/adoption/scan/gap/exception/__init__.py",
      "src/hscaffold/model/module/adoption/scan/gap/exception/scan_gap_exceptions.py",
      "src/hscaffold/model/module/adoption/scan/language/__init__.py",
      "src/hscaffold/model/module/adoption/scan/language/language.py",
      "src/hscaffold/model/module/adoption/scan/language/exception/__init__.py",
      "src/hscaffold/model/module/adoption/scan/language/exception/language_finding_exceptions.py",
      "src/hscaffold/model/module/adoption/scan/host/__init__.py",
      "src/hscaffold/model/module/adoption/scan/host/host.py",
      "src/hscaffold/model/module/adoption/scan/host/exception/__init__.py",
      "src/hscaffold/model/module/adoption/scan/host/exception/host_finding_exceptions.py",
      "src/hscaffold/model/module/adoption/scan/tool/__init__.py",
      "src/hscaffold/model/module/adoption/scan/tool/tool.py",
      "src/hscaffold/model/module/adoption/scan/tool/exception/__init__.py",
      "src/hscaffold/model/module/adoption/scan/tool/exception/tool_finding_exceptions.py"
    ],
    "brief": "Write the five small models that hold what the scan finds and what it could not read.\n\nSpecifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md), [Platforms](docs/specs/05-non-functional/platforms.md). Rules: AGENT.md, Pydantic models, Exceptions, Messages.\n\n- Follow src/hscaffold/model/module/lifecycle/change/change.py, and the aliases of `HarnessSection` in src/hscaffold/model/core/config/.\n- `RelativePath` in src/hscaffold/model/extension/pack/relative/path/path.py checks a relative path. A trailing `/` marks a folder in `FileFinding.path`.\n- The refusal of a host address never quotes it, since it may hold a token.\n- The model layer never logs.\n\nInterface (the tests and the code meet on it): Every model: BaseModel, extra=\"forbid\", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too. Texts are stripped, and an empty one is refused. A None list becomes [].\n\nModule hscaffold.model.module.adoption.scan.enums\n  @unique class GapKind(StrEnum): NOT_READ=\"not-read\", NOT_SCANNED=\"not-scanned\"\n  @unique class ScanPart(StrEnum): AI_TOOL=\"ai-tool\", CI=\"ci\", CODE_OWNER=\"code-owner\", FILE=\"file\", GIT_HOST=\"git-host\", HOOK=\"hook\", LANGUAGE=\"language\"\n\nModule hscaffold.model.module.adoption.scan.file.file\n  class FileFinding: FILE_COUNT_MIN: ClassVar[int] = 1\n    path: str (required, relative POSIX; a folder ends with \"/\")\n    file_count: int = 1\n    found_by: Optional[str] = None  (registered name of the adapter that named it)\n\nModule hscaffold.model.module.adoption.scan.gap.gap\n  class ScanGap: kind: GapKind (required), part: ScanPart (required), subject: str (required: a path, or the registered name of a pack or adapter), reason: str (required)\n\nModule hscaffold.model.module.adoption.scan.language.language\n  class LanguageFinding: id: str (required), name: str (required), folders: List[str] (required, at least one, relative POSIX, \".\" allowed), package_manager: Optional[str] = None, config_files: List[str] = [] (relative POSIX)\n\nModule hscaffold.model.module.adoption.scan.host.host\n  class HostFinding: adapter_id: Optional[str] = None, adapter_name: Optional[str] = None, remote: Optional[str] = None, address: Optional[str] = None (\"<host>/<path>\": no scheme, no \"@\", no port)\n    HostFinding() means plain Git with no remote. With no adapter_id but an address, it is a remote no adapter claims.\n\nModule hscaffold.model.module.adoption.scan.tool.tool\n  class ToolFinding: id: str (required), name: str (required), files: List[FileFinding] (required, at least one)\n\nExceptions, each in the package `exception` of its model's folder, each taking (cause: str, action: str), the cause reading \"Invalid <kebab-case field>...\", the base subclassing SEInvalidModelException:\n  file/exception (file_finding_exceptions.py): SEInvalidFileFindingException, SEFileFindingInvalidFileCount, SEFileFindingInvalidFoundBy, SEFileFindingInvalidPath\n  gap/exception (scan_gap_exceptions.py): SEInvalidScanGapException, SEScanGapInvalidKind, SEScanGapInvalidPart, SEScanGapInvalidReason, SEScanGapInvalidSubject\n  language/exception (language_finding_exceptions.py): SEInvalidLanguageFindingException, SELanguageFindingInvalidConfigFiles, SELanguageFindingInvalidFolders, SELanguageFindingInvalidId, SELanguageFindingInvalidName, SELanguageFindingInvalidPackageManager\n  host/exception (host_finding_exceptions.py): SEInvalidHostFindingException, SEHostFindingInvalidAdapterId, SEHostFindingInvalidAdapterName, SEHostFindingInvalidAddress, SEHostFindingInvalidRemote\n  tool/exception (tool_finding_exceptions.py): SEInvalidToolFindingException, SEToolFindingInvalidFiles, SEToolFindingInvalidId, SEToolFindingInvalidName\nA missing required key gives pydantic's ValidationError.",
    "done_when": "`uv run pytest tests/model/module/adoption/scan/test_enums.py tests/model/module/adoption/scan/file tests/model/module/adoption/scan/gap tests/model/module/adoption/scan/language tests/model/module/adoption/scan/host tests/model/module/adoption/scan/tool tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Every model: BaseModel, extra=\"forbid\", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too. Texts are stripped, and an empty one is refused. A None list becomes [].\n\nModule hscaffold.model.module.adoption.scan.enums\n  @unique class GapKind(StrEnum): NOT_READ=\"not-read\", NOT_SCANNED=\"not-scanned\"\n  @unique class ScanPart(StrEnum): AI_TOOL=\"ai-tool\", CI=\"ci\", CODE_OWNER=\"code-owner\", FILE=\"file\", GIT_HOST=\"git-host\", HOOK=\"hook\", LANGUAGE=\"language\"\n\nModule hscaffold.model.module.adoption.scan.file.file\n  class FileFinding: FILE_COUNT_MIN: ClassVar[int] = 1\n    path: str (required, relative POSIX; a folder ends with \"/\")\n    file_count: int = 1\n    found_by: Optional[str] = None  (registered name of the adapter that named it)\n\nModule hscaffold.model.module.adoption.scan.gap.gap\n  class ScanGap: kind: GapKind (required), part: ScanPart (required), subject: str (required: a path, or the registered name of a pack or adapter), reason: str (required)\n\nModule hscaffold.model.module.adoption.scan.language.language\n  class LanguageFinding: id: str (required), name: str (required), folders: List[str] (required, at least one, relative POSIX, \".\" allowed), package_manager: Optional[str] = None, config_files: List[str] = [] (relative POSIX)\n\nModule hscaffold.model.module.adoption.scan.host.host\n  class HostFinding: adapter_id: Optional[str] = None, adapter_name: Optional[str] = None, remote: Optional[str] = None, address: Optional[str] = None (\"<host>/<path>\": no scheme, no \"@\", no port)\n    HostFinding() means plain Git with no remote. With no adapter_id but an address, it is a remote no adapter claims.\n\nModule hscaffold.model.module.adoption.scan.tool.tool\n  class ToolFinding: id: str (required), name: str (required), files: List[FileFinding] (required, at least one)\n\nExceptions, each in the package `exception` of its model's folder, each taking (cause: str, action: str), the cause reading \"Invalid <kebab-case field>...\", the base subclassing SEInvalidModelException:\n  file/exception (file_finding_exceptions.py): SEInvalidFileFindingException, SEFileFindingInvalidFileCount, SEFileFindingInvalidFoundBy, SEFileFindingInvalidPath\n  gap/exception (scan_gap_exceptions.py): SEInvalidScanGapException, SEScanGapInvalidKind, SEScanGapInvalidPart, SEScanGapInvalidReason, SEScanGapInvalidSubject\n  language/exception (language_finding_exceptions.py): SEInvalidLanguageFindingException, SELanguageFindingInvalidConfigFiles, SELanguageFindingInvalidFolders, SELanguageFindingInvalidId, SELanguageFindingInvalidName, SELanguageFindingInvalidPackageManager\n  host/exception (host_finding_exceptions.py): SEInvalidHostFindingException, SEHostFindingInvalidAdapterId, SEHostFindingInvalidAdapterName, SEHostFindingInvalidAddress, SEHostFindingInvalidRemote\n  tool/exception (tool_finding_exceptions.py): SEInvalidToolFindingException, SEToolFindingInvalidFiles, SEToolFindingInvalidId, SEToolFindingInvalidName\nA missing required key gives pydantic's ValidationError.",
    "wave": 3
  },
  {
    "id": "K38",
    "title": "README of the GitHub adapter",
    "agent": "doc-writer",
    "depends_on": [
      "K22"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/github/README.md",
      "src/hscaffold/extension/adapter/git/github/.graphify/"
    ],
    "brief": "Add to the README of src/hscaffold/extension/adapter/git/github/ that the adapter claims the remotes of its host and names its CI files, which `hscaffold adopt` asks through the registry. Use the `readme` skill and [TKT-29](docs/harness/rules/tkt-29.md), and change nothing else in the text. Read `claims_remote` and `ci_files` in src/hscaffold/extension/adapter/git/host.py first.\n\nLink [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) and [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).\n\nDraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git/github`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/github` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K39",
    "title": "README of the GitLab adapter",
    "agent": "doc-writer",
    "depends_on": [
      "K22"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/gitlab/README.md",
      "src/hscaffold/extension/adapter/git/gitlab/.graphify/"
    ],
    "brief": "Add to the README of src/hscaffold/extension/adapter/git/gitlab/ that the adapter claims the remotes of its host and names its CI file, which `hscaffold adopt` asks through the registry. Say that a self-managed site on another domain is not claimed. Use the `readme` skill and [TKT-29](docs/harness/rules/tkt-29.md), and change nothing else in the text. Read `claims_remote` and `ci_files` in src/hscaffold/extension/adapter/git/host.py first.\n\nLink [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) and [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).\n\nDraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git/gitlab`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/gitlab` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K40",
    "title": "README of the Bitbucket adapter",
    "agent": "doc-writer",
    "depends_on": [
      "K22"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/bitbucket/README.md",
      "src/hscaffold/extension/adapter/git/bitbucket/.graphify/"
    ],
    "brief": "Add to the README of src/hscaffold/extension/adapter/git/bitbucket/ that the adapter claims the remotes of its host and names its CI file, which `hscaffold adopt` asks through the registry. Use the `readme` skill and [TKT-29](docs/harness/rules/tkt-29.md), and change nothing else in the text. Read `claims_remote` and `ci_files` in src/hscaffold/extension/adapter/git/host.py first.\n\nLink [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) and [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).\n\nDraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git/bitbucket`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git/bitbucket` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K41",
    "title": "README of the Python pack",
    "agent": "doc-writer",
    "depends_on": [
      "K23"
    ],
    "files": [
      "src/hscaffold/extension/pack/python/README.md",
      "src/hscaffold/extension/pack/python/.graphify/"
    ],
    "brief": "Add to the README of src/hscaffold/extension/pack/python/ how the pack recognises a Python project: its marker files, the folders it looks in and how it tells the package manager. Correct any sentence that says the pack recognises nothing. Use the `readme` skill and [TKT-29](docs/harness/rules/tkt-29.md), and change nothing else in the text.\n\nLink [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) and [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).\n\nDraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/pack/python`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/python` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K21",
    "title": "Scan result, adopt state and stages",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K19",
      "K20"
    ],
    "files": [
      "src/hscaffold/model/module/adoption/scan/result/__init__.py",
      "src/hscaffold/model/module/adoption/scan/result/result.py",
      "src/hscaffold/model/module/adoption/scan/result/exception/__init__.py",
      "src/hscaffold/model/module/adoption/scan/result/exception/scan_result_exceptions.py",
      "src/hscaffold/model/module/adoption/state/__init__.py",
      "src/hscaffold/model/module/adoption/state/state.py",
      "src/hscaffold/model/module/adoption/state/exception/__init__.py",
      "src/hscaffold/model/module/adoption/state/exception/adopt_state_exceptions.py",
      "src/hscaffold/model/module/adoption/step/__init__.py",
      "src/hscaffold/model/module/adoption/step/enums.py"
    ],
    "brief": "Write the model of a whole scan, the state that the steps of `adopt` share, and the enum that orders the steps.\n\nSpecifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md). Rules: AGENT.md, Pydantic models, Exceptions, Messages.\n\n- Follow the sibling models of src/hscaffold/model/module/adoption/scan/.\n- The members of `AdoptStage` stay in the order of the flow: that order is the order of the steps. Say so in the `Notes:` of its docstring.\n- The model layer never logs.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.adoption.scan.result.result\n  class ScanResult(BaseModel): extra=\"forbid\", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too. A None list becomes [].\n    DURATION_S_MIN: ClassVar[float] = 0.0\n    root: Path (required, absolute)\n    duration_s: float = 0.0\n    languages: List[LanguageFinding] = []\n    host: Optional[HostFinding] = None  (None: the host could not be determined)\n    ci_files: List[FileFinding] = []\n    hooks: List[FileFinding] = []\n    code_owners: List[FileFinding] = []\n    ai_tools: List[ToolFinding] = []\n    specifications: List[str] = []  (folders, relative POSIX)\n    front_ends: List[str] = []  (folders, relative POSIX, \".\" allowed)\n    gaps: List[ScanGap] = []\n    def is_empty(self) -> bool: True when every list is empty and the host is None or has no remote\n  Package ...scan.result.exception (scan_result_exceptions.py): SEInvalidScanResultException(SEInvalidModelException), SEScanResultInvalidAiTools, SEScanResultInvalidCiFiles, SEScanResultInvalidCodeOwners, SEScanResultInvalidDurationS, SEScanResultInvalidFrontEnds, SEScanResultInvalidGaps, SEScanResultInvalidHooks, SEScanResultInvalidHost, SEScanResultInvalidLanguages, SEScanResultInvalidRoot, SEScanResultInvalidSpecifications\n\nModule hscaffold.model.module.adoption.state.state\n  class AdoptState(BaseModel): extra=\"forbid\", validate_default, validate_assignment, not frozen, kebab-case aliases\n    root: Path (required, absolute)\n    scan: Optional[ScanResult] = None\n    rules: List[ExtractedRule] = []\n  Package ...state.exception (adopt_state_exceptions.py): SEInvalidAdoptStateException(SEInvalidModelException), SEAdoptStateInvalidRoot, SEAdoptStateInvalidRules, SEAdoptStateInvalidScan\n\nModule hscaffold.model.module.adoption.step.enums\n  @unique class AdoptStage(StrEnum), members in the order of FL-F2-01: SCAN=\"scan\", INSTRUCTION=\"instruction\", LINTER=\"linter\", PIPELINE=\"pipeline\", INFERENCE=\"inference\", MERGE=\"merge\", REVIEW=\"review\", INSTALL=\"install\"\n\nEvery exception takes (cause: str, action: str). Used, built by other tasks, all under hscaffold.model.module.adoption:\n  scan.enums: GapKind (NOT_READ, NOT_SCANNED), ScanPart (AI_TOOL, CI, CODE_OWNER, FILE, GIT_HOST, HOOK, LANGUAGE)\n  scan.file.file.FileFinding(path, file_count=1, found_by=None); scan.gap.gap.ScanGap(kind, part, subject, reason); scan.language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[]); scan.host.host.HostFinding(adapter_id=None, adapter_name=None, remote=None, address=None); scan.tool.tool.ToolFinding(id, name, files)\n  rule.rule.ExtractedRule(id=\"AR-01\", statement, origin=ExtractedRuleOrigin.CI, sources=[RuleSource(kind=RuleSourceKind.CI, path=\"ci.yml\", read_by=\"ci\")]), enums in rule.enums and rule.source.enums, RuleSource in rule.source.source",
    "done_when": "`uv run pytest tests/model/module/adoption tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Module hscaffold.model.module.adoption.scan.result.result\n  class ScanResult(BaseModel): extra=\"forbid\", frozen, validate_default, kebab-case aliases, serialised by alias, populated by Python name too. A None list becomes [].\n    DURATION_S_MIN: ClassVar[float] = 0.0\n    root: Path (required, absolute)\n    duration_s: float = 0.0\n    languages: List[LanguageFinding] = []\n    host: Optional[HostFinding] = None  (None: the host could not be determined)\n    ci_files: List[FileFinding] = []\n    hooks: List[FileFinding] = []\n    code_owners: List[FileFinding] = []\n    ai_tools: List[ToolFinding] = []\n    specifications: List[str] = []  (folders, relative POSIX)\n    front_ends: List[str] = []  (folders, relative POSIX, \".\" allowed)\n    gaps: List[ScanGap] = []\n    def is_empty(self) -> bool: True when every list is empty and the host is None or has no remote\n  Package ...scan.result.exception (scan_result_exceptions.py): SEInvalidScanResultException(SEInvalidModelException), SEScanResultInvalidAiTools, SEScanResultInvalidCiFiles, SEScanResultInvalidCodeOwners, SEScanResultInvalidDurationS, SEScanResultInvalidFrontEnds, SEScanResultInvalidGaps, SEScanResultInvalidHooks, SEScanResultInvalidHost, SEScanResultInvalidLanguages, SEScanResultInvalidRoot, SEScanResultInvalidSpecifications\n\nModule hscaffold.model.module.adoption.state.state\n  class AdoptState(BaseModel): extra=\"forbid\", validate_default, validate_assignment, not frozen, kebab-case aliases\n    root: Path (required, absolute)\n    scan: Optional[ScanResult] = None\n    rules: List[ExtractedRule] = []\n  Package ...state.exception (adopt_state_exceptions.py): SEInvalidAdoptStateException(SEInvalidModelException), SEAdoptStateInvalidRoot, SEAdoptStateInvalidRules, SEAdoptStateInvalidScan\n\nModule hscaffold.model.module.adoption.step.enums\n  @unique class AdoptStage(StrEnum), members in the order of FL-F2-01: SCAN=\"scan\", INSTRUCTION=\"instruction\", LINTER=\"linter\", PIPELINE=\"pipeline\", INFERENCE=\"inference\", MERGE=\"merge\", REVIEW=\"review\", INSTALL=\"install\"\n\nEvery exception takes (cause: str, action: str). Used, built by other tasks, all under hscaffold.model.module.adoption:\n  scan.enums: GapKind (NOT_READ, NOT_SCANNED), ScanPart (AI_TOOL, CI, CODE_OWNER, FILE, GIT_HOST, HOOK, LANGUAGE)\n  scan.file.file.FileFinding(path, file_count=1, found_by=None); scan.gap.gap.ScanGap(kind, part, subject, reason); scan.language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[]); scan.host.host.HostFinding(adapter_id=None, adapter_name=None, remote=None, address=None); scan.tool.tool.ToolFinding(id, name, files)\n  rule.rule.ExtractedRule(id=\"AR-01\", statement, origin=ExtractedRuleOrigin.CI, sources=[RuleSource(kind=RuleSourceKind.CI, path=\"ci.yml\", read_by=\"ci\")]), enums in rule.enums and rule.source.enums, RuleSource in rule.source.source",
    "wave": 4
  },
  {
    "id": "K24",
    "title": "Adoption errors and the caller of packs and adapters",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K18",
      "K20"
    ],
    "files": [
      "src/hscaffold/module/adoption/exception/__init__.py",
      "src/hscaffold/module/adoption/exception/adoption_errors.py",
      "src/hscaffold/module/adoption/scan/__init__.py",
      "src/hscaffold/module/adoption/scan/plugin/__init__.py",
      "src/hscaffold/module/adoption/scan/plugin/plugin.py"
    ],
    "brief": "Write the errors of `adopt` and `PluginRoll`, which asks every registered pack or adapter of one kind one question and turns any failure into a gap of the scan.\n\nSpecifications: [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md) (a pack or adapter that raises).\n\n- Follow src/hscaffold/module/lifecycle/exception/lifecycle_errors.py for the errors.\n- The broad `except Exception` is allowed here only, because any failure of a third-party plugin must be reported rather than end the scan. Say so under `Notes:`.\n- **Never log or keep the message of an exception that is no `SEException`:** it may quote the content of a file.\n- No name of a pack or adapter appears in the code.\n- This task owns the empty `__init__.py` of `module/adoption/scan/`.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.adoption.exception (file adoption_errors.py), each taking (cause: str, action: str)\n  SEAdoptionError(SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  SEAdoptionDuplicateStepError(SEAdoptionError): two steps for one stage\n  SEAdoptionNothingFoundError(SEAdoptionError): nothing to adopt\n\nModule hscaffold.module.adoption.scan.plugin.plugin\n  PluginT = TypeVar(\"PluginT\"); AnswerT = TypeVar(\"AnswerT\")\n  class PluginRoll(Generic[PluginT])\n    def __init__(self, registry: Registry, kind: RegistryKind, part: ScanPart, build: Callable[[str, Type[PluginT]], PluginT], logger: Optional[Logger] = None) -> None\n    gaps: List[ScanGap]  (each with kind NOT_SCANNED, the part given, the registered name as subject, or the kind's value when the names cannot be listed)\n    def ask(self, question: Callable[[str, PluginT], AnswerT]) -> List[Tuple[str, AnswerT]]\n      For each registered name, in the registry's order: loads and builds the plugin once, calls question(name, plugin) and keeps (name, answer). Any Exception becomes one gap and a WARNING log, the plugin is left out from then on, and the next is asked. KeyboardInterrupt is never caught.\n    The reason of a gap is error.cause for an SEException, unless SecretText().holds_secret(cause), else type(error).__name__.\n\nUsed\n  hscaffold.extension.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, paths: Optional[List[str]] = None), .names(kind) -> List[str], .get(kind, name) -> type\n  hscaffold.model.extension.registry.enums.RegistryKind (LANGUAGE_PACK, GIT_HOST, AI_TOOL...)\n  hscaffold.core.exception: SEException(cause, action) with .cause, SEError; ExitCode in hscaffold.core.exception.enums\n  Built by other tasks: hscaffold.model.module.adoption.scan.enums (GapKind.NOT_READ, GapKind.NOT_SCANNED, ScanPart.AI_TOOL, CI, CODE_OWNER, FILE, GIT_HOST, HOOK, LANGUAGE); hscaffold.model.module.adoption.scan.gap.gap.ScanGap(kind, part, subject, reason); hscaffold.model.module.adoption.rule.secret.secret.SecretText().holds_secret(text) -> bool",
    "done_when": "`uv run pytest tests/module/adoption/exception tests/module/adoption/scan/plugin tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Package hscaffold.module.adoption.exception (file adoption_errors.py), each taking (cause: str, action: str)\n  SEAdoptionError(SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  SEAdoptionDuplicateStepError(SEAdoptionError): two steps for one stage\n  SEAdoptionNothingFoundError(SEAdoptionError): nothing to adopt\n\nModule hscaffold.module.adoption.scan.plugin.plugin\n  PluginT = TypeVar(\"PluginT\"); AnswerT = TypeVar(\"AnswerT\")\n  class PluginRoll(Generic[PluginT])\n    def __init__(self, registry: Registry, kind: RegistryKind, part: ScanPart, build: Callable[[str, Type[PluginT]], PluginT], logger: Optional[Logger] = None) -> None\n    gaps: List[ScanGap]  (each with kind NOT_SCANNED, the part given, the registered name as subject, or the kind's value when the names cannot be listed)\n    def ask(self, question: Callable[[str, PluginT], AnswerT]) -> List[Tuple[str, AnswerT]]\n      For each registered name, in the registry's order: loads and builds the plugin once, calls question(name, plugin) and keeps (name, answer). Any Exception becomes one gap and a WARNING log, the plugin is left out from then on, and the next is asked. KeyboardInterrupt is never caught.\n    The reason of a gap is error.cause for an SEException, unless SecretText().holds_secret(cause), else type(error).__name__.\n\nUsed\n  hscaffold.extension.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, paths: Optional[List[str]] = None), .names(kind) -> List[str], .get(kind, name) -> type\n  hscaffold.model.extension.registry.enums.RegistryKind (LANGUAGE_PACK, GIT_HOST, AI_TOOL...)\n  hscaffold.core.exception: SEException(cause, action) with .cause, SEError; ExitCode in hscaffold.core.exception.enums\n  Built by other tasks: hscaffold.model.module.adoption.scan.enums (GapKind.NOT_READ, GapKind.NOT_SCANNED, ScanPart.AI_TOOL, CI, CODE_OWNER, FILE, GIT_HOST, HOOK, LANGUAGE); hscaffold.model.module.adoption.scan.gap.gap.ScanGap(kind, part, subject, reason); hscaffold.model.module.adoption.rule.secret.secret.SecretText().holds_secret(text) -> bool",
    "wave": 4
  },
  {
    "id": "K25",
    "title": "Project tree",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K24"
    ],
    "files": [
      "src/hscaffold/module/adoption/scan/tree/__init__.py",
      "src/hscaffold/module/adoption/scan/tree/tree.py"
    ],
    "brief": "Write the class that lists the files of the project by name, and that says which it could not read.\n\nSpecifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [BR-F2-01](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [Platforms](docs/specs/05-non-functional/platforms.md).\n\n- Walk with `os.walk(followlinks=False)` and its `onerror`, so that an unreadable folder is a gap and not a silence.\n- The walk asks `os.access` for each file. `finding` opens the file, reads one byte and forgets it.\n- Log the counts and the error types, never a content.\n- Paths always use forward slashes (`PurePath.as_posix`).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.tree.tree\n  class ProjectTree\n    SKIPPED: ClassVar[FrozenSet[str]] = frozenset({\".git\", \".venv\", \"__pycache__\", \"node_modules\", \"venv\"})\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    root: Path  (resolved)\n    gaps: List[ScanGap]  (kind NOT_READ, part FILE, the relative POSIX path as subject, no duplicate)\n    def files(self) -> List[str]: every file below the root, relative POSIX, sorted. Walks once, then answers from memory. A file that cannot be read stays in the list and gives a gap.\n    def relative(self, path: Path) -> Optional[str]: the relative POSIX path, \".\" for the root, None outside it.\n    def finding(self, path: Path, found_by: Optional[str] = None) -> Optional[FileFinding]\n      A file: its path, count 1. A folder: its path ending with \"/\", its number of files. None when it is missing, empty or outside the root. It opens a file to check that it can be read: one that cannot is a gap and gives None. It never keeps or logs the content.\n  Reasons are short sentences: \"Permission denied.\", \"Broken link.\", \"Link outside the project.\", or \"Cannot be read (<error type>).\"\n\nUsed, built by other tasks\n  hscaffold.model.module.adoption.scan.enums (GapKind.NOT_READ, GapKind.NOT_SCANNED, ScanPart.FILE)\n  hscaffold.model.module.adoption.scan.gap.gap.ScanGap(kind, part, subject, reason)\n  hscaffold.model.module.adoption.scan.file.file.FileFinding(path, file_count=1, found_by=None)",
    "done_when": "`uv run pytest tests/module/adoption/scan/tree tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Module hscaffold.module.adoption.scan.tree.tree\n  class ProjectTree\n    SKIPPED: ClassVar[FrozenSet[str]] = frozenset({\".git\", \".venv\", \"__pycache__\", \"node_modules\", \"venv\"})\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    root: Path  (resolved)\n    gaps: List[ScanGap]  (kind NOT_READ, part FILE, the relative POSIX path as subject, no duplicate)\n    def files(self) -> List[str]: every file below the root, relative POSIX, sorted. Walks once, then answers from memory. A file that cannot be read stays in the list and gives a gap.\n    def relative(self, path: Path) -> Optional[str]: the relative POSIX path, \".\" for the root, None outside it.\n    def finding(self, path: Path, found_by: Optional[str] = None) -> Optional[FileFinding]\n      A file: its path, count 1. A folder: its path ending with \"/\", its number of files. None when it is missing, empty or outside the root. It opens a file to check that it can be read: one that cannot is a gap and gives None. It never keeps or logs the content.\n  Reasons are short sentences: \"Permission denied.\", \"Broken link.\", \"Link outside the project.\", or \"Cannot be read (<error type>).\"\n\nUsed, built by other tasks\n  hscaffold.model.module.adoption.scan.enums (GapKind.NOT_READ, GapKind.NOT_SCANNED, ScanPart.FILE)\n  hscaffold.model.module.adoption.scan.gap.gap.ScanGap(kind, part, subject, reason)\n  hscaffold.model.module.adoption.scan.file.file.FileFinding(path, file_count=1, found_by=None)",
    "wave": 5
  },
  {
    "id": "K30",
    "title": "Scan results screen",
    "agent": "implementer",
    "depends_on": [
      "K13",
      "K21",
      "K24"
    ],
    "files": [
      "src/hscaffold/module/adoption/scan/view/__init__.py",
      "src/hscaffold/module/adoption/scan/view/view.py"
    ],
    "brief": "Write the view that prints a scan result in the terminal.\n\nSpecifications: [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md), [Platforms](docs/specs/05-non-functional/platforms.md).\n\n- Print only through `TerminalConsole`, as the other subclasses of `TerminalView` do. Read one of them first.\n- The view decides nothing about the project: it only words what the result holds.\n- Left out on purpose: the row \"Inferred conventions\" and its `i` key belong to T7.05, and the question that follows the screen is asked by the flow.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.view.view\n  class ScanView(TerminalView[ScanResult])  (constructor of the base: console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)\n    def display(self, shown: ScanResult) -> None, which prints in this order:\n      header(\"adopt\", \"<name of the root folder>  [1/4 Scan]\")\n      \"Scanned <root, forward slashes> in <duration with one decimal> s. Nothing was written.\"\n      a table of two columns, the labels being: Languages, Git host, CI, Hooks, Code owners, AI tool files, Specifications, GUI\n        Languages: \"<name> (<manager>)\", or \"<name>\", joined by \", \"\n        Git host: \"<adapter name> (<remote>: <address>)\", \"plain Git (<remote>: <address>)\" or \"plain Git\"\n        file rows: the paths joined by \", \", a folder as \"<path>/ (<n> files)\"\n        \"none\" when nothing was found, \"not scanned\" when nothing was found and the part has a NOT_SCANNED gap. The GUI row is left out when there is no front end. The CI row follows the gaps of GIT_HOST.\n      the section \"Will be read for rules\": rows \"AI tool instructions\", \"Linter and formatter\" (the config files of the languages) and \"CI, hooks, owners\", then \"Branch protection\" with \"skipped, the scan makes no network call\"\n      the section \"Not read\", only with a gap: one LineKind.WARNING line per gap, \"<subject>: <reason>\", with \"not scanned: \" before the reason for a NOT_SCANNED gap\n\nUsed, existing\n  hscaffold.core.terminal.output.view.view.TerminalView; hscaffold.core.terminal.output.console.console.TerminalConsole(probe, theme): header(command, title), line(kind, text), text(text, role=None), table(rows, headers); LineKind in hscaffold.core.terminal.output.theme.enums\nUsed, built by other tasks, under hscaffold.model.module.adoption.scan\n  result.result.ScanResult(root, duration_s=0.0, languages=[], host=None, ci_files=[], hooks=[], code_owners=[], ai_tools=[], specifications=[], front_ends=[], gaps=[])\n  language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[]); host.host.HostFinding(adapter_id=None, adapter_name=None, remote=None, address=None); file.file.FileFinding(path, file_count=1, found_by=None); tool.tool.ToolFinding(id, name, files); gap.gap.ScanGap(kind, part, subject, reason); enums.GapKind (NOT_READ, NOT_SCANNED); enums.ScanPart (AI_TOOL, CI, CODE_OWNER, FILE, GIT_HOST, HOOK, LANGUAGE)",
    "done_when": "`uv run pytest tests/module/adoption/scan/view tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Module hscaffold.module.adoption.scan.view.view\n  class ScanView(TerminalView[ScanResult])  (constructor of the base: console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)\n    def display(self, shown: ScanResult) -> None, which prints in this order:\n      header(\"adopt\", \"<name of the root folder>  [1/4 Scan]\")\n      \"Scanned <root, forward slashes> in <duration with one decimal> s. Nothing was written.\"\n      a table of two columns, the labels being: Languages, Git host, CI, Hooks, Code owners, AI tool files, Specifications, GUI\n        Languages: \"<name> (<manager>)\", or \"<name>\", joined by \", \"\n        Git host: \"<adapter name> (<remote>: <address>)\", \"plain Git (<remote>: <address>)\" or \"plain Git\"\n        file rows: the paths joined by \", \", a folder as \"<path>/ (<n> files)\"\n        \"none\" when nothing was found, \"not scanned\" when nothing was found and the part has a NOT_SCANNED gap. The GUI row is left out when there is no front end. The CI row follows the gaps of GIT_HOST.\n      the section \"Will be read for rules\": rows \"AI tool instructions\", \"Linter and formatter\" (the config files of the languages) and \"CI, hooks, owners\", then \"Branch protection\" with \"skipped, the scan makes no network call\"\n      the section \"Not read\", only with a gap: one LineKind.WARNING line per gap, \"<subject>: <reason>\", with \"not scanned: \" before the reason for a NOT_SCANNED gap\n\nUsed, existing\n  hscaffold.core.terminal.output.view.view.TerminalView; hscaffold.core.terminal.output.console.console.TerminalConsole(probe, theme): header(command, title), line(kind, text), text(text, role=None), table(rows, headers); LineKind in hscaffold.core.terminal.output.theme.enums\nUsed, built by other tasks, under hscaffold.model.module.adoption.scan\n  result.result.ScanResult(root, duration_s=0.0, languages=[], host=None, ci_files=[], hooks=[], code_owners=[], ai_tools=[], specifications=[], front_ends=[], gaps=[])\n  language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[]); host.host.HostFinding(adapter_id=None, adapter_name=None, remote=None, address=None); file.file.FileFinding(path, file_count=1, found_by=None); tool.tool.ToolFinding(id, name, files); gap.gap.ScanGap(kind, part, subject, reason); enums.GapKind (NOT_READ, NOT_SCANNED); enums.ScanPart (AI_TOOL, CI, CODE_OWNER, FILE, GIT_HOST, HOOK, LANGUAGE)",
    "wave": 5
  },
  {
    "id": "K31",
    "title": "Base and factory of an adopt step",
    "agent": "implementer",
    "depends_on": [
      "K14",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/adoption/step/__init__.py",
      "src/hscaffold/module/adoption/step/step.py",
      "src/hscaffold/module/adoption/step/factory/__init__.py",
      "src/hscaffold/module/adoption/step/factory/factory.py"
    ],
    "brief": "Write the base class of the steps of `adopt`, and the factory that builds one.\n\nSpecifications: [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md), [repository layout](docs/specs/03-technical/repository-layout.md). Rules: AGENT.md, Lifecycle and factories.\n\n- A step is an `AsyncRunnable`, one per run. `run` stays in the base and awaits `perform`, the one method a concrete step writes.\n- The factory is the only place of `src/` that builds a step. See `GitCommandFactory` in src/hscaffold/core/git/ for the shape.\n- The base stores its own logger and passes none on.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.step.step\n  class AdoptStep(AsyncRunnable), abstract\n    STAGE: ClassVar[AdoptStage]  (declared by each concrete step)\n    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    exit_code: ExitCode = ExitCode.SUCCESS  (read after the run; any other value stops the flow)\n    async def initialize(self) -> None: nothing to acquire by default\n    async def run(self) -> None: awaits perform()\n    async def close(self) -> None: nothing to release by default\n    @abstractmethod async def perform(self) -> None: the work of one step\n\nModule hscaffold.module.adoption.step.factory.factory\n  class AdoptStepFactory(RunnableFactory[AdoptStep])\n    def __init__(self, step_class: Type[AdoptStep], state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    def create(self) -> AdoptStep\n\nUsed, existing\n  hscaffold.core.runnable.asynchronous.AsyncRunnable (execute()); hscaffold.core.runnable.factory.factory.RunnableFactory; hscaffold.core.terminal.output.console.console.TerminalConsole; hscaffold.extension.registry.registry.Registry; ExitCode in hscaffold.core.exception.enums\nUsed, built by other tasks\n  hscaffold.model.module.adoption.state.state.AdoptState(root: Path, scan=None, rules=[])\n  hscaffold.model.module.adoption.step.enums.AdoptStage: SCAN, INSTRUCTION, LINTER, PIPELINE, INFERENCE, MERGE, REVIEW, INSTALL",
    "done_when": "`uv run pytest tests/module/adoption/step/test_step.py tests/module/adoption/step/factory tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Module hscaffold.module.adoption.step.step\n  class AdoptStep(AsyncRunnable), abstract\n    STAGE: ClassVar[AdoptStage]  (declared by each concrete step)\n    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    exit_code: ExitCode = ExitCode.SUCCESS  (read after the run; any other value stops the flow)\n    async def initialize(self) -> None: nothing to acquire by default\n    async def run(self) -> None: awaits perform()\n    async def close(self) -> None: nothing to release by default\n    @abstractmethod async def perform(self) -> None: the work of one step\n\nModule hscaffold.module.adoption.step.factory.factory\n  class AdoptStepFactory(RunnableFactory[AdoptStep])\n    def __init__(self, step_class: Type[AdoptStep], state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    def create(self) -> AdoptStep\n\nUsed, existing\n  hscaffold.core.runnable.asynchronous.AsyncRunnable (execute()); hscaffold.core.runnable.factory.factory.RunnableFactory; hscaffold.core.terminal.output.console.console.TerminalConsole; hscaffold.extension.registry.registry.Registry; ExitCode in hscaffold.core.exception.enums\nUsed, built by other tasks\n  hscaffold.model.module.adoption.state.state.AdoptState(root: Path, scan=None, rules=[])\n  hscaffold.model.module.adoption.step.enums.AdoptStage: SCAN, INSTRUCTION, LINTER, PIPELINE, INFERENCE, MERGE, REVIEW, INSTALL",
    "wave": 5
  },
  {
    "id": "K35",
    "title": "README of the adoption models",
    "agent": "doc-writer",
    "depends_on": [
      "K21"
    ],
    "files": [
      "src/hscaffold/model/module/adoption/README.md",
      "src/hscaffold/model/module/adoption/.graphify/"
    ],
    "brief": "Write the README of the new folder src/hscaffold/model/module/adoption/, in the shape of src/hscaffold/model/module/lifecycle/README.md, with the `readme` skill and [TKT-29](docs/harness/rules/tkt-29.md).\n\nExplain the extracted rule and its sources, the findings and gaps of a scan, the scan result, the state the steps share and the order of the stages. Add one Mermaid diagram of the models. Link [E-F2-01](docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), [E-F2-02](docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), [BR-F2-02](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md) and [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md).\n\nDraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/adoption`. Leave the README of the container folders above to the run. State only what the code does.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/adoption` prints nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K26",
    "title": "Language finder and AI tool finder",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K24",
      "K25"
    ],
    "files": [
      "src/hscaffold/module/adoption/scan/language/__init__.py",
      "src/hscaffold/module/adoption/scan/language/language.py",
      "src/hscaffold/module/adoption/scan/tool/__init__.py",
      "src/hscaffold/module/adoption/scan/tool/tool.py"
    ],
    "brief": "Write the two finders that ask every language pack and every AI coding tool adapter what they recognise.\n\nSpecifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).\n\n- Everything goes through `PluginRoll`. Build the finding inside the question, so that a plugin with an unusable answer is a gap too.\n- Keep the packs and adapters unchanged, and write no name of one of them in this code.\n- Patterns of configuration files are matched on the file's name with `fnmatch`, among the files of the recognised folders.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.language.language\n  class LanguageFinder\n    def __init__(self, registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None) -> None\n    gaps: List[ScanGap]  (property: the gaps of its packs, part LANGUAGE)\n    def find(self) -> List[LanguageFinding]: one per pack whose recognise(tree.root) is not None. id is the registered name, name is describe().name, config_files are the files of the recognised folders whose name matches a pattern of config_files().\n\nModule hscaffold.module.adoption.scan.tool.tool\n  class ToolFinder\n    def __init__(self, registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None) -> None\n    gaps: List[ScanGap]  (property: the gaps of its adapters, part AI_TOOL; an unreadable file is a gap of the tree)\n    def find(self) -> List[ToolFinding]: one per adapter with at least one existing path in instruction_files(tree.root). id is the registered name, name is DISPLAY_NAME, or the registered name when it is empty. Each path goes through tree.finding(path, name). Two files or more of one sub-folder become that one folder.\n\nUsed, existing\n  hscaffold.extension.registry.registry.Registry(contracts=None, paths=None); RegistryKind.LANGUAGE_PACK and RegistryKind.AI_TOOL in hscaffold.model.extension.registry.enums\n  LanguagePack (hscaffold.extension.pack.pack): describe() -> PackDescription, recognise(folder: Path) -> Optional[PackRecognition], config_files() -> List[str], CONTRACT\n  AiToolAdapter (hscaffold.extension.adapter.ai.tool): DISPLAY_NAME, instruction_files(root: Path) -> List[Path], built with no argument\nUsed, built by other tasks\n  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root: Path): root, gaps: List[ScanGap], files() -> List[str], finding(path: Path, found_by: Optional[str] = None) -> Optional[FileFinding] (a folder ends with \"/\")\n  hscaffold.module.adoption.scan.plugin.plugin.PluginRoll(registry, kind, part, build: Callable[[str, Type[PluginT]], PluginT]): gaps, ask(question: Callable[[str, PluginT], AnswerT]) -> List[Tuple[str, AnswerT]]. A failing plugin is a ScanGap of kind NOT_SCANNED with its registered name as subject.\n  Under hscaffold.model.module.adoption.scan: enums (GapKind.NOT_READ, GapKind.NOT_SCANNED, ScanPart.AI_TOOL, ScanPart.LANGUAGE, ScanPart.FILE), gap.gap.ScanGap(kind, part, subject, reason), language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[]), tool.tool.ToolFinding(id, name, files), file.file.FileFinding(path, file_count=1, found_by=None)",
    "done_when": "`uv run pytest tests/module/adoption/scan/language tests/module/adoption/scan/tool tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Module hscaffold.module.adoption.scan.language.language\n  class LanguageFinder\n    def __init__(self, registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None) -> None\n    gaps: List[ScanGap]  (property: the gaps of its packs, part LANGUAGE)\n    def find(self) -> List[LanguageFinding]: one per pack whose recognise(tree.root) is not None. id is the registered name, name is describe().name, config_files are the files of the recognised folders whose name matches a pattern of config_files().\n\nModule hscaffold.module.adoption.scan.tool.tool\n  class ToolFinder\n    def __init__(self, registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None) -> None\n    gaps: List[ScanGap]  (property: the gaps of its adapters, part AI_TOOL; an unreadable file is a gap of the tree)\n    def find(self) -> List[ToolFinding]: one per adapter with at least one existing path in instruction_files(tree.root). id is the registered name, name is DISPLAY_NAME, or the registered name when it is empty. Each path goes through tree.finding(path, name). Two files or more of one sub-folder become that one folder.\n\nUsed, existing\n  hscaffold.extension.registry.registry.Registry(contracts=None, paths=None); RegistryKind.LANGUAGE_PACK and RegistryKind.AI_TOOL in hscaffold.model.extension.registry.enums\n  LanguagePack (hscaffold.extension.pack.pack): describe() -> PackDescription, recognise(folder: Path) -> Optional[PackRecognition], config_files() -> List[str], CONTRACT\n  AiToolAdapter (hscaffold.extension.adapter.ai.tool): DISPLAY_NAME, instruction_files(root: Path) -> List[Path], built with no argument\nUsed, built by other tasks\n  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root: Path): root, gaps: List[ScanGap], files() -> List[str], finding(path: Path, found_by: Optional[str] = None) -> Optional[FileFinding] (a folder ends with \"/\")\n  hscaffold.module.adoption.scan.plugin.plugin.PluginRoll(registry, kind, part, build: Callable[[str, Type[PluginT]], PluginT]): gaps, ask(question: Callable[[str, PluginT], AnswerT]) -> List[Tuple[str, AnswerT]]. A failing plugin is a ScanGap of kind NOT_SCANNED with its registered name as subject.\n  Under hscaffold.model.module.adoption.scan: enums (GapKind.NOT_READ, GapKind.NOT_SCANNED, ScanPart.AI_TOOL, ScanPart.LANGUAGE, ScanPart.FILE), gap.gap.ScanGap(kind, part, subject, reason), language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[]), tool.tool.ToolFinding(id, name, files), file.file.FileFinding(path, file_count=1, found_by=None)",
    "wave": 6
  },
  {
    "id": "K27",
    "title": "Finder of hooks, code owners, specifications and front ends",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K25"
    ],
    "files": [
      "src/hscaffold/module/adoption/scan/place/__init__.py",
      "src/hscaffold/module/adoption/scan/place/place.py"
    ],
    "brief": "Write the finder of the parts of a project that belong to no pack or adapter: hooks, code owners, specifications and front ends.\n\nSpecifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md).\n\n- It looks for names only, and reads no content.\n- Write no name of a pack or adapter: the code owners file is looked for in every hidden top-level folder, not in one host's folder.\n- `.git/hooks` is read directly, since the tree skips `.git`. When `.git` is a file (a worktree), it gives nothing and no error.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.place.place\n  class PlaceFinder\n    HOOK_PLACES: ClassVar[Tuple[str, ...]] = (\".pre-commit-config.yaml\", \".githooks\", \".husky\")\n    OWNER_FILE: ClassVar[str] = \"CODEOWNERS\"\n    SPECIFICATION_FOLDERS: ClassVar[Tuple[str, ...]] = (\"docs/specs\", \"docs/specifications\", \"specs\", \"specifications\")\n    PAGE_PLACES: ClassVar[Tuple[str, ...]] = (\"index.html\", \"public/index.html\", \"src/index.html\")\n    def __init__(self, tree: ProjectTree, logger: Optional[Logger] = None) -> None\n    def hooks(self) -> List[FileFinding]: the HOOK_PLACES that exist, then each file of .git/hooks that does not end with .sample\n    def code_owners(self) -> List[FileFinding]: OWNER_FILE at the root, in docs/ and in each hidden top-level folder but .git\n    def specifications(self) -> List[str]: the SPECIFICATION_FOLDERS that hold a file, relative POSIX, no trailing slash\n    def front_ends(self, languages: List[LanguageFinding]) -> List[str]: the recognised folders that hold one of PAGE_PLACES, sorted, no duplicate\n\nUsed, built by other tasks\n  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root: Path): root, gaps, files() -> List[str] (relative POSIX), finding(path: Path, found_by: Optional[str] = None) -> Optional[FileFinding] (a folder ends with \"/\" and holds its file count, None when missing or unreadable)\n  hscaffold.model.module.adoption.scan.file.file.FileFinding(path, file_count=1, found_by=None)\n  hscaffold.model.module.adoption.scan.language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[])",
    "done_when": "`uv run pytest tests/module/adoption/scan/place tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Module hscaffold.module.adoption.scan.place.place\n  class PlaceFinder\n    HOOK_PLACES: ClassVar[Tuple[str, ...]] = (\".pre-commit-config.yaml\", \".githooks\", \".husky\")\n    OWNER_FILE: ClassVar[str] = \"CODEOWNERS\"\n    SPECIFICATION_FOLDERS: ClassVar[Tuple[str, ...]] = (\"docs/specs\", \"docs/specifications\", \"specs\", \"specifications\")\n    PAGE_PLACES: ClassVar[Tuple[str, ...]] = (\"index.html\", \"public/index.html\", \"src/index.html\")\n    def __init__(self, tree: ProjectTree, logger: Optional[Logger] = None) -> None\n    def hooks(self) -> List[FileFinding]: the HOOK_PLACES that exist, then each file of .git/hooks that does not end with .sample\n    def code_owners(self) -> List[FileFinding]: OWNER_FILE at the root, in docs/ and in each hidden top-level folder but .git\n    def specifications(self) -> List[str]: the SPECIFICATION_FOLDERS that hold a file, relative POSIX, no trailing slash\n    def front_ends(self, languages: List[LanguageFinding]) -> List[str]: the recognised folders that hold one of PAGE_PLACES, sorted, no duplicate\n\nUsed, built by other tasks\n  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root: Path): root, gaps, files() -> List[str] (relative POSIX), finding(path: Path, found_by: Optional[str] = None) -> Optional[FileFinding] (a folder ends with \"/\" and holds its file count, None when missing or unreadable)\n  hscaffold.model.module.adoption.scan.file.file.FileFinding(path, file_count=1, found_by=None)\n  hscaffold.model.module.adoption.scan.language.language.LanguageFinding(id, name, folders, package_manager=None, config_files=[])",
    "wave": 6
  },
  {
    "id": "K28",
    "title": "Remote reader and Git host finder",
    "agent": "implementer",
    "depends_on": [
      "K11",
      "K22",
      "K24",
      "K25"
    ],
    "files": [
      "src/hscaffold/module/adoption/scan/host/__init__.py",
      "src/hscaffold/module/adoption/scan/host/host.py",
      "src/hscaffold/module/adoption/scan/host/remote/__init__.py",
      "src/hscaffold/module/adoption/scan/host/remote/remote.py"
    ],
    "brief": "Write the reading of the project's Git remote, and the finder that asks the Git host adapters which one claims it and which CI files they know.\n\nSpecifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).\n\n- Every Git command goes through `GitProcess` (src/hscaffold/core/git/process/process.py): read it first. Use only local commands that write nothing: `rev-parse`, `remote` and `config --get`.\n- **The address may hold a password or a token.** Strip it before anything else, never log the raw address, and give an adapter the host name only.\n- Adapters are asked through `PluginRoll`.\n- Never guess a host: what cannot be decided is a gap.\n- Write no name of an adapter in this code.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.host.remote.remote\n  class RemoteReader\n    PREFERRED: ClassVar[str] = \"origin\"\n    def __init__(self, root: Path, process: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    async def read(self) -> HostFinding: adapter_id and adapter_name are None, remote is the remote's name (PREFERRED, else the first by name), address is \"<host>/<path>\" with no scheme, user, password, port, query or trailing \".git\", None for a local or file:// remote. HostFinding() when the folder is no repository or has no remote.\n      Runs local Git commands only (rev-parse, remote, config --get), never one that reaches the network.\n      Raises SEGitError when Git is missing, or fails while the root holds a .git.\n\nModule hscaffold.module.adoption.scan.host.host\n  class HostFinder\n    def __init__(self, registry: Registry, tree: ProjectTree, reader: Optional[RemoteReader] = None, logger: Optional[Logger] = None) -> None\n    gaps: List[ScanGap]  (property: those of the adapters and of the remote, part GIT_HOST)\n    def ci_files(self) -> List[FileFinding]: the ci_files(tree.root) of every adapter, through tree.finding(path, name), sorted by path, one entry per path\n    async def host(self) -> Optional[HostFinding]\n      The remote with the registered name and the DISPLAY_NAME (the name when empty) of the one adapter whose claims_remote(<host name>) is True. With no remote or no host name, HostFinding as read. With no claim, the remote with no adapter. None, with a gap, when Git fails, when two adapters claim it, or when nobody claims it and an adapter failed.\n    Adapters are built with (GitConfig(host=...), GitCaller.AGENT), the host being the registered name when GitHost knows it, else GitHost.PLAIN.\n\nUsed, existing\n  hscaffold.core.git.process.process.GitProcess: async call(arguments, cwd) -> str, async probe(arguments, cwd) -> Tuple[int, str]; SEGitError\n  GitConfig in hscaffold.model.core.config.git.config, GitHost in hscaffold.model.core.config.git.enums, GitCaller in hscaffold.model.extension.adapter.git.enums\n  Registry(contracts=None, paths=None) in hscaffold.extension.registry.registry, RegistryKind.GIT_HOST in hscaffold.model.extension.registry.enums\nUsed, built by other tasks\n  GitHostAdapter (hscaffold.extension.adapter.git.host): DISPLAY_NAME: ClassVar[str], claims_remote(host: str) -> bool, ci_files(root: Path) -> List[Path]\n  hscaffold.module.adoption.scan.plugin.plugin.PluginRoll(registry, kind, part, build: Callable[[str, Type[PluginT]], PluginT]): gaps, ask(question: Callable[[str, PluginT], AnswerT]) -> List[Tuple[str, AnswerT]]\n  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root: Path): root, gaps, files() -> List[str], finding(path: Path, found_by: Optional[str] = None) -> Optional[FileFinding]\n  Under hscaffold.model.module.adoption.scan: enums (GapKind.NOT_SCANNED, ScanPart.GIT_HOST), gap.gap.ScanGap(kind, part, subject, reason), host.host.HostFinding(adapter_id=None, adapter_name=None, remote=None, address=None), file.file.FileFinding(path, file_count=1, found_by=None)",
    "done_when": "`uv run pytest tests/module/adoption/scan/host tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Module hscaffold.module.adoption.scan.host.remote.remote\n  class RemoteReader\n    PREFERRED: ClassVar[str] = \"origin\"\n    def __init__(self, root: Path, process: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    async def read(self) -> HostFinding: adapter_id and adapter_name are None, remote is the remote's name (PREFERRED, else the first by name), address is \"<host>/<path>\" with no scheme, user, password, port, query or trailing \".git\", None for a local or file:// remote. HostFinding() when the folder is no repository or has no remote.\n      Runs local Git commands only (rev-parse, remote, config --get), never one that reaches the network.\n      Raises SEGitError when Git is missing, or fails while the root holds a .git.\n\nModule hscaffold.module.adoption.scan.host.host\n  class HostFinder\n    def __init__(self, registry: Registry, tree: ProjectTree, reader: Optional[RemoteReader] = None, logger: Optional[Logger] = None) -> None\n    gaps: List[ScanGap]  (property: those of the adapters and of the remote, part GIT_HOST)\n    def ci_files(self) -> List[FileFinding]: the ci_files(tree.root) of every adapter, through tree.finding(path, name), sorted by path, one entry per path\n    async def host(self) -> Optional[HostFinding]\n      The remote with the registered name and the DISPLAY_NAME (the name when empty) of the one adapter whose claims_remote(<host name>) is True. With no remote or no host name, HostFinding as read. With no claim, the remote with no adapter. None, with a gap, when Git fails, when two adapters claim it, or when nobody claims it and an adapter failed.\n    Adapters are built with (GitConfig(host=...), GitCaller.AGENT), the host being the registered name when GitHost knows it, else GitHost.PLAIN.\n\nUsed, existing\n  hscaffold.core.git.process.process.GitProcess: async call(arguments, cwd) -> str, async probe(arguments, cwd) -> Tuple[int, str]; SEGitError\n  GitConfig in hscaffold.model.core.config.git.config, GitHost in hscaffold.model.core.config.git.enums, GitCaller in hscaffold.model.extension.adapter.git.enums\n  Registry(contracts=None, paths=None) in hscaffold.extension.registry.registry, RegistryKind.GIT_HOST in hscaffold.model.extension.registry.enums\nUsed, built by other tasks\n  GitHostAdapter (hscaffold.extension.adapter.git.host): DISPLAY_NAME: ClassVar[str], claims_remote(host: str) -> bool, ci_files(root: Path) -> List[Path]\n  hscaffold.module.adoption.scan.plugin.plugin.PluginRoll(registry, kind, part, build: Callable[[str, Type[PluginT]], PluginT]): gaps, ask(question: Callable[[str, PluginT], AnswerT]) -> List[Tuple[str, AnswerT]]\n  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root: Path): root, gaps, files() -> List[str], finding(path: Path, found_by: Optional[str] = None) -> Optional[FileFinding]\n  Under hscaffold.model.module.adoption.scan: enums (GapKind.NOT_SCANNED, ScanPart.GIT_HOST), gap.gap.ScanGap(kind, part, subject, reason), host.host.HostFinding(adapter_id=None, adapter_name=None, remote=None, address=None), file.file.FileFinding(path, file_count=1, found_by=None)",
    "wave": 6
  },
  {
    "id": "K29",
    "title": "Whole scan of a project",
    "agent": "implementer",
    "depends_on": [
      "K12",
      "K21",
      "K26",
      "K27",
      "K28"
    ],
    "files": [
      "src/hscaffold/module/adoption/scan/scan.py"
    ],
    "brief": "Write `ProjectScan`, which runs the finders on one folder and gives one result.\n\nSpecifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [BR-F2-01](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).\n\n- One `ProjectTree` is shared by every finder. Call `files()` first, so that each unreadable file is listed.\n- Read the gaps after every finder has run, the tree's included, and keep each once.\n- The scan writes nothing, not even a cache, and reaches no network.\n- Log the counts at `INFO`.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.scan\n  class ProjectScan\n    def __init__(self, root: Path, registry: Optional[Registry] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None\n      registry: a Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]) when None. clock: time.monotonic when None, read once before and once after the scan.\n    async def scan(self) -> ScanResult: reads only, writes nothing, makes no network call, and never raises for a pack, an adapter, a file or Git that fails: each is a gap of the result.\n\nUsed, built by other tasks\n  hscaffold.model.module.adoption.scan.result.result.ScanResult: root: Path, duration_s: float, languages: List[LanguageFinding], host: Optional[HostFinding], ci_files, hooks and code_owners: List[FileFinding], ai_tools: List[ToolFinding], specifications: List[str], front_ends: List[str], gaps: List[ScanGap], is_empty() -> bool\n  Findings: LanguageFinding(id, name, folders, package_manager, config_files), HostFinding(adapter_id, adapter_name, remote, address), FileFinding(path, file_count, found_by), ToolFinding(id, name, files), ScanGap(kind, part, subject, reason)\n  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root): root, gaps\n  hscaffold.module.adoption.scan.language.language.LanguageFinder(registry, tree): find() -> List[LanguageFinding], gaps\n  hscaffold.module.adoption.scan.tool.tool.ToolFinder(registry, tree): find() -> List[ToolFinding], gaps\n  hscaffold.module.adoption.scan.place.place.PlaceFinder(tree): hooks(), code_owners() -> List[FileFinding], specifications() -> List[str], front_ends(languages) -> List[str]\n  hscaffold.module.adoption.scan.host.host.HostFinder(registry, tree): ci_files() -> List[FileFinding], async host() -> Optional[HostFinding], gaps",
    "done_when": "`uv run pytest tests/module/adoption/scan/test_scan.py tests/module/adoption/scan/test_neutrality.py tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Module hscaffold.module.adoption.scan.scan\n  class ProjectScan\n    def __init__(self, root: Path, registry: Optional[Registry] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None\n      registry: a Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]) when None. clock: time.monotonic when None, read once before and once after the scan.\n    async def scan(self) -> ScanResult: reads only, writes nothing, makes no network call, and never raises for a pack, an adapter, a file or Git that fails: each is a gap of the result.\n\nUsed, built by other tasks\n  hscaffold.model.module.adoption.scan.result.result.ScanResult: root: Path, duration_s: float, languages: List[LanguageFinding], host: Optional[HostFinding], ci_files, hooks and code_owners: List[FileFinding], ai_tools: List[ToolFinding], specifications: List[str], front_ends: List[str], gaps: List[ScanGap], is_empty() -> bool\n  Findings: LanguageFinding(id, name, folders, package_manager, config_files), HostFinding(adapter_id, adapter_name, remote, address), FileFinding(path, file_count, found_by), ToolFinding(id, name, files), ScanGap(kind, part, subject, reason)\n  hscaffold.module.adoption.scan.tree.tree.ProjectTree(root): root, gaps\n  hscaffold.module.adoption.scan.language.language.LanguageFinder(registry, tree): find() -> List[LanguageFinding], gaps\n  hscaffold.module.adoption.scan.tool.tool.ToolFinder(registry, tree): find() -> List[ToolFinding], gaps\n  hscaffold.module.adoption.scan.place.place.PlaceFinder(tree): hooks(), code_owners() -> List[FileFinding], specifications() -> List[str], front_ends(languages) -> List[str]\n  hscaffold.module.adoption.scan.host.host.HostFinder(registry, tree): ci_files() -> List[FileFinding], async host() -> Optional[HostFinding], gaps",
    "wave": 7
  },
  {
    "id": "K32",
    "title": "Scan step and registry of steps",
    "agent": "implementer",
    "depends_on": [
      "K15",
      "K29",
      "K30",
      "K31"
    ],
    "files": [
      "src/hscaffold/module/adoption/scan/step/__init__.py",
      "src/hscaffold/module/adoption/scan/step/step.py",
      "src/hscaffold/module/adoption/step/registry/__init__.py",
      "src/hscaffold/module/adoption/step/registry/registry.py"
    ],
    "brief": "Write the first step of `adopt`, and the registry through which the later tickets of P7 add theirs.\n\nSpecifications: [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md), [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [BR-F2-01](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md).\n\n- The scan knows nothing of the registry of steps, so that a new step never changes it. Only the registry imports `ScanStep`.\n- Say under `Notes:` of `AdoptStepRegistry` how a later ticket adds its step: one class with its `STAGE`, and one entry in `STEPS`.\n- Log at `ERROR` just before each `raise`.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.scan.step.step\n  class ScanStep(AdoptStep): STAGE = AdoptStage.SCAN\n    async def perform(self) -> None: runs ProjectScan(state.root, registry).scan(). When the result is_empty(), logs at ERROR and raises SEAdoptionNothingFoundError(\"Nothing found in <root, forward slashes>.\", 'Run \"hscaffold init\" to set up a new project.'). Else sets state.scan and displays it with ScanView(console).\n\nModule hscaffold.module.adoption.step.registry.registry\n  class AdoptStepRegistry\n    STEPS: ClassVar[Tuple[Type[AdoptStep], ...]] = (ScanStep,)  (a later ticket adds its step here)\n    def __init__(self, steps: Optional[Sequence[Type[AdoptStep]]] = None, logger: Optional[Logger] = None) -> None  (STEPS when None)\n    def register(self, step_class: Type[AdoptStep]) -> None: raises SEAdoptionDuplicateStepError when its STAGE has a step already\n    def steps(self) -> List[Type[AdoptStep]]: in the order of the members of AdoptStage\n\nUsed, built by other tasks\n  hscaffold.module.adoption.step.step.AdoptStep(state: AdoptState, console: TerminalConsole, registry: Registry, logger=None): STAGE: ClassVar[AdoptStage], exit_code: ExitCode, abstract async perform() -> None, execute() of AsyncRunnable\n  hscaffold.module.adoption.scan.scan.ProjectScan(root: Path, registry: Optional[Registry] = None): async scan() -> ScanResult\n  hscaffold.module.adoption.scan.view.view.ScanView(console).display(result)\n  hscaffold.module.adoption.exception: SEAdoptionDuplicateStepError, SEAdoptionNothingFoundError, each with .cause and .action\n  hscaffold.model.module.adoption.state.state.AdoptState(root: Path, scan=None, rules=[]); hscaffold.model.module.adoption.step.enums.AdoptStage: SCAN, INSTRUCTION, LINTER, PIPELINE, INFERENCE, MERGE, REVIEW, INSTALL\nExisting: hscaffold.extension.registry.registry.Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]); hscaffold.core.terminal.output.console.console.TerminalConsole",
    "done_when": "`uv run pytest tests/module/adoption/scan tests/module/adoption/step tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Module hscaffold.module.adoption.scan.step.step\n  class ScanStep(AdoptStep): STAGE = AdoptStage.SCAN\n    async def perform(self) -> None: runs ProjectScan(state.root, registry).scan(). When the result is_empty(), logs at ERROR and raises SEAdoptionNothingFoundError(\"Nothing found in <root, forward slashes>.\", 'Run \"hscaffold init\" to set up a new project.'). Else sets state.scan and displays it with ScanView(console).\n\nModule hscaffold.module.adoption.step.registry.registry\n  class AdoptStepRegistry\n    STEPS: ClassVar[Tuple[Type[AdoptStep], ...]] = (ScanStep,)  (a later ticket adds its step here)\n    def __init__(self, steps: Optional[Sequence[Type[AdoptStep]]] = None, logger: Optional[Logger] = None) -> None  (STEPS when None)\n    def register(self, step_class: Type[AdoptStep]) -> None: raises SEAdoptionDuplicateStepError when its STAGE has a step already\n    def steps(self) -> List[Type[AdoptStep]]: in the order of the members of AdoptStage\n\nUsed, built by other tasks\n  hscaffold.module.adoption.step.step.AdoptStep(state: AdoptState, console: TerminalConsole, registry: Registry, logger=None): STAGE: ClassVar[AdoptStage], exit_code: ExitCode, abstract async perform() -> None, execute() of AsyncRunnable\n  hscaffold.module.adoption.scan.scan.ProjectScan(root: Path, registry: Optional[Registry] = None): async scan() -> ScanResult\n  hscaffold.module.adoption.scan.view.view.ScanView(console).display(result)\n  hscaffold.module.adoption.exception: SEAdoptionDuplicateStepError, SEAdoptionNothingFoundError, each with .cause and .action\n  hscaffold.model.module.adoption.state.state.AdoptState(root: Path, scan=None, rules=[]); hscaffold.model.module.adoption.step.enums.AdoptStage: SCAN, INSTRUCTION, LINTER, PIPELINE, INFERENCE, MERGE, REVIEW, INSTALL\nExisting: hscaffold.extension.registry.registry.Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]); hscaffold.core.terminal.output.console.console.TerminalConsole",
    "wave": 8
  },
  {
    "id": "K33",
    "title": "Adopt flow",
    "agent": "implementer",
    "depends_on": [
      "K16",
      "K32"
    ],
    "files": [
      "src/hscaffold/module/adoption/flow/__init__.py",
      "src/hscaffold/module/adoption/flow/flow.py"
    ],
    "brief": "Write the flow of `hscaffold adopt`, which holds every branch so that the command holds none.\n\nSpecifications: [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md), [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md), [BR-F2-01](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md).\n\n- Follow `InitFlow` in src/hscaffold/module/setup/init/init.py: it is no `Runnable`, and its public method is awaited by the one `asyncio.run` of the command.\n- Like it, put `signal.default_int_handler` back, and ignore the `ValueError` outside the main thread. Otherwise Ctrl+C is not noticed while a question waits.\n- The manifest's folder and file names come from `ManifestFile.FOLDER_NAME` and `ManifestFile.FILE_NAME` in src/hscaffold/engine/managed/file/manifest/manifest.py.\n- Steps are built only by `AdoptStepFactory`.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.flow.flow\n  class AdoptFlow\n    QUESTION: ClassVar[str] = \"continue to the extraction?\"\n    ANSWER_FROM: ClassVar[str] = \"--scan-only\"\n    CANCELLED_LINE: ClassVar[str] = \"Adoption cancelled. Nothing was written.\"\n    MANAGED_LINE: ClassVar[str] = 'This project is already managed. Run \"hscaffold upgrade\" to update it, or \"hscaffold doctor\" to check it.'\n    NO_STEP_LINE: ClassVar[str] = \"The extraction of the rules is not built yet. Nothing was written.\"\n    def __init__(self, folder: Optional[Path] = None, scan_only: bool = False, registry: Optional[Registry] = None, steps: Optional[AdoptStepRegistry] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n      folder: the current folder when None, resolved. registry: Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]) when None.\n    async def adopt(self) -> ExitCode\n      1. harness.yaml or .hscaffold/manifest.json in the folder: prints MANAGED_LINE, SUCCESS.\n      2. Runs the steps in the order of steps.steps(), each built by AdoptStepFactory(...).create() and run by execute(), all on one AdoptState. A step whose exit_code is not SUCCESS ends the flow with it.\n      3. After the scan: SUCCESS when scan_only. NO_STEP_LINE and SUCCESS when no step follows. Else, only when console.probe.is_interactive(), ConfirmPrompt(console, QUESTION, ANSWER_FROM).ask(): ConfirmAnswer.NO gives SUCCESS.\n      4. KeyboardInterrupt: prints CANCELLED_LINE, ExitCode.CANCELLED. Errors of a step pass unchanged.\n\nUsed, existing\n  TerminalConsole in hscaffold.core.terminal.output.console.console; ConfirmPrompt in hscaffold.core.terminal.prompt.confirm; ConfirmAnswer in hscaffold.core.terminal.prompt.enums; ExitCode in hscaffold.core.exception.enums; Registry in hscaffold.extension.registry.registry\nUsed, built by other tasks\n  hscaffold.module.adoption.step.step.AdoptStep(state, console, registry, logger=None): STAGE: ClassVar[AdoptStage], exit_code: ExitCode, abstract async perform() -> None\n  hscaffold.module.adoption.step.factory.factory.AdoptStepFactory(step_class, state, console, registry).create() -> AdoptStep\n  hscaffold.module.adoption.step.registry.registry.AdoptStepRegistry(steps: Optional[Sequence[Type[AdoptStep]]] = None): register(step_class), steps() -> List[Type[AdoptStep]]; the default holds the scan step\n  hscaffold.module.adoption.exception.SEAdoptionNothingFoundError\n  hscaffold.model.module.adoption.state.state.AdoptState(root, scan=None, rules=[]); hscaffold.model.module.adoption.step.enums.AdoptStage: SCAN, INSTRUCTION, LINTER, PIPELINE, INFERENCE, MERGE, REVIEW, INSTALL",
    "done_when": "`uv run pytest tests/module/adoption tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Module hscaffold.module.adoption.flow.flow\n  class AdoptFlow\n    QUESTION: ClassVar[str] = \"continue to the extraction?\"\n    ANSWER_FROM: ClassVar[str] = \"--scan-only\"\n    CANCELLED_LINE: ClassVar[str] = \"Adoption cancelled. Nothing was written.\"\n    MANAGED_LINE: ClassVar[str] = 'This project is already managed. Run \"hscaffold upgrade\" to update it, or \"hscaffold doctor\" to check it.'\n    NO_STEP_LINE: ClassVar[str] = \"The extraction of the rules is not built yet. Nothing was written.\"\n    def __init__(self, folder: Optional[Path] = None, scan_only: bool = False, registry: Optional[Registry] = None, steps: Optional[AdoptStepRegistry] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n      folder: the current folder when None, resolved. registry: Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]) when None.\n    async def adopt(self) -> ExitCode\n      1. harness.yaml or .hscaffold/manifest.json in the folder: prints MANAGED_LINE, SUCCESS.\n      2. Runs the steps in the order of steps.steps(), each built by AdoptStepFactory(...).create() and run by execute(), all on one AdoptState. A step whose exit_code is not SUCCESS ends the flow with it.\n      3. After the scan: SUCCESS when scan_only. NO_STEP_LINE and SUCCESS when no step follows. Else, only when console.probe.is_interactive(), ConfirmPrompt(console, QUESTION, ANSWER_FROM).ask(): ConfirmAnswer.NO gives SUCCESS.\n      4. KeyboardInterrupt: prints CANCELLED_LINE, ExitCode.CANCELLED. Errors of a step pass unchanged.\n\nUsed, existing\n  TerminalConsole in hscaffold.core.terminal.output.console.console; ConfirmPrompt in hscaffold.core.terminal.prompt.confirm; ConfirmAnswer in hscaffold.core.terminal.prompt.enums; ExitCode in hscaffold.core.exception.enums; Registry in hscaffold.extension.registry.registry\nUsed, built by other tasks\n  hscaffold.module.adoption.step.step.AdoptStep(state, console, registry, logger=None): STAGE: ClassVar[AdoptStage], exit_code: ExitCode, abstract async perform() -> None\n  hscaffold.module.adoption.step.factory.factory.AdoptStepFactory(step_class, state, console, registry).create() -> AdoptStep\n  hscaffold.module.adoption.step.registry.registry.AdoptStepRegistry(steps: Optional[Sequence[Type[AdoptStep]]] = None): register(step_class), steps() -> List[Type[AdoptStep]]; the default holds the scan step\n  hscaffold.module.adoption.exception.SEAdoptionNothingFoundError\n  hscaffold.model.module.adoption.state.state.AdoptState(root, scan=None, rules=[]); hscaffold.model.module.adoption.step.enums.AdoptStage: SCAN, INSTRUCTION, LINTER, PIPELINE, INFERENCE, MERGE, REVIEW, INSTALL",
    "wave": 9
  },
  {
    "id": "K34",
    "title": "The command hscaffold adopt",
    "agent": "implementer",
    "depends_on": [
      "K17",
      "K23",
      "K33"
    ],
    "files": [
      "src/hscaffold/command/adoption/__init__.py",
      "src/hscaffold/command/adoption/adopt.py",
      "src/hscaffold/command/hscaffold.py"
    ],
    "brief": "Write the command `hscaffold adopt` and register it.\n\nSpecifications: [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md), [repository layout](docs/specs/03-technical/repository-layout.md). Rules: the first section of AGENT.md (a command holds no branch, loop, `try`, `with` or comprehension).\n\n- Follow src/hscaffold/command/setup/init.py line by line: the option is an `Annotated` with `typer.Option(\"--scan-only\", help=AdoptCommand.SCAN_ONLY_HELP)`.\n- In src/hscaffold/command/hscaffold.py, add the import, the registration and the command's name in the docstring of `application`.\n- The Python sample of the acceptance tests needs `PythonPack.recognise`, which the recogniser's task wires. If it is not wired, report it in `blocked_by` (docs/harness/rules/tkt-19.md) and do not work around it.\n\nInterface (the tests and the code meet on it): Command line: hscaffold adopt [--scan-only], run in the project's folder\n  Exit codes: 0 after the scan or for a project already managed, 1 when nothing is found, 2 for a usage error, 130 when cancelled.\n  stdout holds \"Scanned <root> in <n> s. Nothing was written.\", then the rows Languages, Git host, CI, Hooks, Code owners, AI tool files and Specifications, for example \"Python (uv)\", \"TypeScript (pnpm)\", \"GitHub (origin: github.com/acme/acme-api)\", \"plain Git\", \"not scanned\" and \"none\". Gaps are under \"Not read\".\n  stderr holds, for an empty folder, \"Nothing found in <path>.\" and 'Run \"hscaffold init\" to set up a new project.'\n\nModule hscaffold.command.adoption.adopt\n  class AdoptCommand(LifecycleCommand)\n    NAME: ClassVar[str] = \"adopt\"; HELP: ClassVar[str]; SCAN_ONLY_HELP: ClassVar[str]\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]: gives self.adopt\n    def adopt(self, ctx: typer.Context, scan_only: bool = False) -> None  (option --scan-only): leaves with the code of asyncio.run(AdoptFlow(scan_only=scan_only).adopt())\n\nModule hscaffold.command.hscaffold, HscaffoldCommand.application() registers AdoptCommand()\n\nUsed, built by another task: hscaffold.module.adoption.flow.flow.AdoptFlow(folder: Optional[Path] = None, scan_only: bool = False, registry=None, steps=None, console=None, logger=None), async adopt() -> ExitCode\nExisting: hscaffold.command.lifecycle.lifecycle.LifecycleCommand (NAME, HELP, abstract callback(), register(app), _leave(ctx, code))",
    "done_when": "`uv run pytest tests/command tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass, and `uv run hscaffold adopt --help` lists `--scan-only`.",
    "interface": "Command line: hscaffold adopt [--scan-only], run in the project's folder\n  Exit codes: 0 after the scan or for a project already managed, 1 when nothing is found, 2 for a usage error, 130 when cancelled.\n  stdout holds \"Scanned <root> in <n> s. Nothing was written.\", then the rows Languages, Git host, CI, Hooks, Code owners, AI tool files and Specifications, for example \"Python (uv)\", \"TypeScript (pnpm)\", \"GitHub (origin: github.com/acme/acme-api)\", \"plain Git\", \"not scanned\" and \"none\". Gaps are under \"Not read\".\n  stderr holds, for an empty folder, \"Nothing found in <path>.\" and 'Run \"hscaffold init\" to set up a new project.'\n\nModule hscaffold.command.adoption.adopt\n  class AdoptCommand(LifecycleCommand)\n    NAME: ClassVar[str] = \"adopt\"; HELP: ClassVar[str]; SCAN_ONLY_HELP: ClassVar[str]\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]: gives self.adopt\n    def adopt(self, ctx: typer.Context, scan_only: bool = False) -> None  (option --scan-only): leaves with the code of asyncio.run(AdoptFlow(scan_only=scan_only).adopt())\n\nModule hscaffold.command.hscaffold, HscaffoldCommand.application() registers AdoptCommand()\n\nUsed, built by another task: hscaffold.module.adoption.flow.flow.AdoptFlow(folder: Optional[Path] = None, scan_only: bool = False, registry=None, steps=None, console=None, logger=None), async adopt() -> ExitCode\nExisting: hscaffold.command.lifecycle.lifecycle.LifecycleCommand (NAME, HELP, abstract callback(), register(app), _leave(ctx, code))",
    "wave": 10
  },
  {
    "id": "K36",
    "title": "README of the adoption module",
    "agent": "doc-writer",
    "depends_on": [
      "K33"
    ],
    "files": [
      "src/hscaffold/module/adoption/README.md",
      "src/hscaffold/module/adoption/.graphify/",
      "src/hscaffold/module/README.md"
    ],
    "brief": "Rewrite the README of src/hscaffold/module/adoption/, which says today that its code is to come, with the `readme` skill and [TKT-29](docs/harness/rules/tkt-29.md).\n\nExplain the flow, the scan and each finder, how a pack or adapter that fails becomes a gap, what is never written, sent or logged, and how a later ticket adds its step to the registry of steps. Add one Mermaid diagram of the flow. Say plainly that the extraction, the review and the installation are not built yet (T7.02 to T7.07). Link [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md), [FL-F2-01](docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md), [BR-F2-01](docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md) and [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).\n\nDraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/adoption`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption` prints nothing.",
    "interface": "",
    "wave": 10
  },
  {
    "id": "K37",
    "title": "README of the commands",
    "agent": "doc-writer",
    "depends_on": [
      "K34"
    ],
    "files": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/"
    ],
    "brief": "Add `hscaffold adopt [--scan-only]` to the README of src/hscaffold/command/, beside the other commands and in the same form, with the `readme` skill and [TKT-29](docs/harness/rules/tkt-29.md): what it does, its option and its exit codes, the file that holds it, and its place in the diagram and the structure. Change nothing else in the text.\n\nLink [UC-F2-01](docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md) and [S-F2-01](docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md).\n\nDraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing, and the README names `hscaffold adopt`.",
    "interface": "",
    "wave": 11
  }
]
```

</details>
