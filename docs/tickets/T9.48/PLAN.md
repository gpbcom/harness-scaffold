# 🎫 T9.48: A company level, by source

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T01-13](../../specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md)
- [📏 BR-F3-11](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md)
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)
- [🗃️ E-F3-04: Pack pin and lock](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)
- [📝 UC-F3-02: Customise a managed file through an override](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md)
- [📏 BR-F5-12: No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)
- [📏 BR-F9-05: The shared configuration changes only through a pull request](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md)
- [📌 REQ-T01-07: Packs from a Git repository, versioned, signed and pinned](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)
- [📌 REQ-T08-04: Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [🔌 I-T01-02 `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)
- [🔌 I-T07-01 Template and override layout](../../specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations)
- [Configuration](../../technical/configuration.md#top-level-keys)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [Security](../../specs/05-non-functional/security.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.48 adds a company level, read by source. `harness.yaml` gains an `extends: <git-url>@<exact version>` key. It names a company configuration that is pinned in `hscaffold.lock` under the new pack kind `company` (E-F3-04). The plan has 18 tasks in four waves:

- **Wave 1, tests (8 test-writers):** the models; the core reader and resolution; the company override layer; the company module, `company update` and the doctor check; the generation wiring and the end-to-end sample; the wizard and adopt question; the command.
- **Implementers, by layer:**
  - models: `CompanyReference`, `CompanyConfig`, `HarnessConfig.extends`, `PackKind.COMPANY`, `OverrideLayer`, the report and manifest layers, `CompanyChange`, and `extends` on the wizard and adopt models
  - core: `FolderDigest`, `CompanyLevelFile`, and `HarnessConfigFile.load`/`resolve`, so every command that reads the configuration resolves the company and refuses a locked key
  - extension: `PackStore` hashes through `FolderDigest`
  - engine: `CompanyOverrideFolder`, where the project's `replace` wins whole and its `extend` goes on top of the company's result
  - module: `CompanyPins`, `CompanyChoice`, `CompanyUpdate`, `CompanyVersionCheck` and the doctor wiring; the generation and upgrade wiring; the wizard and adopt question
  - command: `CompanyCommand`
- **Last:** a doc-writer task for the eleven READMEs of the folders the code changes. Two of them are held by open tickets: `src/hscaffold/model/core/config/README.md` by T9.32 and `src/hscaffold/module/setup/README.md` by T9.62. `check_plan.py` needs a task to own them (TKT-29, LV-P0-02), so T9.48 waits for those two tickets under the start rule (TKT-16).

The other files held by T9.32 and T9.62 are left out and listed in the assumptions. One of them is `src/hscaffold/command/hscaffold.py`, where `CompanyCommand` must be registered.

The relayed user request asks to raise the pause limit from 55% to 70% and to name the next batch of tickets. It was addressed to the coordinator, not to the planner, and this plan changes nothing for it (TKT-19).

## 🧐 Assumptions

- REQ-T01-13 and BR-F3-11 are proposed, waiting for the owner: `extends`, the kind `company` and the name `hscaffold company update` are marked Proposed. The ticket takes them as written.
- The specifications give no file name or layout of the company repository, no place for its overrides folder and no syntax for the key paths of `locked`. The plan proposes them, and the person approves them.
- The roadmap asks for the examples of BR-F3-11 to pass, and its examples of a personal variant, a personal workflow pack and a personal setting need the personal level of T9.49. The ticket takes the examples that need only the engine, company and project levels.
- The specifications do not settle a company update or a wizard answer with no terminal. The ticket takes the most conservative option: without the person's confirmation, nothing is written.
- I-T01-01 names no `company update` command, and I-T01-03 names no `company` kind for `fetch`. The ticket takes REQ-T01-13 as the source of both.
- The roadmap row's paths name no `doctor` module, no manifest folder and no registry source model, which criteria 1, 4 and 6 may need. The plan lists any file it changes outside those paths.
- REQ-T01-13 and BR-F3-11 are proposed, waiting for the owner: `extends`, the kind `company` and the name `hscaffold company update` are marked Proposed. The ticket takes them as written.
- The specifications give no file name or layout of the company repository, no place for its overrides folder and no syntax for the key paths of `locked`. The plan proposes them, and the person approves them.
- The roadmap asks for the examples of BR-F3-11 to pass, and its examples of a personal variant, a personal workflow pack and a personal setting need the personal level of T9.49. The ticket takes the examples that need only the engine, company and project levels.
- The specifications do not settle a company update or a wizard answer with no terminal. The ticket takes the most conservative option: without the person's confirmation, nothing is written.
- I-T01-01 names no `company update` command, and I-T01-03 names no `company` kind for `fetch`. The ticket takes REQ-T01-13 as the source of both.
- The roadmap row's paths name no `doctor` module, no manifest folder and no registry source model, which criteria 1, 4 and 6 may need. The plan lists any file it changes outside those paths.
- The relayed user request asks to raise the pause limit from 55% to 70% and to name the next batch of tickets. It was addressed to the coordinator, not to the planner, and this plan changes nothing for it (TKT-19).
- Company repository layout, which the specifications leave open and the person approves: at its root a pack manifest of kind `company`, as every pack has; a partial `harness.yaml` holding only the shared keys plus `locked`; an `overrides/` folder in the layout of I-T07-01; and an optional `hscaffold.lock` whose pins are the company's "pins of packs and catalogues".
- `locked` holds dotted kebab-case key paths of harness.yaml, such as `rules.packs` or `orchestrator.max-agents`. A project value at or below a locked path is refused, naming the key and the company source.
- An exact version is a full match of `PackPin.VERSION_PATTERN`. `latest`, in any case, and any range mark (`^ ~ > < = * x , space`) are refused.
- Layers (D54): core may not import extension. `CompanyLevelFile` therefore reads `hscaffold.lock` through the `PackLock` model and hashes the store folder with the new core `FolderDigest`, which `PackStore` now delegates to. The lock file name and the store folder are repeated as ClassVars in `CompanyLevelFile`.
- When the configuration is read, the signature is checked as the lock records it: the pin must be signed, and its source and version must equal `extends`. The cryptographic check of the tag happens when the company is fetched (preview and install), as for every pack (REQ-T01-07).
- Criterion 5: a company configuration may hold only the shared keys of REQ-T01-13 criterion 2. The person's controls, such as plan approval, code review, push approval and person-only actions, are no key of it, so a company configuration that tries to set one is refused with the key and the file. Company workflow and rule packs still go through the existing BR-F5-12 checks of T9.45, so a pack that adds a gate is allowed. The shared-key list is a ClassVar because `src/hscaffold/conf/app.yaml` is held by T9.32 and T9.62.
- Company pins reach a project because `company update` and the wizard install each pin of the company's `hscaffold.lock` that the project does not pin. A project pin of the same kind and name is never replaced.
- "The change of every rendered file" shown by `company update` is taken as the company override files added, changed or removed, together with every resolved key that changes. There is no full re-render in the preview.
- BR-F9-05: `company update` writes harness.yaml, hscaffold.lock and the store in the working tree, and says the change must reach the project through a pull request. It commits and pushes nothing. With no terminal, or without the person's confirmation, nothing is written.
- Wizard: the company question is unnumbered and asked after the five steps, before the summary, so the S-F1 "Step N of 5" headers are unchanged. The pin is installed when the person confirms the preview and removed if the setup is then cancelled.
- Manifest: `ManagedFile.override` keeps its meaning, the project's own override file. The new `layers` field records the paths and hashes of the company and project overrides, and is left out when None (D47).
- `HarnessConfigFile.load` now returns the resolved configuration. A caller that writes a whole loaded configuration back would copy company values into the project. `company update` uses `write_keys`, and the other callers are not audited by this ticket (a follow-up).
- Files held by other tickets: `check_plan.py` needs a task to own the README of every folder the plan changes (TKT-29, LV-P0-02). So K18 owns `src/hscaffold/model/core/config/README.md` (held by T9.32) and `src/hscaffold/module/setup/README.md` (held by T9.62), and T9.48 waits for those two tickets under the start rule (TKT-16). The other held files stay out of the plan. `src/hscaffold/command/hscaffold.py` (T9.62) needs one added line, `CompanyCommand().register(app)`. `docs/technical/configuration.md` (T9.32) and `src/hscaffold/command/README.md` (T9.62) need their updates. These follow once those tickets are done, or the coordinator adds them to K17 and K18 then.
- Folder limits: `tests/core/config` and `tests/module/setup/generation/step/file` hold five Python files, so the new tests go in sub-folders. `src/hscaffold/command/lifecycle` holds five files, so the roadmap's `command/lifecycle/company.py` becomes `command/lifecycle/company/company.py`.
- The roadmap row names no doctor, generation, manifest, adoption-install, pack-store or model file outside its paths. The plan lists every such file it changes: `module/lifecycle/doctor/`, `module/setup/generation/`, `module/lifecycle/upgrade/render/`, `module/adoption/install/config/`, `extension/registry/source/store/`, and the models under `model/engine/managed/`, `model/extension/registry/source/` and `model/module/`.
- The BR-F3-11 examples that need the personal level (a personal variant, a personal workflow pack, a personal setting) are left to T9.49. The end-to-end sample covers the engine, company and project levels only.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09) | 1 of 1 |
| 3 | [K10](#k10) | 1 of 1 |
| 4 | [K11](#k11), [K13](#k13) | 2 of 2 |
| 5 | [K12](#k12) | 1 of 1 |
| 6 | [K14](#k14) | 1 of 1 |
| 7 | [K15](#k15), [K16](#k16), [K17](#k17) | 3 of 3 |
| 8 | [K18](#k18) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: company reference, company configuration and HarnessConfig.extends models | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests: company pack kind, override layers, company change and extends of the wizard and adopt models | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests: folder digest, company level file and harness.yaml resolution | 🧪 test-writer | none | [K11](#k11), [K12](#k12) |
| 1 | [K04](#k04) Tests: company override layer under the project's overrides | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K05](#k05) Tests: company pins, choice, update and the doctor's newer-version check | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K06](#k06) Tests: company overrides in generation and upgrade, and the end-to-end company sample | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K07](#k07) Tests: the company question of init's wizard and of adopt | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K08](#k08) Tests: the hscaffold company update command | 🧪 test-writer | none | [K17](#k17) |
| 2 | [K09](#k09) Models: CompanyReference, CompanyConfig and HarnessConfig.extends | 🐍 implementer | [K01](#k01) | [K10](#k10), [K11](#k11), [K18](#k18) |
| 3 | [K10](#k10) Models: PackKind.COMPANY, OverrideLayer, report and manifest layers, CompanyChange, wizard and adopt extends | 🐍 implementer | [K02](#k02), [K09](#k09) | [K11](#k11), [K13](#k13), [K14](#k14), [K16](#k16), [K18](#k18) |
| 4 | [K11](#k11) Core: FolderDigest, CompanyLevelFile and the company resolution of HarnessConfigFile | 🐍 implementer | [K03](#k03), [K09](#k09), [K10](#k10) | [K12](#k12), [K14](#k14), [K15](#k15), [K18](#k18) |
| 4 | [K13](#k13) Engine: CompanyOverrideFolder, the company overrides under the project's | 🐍 implementer | [K04](#k04), [K10](#k10) | [K15](#k15), [K18](#k18) |
| 5 | [K12](#k12) Extension: PackStore hashes through FolderDigest | 🐍 implementer | [K03](#k03), [K11](#k11) | [K14](#k14), [K18](#k18) |
| 6 | [K14](#k14) Module: company pins, choice, update and the doctor's company check | 🐍 implementer | [K05](#k05), [K10](#k10), [K11](#k11), [K12](#k12) | [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18) |
| 7 | [K15](#k15) Module: company overrides in generation and upgrade, and the manifest layers | 🐍 implementer | [K06](#k06), [K11](#k11), [K13](#k13), [K14](#k14) | [K18](#k18) |
| 7 | [K16](#k16) Module: the company question of init's wizard and of adopt | 🐍 implementer | [K07](#k07), [K10](#k10), [K14](#k14) | [K18](#k18) |
| 7 | [K17](#k17) Command: CompanyCommand for hscaffold company update | 🐍 implementer | [K08](#k08), [K14](#k14) | [K18](#k18) |
| 8 | [K18](#k18) READMEs of the folders the company level changes | 📝 doc-writer | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: company reference, company configuration and HarnessConfig.extends models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: company pack kind, override layers, company change and extends of the wizard and adopt models"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: folder digest, company level file and harness.yaml resolution"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: company override layer under the project's overrides"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: company pins, choice, update and the doctor's newer-version check"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: company overrides in generation and upgrade, and the end-to-end company sample"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: the company question of init's wizard and of adopt"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests: the hscaffold company update command"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Models: CompanyReference, CompanyConfig and HarnessConfig.extends"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Models: PackKind.COMPANY, OverrideLayer, report and manifest layers, CompanyChange, wizard and adopt extends"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Core: FolderDigest, CompanyLevelFile and the company resolution of HarnessConfigFile"]:::implementer
    K13["K13 · 🐍 implementer<br/>Engine: CompanyOverrideFolder, the company overrides under the project's"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K12["K12 · 🐍 implementer<br/>Extension: PackStore hashes through FolderDigest"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Module: company pins, choice, update and the doctor's company check"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K15["K15 · 🐍 implementer<br/>Module: company overrides in generation and upgrade, and the manifest layers"]:::implementer
    K16["K16 · 🐍 implementer<br/>Module: the company question of init's wizard and of adopt"]:::implementer
    K17["K17 · 🐍 implementer<br/>Command: CompanyCommand for hscaffold company update"]:::implementer
  end
  subgraph W8["Wave 8"]
    direction TB
    K18["K18 · 📝 doc-writer<br/>READMEs of the folders the company level changes"]:::doc_writer
  end
  K01 --> K09
  K02 --> K10
  K09 --> K10
  K03 --> K11
  K09 --> K11
  K10 --> K11
  K04 --> K13
  K10 --> K13
  K03 --> K12
  K11 --> K12
  K05 --> K14
  K10 --> K14
  K11 --> K14
  K12 --> K14
  K06 --> K15
  K11 --> K15
  K13 --> K15
  K14 --> K15
  K07 --> K16
  K10 --> K16
  K14 --> K16
  K08 --> K17
  K14 --> K17
  K09 --> K18
  K10 --> K18
  K11 --> K18
  K12 --> K18
  K13 --> K18
  K14 --> K18
  K15 --> K18
  K16 --> K18
  K17 --> K18
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: company reference, company configuration and HarnessConfig.extends models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/company/test_company.py`
- `tests/model/core/config/company/reference/test_reference.py`
- `tests/model/core/config/harness/config/test_extends.py`

**Done when:** `uv run pytest tests/model/core/config/company tests/model/core/config/harness/config/test_extends.py --collect-only -q` runs, and its only errors are ImportErrors of the modules the interface pins. `uv run ruff check` on the three files passes.

**Brief:**

Write the pytest tests of the three models pinned in the interface, before their code exists. Specifications: REQ-T01-13 criteria 1, 2 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md), BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md), I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- `test_reference.py`, class `TestCompanyReference`: the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). Also: a text `url@version` is split at its LAST `@`, so `git@host:org/repo.git@v1.2.0` keeps `git@host:org/repo.git`. `latest`, `LATEST`, `^1.2.0`, `~1.2`, `>=1.0.0`, `1.x`, `*` and `1.0.0, 2.0.0` are refused with `SECompanyReferenceInvalidVersion`. A text with no `@` is refused with `SECompanyReferenceInvalidText`. An https URL with `user:password@` is refused with `SECompanyReferenceInvalidUrl`. `text` gives back `url@version`.
- `test_company.py`, class `TestCompanyConfig`: the six model tests. Each shared key is accepted. `project`, `team`, `tickets`, `git` and `extends` in `settings` are refused with `SECompanyConfigInvalidSettings`, and the message names the key. This covers BR-F3-11's example: a company configuration that turns the plan approval off is refused, because the plan approval is no key. `locked` paths: a path whose first segment is not shared, an empty segment, or a duplicate is refused with `SECompanyConfigInvalidLocked`. `overrides` that is absolute or has `..` is refused with `SECompanyConfigInvalidOverrides`. `is_locked`: `rules.packs` locks `rules.packs` and `rules.packs.x`, but not `rules` or `rules.packsx`.
- `test_extends.py`, class `TestExtends`: `HarnessConfig` without `extends` dumps exactly as today, so the key is left out (D47). A valid `extends` is kept and `company` gives the `CompanyReference`. A range or `latest` is refused with `SEHarnessConfigInvalidExtends`.

Build the valid `HarnessConfig` data the way `tests/model/core/config/harness/config/test_config.py` does. Follow AGENT.md Tests: one `Test<Subject>` class per file, no `__init__.py`, sentence names, exact exceptions, parametrize. These tests may fail only on the imports of the modules this ticket adds.

Interface (the tests and the code meet on it): Module hscaffold.model.core.config.company.reference.reference
  class CompanyReference(BaseModel)  # model_config = ConfigDict(extra="forbid", frozen=True)
    SEPARATOR: ClassVar[str] = "@"
    LATEST: ClassVar[str] = "latest"
    RANGE_MARKS: ClassVar[Tuple[str, ...]] = ("^", "~", ">", "&lt;", "=", "*", "x", " ", ",")  # a mark anywhere in the version, "x" only as a whole dot-separated part
    CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]] = ("http", "https")
    url: str = Field(description="The Git URL of the company repository.")
    version: str = Field(description="The exact tag of the company configuration.")
    @model_validator(mode="before") validate_text(cls, value: JsonValue) -> JsonValue: a str is split at its LAST "@" into {"url", "version"}; a str with no "@" or an empty side raises SECompanyReferenceInvalidText; a mapping passes unchanged
    @field_validator("url", mode="before") validate_url: stripped non-empty str with no whitespace; an http(s) URL holding user:password@ is refused; else SECompanyReferenceInvalidUrl
    @field_validator("version", mode="before") validate_version: stripped non-empty str, not LATEST in any case, no range mark, full match of PackPin.VERSION_PATTERN (hscaffold.model.extension.registry.source.pin.pin.PackPin); else SECompanyReferenceInvalidVersion
    @property text(self) -> str  # f"{url}@{version}"
Module hscaffold.model.core.config.company.reference.exception  (re-exports in a sorted __all__, from company_reference_exceptions.py)
  class SEInvalidCompanyReferenceException(SEInvalidModelException)
  class SECompanyReferenceInvalidText(SEInvalidCompanyReferenceException)
  class SECompanyReferenceInvalidUrl(SEInvalidCompanyReferenceException)
  class SECompanyReferenceInvalidVersion(SEInvalidCompanyReferenceException)

Module hscaffold.model.core.config.company.company
  class CompanyConfig(BaseModel)  # extra="forbid", frozen=True
    FILE_NAME: ClassVar[str] = "harness.yaml"
    OVERRIDES_FOLDER: ClassVar[str] = "overrides"
    LOCKED_KEY: ClassVar[str] = "locked"
    SHARED_KEYS: ClassVar[Tuple[str, ...]] = ("board", "orchestrator", "packs", "qa", "release", "rules", "specs")
    source: str  # the extends text it was read for; must be a valid CompanyReference text, else SECompanyConfigInvalidSource
    name: str  # the name of its pin in the lock; stripped, non-empty, else SECompanyConfigInvalidName
    settings: Dict[str, JsonValue] = {}  # the shared keys; a mapping whose every key is in SHARED_KEYS, else SECompanyConfigInvalidSettings whose cause names the first refused key ("Invalid key: 'project'." then "Must be one of board, orchestrator, ...")
    locked: List[str] = []  # dotted key paths; each non-empty, no empty segment, first segment in SHARED_KEYS, no duplicate; else SECompanyConfigInvalidLocked
    overrides: Optional[str] = None  # POSIX path relative to the project root of the company's overrides folder in the pack store; not absolute, no ".." segment, else SECompanyConfigInvalidOverrides
    def is_locked(self, key: str) -> bool  # True when key equals a locked path or starts with a locked path followed by "."
Module hscaffold.model.core.config.company.exception  (sorted __all__, from company_config_exceptions.py)
  class SEInvalidCompanyConfigException(SEInvalidModelException)
  class SECompanyConfigInvalidLocked(SEInvalidCompanyConfigException)
  class SECompanyConfigInvalidName(SEInvalidCompanyConfigException)
  class SECompanyConfigInvalidOverrides(SEInvalidCompanyConfigException)
  class SECompanyConfigInvalidSettings(SEInvalidCompanyConfigException)
  class SECompanyConfigInvalidSource(SEInvalidCompanyConfigException)

Module hscaffold.model.core.config.harness.config.config, class HarnessConfig(HarnessSection), gains:
  extends: Optional[str] = Field(default=None, description="The company configuration the project extends, a Git URL at an exact version.")
  @field_validator("extends", mode="before") validate_extends: None stays None; else CompanyReference.model_validate(value).text; a SEInvalidCompanyReferenceException becomes SEHarnessConfigInvalidExtends ("Invalid extends: {value!r}." then "Must be &lt;git-url>@&lt;exact version>, never a range or latest.") raised from it
  @property company(self) -> Optional[CompanyReference]  # None when extends is None
  A None extends is left out when the configuration is dumped, so a harness.yaml without it keeps its bytes (D47).
Module hscaffold.model.core.config.harness.config.exception gains SEHarnessConfigInvalidExtends(SEInvalidHarnessConfigException), defined in harness_config_exceptions.py and re-exported in the sorted __all__.

### <a id="k02"></a>K02: Tests: company pack kind, override layers, company change and extends of the wizard and adopt models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/registry/source/test_enums.py`
- `tests/model/engine/managed/override/layer/test_layer.py`
- `tests/model/engine/managed/override/test_report.py`
- `tests/model/engine/managed/file/test_file.py`
- `tests/model/module/lifecycle/company/change/test_change.py`
- `tests/model/module/setup/wizard/answer/test_answers.py`
- `tests/model/module/adoption/state/test_state.py`

**Done when:** `uv run pytest tests/model/extension/registry/source/test_enums.py tests/model/engine/managed tests/model/module/lifecycle/company tests/model/module/setup/wizard/answer tests/model/module/adoption/state --collect-only -q` runs, and its only errors are ImportErrors of the modules the interface pins. `uv run ruff check` on the seven files passes.

**Brief:**

Write or extend the model tests of the interface. Specifications: E-F3-04, where the lock kind gains `company` (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md). REQ-T01-13 criteria 4, 6 and 7 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md). I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- `test_enums.py`: extend `TestEnums` so `PackKind.COMPANY` is `"company"` and the members stay sorted.
- `layer/test_layer.py`, `TestOverrideLayer`: the six model tests of AGENT.md, plus the path and hash refusals.
- `test_report.py`: extend the existing class. `layers` defaults to `{}` and round-trips. A key of `layers` that is not in `applied` is refused with `SEInvalidOverrideReportException`. A bad value is refused with `SEOverrideReportInvalidLayers`.
- `file/test_file.py`: extend it. `layers` defaults to None and is left out of the dump, so the bytes of an existing manifest entry are unchanged. A list of layers round-trips. A bad value raises `SEManagedFileInvalidLayers`.
- `company/change/test_change.py`, `TestCompanyChange`: the six model tests, and `empty`.
- `test_answers.py` and `test_state.py`: `extends` defaults to None. A valid `url@v1.2.0` is kept. A range or `latest` raises `SEWizardAnswersInvalidExtends` or `SEAdoptStateInvalidExtends`.

AGENT.md Tests rules apply: one `Test<Subject>` class per file, no `__init__.py`. Tests may fail only on the imports of the modules this ticket adds.

Interface (the tests and the code meet on it): hscaffold.model.extension.registry.source.enums.PackKind(StrEnum) gains COMPANY = "company" (members sorted by name: AGENT, CATALOGUE, COMPANY, LANGUAGE, RULE, WORKFLOW; listed under Attributes: "A company configuration that harness.yaml extends.").

Module hscaffold.model.engine.managed.override.layer.layer
  class OverrideLayer(BaseModel)  # extra="forbid", frozen=True
    HASH_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
    path: str  # POSIX path, relative to the scope root, of one override file merged into a target; stripped, non-empty, not absolute, no ".." segment, a backslash read as "/"; else SEOverrideLayerInvalidPath
    hash: str  # sha256 of the override file's bytes, full match of HASH_PATTERN; else SEOverrideLayerInvalidHash
Module hscaffold.model.engine.managed.override.layer.exception  (sorted __all__, from override_layer_exceptions.py)
  class SEInvalidOverrideLayerException(SEInvalidModelException)
  class SEOverrideLayerInvalidHash(SEInvalidOverrideLayerException)
  class SEOverrideLayerInvalidPath(SEInvalidOverrideLayerException)

hscaffold.model.engine.managed.override.report.OverrideReport gains
  layers: Dict[str, List[OverrideLayer]] = Field(default_factory=dict)  # for each target, the override files merged into it in order, the company's first, then the project's
  @field_validator("layers", mode="before") validate_layers: a dict of non-empty str keys to lists of OverrideLayer (or their mappings), else SEOverrideReportInvalidLayers
  validate_paths (model_validator after) also refuses a key of layers that is not in applied, with SEInvalidOverrideReportException
  SEOverrideReportInvalidLayers(SEInvalidOverrideReportException) is defined in override_report_exceptions.py and re-exported by hscaffold.model.engine.managed.override.exception

hscaffold.model.engine.managed.file.file.ManagedFile gains
  layers: Optional[List[OverrideLayer]] = Field(default=None)  # the override files merged into the file with their hashes, company then project; None is left out of the manifest (D47)
  @field_validator("layers", mode="before") validate_layers: None stays None; else a list of OverrideLayer (or their mappings), else SEManagedFileInvalidLayers
  SEManagedFileInvalidLayers is defined in hscaffold/model/engine/managed/file/exception/managed_file_exceptions.py (a subclass of that file's base exception) and re-exported by hscaffold.model.engine.managed.file.exception
  ManifestEntry, a ManagedFile, inherits the field

Module hscaffold.model.module.lifecycle.company.change.change
  class CompanyChange(BaseModel)  # extra="forbid", frozen=True
    source: str  # the company URL; stripped non-empty, else SECompanyChangeInvalidSource
    current: str  # the pinned version; stripped non-empty, else SECompanyChangeInvalidCurrent
    offered: str  # the version offered; stripped non-empty, else SECompanyChangeInvalidOffered
    keys: List[str] = []  # dotted resolved key paths whose value changes, sorted and unique; else SECompanyChangeInvalidKeys
    files: List[str] = []  # POSIX override targets added, changed or removed, sorted and unique; else SECompanyChangeInvalidFiles
    @property empty(self) -> bool  # True when keys and files are both empty
Module hscaffold.model.module.lifecycle.company.change.exception  (sorted __all__, from company_change_exceptions.py)
  class SEInvalidCompanyChangeException(SEInvalidModelException)
  class SECompanyChangeInvalidCurrent(SEInvalidCompanyChangeException)
  class SECompanyChangeInvalidFiles(SEInvalidCompanyChangeException)
  class SECompanyChangeInvalidKeys(SEInvalidCompanyChangeException)
  class SECompanyChangeInvalidOffered(SEInvalidCompanyChangeException)
  class SECompanyChangeInvalidSource(SEInvalidCompanyChangeException)

hscaffold.model.module.setup.wizard.answer.answers.WizardAnswers gains
  extends: Optional[str] = Field(default=None)  # the company configuration chosen, "&lt;git-url>@&lt;version>"; None stays None; else CompanyReference.model_validate(value).text (hscaffold.model.core.config.company.reference.reference), a refusal becoming SEWizardAnswersInvalidExtends
  SEWizardAnswersInvalidExtends is defined in wizard_answers_exceptions.py (subclass of its base) and re-exported by hscaffold.model.module.setup.wizard.answer.exception

hscaffold.model.module.adoption.state.state.AdoptState gains
  extends: Optional[str] = Field(default=None)  # same rule, a refusal becoming SEAdoptStateInvalidExtends
  SEAdoptStateInvalidExtends is defined in adopt_state_exceptions.py (subclass of its base) and re-exported by hscaffold.model.module.adoption.state.exception

### <a id="k03"></a>K03: Tests: folder digest, company level file and harness.yaml resolution

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/core/file/digest/test_digest.py`
- `tests/core/config/company/conftest.py`
- `tests/core/config/company/test_company.py`
- `tests/core/config/file/test_company.py`
- `tests/core/config/file/conftest.py`

**Done when:** `uv run pytest tests/core/file/digest tests/core/config/company tests/core/config/file --collect-only -q` runs, and its only errors are ImportErrors of the modules the interface pins. `uv run ruff check` on the four files passes.

**Brief:**

Write the core tests of the interface. Specifications: REQ-T01-13 criteria 1, 2, 3, 5 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md). E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md). REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

`tests/core/config` holds five Python files already, which is the limit, so the new tests go in the sub-folders `company/` and `file/`.

- `test_digest.py`, `TestFolderDigest`: sorted POSIX files with `.git` left out. A symbolic link raises `SEFolderDigestLinkError` (skip it where links cannot be made). An unreadable file raises `SEFolderDigestReadError`. `hash_of` is the same on every system and equals `PackStore(root).hash_of(folder)` of `hscaffold.extension.registry.source.store.store` for the same folder.
- `conftest.py`: fixtures that write `hscaffold.lock` with a company `PackPin` (use the field patterns of `hscaffold.model.extension.registry.source.pin.pin.PackPin`, signed, hash from `FolderDigest`) and a company folder under `.hscaffold/packs/company/<name>/`, which holds `harness.yaml` and optionally `overrides/`.
- `company/test_company.py`, `TestCompanyLevelFile`:
  - `read` gives the `CompanyConfig`, with `locked` split out and `overrides` set only when the folder exists.
  - It refuses a missing lock or company pin, another source, and another version (`SECompanyLevelPinError`).
  - It refuses an unsigned pin (`SECompanyLevelUnsignedError`).
  - It refuses a changed file in the store (`SECompanyLevelHashError`), and a missing or non-mapping `harness.yaml` (`SECompanyLevelUnreadableError`).
  - A `project` key gives `SECompanyLevelInvalidError`, whose message names the key and the file.
  - `parse` reads a folder with no lock.
- `file/test_company.py`, `TestCompanyResolution`, on `HarnessConfigFile`:
  - Without `extends`, `load` gives exactly today's config (D47).
  - With `extends`, the company's `orchestrator` value applies when the project has none. The project's value wins when both are set: company `max-agents` 6, project 4, the result 4.
  - A project value under a locked path raises `SECompanyLevelLockedKeyError`, whose message names the key and the company source. Use BR-F3-11's example: the company locks `rules.packs` and the project adds a rule pack.
  - A credential in the company settings raises `SECompanyLevelCredentialError`, and its value is never in the message or the logs (use caplog).
  - A range in `extends` raises `SEHarnessConfigInvalidExtends`.
  - A company `rules.packs` that adds a pack is accepted.

Use `tmp_path` and real files, never mocks (AGENT.md Tests). Copy the valid `harness.yaml` data from `tests/core/config/test_harness_config_file.py`. Tests may fail only on the imports of the new modules.

Interface (the tests and the code meet on it): Module hscaffold.core.file.digest.digest
  class FolderDigest
    ALGORITHM: ClassVar[str] = "sha256"
    IGNORED: ClassVar[Tuple[str, ...]] = (".git",)
    def __init__(self, logger: Optional[Logger] = None) -> None
    def files(self, folder: Path) -> List[str]  # sorted POSIX paths of the regular files below folder, none with an IGNORED part; raises SEFolderDigestLinkError for a symbolic link
    def hash_of(self, folder: Path) -> str  # "sha256:" + hex digest; for each file of files() in order it feeds the POSIX path in UTF-8, b"\0", the size in bytes as ASCII decimal, b"\0", then the bytes (the algorithm PackStore.hash_of uses today, so both give the same hash); raises SEFolderDigestReadError when a file cannot be read
Module hscaffold.core.file.digest.exception  (sorted __all__, from folder_digest_errors.py)
  class SEFolderDigestError(SEError)
  class SEFolderDigestLinkError(SEFolderDigestError)
  class SEFolderDigestReadError(SEFolderDigestError)

Module hscaffold.core.config.company.company
  class CompanyLevelFile
    LOCK_FILE: ClassVar[str] = "hscaffold.lock"
    STORE_PARTS: ClassVar[Tuple[str, ...]] = (".hscaffold", "packs", "company")
    def __init__(self, root: Path, digest: Optional[FolderDigest] = None, logger: Optional[Logger] = None) -> None  # attributes root, digest, logger
    def folder(self, name: str) -> Path  # root / ".hscaffold" / "packs" / "company" / name
    def pin(self, reference: CompanyReference) -> PackPin  # reads root/hscaffold.lock as UTF-8 YAML validated by PackLock (hscaffold.model.extension.registry.source.lock.lock) and gives its one pin of kind PackKind.COMPANY; SECompanyLevelPinError when the lock is missing, unreadable or invalid, holds no company pin, or the pin's source differs from reference.url or its version from reference.version (cause names extends and the lock, action "Run hscaffold company update."); SECompanyLevelUnsignedError when pin.signed is False
    def parse(self, folder: Path, source: str, name: str) -> CompanyConfig  # reads folder/harness.yaml (CompanyConfig.FILE_NAME) as a UTF-8 YAML mapping (an empty file is {}), takes CompanyConfig.LOCKED_KEY out as locked, keeps the rest as settings, sets overrides to the POSIX path of folder/overrides relative to root when that folder exists below root, else None; SECompanyLevelUnreadableError when the file is missing, unreadable, not UTF-8, not YAML or no mapping; a SEInvalidCompanyConfigException becomes SECompanyLevelInvalidError whose cause names the file and the model's cause, raised from it
    def read(self, reference: CompanyReference) -> CompanyConfig  # pin(reference), then digest.hash_of(folder(pin.name)) must equal pin.hash, else SECompanyLevelHashError naming the folder and the lock; then parse(folder(pin.name), reference.text, pin.name)
Module hscaffold.core.config.company.exception  (sorted __all__, from company_level_errors.py)
  class SECompanyLevelError(SEError)
  class SECompanyLevelCredentialError(SECompanyLevelError)
  class SECompanyLevelHashError(SECompanyLevelError)
  class SECompanyLevelInvalidError(SECompanyLevelError)
  class SECompanyLevelLockedKeyError(SECompanyLevelError)
  class SECompanyLevelPinError(SECompanyLevelError)
  class SECompanyLevelUnreadableError(SECompanyLevelError)
  class SECompanyLevelUnsignedError(SECompanyLevelError)

Module hscaffold.core.config.file, class HarnessConfigFile (other methods unchanged):
  def load(self, path: Path) -> HarnessConfig  # as today when the parsed data has no "extends" (D47); with "extends": the reference is checked by HarnessConfig's rule (SEHarnessConfigInvalidExtends, its cause naming the path, as for other invalid fields), the company is CompanyLevelFile(path.parent).read(reference), and the result is resolve(data, company); every SECompanyLevelError passes out unchanged
  def resolve(self, data: JsonValue, company: Optional[CompanyConfig]) -> HarnessConfig  # company None: validate(data); else refuses a credential in company.settings with SECompanyLevelCredentialError naming the key and company.source, never the value; refuses each key path of the project's data (every mapping key at every depth, dotted) for which company.is_locked(path) is True with SECompanyLevelLockedKeyError naming the key and company.source; then deep-merges the company's settings under the project's data (the project wins per key at every depth, a list replaced whole) and returns validate(merged)
Used models: CompanyReference (hscaffold.model.core.config.company.reference.reference), CompanyConfig (hscaffold.model.core.config.company.company), PackPin, PackLock, PackKind (hscaffold.model.extension.registry.source...), SEHarnessConfigInvalidExtends (hscaffold.model.core.config.harness.config.exception).

### <a id="k04"></a>K04: Tests: company override layer under the project's overrides

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/engine/managed/override/company/test_company.py`

**Done when:** `uv run pytest tests/engine/managed/override/company --collect-only -q` runs, and its only error is the ImportError of `hscaffold.engine.managed.override.company.company`. `uv run ruff check` on the file passes.

**Brief:**

Write `TestCompanyOverrideFolder` for the engine class of the interface. Specifications: REQ-T01-13 criterion 4 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). BR-F3-11, example "The company's override of the planner, the project's extend override of it" (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md). UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md). I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md).

Cases, with real files under `tmp_path`, written the way `tests/engine/managed/override/override/helpers.py` writes overrides:
- no override at either level: the text is unchanged;
- a company override only: it is applied;
- a project `replace`: it wins whole over the company's;
- a project `extend` with a company override: the project's text is on top of the company's result;
- a project `extend` with no company override: the same as `OverrideFolder` today;
- `report.layers` lists the company layer and then the project layer, with each file's sha256;
- a project `replace` lists only its own layer;
- an invalid override at either level is skipped with a warning;
- orphans are the union of both folders, sorted;
- neutral targets are left as `OverrideFolder` leaves them.

Tests may fail only on the import of the new module.

Interface (the tests and the code meet on it): Module hscaffold.engine.managed.override.company.company
  class CompanyOverrideFolder(OverrideFolder)  # OverrideFolder of hscaffold.engine.managed.override.override
    def __init__(self, root: Path, company_folder: str, folder: Optional[str] = None, comment_styles: Optional[Mapping[str, CommentStyle]] = None, app_config: Optional[AppConfigFile] = None, team_owned: Optional[Iterable[str]] = None, logger: Optional[Logger] = None) -> None
      # company_folder: POSIX path, relative to root, of the company's overrides folder (CompanyConfig.overrides); the project's folder is folder (OverrideFolder.DEFAULT_FOLDER when None)
      # attribute company (OverrideFolder): OverrideFolder(root, folder=company_folder, comment_styles=comment_styles, app_config=app_config, team_owned=team_owned)
    def merge_all(self, rendered: Mapping[str, str]) -> OverrideReport
      # for each target in sorted order, a neutral target (is_neutral) is kept as rendered, as OverrideFolder does; otherwise project = self.read(path), company = self.company.read(path):
      #   neither -> rendered text, not applied
      #   company only -> self.company.merge_override(rendered, company)
      #   project replace -> the project's merge over the rendered text, the company ignored
      #   project extend -> the company's result (or the rendered text when no company override), then the project's extend on top
      # applied lists every target with at least one merged override; layers[target] = [OverrideLayer(path=&lt;folder>/&lt;target>, hash="sha256:" + hex of the override file's bytes)] for each merged override, the company's first, then the project's
      # a SEOverrideInvalid at either level puts the target in skipped with its cause and logs a WARNING, as OverrideFolder.merge_all does
      # orphans = sorted union of self.orphans(rendered) and self.company.orphans(rendered)
Used: OverrideReport (hscaffold.model.engine.managed.override.report) with its new field layers: Dict[str, List[OverrideLayer]]; OverrideLayer (hscaffold.model.engine.managed.override.layer.layer) with path: str and hash: str; OverrideMode (hscaffold.model.engine.managed.override.enums).

### <a id="k05"></a>K05: Tests: company pins, choice, update and the doctor's newer-version check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/company/helpers.py`
- `tests/module/lifecycle/company/conftest.py`
- `tests/module/lifecycle/company/pin/test_pin.py`
- `tests/module/lifecycle/company/choice/test_choice.py`
- `tests/module/lifecycle/company/update/test_update.py`
- `tests/module/lifecycle/company/exception/test_company_errors.py`
- `tests/module/lifecycle/doctor/company/test_company.py`

**Done when:** `uv run pytest tests/module/lifecycle/company tests/module/lifecycle/doctor/company --collect-only -q` runs, and its only errors are ImportErrors of the modules the interface pins. `uv run ruff check` on the seven files passes.

**Brief:**

Write the module tests of the interface. Specifications: REQ-T01-13 criteria 1, 5, 6 and 7 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md). BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md). E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md). REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md). I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations).

`helpers.py` builds a local Git repository holding a company configuration with signed tags: a pack manifest of kind `company`, `harness.yaml`, `overrides/`, and optionally `hscaffold.lock` pinning another pack. Reuse the way the tests of `tests/extension/registry/source/` sign and tag pack repositories; read them first. It also writes a project `harness.yaml` that extends it. Import it by full path (`tests.module.lifecycle.company.helpers`) from the doctor test too.

- `TestCompanyPins`: `missing` and `install` add the company's pins the project lacks. A project pin of the same kind and name is never replaced.
- `TestCompanyChoice`, with a scripted TerminalConsole the way `tests/module/setup/wizard/step/` scripts one:
  - no terminal: None, and nothing is written;
  - "no": None;
  - a URL then a confirmation: the newest fitting signed tag is installed and `extends` gives `url@tag`;
  - a declined preview: discarded, nothing written;
  - a refused source: a warning, then None;
  - `undo` removes the pin and its folder.
- `TestCompanyUpdate`:
  - `newer` returns None when the project is up to date;
  - a newer signed tag whose engine range fits is offered;
  - `changes` lists the changed resolved keys and the added, changed or removed override files;
  - `update` writes nothing until confirmed and writes nothing with no terminal (ExitCode.CANCELLED);
  - once confirmed, the lock holds the new version with `previous` set to the old one, `harness.yaml` holds the new `extends`, and the output says the change goes through a pull request;
  - `update(rollback=True)` goes back to the previous pin;
  - without `extends`, it fails with the not-extended message.
- `test_company_errors.py`: the module's errors exist and subclass `SECompanyError`.
- `TestCompanyVersionCheck`:
  - no `extends` gives `[]`;
  - a newer tag gives one WARN check naming `hscaffold company update`;
  - up to date gives `[]`;
  - an unreachable source gives one WARN check and never raises.

Use real Git and real files, never `unittest.mock` (AGENT.md Tests). Run coroutines through `asyncio.run` (the async-test rule). Skip only where Git or a signing tool is missing, as the existing source tests do. Tests may fail only on the imports of the new modules.

Interface (the tests and the code meet on it): Module hscaffold.module.lifecycle.company.exception  (sorted __all__, from company_errors.py)
  class SECompanyError(SEError)
  class SECompanyNoPreviousError(SECompanyError)  # a rollback with no previous pin
  class SECompanyNotExtendedError(SECompanyError)  # harness.yaml has no extends

Module hscaffold.module.lifecycle.company.pin.pin
  class CompanyPins
    def __init__(self, root: Path, source: Optional[PackSource] = None, locks: Optional[PackLockFile] = None, logger: Optional[Logger] = None) -> None
    def missing(self, company_folder: Path) -> List[PackPin]  # the pins of company_folder/hscaffold.lock (PackLockFile.read(company_folder)) whose kind and name the project's lock (PackSource.pinned()) does not hold, never a PackKind.COMPANY pin; [] when the company has no lock
    async def install(self, company_folder: Path) -> List[PackPin]  # for each missing pin: preview = await PackSource.preview(pin.kind, pin.source, pin.version), then PackSource.install(preview); returns the installed pins; a project pin is never replaced

Module hscaffold.module.lifecycle.company.choice.choice
  class CompanyChoice
    QUESTION: ClassVar[str] = "Does your company have a shared configuration?"
    URL_PROMPT: ClassVar[str] = "Git URL of the shared configuration"
    def __init__(self, root: Path, console: TerminalConsole, source: Optional[PackSource] = None, pins: Optional[CompanyPins] = None, logger: Optional[Logger] = None) -> None
    def extends(self, pin: PackPin) -> str  # CompanyReference(url=pin.source, version=pin.version).text
    def undo(self, pin: PackPin) -> None  # PackSource.remove(PackKind.COMPANY, pin.name), after a cancelled setup
    async def choose(self) -> Optional[PackPin]  # no interactive terminal -> None, nothing written; asks QUESTION (ConfirmPrompt), "no" -> None; asks URL_PROMPT (TextPrompt); preview = await PackSource.preview(PackKind.COMPANY, url, None) (the newest signed tag whose engine range fits); shows its version, licence and file count; asks to confirm; declined -> PackSource.discard(preview), None; confirmed -> pin = PackSource.install(preview), await CompanyPins.install(store folder of the pin), returns pin; a SEPackSourceError is shown as a WARNING line and gives None

Module hscaffold.module.lifecycle.company.update.update
  class CompanyUpdate
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, config_file: Optional[HarnessConfigFile] = None, levels: Optional[CompanyLevelFile] = None, source: Optional[PackSource] = None, pins: Optional[CompanyPins] = None, logger: Optional[Logger] = None) -> None
    def changes(self, preview: PackPreview) -> CompanyChange  # CompanyChange(source, current=pinned version, offered=preview.pin.version, keys=dotted paths whose value differs between HarnessConfigFile.resolve(project data, pinned company) and resolve(project data, CompanyLevelFile.parse(preview.checkout, offered text, name)), files=override targets added, changed or removed between the two overrides folders, compared by FolderDigest)
    async def newer(self) -> Optional[PackPreview]  # SECompanyNotExtendedError without extends; preview of the newest signed tag of the company source whose engine range fits; None (the preview discarded) when its version is the pinned one
    async def update(self, rollback: bool = False) -> ExitCode  # without extends: the error shown, a failure code; rollback: the pin's previous version previewed (SECompanyNoPreviousError shown when none); else newer(), None -> an "up to date" line, ExitCode.SUCCESS, nothing written; shows changes(preview), asks to confirm; no terminal or declined -> preview discarded, nothing written, ExitCode.CANCELLED; confirmed -> PackSource.install(preview) (the lock keeps the old version in pin.previous), await CompanyPins.install(...), HarnessConfigFile.write_keys({"extends": new text}, root / "harness.yaml"), a line saying the change reaches the project through a pull request and naming harness.yaml, hscaffold.lock and the store folder; ExitCode.SUCCESS

Module hscaffold.module.lifecycle.doctor.company.company
  class CompanyVersionCheck
    SUBJECT: ClassVar[str] = "company configuration"
    def __init__(self, root: Path, update: Optional[CompanyUpdate] = None, logger: Optional[Logger] = None) -> None
    async def checks(self, config: HarnessConfig) -> List[DoctorCheck]  # config.company None -> []; a newer version -> one DoctorCheck(section=CheckSection.PROJECT_SCOPE, status=CheckStatus.WARN, subject=SUBJECT, ...) naming the source, the pinned and the newer version and "hscaffold company update"; up to date -> []; a SEPackSourceError or SECompanyError -> one WARN check, never raised
hscaffold.module.lifecycle.doctor.doctor.Doctor gains the constructor parameter company: Optional[CompanyVersionCheck] = None, after withdrawals and before logger, defaulting to CompanyVersionCheck(roots.of(AiToolScope.PROJECT)); diagnose() adds await self.company.checks(config) beside the withdrawal checks; a SECompanyLevelError raised by HarnessConfigFile.load is reported as a refused harness.yaml.
Used: PackSource, PackLockFile, PackStore (hscaffold.extension.registry.source...), PackPin, PackPreview, PackKind.COMPANY (hscaffold.model.extension.registry.source...), CompanyReference, CompanyConfig, CompanyLevelFile.parse/read/pin/folder (hscaffold.core.config.company.company), HarnessConfigFile.read_data/resolve/write_keys (hscaffold.core.config.file), FolderDigest (hscaffold.core.file.digest.digest), CompanyChange (hscaffold.model.module.lifecycle.company.change.change), ExitCode (hscaffold.core.exception.enums).

### <a id="k06"></a>K06: Tests: company overrides in generation and upgrade, and the end-to-end company sample

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/setup/generation/pack/test_set.py`
- `tests/module/setup/generation/step/file/company/test_company.py`
- `tests/module/lifecycle/upgrade/render/test_company.py`
- `tests/e2e/company/conftest.py`
- `tests/e2e/company/test_company.py`

**Done when:** `uv run pytest tests/module/setup/generation/pack/test_set.py tests/module/setup/generation/step/file/company tests/module/lifecycle/upgrade/render/test_company.py tests/e2e/company --collect-only -q` runs, and its only errors are ImportErrors of the modules this ticket adds. `uv run ruff check` on the five files passes.

**Brief:**

~~~~text
Write the wiring tests and the end-to-end sample of REQ-T01-13's Tests section and of TICKET criterion 9. Specifications: REQ-T01-13 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md). UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md). I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- `test_set.py`: extend it. `PackSet.overrides` gives a plain `OverrideFolder` without `extends`, or when the company has no overrides folder, and a `CompanyOverrideFolder` with one.
- `step/file/company/test_company.py`, `TestCompanyLayers`: the managed files of a render carry `layers` (company, then project, with hashes). `override` keeps the project's path only when the project's own override was merged. This sub-folder exists because `tests/module/setup/generation/step/file` holds five files already.
- `upgrade/render/test_company.py`: the same for the upgrade render.
- `tests/e2e/company/`: one local Git repository holds a signed company configuration, and two sample projects extend it. Check that:
  - a company pin and a company override reach both projects;
  - a project key wins over an unlocked company key and is refused on a locked one, the refusal naming the key and the source;
  - a company configuration that turns the plan approval off is refused;
  - `doctor` reports a newer tag, and `company update` takes it after its preview;
  - a project with no `extends` is unchanged.

  Build the signed repository the way `tests/extension/registry/source/` does. Use `tmp_path`. Run coroutines with `asyncio.run`. Tests may fail only on the imports of the new modules.

Interface (the tests and the code meet on it): hscaffold.module.setup.generation.pack.set.PackSet.overrides(self, config: HarnessConfig, root: Path) -> OverrideFolder
  # without config.company: OverrideFolder(root, comment_styles=self._comment_styles(config)), as today
  # with config.company: company = CompanyLevelFile(root).read(config.company); company.overrides None -> the plain OverrideFolder; else CompanyOverrideFolder(root, company_folder=company.overrides, comment_styles=self._comment_styles(config))
  # Raises SEPackSetPackInvalid as today, and the SECompanyLevelError of CompanyLevelFile.read
hscaffold.module.setup.generation.step.file.file (the method that merges the overrides and builds the ManagedFile list) and hscaffold.module.lifecycle.upgrade.render.render (the same step of the upgrade): each ManagedFile(path=..., tool=..., kind=..., template=..., override=..., layers=report.layers.get(path)); override is f"{OverrideFolder.DEFAULT_FOLDER}/{path}" only when the project's own override was merged, that is path in report.applied and either report.layers has no entry for path or one of its layers has that path; else None
Used by the end-to-end tests:
  HarnessConfigFile().load(path: Path) -> HarnessConfig (hscaffold.core.config.file): resolves the company named by extends; SECompanyLevelLockedKeyError (hscaffold.core.config.company.exception) for a project value under a locked key, naming the key and the company source; SECompanyLevelInvalidError for a company key it may not hold
  CompanyOverrideFolder(root: Path, company_folder: str, folder: Optional[str] = None, comment_styles=None, app_config=None, team_owned=None, logger=None) (hscaffold.engine.managed.override.company.company), merge_all(rendered: Mapping[str, str]) -> OverrideReport with layers: Dict[str, List[OverrideLayer]]
  ManagedFile.layers: Optional[List[OverrideLayer]] (hscaffold.model.engine.managed.file.file); OverrideLayer(path: str, hash: str) (hscaffold.model.engine.managed.override.layer.layer)
  CompanyUpdate(root: Path, console: Optional[TerminalConsole] = None, ...).update(rollback: bool = False) -> ExitCode, async; .newer() -> Optional[PackPreview], async (hscaffold.module.lifecycle.company.update.update)
  CompanyVersionCheck(root: Path, update=None, logger=None).checks(config: HarnessConfig) -> List[DoctorCheck], async (hscaffold.module.lifecycle.doctor.company.company)
  CompanyPins(root: Path, ...).install(company_folder: Path) -> List[PackPin], async (hscaffold.module.lifecycle.company.pin.pin)
  PackSource(root).preview(PackKind.COMPANY, source, version) and install(preview) (hscaffold.extension.registry.source.source); PackKind.COMPANY = "company"
~~~~

### <a id="k07"></a>K07: Tests: the company question of init's wizard and of adopt

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/setup/wizard/step/company/test_step.py`
- `tests/module/setup/wizard/wizard/test_company.py`
- `tests/module/adoption/review/step/test_step.py`
- `tests/module/adoption/install/config/test_config.py`
- `tests/module/setup/wizard/step/company/fixed_choice.py`

**Done when:** `uv run pytest tests/module/setup/wizard tests/module/adoption/review/step tests/module/adoption/install/config --collect-only -q` runs, and its only errors are ImportErrors of the modules the interface pins. `uv run ruff check` on the four files passes.

**Brief:**

Write the tests of the wizard and adopt wiring of the interface. Specification: REQ-T01-13 criteria 7 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md), and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- `step/company/test_step.py`, `TestCompanyStep`: the step sets `answers.extends` from a chosen pin and leaves it None when declined. `undo` removes the installed pin.
- `wizard/test_company.py`, `TestCompanyQuestion`:
  - the question comes after the five numbered steps and before the summary;
  - the "Step N of 5" headers are unchanged;
  - `build_config` writes `extends` when set and leaves it out of `harness.yaml` when None;
  - a setup cancelled after the pin was installed removes it, so "Setup cancelled. Nothing was written." stays true.
- `review/step/test_step.py`: extend it. After a review that is not cancelled, `state.extends` is the choice's text. A cancelled review asks nothing.
- `install/config/test_config.py`: extend it. `build(state)` puts `state.extends` into `HarnessConfig.extends`, and None leaves it out.

To test the steps without a network, give them a real `CompanyChoice` subclass written in the test folder that returns a fixed `PackPin`. Script the console the way the existing wizard tests do. Use no `unittest.mock`. Tests may fail only on the imports of the new modules.

Interface (the tests and the code meet on it): Module hscaffold.module.setup.wizard.step.company.company
  class CompanyStep  # not a WizardStep: it has no number, so the "Step N of 5" headers stay
    TITLE: ClassVar[str] = "Shared configuration"
    def __init__(self, console: TerminalConsole, folder: Path, choice: Optional[CompanyChoice] = None, logger: Optional[Logger] = None) -> None  # choice defaults to CompanyChoice(folder, console); attribute pin: Optional[PackPin] = None
    def undo(self) -> None  # after a cancelled setup, choice.undo(self.pin) when a pin was installed, then pin = None; nothing otherwise
    async def choose(self, answers: WizardAnswers) -> WizardAnswers  # writes its TITLE header, pin = await choice.choose(); returns answers.model_copy(update={"extends": choice.extends(pin)}) when a pin was chosen, else answers unchanged
hscaffold.module.setup.wizard.wizard.SetupWizard: the constructor gains company: Optional[CompanyStep] = None before logger (default CompanyStep(self.console, self.folder)); the flow asks it after the five numbered steps and before the summary (run with asyncio.run where the flow is synchronous); on a cancellation after it, company.undo() is called before CANCELLED_LINE; build_config(answers) sets extends=answers.extends (left out of harness.yaml when None)
hscaffold.module.adoption.review.step.step.ReviewStep.perform(): after a review that is not cancelled, pin = await CompanyChoice(self.state.root, self.console).choose() and self.state.extends = CompanyChoice.extends(pin) when a pin was chosen; a cancelled review asks nothing
hscaffold.module.adoption.install.config.config (its build(self, state: AdoptState) -> HarnessConfig): the HarnessConfig gets extends=state.extends
Used: CompanyChoice(root: Path, console: TerminalConsole, source=None, pins=None, logger=None) with async choose() -> Optional[PackPin], extends(pin: PackPin) -> str, undo(pin: PackPin) -> None (hscaffold.module.lifecycle.company.choice.choice); WizardAnswers.extends: Optional[str] and AdoptState.extends: Optional[str]; HarnessConfig.extends: Optional[str].

### <a id="k08"></a>K08: Tests: the hscaffold company update command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/command/lifecycle/company/test_company.py`

**Done when:** `uv run pytest tests/command/lifecycle/company --collect-only -q` runs, and its only error is the ImportError of `hscaffold.command.lifecycle.company.company`. `uv run ruff check` on the file passes.

**Brief:**

Write `TestCompanyCommand` for the command class of the interface. Specification: REQ-T01-13 criterion 6 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md) and BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md).

Build a `typer.Typer()` app, call `CompanyCommand().register(app)`, and run it with `typer.testing.CliRunner` in a `tmp_path` project, the way `tests/command/lifecycle/test_own.py` tests a lifecycle command. Check that:
- `company update --help` lists `--rollback`;
- `company update` in a project without `extends` leaves with a failure code and writes nothing;
- with no terminal, nothing is written.

Registration in `src/hscaffold/command/hscaffold.py` is not part of this ticket, because T9.62 holds that file. Tests may fail only on the import of the new module.

Interface (the tests and the code meet on it): Module hscaffold.command.lifecycle.company.company
  class CompanyCommand(LifecycleCommand)  # LifecycleCommand of hscaffold.command.lifecycle.lifecycle; holds no logic
    NAME: ClassVar[str] = "company"
    HELP: ClassVar[str] = "Manage the company configuration that harness.yaml extends."
    UPDATE_HELP: ClassVar[str] = "Show the newer company configuration and take it once you confirm."
    ROLLBACK_HELP: ClassVar[str] = "Go back to the previous pin of the company configuration."
    def __init__(self, logger: Optional[Logger] = None) -> None
    def callback(self) -> Callable[..., None]  # the bound update method
    def register(self, app: typer.Typer) -> None  # adds a Typer group NAME with help HELP, holding the sub-command "update" (help UPDATE_HELP), as WorkflowCommand.register (hscaffold.command.workflow) adds its group
    def update(self, ctx: typer.Context, rollback: Annotated[bool, typer.Option("--rollback", help=CompanyCommand.ROLLBACK_HELP)] = False) -> None  # code = asyncio.run(CompanyUpdate(self._roots().project).update(rollback)); self._leave(ctx, code)
Used: CompanyUpdate(root: Path, console: Optional[TerminalConsole] = None, ...) with async update(rollback: bool = False) -> ExitCode (hscaffold.module.lifecycle.company.update.update).

### <a id="k09"></a>K09: Models: CompanyReference, CompanyConfig and HarnessConfig.extends

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K11](#k11), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/company/__init__.py`
- `src/hscaffold/model/core/config/company/company.py`
- `src/hscaffold/model/core/config/company/exception/__init__.py`
- `src/hscaffold/model/core/config/company/exception/company_config_exceptions.py`
- `src/hscaffold/model/core/config/company/reference/__init__.py`
- `src/hscaffold/model/core/config/company/reference/reference.py`
- `src/hscaffold/model/core/config/company/reference/exception/__init__.py`
- `src/hscaffold/model/core/config/company/reference/exception/company_reference_exceptions.py`
- `src/hscaffold/model/core/config/harness/config/config.py`
- `src/hscaffold/model/core/config/harness/config/exception/__init__.py`
- `src/hscaffold/model/core/config/harness/config/exception/harness_config_exceptions.py`
- `tests/model/core/config/harness/config/test_config.py`

**Done when:** `uv run pytest tests/model/core/config -n 2` and `uv run pytest tests/core/config -n 2` pass, and so does `uv run pytest tests/convention -n 2`. `uv run ruff check src/hscaffold/model/core/config` and `uv run mypy src/hscaffold/model/core/config` pass.

**Brief:**

Implement the models of the interface so K01's tests pass. Specifications: REQ-T01-13 criteria 1, 2 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md). I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).

Follow AGENT.md's Pydantic models section:
- every field has `Field(description=...)` and a `validate_<field>` validator, `mode="before"`, with no `@classmethod`;
- `extra="forbid"` and `frozen=True`;
- models never log;
- exceptions are grouped in `<model>_exceptions.py`, the base class first, and re-exported by a sorted `__all__`;
- messages follow the Messages section: `Invalid <field>: {value!r}.` then `Must ...`.

Reuse `PackPin.VERSION_PATTERN`. Model on `PackIndexConfig` (`hscaffold.model.core.config.harness.pack.index.index`) to refuse credentials in a URL.

Place `extends` in `HarnessConfig` so a None value is left out of the dump the way the other Optional sections are, which keeps the bytes of existing files. Check that the `HarnessConfigFile.dump` tests still pass.

The list of shared keys is a ClassVar, because `src/hscaffold/conf/app.yaml` is held by T9.32 and T9.62. Write a `Notes:` bullet saying so. Do not edit `src/hscaffold/model/core/config/README.md`: K18 updates it.

Interface (the tests and the code meet on it): Module hscaffold.model.core.config.company.reference.reference
  class CompanyReference(BaseModel)  # model_config = ConfigDict(extra="forbid", frozen=True)
    SEPARATOR: ClassVar[str] = "@"
    LATEST: ClassVar[str] = "latest"
    RANGE_MARKS: ClassVar[Tuple[str, ...]] = ("^", "~", ">", "&lt;", "=", "*", "x", " ", ",")  # a mark anywhere in the version, "x" only as a whole dot-separated part
    CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]] = ("http", "https")
    url: str = Field(description="The Git URL of the company repository.")
    version: str = Field(description="The exact tag of the company configuration.")
    @model_validator(mode="before") validate_text(cls, value: JsonValue) -> JsonValue: a str is split at its LAST "@" into {"url", "version"}; a str with no "@" or an empty side raises SECompanyReferenceInvalidText; a mapping passes unchanged
    @field_validator("url", mode="before") validate_url: stripped non-empty str with no whitespace; an http(s) URL holding user:password@ is refused; else SECompanyReferenceInvalidUrl
    @field_validator("version", mode="before") validate_version: stripped non-empty str, not LATEST in any case, no range mark, full match of PackPin.VERSION_PATTERN (hscaffold.model.extension.registry.source.pin.pin.PackPin); else SECompanyReferenceInvalidVersion
    @property text(self) -> str  # f"{url}@{version}"
Module hscaffold.model.core.config.company.reference.exception  (re-exports in a sorted __all__, from company_reference_exceptions.py)
  class SEInvalidCompanyReferenceException(SEInvalidModelException)
  class SECompanyReferenceInvalidText(SEInvalidCompanyReferenceException)
  class SECompanyReferenceInvalidUrl(SEInvalidCompanyReferenceException)
  class SECompanyReferenceInvalidVersion(SEInvalidCompanyReferenceException)

Module hscaffold.model.core.config.company.company
  class CompanyConfig(BaseModel)  # extra="forbid", frozen=True
    FILE_NAME: ClassVar[str] = "harness.yaml"
    OVERRIDES_FOLDER: ClassVar[str] = "overrides"
    LOCKED_KEY: ClassVar[str] = "locked"
    SHARED_KEYS: ClassVar[Tuple[str, ...]] = ("board", "orchestrator", "packs", "qa", "release", "rules", "specs")
    source: str  # the extends text it was read for; must be a valid CompanyReference text, else SECompanyConfigInvalidSource
    name: str  # the name of its pin in the lock; stripped, non-empty, else SECompanyConfigInvalidName
    settings: Dict[str, JsonValue] = {}  # the shared keys; a mapping whose every key is in SHARED_KEYS, else SECompanyConfigInvalidSettings whose cause names the first refused key ("Invalid key: 'project'." then "Must be one of board, orchestrator, ...")
    locked: List[str] = []  # dotted key paths; each non-empty, no empty segment, first segment in SHARED_KEYS, no duplicate; else SECompanyConfigInvalidLocked
    overrides: Optional[str] = None  # POSIX path relative to the project root of the company's overrides folder in the pack store; not absolute, no ".." segment, else SECompanyConfigInvalidOverrides
    def is_locked(self, key: str) -> bool  # True when key equals a locked path or starts with a locked path followed by "."
Module hscaffold.model.core.config.company.exception  (sorted __all__, from company_config_exceptions.py)
  class SEInvalidCompanyConfigException(SEInvalidModelException)
  class SECompanyConfigInvalidLocked(SEInvalidCompanyConfigException)
  class SECompanyConfigInvalidName(SEInvalidCompanyConfigException)
  class SECompanyConfigInvalidOverrides(SEInvalidCompanyConfigException)
  class SECompanyConfigInvalidSettings(SEInvalidCompanyConfigException)
  class SECompanyConfigInvalidSource(SEInvalidCompanyConfigException)

Module hscaffold.model.core.config.harness.config.config, class HarnessConfig(HarnessSection), gains:
  extends: Optional[str] = Field(default=None, description="The company configuration the project extends, a Git URL at an exact version.")
  @field_validator("extends", mode="before") validate_extends: None stays None; else CompanyReference.model_validate(value).text; a SEInvalidCompanyReferenceException becomes SEHarnessConfigInvalidExtends ("Invalid extends: {value!r}." then "Must be &lt;git-url>@&lt;exact version>, never a range or latest.") raised from it
  @property company(self) -> Optional[CompanyReference]  # None when extends is None
  A None extends is left out when the configuration is dumped, so a harness.yaml without it keeps its bytes (D47).
Module hscaffold.model.core.config.harness.config.exception gains SEHarnessConfigInvalidExtends(SEInvalidHarnessConfigException), defined in harness_config_exceptions.py and re-exported in the sorted __all__.

### <a id="k10"></a>K10: Models: PackKind.COMPANY, OverrideLayer, report and manifest layers, CompanyChange, wizard and adopt extends

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K09](#k09) | [K11](#k11), [K13](#k13), [K14](#k14), [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/registry/source/enums.py`
- `src/hscaffold/model/engine/managed/override/layer/__init__.py`
- `src/hscaffold/model/engine/managed/override/layer/layer.py`
- `src/hscaffold/model/engine/managed/override/layer/exception/__init__.py`
- `src/hscaffold/model/engine/managed/override/layer/exception/override_layer_exceptions.py`
- `src/hscaffold/model/engine/managed/override/report.py`
- `src/hscaffold/model/engine/managed/override/exception/__init__.py`
- `src/hscaffold/model/engine/managed/override/exception/override_report_exceptions.py`
- `src/hscaffold/model/engine/managed/file/file.py`
- `src/hscaffold/model/engine/managed/file/exception/__init__.py`
- `src/hscaffold/model/engine/managed/file/exception/managed_file_exceptions.py`
- `src/hscaffold/model/module/lifecycle/company/__init__.py`
- `src/hscaffold/model/module/lifecycle/company/change/__init__.py`
- `src/hscaffold/model/module/lifecycle/company/change/change.py`
- `src/hscaffold/model/module/lifecycle/company/change/exception/__init__.py`
- `src/hscaffold/model/module/lifecycle/company/change/exception/company_change_exceptions.py`
- `src/hscaffold/model/module/setup/wizard/answer/answers.py`
- `src/hscaffold/model/module/setup/wizard/answer/exception/__init__.py`
- `src/hscaffold/model/module/setup/wizard/answer/exception/wizard_answers_exceptions.py`
- `src/hscaffold/model/module/adoption/state/state.py`
- `src/hscaffold/model/module/adoption/state/exception/__init__.py`
- `src/hscaffold/model/module/adoption/state/exception/adopt_state_exceptions.py`

**Done when:** `uv run pytest tests/model -n 2` and `uv run pytest tests/extension/registry tests/engine/managed tests/engine/orchestrator/run/journal -n 2` pass, and so does `uv run pytest tests/convention -n 2`. `uv run ruff check src/hscaffold/model` and `uv run mypy src/hscaffold/model` pass.

**Brief:**

Implement the models of the interface so K02's tests pass. Specifications: E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md). REQ-T01-13 criteria 4, 6 and 7 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md). I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Follow AGENT.md's Pydantic models and Exceptions sections. `layers` of `ManagedFile` is left out of the manifest when None, the way `keys` is, so existing manifests keep their bytes.

Adding `PackKind.COMPANY` may reach code that maps every kind. One example is `StepShapingBuilder.PACK_KINDS` (`hscaffold.engine.orchestrator.run.journal.shaping.shaping`), where `pack_input` returns None for a kind it does not map. Run the suites below. If a file outside this task must change, report it in `blocked_by` (TKT-19) instead of editing it. The READMEs of these folders are K18's: do not edit them.

Interface (the tests and the code meet on it): hscaffold.model.extension.registry.source.enums.PackKind(StrEnum) gains COMPANY = "company" (members sorted by name: AGENT, CATALOGUE, COMPANY, LANGUAGE, RULE, WORKFLOW; listed under Attributes: "A company configuration that harness.yaml extends.").

Module hscaffold.model.engine.managed.override.layer.layer
  class OverrideLayer(BaseModel)  # extra="forbid", frozen=True
    HASH_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
    path: str  # POSIX path, relative to the scope root, of one override file merged into a target; stripped, non-empty, not absolute, no ".." segment, a backslash read as "/"; else SEOverrideLayerInvalidPath
    hash: str  # sha256 of the override file's bytes, full match of HASH_PATTERN; else SEOverrideLayerInvalidHash
Module hscaffold.model.engine.managed.override.layer.exception  (sorted __all__, from override_layer_exceptions.py)
  class SEInvalidOverrideLayerException(SEInvalidModelException)
  class SEOverrideLayerInvalidHash(SEInvalidOverrideLayerException)
  class SEOverrideLayerInvalidPath(SEInvalidOverrideLayerException)

hscaffold.model.engine.managed.override.report.OverrideReport gains
  layers: Dict[str, List[OverrideLayer]] = Field(default_factory=dict)  # for each target, the override files merged into it in order, the company's first, then the project's
  @field_validator("layers", mode="before") validate_layers: a dict of non-empty str keys to lists of OverrideLayer (or their mappings), else SEOverrideReportInvalidLayers
  validate_paths (model_validator after) also refuses a key of layers that is not in applied, with SEInvalidOverrideReportException
  SEOverrideReportInvalidLayers(SEInvalidOverrideReportException) is defined in override_report_exceptions.py and re-exported by hscaffold.model.engine.managed.override.exception

hscaffold.model.engine.managed.file.file.ManagedFile gains
  layers: Optional[List[OverrideLayer]] = Field(default=None)  # the override files merged into the file with their hashes, company then project; None is left out of the manifest (D47)
  @field_validator("layers", mode="before") validate_layers: None stays None; else a list of OverrideLayer (or their mappings), else SEManagedFileInvalidLayers
  SEManagedFileInvalidLayers is defined in hscaffold/model/engine/managed/file/exception/managed_file_exceptions.py (a subclass of that file's base exception) and re-exported by hscaffold.model.engine.managed.file.exception
  ManifestEntry, a ManagedFile, inherits the field

Module hscaffold.model.module.lifecycle.company.change.change
  class CompanyChange(BaseModel)  # extra="forbid", frozen=True
    source: str  # the company URL; stripped non-empty, else SECompanyChangeInvalidSource
    current: str  # the pinned version; stripped non-empty, else SECompanyChangeInvalidCurrent
    offered: str  # the version offered; stripped non-empty, else SECompanyChangeInvalidOffered
    keys: List[str] = []  # dotted resolved key paths whose value changes, sorted and unique; else SECompanyChangeInvalidKeys
    files: List[str] = []  # POSIX override targets added, changed or removed, sorted and unique; else SECompanyChangeInvalidFiles
    @property empty(self) -> bool  # True when keys and files are both empty
Module hscaffold.model.module.lifecycle.company.change.exception  (sorted __all__, from company_change_exceptions.py)
  class SEInvalidCompanyChangeException(SEInvalidModelException)
  class SECompanyChangeInvalidCurrent(SEInvalidCompanyChangeException)
  class SECompanyChangeInvalidFiles(SEInvalidCompanyChangeException)
  class SECompanyChangeInvalidKeys(SEInvalidCompanyChangeException)
  class SECompanyChangeInvalidOffered(SEInvalidCompanyChangeException)
  class SECompanyChangeInvalidSource(SEInvalidCompanyChangeException)

hscaffold.model.module.setup.wizard.answer.answers.WizardAnswers gains
  extends: Optional[str] = Field(default=None)  # the company configuration chosen, "&lt;git-url>@&lt;version>"; None stays None; else CompanyReference.model_validate(value).text (hscaffold.model.core.config.company.reference.reference), a refusal becoming SEWizardAnswersInvalidExtends
  SEWizardAnswersInvalidExtends is defined in wizard_answers_exceptions.py (subclass of its base) and re-exported by hscaffold.model.module.setup.wizard.answer.exception

hscaffold.model.module.adoption.state.state.AdoptState gains
  extends: Optional[str] = Field(default=None)  # same rule, a refusal becoming SEAdoptStateInvalidExtends
  SEAdoptStateInvalidExtends is defined in adopt_state_exceptions.py (subclass of its base) and re-exported by hscaffold.model.module.adoption.state.exception

### <a id="k11"></a>K11: Core: FolderDigest, CompanyLevelFile and the company resolution of HarnessConfigFile

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K09](#k09), [K10](#k10) | [K12](#k12), [K14](#k14), [K15](#k15), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/file/digest/__init__.py`
- `src/hscaffold/core/file/digest/digest.py`
- `src/hscaffold/core/file/digest/exception/__init__.py`
- `src/hscaffold/core/file/digest/exception/folder_digest_errors.py`
- `src/hscaffold/core/config/company/__init__.py`
- `src/hscaffold/core/config/company/company.py`
- `src/hscaffold/core/config/company/exception/__init__.py`
- `src/hscaffold/core/config/company/exception/company_level_errors.py`
- `src/hscaffold/core/config/file.py`

**Done when:** `uv run pytest tests/core -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/core` and `uv run mypy src/hscaffold/core` pass.

**Brief:**

Implement the core classes of the interface so K03's tests pass. With them, every command that reads `harness.yaml` resolves the company level. Specifications: REQ-T01-13 criteria 1, 2, 3, 5 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md). E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md). REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md). D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- **Layers (D54):** core never imports `extension`. So `CompanyLevelFile` reads `hscaffold.lock` through the `PackLock` model itself, and hashes the store folder with `FolderDigest`. `FolderDigest` must reproduce `PackStore.hash_of` (`src/hscaffold/extension/registry/source/store/store.py`) byte for byte. K12 then makes `PackStore` delegate to it.
- **Merging:** reuse `HarnessConfigFile`'s own helpers: `_find_credential` for the company's credentials, and `_merge` or a deep merge of its own for the merge.
- **Logging:** no value, YAML text or credential is ever logged, only paths, key names and type names. Log at ERROR before each raise. Follow AGENT.md Logging and Messages.
- **No extends:** `load` must give exactly today's result (D47). The existing `tests/core/config` suites stay green.
- **Notes:** in the class docstrings, a `Notes:` bullet says that a caller that writes a whole loaded configuration back would copy the company's keys into the project, and that `write_keys` is the way to change one key.

Interface (the tests and the code meet on it): Module hscaffold.core.file.digest.digest
  class FolderDigest
    ALGORITHM: ClassVar[str] = "sha256"
    IGNORED: ClassVar[Tuple[str, ...]] = (".git",)
    def __init__(self, logger: Optional[Logger] = None) -> None
    def files(self, folder: Path) -> List[str]  # sorted POSIX paths of the regular files below folder, none with an IGNORED part; raises SEFolderDigestLinkError for a symbolic link
    def hash_of(self, folder: Path) -> str  # "sha256:" + hex digest; for each file of files() in order it feeds the POSIX path in UTF-8, b"\0", the size in bytes as ASCII decimal, b"\0", then the bytes (the algorithm PackStore.hash_of uses today, so both give the same hash); raises SEFolderDigestReadError when a file cannot be read
Module hscaffold.core.file.digest.exception  (sorted __all__, from folder_digest_errors.py)
  class SEFolderDigestError(SEError)
  class SEFolderDigestLinkError(SEFolderDigestError)
  class SEFolderDigestReadError(SEFolderDigestError)

Module hscaffold.core.config.company.company
  class CompanyLevelFile
    LOCK_FILE: ClassVar[str] = "hscaffold.lock"
    STORE_PARTS: ClassVar[Tuple[str, ...]] = (".hscaffold", "packs", "company")
    def __init__(self, root: Path, digest: Optional[FolderDigest] = None, logger: Optional[Logger] = None) -> None  # attributes root, digest, logger
    def folder(self, name: str) -> Path  # root / ".hscaffold" / "packs" / "company" / name
    def pin(self, reference: CompanyReference) -> PackPin  # reads root/hscaffold.lock as UTF-8 YAML validated by PackLock (hscaffold.model.extension.registry.source.lock.lock) and gives its one pin of kind PackKind.COMPANY; SECompanyLevelPinError when the lock is missing, unreadable or invalid, holds no company pin, or the pin's source differs from reference.url or its version from reference.version (cause names extends and the lock, action "Run hscaffold company update."); SECompanyLevelUnsignedError when pin.signed is False
    def parse(self, folder: Path, source: str, name: str) -> CompanyConfig  # reads folder/harness.yaml (CompanyConfig.FILE_NAME) as a UTF-8 YAML mapping (an empty file is {}), takes CompanyConfig.LOCKED_KEY out as locked, keeps the rest as settings, sets overrides to the POSIX path of folder/overrides relative to root when that folder exists below root, else None; SECompanyLevelUnreadableError when the file is missing, unreadable, not UTF-8, not YAML or no mapping; a SEInvalidCompanyConfigException becomes SECompanyLevelInvalidError whose cause names the file and the model's cause, raised from it
    def read(self, reference: CompanyReference) -> CompanyConfig  # pin(reference), then digest.hash_of(folder(pin.name)) must equal pin.hash, else SECompanyLevelHashError naming the folder and the lock; then parse(folder(pin.name), reference.text, pin.name)
Module hscaffold.core.config.company.exception  (sorted __all__, from company_level_errors.py)
  class SECompanyLevelError(SEError)
  class SECompanyLevelCredentialError(SECompanyLevelError)
  class SECompanyLevelHashError(SECompanyLevelError)
  class SECompanyLevelInvalidError(SECompanyLevelError)
  class SECompanyLevelLockedKeyError(SECompanyLevelError)
  class SECompanyLevelPinError(SECompanyLevelError)
  class SECompanyLevelUnreadableError(SECompanyLevelError)
  class SECompanyLevelUnsignedError(SECompanyLevelError)

Module hscaffold.core.config.file, class HarnessConfigFile (other methods unchanged):
  def load(self, path: Path) -> HarnessConfig  # as today when the parsed data has no "extends" (D47); with "extends": the reference is checked by HarnessConfig's rule (SEHarnessConfigInvalidExtends, its cause naming the path, as for other invalid fields), the company is CompanyLevelFile(path.parent).read(reference), and the result is resolve(data, company); every SECompanyLevelError passes out unchanged
  def resolve(self, data: JsonValue, company: Optional[CompanyConfig]) -> HarnessConfig  # company None: validate(data); else refuses a credential in company.settings with SECompanyLevelCredentialError naming the key and company.source, never the value; refuses each key path of the project's data (every mapping key at every depth, dotted) for which company.is_locked(path) is True with SECompanyLevelLockedKeyError naming the key and company.source; then deep-merges the company's settings under the project's data (the project wins per key at every depth, a list replaced whole) and returns validate(merged)
Used models: CompanyReference (hscaffold.model.core.config.company.reference.reference), CompanyConfig (hscaffold.model.core.config.company.company), PackPin, PackLock, PackKind (hscaffold.model.extension.registry.source...), SEHarnessConfigInvalidExtends (hscaffold.model.core.config.harness.config.exception).

### <a id="k13"></a>K13: Engine: CompanyOverrideFolder, the company overrides under the project's

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K10](#k10) | [K15](#k15), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/override/company/__init__.py`
- `src/hscaffold/engine/managed/override/company/company.py`

**Done when:** `uv run pytest tests/engine/managed/override -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/engine/managed/override` and `uv run mypy src/hscaffold/engine/managed/override` pass.

**Brief:**

Implement `CompanyOverrideFolder` so K04's tests pass. Specifications: REQ-T01-13 criterion 4 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md). UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md). I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md).

- Subclass `OverrideFolder`, store your own logger (AGENT.md Loggers) and reuse its `read`, `merge_override`, `is_neutral` and `orphans`. Hash each merged override file's bytes with sha256.
- `override.py` itself does not change.
- Log at INFO what was merged, as `OverrideFolder.merge_all` does.

Interface (the tests and the code meet on it): Module hscaffold.engine.managed.override.company.company
  class CompanyOverrideFolder(OverrideFolder)  # OverrideFolder of hscaffold.engine.managed.override.override
    def __init__(self, root: Path, company_folder: str, folder: Optional[str] = None, comment_styles: Optional[Mapping[str, CommentStyle]] = None, app_config: Optional[AppConfigFile] = None, team_owned: Optional[Iterable[str]] = None, logger: Optional[Logger] = None) -> None
      # company_folder: POSIX path, relative to root, of the company's overrides folder (CompanyConfig.overrides); the project's folder is folder (OverrideFolder.DEFAULT_FOLDER when None)
      # attribute company (OverrideFolder): OverrideFolder(root, folder=company_folder, comment_styles=comment_styles, app_config=app_config, team_owned=team_owned)
    def merge_all(self, rendered: Mapping[str, str]) -> OverrideReport
      # for each target in sorted order, a neutral target (is_neutral) is kept as rendered, as OverrideFolder does; otherwise project = self.read(path), company = self.company.read(path):
      #   neither -> rendered text, not applied
      #   company only -> self.company.merge_override(rendered, company)
      #   project replace -> the project's merge over the rendered text, the company ignored
      #   project extend -> the company's result (or the rendered text when no company override), then the project's extend on top
      # applied lists every target with at least one merged override; layers[target] = [OverrideLayer(path=&lt;folder>/&lt;target>, hash="sha256:" + hex of the override file's bytes)] for each merged override, the company's first, then the project's
      # a SEOverrideInvalid at either level puts the target in skipped with its cause and logs a WARNING, as OverrideFolder.merge_all does
      # orphans = sorted union of self.orphans(rendered) and self.company.orphans(rendered)
Used: OverrideReport (hscaffold.model.engine.managed.override.report) with its new field layers: Dict[str, List[OverrideLayer]]; OverrideLayer (hscaffold.model.engine.managed.override.layer.layer) with path: str and hash: str; OverrideMode (hscaffold.model.engine.managed.override.enums).

### <a id="k12"></a>K12: Extension: PackStore hashes through FolderDigest

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K03](#k03), [K11](#k11) | [K14](#k14), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/registry/source/store/store.py`

**Done when:** `uv run pytest tests/extension/registry/source -n 2` passes, `tests/extension/registry/source/store/test_digest.py` included. `uv run pytest tests/core/file/digest -n 2` passes, including the equality test. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/registry` and `uv run mypy src/hscaffold/extension/registry` pass.

**Brief:**

Make `PackStore.files` and `PackStore.hash_of` delegate to `FolderDigest` (`hscaffold.core.file.digest.digest`), so the store and the company level hash a folder with one algorithm. AGENT.md: "similar logic is written once". Specifications: REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md) and REQ-T01-13 criterion 1 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md).

- Keep every public signature and exception of `PackStore`. A `SEFolderDigestLinkError` or `SEFolderDigestReadError` becomes the `SEPackSourceReadError` it raises today, with the same message, raised from the core error.
- Keep `IGNORED` and `ALGORITHM` as ClassVars equal to `FolderDigest`'s.
- Only this file changes. If another file must change, report it in `blocked_by`.

Interface (the tests and the code meet on it): hscaffold.extension.registry.source.store.store.PackStore keeps its signatures: __init__(self, root: Path, logger: Optional[Logger] = None) -> None gains the attribute digest (FolderDigest) built inside; files(self, folder: Path) -> List[str] returns FolderDigest.files(folder); hash_of(self, folder: Path) -> str returns FolderDigest.hash_of(folder); both raise SEPackSourceReadError (hscaffold.extension.registry.source.exception), with today's messages, from SEFolderDigestLinkError or SEFolderDigestReadError (hscaffold.core.file.digest.exception). FolderDigest(logger: Optional[Logger] = None) of hscaffold.core.file.digest.digest has files(folder: Path) -> List[str] and hash_of(folder: Path) -> str.

### <a id="k14"></a>K14: Module: company pins, choice, update and the doctor's company check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K05](#k05), [K10](#k10), [K11](#k11), [K12](#k12) | [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/company/__init__.py`
- `src/hscaffold/module/lifecycle/company/exception/__init__.py`
- `src/hscaffold/module/lifecycle/company/exception/company_errors.py`
- `src/hscaffold/module/lifecycle/company/pin/__init__.py`
- `src/hscaffold/module/lifecycle/company/pin/pin.py`
- `src/hscaffold/module/lifecycle/company/choice/__init__.py`
- `src/hscaffold/module/lifecycle/company/choice/choice.py`
- `src/hscaffold/module/lifecycle/company/update/__init__.py`
- `src/hscaffold/module/lifecycle/company/update/update.py`
- `src/hscaffold/module/lifecycle/doctor/company/__init__.py`
- `src/hscaffold/module/lifecycle/doctor/company/company.py`
- `src/hscaffold/module/lifecycle/doctor/doctor.py`

**Done when:** `uv run pytest tests/module/lifecycle -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/lifecycle` and `uv run mypy src/hscaffold/module/lifecycle` pass.

**Brief:**

Implement the company module and the doctor's newer-version check so K05's tests pass. Specifications: REQ-T01-13 criteria 3, 6 and 7 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md). BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md). E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md). REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md). I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations).

- **Pack sources:** use `PackSource.preview`, `install`, `discard` and `remove` as they are. `install` already records `previous`. Model the doctor check on `PackWithdrawalCheck` (`src/hscaffold/module/lifecycle/doctor/withdrawal/withdrawal.py`).
- **Prompts:** use `ConfirmPrompt` and `TextPrompt` of `hscaffold.core.terminal.prompt` for the questions.
- **No terminal:** nothing is written. This is the most conservative option (TKT-8).
- **Logging:** never log a URL with credentials or a configuration value. Log at INFO what was installed and written, and at ERROR before each raise.
- **Doctor:** in `doctor.py`, add the constructor parameter and the call beside the withdrawal checks. A `SECompanyLevelError` raised by `HarnessConfigFile.load` must be reported like the other refused `harness.yaml` errors of `_diagnose_config`, naming the key and the company source.

Interface (the tests and the code meet on it): Module hscaffold.module.lifecycle.company.exception  (sorted __all__, from company_errors.py)
  class SECompanyError(SEError)
  class SECompanyNoPreviousError(SECompanyError)  # a rollback with no previous pin
  class SECompanyNotExtendedError(SECompanyError)  # harness.yaml has no extends

Module hscaffold.module.lifecycle.company.pin.pin
  class CompanyPins
    def __init__(self, root: Path, source: Optional[PackSource] = None, locks: Optional[PackLockFile] = None, logger: Optional[Logger] = None) -> None
    def missing(self, company_folder: Path) -> List[PackPin]  # the pins of company_folder/hscaffold.lock (PackLockFile.read(company_folder)) whose kind and name the project's lock (PackSource.pinned()) does not hold, never a PackKind.COMPANY pin; [] when the company has no lock
    async def install(self, company_folder: Path) -> List[PackPin]  # for each missing pin: preview = await PackSource.preview(pin.kind, pin.source, pin.version), then PackSource.install(preview); returns the installed pins; a project pin is never replaced

Module hscaffold.module.lifecycle.company.choice.choice
  class CompanyChoice
    QUESTION: ClassVar[str] = "Does your company have a shared configuration?"
    URL_PROMPT: ClassVar[str] = "Git URL of the shared configuration"
    def __init__(self, root: Path, console: TerminalConsole, source: Optional[PackSource] = None, pins: Optional[CompanyPins] = None, logger: Optional[Logger] = None) -> None
    def extends(self, pin: PackPin) -> str  # CompanyReference(url=pin.source, version=pin.version).text
    def undo(self, pin: PackPin) -> None  # PackSource.remove(PackKind.COMPANY, pin.name), after a cancelled setup
    async def choose(self) -> Optional[PackPin]  # no interactive terminal -> None, nothing written; asks QUESTION (ConfirmPrompt), "no" -> None; asks URL_PROMPT (TextPrompt); preview = await PackSource.preview(PackKind.COMPANY, url, None) (the newest signed tag whose engine range fits); shows its version, licence and file count; asks to confirm; declined -> PackSource.discard(preview), None; confirmed -> pin = PackSource.install(preview), await CompanyPins.install(store folder of the pin), returns pin; a SEPackSourceError is shown as a WARNING line and gives None

Module hscaffold.module.lifecycle.company.update.update
  class CompanyUpdate
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, config_file: Optional[HarnessConfigFile] = None, levels: Optional[CompanyLevelFile] = None, source: Optional[PackSource] = None, pins: Optional[CompanyPins] = None, logger: Optional[Logger] = None) -> None
    def changes(self, preview: PackPreview) -> CompanyChange  # CompanyChange(source, current=pinned version, offered=preview.pin.version, keys=dotted paths whose value differs between HarnessConfigFile.resolve(project data, pinned company) and resolve(project data, CompanyLevelFile.parse(preview.checkout, offered text, name)), files=override targets added, changed or removed between the two overrides folders, compared by FolderDigest)
    async def newer(self) -> Optional[PackPreview]  # SECompanyNotExtendedError without extends; preview of the newest signed tag of the company source whose engine range fits; None (the preview discarded) when its version is the pinned one
    async def update(self, rollback: bool = False) -> ExitCode  # without extends: the error shown, a failure code; rollback: the pin's previous version previewed (SECompanyNoPreviousError shown when none); else newer(), None -> an "up to date" line, ExitCode.SUCCESS, nothing written; shows changes(preview), asks to confirm; no terminal or declined -> preview discarded, nothing written, ExitCode.CANCELLED; confirmed -> PackSource.install(preview) (the lock keeps the old version in pin.previous), await CompanyPins.install(...), HarnessConfigFile.write_keys({"extends": new text}, root / "harness.yaml"), a line saying the change reaches the project through a pull request and naming harness.yaml, hscaffold.lock and the store folder; ExitCode.SUCCESS

Module hscaffold.module.lifecycle.doctor.company.company
  class CompanyVersionCheck
    SUBJECT: ClassVar[str] = "company configuration"
    def __init__(self, root: Path, update: Optional[CompanyUpdate] = None, logger: Optional[Logger] = None) -> None
    async def checks(self, config: HarnessConfig) -> List[DoctorCheck]  # config.company None -> []; a newer version -> one DoctorCheck(section=CheckSection.PROJECT_SCOPE, status=CheckStatus.WARN, subject=SUBJECT, ...) naming the source, the pinned and the newer version and "hscaffold company update"; up to date -> []; a SEPackSourceError or SECompanyError -> one WARN check, never raised
hscaffold.module.lifecycle.doctor.doctor.Doctor gains the constructor parameter company: Optional[CompanyVersionCheck] = None, after withdrawals and before logger, defaulting to CompanyVersionCheck(roots.of(AiToolScope.PROJECT)); diagnose() adds await self.company.checks(config) beside the withdrawal checks; a SECompanyLevelError raised by HarnessConfigFile.load is reported as a refused harness.yaml.
Used: PackSource, PackLockFile, PackStore (hscaffold.extension.registry.source...), PackPin, PackPreview, PackKind.COMPANY (hscaffold.model.extension.registry.source...), CompanyReference, CompanyConfig, CompanyLevelFile.parse/read/pin/folder (hscaffold.core.config.company.company), HarnessConfigFile.read_data/resolve/write_keys (hscaffold.core.config.file), FolderDigest (hscaffold.core.file.digest.digest), CompanyChange (hscaffold.model.module.lifecycle.company.change.change), ExitCode (hscaffold.core.exception.enums).

### <a id="k15"></a>K15: Module: company overrides in generation and upgrade, and the manifest layers

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K06](#k06), [K11](#k11), [K13](#k13), [K14](#k14) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/generation/pack/set.py`
- `src/hscaffold/module/setup/generation/step/file/file.py`
- `src/hscaffold/module/lifecycle/upgrade/render/render.py`

**Done when:** These pass: `uv run pytest tests/module/setup/generation -n 2`, `uv run pytest tests/module/lifecycle/upgrade -n 2`, `uv run pytest tests/e2e/company -n 2` and `uv run pytest tests/convention -n 2`. `uv run ruff check` and `uv run mypy` on `src/hscaffold/module/setup/generation` and `src/hscaffold/module/lifecycle/upgrade` pass.

**Brief:**

~~~~text
Wire the company override layer into generation and upgrade so K06's tests pass, the end-to-end company sample included. Specifications: REQ-T01-13 criteria 4 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md). UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md). I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- `PackSet.overrides` gives a `CompanyOverrideFolder` when the configuration extends a company that has overrides.
- The two render steps pass `layers` to each `ManagedFile`, and keep `override`'s meaning, the project's own file.
- Without `extends`, every byte written stays as today.
- Only these three files change. `src/hscaffold/module/setup/README.md` is K18's. If the end-to-end tests need another file, report it in `blocked_by` (TKT-19).

Interface (the tests and the code meet on it): hscaffold.module.setup.generation.pack.set.PackSet.overrides(self, config: HarnessConfig, root: Path) -> OverrideFolder
  # without config.company: OverrideFolder(root, comment_styles=self._comment_styles(config)), as today
  # with config.company: company = CompanyLevelFile(root).read(config.company); company.overrides None -> the plain OverrideFolder; else CompanyOverrideFolder(root, company_folder=company.overrides, comment_styles=self._comment_styles(config))
  # Raises SEPackSetPackInvalid as today, and the SECompanyLevelError of CompanyLevelFile.read
hscaffold.module.setup.generation.step.file.file (the method that merges the overrides and builds the ManagedFile list) and hscaffold.module.lifecycle.upgrade.render.render (the same step of the upgrade): each ManagedFile(path=..., tool=..., kind=..., template=..., override=..., layers=report.layers.get(path)); override is f"{OverrideFolder.DEFAULT_FOLDER}/{path}" only when the project's own override was merged, that is path in report.applied and either report.layers has no entry for path or one of its layers has that path; else None
Used by the end-to-end tests:
  HarnessConfigFile().load(path: Path) -> HarnessConfig (hscaffold.core.config.file): resolves the company named by extends; SECompanyLevelLockedKeyError (hscaffold.core.config.company.exception) for a project value under a locked key, naming the key and the company source; SECompanyLevelInvalidError for a company key it may not hold
  CompanyOverrideFolder(root: Path, company_folder: str, folder: Optional[str] = None, comment_styles=None, app_config=None, team_owned=None, logger=None) (hscaffold.engine.managed.override.company.company), merge_all(rendered: Mapping[str, str]) -> OverrideReport with layers: Dict[str, List[OverrideLayer]]
  ManagedFile.layers: Optional[List[OverrideLayer]] (hscaffold.model.engine.managed.file.file); OverrideLayer(path: str, hash: str) (hscaffold.model.engine.managed.override.layer.layer)
  CompanyUpdate(root: Path, console: Optional[TerminalConsole] = None, ...).update(rollback: bool = False) -> ExitCode, async; .newer() -> Optional[PackPreview], async (hscaffold.module.lifecycle.company.update.update)
  CompanyVersionCheck(root: Path, update=None, logger=None).checks(config: HarnessConfig) -> List[DoctorCheck], async (hscaffold.module.lifecycle.doctor.company.company)
  CompanyPins(root: Path, ...).install(company_folder: Path) -> List[PackPin], async (hscaffold.module.lifecycle.company.pin.pin)
  PackSource(root).preview(PackKind.COMPANY, source, version) and install(preview) (hscaffold.extension.registry.source.source); PackKind.COMPANY = "company"
~~~~

### <a id="k16"></a>K16: Module: the company question of init's wizard and of adopt

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K07](#k07), [K10](#k10), [K14](#k14) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/wizard/step/company/__init__.py`
- `src/hscaffold/module/setup/wizard/step/company/company.py`
- `src/hscaffold/module/setup/wizard/wizard.py`
- `src/hscaffold/module/adoption/review/step/step.py`
- `src/hscaffold/module/adoption/install/config/config.py`
- `src/hscaffold/module/setup/init/init.py`
- `tests/module/setup/init/init/conftest.py`
- `tests/module/setup/wizard/wizard/conftest.py`
- `tests/module/adoption/review/step/test_step.py`
- `tests/e2e/interview/test_flow.py`
- `tests/e2e/init/conftest.py`

**Done when:** `uv run pytest tests/module/setup/wizard tests/module/adoption -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check` and `uv run mypy` on `src/hscaffold/module/setup/wizard` and `src/hscaffold/module/adoption` pass.

**Brief:**

Add the company question to `hscaffold init` and `hscaffold adopt` so K07's tests pass. Specifications: REQ-T01-13 criteria 7 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md), and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- **Init:** the question is unnumbered, so the S-F1 "Step N of 5" headers stay as they are. It comes after the five steps and before the summary.
- **Cancelling:** a setup cancelled after a pin was installed calls `undo`, so "Nothing was written" stays true.
- **Adopt:** the question comes after the rule review, and `build(state)` writes `extends`.
- **No terminal:** nothing is written (TKT-8).
- Follow AGENT.md: the logger is stored by the class, no values are logged, and async methods come after sync ones.
- Do not edit `src/hscaffold/module/setup/README.md` or `src/hscaffold/module/adoption/README.md`: K18 updates them.

Interface (the tests and the code meet on it): Module hscaffold.module.setup.wizard.step.company.company
  class CompanyStep  # not a WizardStep: it has no number, so the "Step N of 5" headers stay
    TITLE: ClassVar[str] = "Shared configuration"
    def __init__(self, console: TerminalConsole, folder: Path, choice: Optional[CompanyChoice] = None, logger: Optional[Logger] = None) -> None  # choice defaults to CompanyChoice(folder, console); attribute pin: Optional[PackPin] = None
    def undo(self) -> None  # after a cancelled setup, choice.undo(self.pin) when a pin was installed, then pin = None; nothing otherwise
    async def choose(self, answers: WizardAnswers) -> WizardAnswers  # writes its TITLE header, pin = await choice.choose(); returns answers.model_copy(update={"extends": choice.extends(pin)}) when a pin was chosen, else answers unchanged
hscaffold.module.setup.wizard.wizard.SetupWizard: the constructor gains company: Optional[CompanyStep] = None before logger (default CompanyStep(self.console, self.folder)); the flow asks it after the five numbered steps and before the summary (run with asyncio.run where the flow is synchronous); on a cancellation after it, company.undo() is called before CANCELLED_LINE; build_config(answers) sets extends=answers.extends (left out of harness.yaml when None)
hscaffold.module.adoption.review.step.step.ReviewStep.perform(): after a review that is not cancelled, pin = await CompanyChoice(self.state.root, self.console).choose() and self.state.extends = CompanyChoice.extends(pin) when a pin was chosen; a cancelled review asks nothing
hscaffold.module.adoption.install.config.config (its build(self, state: AdoptState) -> HarnessConfig): the HarnessConfig gets extends=state.extends
Used: CompanyChoice(root: Path, console: TerminalConsole, source=None, pins=None, logger=None) with async choose() -> Optional[PackPin], extends(pin: PackPin) -> str, undo(pin: PackPin) -> None (hscaffold.module.lifecycle.company.choice.choice); WizardAnswers.extends: Optional[str] and AdoptState.extends: Optional[str]; HarnessConfig.extends: Optional[str].
The new company question needs one more scripted reply in three test files, which this task now owns: append "n" to FULL_ANSWERS and INTERVIEW_ANSWERS in tests/module/setup/wizard/wizard/conftest.py; in tests/module/adoption/review/step/test_step.py change ["y"] to ["y", "n"] in test_only_the_accepted_rules_stay_in_the_state_and_a_rejected_rule_is_gone and [""] to ["", "n"] in test_the_flow_asks_after_the_scan_then_reviews_no_rule_and_writes_no_file; append "n" to WIZARD_ANSWERS in tests/e2e/interview/test_flow.py. Change nothing else in them.

### <a id="k17"></a>K17: Command: CompanyCommand for hscaffold company update

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K08](#k08), [K14](#k14) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/lifecycle/company/__init__.py`
- `src/hscaffold/command/lifecycle/company/company.py`
- `src/hscaffold/command/README.md`
- `src/hscaffold/command/hscaffold.py`
- `tests/command/test_hscaffold.py`

**Done when:** `uv run pytest tests/command/lifecycle -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/command/lifecycle` and `uv run mypy src/hscaffold/command/lifecycle` pass.

**Brief:**

Write the command class of `hscaffold company update` (Proposed name) so K08's tests pass. Specifications: REQ-T01-13 criterion 6 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md) and BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md).

- **Location:** `src/hscaffold/command/lifecycle/` holds five Python files already (`lifecycle`, `doctor`, `own`, `upgrade`, `uninstall`), the folder limit. So the roadmap's `command/lifecycle/company.py` becomes the sub-folder `command/lifecycle/company/`.
- **No logic:** a command class has no branch, loop, try, with or comprehension, and calls the module (AGENT.md, "Reversed"). Model `register` on `WorkflowCommand` (`src/hscaffold/command/workflow.py`).
- **Registration:** do NOT edit `src/hscaffold/command/hscaffold.py`. T9.62 holds it, so adding `CompanyCommand().register(app)` there is a follow-up recorded in the plan's assumptions.

Interface (the tests and the code meet on it): Module hscaffold.command.lifecycle.company.company
  class CompanyCommand(LifecycleCommand)  # LifecycleCommand of hscaffold.command.lifecycle.lifecycle; holds no logic
    NAME: ClassVar[str] = "company"
    HELP: ClassVar[str] = "Manage the company configuration that harness.yaml extends."
    UPDATE_HELP: ClassVar[str] = "Show the newer company configuration and take it once you confirm."
    ROLLBACK_HELP: ClassVar[str] = "Go back to the previous pin of the company configuration."
    def __init__(self, logger: Optional[Logger] = None) -> None
    def callback(self) -> Callable[..., None]  # the bound update method
    def register(self, app: typer.Typer) -> None  # adds a Typer group NAME with help HELP, holding the sub-command "update" (help UPDATE_HELP), as WorkflowCommand.register (hscaffold.command.workflow) adds its group
    def update(self, ctx: typer.Context, rollback: Annotated[bool, typer.Option("--rollback", help=CompanyCommand.ROLLBACK_HELP)] = False) -> None  # code = asyncio.run(CompanyUpdate(self._roots().project).update(rollback)); self._leave(ctx, code)
Used: CompanyUpdate(root: Path, console: Optional[TerminalConsole] = None, ...) with async update(rollback: bool = False) -> ExitCode (hscaffold.module.lifecycle.company.update.update).

### <a id="k18"></a>K18: READMEs of the folders the company level changes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/config/README.md`
- `src/hscaffold/engine/managed/README.md`
- `src/hscaffold/model/engine/managed/README.md`
- `src/hscaffold/extension/registry/README.md`
- `src/hscaffold/module/lifecycle/README.md`
- `src/hscaffold/module/adoption/README.md`
- `src/hscaffold/model/module/setup/README.md`
- `src/hscaffold/model/module/adoption/README.md`
- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/model/module/lifecycle/README.md`
- `src/hscaffold/module/setup/README.md`
- `docs/manual/f09-team-collaboration.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder <folder>` prints nothing for each of these folders: `src/hscaffold/core/config`, `src/hscaffold/engine/managed`, `src/hscaffold/model/engine/managed`, `src/hscaffold/extension/registry`, `src/hscaffold/module/lifecycle`, `src/hscaffold/module/adoption`, `src/hscaffold/model/module/setup`, `src/hscaffold/model/module/adoption`, `src/hscaffold/model/core/config`, `src/hscaffold/model/module/lifecycle` and `src/hscaffold/module/setup`, and uv run pytest tests/layout/documentation/manual/help/test_coverage.py passes.

**Brief:**

Update the README of each folder whose code this ticket changed (TKT-29), in the shape of the `readme` skill (`.claude/skills/readme/`): prose on how it works and an updated Mermaid diagram. Specifications to describe: REQ-T01-13 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md), BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md), D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md), E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md).

- `core/config`: `CompanyLevelFile`, and the resolution in `HarnessConfigFile.load`/`resolve`. The levels apply engine, then company, then project, and a locked key stays locked. Also say where `FolderDigest` sits in `core/file`.
- `engine/managed`: `CompanyOverrideFolder`.
- `model/engine/managed`: `OverrideLayer`, plus `layers` in the report and the manifest.
- `extension/registry`: the store hashes through `FolderDigest`, and the kind `company`.
- `module/lifecycle`: the `company` module (pins, choice, update) and the doctor's company check.
- `module/adoption`: the company question after the review, and `extends` in the built `harness.yaml`.
- `module/setup`: the company question of the wizard (`CompanyStep`), and the company override layer in generation (`PackSet.overrides`, `layers` in the managed files).
- `model/core/config`: `CompanyReference`, `CompanyConfig` and `HarnessConfig.extends`.
- `model/module/lifecycle`: `CompanyChange`.
- `model/module/setup` and `model/module/adoption`: the `extends` answer and state.
- Also name the company repository's layout: a pack manifest of kind `company`, `harness.yaml` with `locked`, `overrides/`, and an optional `hscaffold.lock`.

**README files of merged tickets:** `src/hscaffold/model/core/config/README.md` and `src/hscaffold/module/setup/README.md` now hold the text that T9.32 and T9.62 merged on develop. This task owns them because `check_plan.py` needs every changed folder's README owned (TKT-29, LV-P0-02). Write your changes on top of that text and keep what they added. Do not edit `src/hscaffold/command/README.md` or `docs/technical/configuration.md`: this ticket does not own them. If a check blocks on one of them, report it in `blocked_by`.

Do not draw or touch any `.graphify/` folder, nor `backend/models/importers.yaml`. British English, no em dash. Also add a section `## Follow the company configuration` to docs/manual/f09-team-collaboration.md, in the page's shape: what `hscaffold company update` does (it shows the change of every resolved key and rendered file, writes nothing until you confirm, the change reaches the project through a pull request as BR-F9-05 says, and `--rollback` goes back to the previous pin, REQ-T01-13 criterion 6), that `hscaffold doctor` reports a newer company version, and a console block with the real output of `hscaffold company --help` and of `hscaffold company update --help`. Name the command `company` in the chapter's list of commands. tests/layout/documentation/manual/help/test_coverage.py must pass.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: company reference, company configuration and HarnessConfig.extends models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/company/test_company.py",
      "tests/model/core/config/company/reference/test_reference.py",
      "tests/model/core/config/harness/config/test_extends.py"
    ],
    "brief": "Write the pytest tests of the three models pinned in the interface, before their code exists. Specifications: REQ-T01-13 criteria 1, 2 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md), BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md), I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- `test_reference.py`, class `TestCompanyReference`: the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). Also: a text `url@version` is split at its LAST `@`, so `git@host:org/repo.git@v1.2.0` keeps `git@host:org/repo.git`. `latest`, `LATEST`, `^1.2.0`, `~1.2`, `>=1.0.0`, `1.x`, `*` and `1.0.0, 2.0.0` are refused with `SECompanyReferenceInvalidVersion`. A text with no `@` is refused with `SECompanyReferenceInvalidText`. An https URL with `user:password@` is refused with `SECompanyReferenceInvalidUrl`. `text` gives back `url@version`.\n- `test_company.py`, class `TestCompanyConfig`: the six model tests. Each shared key is accepted. `project`, `team`, `tickets`, `git` and `extends` in `settings` are refused with `SECompanyConfigInvalidSettings`, and the message names the key. This covers BR-F3-11's example: a company configuration that turns the plan approval off is refused, because the plan approval is no key. `locked` paths: a path whose first segment is not shared, an empty segment, or a duplicate is refused with `SECompanyConfigInvalidLocked`. `overrides` that is absolute or has `..` is refused with `SECompanyConfigInvalidOverrides`. `is_locked`: `rules.packs` locks `rules.packs` and `rules.packs.x`, but not `rules` or `rules.packsx`.\n- `test_extends.py`, class `TestExtends`: `HarnessConfig` without `extends` dumps exactly as today, so the key is left out (D47). A valid `extends` is kept and `company` gives the `CompanyReference`. A range or `latest` is refused with `SEHarnessConfigInvalidExtends`.\n\nBuild the valid `HarnessConfig` data the way `tests/model/core/config/harness/config/test_config.py` does. Follow AGENT.md Tests: one `Test<Subject>` class per file, no `__init__.py`, sentence names, exact exceptions, parametrize. These tests may fail only on the imports of the modules this ticket adds.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.core.config.company.reference.reference\n  class CompanyReference(BaseModel)  # model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    SEPARATOR: ClassVar[str] = \"@\"\n    LATEST: ClassVar[str] = \"latest\"\n    RANGE_MARKS: ClassVar[Tuple[str, ...]] = (\"^\", \"~\", \">\", \"<\", \"=\", \"*\", \"x\", \" \", \",\")  # a mark anywhere in the version, \"x\" only as a whole dot-separated part\n    CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]] = (\"http\", \"https\")\n    url: str = Field(description=\"The Git URL of the company repository.\")\n    version: str = Field(description=\"The exact tag of the company configuration.\")\n    @model_validator(mode=\"before\") validate_text(cls, value: JsonValue) -> JsonValue: a str is split at its LAST \"@\" into {\"url\", \"version\"}; a str with no \"@\" or an empty side raises SECompanyReferenceInvalidText; a mapping passes unchanged\n    @field_validator(\"url\", mode=\"before\") validate_url: stripped non-empty str with no whitespace; an http(s) URL holding user:password@ is refused; else SECompanyReferenceInvalidUrl\n    @field_validator(\"version\", mode=\"before\") validate_version: stripped non-empty str, not LATEST in any case, no range mark, full match of PackPin.VERSION_PATTERN (hscaffold.model.extension.registry.source.pin.pin.PackPin); else SECompanyReferenceInvalidVersion\n    @property text(self) -> str  # f\"{url}@{version}\"\nModule hscaffold.model.core.config.company.reference.exception  (re-exports in a sorted __all__, from company_reference_exceptions.py)\n  class SEInvalidCompanyReferenceException(SEInvalidModelException)\n  class SECompanyReferenceInvalidText(SEInvalidCompanyReferenceException)\n  class SECompanyReferenceInvalidUrl(SEInvalidCompanyReferenceException)\n  class SECompanyReferenceInvalidVersion(SEInvalidCompanyReferenceException)\n\nModule hscaffold.model.core.config.company.company\n  class CompanyConfig(BaseModel)  # extra=\"forbid\", frozen=True\n    FILE_NAME: ClassVar[str] = \"harness.yaml\"\n    OVERRIDES_FOLDER: ClassVar[str] = \"overrides\"\n    LOCKED_KEY: ClassVar[str] = \"locked\"\n    SHARED_KEYS: ClassVar[Tuple[str, ...]] = (\"board\", \"orchestrator\", \"packs\", \"qa\", \"release\", \"rules\", \"specs\")\n    source: str  # the extends text it was read for; must be a valid CompanyReference text, else SECompanyConfigInvalidSource\n    name: str  # the name of its pin in the lock; stripped, non-empty, else SECompanyConfigInvalidName\n    settings: Dict[str, JsonValue] = {}  # the shared keys; a mapping whose every key is in SHARED_KEYS, else SECompanyConfigInvalidSettings whose cause names the first refused key (\"Invalid key: 'project'.\" then \"Must be one of board, orchestrator, ...\")\n    locked: List[str] = []  # dotted key paths; each non-empty, no empty segment, first segment in SHARED_KEYS, no duplicate; else SECompanyConfigInvalidLocked\n    overrides: Optional[str] = None  # POSIX path relative to the project root of the company's overrides folder in the pack store; not absolute, no \"..\" segment, else SECompanyConfigInvalidOverrides\n    def is_locked(self, key: str) -> bool  # True when key equals a locked path or starts with a locked path followed by \".\"\nModule hscaffold.model.core.config.company.exception  (sorted __all__, from company_config_exceptions.py)\n  class SEInvalidCompanyConfigException(SEInvalidModelException)\n  class SECompanyConfigInvalidLocked(SEInvalidCompanyConfigException)\n  class SECompanyConfigInvalidName(SEInvalidCompanyConfigException)\n  class SECompanyConfigInvalidOverrides(SEInvalidCompanyConfigException)\n  class SECompanyConfigInvalidSettings(SEInvalidCompanyConfigException)\n  class SECompanyConfigInvalidSource(SEInvalidCompanyConfigException)\n\nModule hscaffold.model.core.config.harness.config.config, class HarnessConfig(HarnessSection), gains:\n  extends: Optional[str] = Field(default=None, description=\"The company configuration the project extends, a Git URL at an exact version.\")\n  @field_validator(\"extends\", mode=\"before\") validate_extends: None stays None; else CompanyReference.model_validate(value).text; a SEInvalidCompanyReferenceException becomes SEHarnessConfigInvalidExtends (\"Invalid extends: {value!r}.\" then \"Must be <git-url>@<exact version>, never a range or latest.\") raised from it\n  @property company(self) -> Optional[CompanyReference]  # None when extends is None\n  A None extends is left out when the configuration is dumped, so a harness.yaml without it keeps its bytes (D47).\nModule hscaffold.model.core.config.harness.config.exception gains SEHarnessConfigInvalidExtends(SEInvalidHarnessConfigException), defined in harness_config_exceptions.py and re-exported in the sorted __all__.",
    "done_when": "`uv run pytest tests/model/core/config/company tests/model/core/config/harness/config/test_extends.py --collect-only -q` runs, and its only errors are ImportErrors of the modules the interface pins. `uv run ruff check` on the three files passes.",
    "interface": "Module hscaffold.model.core.config.company.reference.reference\n  class CompanyReference(BaseModel)  # model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    SEPARATOR: ClassVar[str] = \"@\"\n    LATEST: ClassVar[str] = \"latest\"\n    RANGE_MARKS: ClassVar[Tuple[str, ...]] = (\"^\", \"~\", \">\", \"<\", \"=\", \"*\", \"x\", \" \", \",\")  # a mark anywhere in the version, \"x\" only as a whole dot-separated part\n    CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]] = (\"http\", \"https\")\n    url: str = Field(description=\"The Git URL of the company repository.\")\n    version: str = Field(description=\"The exact tag of the company configuration.\")\n    @model_validator(mode=\"before\") validate_text(cls, value: JsonValue) -> JsonValue: a str is split at its LAST \"@\" into {\"url\", \"version\"}; a str with no \"@\" or an empty side raises SECompanyReferenceInvalidText; a mapping passes unchanged\n    @field_validator(\"url\", mode=\"before\") validate_url: stripped non-empty str with no whitespace; an http(s) URL holding user:password@ is refused; else SECompanyReferenceInvalidUrl\n    @field_validator(\"version\", mode=\"before\") validate_version: stripped non-empty str, not LATEST in any case, no range mark, full match of PackPin.VERSION_PATTERN (hscaffold.model.extension.registry.source.pin.pin.PackPin); else SECompanyReferenceInvalidVersion\n    @property text(self) -> str  # f\"{url}@{version}\"\nModule hscaffold.model.core.config.company.reference.exception  (re-exports in a sorted __all__, from company_reference_exceptions.py)\n  class SEInvalidCompanyReferenceException(SEInvalidModelException)\n  class SECompanyReferenceInvalidText(SEInvalidCompanyReferenceException)\n  class SECompanyReferenceInvalidUrl(SEInvalidCompanyReferenceException)\n  class SECompanyReferenceInvalidVersion(SEInvalidCompanyReferenceException)\n\nModule hscaffold.model.core.config.company.company\n  class CompanyConfig(BaseModel)  # extra=\"forbid\", frozen=True\n    FILE_NAME: ClassVar[str] = \"harness.yaml\"\n    OVERRIDES_FOLDER: ClassVar[str] = \"overrides\"\n    LOCKED_KEY: ClassVar[str] = \"locked\"\n    SHARED_KEYS: ClassVar[Tuple[str, ...]] = (\"board\", \"orchestrator\", \"packs\", \"qa\", \"release\", \"rules\", \"specs\")\n    source: str  # the extends text it was read for; must be a valid CompanyReference text, else SECompanyConfigInvalidSource\n    name: str  # the name of its pin in the lock; stripped, non-empty, else SECompanyConfigInvalidName\n    settings: Dict[str, JsonValue] = {}  # the shared keys; a mapping whose every key is in SHARED_KEYS, else SECompanyConfigInvalidSettings whose cause names the first refused key (\"Invalid key: 'project'.\" then \"Must be one of board, orchestrator, ...\")\n    locked: List[str] = []  # dotted key paths; each non-empty, no empty segment, first segment in SHARED_KEYS, no duplicate; else SECompanyConfigInvalidLocked\n    overrides: Optional[str] = None  # POSIX path relative to the project root of the company's overrides folder in the pack store; not absolute, no \"..\" segment, else SECompanyConfigInvalidOverrides\n    def is_locked(self, key: str) -> bool  # True when key equals a locked path or starts with a locked path followed by \".\"\nModule hscaffold.model.core.config.company.exception  (sorted __all__, from company_config_exceptions.py)\n  class SEInvalidCompanyConfigException(SEInvalidModelException)\n  class SECompanyConfigInvalidLocked(SEInvalidCompanyConfigException)\n  class SECompanyConfigInvalidName(SEInvalidCompanyConfigException)\n  class SECompanyConfigInvalidOverrides(SEInvalidCompanyConfigException)\n  class SECompanyConfigInvalidSettings(SEInvalidCompanyConfigException)\n  class SECompanyConfigInvalidSource(SEInvalidCompanyConfigException)\n\nModule hscaffold.model.core.config.harness.config.config, class HarnessConfig(HarnessSection), gains:\n  extends: Optional[str] = Field(default=None, description=\"The company configuration the project extends, a Git URL at an exact version.\")\n  @field_validator(\"extends\", mode=\"before\") validate_extends: None stays None; else CompanyReference.model_validate(value).text; a SEInvalidCompanyReferenceException becomes SEHarnessConfigInvalidExtends (\"Invalid extends: {value!r}.\" then \"Must be <git-url>@<exact version>, never a range or latest.\") raised from it\n  @property company(self) -> Optional[CompanyReference]  # None when extends is None\n  A None extends is left out when the configuration is dumped, so a harness.yaml without it keeps its bytes (D47).\nModule hscaffold.model.core.config.harness.config.exception gains SEHarnessConfigInvalidExtends(SEInvalidHarnessConfigException), defined in harness_config_exceptions.py and re-exported in the sorted __all__.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: company pack kind, override layers, company change and extends of the wizard and adopt models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/registry/source/test_enums.py",
      "tests/model/engine/managed/override/layer/test_layer.py",
      "tests/model/engine/managed/override/test_report.py",
      "tests/model/engine/managed/file/test_file.py",
      "tests/model/module/lifecycle/company/change/test_change.py",
      "tests/model/module/setup/wizard/answer/test_answers.py",
      "tests/model/module/adoption/state/test_state.py"
    ],
    "brief": "Write or extend the model tests of the interface. Specifications: E-F3-04, where the lock kind gains `company` (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md). REQ-T01-13 criteria 4, 6 and 7 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md). I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- `test_enums.py`: extend `TestEnums` so `PackKind.COMPANY` is `\"company\"` and the members stay sorted.\n- `layer/test_layer.py`, `TestOverrideLayer`: the six model tests of AGENT.md, plus the path and hash refusals.\n- `test_report.py`: extend the existing class. `layers` defaults to `{}` and round-trips. A key of `layers` that is not in `applied` is refused with `SEInvalidOverrideReportException`. A bad value is refused with `SEOverrideReportInvalidLayers`.\n- `file/test_file.py`: extend it. `layers` defaults to None and is left out of the dump, so the bytes of an existing manifest entry are unchanged. A list of layers round-trips. A bad value raises `SEManagedFileInvalidLayers`.\n- `company/change/test_change.py`, `TestCompanyChange`: the six model tests, and `empty`.\n- `test_answers.py` and `test_state.py`: `extends` defaults to None. A valid `url@v1.2.0` is kept. A range or `latest` raises `SEWizardAnswersInvalidExtends` or `SEAdoptStateInvalidExtends`.\n\nAGENT.md Tests rules apply: one `Test<Subject>` class per file, no `__init__.py`. Tests may fail only on the imports of the modules this ticket adds.\n\nInterface (the tests and the code meet on it): hscaffold.model.extension.registry.source.enums.PackKind(StrEnum) gains COMPANY = \"company\" (members sorted by name: AGENT, CATALOGUE, COMPANY, LANGUAGE, RULE, WORKFLOW; listed under Attributes: \"A company configuration that harness.yaml extends.\").\n\nModule hscaffold.model.engine.managed.override.layer.layer\n  class OverrideLayer(BaseModel)  # extra=\"forbid\", frozen=True\n    HASH_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n    path: str  # POSIX path, relative to the scope root, of one override file merged into a target; stripped, non-empty, not absolute, no \"..\" segment, a backslash read as \"/\"; else SEOverrideLayerInvalidPath\n    hash: str  # sha256 of the override file's bytes, full match of HASH_PATTERN; else SEOverrideLayerInvalidHash\nModule hscaffold.model.engine.managed.override.layer.exception  (sorted __all__, from override_layer_exceptions.py)\n  class SEInvalidOverrideLayerException(SEInvalidModelException)\n  class SEOverrideLayerInvalidHash(SEInvalidOverrideLayerException)\n  class SEOverrideLayerInvalidPath(SEInvalidOverrideLayerException)\n\nhscaffold.model.engine.managed.override.report.OverrideReport gains\n  layers: Dict[str, List[OverrideLayer]] = Field(default_factory=dict)  # for each target, the override files merged into it in order, the company's first, then the project's\n  @field_validator(\"layers\", mode=\"before\") validate_layers: a dict of non-empty str keys to lists of OverrideLayer (or their mappings), else SEOverrideReportInvalidLayers\n  validate_paths (model_validator after) also refuses a key of layers that is not in applied, with SEInvalidOverrideReportException\n  SEOverrideReportInvalidLayers(SEInvalidOverrideReportException) is defined in override_report_exceptions.py and re-exported by hscaffold.model.engine.managed.override.exception\n\nhscaffold.model.engine.managed.file.file.ManagedFile gains\n  layers: Optional[List[OverrideLayer]] = Field(default=None)  # the override files merged into the file with their hashes, company then project; None is left out of the manifest (D47)\n  @field_validator(\"layers\", mode=\"before\") validate_layers: None stays None; else a list of OverrideLayer (or their mappings), else SEManagedFileInvalidLayers\n  SEManagedFileInvalidLayers is defined in hscaffold/model/engine/managed/file/exception/managed_file_exceptions.py (a subclass of that file's base exception) and re-exported by hscaffold.model.engine.managed.file.exception\n  ManifestEntry, a ManagedFile, inherits the field\n\nModule hscaffold.model.module.lifecycle.company.change.change\n  class CompanyChange(BaseModel)  # extra=\"forbid\", frozen=True\n    source: str  # the company URL; stripped non-empty, else SECompanyChangeInvalidSource\n    current: str  # the pinned version; stripped non-empty, else SECompanyChangeInvalidCurrent\n    offered: str  # the version offered; stripped non-empty, else SECompanyChangeInvalidOffered\n    keys: List[str] = []  # dotted resolved key paths whose value changes, sorted and unique; else SECompanyChangeInvalidKeys\n    files: List[str] = []  # POSIX override targets added, changed or removed, sorted and unique; else SECompanyChangeInvalidFiles\n    @property empty(self) -> bool  # True when keys and files are both empty\nModule hscaffold.model.module.lifecycle.company.change.exception  (sorted __all__, from company_change_exceptions.py)\n  class SEInvalidCompanyChangeException(SEInvalidModelException)\n  class SECompanyChangeInvalidCurrent(SEInvalidCompanyChangeException)\n  class SECompanyChangeInvalidFiles(SEInvalidCompanyChangeException)\n  class SECompanyChangeInvalidKeys(SEInvalidCompanyChangeException)\n  class SECompanyChangeInvalidOffered(SEInvalidCompanyChangeException)\n  class SECompanyChangeInvalidSource(SEInvalidCompanyChangeException)\n\nhscaffold.model.module.setup.wizard.answer.answers.WizardAnswers gains\n  extends: Optional[str] = Field(default=None)  # the company configuration chosen, \"<git-url>@<version>\"; None stays None; else CompanyReference.model_validate(value).text (hscaffold.model.core.config.company.reference.reference), a refusal becoming SEWizardAnswersInvalidExtends\n  SEWizardAnswersInvalidExtends is defined in wizard_answers_exceptions.py (subclass of its base) and re-exported by hscaffold.model.module.setup.wizard.answer.exception\n\nhscaffold.model.module.adoption.state.state.AdoptState gains\n  extends: Optional[str] = Field(default=None)  # same rule, a refusal becoming SEAdoptStateInvalidExtends\n  SEAdoptStateInvalidExtends is defined in adopt_state_exceptions.py (subclass of its base) and re-exported by hscaffold.model.module.adoption.state.exception",
    "done_when": "`uv run pytest tests/model/extension/registry/source/test_enums.py tests/model/engine/managed tests/model/module/lifecycle/company tests/model/module/setup/wizard/answer tests/model/module/adoption/state --collect-only -q` runs, and its only errors are ImportErrors of the modules the interface pins. `uv run ruff check` on the seven files passes.",
    "interface": "hscaffold.model.extension.registry.source.enums.PackKind(StrEnum) gains COMPANY = \"company\" (members sorted by name: AGENT, CATALOGUE, COMPANY, LANGUAGE, RULE, WORKFLOW; listed under Attributes: \"A company configuration that harness.yaml extends.\").\n\nModule hscaffold.model.engine.managed.override.layer.layer\n  class OverrideLayer(BaseModel)  # extra=\"forbid\", frozen=True\n    HASH_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n    path: str  # POSIX path, relative to the scope root, of one override file merged into a target; stripped, non-empty, not absolute, no \"..\" segment, a backslash read as \"/\"; else SEOverrideLayerInvalidPath\n    hash: str  # sha256 of the override file's bytes, full match of HASH_PATTERN; else SEOverrideLayerInvalidHash\nModule hscaffold.model.engine.managed.override.layer.exception  (sorted __all__, from override_layer_exceptions.py)\n  class SEInvalidOverrideLayerException(SEInvalidModelException)\n  class SEOverrideLayerInvalidHash(SEInvalidOverrideLayerException)\n  class SEOverrideLayerInvalidPath(SEInvalidOverrideLayerException)\n\nhscaffold.model.engine.managed.override.report.OverrideReport gains\n  layers: Dict[str, List[OverrideLayer]] = Field(default_factory=dict)  # for each target, the override files merged into it in order, the company's first, then the project's\n  @field_validator(\"layers\", mode=\"before\") validate_layers: a dict of non-empty str keys to lists of OverrideLayer (or their mappings), else SEOverrideReportInvalidLayers\n  validate_paths (model_validator after) also refuses a key of layers that is not in applied, with SEInvalidOverrideReportException\n  SEOverrideReportInvalidLayers(SEInvalidOverrideReportException) is defined in override_report_exceptions.py and re-exported by hscaffold.model.engine.managed.override.exception\n\nhscaffold.model.engine.managed.file.file.ManagedFile gains\n  layers: Optional[List[OverrideLayer]] = Field(default=None)  # the override files merged into the file with their hashes, company then project; None is left out of the manifest (D47)\n  @field_validator(\"layers\", mode=\"before\") validate_layers: None stays None; else a list of OverrideLayer (or their mappings), else SEManagedFileInvalidLayers\n  SEManagedFileInvalidLayers is defined in hscaffold/model/engine/managed/file/exception/managed_file_exceptions.py (a subclass of that file's base exception) and re-exported by hscaffold.model.engine.managed.file.exception\n  ManifestEntry, a ManagedFile, inherits the field\n\nModule hscaffold.model.module.lifecycle.company.change.change\n  class CompanyChange(BaseModel)  # extra=\"forbid\", frozen=True\n    source: str  # the company URL; stripped non-empty, else SECompanyChangeInvalidSource\n    current: str  # the pinned version; stripped non-empty, else SECompanyChangeInvalidCurrent\n    offered: str  # the version offered; stripped non-empty, else SECompanyChangeInvalidOffered\n    keys: List[str] = []  # dotted resolved key paths whose value changes, sorted and unique; else SECompanyChangeInvalidKeys\n    files: List[str] = []  # POSIX override targets added, changed or removed, sorted and unique; else SECompanyChangeInvalidFiles\n    @property empty(self) -> bool  # True when keys and files are both empty\nModule hscaffold.model.module.lifecycle.company.change.exception  (sorted __all__, from company_change_exceptions.py)\n  class SEInvalidCompanyChangeException(SEInvalidModelException)\n  class SECompanyChangeInvalidCurrent(SEInvalidCompanyChangeException)\n  class SECompanyChangeInvalidFiles(SEInvalidCompanyChangeException)\n  class SECompanyChangeInvalidKeys(SEInvalidCompanyChangeException)\n  class SECompanyChangeInvalidOffered(SEInvalidCompanyChangeException)\n  class SECompanyChangeInvalidSource(SEInvalidCompanyChangeException)\n\nhscaffold.model.module.setup.wizard.answer.answers.WizardAnswers gains\n  extends: Optional[str] = Field(default=None)  # the company configuration chosen, \"<git-url>@<version>\"; None stays None; else CompanyReference.model_validate(value).text (hscaffold.model.core.config.company.reference.reference), a refusal becoming SEWizardAnswersInvalidExtends\n  SEWizardAnswersInvalidExtends is defined in wizard_answers_exceptions.py (subclass of its base) and re-exported by hscaffold.model.module.setup.wizard.answer.exception\n\nhscaffold.model.module.adoption.state.state.AdoptState gains\n  extends: Optional[str] = Field(default=None)  # same rule, a refusal becoming SEAdoptStateInvalidExtends\n  SEAdoptStateInvalidExtends is defined in adopt_state_exceptions.py (subclass of its base) and re-exported by hscaffold.model.module.adoption.state.exception",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: folder digest, company level file and harness.yaml resolution",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/file/digest/test_digest.py",
      "tests/core/config/company/conftest.py",
      "tests/core/config/company/test_company.py",
      "tests/core/config/file/test_company.py",
      "tests/core/config/file/conftest.py"
    ],
    "brief": "Write the core tests of the interface. Specifications: REQ-T01-13 criteria 1, 2, 3, 5 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md). E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md). REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n`tests/core/config` holds five Python files already, which is the limit, so the new tests go in the sub-folders `company/` and `file/`.\n\n- `test_digest.py`, `TestFolderDigest`: sorted POSIX files with `.git` left out. A symbolic link raises `SEFolderDigestLinkError` (skip it where links cannot be made). An unreadable file raises `SEFolderDigestReadError`. `hash_of` is the same on every system and equals `PackStore(root).hash_of(folder)` of `hscaffold.extension.registry.source.store.store` for the same folder.\n- `conftest.py`: fixtures that write `hscaffold.lock` with a company `PackPin` (use the field patterns of `hscaffold.model.extension.registry.source.pin.pin.PackPin`, signed, hash from `FolderDigest`) and a company folder under `.hscaffold/packs/company/<name>/`, which holds `harness.yaml` and optionally `overrides/`.\n- `company/test_company.py`, `TestCompanyLevelFile`:\n  - `read` gives the `CompanyConfig`, with `locked` split out and `overrides` set only when the folder exists.\n  - It refuses a missing lock or company pin, another source, and another version (`SECompanyLevelPinError`).\n  - It refuses an unsigned pin (`SECompanyLevelUnsignedError`).\n  - It refuses a changed file in the store (`SECompanyLevelHashError`), and a missing or non-mapping `harness.yaml` (`SECompanyLevelUnreadableError`).\n  - A `project` key gives `SECompanyLevelInvalidError`, whose message names the key and the file.\n  - `parse` reads a folder with no lock.\n- `file/test_company.py`, `TestCompanyResolution`, on `HarnessConfigFile`:\n  - Without `extends`, `load` gives exactly today's config (D47).\n  - With `extends`, the company's `orchestrator` value applies when the project has none. The project's value wins when both are set: company `max-agents` 6, project 4, the result 4.\n  - A project value under a locked path raises `SECompanyLevelLockedKeyError`, whose message names the key and the company source. Use BR-F3-11's example: the company locks `rules.packs` and the project adds a rule pack.\n  - A credential in the company settings raises `SECompanyLevelCredentialError`, and its value is never in the message or the logs (use caplog).\n  - A range in `extends` raises `SEHarnessConfigInvalidExtends`.\n  - A company `rules.packs` that adds a pack is accepted.\n\nUse `tmp_path` and real files, never mocks (AGENT.md Tests). Copy the valid `harness.yaml` data from `tests/core/config/test_harness_config_file.py`. Tests may fail only on the imports of the new modules.\n\nInterface (the tests and the code meet on it): Module hscaffold.core.file.digest.digest\n  class FolderDigest\n    ALGORITHM: ClassVar[str] = \"sha256\"\n    IGNORED: ClassVar[Tuple[str, ...]] = (\".git\",)\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def files(self, folder: Path) -> List[str]  # sorted POSIX paths of the regular files below folder, none with an IGNORED part; raises SEFolderDigestLinkError for a symbolic link\n    def hash_of(self, folder: Path) -> str  # \"sha256:\" + hex digest; for each file of files() in order it feeds the POSIX path in UTF-8, b\"\\0\", the size in bytes as ASCII decimal, b\"\\0\", then the bytes (the algorithm PackStore.hash_of uses today, so both give the same hash); raises SEFolderDigestReadError when a file cannot be read\nModule hscaffold.core.file.digest.exception  (sorted __all__, from folder_digest_errors.py)\n  class SEFolderDigestError(SEError)\n  class SEFolderDigestLinkError(SEFolderDigestError)\n  class SEFolderDigestReadError(SEFolderDigestError)\n\nModule hscaffold.core.config.company.company\n  class CompanyLevelFile\n    LOCK_FILE: ClassVar[str] = \"hscaffold.lock\"\n    STORE_PARTS: ClassVar[Tuple[str, ...]] = (\".hscaffold\", \"packs\", \"company\")\n    def __init__(self, root: Path, digest: Optional[FolderDigest] = None, logger: Optional[Logger] = None) -> None  # attributes root, digest, logger\n    def folder(self, name: str) -> Path  # root / \".hscaffold\" / \"packs\" / \"company\" / name\n    def pin(self, reference: CompanyReference) -> PackPin  # reads root/hscaffold.lock as UTF-8 YAML validated by PackLock (hscaffold.model.extension.registry.source.lock.lock) and gives its one pin of kind PackKind.COMPANY; SECompanyLevelPinError when the lock is missing, unreadable or invalid, holds no company pin, or the pin's source differs from reference.url or its version from reference.version (cause names extends and the lock, action \"Run hscaffold company update.\"); SECompanyLevelUnsignedError when pin.signed is False\n    def parse(self, folder: Path, source: str, name: str) -> CompanyConfig  # reads folder/harness.yaml (CompanyConfig.FILE_NAME) as a UTF-8 YAML mapping (an empty file is {}), takes CompanyConfig.LOCKED_KEY out as locked, keeps the rest as settings, sets overrides to the POSIX path of folder/overrides relative to root when that folder exists below root, else None; SECompanyLevelUnreadableError when the file is missing, unreadable, not UTF-8, not YAML or no mapping; a SEInvalidCompanyConfigException becomes SECompanyLevelInvalidError whose cause names the file and the model's cause, raised from it\n    def read(self, reference: CompanyReference) -> CompanyConfig  # pin(reference), then digest.hash_of(folder(pin.name)) must equal pin.hash, else SECompanyLevelHashError naming the folder and the lock; then parse(folder(pin.name), reference.text, pin.name)\nModule hscaffold.core.config.company.exception  (sorted __all__, from company_level_errors.py)\n  class SECompanyLevelError(SEError)\n  class SECompanyLevelCredentialError(SECompanyLevelError)\n  class SECompanyLevelHashError(SECompanyLevelError)\n  class SECompanyLevelInvalidError(SECompanyLevelError)\n  class SECompanyLevelLockedKeyError(SECompanyLevelError)\n  class SECompanyLevelPinError(SECompanyLevelError)\n  class SECompanyLevelUnreadableError(SECompanyLevelError)\n  class SECompanyLevelUnsignedError(SECompanyLevelError)\n\nModule hscaffold.core.config.file, class HarnessConfigFile (other methods unchanged):\n  def load(self, path: Path) -> HarnessConfig  # as today when the parsed data has no \"extends\" (D47); with \"extends\": the reference is checked by HarnessConfig's rule (SEHarnessConfigInvalidExtends, its cause naming the path, as for other invalid fields), the company is CompanyLevelFile(path.parent).read(reference), and the result is resolve(data, company); every SECompanyLevelError passes out unchanged\n  def resolve(self, data: JsonValue, company: Optional[CompanyConfig]) -> HarnessConfig  # company None: validate(data); else refuses a credential in company.settings with SECompanyLevelCredentialError naming the key and company.source, never the value; refuses each key path of the project's data (every mapping key at every depth, dotted) for which company.is_locked(path) is True with SECompanyLevelLockedKeyError naming the key and company.source; then deep-merges the company's settings under the project's data (the project wins per key at every depth, a list replaced whole) and returns validate(merged)\nUsed models: CompanyReference (hscaffold.model.core.config.company.reference.reference), CompanyConfig (hscaffold.model.core.config.company.company), PackPin, PackLock, PackKind (hscaffold.model.extension.registry.source...), SEHarnessConfigInvalidExtends (hscaffold.model.core.config.harness.config.exception).",
    "done_when": "`uv run pytest tests/core/file/digest tests/core/config/company tests/core/config/file --collect-only -q` runs, and its only errors are ImportErrors of the modules the interface pins. `uv run ruff check` on the four files passes.",
    "interface": "Module hscaffold.core.file.digest.digest\n  class FolderDigest\n    ALGORITHM: ClassVar[str] = \"sha256\"\n    IGNORED: ClassVar[Tuple[str, ...]] = (\".git\",)\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def files(self, folder: Path) -> List[str]  # sorted POSIX paths of the regular files below folder, none with an IGNORED part; raises SEFolderDigestLinkError for a symbolic link\n    def hash_of(self, folder: Path) -> str  # \"sha256:\" + hex digest; for each file of files() in order it feeds the POSIX path in UTF-8, b\"\\0\", the size in bytes as ASCII decimal, b\"\\0\", then the bytes (the algorithm PackStore.hash_of uses today, so both give the same hash); raises SEFolderDigestReadError when a file cannot be read\nModule hscaffold.core.file.digest.exception  (sorted __all__, from folder_digest_errors.py)\n  class SEFolderDigestError(SEError)\n  class SEFolderDigestLinkError(SEFolderDigestError)\n  class SEFolderDigestReadError(SEFolderDigestError)\n\nModule hscaffold.core.config.company.company\n  class CompanyLevelFile\n    LOCK_FILE: ClassVar[str] = \"hscaffold.lock\"\n    STORE_PARTS: ClassVar[Tuple[str, ...]] = (\".hscaffold\", \"packs\", \"company\")\n    def __init__(self, root: Path, digest: Optional[FolderDigest] = None, logger: Optional[Logger] = None) -> None  # attributes root, digest, logger\n    def folder(self, name: str) -> Path  # root / \".hscaffold\" / \"packs\" / \"company\" / name\n    def pin(self, reference: CompanyReference) -> PackPin  # reads root/hscaffold.lock as UTF-8 YAML validated by PackLock (hscaffold.model.extension.registry.source.lock.lock) and gives its one pin of kind PackKind.COMPANY; SECompanyLevelPinError when the lock is missing, unreadable or invalid, holds no company pin, or the pin's source differs from reference.url or its version from reference.version (cause names extends and the lock, action \"Run hscaffold company update.\"); SECompanyLevelUnsignedError when pin.signed is False\n    def parse(self, folder: Path, source: str, name: str) -> CompanyConfig  # reads folder/harness.yaml (CompanyConfig.FILE_NAME) as a UTF-8 YAML mapping (an empty file is {}), takes CompanyConfig.LOCKED_KEY out as locked, keeps the rest as settings, sets overrides to the POSIX path of folder/overrides relative to root when that folder exists below root, else None; SECompanyLevelUnreadableError when the file is missing, unreadable, not UTF-8, not YAML or no mapping; a SEInvalidCompanyConfigException becomes SECompanyLevelInvalidError whose cause names the file and the model's cause, raised from it\n    def read(self, reference: CompanyReference) -> CompanyConfig  # pin(reference), then digest.hash_of(folder(pin.name)) must equal pin.hash, else SECompanyLevelHashError naming the folder and the lock; then parse(folder(pin.name), reference.text, pin.name)\nModule hscaffold.core.config.company.exception  (sorted __all__, from company_level_errors.py)\n  class SECompanyLevelError(SEError)\n  class SECompanyLevelCredentialError(SECompanyLevelError)\n  class SECompanyLevelHashError(SECompanyLevelError)\n  class SECompanyLevelInvalidError(SECompanyLevelError)\n  class SECompanyLevelLockedKeyError(SECompanyLevelError)\n  class SECompanyLevelPinError(SECompanyLevelError)\n  class SECompanyLevelUnreadableError(SECompanyLevelError)\n  class SECompanyLevelUnsignedError(SECompanyLevelError)\n\nModule hscaffold.core.config.file, class HarnessConfigFile (other methods unchanged):\n  def load(self, path: Path) -> HarnessConfig  # as today when the parsed data has no \"extends\" (D47); with \"extends\": the reference is checked by HarnessConfig's rule (SEHarnessConfigInvalidExtends, its cause naming the path, as for other invalid fields), the company is CompanyLevelFile(path.parent).read(reference), and the result is resolve(data, company); every SECompanyLevelError passes out unchanged\n  def resolve(self, data: JsonValue, company: Optional[CompanyConfig]) -> HarnessConfig  # company None: validate(data); else refuses a credential in company.settings with SECompanyLevelCredentialError naming the key and company.source, never the value; refuses each key path of the project's data (every mapping key at every depth, dotted) for which company.is_locked(path) is True with SECompanyLevelLockedKeyError naming the key and company.source; then deep-merges the company's settings under the project's data (the project wins per key at every depth, a list replaced whole) and returns validate(merged)\nUsed models: CompanyReference (hscaffold.model.core.config.company.reference.reference), CompanyConfig (hscaffold.model.core.config.company.company), PackPin, PackLock, PackKind (hscaffold.model.extension.registry.source...), SEHarnessConfigInvalidExtends (hscaffold.model.core.config.harness.config.exception).",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: company override layer under the project's overrides",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/managed/override/company/test_company.py"
    ],
    "brief": "Write `TestCompanyOverrideFolder` for the engine class of the interface. Specifications: REQ-T01-13 criterion 4 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). BR-F3-11, example \"The company's override of the planner, the project's extend override of it\" (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md). UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md). I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md).\n\nCases, with real files under `tmp_path`, written the way `tests/engine/managed/override/override/helpers.py` writes overrides:\n- no override at either level: the text is unchanged;\n- a company override only: it is applied;\n- a project `replace`: it wins whole over the company's;\n- a project `extend` with a company override: the project's text is on top of the company's result;\n- a project `extend` with no company override: the same as `OverrideFolder` today;\n- `report.layers` lists the company layer and then the project layer, with each file's sha256;\n- a project `replace` lists only its own layer;\n- an invalid override at either level is skipped with a warning;\n- orphans are the union of both folders, sorted;\n- neutral targets are left as `OverrideFolder` leaves them.\n\nTests may fail only on the import of the new module.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.managed.override.company.company\n  class CompanyOverrideFolder(OverrideFolder)  # OverrideFolder of hscaffold.engine.managed.override.override\n    def __init__(self, root: Path, company_folder: str, folder: Optional[str] = None, comment_styles: Optional[Mapping[str, CommentStyle]] = None, app_config: Optional[AppConfigFile] = None, team_owned: Optional[Iterable[str]] = None, logger: Optional[Logger] = None) -> None\n      # company_folder: POSIX path, relative to root, of the company's overrides folder (CompanyConfig.overrides); the project's folder is folder (OverrideFolder.DEFAULT_FOLDER when None)\n      # attribute company (OverrideFolder): OverrideFolder(root, folder=company_folder, comment_styles=comment_styles, app_config=app_config, team_owned=team_owned)\n    def merge_all(self, rendered: Mapping[str, str]) -> OverrideReport\n      # for each target in sorted order, a neutral target (is_neutral) is kept as rendered, as OverrideFolder does; otherwise project = self.read(path), company = self.company.read(path):\n      #   neither -> rendered text, not applied\n      #   company only -> self.company.merge_override(rendered, company)\n      #   project replace -> the project's merge over the rendered text, the company ignored\n      #   project extend -> the company's result (or the rendered text when no company override), then the project's extend on top\n      # applied lists every target with at least one merged override; layers[target] = [OverrideLayer(path=<folder>/<target>, hash=\"sha256:\" + hex of the override file's bytes)] for each merged override, the company's first, then the project's\n      # a SEOverrideInvalid at either level puts the target in skipped with its cause and logs a WARNING, as OverrideFolder.merge_all does\n      # orphans = sorted union of self.orphans(rendered) and self.company.orphans(rendered)\nUsed: OverrideReport (hscaffold.model.engine.managed.override.report) with its new field layers: Dict[str, List[OverrideLayer]]; OverrideLayer (hscaffold.model.engine.managed.override.layer.layer) with path: str and hash: str; OverrideMode (hscaffold.model.engine.managed.override.enums).",
    "done_when": "`uv run pytest tests/engine/managed/override/company --collect-only -q` runs, and its only error is the ImportError of `hscaffold.engine.managed.override.company.company`. `uv run ruff check` on the file passes.",
    "interface": "Module hscaffold.engine.managed.override.company.company\n  class CompanyOverrideFolder(OverrideFolder)  # OverrideFolder of hscaffold.engine.managed.override.override\n    def __init__(self, root: Path, company_folder: str, folder: Optional[str] = None, comment_styles: Optional[Mapping[str, CommentStyle]] = None, app_config: Optional[AppConfigFile] = None, team_owned: Optional[Iterable[str]] = None, logger: Optional[Logger] = None) -> None\n      # company_folder: POSIX path, relative to root, of the company's overrides folder (CompanyConfig.overrides); the project's folder is folder (OverrideFolder.DEFAULT_FOLDER when None)\n      # attribute company (OverrideFolder): OverrideFolder(root, folder=company_folder, comment_styles=comment_styles, app_config=app_config, team_owned=team_owned)\n    def merge_all(self, rendered: Mapping[str, str]) -> OverrideReport\n      # for each target in sorted order, a neutral target (is_neutral) is kept as rendered, as OverrideFolder does; otherwise project = self.read(path), company = self.company.read(path):\n      #   neither -> rendered text, not applied\n      #   company only -> self.company.merge_override(rendered, company)\n      #   project replace -> the project's merge over the rendered text, the company ignored\n      #   project extend -> the company's result (or the rendered text when no company override), then the project's extend on top\n      # applied lists every target with at least one merged override; layers[target] = [OverrideLayer(path=<folder>/<target>, hash=\"sha256:\" + hex of the override file's bytes)] for each merged override, the company's first, then the project's\n      # a SEOverrideInvalid at either level puts the target in skipped with its cause and logs a WARNING, as OverrideFolder.merge_all does\n      # orphans = sorted union of self.orphans(rendered) and self.company.orphans(rendered)\nUsed: OverrideReport (hscaffold.model.engine.managed.override.report) with its new field layers: Dict[str, List[OverrideLayer]]; OverrideLayer (hscaffold.model.engine.managed.override.layer.layer) with path: str and hash: str; OverrideMode (hscaffold.model.engine.managed.override.enums).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: company pins, choice, update and the doctor's newer-version check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/company/helpers.py",
      "tests/module/lifecycle/company/conftest.py",
      "tests/module/lifecycle/company/pin/test_pin.py",
      "tests/module/lifecycle/company/choice/test_choice.py",
      "tests/module/lifecycle/company/update/test_update.py",
      "tests/module/lifecycle/company/exception/test_company_errors.py",
      "tests/module/lifecycle/doctor/company/test_company.py"
    ],
    "brief": "Write the module tests of the interface. Specifications: REQ-T01-13 criteria 1, 5, 6 and 7 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md). BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md). E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md). REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md). I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations).\n\n`helpers.py` builds a local Git repository holding a company configuration with signed tags: a pack manifest of kind `company`, `harness.yaml`, `overrides/`, and optionally `hscaffold.lock` pinning another pack. Reuse the way the tests of `tests/extension/registry/source/` sign and tag pack repositories; read them first. It also writes a project `harness.yaml` that extends it. Import it by full path (`tests.module.lifecycle.company.helpers`) from the doctor test too.\n\n- `TestCompanyPins`: `missing` and `install` add the company's pins the project lacks. A project pin of the same kind and name is never replaced.\n- `TestCompanyChoice`, with a scripted TerminalConsole the way `tests/module/setup/wizard/step/` scripts one:\n  - no terminal: None, and nothing is written;\n  - \"no\": None;\n  - a URL then a confirmation: the newest fitting signed tag is installed and `extends` gives `url@tag`;\n  - a declined preview: discarded, nothing written;\n  - a refused source: a warning, then None;\n  - `undo` removes the pin and its folder.\n- `TestCompanyUpdate`:\n  - `newer` returns None when the project is up to date;\n  - a newer signed tag whose engine range fits is offered;\n  - `changes` lists the changed resolved keys and the added, changed or removed override files;\n  - `update` writes nothing until confirmed and writes nothing with no terminal (ExitCode.CANCELLED);\n  - once confirmed, the lock holds the new version with `previous` set to the old one, `harness.yaml` holds the new `extends`, and the output says the change goes through a pull request;\n  - `update(rollback=True)` goes back to the previous pin;\n  - without `extends`, it fails with the not-extended message.\n- `test_company_errors.py`: the module's errors exist and subclass `SECompanyError`.\n- `TestCompanyVersionCheck`:\n  - no `extends` gives `[]`;\n  - a newer tag gives one WARN check naming `hscaffold company update`;\n  - up to date gives `[]`;\n  - an unreachable source gives one WARN check and never raises.\n\nUse real Git and real files, never `unittest.mock` (AGENT.md Tests). Run coroutines through `asyncio.run` (the async-test rule). Skip only where Git or a signing tool is missing, as the existing source tests do. Tests may fail only on the imports of the new modules.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.lifecycle.company.exception  (sorted __all__, from company_errors.py)\n  class SECompanyError(SEError)\n  class SECompanyNoPreviousError(SECompanyError)  # a rollback with no previous pin\n  class SECompanyNotExtendedError(SECompanyError)  # harness.yaml has no extends\n\nModule hscaffold.module.lifecycle.company.pin.pin\n  class CompanyPins\n    def __init__(self, root: Path, source: Optional[PackSource] = None, locks: Optional[PackLockFile] = None, logger: Optional[Logger] = None) -> None\n    def missing(self, company_folder: Path) -> List[PackPin]  # the pins of company_folder/hscaffold.lock (PackLockFile.read(company_folder)) whose kind and name the project's lock (PackSource.pinned()) does not hold, never a PackKind.COMPANY pin; [] when the company has no lock\n    async def install(self, company_folder: Path) -> List[PackPin]  # for each missing pin: preview = await PackSource.preview(pin.kind, pin.source, pin.version), then PackSource.install(preview); returns the installed pins; a project pin is never replaced\n\nModule hscaffold.module.lifecycle.company.choice.choice\n  class CompanyChoice\n    QUESTION: ClassVar[str] = \"Does your company have a shared configuration?\"\n    URL_PROMPT: ClassVar[str] = \"Git URL of the shared configuration\"\n    def __init__(self, root: Path, console: TerminalConsole, source: Optional[PackSource] = None, pins: Optional[CompanyPins] = None, logger: Optional[Logger] = None) -> None\n    def extends(self, pin: PackPin) -> str  # CompanyReference(url=pin.source, version=pin.version).text\n    def undo(self, pin: PackPin) -> None  # PackSource.remove(PackKind.COMPANY, pin.name), after a cancelled setup\n    async def choose(self) -> Optional[PackPin]  # no interactive terminal -> None, nothing written; asks QUESTION (ConfirmPrompt), \"no\" -> None; asks URL_PROMPT (TextPrompt); preview = await PackSource.preview(PackKind.COMPANY, url, None) (the newest signed tag whose engine range fits); shows its version, licence and file count; asks to confirm; declined -> PackSource.discard(preview), None; confirmed -> pin = PackSource.install(preview), await CompanyPins.install(store folder of the pin), returns pin; a SEPackSourceError is shown as a WARNING line and gives None\n\nModule hscaffold.module.lifecycle.company.update.update\n  class CompanyUpdate\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, config_file: Optional[HarnessConfigFile] = None, levels: Optional[CompanyLevelFile] = None, source: Optional[PackSource] = None, pins: Optional[CompanyPins] = None, logger: Optional[Logger] = None) -> None\n    def changes(self, preview: PackPreview) -> CompanyChange  # CompanyChange(source, current=pinned version, offered=preview.pin.version, keys=dotted paths whose value differs between HarnessConfigFile.resolve(project data, pinned company) and resolve(project data, CompanyLevelFile.parse(preview.checkout, offered text, name)), files=override targets added, changed or removed between the two overrides folders, compared by FolderDigest)\n    async def newer(self) -> Optional[PackPreview]  # SECompanyNotExtendedError without extends; preview of the newest signed tag of the company source whose engine range fits; None (the preview discarded) when its version is the pinned one\n    async def update(self, rollback: bool = False) -> ExitCode  # without extends: the error shown, a failure code; rollback: the pin's previous version previewed (SECompanyNoPreviousError shown when none); else newer(), None -> an \"up to date\" line, ExitCode.SUCCESS, nothing written; shows changes(preview), asks to confirm; no terminal or declined -> preview discarded, nothing written, ExitCode.CANCELLED; confirmed -> PackSource.install(preview) (the lock keeps the old version in pin.previous), await CompanyPins.install(...), HarnessConfigFile.write_keys({\"extends\": new text}, root / \"harness.yaml\"), a line saying the change reaches the project through a pull request and naming harness.yaml, hscaffold.lock and the store folder; ExitCode.SUCCESS\n\nModule hscaffold.module.lifecycle.doctor.company.company\n  class CompanyVersionCheck\n    SUBJECT: ClassVar[str] = \"company configuration\"\n    def __init__(self, root: Path, update: Optional[CompanyUpdate] = None, logger: Optional[Logger] = None) -> None\n    async def checks(self, config: HarnessConfig) -> List[DoctorCheck]  # config.company None -> []; a newer version -> one DoctorCheck(section=CheckSection.PROJECT_SCOPE, status=CheckStatus.WARN, subject=SUBJECT, ...) naming the source, the pinned and the newer version and \"hscaffold company update\"; up to date -> []; a SEPackSourceError or SECompanyError -> one WARN check, never raised\nhscaffold.module.lifecycle.doctor.doctor.Doctor gains the constructor parameter company: Optional[CompanyVersionCheck] = None, after withdrawals and before logger, defaulting to CompanyVersionCheck(roots.of(AiToolScope.PROJECT)); diagnose() adds await self.company.checks(config) beside the withdrawal checks; a SECompanyLevelError raised by HarnessConfigFile.load is reported as a refused harness.yaml.\nUsed: PackSource, PackLockFile, PackStore (hscaffold.extension.registry.source...), PackPin, PackPreview, PackKind.COMPANY (hscaffold.model.extension.registry.source...), CompanyReference, CompanyConfig, CompanyLevelFile.parse/read/pin/folder (hscaffold.core.config.company.company), HarnessConfigFile.read_data/resolve/write_keys (hscaffold.core.config.file), FolderDigest (hscaffold.core.file.digest.digest), CompanyChange (hscaffold.model.module.lifecycle.company.change.change), ExitCode (hscaffold.core.exception.enums).",
    "done_when": "`uv run pytest tests/module/lifecycle/company tests/module/lifecycle/doctor/company --collect-only -q` runs, and its only errors are ImportErrors of the modules the interface pins. `uv run ruff check` on the seven files passes.",
    "interface": "Module hscaffold.module.lifecycle.company.exception  (sorted __all__, from company_errors.py)\n  class SECompanyError(SEError)\n  class SECompanyNoPreviousError(SECompanyError)  # a rollback with no previous pin\n  class SECompanyNotExtendedError(SECompanyError)  # harness.yaml has no extends\n\nModule hscaffold.module.lifecycle.company.pin.pin\n  class CompanyPins\n    def __init__(self, root: Path, source: Optional[PackSource] = None, locks: Optional[PackLockFile] = None, logger: Optional[Logger] = None) -> None\n    def missing(self, company_folder: Path) -> List[PackPin]  # the pins of company_folder/hscaffold.lock (PackLockFile.read(company_folder)) whose kind and name the project's lock (PackSource.pinned()) does not hold, never a PackKind.COMPANY pin; [] when the company has no lock\n    async def install(self, company_folder: Path) -> List[PackPin]  # for each missing pin: preview = await PackSource.preview(pin.kind, pin.source, pin.version), then PackSource.install(preview); returns the installed pins; a project pin is never replaced\n\nModule hscaffold.module.lifecycle.company.choice.choice\n  class CompanyChoice\n    QUESTION: ClassVar[str] = \"Does your company have a shared configuration?\"\n    URL_PROMPT: ClassVar[str] = \"Git URL of the shared configuration\"\n    def __init__(self, root: Path, console: TerminalConsole, source: Optional[PackSource] = None, pins: Optional[CompanyPins] = None, logger: Optional[Logger] = None) -> None\n    def extends(self, pin: PackPin) -> str  # CompanyReference(url=pin.source, version=pin.version).text\n    def undo(self, pin: PackPin) -> None  # PackSource.remove(PackKind.COMPANY, pin.name), after a cancelled setup\n    async def choose(self) -> Optional[PackPin]  # no interactive terminal -> None, nothing written; asks QUESTION (ConfirmPrompt), \"no\" -> None; asks URL_PROMPT (TextPrompt); preview = await PackSource.preview(PackKind.COMPANY, url, None) (the newest signed tag whose engine range fits); shows its version, licence and file count; asks to confirm; declined -> PackSource.discard(preview), None; confirmed -> pin = PackSource.install(preview), await CompanyPins.install(store folder of the pin), returns pin; a SEPackSourceError is shown as a WARNING line and gives None\n\nModule hscaffold.module.lifecycle.company.update.update\n  class CompanyUpdate\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, config_file: Optional[HarnessConfigFile] = None, levels: Optional[CompanyLevelFile] = None, source: Optional[PackSource] = None, pins: Optional[CompanyPins] = None, logger: Optional[Logger] = None) -> None\n    def changes(self, preview: PackPreview) -> CompanyChange  # CompanyChange(source, current=pinned version, offered=preview.pin.version, keys=dotted paths whose value differs between HarnessConfigFile.resolve(project data, pinned company) and resolve(project data, CompanyLevelFile.parse(preview.checkout, offered text, name)), files=override targets added, changed or removed between the two overrides folders, compared by FolderDigest)\n    async def newer(self) -> Optional[PackPreview]  # SECompanyNotExtendedError without extends; preview of the newest signed tag of the company source whose engine range fits; None (the preview discarded) when its version is the pinned one\n    async def update(self, rollback: bool = False) -> ExitCode  # without extends: the error shown, a failure code; rollback: the pin's previous version previewed (SECompanyNoPreviousError shown when none); else newer(), None -> an \"up to date\" line, ExitCode.SUCCESS, nothing written; shows changes(preview), asks to confirm; no terminal or declined -> preview discarded, nothing written, ExitCode.CANCELLED; confirmed -> PackSource.install(preview) (the lock keeps the old version in pin.previous), await CompanyPins.install(...), HarnessConfigFile.write_keys({\"extends\": new text}, root / \"harness.yaml\"), a line saying the change reaches the project through a pull request and naming harness.yaml, hscaffold.lock and the store folder; ExitCode.SUCCESS\n\nModule hscaffold.module.lifecycle.doctor.company.company\n  class CompanyVersionCheck\n    SUBJECT: ClassVar[str] = \"company configuration\"\n    def __init__(self, root: Path, update: Optional[CompanyUpdate] = None, logger: Optional[Logger] = None) -> None\n    async def checks(self, config: HarnessConfig) -> List[DoctorCheck]  # config.company None -> []; a newer version -> one DoctorCheck(section=CheckSection.PROJECT_SCOPE, status=CheckStatus.WARN, subject=SUBJECT, ...) naming the source, the pinned and the newer version and \"hscaffold company update\"; up to date -> []; a SEPackSourceError or SECompanyError -> one WARN check, never raised\nhscaffold.module.lifecycle.doctor.doctor.Doctor gains the constructor parameter company: Optional[CompanyVersionCheck] = None, after withdrawals and before logger, defaulting to CompanyVersionCheck(roots.of(AiToolScope.PROJECT)); diagnose() adds await self.company.checks(config) beside the withdrawal checks; a SECompanyLevelError raised by HarnessConfigFile.load is reported as a refused harness.yaml.\nUsed: PackSource, PackLockFile, PackStore (hscaffold.extension.registry.source...), PackPin, PackPreview, PackKind.COMPANY (hscaffold.model.extension.registry.source...), CompanyReference, CompanyConfig, CompanyLevelFile.parse/read/pin/folder (hscaffold.core.config.company.company), HarnessConfigFile.read_data/resolve/write_keys (hscaffold.core.config.file), FolderDigest (hscaffold.core.file.digest.digest), CompanyChange (hscaffold.model.module.lifecycle.company.change.change), ExitCode (hscaffold.core.exception.enums).",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: company overrides in generation and upgrade, and the end-to-end company sample",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/setup/generation/pack/test_set.py",
      "tests/module/setup/generation/step/file/company/test_company.py",
      "tests/module/lifecycle/upgrade/render/test_company.py",
      "tests/e2e/company/conftest.py",
      "tests/e2e/company/test_company.py"
    ],
    "brief": "Write the wiring tests and the end-to-end sample of REQ-T01-13's Tests section and of TICKET criterion 9. Specifications: REQ-T01-13 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md). UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md). I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- `test_set.py`: extend it. `PackSet.overrides` gives a plain `OverrideFolder` without `extends`, or when the company has no overrides folder, and a `CompanyOverrideFolder` with one.\n- `step/file/company/test_company.py`, `TestCompanyLayers`: the managed files of a render carry `layers` (company, then project, with hashes). `override` keeps the project's path only when the project's own override was merged. This sub-folder exists because `tests/module/setup/generation/step/file` holds five files already.\n- `upgrade/render/test_company.py`: the same for the upgrade render.\n- `tests/e2e/company/`: one local Git repository holds a signed company configuration, and two sample projects extend it. Check that:\n  - a company pin and a company override reach both projects;\n  - a project key wins over an unlocked company key and is refused on a locked one, the refusal naming the key and the source;\n  - a company configuration that turns the plan approval off is refused;\n  - `doctor` reports a newer tag, and `company update` takes it after its preview;\n  - a project with no `extends` is unchanged.\n\n  Build the signed repository the way `tests/extension/registry/source/` does. Use `tmp_path`. Run coroutines with `asyncio.run`. Tests may fail only on the imports of the new modules.\n\nInterface (the tests and the code meet on it): hscaffold.module.setup.generation.pack.set.PackSet.overrides(self, config: HarnessConfig, root: Path) -> OverrideFolder\n  # without config.company: OverrideFolder(root, comment_styles=self._comment_styles(config)), as today\n  # with config.company: company = CompanyLevelFile(root).read(config.company); company.overrides None -> the plain OverrideFolder; else CompanyOverrideFolder(root, company_folder=company.overrides, comment_styles=self._comment_styles(config))\n  # Raises SEPackSetPackInvalid as today, and the SECompanyLevelError of CompanyLevelFile.read\nhscaffold.module.setup.generation.step.file.file (the method that merges the overrides and builds the ManagedFile list) and hscaffold.module.lifecycle.upgrade.render.render (the same step of the upgrade): each ManagedFile(path=..., tool=..., kind=..., template=..., override=..., layers=report.layers.get(path)); override is f\"{OverrideFolder.DEFAULT_FOLDER}/{path}\" only when the project's own override was merged, that is path in report.applied and either report.layers has no entry for path or one of its layers has that path; else None\nUsed by the end-to-end tests:\n  HarnessConfigFile().load(path: Path) -> HarnessConfig (hscaffold.core.config.file): resolves the company named by extends; SECompanyLevelLockedKeyError (hscaffold.core.config.company.exception) for a project value under a locked key, naming the key and the company source; SECompanyLevelInvalidError for a company key it may not hold\n  CompanyOverrideFolder(root: Path, company_folder: str, folder: Optional[str] = None, comment_styles=None, app_config=None, team_owned=None, logger=None) (hscaffold.engine.managed.override.company.company), merge_all(rendered: Mapping[str, str]) -> OverrideReport with layers: Dict[str, List[OverrideLayer]]\n  ManagedFile.layers: Optional[List[OverrideLayer]] (hscaffold.model.engine.managed.file.file); OverrideLayer(path: str, hash: str) (hscaffold.model.engine.managed.override.layer.layer)\n  CompanyUpdate(root: Path, console: Optional[TerminalConsole] = None, ...).update(rollback: bool = False) -> ExitCode, async; .newer() -> Optional[PackPreview], async (hscaffold.module.lifecycle.company.update.update)\n  CompanyVersionCheck(root: Path, update=None, logger=None).checks(config: HarnessConfig) -> List[DoctorCheck], async (hscaffold.module.lifecycle.doctor.company.company)\n  CompanyPins(root: Path, ...).install(company_folder: Path) -> List[PackPin], async (hscaffold.module.lifecycle.company.pin.pin)\n  PackSource(root).preview(PackKind.COMPANY, source, version) and install(preview) (hscaffold.extension.registry.source.source); PackKind.COMPANY = \"company\"",
    "done_when": "`uv run pytest tests/module/setup/generation/pack/test_set.py tests/module/setup/generation/step/file/company tests/module/lifecycle/upgrade/render/test_company.py tests/e2e/company --collect-only -q` runs, and its only errors are ImportErrors of the modules this ticket adds. `uv run ruff check` on the five files passes.",
    "interface": "hscaffold.module.setup.generation.pack.set.PackSet.overrides(self, config: HarnessConfig, root: Path) -> OverrideFolder\n  # without config.company: OverrideFolder(root, comment_styles=self._comment_styles(config)), as today\n  # with config.company: company = CompanyLevelFile(root).read(config.company); company.overrides None -> the plain OverrideFolder; else CompanyOverrideFolder(root, company_folder=company.overrides, comment_styles=self._comment_styles(config))\n  # Raises SEPackSetPackInvalid as today, and the SECompanyLevelError of CompanyLevelFile.read\nhscaffold.module.setup.generation.step.file.file (the method that merges the overrides and builds the ManagedFile list) and hscaffold.module.lifecycle.upgrade.render.render (the same step of the upgrade): each ManagedFile(path=..., tool=..., kind=..., template=..., override=..., layers=report.layers.get(path)); override is f\"{OverrideFolder.DEFAULT_FOLDER}/{path}\" only when the project's own override was merged, that is path in report.applied and either report.layers has no entry for path or one of its layers has that path; else None\nUsed by the end-to-end tests:\n  HarnessConfigFile().load(path: Path) -> HarnessConfig (hscaffold.core.config.file): resolves the company named by extends; SECompanyLevelLockedKeyError (hscaffold.core.config.company.exception) for a project value under a locked key, naming the key and the company source; SECompanyLevelInvalidError for a company key it may not hold\n  CompanyOverrideFolder(root: Path, company_folder: str, folder: Optional[str] = None, comment_styles=None, app_config=None, team_owned=None, logger=None) (hscaffold.engine.managed.override.company.company), merge_all(rendered: Mapping[str, str]) -> OverrideReport with layers: Dict[str, List[OverrideLayer]]\n  ManagedFile.layers: Optional[List[OverrideLayer]] (hscaffold.model.engine.managed.file.file); OverrideLayer(path: str, hash: str) (hscaffold.model.engine.managed.override.layer.layer)\n  CompanyUpdate(root: Path, console: Optional[TerminalConsole] = None, ...).update(rollback: bool = False) -> ExitCode, async; .newer() -> Optional[PackPreview], async (hscaffold.module.lifecycle.company.update.update)\n  CompanyVersionCheck(root: Path, update=None, logger=None).checks(config: HarnessConfig) -> List[DoctorCheck], async (hscaffold.module.lifecycle.doctor.company.company)\n  CompanyPins(root: Path, ...).install(company_folder: Path) -> List[PackPin], async (hscaffold.module.lifecycle.company.pin.pin)\n  PackSource(root).preview(PackKind.COMPANY, source, version) and install(preview) (hscaffold.extension.registry.source.source); PackKind.COMPANY = \"company\"",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: the company question of init's wizard and of adopt",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/setup/wizard/step/company/test_step.py",
      "tests/module/setup/wizard/wizard/test_company.py",
      "tests/module/adoption/review/step/test_step.py",
      "tests/module/adoption/install/config/test_config.py",
      "tests/module/setup/wizard/step/company/fixed_choice.py"
    ],
    "brief": "Write the tests of the wizard and adopt wiring of the interface. Specification: REQ-T01-13 criteria 7 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md), and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- `step/company/test_step.py`, `TestCompanyStep`: the step sets `answers.extends` from a chosen pin and leaves it None when declined. `undo` removes the installed pin.\n- `wizard/test_company.py`, `TestCompanyQuestion`:\n  - the question comes after the five numbered steps and before the summary;\n  - the \"Step N of 5\" headers are unchanged;\n  - `build_config` writes `extends` when set and leaves it out of `harness.yaml` when None;\n  - a setup cancelled after the pin was installed removes it, so \"Setup cancelled. Nothing was written.\" stays true.\n- `review/step/test_step.py`: extend it. After a review that is not cancelled, `state.extends` is the choice's text. A cancelled review asks nothing.\n- `install/config/test_config.py`: extend it. `build(state)` puts `state.extends` into `HarnessConfig.extends`, and None leaves it out.\n\nTo test the steps without a network, give them a real `CompanyChoice` subclass written in the test folder that returns a fixed `PackPin`. Script the console the way the existing wizard tests do. Use no `unittest.mock`. Tests may fail only on the imports of the new modules.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.setup.wizard.step.company.company\n  class CompanyStep  # not a WizardStep: it has no number, so the \"Step N of 5\" headers stay\n    TITLE: ClassVar[str] = \"Shared configuration\"\n    def __init__(self, console: TerminalConsole, folder: Path, choice: Optional[CompanyChoice] = None, logger: Optional[Logger] = None) -> None  # choice defaults to CompanyChoice(folder, console); attribute pin: Optional[PackPin] = None\n    def undo(self) -> None  # after a cancelled setup, choice.undo(self.pin) when a pin was installed, then pin = None; nothing otherwise\n    async def choose(self, answers: WizardAnswers) -> WizardAnswers  # writes its TITLE header, pin = await choice.choose(); returns answers.model_copy(update={\"extends\": choice.extends(pin)}) when a pin was chosen, else answers unchanged\nhscaffold.module.setup.wizard.wizard.SetupWizard: the constructor gains company: Optional[CompanyStep] = None before logger (default CompanyStep(self.console, self.folder)); the flow asks it after the five numbered steps and before the summary (run with asyncio.run where the flow is synchronous); on a cancellation after it, company.undo() is called before CANCELLED_LINE; build_config(answers) sets extends=answers.extends (left out of harness.yaml when None)\nhscaffold.module.adoption.review.step.step.ReviewStep.perform(): after a review that is not cancelled, pin = await CompanyChoice(self.state.root, self.console).choose() and self.state.extends = CompanyChoice.extends(pin) when a pin was chosen; a cancelled review asks nothing\nhscaffold.module.adoption.install.config.config (its build(self, state: AdoptState) -> HarnessConfig): the HarnessConfig gets extends=state.extends\nUsed: CompanyChoice(root: Path, console: TerminalConsole, source=None, pins=None, logger=None) with async choose() -> Optional[PackPin], extends(pin: PackPin) -> str, undo(pin: PackPin) -> None (hscaffold.module.lifecycle.company.choice.choice); WizardAnswers.extends: Optional[str] and AdoptState.extends: Optional[str]; HarnessConfig.extends: Optional[str].",
    "done_when": "`uv run pytest tests/module/setup/wizard tests/module/adoption/review/step tests/module/adoption/install/config --collect-only -q` runs, and its only errors are ImportErrors of the modules the interface pins. `uv run ruff check` on the four files passes.",
    "interface": "Module hscaffold.module.setup.wizard.step.company.company\n  class CompanyStep  # not a WizardStep: it has no number, so the \"Step N of 5\" headers stay\n    TITLE: ClassVar[str] = \"Shared configuration\"\n    def __init__(self, console: TerminalConsole, folder: Path, choice: Optional[CompanyChoice] = None, logger: Optional[Logger] = None) -> None  # choice defaults to CompanyChoice(folder, console); attribute pin: Optional[PackPin] = None\n    def undo(self) -> None  # after a cancelled setup, choice.undo(self.pin) when a pin was installed, then pin = None; nothing otherwise\n    async def choose(self, answers: WizardAnswers) -> WizardAnswers  # writes its TITLE header, pin = await choice.choose(); returns answers.model_copy(update={\"extends\": choice.extends(pin)}) when a pin was chosen, else answers unchanged\nhscaffold.module.setup.wizard.wizard.SetupWizard: the constructor gains company: Optional[CompanyStep] = None before logger (default CompanyStep(self.console, self.folder)); the flow asks it after the five numbered steps and before the summary (run with asyncio.run where the flow is synchronous); on a cancellation after it, company.undo() is called before CANCELLED_LINE; build_config(answers) sets extends=answers.extends (left out of harness.yaml when None)\nhscaffold.module.adoption.review.step.step.ReviewStep.perform(): after a review that is not cancelled, pin = await CompanyChoice(self.state.root, self.console).choose() and self.state.extends = CompanyChoice.extends(pin) when a pin was chosen; a cancelled review asks nothing\nhscaffold.module.adoption.install.config.config (its build(self, state: AdoptState) -> HarnessConfig): the HarnessConfig gets extends=state.extends\nUsed: CompanyChoice(root: Path, console: TerminalConsole, source=None, pins=None, logger=None) with async choose() -> Optional[PackPin], extends(pin: PackPin) -> str, undo(pin: PackPin) -> None (hscaffold.module.lifecycle.company.choice.choice); WizardAnswers.extends: Optional[str] and AdoptState.extends: Optional[str]; HarnessConfig.extends: Optional[str].",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests: the hscaffold company update command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/lifecycle/company/test_company.py"
    ],
    "brief": "Write `TestCompanyCommand` for the command class of the interface. Specification: REQ-T01-13 criterion 6 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md) and BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md).\n\nBuild a `typer.Typer()` app, call `CompanyCommand().register(app)`, and run it with `typer.testing.CliRunner` in a `tmp_path` project, the way `tests/command/lifecycle/test_own.py` tests a lifecycle command. Check that:\n- `company update --help` lists `--rollback`;\n- `company update` in a project without `extends` leaves with a failure code and writes nothing;\n- with no terminal, nothing is written.\n\nRegistration in `src/hscaffold/command/hscaffold.py` is not part of this ticket, because T9.62 holds that file. Tests may fail only on the import of the new module.\n\nInterface (the tests and the code meet on it): Module hscaffold.command.lifecycle.company.company\n  class CompanyCommand(LifecycleCommand)  # LifecycleCommand of hscaffold.command.lifecycle.lifecycle; holds no logic\n    NAME: ClassVar[str] = \"company\"\n    HELP: ClassVar[str] = \"Manage the company configuration that harness.yaml extends.\"\n    UPDATE_HELP: ClassVar[str] = \"Show the newer company configuration and take it once you confirm.\"\n    ROLLBACK_HELP: ClassVar[str] = \"Go back to the previous pin of the company configuration.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]  # the bound update method\n    def register(self, app: typer.Typer) -> None  # adds a Typer group NAME with help HELP, holding the sub-command \"update\" (help UPDATE_HELP), as WorkflowCommand.register (hscaffold.command.workflow) adds its group\n    def update(self, ctx: typer.Context, rollback: Annotated[bool, typer.Option(\"--rollback\", help=CompanyCommand.ROLLBACK_HELP)] = False) -> None  # code = asyncio.run(CompanyUpdate(self._roots().project).update(rollback)); self._leave(ctx, code)\nUsed: CompanyUpdate(root: Path, console: Optional[TerminalConsole] = None, ...) with async update(rollback: bool = False) -> ExitCode (hscaffold.module.lifecycle.company.update.update).",
    "done_when": "`uv run pytest tests/command/lifecycle/company --collect-only -q` runs, and its only error is the ImportError of `hscaffold.command.lifecycle.company.company`. `uv run ruff check` on the file passes.",
    "interface": "Module hscaffold.command.lifecycle.company.company\n  class CompanyCommand(LifecycleCommand)  # LifecycleCommand of hscaffold.command.lifecycle.lifecycle; holds no logic\n    NAME: ClassVar[str] = \"company\"\n    HELP: ClassVar[str] = \"Manage the company configuration that harness.yaml extends.\"\n    UPDATE_HELP: ClassVar[str] = \"Show the newer company configuration and take it once you confirm.\"\n    ROLLBACK_HELP: ClassVar[str] = \"Go back to the previous pin of the company configuration.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]  # the bound update method\n    def register(self, app: typer.Typer) -> None  # adds a Typer group NAME with help HELP, holding the sub-command \"update\" (help UPDATE_HELP), as WorkflowCommand.register (hscaffold.command.workflow) adds its group\n    def update(self, ctx: typer.Context, rollback: Annotated[bool, typer.Option(\"--rollback\", help=CompanyCommand.ROLLBACK_HELP)] = False) -> None  # code = asyncio.run(CompanyUpdate(self._roots().project).update(rollback)); self._leave(ctx, code)\nUsed: CompanyUpdate(root: Path, console: Optional[TerminalConsole] = None, ...) with async update(rollback: bool = False) -> ExitCode (hscaffold.module.lifecycle.company.update.update).",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Models: CompanyReference, CompanyConfig and HarnessConfig.extends",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/core/config/company/__init__.py",
      "src/hscaffold/model/core/config/company/company.py",
      "src/hscaffold/model/core/config/company/exception/__init__.py",
      "src/hscaffold/model/core/config/company/exception/company_config_exceptions.py",
      "src/hscaffold/model/core/config/company/reference/__init__.py",
      "src/hscaffold/model/core/config/company/reference/reference.py",
      "src/hscaffold/model/core/config/company/reference/exception/__init__.py",
      "src/hscaffold/model/core/config/company/reference/exception/company_reference_exceptions.py",
      "src/hscaffold/model/core/config/harness/config/config.py",
      "src/hscaffold/model/core/config/harness/config/exception/__init__.py",
      "src/hscaffold/model/core/config/harness/config/exception/harness_config_exceptions.py",
      "tests/model/core/config/harness/config/test_config.py"
    ],
    "brief": "Implement the models of the interface so K01's tests pass. Specifications: REQ-T01-13 criteria 1, 2 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md). I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).\n\nFollow AGENT.md's Pydantic models section:\n- every field has `Field(description=...)` and a `validate_<field>` validator, `mode=\"before\"`, with no `@classmethod`;\n- `extra=\"forbid\"` and `frozen=True`;\n- models never log;\n- exceptions are grouped in `<model>_exceptions.py`, the base class first, and re-exported by a sorted `__all__`;\n- messages follow the Messages section: `Invalid <field>: {value!r}.` then `Must ...`.\n\nReuse `PackPin.VERSION_PATTERN`. Model on `PackIndexConfig` (`hscaffold.model.core.config.harness.pack.index.index`) to refuse credentials in a URL.\n\nPlace `extends` in `HarnessConfig` so a None value is left out of the dump the way the other Optional sections are, which keeps the bytes of existing files. Check that the `HarnessConfigFile.dump` tests still pass.\n\nThe list of shared keys is a ClassVar, because `src/hscaffold/conf/app.yaml` is held by T9.32 and T9.62. Write a `Notes:` bullet saying so. Do not edit `src/hscaffold/model/core/config/README.md`: K18 updates it.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.core.config.company.reference.reference\n  class CompanyReference(BaseModel)  # model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    SEPARATOR: ClassVar[str] = \"@\"\n    LATEST: ClassVar[str] = \"latest\"\n    RANGE_MARKS: ClassVar[Tuple[str, ...]] = (\"^\", \"~\", \">\", \"<\", \"=\", \"*\", \"x\", \" \", \",\")  # a mark anywhere in the version, \"x\" only as a whole dot-separated part\n    CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]] = (\"http\", \"https\")\n    url: str = Field(description=\"The Git URL of the company repository.\")\n    version: str = Field(description=\"The exact tag of the company configuration.\")\n    @model_validator(mode=\"before\") validate_text(cls, value: JsonValue) -> JsonValue: a str is split at its LAST \"@\" into {\"url\", \"version\"}; a str with no \"@\" or an empty side raises SECompanyReferenceInvalidText; a mapping passes unchanged\n    @field_validator(\"url\", mode=\"before\") validate_url: stripped non-empty str with no whitespace; an http(s) URL holding user:password@ is refused; else SECompanyReferenceInvalidUrl\n    @field_validator(\"version\", mode=\"before\") validate_version: stripped non-empty str, not LATEST in any case, no range mark, full match of PackPin.VERSION_PATTERN (hscaffold.model.extension.registry.source.pin.pin.PackPin); else SECompanyReferenceInvalidVersion\n    @property text(self) -> str  # f\"{url}@{version}\"\nModule hscaffold.model.core.config.company.reference.exception  (re-exports in a sorted __all__, from company_reference_exceptions.py)\n  class SEInvalidCompanyReferenceException(SEInvalidModelException)\n  class SECompanyReferenceInvalidText(SEInvalidCompanyReferenceException)\n  class SECompanyReferenceInvalidUrl(SEInvalidCompanyReferenceException)\n  class SECompanyReferenceInvalidVersion(SEInvalidCompanyReferenceException)\n\nModule hscaffold.model.core.config.company.company\n  class CompanyConfig(BaseModel)  # extra=\"forbid\", frozen=True\n    FILE_NAME: ClassVar[str] = \"harness.yaml\"\n    OVERRIDES_FOLDER: ClassVar[str] = \"overrides\"\n    LOCKED_KEY: ClassVar[str] = \"locked\"\n    SHARED_KEYS: ClassVar[Tuple[str, ...]] = (\"board\", \"orchestrator\", \"packs\", \"qa\", \"release\", \"rules\", \"specs\")\n    source: str  # the extends text it was read for; must be a valid CompanyReference text, else SECompanyConfigInvalidSource\n    name: str  # the name of its pin in the lock; stripped, non-empty, else SECompanyConfigInvalidName\n    settings: Dict[str, JsonValue] = {}  # the shared keys; a mapping whose every key is in SHARED_KEYS, else SECompanyConfigInvalidSettings whose cause names the first refused key (\"Invalid key: 'project'.\" then \"Must be one of board, orchestrator, ...\")\n    locked: List[str] = []  # dotted key paths; each non-empty, no empty segment, first segment in SHARED_KEYS, no duplicate; else SECompanyConfigInvalidLocked\n    overrides: Optional[str] = None  # POSIX path relative to the project root of the company's overrides folder in the pack store; not absolute, no \"..\" segment, else SECompanyConfigInvalidOverrides\n    def is_locked(self, key: str) -> bool  # True when key equals a locked path or starts with a locked path followed by \".\"\nModule hscaffold.model.core.config.company.exception  (sorted __all__, from company_config_exceptions.py)\n  class SEInvalidCompanyConfigException(SEInvalidModelException)\n  class SECompanyConfigInvalidLocked(SEInvalidCompanyConfigException)\n  class SECompanyConfigInvalidName(SEInvalidCompanyConfigException)\n  class SECompanyConfigInvalidOverrides(SEInvalidCompanyConfigException)\n  class SECompanyConfigInvalidSettings(SEInvalidCompanyConfigException)\n  class SECompanyConfigInvalidSource(SEInvalidCompanyConfigException)\n\nModule hscaffold.model.core.config.harness.config.config, class HarnessConfig(HarnessSection), gains:\n  extends: Optional[str] = Field(default=None, description=\"The company configuration the project extends, a Git URL at an exact version.\")\n  @field_validator(\"extends\", mode=\"before\") validate_extends: None stays None; else CompanyReference.model_validate(value).text; a SEInvalidCompanyReferenceException becomes SEHarnessConfigInvalidExtends (\"Invalid extends: {value!r}.\" then \"Must be <git-url>@<exact version>, never a range or latest.\") raised from it\n  @property company(self) -> Optional[CompanyReference]  # None when extends is None\n  A None extends is left out when the configuration is dumped, so a harness.yaml without it keeps its bytes (D47).\nModule hscaffold.model.core.config.harness.config.exception gains SEHarnessConfigInvalidExtends(SEInvalidHarnessConfigException), defined in harness_config_exceptions.py and re-exported in the sorted __all__.",
    "done_when": "`uv run pytest tests/model/core/config -n 2` and `uv run pytest tests/core/config -n 2` pass, and so does `uv run pytest tests/convention -n 2`. `uv run ruff check src/hscaffold/model/core/config` and `uv run mypy src/hscaffold/model/core/config` pass.",
    "interface": "Module hscaffold.model.core.config.company.reference.reference\n  class CompanyReference(BaseModel)  # model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    SEPARATOR: ClassVar[str] = \"@\"\n    LATEST: ClassVar[str] = \"latest\"\n    RANGE_MARKS: ClassVar[Tuple[str, ...]] = (\"^\", \"~\", \">\", \"<\", \"=\", \"*\", \"x\", \" \", \",\")  # a mark anywhere in the version, \"x\" only as a whole dot-separated part\n    CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]] = (\"http\", \"https\")\n    url: str = Field(description=\"The Git URL of the company repository.\")\n    version: str = Field(description=\"The exact tag of the company configuration.\")\n    @model_validator(mode=\"before\") validate_text(cls, value: JsonValue) -> JsonValue: a str is split at its LAST \"@\" into {\"url\", \"version\"}; a str with no \"@\" or an empty side raises SECompanyReferenceInvalidText; a mapping passes unchanged\n    @field_validator(\"url\", mode=\"before\") validate_url: stripped non-empty str with no whitespace; an http(s) URL holding user:password@ is refused; else SECompanyReferenceInvalidUrl\n    @field_validator(\"version\", mode=\"before\") validate_version: stripped non-empty str, not LATEST in any case, no range mark, full match of PackPin.VERSION_PATTERN (hscaffold.model.extension.registry.source.pin.pin.PackPin); else SECompanyReferenceInvalidVersion\n    @property text(self) -> str  # f\"{url}@{version}\"\nModule hscaffold.model.core.config.company.reference.exception  (re-exports in a sorted __all__, from company_reference_exceptions.py)\n  class SEInvalidCompanyReferenceException(SEInvalidModelException)\n  class SECompanyReferenceInvalidText(SEInvalidCompanyReferenceException)\n  class SECompanyReferenceInvalidUrl(SEInvalidCompanyReferenceException)\n  class SECompanyReferenceInvalidVersion(SEInvalidCompanyReferenceException)\n\nModule hscaffold.model.core.config.company.company\n  class CompanyConfig(BaseModel)  # extra=\"forbid\", frozen=True\n    FILE_NAME: ClassVar[str] = \"harness.yaml\"\n    OVERRIDES_FOLDER: ClassVar[str] = \"overrides\"\n    LOCKED_KEY: ClassVar[str] = \"locked\"\n    SHARED_KEYS: ClassVar[Tuple[str, ...]] = (\"board\", \"orchestrator\", \"packs\", \"qa\", \"release\", \"rules\", \"specs\")\n    source: str  # the extends text it was read for; must be a valid CompanyReference text, else SECompanyConfigInvalidSource\n    name: str  # the name of its pin in the lock; stripped, non-empty, else SECompanyConfigInvalidName\n    settings: Dict[str, JsonValue] = {}  # the shared keys; a mapping whose every key is in SHARED_KEYS, else SECompanyConfigInvalidSettings whose cause names the first refused key (\"Invalid key: 'project'.\" then \"Must be one of board, orchestrator, ...\")\n    locked: List[str] = []  # dotted key paths; each non-empty, no empty segment, first segment in SHARED_KEYS, no duplicate; else SECompanyConfigInvalidLocked\n    overrides: Optional[str] = None  # POSIX path relative to the project root of the company's overrides folder in the pack store; not absolute, no \"..\" segment, else SECompanyConfigInvalidOverrides\n    def is_locked(self, key: str) -> bool  # True when key equals a locked path or starts with a locked path followed by \".\"\nModule hscaffold.model.core.config.company.exception  (sorted __all__, from company_config_exceptions.py)\n  class SEInvalidCompanyConfigException(SEInvalidModelException)\n  class SECompanyConfigInvalidLocked(SEInvalidCompanyConfigException)\n  class SECompanyConfigInvalidName(SEInvalidCompanyConfigException)\n  class SECompanyConfigInvalidOverrides(SEInvalidCompanyConfigException)\n  class SECompanyConfigInvalidSettings(SEInvalidCompanyConfigException)\n  class SECompanyConfigInvalidSource(SEInvalidCompanyConfigException)\n\nModule hscaffold.model.core.config.harness.config.config, class HarnessConfig(HarnessSection), gains:\n  extends: Optional[str] = Field(default=None, description=\"The company configuration the project extends, a Git URL at an exact version.\")\n  @field_validator(\"extends\", mode=\"before\") validate_extends: None stays None; else CompanyReference.model_validate(value).text; a SEInvalidCompanyReferenceException becomes SEHarnessConfigInvalidExtends (\"Invalid extends: {value!r}.\" then \"Must be <git-url>@<exact version>, never a range or latest.\") raised from it\n  @property company(self) -> Optional[CompanyReference]  # None when extends is None\n  A None extends is left out when the configuration is dumped, so a harness.yaml without it keeps its bytes (D47).\nModule hscaffold.model.core.config.harness.config.exception gains SEHarnessConfigInvalidExtends(SEInvalidHarnessConfigException), defined in harness_config_exceptions.py and re-exported in the sorted __all__.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Models: PackKind.COMPANY, OverrideLayer, report and manifest layers, CompanyChange, wizard and adopt extends",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09"
    ],
    "files": [
      "src/hscaffold/model/extension/registry/source/enums.py",
      "src/hscaffold/model/engine/managed/override/layer/__init__.py",
      "src/hscaffold/model/engine/managed/override/layer/layer.py",
      "src/hscaffold/model/engine/managed/override/layer/exception/__init__.py",
      "src/hscaffold/model/engine/managed/override/layer/exception/override_layer_exceptions.py",
      "src/hscaffold/model/engine/managed/override/report.py",
      "src/hscaffold/model/engine/managed/override/exception/__init__.py",
      "src/hscaffold/model/engine/managed/override/exception/override_report_exceptions.py",
      "src/hscaffold/model/engine/managed/file/file.py",
      "src/hscaffold/model/engine/managed/file/exception/__init__.py",
      "src/hscaffold/model/engine/managed/file/exception/managed_file_exceptions.py",
      "src/hscaffold/model/module/lifecycle/company/__init__.py",
      "src/hscaffold/model/module/lifecycle/company/change/__init__.py",
      "src/hscaffold/model/module/lifecycle/company/change/change.py",
      "src/hscaffold/model/module/lifecycle/company/change/exception/__init__.py",
      "src/hscaffold/model/module/lifecycle/company/change/exception/company_change_exceptions.py",
      "src/hscaffold/model/module/setup/wizard/answer/answers.py",
      "src/hscaffold/model/module/setup/wizard/answer/exception/__init__.py",
      "src/hscaffold/model/module/setup/wizard/answer/exception/wizard_answers_exceptions.py",
      "src/hscaffold/model/module/adoption/state/state.py",
      "src/hscaffold/model/module/adoption/state/exception/__init__.py",
      "src/hscaffold/model/module/adoption/state/exception/adopt_state_exceptions.py"
    ],
    "brief": "Implement the models of the interface so K02's tests pass. Specifications: E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md). REQ-T01-13 criteria 4, 6 and 7 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md). I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nFollow AGENT.md's Pydantic models and Exceptions sections. `layers` of `ManagedFile` is left out of the manifest when None, the way `keys` is, so existing manifests keep their bytes.\n\nAdding `PackKind.COMPANY` may reach code that maps every kind. One example is `StepShapingBuilder.PACK_KINDS` (`hscaffold.engine.orchestrator.run.journal.shaping.shaping`), where `pack_input` returns None for a kind it does not map. Run the suites below. If a file outside this task must change, report it in `blocked_by` (TKT-19) instead of editing it. The READMEs of these folders are K18's: do not edit them.\n\nInterface (the tests and the code meet on it): hscaffold.model.extension.registry.source.enums.PackKind(StrEnum) gains COMPANY = \"company\" (members sorted by name: AGENT, CATALOGUE, COMPANY, LANGUAGE, RULE, WORKFLOW; listed under Attributes: \"A company configuration that harness.yaml extends.\").\n\nModule hscaffold.model.engine.managed.override.layer.layer\n  class OverrideLayer(BaseModel)  # extra=\"forbid\", frozen=True\n    HASH_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n    path: str  # POSIX path, relative to the scope root, of one override file merged into a target; stripped, non-empty, not absolute, no \"..\" segment, a backslash read as \"/\"; else SEOverrideLayerInvalidPath\n    hash: str  # sha256 of the override file's bytes, full match of HASH_PATTERN; else SEOverrideLayerInvalidHash\nModule hscaffold.model.engine.managed.override.layer.exception  (sorted __all__, from override_layer_exceptions.py)\n  class SEInvalidOverrideLayerException(SEInvalidModelException)\n  class SEOverrideLayerInvalidHash(SEInvalidOverrideLayerException)\n  class SEOverrideLayerInvalidPath(SEInvalidOverrideLayerException)\n\nhscaffold.model.engine.managed.override.report.OverrideReport gains\n  layers: Dict[str, List[OverrideLayer]] = Field(default_factory=dict)  # for each target, the override files merged into it in order, the company's first, then the project's\n  @field_validator(\"layers\", mode=\"before\") validate_layers: a dict of non-empty str keys to lists of OverrideLayer (or their mappings), else SEOverrideReportInvalidLayers\n  validate_paths (model_validator after) also refuses a key of layers that is not in applied, with SEInvalidOverrideReportException\n  SEOverrideReportInvalidLayers(SEInvalidOverrideReportException) is defined in override_report_exceptions.py and re-exported by hscaffold.model.engine.managed.override.exception\n\nhscaffold.model.engine.managed.file.file.ManagedFile gains\n  layers: Optional[List[OverrideLayer]] = Field(default=None)  # the override files merged into the file with their hashes, company then project; None is left out of the manifest (D47)\n  @field_validator(\"layers\", mode=\"before\") validate_layers: None stays None; else a list of OverrideLayer (or their mappings), else SEManagedFileInvalidLayers\n  SEManagedFileInvalidLayers is defined in hscaffold/model/engine/managed/file/exception/managed_file_exceptions.py (a subclass of that file's base exception) and re-exported by hscaffold.model.engine.managed.file.exception\n  ManifestEntry, a ManagedFile, inherits the field\n\nModule hscaffold.model.module.lifecycle.company.change.change\n  class CompanyChange(BaseModel)  # extra=\"forbid\", frozen=True\n    source: str  # the company URL; stripped non-empty, else SECompanyChangeInvalidSource\n    current: str  # the pinned version; stripped non-empty, else SECompanyChangeInvalidCurrent\n    offered: str  # the version offered; stripped non-empty, else SECompanyChangeInvalidOffered\n    keys: List[str] = []  # dotted resolved key paths whose value changes, sorted and unique; else SECompanyChangeInvalidKeys\n    files: List[str] = []  # POSIX override targets added, changed or removed, sorted and unique; else SECompanyChangeInvalidFiles\n    @property empty(self) -> bool  # True when keys and files are both empty\nModule hscaffold.model.module.lifecycle.company.change.exception  (sorted __all__, from company_change_exceptions.py)\n  class SEInvalidCompanyChangeException(SEInvalidModelException)\n  class SECompanyChangeInvalidCurrent(SEInvalidCompanyChangeException)\n  class SECompanyChangeInvalidFiles(SEInvalidCompanyChangeException)\n  class SECompanyChangeInvalidKeys(SEInvalidCompanyChangeException)\n  class SECompanyChangeInvalidOffered(SEInvalidCompanyChangeException)\n  class SECompanyChangeInvalidSource(SEInvalidCompanyChangeException)\n\nhscaffold.model.module.setup.wizard.answer.answers.WizardAnswers gains\n  extends: Optional[str] = Field(default=None)  # the company configuration chosen, \"<git-url>@<version>\"; None stays None; else CompanyReference.model_validate(value).text (hscaffold.model.core.config.company.reference.reference), a refusal becoming SEWizardAnswersInvalidExtends\n  SEWizardAnswersInvalidExtends is defined in wizard_answers_exceptions.py (subclass of its base) and re-exported by hscaffold.model.module.setup.wizard.answer.exception\n\nhscaffold.model.module.adoption.state.state.AdoptState gains\n  extends: Optional[str] = Field(default=None)  # same rule, a refusal becoming SEAdoptStateInvalidExtends\n  SEAdoptStateInvalidExtends is defined in adopt_state_exceptions.py (subclass of its base) and re-exported by hscaffold.model.module.adoption.state.exception",
    "done_when": "`uv run pytest tests/model -n 2` and `uv run pytest tests/extension/registry tests/engine/managed tests/engine/orchestrator/run/journal -n 2` pass, and so does `uv run pytest tests/convention -n 2`. `uv run ruff check src/hscaffold/model` and `uv run mypy src/hscaffold/model` pass.",
    "interface": "hscaffold.model.extension.registry.source.enums.PackKind(StrEnum) gains COMPANY = \"company\" (members sorted by name: AGENT, CATALOGUE, COMPANY, LANGUAGE, RULE, WORKFLOW; listed under Attributes: \"A company configuration that harness.yaml extends.\").\n\nModule hscaffold.model.engine.managed.override.layer.layer\n  class OverrideLayer(BaseModel)  # extra=\"forbid\", frozen=True\n    HASH_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n    path: str  # POSIX path, relative to the scope root, of one override file merged into a target; stripped, non-empty, not absolute, no \"..\" segment, a backslash read as \"/\"; else SEOverrideLayerInvalidPath\n    hash: str  # sha256 of the override file's bytes, full match of HASH_PATTERN; else SEOverrideLayerInvalidHash\nModule hscaffold.model.engine.managed.override.layer.exception  (sorted __all__, from override_layer_exceptions.py)\n  class SEInvalidOverrideLayerException(SEInvalidModelException)\n  class SEOverrideLayerInvalidHash(SEInvalidOverrideLayerException)\n  class SEOverrideLayerInvalidPath(SEInvalidOverrideLayerException)\n\nhscaffold.model.engine.managed.override.report.OverrideReport gains\n  layers: Dict[str, List[OverrideLayer]] = Field(default_factory=dict)  # for each target, the override files merged into it in order, the company's first, then the project's\n  @field_validator(\"layers\", mode=\"before\") validate_layers: a dict of non-empty str keys to lists of OverrideLayer (or their mappings), else SEOverrideReportInvalidLayers\n  validate_paths (model_validator after) also refuses a key of layers that is not in applied, with SEInvalidOverrideReportException\n  SEOverrideReportInvalidLayers(SEInvalidOverrideReportException) is defined in override_report_exceptions.py and re-exported by hscaffold.model.engine.managed.override.exception\n\nhscaffold.model.engine.managed.file.file.ManagedFile gains\n  layers: Optional[List[OverrideLayer]] = Field(default=None)  # the override files merged into the file with their hashes, company then project; None is left out of the manifest (D47)\n  @field_validator(\"layers\", mode=\"before\") validate_layers: None stays None; else a list of OverrideLayer (or their mappings), else SEManagedFileInvalidLayers\n  SEManagedFileInvalidLayers is defined in hscaffold/model/engine/managed/file/exception/managed_file_exceptions.py (a subclass of that file's base exception) and re-exported by hscaffold.model.engine.managed.file.exception\n  ManifestEntry, a ManagedFile, inherits the field\n\nModule hscaffold.model.module.lifecycle.company.change.change\n  class CompanyChange(BaseModel)  # extra=\"forbid\", frozen=True\n    source: str  # the company URL; stripped non-empty, else SECompanyChangeInvalidSource\n    current: str  # the pinned version; stripped non-empty, else SECompanyChangeInvalidCurrent\n    offered: str  # the version offered; stripped non-empty, else SECompanyChangeInvalidOffered\n    keys: List[str] = []  # dotted resolved key paths whose value changes, sorted and unique; else SECompanyChangeInvalidKeys\n    files: List[str] = []  # POSIX override targets added, changed or removed, sorted and unique; else SECompanyChangeInvalidFiles\n    @property empty(self) -> bool  # True when keys and files are both empty\nModule hscaffold.model.module.lifecycle.company.change.exception  (sorted __all__, from company_change_exceptions.py)\n  class SEInvalidCompanyChangeException(SEInvalidModelException)\n  class SECompanyChangeInvalidCurrent(SEInvalidCompanyChangeException)\n  class SECompanyChangeInvalidFiles(SEInvalidCompanyChangeException)\n  class SECompanyChangeInvalidKeys(SEInvalidCompanyChangeException)\n  class SECompanyChangeInvalidOffered(SEInvalidCompanyChangeException)\n  class SECompanyChangeInvalidSource(SEInvalidCompanyChangeException)\n\nhscaffold.model.module.setup.wizard.answer.answers.WizardAnswers gains\n  extends: Optional[str] = Field(default=None)  # the company configuration chosen, \"<git-url>@<version>\"; None stays None; else CompanyReference.model_validate(value).text (hscaffold.model.core.config.company.reference.reference), a refusal becoming SEWizardAnswersInvalidExtends\n  SEWizardAnswersInvalidExtends is defined in wizard_answers_exceptions.py (subclass of its base) and re-exported by hscaffold.model.module.setup.wizard.answer.exception\n\nhscaffold.model.module.adoption.state.state.AdoptState gains\n  extends: Optional[str] = Field(default=None)  # same rule, a refusal becoming SEAdoptStateInvalidExtends\n  SEAdoptStateInvalidExtends is defined in adopt_state_exceptions.py (subclass of its base) and re-exported by hscaffold.model.module.adoption.state.exception",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "Core: FolderDigest, CompanyLevelFile and the company resolution of HarnessConfigFile",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/core/file/digest/__init__.py",
      "src/hscaffold/core/file/digest/digest.py",
      "src/hscaffold/core/file/digest/exception/__init__.py",
      "src/hscaffold/core/file/digest/exception/folder_digest_errors.py",
      "src/hscaffold/core/config/company/__init__.py",
      "src/hscaffold/core/config/company/company.py",
      "src/hscaffold/core/config/company/exception/__init__.py",
      "src/hscaffold/core/config/company/exception/company_level_errors.py",
      "src/hscaffold/core/config/file.py"
    ],
    "brief": "Implement the core classes of the interface so K03's tests pass. With them, every command that reads `harness.yaml` resolves the company level. Specifications: REQ-T01-13 criteria 1, 2, 3, 5 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md). E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md). REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md). D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- **Layers (D54):** core never imports `extension`. So `CompanyLevelFile` reads `hscaffold.lock` through the `PackLock` model itself, and hashes the store folder with `FolderDigest`. `FolderDigest` must reproduce `PackStore.hash_of` (`src/hscaffold/extension/registry/source/store/store.py`) byte for byte. K12 then makes `PackStore` delegate to it.\n- **Merging:** reuse `HarnessConfigFile`'s own helpers: `_find_credential` for the company's credentials, and `_merge` or a deep merge of its own for the merge.\n- **Logging:** no value, YAML text or credential is ever logged, only paths, key names and type names. Log at ERROR before each raise. Follow AGENT.md Logging and Messages.\n- **No extends:** `load` must give exactly today's result (D47). The existing `tests/core/config` suites stay green.\n- **Notes:** in the class docstrings, a `Notes:` bullet says that a caller that writes a whole loaded configuration back would copy the company's keys into the project, and that `write_keys` is the way to change one key.\n\nInterface (the tests and the code meet on it): Module hscaffold.core.file.digest.digest\n  class FolderDigest\n    ALGORITHM: ClassVar[str] = \"sha256\"\n    IGNORED: ClassVar[Tuple[str, ...]] = (\".git\",)\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def files(self, folder: Path) -> List[str]  # sorted POSIX paths of the regular files below folder, none with an IGNORED part; raises SEFolderDigestLinkError for a symbolic link\n    def hash_of(self, folder: Path) -> str  # \"sha256:\" + hex digest; for each file of files() in order it feeds the POSIX path in UTF-8, b\"\\0\", the size in bytes as ASCII decimal, b\"\\0\", then the bytes (the algorithm PackStore.hash_of uses today, so both give the same hash); raises SEFolderDigestReadError when a file cannot be read\nModule hscaffold.core.file.digest.exception  (sorted __all__, from folder_digest_errors.py)\n  class SEFolderDigestError(SEError)\n  class SEFolderDigestLinkError(SEFolderDigestError)\n  class SEFolderDigestReadError(SEFolderDigestError)\n\nModule hscaffold.core.config.company.company\n  class CompanyLevelFile\n    LOCK_FILE: ClassVar[str] = \"hscaffold.lock\"\n    STORE_PARTS: ClassVar[Tuple[str, ...]] = (\".hscaffold\", \"packs\", \"company\")\n    def __init__(self, root: Path, digest: Optional[FolderDigest] = None, logger: Optional[Logger] = None) -> None  # attributes root, digest, logger\n    def folder(self, name: str) -> Path  # root / \".hscaffold\" / \"packs\" / \"company\" / name\n    def pin(self, reference: CompanyReference) -> PackPin  # reads root/hscaffold.lock as UTF-8 YAML validated by PackLock (hscaffold.model.extension.registry.source.lock.lock) and gives its one pin of kind PackKind.COMPANY; SECompanyLevelPinError when the lock is missing, unreadable or invalid, holds no company pin, or the pin's source differs from reference.url or its version from reference.version (cause names extends and the lock, action \"Run hscaffold company update.\"); SECompanyLevelUnsignedError when pin.signed is False\n    def parse(self, folder: Path, source: str, name: str) -> CompanyConfig  # reads folder/harness.yaml (CompanyConfig.FILE_NAME) as a UTF-8 YAML mapping (an empty file is {}), takes CompanyConfig.LOCKED_KEY out as locked, keeps the rest as settings, sets overrides to the POSIX path of folder/overrides relative to root when that folder exists below root, else None; SECompanyLevelUnreadableError when the file is missing, unreadable, not UTF-8, not YAML or no mapping; a SEInvalidCompanyConfigException becomes SECompanyLevelInvalidError whose cause names the file and the model's cause, raised from it\n    def read(self, reference: CompanyReference) -> CompanyConfig  # pin(reference), then digest.hash_of(folder(pin.name)) must equal pin.hash, else SECompanyLevelHashError naming the folder and the lock; then parse(folder(pin.name), reference.text, pin.name)\nModule hscaffold.core.config.company.exception  (sorted __all__, from company_level_errors.py)\n  class SECompanyLevelError(SEError)\n  class SECompanyLevelCredentialError(SECompanyLevelError)\n  class SECompanyLevelHashError(SECompanyLevelError)\n  class SECompanyLevelInvalidError(SECompanyLevelError)\n  class SECompanyLevelLockedKeyError(SECompanyLevelError)\n  class SECompanyLevelPinError(SECompanyLevelError)\n  class SECompanyLevelUnreadableError(SECompanyLevelError)\n  class SECompanyLevelUnsignedError(SECompanyLevelError)\n\nModule hscaffold.core.config.file, class HarnessConfigFile (other methods unchanged):\n  def load(self, path: Path) -> HarnessConfig  # as today when the parsed data has no \"extends\" (D47); with \"extends\": the reference is checked by HarnessConfig's rule (SEHarnessConfigInvalidExtends, its cause naming the path, as for other invalid fields), the company is CompanyLevelFile(path.parent).read(reference), and the result is resolve(data, company); every SECompanyLevelError passes out unchanged\n  def resolve(self, data: JsonValue, company: Optional[CompanyConfig]) -> HarnessConfig  # company None: validate(data); else refuses a credential in company.settings with SECompanyLevelCredentialError naming the key and company.source, never the value; refuses each key path of the project's data (every mapping key at every depth, dotted) for which company.is_locked(path) is True with SECompanyLevelLockedKeyError naming the key and company.source; then deep-merges the company's settings under the project's data (the project wins per key at every depth, a list replaced whole) and returns validate(merged)\nUsed models: CompanyReference (hscaffold.model.core.config.company.reference.reference), CompanyConfig (hscaffold.model.core.config.company.company), PackPin, PackLock, PackKind (hscaffold.model.extension.registry.source...), SEHarnessConfigInvalidExtends (hscaffold.model.core.config.harness.config.exception).",
    "done_when": "`uv run pytest tests/core -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/core` and `uv run mypy src/hscaffold/core` pass.",
    "interface": "Module hscaffold.core.file.digest.digest\n  class FolderDigest\n    ALGORITHM: ClassVar[str] = \"sha256\"\n    IGNORED: ClassVar[Tuple[str, ...]] = (\".git\",)\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def files(self, folder: Path) -> List[str]  # sorted POSIX paths of the regular files below folder, none with an IGNORED part; raises SEFolderDigestLinkError for a symbolic link\n    def hash_of(self, folder: Path) -> str  # \"sha256:\" + hex digest; for each file of files() in order it feeds the POSIX path in UTF-8, b\"\\0\", the size in bytes as ASCII decimal, b\"\\0\", then the bytes (the algorithm PackStore.hash_of uses today, so both give the same hash); raises SEFolderDigestReadError when a file cannot be read\nModule hscaffold.core.file.digest.exception  (sorted __all__, from folder_digest_errors.py)\n  class SEFolderDigestError(SEError)\n  class SEFolderDigestLinkError(SEFolderDigestError)\n  class SEFolderDigestReadError(SEFolderDigestError)\n\nModule hscaffold.core.config.company.company\n  class CompanyLevelFile\n    LOCK_FILE: ClassVar[str] = \"hscaffold.lock\"\n    STORE_PARTS: ClassVar[Tuple[str, ...]] = (\".hscaffold\", \"packs\", \"company\")\n    def __init__(self, root: Path, digest: Optional[FolderDigest] = None, logger: Optional[Logger] = None) -> None  # attributes root, digest, logger\n    def folder(self, name: str) -> Path  # root / \".hscaffold\" / \"packs\" / \"company\" / name\n    def pin(self, reference: CompanyReference) -> PackPin  # reads root/hscaffold.lock as UTF-8 YAML validated by PackLock (hscaffold.model.extension.registry.source.lock.lock) and gives its one pin of kind PackKind.COMPANY; SECompanyLevelPinError when the lock is missing, unreadable or invalid, holds no company pin, or the pin's source differs from reference.url or its version from reference.version (cause names extends and the lock, action \"Run hscaffold company update.\"); SECompanyLevelUnsignedError when pin.signed is False\n    def parse(self, folder: Path, source: str, name: str) -> CompanyConfig  # reads folder/harness.yaml (CompanyConfig.FILE_NAME) as a UTF-8 YAML mapping (an empty file is {}), takes CompanyConfig.LOCKED_KEY out as locked, keeps the rest as settings, sets overrides to the POSIX path of folder/overrides relative to root when that folder exists below root, else None; SECompanyLevelUnreadableError when the file is missing, unreadable, not UTF-8, not YAML or no mapping; a SEInvalidCompanyConfigException becomes SECompanyLevelInvalidError whose cause names the file and the model's cause, raised from it\n    def read(self, reference: CompanyReference) -> CompanyConfig  # pin(reference), then digest.hash_of(folder(pin.name)) must equal pin.hash, else SECompanyLevelHashError naming the folder and the lock; then parse(folder(pin.name), reference.text, pin.name)\nModule hscaffold.core.config.company.exception  (sorted __all__, from company_level_errors.py)\n  class SECompanyLevelError(SEError)\n  class SECompanyLevelCredentialError(SECompanyLevelError)\n  class SECompanyLevelHashError(SECompanyLevelError)\n  class SECompanyLevelInvalidError(SECompanyLevelError)\n  class SECompanyLevelLockedKeyError(SECompanyLevelError)\n  class SECompanyLevelPinError(SECompanyLevelError)\n  class SECompanyLevelUnreadableError(SECompanyLevelError)\n  class SECompanyLevelUnsignedError(SECompanyLevelError)\n\nModule hscaffold.core.config.file, class HarnessConfigFile (other methods unchanged):\n  def load(self, path: Path) -> HarnessConfig  # as today when the parsed data has no \"extends\" (D47); with \"extends\": the reference is checked by HarnessConfig's rule (SEHarnessConfigInvalidExtends, its cause naming the path, as for other invalid fields), the company is CompanyLevelFile(path.parent).read(reference), and the result is resolve(data, company); every SECompanyLevelError passes out unchanged\n  def resolve(self, data: JsonValue, company: Optional[CompanyConfig]) -> HarnessConfig  # company None: validate(data); else refuses a credential in company.settings with SECompanyLevelCredentialError naming the key and company.source, never the value; refuses each key path of the project's data (every mapping key at every depth, dotted) for which company.is_locked(path) is True with SECompanyLevelLockedKeyError naming the key and company.source; then deep-merges the company's settings under the project's data (the project wins per key at every depth, a list replaced whole) and returns validate(merged)\nUsed models: CompanyReference (hscaffold.model.core.config.company.reference.reference), CompanyConfig (hscaffold.model.core.config.company.company), PackPin, PackLock, PackKind (hscaffold.model.extension.registry.source...), SEHarnessConfigInvalidExtends (hscaffold.model.core.config.harness.config.exception).",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "Engine: CompanyOverrideFolder, the company overrides under the project's",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K10"
    ],
    "files": [
      "src/hscaffold/engine/managed/override/company/__init__.py",
      "src/hscaffold/engine/managed/override/company/company.py"
    ],
    "brief": "Implement `CompanyOverrideFolder` so K04's tests pass. Specifications: REQ-T01-13 criterion 4 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md). UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md). I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md).\n\n- Subclass `OverrideFolder`, store your own logger (AGENT.md Loggers) and reuse its `read`, `merge_override`, `is_neutral` and `orphans`. Hash each merged override file's bytes with sha256.\n- `override.py` itself does not change.\n- Log at INFO what was merged, as `OverrideFolder.merge_all` does.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.managed.override.company.company\n  class CompanyOverrideFolder(OverrideFolder)  # OverrideFolder of hscaffold.engine.managed.override.override\n    def __init__(self, root: Path, company_folder: str, folder: Optional[str] = None, comment_styles: Optional[Mapping[str, CommentStyle]] = None, app_config: Optional[AppConfigFile] = None, team_owned: Optional[Iterable[str]] = None, logger: Optional[Logger] = None) -> None\n      # company_folder: POSIX path, relative to root, of the company's overrides folder (CompanyConfig.overrides); the project's folder is folder (OverrideFolder.DEFAULT_FOLDER when None)\n      # attribute company (OverrideFolder): OverrideFolder(root, folder=company_folder, comment_styles=comment_styles, app_config=app_config, team_owned=team_owned)\n    def merge_all(self, rendered: Mapping[str, str]) -> OverrideReport\n      # for each target in sorted order, a neutral target (is_neutral) is kept as rendered, as OverrideFolder does; otherwise project = self.read(path), company = self.company.read(path):\n      #   neither -> rendered text, not applied\n      #   company only -> self.company.merge_override(rendered, company)\n      #   project replace -> the project's merge over the rendered text, the company ignored\n      #   project extend -> the company's result (or the rendered text when no company override), then the project's extend on top\n      # applied lists every target with at least one merged override; layers[target] = [OverrideLayer(path=<folder>/<target>, hash=\"sha256:\" + hex of the override file's bytes)] for each merged override, the company's first, then the project's\n      # a SEOverrideInvalid at either level puts the target in skipped with its cause and logs a WARNING, as OverrideFolder.merge_all does\n      # orphans = sorted union of self.orphans(rendered) and self.company.orphans(rendered)\nUsed: OverrideReport (hscaffold.model.engine.managed.override.report) with its new field layers: Dict[str, List[OverrideLayer]]; OverrideLayer (hscaffold.model.engine.managed.override.layer.layer) with path: str and hash: str; OverrideMode (hscaffold.model.engine.managed.override.enums).",
    "done_when": "`uv run pytest tests/engine/managed/override -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/engine/managed/override` and `uv run mypy src/hscaffold/engine/managed/override` pass.",
    "interface": "Module hscaffold.engine.managed.override.company.company\n  class CompanyOverrideFolder(OverrideFolder)  # OverrideFolder of hscaffold.engine.managed.override.override\n    def __init__(self, root: Path, company_folder: str, folder: Optional[str] = None, comment_styles: Optional[Mapping[str, CommentStyle]] = None, app_config: Optional[AppConfigFile] = None, team_owned: Optional[Iterable[str]] = None, logger: Optional[Logger] = None) -> None\n      # company_folder: POSIX path, relative to root, of the company's overrides folder (CompanyConfig.overrides); the project's folder is folder (OverrideFolder.DEFAULT_FOLDER when None)\n      # attribute company (OverrideFolder): OverrideFolder(root, folder=company_folder, comment_styles=comment_styles, app_config=app_config, team_owned=team_owned)\n    def merge_all(self, rendered: Mapping[str, str]) -> OverrideReport\n      # for each target in sorted order, a neutral target (is_neutral) is kept as rendered, as OverrideFolder does; otherwise project = self.read(path), company = self.company.read(path):\n      #   neither -> rendered text, not applied\n      #   company only -> self.company.merge_override(rendered, company)\n      #   project replace -> the project's merge over the rendered text, the company ignored\n      #   project extend -> the company's result (or the rendered text when no company override), then the project's extend on top\n      # applied lists every target with at least one merged override; layers[target] = [OverrideLayer(path=<folder>/<target>, hash=\"sha256:\" + hex of the override file's bytes)] for each merged override, the company's first, then the project's\n      # a SEOverrideInvalid at either level puts the target in skipped with its cause and logs a WARNING, as OverrideFolder.merge_all does\n      # orphans = sorted union of self.orphans(rendered) and self.company.orphans(rendered)\nUsed: OverrideReport (hscaffold.model.engine.managed.override.report) with its new field layers: Dict[str, List[OverrideLayer]]; OverrideLayer (hscaffold.model.engine.managed.override.layer.layer) with path: str and hash: str; OverrideMode (hscaffold.model.engine.managed.override.enums).",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "Extension: PackStore hashes through FolderDigest",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K11"
    ],
    "files": [
      "src/hscaffold/extension/registry/source/store/store.py"
    ],
    "brief": "Make `PackStore.files` and `PackStore.hash_of` delegate to `FolderDigest` (`hscaffold.core.file.digest.digest`), so the store and the company level hash a folder with one algorithm. AGENT.md: \"similar logic is written once\". Specifications: REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md) and REQ-T01-13 criterion 1 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md).\n\n- Keep every public signature and exception of `PackStore`. A `SEFolderDigestLinkError` or `SEFolderDigestReadError` becomes the `SEPackSourceReadError` it raises today, with the same message, raised from the core error.\n- Keep `IGNORED` and `ALGORITHM` as ClassVars equal to `FolderDigest`'s.\n- Only this file changes. If another file must change, report it in `blocked_by`.\n\nInterface (the tests and the code meet on it): hscaffold.extension.registry.source.store.store.PackStore keeps its signatures: __init__(self, root: Path, logger: Optional[Logger] = None) -> None gains the attribute digest (FolderDigest) built inside; files(self, folder: Path) -> List[str] returns FolderDigest.files(folder); hash_of(self, folder: Path) -> str returns FolderDigest.hash_of(folder); both raise SEPackSourceReadError (hscaffold.extension.registry.source.exception), with today's messages, from SEFolderDigestLinkError or SEFolderDigestReadError (hscaffold.core.file.digest.exception). FolderDigest(logger: Optional[Logger] = None) of hscaffold.core.file.digest.digest has files(folder: Path) -> List[str] and hash_of(folder: Path) -> str.",
    "done_when": "`uv run pytest tests/extension/registry/source -n 2` passes, `tests/extension/registry/source/store/test_digest.py` included. `uv run pytest tests/core/file/digest -n 2` passes, including the equality test. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/registry` and `uv run mypy src/hscaffold/extension/registry` pass.",
    "interface": "hscaffold.extension.registry.source.store.store.PackStore keeps its signatures: __init__(self, root: Path, logger: Optional[Logger] = None) -> None gains the attribute digest (FolderDigest) built inside; files(self, folder: Path) -> List[str] returns FolderDigest.files(folder); hash_of(self, folder: Path) -> str returns FolderDigest.hash_of(folder); both raise SEPackSourceReadError (hscaffold.extension.registry.source.exception), with today's messages, from SEFolderDigestLinkError or SEFolderDigestReadError (hscaffold.core.file.digest.exception). FolderDigest(logger: Optional[Logger] = None) of hscaffold.core.file.digest.digest has files(folder: Path) -> List[str] and hash_of(folder: Path) -> str.",
    "wave": 5
  },
  {
    "id": "K14",
    "title": "Module: company pins, choice, update and the doctor's company check",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K10",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/company/__init__.py",
      "src/hscaffold/module/lifecycle/company/exception/__init__.py",
      "src/hscaffold/module/lifecycle/company/exception/company_errors.py",
      "src/hscaffold/module/lifecycle/company/pin/__init__.py",
      "src/hscaffold/module/lifecycle/company/pin/pin.py",
      "src/hscaffold/module/lifecycle/company/choice/__init__.py",
      "src/hscaffold/module/lifecycle/company/choice/choice.py",
      "src/hscaffold/module/lifecycle/company/update/__init__.py",
      "src/hscaffold/module/lifecycle/company/update/update.py",
      "src/hscaffold/module/lifecycle/doctor/company/__init__.py",
      "src/hscaffold/module/lifecycle/doctor/company/company.py",
      "src/hscaffold/module/lifecycle/doctor/doctor.py"
    ],
    "brief": "Implement the company module and the doctor's newer-version check so K05's tests pass. Specifications: REQ-T01-13 criteria 3, 6 and 7 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md). BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md). E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md). REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md). I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations).\n\n- **Pack sources:** use `PackSource.preview`, `install`, `discard` and `remove` as they are. `install` already records `previous`. Model the doctor check on `PackWithdrawalCheck` (`src/hscaffold/module/lifecycle/doctor/withdrawal/withdrawal.py`).\n- **Prompts:** use `ConfirmPrompt` and `TextPrompt` of `hscaffold.core.terminal.prompt` for the questions.\n- **No terminal:** nothing is written. This is the most conservative option (TKT-8).\n- **Logging:** never log a URL with credentials or a configuration value. Log at INFO what was installed and written, and at ERROR before each raise.\n- **Doctor:** in `doctor.py`, add the constructor parameter and the call beside the withdrawal checks. A `SECompanyLevelError` raised by `HarnessConfigFile.load` must be reported like the other refused `harness.yaml` errors of `_diagnose_config`, naming the key and the company source.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.lifecycle.company.exception  (sorted __all__, from company_errors.py)\n  class SECompanyError(SEError)\n  class SECompanyNoPreviousError(SECompanyError)  # a rollback with no previous pin\n  class SECompanyNotExtendedError(SECompanyError)  # harness.yaml has no extends\n\nModule hscaffold.module.lifecycle.company.pin.pin\n  class CompanyPins\n    def __init__(self, root: Path, source: Optional[PackSource] = None, locks: Optional[PackLockFile] = None, logger: Optional[Logger] = None) -> None\n    def missing(self, company_folder: Path) -> List[PackPin]  # the pins of company_folder/hscaffold.lock (PackLockFile.read(company_folder)) whose kind and name the project's lock (PackSource.pinned()) does not hold, never a PackKind.COMPANY pin; [] when the company has no lock\n    async def install(self, company_folder: Path) -> List[PackPin]  # for each missing pin: preview = await PackSource.preview(pin.kind, pin.source, pin.version), then PackSource.install(preview); returns the installed pins; a project pin is never replaced\n\nModule hscaffold.module.lifecycle.company.choice.choice\n  class CompanyChoice\n    QUESTION: ClassVar[str] = \"Does your company have a shared configuration?\"\n    URL_PROMPT: ClassVar[str] = \"Git URL of the shared configuration\"\n    def __init__(self, root: Path, console: TerminalConsole, source: Optional[PackSource] = None, pins: Optional[CompanyPins] = None, logger: Optional[Logger] = None) -> None\n    def extends(self, pin: PackPin) -> str  # CompanyReference(url=pin.source, version=pin.version).text\n    def undo(self, pin: PackPin) -> None  # PackSource.remove(PackKind.COMPANY, pin.name), after a cancelled setup\n    async def choose(self) -> Optional[PackPin]  # no interactive terminal -> None, nothing written; asks QUESTION (ConfirmPrompt), \"no\" -> None; asks URL_PROMPT (TextPrompt); preview = await PackSource.preview(PackKind.COMPANY, url, None) (the newest signed tag whose engine range fits); shows its version, licence and file count; asks to confirm; declined -> PackSource.discard(preview), None; confirmed -> pin = PackSource.install(preview), await CompanyPins.install(store folder of the pin), returns pin; a SEPackSourceError is shown as a WARNING line and gives None\n\nModule hscaffold.module.lifecycle.company.update.update\n  class CompanyUpdate\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, config_file: Optional[HarnessConfigFile] = None, levels: Optional[CompanyLevelFile] = None, source: Optional[PackSource] = None, pins: Optional[CompanyPins] = None, logger: Optional[Logger] = None) -> None\n    def changes(self, preview: PackPreview) -> CompanyChange  # CompanyChange(source, current=pinned version, offered=preview.pin.version, keys=dotted paths whose value differs between HarnessConfigFile.resolve(project data, pinned company) and resolve(project data, CompanyLevelFile.parse(preview.checkout, offered text, name)), files=override targets added, changed or removed between the two overrides folders, compared by FolderDigest)\n    async def newer(self) -> Optional[PackPreview]  # SECompanyNotExtendedError without extends; preview of the newest signed tag of the company source whose engine range fits; None (the preview discarded) when its version is the pinned one\n    async def update(self, rollback: bool = False) -> ExitCode  # without extends: the error shown, a failure code; rollback: the pin's previous version previewed (SECompanyNoPreviousError shown when none); else newer(), None -> an \"up to date\" line, ExitCode.SUCCESS, nothing written; shows changes(preview), asks to confirm; no terminal or declined -> preview discarded, nothing written, ExitCode.CANCELLED; confirmed -> PackSource.install(preview) (the lock keeps the old version in pin.previous), await CompanyPins.install(...), HarnessConfigFile.write_keys({\"extends\": new text}, root / \"harness.yaml\"), a line saying the change reaches the project through a pull request and naming harness.yaml, hscaffold.lock and the store folder; ExitCode.SUCCESS\n\nModule hscaffold.module.lifecycle.doctor.company.company\n  class CompanyVersionCheck\n    SUBJECT: ClassVar[str] = \"company configuration\"\n    def __init__(self, root: Path, update: Optional[CompanyUpdate] = None, logger: Optional[Logger] = None) -> None\n    async def checks(self, config: HarnessConfig) -> List[DoctorCheck]  # config.company None -> []; a newer version -> one DoctorCheck(section=CheckSection.PROJECT_SCOPE, status=CheckStatus.WARN, subject=SUBJECT, ...) naming the source, the pinned and the newer version and \"hscaffold company update\"; up to date -> []; a SEPackSourceError or SECompanyError -> one WARN check, never raised\nhscaffold.module.lifecycle.doctor.doctor.Doctor gains the constructor parameter company: Optional[CompanyVersionCheck] = None, after withdrawals and before logger, defaulting to CompanyVersionCheck(roots.of(AiToolScope.PROJECT)); diagnose() adds await self.company.checks(config) beside the withdrawal checks; a SECompanyLevelError raised by HarnessConfigFile.load is reported as a refused harness.yaml.\nUsed: PackSource, PackLockFile, PackStore (hscaffold.extension.registry.source...), PackPin, PackPreview, PackKind.COMPANY (hscaffold.model.extension.registry.source...), CompanyReference, CompanyConfig, CompanyLevelFile.parse/read/pin/folder (hscaffold.core.config.company.company), HarnessConfigFile.read_data/resolve/write_keys (hscaffold.core.config.file), FolderDigest (hscaffold.core.file.digest.digest), CompanyChange (hscaffold.model.module.lifecycle.company.change.change), ExitCode (hscaffold.core.exception.enums).",
    "done_when": "`uv run pytest tests/module/lifecycle -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/lifecycle` and `uv run mypy src/hscaffold/module/lifecycle` pass.",
    "interface": "Module hscaffold.module.lifecycle.company.exception  (sorted __all__, from company_errors.py)\n  class SECompanyError(SEError)\n  class SECompanyNoPreviousError(SECompanyError)  # a rollback with no previous pin\n  class SECompanyNotExtendedError(SECompanyError)  # harness.yaml has no extends\n\nModule hscaffold.module.lifecycle.company.pin.pin\n  class CompanyPins\n    def __init__(self, root: Path, source: Optional[PackSource] = None, locks: Optional[PackLockFile] = None, logger: Optional[Logger] = None) -> None\n    def missing(self, company_folder: Path) -> List[PackPin]  # the pins of company_folder/hscaffold.lock (PackLockFile.read(company_folder)) whose kind and name the project's lock (PackSource.pinned()) does not hold, never a PackKind.COMPANY pin; [] when the company has no lock\n    async def install(self, company_folder: Path) -> List[PackPin]  # for each missing pin: preview = await PackSource.preview(pin.kind, pin.source, pin.version), then PackSource.install(preview); returns the installed pins; a project pin is never replaced\n\nModule hscaffold.module.lifecycle.company.choice.choice\n  class CompanyChoice\n    QUESTION: ClassVar[str] = \"Does your company have a shared configuration?\"\n    URL_PROMPT: ClassVar[str] = \"Git URL of the shared configuration\"\n    def __init__(self, root: Path, console: TerminalConsole, source: Optional[PackSource] = None, pins: Optional[CompanyPins] = None, logger: Optional[Logger] = None) -> None\n    def extends(self, pin: PackPin) -> str  # CompanyReference(url=pin.source, version=pin.version).text\n    def undo(self, pin: PackPin) -> None  # PackSource.remove(PackKind.COMPANY, pin.name), after a cancelled setup\n    async def choose(self) -> Optional[PackPin]  # no interactive terminal -> None, nothing written; asks QUESTION (ConfirmPrompt), \"no\" -> None; asks URL_PROMPT (TextPrompt); preview = await PackSource.preview(PackKind.COMPANY, url, None) (the newest signed tag whose engine range fits); shows its version, licence and file count; asks to confirm; declined -> PackSource.discard(preview), None; confirmed -> pin = PackSource.install(preview), await CompanyPins.install(store folder of the pin), returns pin; a SEPackSourceError is shown as a WARNING line and gives None\n\nModule hscaffold.module.lifecycle.company.update.update\n  class CompanyUpdate\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, config_file: Optional[HarnessConfigFile] = None, levels: Optional[CompanyLevelFile] = None, source: Optional[PackSource] = None, pins: Optional[CompanyPins] = None, logger: Optional[Logger] = None) -> None\n    def changes(self, preview: PackPreview) -> CompanyChange  # CompanyChange(source, current=pinned version, offered=preview.pin.version, keys=dotted paths whose value differs between HarnessConfigFile.resolve(project data, pinned company) and resolve(project data, CompanyLevelFile.parse(preview.checkout, offered text, name)), files=override targets added, changed or removed between the two overrides folders, compared by FolderDigest)\n    async def newer(self) -> Optional[PackPreview]  # SECompanyNotExtendedError without extends; preview of the newest signed tag of the company source whose engine range fits; None (the preview discarded) when its version is the pinned one\n    async def update(self, rollback: bool = False) -> ExitCode  # without extends: the error shown, a failure code; rollback: the pin's previous version previewed (SECompanyNoPreviousError shown when none); else newer(), None -> an \"up to date\" line, ExitCode.SUCCESS, nothing written; shows changes(preview), asks to confirm; no terminal or declined -> preview discarded, nothing written, ExitCode.CANCELLED; confirmed -> PackSource.install(preview) (the lock keeps the old version in pin.previous), await CompanyPins.install(...), HarnessConfigFile.write_keys({\"extends\": new text}, root / \"harness.yaml\"), a line saying the change reaches the project through a pull request and naming harness.yaml, hscaffold.lock and the store folder; ExitCode.SUCCESS\n\nModule hscaffold.module.lifecycle.doctor.company.company\n  class CompanyVersionCheck\n    SUBJECT: ClassVar[str] = \"company configuration\"\n    def __init__(self, root: Path, update: Optional[CompanyUpdate] = None, logger: Optional[Logger] = None) -> None\n    async def checks(self, config: HarnessConfig) -> List[DoctorCheck]  # config.company None -> []; a newer version -> one DoctorCheck(section=CheckSection.PROJECT_SCOPE, status=CheckStatus.WARN, subject=SUBJECT, ...) naming the source, the pinned and the newer version and \"hscaffold company update\"; up to date -> []; a SEPackSourceError or SECompanyError -> one WARN check, never raised\nhscaffold.module.lifecycle.doctor.doctor.Doctor gains the constructor parameter company: Optional[CompanyVersionCheck] = None, after withdrawals and before logger, defaulting to CompanyVersionCheck(roots.of(AiToolScope.PROJECT)); diagnose() adds await self.company.checks(config) beside the withdrawal checks; a SECompanyLevelError raised by HarnessConfigFile.load is reported as a refused harness.yaml.\nUsed: PackSource, PackLockFile, PackStore (hscaffold.extension.registry.source...), PackPin, PackPreview, PackKind.COMPANY (hscaffold.model.extension.registry.source...), CompanyReference, CompanyConfig, CompanyLevelFile.parse/read/pin/folder (hscaffold.core.config.company.company), HarnessConfigFile.read_data/resolve/write_keys (hscaffold.core.config.file), FolderDigest (hscaffold.core.file.digest.digest), CompanyChange (hscaffold.model.module.lifecycle.company.change.change), ExitCode (hscaffold.core.exception.enums).",
    "wave": 6
  },
  {
    "id": "K15",
    "title": "Module: company overrides in generation and upgrade, and the manifest layers",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K11",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/setup/generation/pack/set.py",
      "src/hscaffold/module/setup/generation/step/file/file.py",
      "src/hscaffold/module/lifecycle/upgrade/render/render.py"
    ],
    "brief": "Wire the company override layer into generation and upgrade so K06's tests pass, the end-to-end company sample included. Specifications: REQ-T01-13 criteria 4 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md). BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md). UC-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md). I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- `PackSet.overrides` gives a `CompanyOverrideFolder` when the configuration extends a company that has overrides.\n- The two render steps pass `layers` to each `ManagedFile`, and keep `override`'s meaning, the project's own file.\n- Without `extends`, every byte written stays as today.\n- Only these three files change. `src/hscaffold/module/setup/README.md` is K18's. If the end-to-end tests need another file, report it in `blocked_by` (TKT-19).\n\nInterface (the tests and the code meet on it): hscaffold.module.setup.generation.pack.set.PackSet.overrides(self, config: HarnessConfig, root: Path) -> OverrideFolder\n  # without config.company: OverrideFolder(root, comment_styles=self._comment_styles(config)), as today\n  # with config.company: company = CompanyLevelFile(root).read(config.company); company.overrides None -> the plain OverrideFolder; else CompanyOverrideFolder(root, company_folder=company.overrides, comment_styles=self._comment_styles(config))\n  # Raises SEPackSetPackInvalid as today, and the SECompanyLevelError of CompanyLevelFile.read\nhscaffold.module.setup.generation.step.file.file (the method that merges the overrides and builds the ManagedFile list) and hscaffold.module.lifecycle.upgrade.render.render (the same step of the upgrade): each ManagedFile(path=..., tool=..., kind=..., template=..., override=..., layers=report.layers.get(path)); override is f\"{OverrideFolder.DEFAULT_FOLDER}/{path}\" only when the project's own override was merged, that is path in report.applied and either report.layers has no entry for path or one of its layers has that path; else None\nUsed by the end-to-end tests:\n  HarnessConfigFile().load(path: Path) -> HarnessConfig (hscaffold.core.config.file): resolves the company named by extends; SECompanyLevelLockedKeyError (hscaffold.core.config.company.exception) for a project value under a locked key, naming the key and the company source; SECompanyLevelInvalidError for a company key it may not hold\n  CompanyOverrideFolder(root: Path, company_folder: str, folder: Optional[str] = None, comment_styles=None, app_config=None, team_owned=None, logger=None) (hscaffold.engine.managed.override.company.company), merge_all(rendered: Mapping[str, str]) -> OverrideReport with layers: Dict[str, List[OverrideLayer]]\n  ManagedFile.layers: Optional[List[OverrideLayer]] (hscaffold.model.engine.managed.file.file); OverrideLayer(path: str, hash: str) (hscaffold.model.engine.managed.override.layer.layer)\n  CompanyUpdate(root: Path, console: Optional[TerminalConsole] = None, ...).update(rollback: bool = False) -> ExitCode, async; .newer() -> Optional[PackPreview], async (hscaffold.module.lifecycle.company.update.update)\n  CompanyVersionCheck(root: Path, update=None, logger=None).checks(config: HarnessConfig) -> List[DoctorCheck], async (hscaffold.module.lifecycle.doctor.company.company)\n  CompanyPins(root: Path, ...).install(company_folder: Path) -> List[PackPin], async (hscaffold.module.lifecycle.company.pin.pin)\n  PackSource(root).preview(PackKind.COMPANY, source, version) and install(preview) (hscaffold.extension.registry.source.source); PackKind.COMPANY = \"company\"",
    "done_when": "These pass: `uv run pytest tests/module/setup/generation -n 2`, `uv run pytest tests/module/lifecycle/upgrade -n 2`, `uv run pytest tests/e2e/company -n 2` and `uv run pytest tests/convention -n 2`. `uv run ruff check` and `uv run mypy` on `src/hscaffold/module/setup/generation` and `src/hscaffold/module/lifecycle/upgrade` pass.",
    "interface": "hscaffold.module.setup.generation.pack.set.PackSet.overrides(self, config: HarnessConfig, root: Path) -> OverrideFolder\n  # without config.company: OverrideFolder(root, comment_styles=self._comment_styles(config)), as today\n  # with config.company: company = CompanyLevelFile(root).read(config.company); company.overrides None -> the plain OverrideFolder; else CompanyOverrideFolder(root, company_folder=company.overrides, comment_styles=self._comment_styles(config))\n  # Raises SEPackSetPackInvalid as today, and the SECompanyLevelError of CompanyLevelFile.read\nhscaffold.module.setup.generation.step.file.file (the method that merges the overrides and builds the ManagedFile list) and hscaffold.module.lifecycle.upgrade.render.render (the same step of the upgrade): each ManagedFile(path=..., tool=..., kind=..., template=..., override=..., layers=report.layers.get(path)); override is f\"{OverrideFolder.DEFAULT_FOLDER}/{path}\" only when the project's own override was merged, that is path in report.applied and either report.layers has no entry for path or one of its layers has that path; else None\nUsed by the end-to-end tests:\n  HarnessConfigFile().load(path: Path) -> HarnessConfig (hscaffold.core.config.file): resolves the company named by extends; SECompanyLevelLockedKeyError (hscaffold.core.config.company.exception) for a project value under a locked key, naming the key and the company source; SECompanyLevelInvalidError for a company key it may not hold\n  CompanyOverrideFolder(root: Path, company_folder: str, folder: Optional[str] = None, comment_styles=None, app_config=None, team_owned=None, logger=None) (hscaffold.engine.managed.override.company.company), merge_all(rendered: Mapping[str, str]) -> OverrideReport with layers: Dict[str, List[OverrideLayer]]\n  ManagedFile.layers: Optional[List[OverrideLayer]] (hscaffold.model.engine.managed.file.file); OverrideLayer(path: str, hash: str) (hscaffold.model.engine.managed.override.layer.layer)\n  CompanyUpdate(root: Path, console: Optional[TerminalConsole] = None, ...).update(rollback: bool = False) -> ExitCode, async; .newer() -> Optional[PackPreview], async (hscaffold.module.lifecycle.company.update.update)\n  CompanyVersionCheck(root: Path, update=None, logger=None).checks(config: HarnessConfig) -> List[DoctorCheck], async (hscaffold.module.lifecycle.doctor.company.company)\n  CompanyPins(root: Path, ...).install(company_folder: Path) -> List[PackPin], async (hscaffold.module.lifecycle.company.pin.pin)\n  PackSource(root).preview(PackKind.COMPANY, source, version) and install(preview) (hscaffold.extension.registry.source.source); PackKind.COMPANY = \"company\"",
    "wave": 7
  },
  {
    "id": "K16",
    "title": "Module: the company question of init's wizard and of adopt",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K10",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/setup/wizard/step/company/__init__.py",
      "src/hscaffold/module/setup/wizard/step/company/company.py",
      "src/hscaffold/module/setup/wizard/wizard.py",
      "src/hscaffold/module/adoption/review/step/step.py",
      "src/hscaffold/module/adoption/install/config/config.py",
      "src/hscaffold/module/setup/init/init.py",
      "tests/module/setup/init/init/conftest.py",
      "tests/module/setup/wizard/wizard/conftest.py",
      "tests/module/adoption/review/step/test_step.py",
      "tests/e2e/interview/test_flow.py",
      "tests/e2e/init/conftest.py"
    ],
    "brief": "Add the company question to `hscaffold init` and `hscaffold adopt` so K07's tests pass. Specifications: REQ-T01-13 criteria 7 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md), and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- **Init:** the question is unnumbered, so the S-F1 \"Step N of 5\" headers stay as they are. It comes after the five steps and before the summary.\n- **Cancelling:** a setup cancelled after a pin was installed calls `undo`, so \"Nothing was written\" stays true.\n- **Adopt:** the question comes after the rule review, and `build(state)` writes `extends`.\n- **No terminal:** nothing is written (TKT-8).\n- Follow AGENT.md: the logger is stored by the class, no values are logged, and async methods come after sync ones.\n- Do not edit `src/hscaffold/module/setup/README.md` or `src/hscaffold/module/adoption/README.md`: K18 updates them.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.setup.wizard.step.company.company\n  class CompanyStep  # not a WizardStep: it has no number, so the \"Step N of 5\" headers stay\n    TITLE: ClassVar[str] = \"Shared configuration\"\n    def __init__(self, console: TerminalConsole, folder: Path, choice: Optional[CompanyChoice] = None, logger: Optional[Logger] = None) -> None  # choice defaults to CompanyChoice(folder, console); attribute pin: Optional[PackPin] = None\n    def undo(self) -> None  # after a cancelled setup, choice.undo(self.pin) when a pin was installed, then pin = None; nothing otherwise\n    async def choose(self, answers: WizardAnswers) -> WizardAnswers  # writes its TITLE header, pin = await choice.choose(); returns answers.model_copy(update={\"extends\": choice.extends(pin)}) when a pin was chosen, else answers unchanged\nhscaffold.module.setup.wizard.wizard.SetupWizard: the constructor gains company: Optional[CompanyStep] = None before logger (default CompanyStep(self.console, self.folder)); the flow asks it after the five numbered steps and before the summary (run with asyncio.run where the flow is synchronous); on a cancellation after it, company.undo() is called before CANCELLED_LINE; build_config(answers) sets extends=answers.extends (left out of harness.yaml when None)\nhscaffold.module.adoption.review.step.step.ReviewStep.perform(): after a review that is not cancelled, pin = await CompanyChoice(self.state.root, self.console).choose() and self.state.extends = CompanyChoice.extends(pin) when a pin was chosen; a cancelled review asks nothing\nhscaffold.module.adoption.install.config.config (its build(self, state: AdoptState) -> HarnessConfig): the HarnessConfig gets extends=state.extends\nUsed: CompanyChoice(root: Path, console: TerminalConsole, source=None, pins=None, logger=None) with async choose() -> Optional[PackPin], extends(pin: PackPin) -> str, undo(pin: PackPin) -> None (hscaffold.module.lifecycle.company.choice.choice); WizardAnswers.extends: Optional[str] and AdoptState.extends: Optional[str]; HarnessConfig.extends: Optional[str].\nThe new company question needs one more scripted reply in three test files, which this task now owns: append \"n\" to FULL_ANSWERS and INTERVIEW_ANSWERS in tests/module/setup/wizard/wizard/conftest.py; in tests/module/adoption/review/step/test_step.py change [\"y\"] to [\"y\", \"n\"] in test_only_the_accepted_rules_stay_in_the_state_and_a_rejected_rule_is_gone and [\"\"] to [\"\", \"n\"] in test_the_flow_asks_after_the_scan_then_reviews_no_rule_and_writes_no_file; append \"n\" to WIZARD_ANSWERS in tests/e2e/interview/test_flow.py. Change nothing else in them.",
    "done_when": "`uv run pytest tests/module/setup/wizard tests/module/adoption -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check` and `uv run mypy` on `src/hscaffold/module/setup/wizard` and `src/hscaffold/module/adoption` pass.",
    "interface": "Module hscaffold.module.setup.wizard.step.company.company\n  class CompanyStep  # not a WizardStep: it has no number, so the \"Step N of 5\" headers stay\n    TITLE: ClassVar[str] = \"Shared configuration\"\n    def __init__(self, console: TerminalConsole, folder: Path, choice: Optional[CompanyChoice] = None, logger: Optional[Logger] = None) -> None  # choice defaults to CompanyChoice(folder, console); attribute pin: Optional[PackPin] = None\n    def undo(self) -> None  # after a cancelled setup, choice.undo(self.pin) when a pin was installed, then pin = None; nothing otherwise\n    async def choose(self, answers: WizardAnswers) -> WizardAnswers  # writes its TITLE header, pin = await choice.choose(); returns answers.model_copy(update={\"extends\": choice.extends(pin)}) when a pin was chosen, else answers unchanged\nhscaffold.module.setup.wizard.wizard.SetupWizard: the constructor gains company: Optional[CompanyStep] = None before logger (default CompanyStep(self.console, self.folder)); the flow asks it after the five numbered steps and before the summary (run with asyncio.run where the flow is synchronous); on a cancellation after it, company.undo() is called before CANCELLED_LINE; build_config(answers) sets extends=answers.extends (left out of harness.yaml when None)\nhscaffold.module.adoption.review.step.step.ReviewStep.perform(): after a review that is not cancelled, pin = await CompanyChoice(self.state.root, self.console).choose() and self.state.extends = CompanyChoice.extends(pin) when a pin was chosen; a cancelled review asks nothing\nhscaffold.module.adoption.install.config.config (its build(self, state: AdoptState) -> HarnessConfig): the HarnessConfig gets extends=state.extends\nUsed: CompanyChoice(root: Path, console: TerminalConsole, source=None, pins=None, logger=None) with async choose() -> Optional[PackPin], extends(pin: PackPin) -> str, undo(pin: PackPin) -> None (hscaffold.module.lifecycle.company.choice.choice); WizardAnswers.extends: Optional[str] and AdoptState.extends: Optional[str]; HarnessConfig.extends: Optional[str].",
    "wave": 7,
    "adopted": [
      "tests/e2e/init/conftest.py"
    ]
  },
  {
    "id": "K17",
    "title": "Command: CompanyCommand for hscaffold company update",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K14"
    ],
    "files": [
      "src/hscaffold/command/lifecycle/company/__init__.py",
      "src/hscaffold/command/lifecycle/company/company.py",
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/hscaffold.py",
      "tests/command/test_hscaffold.py"
    ],
    "brief": "Write the command class of `hscaffold company update` (Proposed name) so K08's tests pass. Specifications: REQ-T01-13 criterion 6 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md) and BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md).\n\n- **Location:** `src/hscaffold/command/lifecycle/` holds five Python files already (`lifecycle`, `doctor`, `own`, `upgrade`, `uninstall`), the folder limit. So the roadmap's `command/lifecycle/company.py` becomes the sub-folder `command/lifecycle/company/`.\n- **No logic:** a command class has no branch, loop, try, with or comprehension, and calls the module (AGENT.md, \"Reversed\"). Model `register` on `WorkflowCommand` (`src/hscaffold/command/workflow.py`).\n- **Registration:** do NOT edit `src/hscaffold/command/hscaffold.py`. T9.62 holds it, so adding `CompanyCommand().register(app)` there is a follow-up recorded in the plan's assumptions.\n\nInterface (the tests and the code meet on it): Module hscaffold.command.lifecycle.company.company\n  class CompanyCommand(LifecycleCommand)  # LifecycleCommand of hscaffold.command.lifecycle.lifecycle; holds no logic\n    NAME: ClassVar[str] = \"company\"\n    HELP: ClassVar[str] = \"Manage the company configuration that harness.yaml extends.\"\n    UPDATE_HELP: ClassVar[str] = \"Show the newer company configuration and take it once you confirm.\"\n    ROLLBACK_HELP: ClassVar[str] = \"Go back to the previous pin of the company configuration.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]  # the bound update method\n    def register(self, app: typer.Typer) -> None  # adds a Typer group NAME with help HELP, holding the sub-command \"update\" (help UPDATE_HELP), as WorkflowCommand.register (hscaffold.command.workflow) adds its group\n    def update(self, ctx: typer.Context, rollback: Annotated[bool, typer.Option(\"--rollback\", help=CompanyCommand.ROLLBACK_HELP)] = False) -> None  # code = asyncio.run(CompanyUpdate(self._roots().project).update(rollback)); self._leave(ctx, code)\nUsed: CompanyUpdate(root: Path, console: Optional[TerminalConsole] = None, ...) with async update(rollback: bool = False) -> ExitCode (hscaffold.module.lifecycle.company.update.update).",
    "done_when": "`uv run pytest tests/command/lifecycle -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/command/lifecycle` and `uv run mypy src/hscaffold/command/lifecycle` pass.",
    "interface": "Module hscaffold.command.lifecycle.company.company\n  class CompanyCommand(LifecycleCommand)  # LifecycleCommand of hscaffold.command.lifecycle.lifecycle; holds no logic\n    NAME: ClassVar[str] = \"company\"\n    HELP: ClassVar[str] = \"Manage the company configuration that harness.yaml extends.\"\n    UPDATE_HELP: ClassVar[str] = \"Show the newer company configuration and take it once you confirm.\"\n    ROLLBACK_HELP: ClassVar[str] = \"Go back to the previous pin of the company configuration.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]  # the bound update method\n    def register(self, app: typer.Typer) -> None  # adds a Typer group NAME with help HELP, holding the sub-command \"update\" (help UPDATE_HELP), as WorkflowCommand.register (hscaffold.command.workflow) adds its group\n    def update(self, ctx: typer.Context, rollback: Annotated[bool, typer.Option(\"--rollback\", help=CompanyCommand.ROLLBACK_HELP)] = False) -> None  # code = asyncio.run(CompanyUpdate(self._roots().project).update(rollback)); self._leave(ctx, code)\nUsed: CompanyUpdate(root: Path, console: Optional[TerminalConsole] = None, ...) with async update(rollback: bool = False) -> ExitCode (hscaffold.module.lifecycle.company.update.update).",
    "wave": 7,
    "adopted": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/hscaffold.py",
      "tests/command/test_hscaffold.py"
    ]
  },
  {
    "id": "K18",
    "title": "READMEs of the folders the company level changes",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K10",
      "K11",
      "K12",
      "K13",
      "K14",
      "K15",
      "K16",
      "K17"
    ],
    "files": [
      "src/hscaffold/core/config/README.md",
      "src/hscaffold/engine/managed/README.md",
      "src/hscaffold/model/engine/managed/README.md",
      "src/hscaffold/extension/registry/README.md",
      "src/hscaffold/module/lifecycle/README.md",
      "src/hscaffold/module/adoption/README.md",
      "src/hscaffold/model/module/setup/README.md",
      "src/hscaffold/model/module/adoption/README.md",
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/model/module/lifecycle/README.md",
      "src/hscaffold/module/setup/README.md",
      "docs/manual/f09-team-collaboration.md"
    ],
    "brief": "Update the README of each folder whose code this ticket changed (TKT-29), in the shape of the `readme` skill (`.claude/skills/readme/`): prose on how it works and an updated Mermaid diagram. Specifications to describe: REQ-T01-13 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md), BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md), D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md), E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md).\n\n- `core/config`: `CompanyLevelFile`, and the resolution in `HarnessConfigFile.load`/`resolve`. The levels apply engine, then company, then project, and a locked key stays locked. Also say where `FolderDigest` sits in `core/file`.\n- `engine/managed`: `CompanyOverrideFolder`.\n- `model/engine/managed`: `OverrideLayer`, plus `layers` in the report and the manifest.\n- `extension/registry`: the store hashes through `FolderDigest`, and the kind `company`.\n- `module/lifecycle`: the `company` module (pins, choice, update) and the doctor's company check.\n- `module/adoption`: the company question after the review, and `extends` in the built `harness.yaml`.\n- `module/setup`: the company question of the wizard (`CompanyStep`), and the company override layer in generation (`PackSet.overrides`, `layers` in the managed files).\n- `model/core/config`: `CompanyReference`, `CompanyConfig` and `HarnessConfig.extends`.\n- `model/module/lifecycle`: `CompanyChange`.\n- `model/module/setup` and `model/module/adoption`: the `extends` answer and state.\n- Also name the company repository's layout: a pack manifest of kind `company`, `harness.yaml` with `locked`, `overrides/`, and an optional `hscaffold.lock`.\n\n**README files of merged tickets:** `src/hscaffold/model/core/config/README.md` and `src/hscaffold/module/setup/README.md` now hold the text that T9.32 and T9.62 merged on develop. This task owns them because `check_plan.py` needs every changed folder's README owned (TKT-29, LV-P0-02). Write your changes on top of that text and keep what they added. Do not edit `src/hscaffold/command/README.md` or `docs/technical/configuration.md`: this ticket does not own them. If a check blocks on one of them, report it in `blocked_by`.\n\nDo not draw or touch any `.graphify/` folder, nor `backend/models/importers.yaml`. British English, no em dash. Also add a section `## Follow the company configuration` to docs/manual/f09-team-collaboration.md, in the page's shape: what `hscaffold company update` does (it shows the change of every resolved key and rendered file, writes nothing until you confirm, the change reaches the project through a pull request as BR-F9-05 says, and `--rollback` goes back to the previous pin, REQ-T01-13 criterion 6), that `hscaffold doctor` reports a newer company version, and a console block with the real output of `hscaffold company --help` and of `hscaffold company update --help`. Name the command `company` in the chapter's list of commands. tests/layout/documentation/manual/help/test_coverage.py must pass.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder <folder>` prints nothing for each of these folders: `src/hscaffold/core/config`, `src/hscaffold/engine/managed`, `src/hscaffold/model/engine/managed`, `src/hscaffold/extension/registry`, `src/hscaffold/module/lifecycle`, `src/hscaffold/module/adoption`, `src/hscaffold/model/module/setup`, `src/hscaffold/model/module/adoption`, `src/hscaffold/model/core/config`, `src/hscaffold/model/module/lifecycle` and `src/hscaffold/module/setup`, and uv run pytest tests/layout/documentation/manual/help/test_coverage.py passes.",
    "interface": "",
    "wave": 8
  }
]
```

</details>
