# 🎫 T9.41: The pack index and pack licences

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T01-11](../../specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md)
- [📜 D61](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)
- [🗃️ E-F3-04](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)
- [📌 REQ-T01-07: Packs from a Git repository, versioned, signed and pinned](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)
- [📝 UC-F3-09: Install a pack from a Git repository](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md)
- [📏 BR-F3-08: Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [🔌 I-T01-02 harness.yaml schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [Security](../../specs/05-non-functional/security.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.41 adds a pack index and pack licences to the pack registry. Five layers change: the models (licence, link and index models, new optional fields on the manifest, pin and preview, and `packs.index` in harness.yaml), the extension (a `PackIndexFile` that fetches an index's Git repository at its pinned tag, checks the tag's signature and resolves a name, plus name resolution in `PackSource` and `Registry`), and the module flows (`rule pack add` resolves names, the previews of `rule pack update` and `workflow update` show the source, index, licence, homepage and any licence change, and `doctor` warns about withdrawn pins). The plan has 19 tasks. Wave 1 is eight test-writers, one per behaviour, so it stays within the limit of 8 agents. Eight implementers follow, in dependency order, each pinned to the same interface text as its tests. Two doc-writers then update the READMEs of extension/registry, model/core/config, model, module/lifecycle and module/rule. No other ticket is open, so the facts lock no file. Every shared file is free, and each task owns its files alone. Two test folders are already at the five-file limit, so no new file goes there: `tests/module/lifecycle/doctor/` gets a `withdrawal/` sub-folder, and the workflow update's licence change is tested through the existing `workflow/preview/test_preview.py`.

## 🧐 Assumptions

- REQ-T01-11 is proposed, waiting for the owner: the names `packs.index`, `licence` and `homepage`, the `proprietary` form and the absence of a default index are Proposed. The ticket takes them as written.
- The roadmap row says "each entry signed", while REQ-T01-11 signs the index file by a Git tag and gives an entry no signature of its own. The ticket takes the requirement: an entry is signed by the tag of its index.
- The specifications name no file name or file format for the index. The plan proposes one, YAML with kebab-case keys as the other files the engine reads, and the person approves it.
- The roadmap row's paths name no `command/`, `module/` or `conf/` folder, but criteria 7 to 9 need `doctor` to warn and the previews of `pack add` and `pack update` to show the licence. The plan lists any file it changes outside those paths.
- The specifications do not say which commands `pack update` covers for each pack kind. The ticket takes it as the existing update and preview flows of pinned packs, and adds no command.
- The harness configuration model holds no `packs` key today, so the ticket adds only what `packs.index` needs, under `model/core/config/harness/`.
- The index file is `hscaffold-index.yaml` at the root of the index repository, in YAML with the top key `packs`. That key holds a list of entries with the kebab-case keys `name`, `kind`, `source`, `owner`, `licence`, `homepage` and `withdrawn`. The specifications name no file or format (TICKET.md assumption), so this is the plan's proposal, for the person to approve.
- `withdrawn` holds the withdrawal reason as a string. An entry without it is not withdrawn.
- Each item of `packs.index` in harness.yaml is a mapping `{url, tag}`, read in the order written. One url listed twice is refused. The key names `url` and `tag` are proposed.
- A licence is checked for its form only, never against the SPDX list (D61). The accepted forms are an SPDX identifier or expression with AND/OR/WITH, or `proprietary <http(s) URL>` with one space. A bare `proprietary` is refused.
- To keep D47 and criterion 12, the lock records `licence` only when the manifest states one, and leaves the key out otherwise. The preview shows `licence: not stated`. The lock reader still accepts `not stated` as E-F3-04 allows it. A homepage line is shown only when the manifest states a homepage.
- A source is treated as a pack name when it is a bare kebab-case word (no `/`, `\\`, `:` or `.`) and no folder of that name exists under the project root. Anything else is a Git source, as today.
- An index whose tag is unsigned, or whose signature does not verify, is refused outright with SEPackSourceIndexUnsignedError, with no name confirmation. This is more conservative than an unsigned pack, which may be confirmed by typing its name. A refused index stops the resolution, so no name is resolved past it.
- In the first index that holds the name, an entry of another kind than the one asked is refused, not skipped. An entry whose pack manifest names another pack is refused.
- For a pack whose current pin came from an index, an update from the same source keeps that pin's `index`.
- `doctor` reads the indexes as configured now, at their configured tags, and only for pins that record an index. An index it cannot read (unreachable, unsigned, invalid) gives a warning, never a failure.
- A licence change is shown in the preview and covered by each flow's existing single confirmation. `--yes` approves it as it approves any other change (BR-F3-08).
- `pack add` is taken as the existing `rule pack add`, which now resolves a name passed in its existing source argument. `pack update` is taken as `rule pack update` and `workflow update`. No command file changes, and `workflow update` resolves no names: it updates pins.
- The roadmap row names only the registry paths, so the plan also changes these files outside them, as TICKET.md allows: src/hscaffold/module/rule/pack/install/install.py, src/hscaffold/module/lifecycle/workflow/preview/preview.py, src/hscaffold/module/lifecycle/doctor/doctor.py with the new module/lifecycle/doctor/withdrawal/, and src/hscaffold/extension/registry/registry.py.
- tests/module/lifecycle/doctor/ and tests/module/lifecycle/workflow/update/update/ already hold five Python files each. The doctor tests go in a new withdrawal/ sub-folder, and the workflow update's licence change is tested through tests/module/lifecycle/workflow/preview/test_preview.py.
- The READMEs of the container folders above them (src/hscaffold/, src/hscaffold/extension/, src/hscaffold/module/) are left to the run, as the planner rules say.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K12](#k12) | 2 of 2 |
| 3 | [K10](#k10), [K11](#k11) | 2 of 2 |
| 4 | [K13](#k13), [K16](#k16) | 2 of 2 |
| 5 | [K14](#k14), [K17](#k17) | 2 of 2 |
| 6 | [K15](#k15), [K18](#k18) | 2 of 2 |
| 7 | [K19](#k19) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the new licence, link and pack index models | 🧪 test-writer | none | [K09](#k09), [K10](#k10) |
| 1 | [K02](#k02) Tests of the licence, homepage and index fields of the manifest, pin and preview | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K03](#k03) Tests of packs.index in the harness configuration | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K04](#k04) Tests of PackIndexFile with two local signed indexes | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K05](#k05) Tests of name resolution and licences in PackSource and Registry.fetch | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K06](#k06) Tests of rule pack add by name and of the licence in the rule pack preview | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K07](#k07) Tests of the licence lines in the workflow update preview | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K08](#k08) Tests of the doctor warning for a withdrawn pinned pack | 🧪 test-writer | none | [K17](#k17) |
| 2 | [K09](#k09) The PackLicence and PackLink models | 🐍 implementer | [K01](#k01) | [K10](#k10), [K11](#k11) |
| 2 | [K12](#k12) The packs.index section of harness.yaml | 🐍 implementer | [K03](#k03) | [K13](#k13), [K17](#k17), [K15](#k15), [K18](#k18) |
| 3 | [K10](#k10) The pack index models: PackIndexEntry, PackIndex and PackIndexMatch | 🐍 implementer | [K01](#k01), [K09](#k09) | [K13](#k13), [K18](#k18) |
| 3 | [K11](#k11) Licence, homepage and index fields of PackManifest, PackPin and PackPreview | 🐍 implementer | [K02](#k02), [K09](#k09) | [K13](#k13), [K16](#k16), [K18](#k18) |
| 4 | [K13](#k13) PackIndexFile: read a signed pack index and resolve a name | 🐍 implementer | [K04](#k04), [K10](#k10), [K11](#k11), [K12](#k12) | [K14](#k14), [K17](#k17), [K18](#k18) |
| 4 | [K16](#k16) The licence lines in the workflow update preview | 🐍 implementer | [K07](#k07), [K11](#k11) | [K19](#k19) |
| 5 | [K14](#k14) PackSource and Registry.fetch: resolve pack names and record licences | 🐍 implementer | [K05](#k05), [K13](#k13) | [K15](#k15), [K18](#k18) |
| 5 | [K17](#k17) hscaffold doctor warns about a withdrawn pinned pack | 🐍 implementer | [K08](#k08), [K12](#k12), [K13](#k13) | [K19](#k19) |
| 6 | [K15](#k15) rule pack add by name, and the licence in the rule pack preview | 🐍 implementer | [K06](#k06), [K12](#k12), [K14](#k14) | [K19](#k19) |
| 6 | [K18](#k18) READMEs of the registry, the configuration models and the models | 📝 doc-writer | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | none |
| 7 | [K19](#k19) READMEs of the lifecycle and rule modules | 📝 doc-writer | [K15](#k15), [K16](#k16), [K17](#k17) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the new licence, link and pack index models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the licence, homepage and index fields of the manifest, pin and preview"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of packs.index in the harness configuration"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of PackIndexFile with two local signed indexes"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of name resolution and licences in PackSource and Registry.fetch"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of rule pack add by name and of the licence in the rule pack preview"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the licence lines in the workflow update preview"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the doctor warning for a withdrawn pinned pack"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The PackLicence and PackLink models"]:::implementer
    K12["K12 · 🐍 implementer<br/>The packs.index section of harness.yaml"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>The pack index models: PackIndexEntry, PackIndex and PackIndexMatch"]:::implementer
    K11["K11 · 🐍 implementer<br/>Licence, homepage and index fields of PackManifest, PackPin and PackPreview"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K13["K13 · 🐍 implementer<br/>PackIndexFile: read a signed pack index and resolve a name"]:::implementer
    K16["K16 · 🐍 implementer<br/>The licence lines in the workflow update preview"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K14["K14 · 🐍 implementer<br/>PackSource and Registry.fetch: resolve pack names and record licences"]:::implementer
    K17["K17 · 🐍 implementer<br/>hscaffold doctor warns about a withdrawn pinned pack"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K15["K15 · 🐍 implementer<br/>rule pack add by name, and the licence in the rule pack preview"]:::implementer
    K18["K18 · 📝 doc-writer<br/>READMEs of the registry, the configuration models and the models"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K19["K19 · 📝 doc-writer<br/>READMEs of the lifecycle and rule modules"]:::doc_writer
  end
  K01 --> K09
  K03 --> K12
  K01 --> K10
  K09 --> K10
  K02 --> K11
  K09 --> K11
  K04 --> K13
  K10 --> K13
  K11 --> K13
  K12 --> K13
  K07 --> K16
  K11 --> K16
  K05 --> K14
  K13 --> K14
  K08 --> K17
  K12 --> K17
  K13 --> K17
  K06 --> K15
  K12 --> K15
  K14 --> K15
  K10 --> K18
  K11 --> K18
  K12 --> K18
  K13 --> K18
  K14 --> K18
  K15 --> K19
  K16 --> K19
  K17 --> K19
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the new licence, link and pack index models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/registry/source/licence/test_licence.py`
- `tests/model/extension/registry/source/link/test_link.py`
- `tests/model/extension/registry/source/index/test_index.py`
- `tests/model/extension/registry/source/index/entry/test_entry.py`
- `tests/model/extension/registry/source/index/match/test_match.py`

**Done when:** `uv run ruff check tests/model/extension/registry/source/licence tests/model/extension/registry/source/link tests/model/extension/registry/source/index` passes. `uv run pytest tests/model/extension/registry/source/licence tests/model/extension/registry/source/link tests/model/extension/registry/source/index -n 2` fails only because the modules of the interface do not exist yet.

**Brief:**

Write the pytest tests of five new Pydantic models of T9.41, before their code exists, against the interface below. The models are `PackLink`, `PackLicence`, `PackIndexEntry`, `PackIndex` and `PackIndexMatch`.

Specifications:
- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 3 and 6: an index entry holds a kebab-case `name` unique in the index, `kind`, `source` (a Git URL) and `owner`, and optionally `licence`, `homepage`, and `withdrawn` with a reason. A licence is an SPDX identifier, or `proprietary` with a URL to its terms.
- D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): the engine shows and records a licence, never enforces one.
- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md): the lock's `licence` and `index`.

Rules (AGENT.md, Tests):
- One `Test<Model>` class per file.
- Every model gets the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`, plus one test per rule below, named as sentences and using `pytest.mark.parametrize` for cases of one behaviour.
- Assert the specific exception (`pytest.raises(SEPackLicenceInvalidText)`), imported from its exception package. A refused value outside the field's own validator surfaces as that exception or as a pydantic `ValidationError` wrapping it: assert the specific class the interface names.
- No `__init__.py` and no mocks.

Cover at least these:
- SPDX identifiers and expressions accepted (`Apache-2.0`, `MIT`, `MIT OR Apache-2.0`).
- `proprietary https://example.org/terms` accepted, with `terms` giving the URL.
- Refused: bare `proprietary`, `not stated`, an empty licence, and a proprietary URL with a password.
- A link with a non-http(s) scheme, whitespace or a user name refused.
- A non-kebab-case entry name, an unknown kind, a credential in the source and an empty owner refused.
- `withdrawn` keeps its reason, and `is_withdrawn` follows it.
- An index with two entries of one name refused, `find` returning the entry or `None`, and `FILE_NAME` equal to `hscaffold-index.yaml`.
- A match whose index has no `@` refused.

Interface (the tests and the code meet on it): All models are pydantic `BaseModel`s with `model_config = ConfigDict(extra="forbid", frozen=True)`.
- Every field has a `Field(description=...)` and a `@field_validator(mode="before")` named `validate_<field>` (no `@classmethod`) that raises its own exception.
- Each exception is built as `Exc(cause: str, action: str)`, as the existing `PackManifest` exceptions are.
- Exceptions subclass `hscaffold.core.exception.SEInvalidModelException` and are imported from their exception package, whose `__init__.py` re-exports them in a sorted `__all__`.

1. hscaffold.model.extension.registry.source.link.link
   class PackLink(BaseModel)
     SCHEMES: ClassVar[Tuple[str, ...]] = ("http", "https")
     url: str  -- stripped. Refused with SEPackLinkInvalidUrl: a non-string, an empty string, any whitespace, a scheme outside SCHEMES, no host, a user name or a password.
   hscaffold.model.extension.registry.source.link.exception (file pack_link_exceptions.py):
     SEInvalidPackLinkException(SEInvalidModelException)
     SEPackLinkInvalidUrl(SEInvalidPackLinkException)

2. hscaffold.model.extension.registry.source.licence.licence
   class PackLicence(BaseModel)
     PROPRIETARY: ClassVar[str] = "proprietary"
     NOT_STATED: ClassVar[str] = "not stated"
     SPDX_PATTERN: ClassVar[str] = r"^[A-Za-z0-9][A-Za-z0-9.+-]*( (AND|OR|WITH) [A-Za-z0-9][A-Za-z0-9.+-]*)*$"
     text: str  -- stripped. Accepted:
       - an SPDX identifier or expression matching SPDX_PATTERN whose lower-case form is not "proprietary" (Apache-2.0, MIT, "MIT OR Apache-2.0");
       - "proprietary &lt;url>" (one space), whose url PackLink accepts.
       Refused with SEPackLicenceInvalidText: a non-string, empty text, "proprietary" without a URL, a proprietary URL PackLink refuses (raised from the PackLink error), "not stated", anything else.
     @property terms -> Optional[str]: the URL of a proprietary licence, else None.
   hscaffold.model.extension.registry.source.licence.exception (file pack_licence_exceptions.py):
     SEInvalidPackLicenceException(SEInvalidModelException)
     SEPackLicenceInvalidText(SEInvalidPackLicenceException)

3. hscaffold.model.extension.registry.source.index.entry.entry
   class PackIndexEntry(BaseModel)
     NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
     CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]] = ("http", "https")
     name: str  -- kebab-case, stripped, else SEPackIndexEntryInvalidName
     kind: PackKind (hscaffold.model.extension.registry.source.enums)  -- a PackKind or its value, else SEPackIndexEntryInvalidKind
     source: str  -- a Git URL or path: stripped, non-empty, no whitespace, no password and no user name on an http(s) URL (the rule of PackPin.source), else SEPackIndexEntryInvalidSource
     owner: str  -- a non-empty stripped string, else SEPackIndexEntryInvalidOwner
     licence: Optional[str] = None  -- None, else PackLicence(text=value).text, else SEPackIndexEntryInvalidLicence (raised from the PackLicence error)
     homepage: Optional[str] = None  -- None, else PackLink(url=value).url, else SEPackIndexEntryInvalidHomepage
     withdrawn: Optional[str] = None  -- the reason the entry was withdrawn: None, else a non-empty stripped string, else SEPackIndexEntryInvalidWithdrawn
     @property is_withdrawn -> bool: withdrawn is not None
   hscaffold.model.extension.registry.source.index.entry.exception (file pack_index_entry_exceptions.py):
     SEInvalidPackIndexEntryException(SEInvalidModelException), then, sorted, its subclasses: SEPackIndexEntryInvalidHomepage, SEPackIndexEntryInvalidKind, SEPackIndexEntryInvalidLicence, SEPackIndexEntryInvalidName, SEPackIndexEntryInvalidOwner, SEPackIndexEntryInvalidSource, SEPackIndexEntryInvalidWithdrawn

4. hscaffold.model.extension.registry.source.index.index
   class PackIndex(BaseModel)
     FILE_NAME: ClassVar[str] = "hscaffold-index.yaml"
     packs: List[PackIndexEntry] = Field(default_factory=list)
       - None becomes [];
       - not a list or tuple: SEPackIndexInvalidPacks;
       - mappings are validated as PackIndexEntry, whose exceptions propagate;
       - two entries with one name: SEPackIndexDuplicateName;
       - entries are kept in the order of the file.
     find(self, name: str) -> Optional[PackIndexEntry]
   hscaffold.model.extension.registry.source.index.exception (file pack_index_exceptions.py):
     SEInvalidPackIndexException(SEInvalidModelException), SEPackIndexDuplicateName, SEPackIndexInvalidPacks

5. hscaffold.model.extension.registry.source.index.match.match
   class PackIndexMatch(BaseModel)
     entry: PackIndexEntry  -- a PackIndexEntry or a mapping that validates as one, else SEPackIndexMatchInvalidEntry
     index: str  -- the index and its tag, "&lt;url>@&lt;tag>": stripped, non-empty, no whitespace and holding "@", else SEPackIndexMatchInvalidIndex
   hscaffold.model.extension.registry.source.index.match.exception (file pack_index_match_exceptions.py):
     SEInvalidPackIndexMatchException(SEInvalidModelException), SEPackIndexMatchInvalidEntry, SEPackIndexMatchInvalidIndex

### <a id="k02"></a>K02: Tests of the licence, homepage and index fields of the manifest, pin and preview

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/registry/source/manifest/test_manifest.py`
- `tests/model/extension/registry/source/pin/test_pin.py`
- `tests/model/extension/registry/source/preview/test_preview.py`

**Done when:** `uv run ruff check tests/model/extension/registry/source/manifest tests/model/extension/registry/source/pin tests/model/extension/registry/source/preview` passes. The existing tests of those three files still pass, and the new ones fail only because the new fields, `terms()` and the new exceptions do not exist yet.

**Brief:**

Extend the existing tests of `PackManifest`, `PackPin` and `PackPreview` for their new optional fields, against the interface below. Leave every existing test as it is: a pin, manifest or preview without the new fields must validate and dump exactly as before (D47, criterion 12).

Specifications:
- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1, 6 and 7.
- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md): the lock fields `licence` and `index`.
- D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Tests to add:
- A manifest with an SPDX licence and a homepage, and a manifest with `proprietary https://...`.
- A bad licence refused with SEPackManifestInvalidLicence, and a bad homepage with SEPackManifestInvalidHomepage.
- A pin with `licence: not stated` or an SPDX licence and `index: https://example.org/index@2026.12`.
- A pin index without `@`, with whitespace or with a credential refused with SEPackPinInvalidIndex.
- A pin dumped with `exclude_none=True` holding neither key when they are None.
- `PackPreview.terms()` for:
  - a pack with no licence (`licence: not stated`, no homepage line);
  - a pack with a licence and a homepage;
  - a pin with an index (the `index:` line);
  - a licence change (`licence changed: MIT -> Apache-2.0`, and `not stated -> MIT` when previous_licence is None).
- `licence_changed` that is not a bool refused, and None becoming False.

Follow AGENT.md, Tests: assert the specific exception, sentence names, parametrize, no mocks, and keep one Test class per file.

Interface (the tests and the code meet on it): The existing models of hscaffold.model.extension.registry.source gain optional fields. Every existing field, default and exception is unchanged, so an existing pin, manifest or preview validates and dumps as before (D47).

They use two new models:
- PackLicence (hscaffold.model.extension.registry.source.licence.licence): text: str, ClassVar NOT_STATED = "not stated"; raises SEPackLicenceInvalidText; accepts an SPDX identifier or expression, or "proprietary &lt;http(s) url>".
- PackLink (hscaffold.model.extension.registry.source.link.link): url: str, an http(s) URL without a credential; raises SEPackLinkInvalidUrl.

Each new validator is `@field_validator(mode="before")`, named `validate_<field>` with no `@classmethod`, and raises `Exc(cause, action)`. The new exceptions are added to the model's grouped exceptions file, after its base class and sorted, and re-exported in the sorted `__all__` of its exception package.

1. hscaffold.model.extension.registry.source.manifest.manifest.PackManifest
   + licence: Optional[str] = None  -- None stays None, else PackLicence(text=value).text, else SEPackManifestInvalidLicence (raised from the PackLicence error)
   + homepage: Optional[str] = None  -- None stays None, else PackLink(url=value).url, else SEPackManifestInvalidHomepage
   hscaffold.model.extension.registry.source.manifest.exception adds SEPackManifestInvalidHomepage(SEInvalidPackManifestException) and SEPackManifestInvalidLicence(SEInvalidPackManifestException).

2. hscaffold.model.extension.registry.source.pin.pin.PackPin
   + licence: Optional[str] = None  -- None, PackLicence.NOT_STATED or PackLicence(text=value).text, else SEPackPinInvalidLicence
   + index: Optional[str] = None  -- the pack index and its tag the name was resolved through, "&lt;url>@&lt;tag>". None, else stripped, non-empty, no whitespace, holding "@", with no password and no user name on an http(s) URL; else SEPackPinInvalidIndex.
   hscaffold.model.extension.registry.source.pin.exception adds SEPackPinInvalidIndex(SEInvalidPackPinException) and SEPackPinInvalidLicence(SEInvalidPackPinException).
   The lock is rendered with exclude_none, so both keys are left out when they are None.

3. hscaffold.model.extension.registry.source.preview.preview.PackPreview
   + NOT_STATED: ClassVar[str] = "not stated"
   + homepage: Optional[str] = None  -- None, else PackLink(url=value).url, else SEPackPreviewInvalidHomepage
   + previous_licence: Optional[str] = None  -- the licence of the pin in force, set when the licence changed: None, PackLicence.NOT_STATED or a PackLicence text, else SEPackPreviewInvalidPreviousLicence
   + licence_changed: bool = False  -- None becomes False; anything but a bool: SEPackPreviewInvalidLicenceChanged
   + terms(self) -> List[str]: the lines, in this order:
     - "source: &lt;pin.source>";
     - "index: &lt;pin.index>", only when pin.index is set;
     - "licence: &lt;pin.licence or 'not stated'>";
     - "homepage: &lt;homepage>", only when homepage is set;
     - "licence changed: &lt;previous_licence or 'not stated'> -> &lt;pin.licence or 'not stated'>", only when licence_changed.
   hscaffold.model.extension.registry.source.preview.exception adds SEPackPreviewInvalidHomepage, SEPackPreviewInvalidLicenceChanged and SEPackPreviewInvalidPreviousLicence, each a subclass of SEInvalidPackPreviewException.

### <a id="k03"></a>K03: Tests of packs.index in the harness configuration

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/harness/pack/test_config.py`
- `tests/model/core/config/harness/pack/index/test_index.py`
- `tests/model/core/config/harness/config/test_config.py`

**Done when:** `uv run ruff check tests/model/core/config/harness` passes. `uv run pytest tests/model/core/config/harness -n 2` fails only because `PacksConfig`, `PackIndexConfig` and `HarnessConfig.packs` do not exist yet, and every test that existed before still passes.

**Brief:**

Write the tests of the new `packs` section of harness.yaml (`PacksConfig`) and of its `index` items (`PackIndexConfig`), and add to the existing `TestHarnessConfig` the tests of its new optional `packs` field, against the interface below.

Specifications:
- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1 and 2: `packs.index` is a list of Git URLs, each with a pinned tag, read in order.
- I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): `packs` holds the pack indexes names are resolved through.
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a harness.yaml without `packs` behaves as today.

Write the six model tests of each model (AGENT.md, Tests). Then cover:
- The kebab-case keys `url` and `tag`, and an unknown key refused by the HarnessSection base (SEHarnessConfigUnknownKey).
- A missing `tag` refused (SEHarnessConfigMissingKey).
- A URL with a password or with whitespace refused (SEPackIndexConfigInvalidUrl), and an empty tag refused (SEPackIndexConfigInvalidTag).
- `reference` equal to `<url>@<tag>`.
- `index` None becoming [], the order kept, a non-list refused, and one url listed twice refused (SEPacksConfigInvalidIndex).
- In the existing tests/model/core/config/harness/config/test_config.py, add tests in the existing class: a harness.yaml mapping with `packs: {index: [...]}` validating to a PacksConfig, and one without `packs` leaving `packs` None and dumping exactly as before.

Leave the existing tests unchanged.

Interface (the tests and the code meet on it): 1. hscaffold.model.core.config.harness.pack.index.index
   class PackIndexConfig(HarnessSection)  (hscaffold.model.core.config.harness_section.HarnessSection: keys are kebab-case; unknown keys raise SEHarnessConfigUnknownKey, missing required keys SEHarnessConfigMissingKey, credential keys SEHarnessConfigCredential)
     SECTION: ClassVar[str] = "packs.index"
     url: str  -- required: the Git URL or path of the index repository. Stripped, non-empty, no whitespace, no password and no user name on an http(s) URL; else SEPackIndexConfigInvalidUrl.
     tag: str  -- required: the pinned tag. Stripped, non-empty, no whitespace; else SEPackIndexConfigInvalidTag.
     @property reference -> str: f"{url}@{tag}"
   hscaffold.model.core.config.harness.pack.index.exception (file pack_index_config_exceptions.py): SEInvalidPackIndexConfigException(SEInvalidModelException of hscaffold.core.exception.base_exceptions), SEPackIndexConfigInvalidTag, SEPackIndexConfigInvalidUrl

2. hscaffold.model.core.config.harness.pack.config
   class PacksConfig(HarnessSection)
     SECTION: ClassVar[str] = "packs"
     index: List[PackIndexConfig] = Field(default_factory=list)
       - None becomes [];
       - not a list: SEPacksConfigInvalidIndex;
       - items are mappings validated as PackIndexConfig;
       - one url listed twice: SEPacksConfigInvalidIndex;
       - the order is kept, since it is the resolution order.
   hscaffold.model.core.config.harness.pack.exception (file packs_config_exceptions.py): SEInvalidPacksConfigException(SEInvalidModelException), SEPacksConfigInvalidIndex

3. hscaffold.model.core.config.harness.config.config.HarnessConfig (existing)
   + packs: Optional[PacksConfig] = None (key `packs`), with validate_packs(cls, value: JsonValue) -> Union[JsonValue, PacksConfig]: None stays None, else the value, left to PacksConfig.
   A harness.yaml without `packs` validates and dumps exactly as before.

Each validator is `@field_validator(mode="before")`, named `validate_<field>` with no `@classmethod`, and raises `Exc(cause, action)`. Each exception package re-exports its exceptions in a sorted `__all__`.

### <a id="k04"></a>K04: Tests of PackIndexFile with two local signed indexes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/extension/registry/source/index/test_index.py`
- `tests/extension/registry/source/exception/test_pack_source_errors.py`

**Done when:** `uv run ruff check tests/extension/registry/source/index tests/extension/registry/source/exception` passes. `uv run pytest tests/extension/registry/source/index tests/extension/registry/source/exception -n 2` fails only because `PackIndexFile` and the new errors do not exist yet, and the tests that existed before still pass.

**Brief:**

Write the tests of `PackIndexFile`, which reads a pack index from a Git repository at a pinned tag, checks the tag's signature and resolves names. Also extend the existing tests of the pack source errors with the five new errors. Follow the interface below.

Specifications:
- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1 to 5, and its Tests section: two local Git indexes with signed tags.
- REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md): an index that does not verify is refused as an unsigned pack is.
- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md).

Build the indexes with the existing `local_source` fixture of tests/extension/registry/source/conftest.py and its `LocalSource` helper (tests/extension/registry/source/local_source.py), which this folder inherits:
- `local_source("index-a").with_file("hscaffold-index.yaml", text).tag("v1")` for a trusted SSH-signed tag;
- `signing="none"` for an unsigned annotated tag;
- `signing="untrusted"` for a signature Git does not trust.

The index YAML has the top key `packs:`, a list of entries with the keys `name`, `kind`, `source`, `owner`, `licence`, `homepage` and `withdrawn` (the reason). Edit neither local_source.py nor the conftest. Run the coroutines through `asyncio.run` (the `async-test` convention). Use real Git, no mocks.

Cover:
- `load` of a valid folder, a missing file, bad YAML and an invalid entry (SEPackSourceIndexError).
- `read` of a signed index returning its entries.
- An unsigned index and an untrusted signature both refused with SEPackSourceIndexUnsignedError.
- `<root>/.hscaffold` holding no `index-*` folder after each read, failed ones included.
- The index repository unchanged after a read: same HEAD, the same tags and the same files (criterion 5).
- `resolve`:
  - a name in the first index;
  - a name found only in the second index;
  - a name in both indexes, where the first wins and the match's index is the first reference;
  - an empty list of indexes (SEPackSourceIndexMissingError, whose cause names `packs.index`);
  - a name in no index (SEPackSourceIndexNameError);
  - another kind (SEPackSourceIndexError);
  - a withdrawn entry (SEPackSourceWithdrawnError, its message quoting the reason);
  - an unsigned first index stopping the resolution (no name resolved from it).
- `withdrawn`: a pin whose recorded index holds its entry withdrawn returned, a pin with no index ignored, and no indexes giving [].

The tests skip, as LocalSource does, where ssh-keygen is missing, and they pass on Windows, macOS and Linux (criterion 11).

Interface (the tests and the code meet on it): 1. hscaffold.extension.registry.source.exception (file pack_source_errors.py) gains five subclasses of SEPackSourceError, each built as Error(cause: str, action: str) and re-exported in the sorted __all__:
   - SEPackSourceIndexError: an index file is missing, unreadable, not a mapping or invalid, or holds the name under another kind.
   - SEPackSourceIndexMissingError: a pack is named without a URL and packs.index lists no index. Its cause names `packs.index`. Its action gives the URL form: give the Git URL of the pack instead, or add packs.index.
   - SEPackSourceIndexNameError: no index of packs.index holds the name.
   - SEPackSourceIndexUnsignedError: the tag of an index is unsigned or does not verify against the person's Git trust.
   - SEPackSourceWithdrawnError: the entry of the name is withdrawn. Its cause quotes the reason.

2. hscaffold.extension.registry.source.index.index
   class PackIndexFile
     TEMP_FOLDER: ClassVar[str] = ".hscaffold"
     TEMP_PREFIX: ClassVar[str] = "index-"
     __init__(self, root: Path, repository: Optional[PackRepository] = None, logger: Optional[Logger] = None) -> None
       attributes:
       - root (Path);
       - repository (PackRepository of hscaffold.extension.registry.source.repository.repository, a new one when None);
       - tree (FileTree of hscaffold.core.file.tree.tree);
       - logger.
     load(self, folder: Path) -> PackIndex   (sync)
       Reads folder / PackIndex.FILE_NAME as UTF-8 YAML with the top key `packs`. A file that is missing, unreadable, not YAML, not a mapping or invalid (any SEInvalidModelException or pydantic ValidationError) raises SEPackSourceIndexError.
     async read(self, index: PackIndexConfig) -> PackIndex
       - Clones index.url at index.tag (PackRepository.clone) into a new folder &lt;root>/.hscaffold/index-*.
       - Reads PackRepository.signature_of(index.url, folder, index.tag). PackPin.UNSIGNED, or an SEPackSourceSignatureError, raises SEPackSourceIndexUnsignedError, raised from the cause. SEPackSourceUnreachableError passes through.
       - Then calls load(folder).
       - The folder is removed on every path.
       - Only clone, cat-file and verify-tag run, so nothing is written to the index repository.
     async resolve(self, kind: PackKind, name: str, indexes: Sequence[PackIndexConfig]) -> PackIndexMatch
       - An empty indexes list raises SEPackSourceIndexMissingError, and nothing is read.
       - Reads the indexes in order and stops at the first whose PackIndex.find(name) holds the name. No later index is read.
       - When that entry's kind differs from kind: SEPackSourceIndexError. When it is withdrawn: SEPackSourceWithdrawnError, quoting the reason. Otherwise it returns PackIndexMatch(entry=entry, index=index.reference).
       - When no index holds the name: SEPackSourceIndexNameError.
       - An index that does not verify raises SEPackSourceIndexUnsignedError, and no name is resolved from it.
     async withdrawn(self, pins: Sequence[PackPin], indexes: Sequence[PackIndexConfig]) -> List[PackIndexMatch]
       - Looks only at the pins whose `index` is set.
       - Reads, once each, every configured index whose url equals the part of pin.index before its last "@".
       - Returns, in the order of the pins, a PackIndexMatch(entry=entry, index=&lt;the configured index's reference>) for each pin whose name and kind an index entry holds as withdrawn.
       - With no pin holding an index, or no indexes, it returns [] and runs no Git.
       - The errors of read() pass through.
     It never logs a URL, a source or Git's output.

The models it uses:
- PackIndex (hscaffold.model.extension.registry.source.index.index): FILE_NAME = "hscaffold-index.yaml", packs: List[PackIndexEntry], find(name) -> Optional[PackIndexEntry].
- PackIndexEntry (hscaffold.model.extension.registry.source.index.entry.entry): name, kind: PackKind, source, owner, licence, homepage, withdrawn: Optional[str] (the reason), is_withdrawn.
- PackIndexMatch (hscaffold.model.extension.registry.source.index.match.match): entry: PackIndexEntry, index: str.
- PackIndexConfig (hscaffold.model.core.config.harness.pack.index.index): url, tag, reference = "&lt;url>@&lt;tag>".
- PackPin (hscaffold.model.extension.registry.source.pin.pin), with the new index: Optional[str] and licence: Optional[str].
- PackKind (hscaffold.model.extension.registry.source.enums).

### <a id="k05"></a>K05: Tests of name resolution and licences in PackSource and Registry.fetch

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/extension/registry/source/test_source.py`
- `tests/extension/registry/test_registry.py`

**Done when:** `uv run ruff check tests/extension/registry/source/test_source.py tests/extension/registry/test_registry.py` passes. The existing tests of both files still pass, and the new ones fail only because the interface below is not built yet.

**Brief:**

Add to the existing `TestPackSource` (tests/extension/registry/source/test_source.py) and `TestRegistry` (tests/extension/registry/test_registry.py) the tests of name resolution through pack indexes and of pack licences, against the interface below. Leave every existing test unchanged: with no indexes and a Git source, `preview` behaves as today (criterion 12).

Specifications:
- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1, 2, 3, 5, 6, 7 and 8.
- REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md).
- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md): the lock fields `licence` and `index`.
- UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md).
- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Use the `local_source` fixture and `LocalSource` helper as the existing tests do, for both the packs and two signed indexes. A pack manifest with a licence is `with_file("hscaffold-pack.yaml", ...)` or `with_manifest` plus the extra lines. Index YAML has the top key `packs:` and entries `name`, `kind`, `source` (the pack's `LocalSource.url`), `owner`, and optionally `licence`, `homepage` and `withdrawn`. Use asyncio.run and no mocks.

Cover:
- A name resolved from the first index, then a name only in the second. The pin's source is the entry's URL and pin.index is `<url>@<tag>` of that index. After install, the lock holds `index` and `licence` beside the pin.
- A name with no indexes refused (SEPackSourceIndexMissingError) with no `.hscaffold/pack-*` or `index-*` folder left and no lock written.
- An unsigned index refused (SEPackSourceIndexUnsignedError) and a withdrawn entry refused (SEPackSourceWithdrawnError with the reason), each writing nothing.
- An index entry whose pack manifest names another pack refused (SEPackSourceManifestError).
- `is_name`: true for `team-rules`; false for a file URL, `./team-rules`, a path holding `/`, and an existing folder of that name under the root.
- A pack with a licence and a homepage: pin.licence, preview.homepage, and `terms()` showing both with the source.
- A pack without a licence: pin.licence None, the lock without a `licence` key, and `terms()` holding `licence: not stated`.
- A licence change between two versions: install 1.0.0 with MIT, then preview 1.1.0 with Apache-2.0, giving licence_changed True and previous_licence `MIT`. Two versions with the same licence give False.
- The person's own Git configuration used, with no credential stored: a URL with a password still refused by SEPackSourceCredentialError.
- `Registry.fetch(kind, name, indexes=[...])` passing the indexes through to the preview.

Interface (the tests and the code meet on it): hscaffold.extension.registry.source.source.PackSource (existing; constructor unchanged: __init__(self, root: Path, engine_version: Optional[str] = None, logger: Optional[Logger] = None))
  + NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
  + attribute index: PackIndexFile = PackIndexFile(root, self.repository)  (hscaffold.extension.registry.source.index.index)
  + is_name(self, source: str) -> bool: True when source.strip() matches NAME_PATTERN and root / source.strip() does not exist. A URL, a path holding "/", "\\", ":" or ".", or an existing folder is a source.
  ~ async preview(self, kind: PackKind, source: str, version: Optional[str] = None, indexes: Optional[Sequence[PackIndexConfig]] = None) -> PackPreview
     - A name (is_name):
       - match = await self.index.resolve(kind, name, indexes or []). That call raises SEPackSourceIndexMissingError, SEPackSourceIndexNameError, SEPackSourceIndexUnsignedError, SEPackSourceIndexError or SEPackSourceWithdrawnError, and writes nothing, not even a checkout.
       - Then the pack is fetched from match.entry.source exactly as a Git source would be.
       - A manifest name that differs from the name raises SEPackSourceManifestError.
       - pin.index = match.index.
     - A source: as today. pin.index is the index of the pin in force when that pin's source equals this source, else None.
     - pin.licence = manifest.licence, which is None when the manifest states none, so the lock leaves the key out. preview.homepage = manifest.homepage.
     - With current = the lock's pin of this kind and manifest name: preview.licence_changed = current is not None and current.licence != manifest.licence, and preview.previous_licence = current.licence when it changed, else None.
     - Every existing error and behaviour is unchanged. With indexes None and a source, the preview is today's, but for the new optional fields.
  install, discard, remove and pinned are unchanged. The lock written by install records pin.licence and pin.index.

hscaffold.extension.registry.registry.Registry
  ~ async fetch(self, kind: PackKind, source: str, version: Optional[str] = None, indexes: Optional[Sequence[PackIndexConfig]] = None) -> PackPreview: passes indexes on to PackSource.preview.

What it uses:
- PackIndexFile.resolve(kind: PackKind, name: str, indexes: Sequence[PackIndexConfig]) -> PackIndexMatch.
- PackIndexConfig (hscaffold.model.core.config.harness.pack.index.index): url: str, tag: str, reference -> "&lt;url>@&lt;tag>".
- PackIndexMatch (hscaffold.model.extension.registry.source.index.match.match): entry: PackIndexEntry, index: str. PackIndexEntry has name, kind, source, owner, licence, homepage and withdrawn.
- PackPin: + licence: Optional[str], + index: Optional[str].
- PackManifest: + licence: Optional[str], + homepage: Optional[str].
- PackPreview: + homepage: Optional[str], + previous_licence: Optional[str], + licence_changed: bool, terms() -> List[str] ("source: ...", "index: ..." when set, "licence: &lt;licence or not stated>", "homepage: ..." when set, "licence changed: &lt;old or not stated> -> &lt;new or not stated>" when changed).
- The errors of hscaffold.extension.registry.source.exception: SEPackSourceIndexError, SEPackSourceIndexMissingError, SEPackSourceIndexNameError, SEPackSourceIndexUnsignedError, SEPackSourceWithdrawnError.

### <a id="k06"></a>K06: Tests of rule pack add by name and of the licence in the rule pack preview

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/pack/install/test_index.py`
- `tests/module/rule/pack/install/test_licence.py`

**Done when:** `uv run ruff check tests/module/rule/pack/install` passes. `uv run pytest tests/module/rule/pack/install -n 2` keeps the existing tests passing, and the new ones fail only because the interface is not built yet.

**Brief:**

Write two new test files for `RulePackInstall` (the flow of `rule pack add` and `rule pack update`), against the interface below:
- test_index.py, class `TestRulePackIndex`: adding by name through `packs.index`.
- test_licence.py, class `TestRulePackLicence`: the licence, homepage and source shown in the preview, and a licence change shown and asked about.

This folder holds three test files today, so it holds five afterwards: add no other file. Leave the existing test_add.py, test_update.py and test_refusal.py unchanged (criterion 12).

Specifications:
- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1, 2, 5, 6 and 7.
- UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md).
- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md): nothing is written without the person's approval.
- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md).
- D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).

Build the projects, packs and console the way the existing tests of this folder do: read them and reuse their fixtures and helpers from the conftest files above. Build the rule packs and two signed indexes with `tests.extension.registry.source.local_source.LocalSource`. If the Git signing configuration that fixture sets is not reachable from here, write the same setup as a fixture inside your own test file. Edit no other file. Write harness.yaml with `packs: {index: [{url: <index url>, tag: v1}]}` for the cases that need it. Use asyncio.run and no mocks.

Cover:
- `add("team-rules")` resolving the name in the second index when the first lacks it. The rules are written, `rules.packs` records the entry's Git URL, and hscaffold.lock records `index` and `licence`.
- `add("team-rules")` with no `packs` key raising SEPackSourceIndexMissingError, whose message names packs.index. harness.yaml, the lock, the store and the rule files are unchanged.
- A withdrawn entry raising SEPackSourceWithdrawnError with its reason, writing nothing.
- An unsigned index raising SEPackSourceIndexUnsignedError, writing nothing.
- The preview printing `source: ...`, `licence: Apache-2.0` and `homepage: ...` for a pack stating them, and `licence: not stated` for one that states none.
- An update from a pack version with MIT to one with Apache-2.0 printing `licence changed: MIT -> Apache-2.0` before the question. A declined answer leaves every file unchanged.

Interface (the tests and the code meet on it): hscaffold.module.rule.pack.install.install.RulePackInstall (existing; constructor unchanged)
  ~ async add(self, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode
      Calls self.source.preview(PackKind.RULE, source, version, indexes), with indexes = config.packs.index when config.packs is set, else []. A pack name resolves through packs.index. The PackSource errors propagate and nothing is written (no change to harness.yaml, the lock, the store or the rules):
      - SEPackSourceIndexMissingError, naming packs.index and the URL form;
      - SEPackSourceIndexNameError;
      - SEPackSourceIndexUnsignedError;
      - SEPackSourceWithdrawnError, with the reason.
  ~ async update(self, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode: unchanged; calls self.source.preview(PackKind.RULE, current.source, version).
  ~ _show(self, preview: PackPreview, rules: Sequence[RulePackRule], backlogs: Dict[str, int], added: int) -> None
      - After the line "Pack &lt;name> &lt;version>, signature &lt;signature>.", and before the rule lines, prints each line of preview.terms() as LineKind.INFORMATION: the source, the index when set, "licence: &lt;licence>" or "licence: not stated", the homepage when set, and "licence changed: &lt;old> -> &lt;new>" when the licence changed.
      - The existing single confirmation (QUESTION, --yes) then asks before anything is written.
  The recorded RulePack keeps source=pin.source, the Git URL the name resolved to. The lock records licence and index through PackSource.install.

What it uses:
- PackPreview.terms() -> List[str] (hscaffold.model.extension.registry.source.preview.preview).
- PacksConfig.index: List[PackIndexConfig] (hscaffold.model.core.config.harness.pack.config; PackIndexConfig has url and tag).
- HarnessConfig.packs: Optional[PacksConfig].
- The errors of hscaffold.extension.registry.source.exception.

### <a id="k07"></a>K07: Tests of the licence lines in the workflow update preview

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/workflow/preview/test_preview.py`

**Done when:** `uv run ruff check tests/module/lifecycle/workflow/preview/test_preview.py` passes. The existing tests pass, and the new ones fail only because `PackPreview.terms()` and the new lines do not exist yet.

**Brief:**

Add to the existing `TestWorkflowUpdatePreview` the tests of the terms lines printed under each offered change, against the interface below. Leave the existing tests unchanged.

The folder tests/module/lifecycle/workflow/update/update/ is at the five-file limit, so the licence change of `workflow update` is tested here, through the preview of a `PackChange`.

Specifications:
- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 6 and 7.
- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).
- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md).

Build `PackChange` objects whose `PackPreview` has:
- a pin with licence `Apache-2.0` and a homepage;
- a pin with no licence;
- licence_changed True with previous_licence `MIT`.

Check the console output, captured as the existing tests capture it:
- the change line, then `  source: ...`, `  licence: Apache-2.0` and `  homepage: ...`;
- `  licence: not stated` for the pin with no licence;
- `  licence changed: MIT -> Apache-2.0` for the change.

No mocks.

Interface (the tests and the code meet on it): hscaffold.module.lifecycle.workflow.preview.preview.WorkflowUpdatePreview (existing; constructor and display(self, shown: WorkflowUpdatePlan) -> None unchanged)
  ~ _show_changes(self, changes: List[PackChange]) -> None
      After each change line (LineKind.RUNNING, unchanged), prints each line of change.preview.terms() as LineKind.INFORMATION, indented by two spaces:
      - "  source: &lt;source>";
      - "  index: &lt;index>", when set;
      - "  licence: &lt;licence or not stated>";
      - "  homepage: &lt;homepage>", when set;
      - "  licence changed: &lt;old or not stated> -> &lt;new or not stated>", when change.preview.licence_changed.

What it uses:
- PackChange (hscaffold.model.module.lifecycle.workflow.change.change): preview: PackPreview, current: PackPin, differences: List[str].
- PackPreview (hscaffold.model.extension.registry.source.preview.preview), with the new fields homepage: Optional[str] = None, previous_licence: Optional[str] = None, licence_changed: bool = False, and terms() -> List[str], which gives the lines above without the indent.
- PackPin, with the new licence: Optional[str] = None and index: Optional[str] = None.

### <a id="k08"></a>K08: Tests of the doctor warning for a withdrawn pinned pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/doctor/withdrawal/conftest.py`
- `tests/module/lifecycle/doctor/withdrawal/test_withdrawal.py`
- `tests/module/lifecycle/doctor/withdrawal/test_section.py`

**Done when:** `uv run ruff check tests/module/lifecycle/doctor/withdrawal` passes. `uv run pytest tests/module/lifecycle/doctor/withdrawal -n 2` fails only because `PackWithdrawalCheck` and the `withdrawals` argument of Doctor do not exist yet.

**Brief:**

Write the tests of the new doctor check `PackWithdrawalCheck` in test_withdrawal.py (class `TestPackWithdrawalCheck`), and of its warnings in the Doctor report in test_section.py (class `TestWithdrawalSection`), against the interface below.

The folder tests/module/lifecycle/doctor/ is at the five-file limit, so these go in the new sub-folder withdrawal/, beside team/, which tests the Team section the same way.

Specifications:
- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criterion 5: on a project that pinned a withdrawn entry, `hscaffold doctor` warns with the reason and changes nothing.
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project without packs.index gets today's report.

In conftest.py, write the Git signing setup as fixtures, as tests/extension/registry/source/conftest.py does (GIT_CONFIG_GLOBAL with an SSH allowed-signers file). Build the signed indexes with `tests.extension.registry.source.local_source.LocalSource`. Write a hscaffold.lock whose pin records `index: <url>@v1` with `PackLockFile().write`, and a harness.yaml with `packs.index`. For test_section.py, reuse the Doctor fixtures and helpers of tests/module/lifecycle/doctor/conftest.py and helpers.py, imported by full path; edit neither. Use asyncio.run and no mocks.

Cover:
- A pinned pack whose entry is withdrawn: one WARN check with the pin's name as subject, the reason in the detail and section PROJECT_SCOPE.
- No `packs` key, an empty index, or no pin with an index: [] and no Git run. Check that the index folder's repository is never cloned, for instance by pointing the url at a missing path.
- An unsigned index, and an unreachable one: one WARN check with subject `packs.index`, never an exception.
- The lock, the store and harness.yaml unchanged byte for byte after `checks`.
- Doctor.diagnose on an installed project scope with a withdrawn pin: the warning in the "Project scope (.)" section of the printed report, and Diagnostic.warnings counting it.
- Doctor on a project without packs.index printing what it printed before.

Interface (the tests and the code meet on it): 1. hscaffold.module.lifecycle.doctor.withdrawal.withdrawal
   class PackWithdrawalCheck
     SUBJECT: ClassVar[str] = "packs.index"
     __init__(self, root: Path, index: Optional[PackIndexFile] = None, lock: Optional[PackLockFile] = None, logger: Optional[Logger] = None) -> None
       attributes: root, index (PackIndexFile(root) when None), lock (PackLockFile() when None), logger
     async checks(self, config: HarnessConfig) -> List[DoctorCheck]
       - Returns [] and runs no Git when config.packs is None, its index list is empty, or no pin of the lock (PackLockFile.read(root).packs) records an index.
       - For each match of await self.index.withdrawn(pins, config.packs.index), one DoctorCheck(section=CheckSection.PROJECT_SCOPE, status=CheckStatus.WARN, subject=&lt;pin name, match.entry.name>, detail=f"withdrawn from the pack index {match.index}: {match.entry.withdrawn}", fix="Remove the pack, or replace it with another one.").
       - An SEPackSourceError (a lock that cannot be read, or an index unreachable, unsigned or invalid) gives one DoctorCheck(section=CheckSection.PROJECT_SCOPE, status=CheckStatus.WARN, subject=SUBJECT, detail=error.cause, fix=error.action). It never raises.
       - It writes nothing: the lock, the store and harness.yaml are unchanged.

2. hscaffold.module.lifecycle.doctor.doctor.Doctor (existing)
   ~ __init__(self, roots: ScopeRoots, engine_version: str, scope: Optional[AiToolScope] = None, drift_only: bool = False, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, git_host: bool = True, packs: Optional[PackSet] = None, withdrawals: Optional[PackWithdrawalCheck] = None, logger: Optional[Logger] = None) -> None
       withdrawals is a new keyword, just before logger. Its default is PackWithdrawalCheck(roots.of(AiToolScope.PROJECT)), and it is kept in the attribute withdrawals.
   ~ async diagnose(self) -> Diagnostic
       When config is not None, drift_only is False and the project scope is installed, extends the checks with await self.withdrawals.checks(config). The warnings appear in the "Project scope (.)" section and count in Diagnostic.warnings. A project without packs.index gets today's report.

What it uses:
- DoctorCheck (hscaffold.model.module.lifecycle.doctor.check.check): section, status, subject, detail, fix.
- CheckSection and CheckStatus (hscaffold.model.module.lifecycle.doctor.check.enums).
- PackIndexFile.withdrawn(pins: Sequence[PackPin], indexes: Sequence[PackIndexConfig]) -> List[PackIndexMatch] (hscaffold.extension.registry.source.index.index). PackIndexMatch has entry: PackIndexEntry (whose withdrawn is the reason) and index: str ("&lt;url>@&lt;tag>").
- PackLockFile.read(root: Path) -> PackLock (hscaffold.extension.registry.source.lock.lock).
- SEPackSourceError (hscaffold.extension.registry.source.exception).
- HarnessConfig.packs: Optional[PacksConfig], with index: List[PackIndexConfig] (url, tag).

### <a id="k09"></a>K09: The PackLicence and PackLink models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/registry/source/licence/__init__.py`
- `src/hscaffold/model/extension/registry/source/licence/licence.py`
- `src/hscaffold/model/extension/registry/source/licence/exception/__init__.py`
- `src/hscaffold/model/extension/registry/source/licence/exception/pack_licence_exceptions.py`
- `src/hscaffold/model/extension/registry/source/link/__init__.py`
- `src/hscaffold/model/extension/registry/source/link/link.py`
- `src/hscaffold/model/extension/registry/source/link/exception/__init__.py`
- `src/hscaffold/model/extension/registry/source/link/exception/pack_link_exceptions.py`

**Done when:** `uv run pytest tests/model/extension/registry/source/licence tests/model/extension/registry/source/link -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/extension/registry/source/licence src/hscaffold/model/extension/registry/source/link` passes.

**Brief:**

Create the models `PackLink` (an http(s) URL without a credential) and `PackLicence` (an SPDX identifier or expression, or `proprietary <URL>`), with their exceptions, exactly as the interface below says (items 1 and 2 only). Items 3 to 5 are another task's. Write the licence and link logic once: the manifest, the pin, the preview and the index entry call these models, as PackManifest calls `EngineRange`.

Specifications:
- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criterion 6.
- D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): the engine checks the form only and never enforces a licence.
- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md).

Rules: AGENT.md, Models (D37). Models import only hscaffold.model and hscaffold.core.exception, and never log. Use `Field(description=...)` and `validate_<field>` with mode="before" and no `@classmethod`. Use extra="forbid" and frozen=True. Exceptions are grouped in `<model>_exceptions.py`, base first, re-exported in a sorted `__all__`. Messages: `Invalid <field>: {value!r}.` then `Must be ...`. Also follow the Google docstrings with Attributes, and the import groups. Model the files on src/hscaffold/model/extension/registry/source/range/.

Interface (the tests and the code meet on it): All models are pydantic `BaseModel`s with `model_config = ConfigDict(extra="forbid", frozen=True)`.
- Every field has a `Field(description=...)` and a `@field_validator(mode="before")` named `validate_<field>` (no `@classmethod`) that raises its own exception.
- Each exception is built as `Exc(cause: str, action: str)`, as the existing `PackManifest` exceptions are.
- Exceptions subclass `hscaffold.core.exception.SEInvalidModelException` and are imported from their exception package, whose `__init__.py` re-exports them in a sorted `__all__`.

1. hscaffold.model.extension.registry.source.link.link
   class PackLink(BaseModel)
     SCHEMES: ClassVar[Tuple[str, ...]] = ("http", "https")
     url: str  -- stripped. Refused with SEPackLinkInvalidUrl: a non-string, an empty string, any whitespace, a scheme outside SCHEMES, no host, a user name or a password.
   hscaffold.model.extension.registry.source.link.exception (file pack_link_exceptions.py):
     SEInvalidPackLinkException(SEInvalidModelException)
     SEPackLinkInvalidUrl(SEInvalidPackLinkException)

2. hscaffold.model.extension.registry.source.licence.licence
   class PackLicence(BaseModel)
     PROPRIETARY: ClassVar[str] = "proprietary"
     NOT_STATED: ClassVar[str] = "not stated"
     SPDX_PATTERN: ClassVar[str] = r"^[A-Za-z0-9][A-Za-z0-9.+-]*( (AND|OR|WITH) [A-Za-z0-9][A-Za-z0-9.+-]*)*$"
     text: str  -- stripped. Accepted:
       - an SPDX identifier or expression matching SPDX_PATTERN whose lower-case form is not "proprietary" (Apache-2.0, MIT, "MIT OR Apache-2.0");
       - "proprietary &lt;url>" (one space), whose url PackLink accepts.
       Refused with SEPackLicenceInvalidText: a non-string, empty text, "proprietary" without a URL, a proprietary URL PackLink refuses (raised from the PackLink error), "not stated", anything else.
     @property terms -> Optional[str]: the URL of a proprietary licence, else None.
   hscaffold.model.extension.registry.source.licence.exception (file pack_licence_exceptions.py):
     SEInvalidPackLicenceException(SEInvalidModelException)
     SEPackLicenceInvalidText(SEInvalidPackLicenceException)

3. hscaffold.model.extension.registry.source.index.entry.entry
   class PackIndexEntry(BaseModel)
     NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
     CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]] = ("http", "https")
     name: str  -- kebab-case, stripped, else SEPackIndexEntryInvalidName
     kind: PackKind (hscaffold.model.extension.registry.source.enums)  -- a PackKind or its value, else SEPackIndexEntryInvalidKind
     source: str  -- a Git URL or path: stripped, non-empty, no whitespace, no password and no user name on an http(s) URL (the rule of PackPin.source), else SEPackIndexEntryInvalidSource
     owner: str  -- a non-empty stripped string, else SEPackIndexEntryInvalidOwner
     licence: Optional[str] = None  -- None, else PackLicence(text=value).text, else SEPackIndexEntryInvalidLicence (raised from the PackLicence error)
     homepage: Optional[str] = None  -- None, else PackLink(url=value).url, else SEPackIndexEntryInvalidHomepage
     withdrawn: Optional[str] = None  -- the reason the entry was withdrawn: None, else a non-empty stripped string, else SEPackIndexEntryInvalidWithdrawn
     @property is_withdrawn -> bool: withdrawn is not None
   hscaffold.model.extension.registry.source.index.entry.exception (file pack_index_entry_exceptions.py):
     SEInvalidPackIndexEntryException(SEInvalidModelException), then, sorted, its subclasses: SEPackIndexEntryInvalidHomepage, SEPackIndexEntryInvalidKind, SEPackIndexEntryInvalidLicence, SEPackIndexEntryInvalidName, SEPackIndexEntryInvalidOwner, SEPackIndexEntryInvalidSource, SEPackIndexEntryInvalidWithdrawn

4. hscaffold.model.extension.registry.source.index.index
   class PackIndex(BaseModel)
     FILE_NAME: ClassVar[str] = "hscaffold-index.yaml"
     packs: List[PackIndexEntry] = Field(default_factory=list)
       - None becomes [];
       - not a list or tuple: SEPackIndexInvalidPacks;
       - mappings are validated as PackIndexEntry, whose exceptions propagate;
       - two entries with one name: SEPackIndexDuplicateName;
       - entries are kept in the order of the file.
     find(self, name: str) -> Optional[PackIndexEntry]
   hscaffold.model.extension.registry.source.index.exception (file pack_index_exceptions.py):
     SEInvalidPackIndexException(SEInvalidModelException), SEPackIndexDuplicateName, SEPackIndexInvalidPacks

5. hscaffold.model.extension.registry.source.index.match.match
   class PackIndexMatch(BaseModel)
     entry: PackIndexEntry  -- a PackIndexEntry or a mapping that validates as one, else SEPackIndexMatchInvalidEntry
     index: str  -- the index and its tag, "&lt;url>@&lt;tag>": stripped, non-empty, no whitespace and holding "@", else SEPackIndexMatchInvalidIndex
   hscaffold.model.extension.registry.source.index.match.exception (file pack_index_match_exceptions.py):
     SEInvalidPackIndexMatchException(SEInvalidModelException), SEPackIndexMatchInvalidEntry, SEPackIndexMatchInvalidIndex

### <a id="k12"></a>K12: The packs.index section of harness.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K13](#k13), [K17](#k17), [K15](#k15), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/harness/pack/__init__.py`
- `src/hscaffold/model/core/config/harness/pack/config.py`
- `src/hscaffold/model/core/config/harness/pack/exception/__init__.py`
- `src/hscaffold/model/core/config/harness/pack/exception/packs_config_exceptions.py`
- `src/hscaffold/model/core/config/harness/pack/index/__init__.py`
- `src/hscaffold/model/core/config/harness/pack/index/index.py`
- `src/hscaffold/model/core/config/harness/pack/index/exception/__init__.py`
- `src/hscaffold/model/core/config/harness/pack/index/exception/pack_index_config_exceptions.py`
- `src/hscaffold/model/core/config/harness/config/config.py`

**Done when:** `uv run pytest tests/model/core/config -n 2` passes. `uv run pytest tests/core/config -n 2` passes unchanged. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/core/config/harness` passes.

**Brief:**

Add the `packs` section of harness.yaml with its key `index`, a list of `{url, tag}` mappings read in order, and the optional field `packs` of `HarnessConfig`, exactly as the interface below says. TICKET.md's assumption puts them under model/core/config/harness/. Write them like `BoardConfig` (src/hscaffold/model/core/config/board/): `HarnessSection` subclasses with kebab-case keys and their grouped exceptions. A harness.yaml without `packs` must validate and dump exactly as today (D47, criterion 12).

Specifications:
- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1 and 2.
- I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): `packs` and `packs.index`.
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Rules: AGENT.md, Models (D37), Data names (D38: kebab-case keys), the exception and docstring rules. Add `packs` to the Attributes docstring of HarnessConfig.

Interface (the tests and the code meet on it): 1. hscaffold.model.core.config.harness.pack.index.index
   class PackIndexConfig(HarnessSection)  (hscaffold.model.core.config.harness_section.HarnessSection: keys are kebab-case; unknown keys raise SEHarnessConfigUnknownKey, missing required keys SEHarnessConfigMissingKey, credential keys SEHarnessConfigCredential)
     SECTION: ClassVar[str] = "packs.index"
     url: str  -- required: the Git URL or path of the index repository. Stripped, non-empty, no whitespace, no password and no user name on an http(s) URL; else SEPackIndexConfigInvalidUrl.
     tag: str  -- required: the pinned tag. Stripped, non-empty, no whitespace; else SEPackIndexConfigInvalidTag.
     @property reference -> str: f"{url}@{tag}"
   hscaffold.model.core.config.harness.pack.index.exception (file pack_index_config_exceptions.py): SEInvalidPackIndexConfigException(SEInvalidModelException of hscaffold.core.exception.base_exceptions), SEPackIndexConfigInvalidTag, SEPackIndexConfigInvalidUrl

2. hscaffold.model.core.config.harness.pack.config
   class PacksConfig(HarnessSection)
     SECTION: ClassVar[str] = "packs"
     index: List[PackIndexConfig] = Field(default_factory=list)
       - None becomes [];
       - not a list: SEPacksConfigInvalidIndex;
       - items are mappings validated as PackIndexConfig;
       - one url listed twice: SEPacksConfigInvalidIndex;
       - the order is kept, since it is the resolution order.
   hscaffold.model.core.config.harness.pack.exception (file packs_config_exceptions.py): SEInvalidPacksConfigException(SEInvalidModelException), SEPacksConfigInvalidIndex

3. hscaffold.model.core.config.harness.config.config.HarnessConfig (existing)
   + packs: Optional[PacksConfig] = None (key `packs`), with validate_packs(cls, value: JsonValue) -> Union[JsonValue, PacksConfig]: None stays None, else the value, left to PacksConfig.
   A harness.yaml without `packs` validates and dumps exactly as before.

Each validator is `@field_validator(mode="before")`, named `validate_<field>` with no `@classmethod`, and raises `Exc(cause, action)`. Each exception package re-exports its exceptions in a sorted `__all__`.

### <a id="k10"></a>K10: The pack index models: PackIndexEntry, PackIndex and PackIndexMatch

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K01](#k01), [K09](#k09) | [K13](#k13), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/registry/source/index/__init__.py`
- `src/hscaffold/model/extension/registry/source/index/index.py`
- `src/hscaffold/model/extension/registry/source/index/exception/__init__.py`
- `src/hscaffold/model/extension/registry/source/index/exception/pack_index_exceptions.py`
- `src/hscaffold/model/extension/registry/source/index/entry/__init__.py`
- `src/hscaffold/model/extension/registry/source/index/entry/entry.py`
- `src/hscaffold/model/extension/registry/source/index/entry/exception/__init__.py`
- `src/hscaffold/model/extension/registry/source/index/entry/exception/pack_index_entry_exceptions.py`
- `src/hscaffold/model/extension/registry/source/index/match/__init__.py`
- `src/hscaffold/model/extension/registry/source/index/match/match.py`
- `src/hscaffold/model/extension/registry/source/index/match/exception/__init__.py`
- `src/hscaffold/model/extension/registry/source/index/match/exception/pack_index_match_exceptions.py`

**Done when:** `uv run pytest tests/model/extension/registry/source/index -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/extension/registry/source/index` passes.

**Brief:**

Create the models of a pack index: `PackIndexEntry`, `PackIndex` (the content of `hscaffold-index.yaml`) and `PackIndexMatch` (an entry with the `<url>@<tag>` of the index it was found in), with their exceptions, exactly as items 3 to 5 of the interface below say. `PackLicence` and `PackLink` (items 1 and 2) already exist: call them for `licence` and `homepage`, raising the entry's own exception from theirs. Write the source rule as PackPin.source writes it (src/hscaffold/model/extension/registry/source/pin/pin.py).

Specifications:
- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 3, 4 and 5: each entry holds a kebab-case name unique in the index, kind, source, owner, and optionally licence, homepage and withdrawn with a reason. The engine never writes an index.
- D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).

Rules: AGENT.md, Models (D37). Never log, extra="forbid", frozen=True, a validator per field raising its own exception, grouped exceptions re-exported in a sorted `__all__`, Google docstrings, no `@classmethod`, import groups.

Interface (the tests and the code meet on it): All models are pydantic `BaseModel`s with `model_config = ConfigDict(extra="forbid", frozen=True)`.
- Every field has a `Field(description=...)` and a `@field_validator(mode="before")` named `validate_<field>` (no `@classmethod`) that raises its own exception.
- Each exception is built as `Exc(cause: str, action: str)`, as the existing `PackManifest` exceptions are.
- Exceptions subclass `hscaffold.core.exception.SEInvalidModelException` and are imported from their exception package, whose `__init__.py` re-exports them in a sorted `__all__`.

1. hscaffold.model.extension.registry.source.link.link
   class PackLink(BaseModel)
     SCHEMES: ClassVar[Tuple[str, ...]] = ("http", "https")
     url: str  -- stripped. Refused with SEPackLinkInvalidUrl: a non-string, an empty string, any whitespace, a scheme outside SCHEMES, no host, a user name or a password.
   hscaffold.model.extension.registry.source.link.exception (file pack_link_exceptions.py):
     SEInvalidPackLinkException(SEInvalidModelException)
     SEPackLinkInvalidUrl(SEInvalidPackLinkException)

2. hscaffold.model.extension.registry.source.licence.licence
   class PackLicence(BaseModel)
     PROPRIETARY: ClassVar[str] = "proprietary"
     NOT_STATED: ClassVar[str] = "not stated"
     SPDX_PATTERN: ClassVar[str] = r"^[A-Za-z0-9][A-Za-z0-9.+-]*( (AND|OR|WITH) [A-Za-z0-9][A-Za-z0-9.+-]*)*$"
     text: str  -- stripped. Accepted:
       - an SPDX identifier or expression matching SPDX_PATTERN whose lower-case form is not "proprietary" (Apache-2.0, MIT, "MIT OR Apache-2.0");
       - "proprietary &lt;url>" (one space), whose url PackLink accepts.
       Refused with SEPackLicenceInvalidText: a non-string, empty text, "proprietary" without a URL, a proprietary URL PackLink refuses (raised from the PackLink error), "not stated", anything else.
     @property terms -> Optional[str]: the URL of a proprietary licence, else None.
   hscaffold.model.extension.registry.source.licence.exception (file pack_licence_exceptions.py):
     SEInvalidPackLicenceException(SEInvalidModelException)
     SEPackLicenceInvalidText(SEInvalidPackLicenceException)

3. hscaffold.model.extension.registry.source.index.entry.entry
   class PackIndexEntry(BaseModel)
     NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
     CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]] = ("http", "https")
     name: str  -- kebab-case, stripped, else SEPackIndexEntryInvalidName
     kind: PackKind (hscaffold.model.extension.registry.source.enums)  -- a PackKind or its value, else SEPackIndexEntryInvalidKind
     source: str  -- a Git URL or path: stripped, non-empty, no whitespace, no password and no user name on an http(s) URL (the rule of PackPin.source), else SEPackIndexEntryInvalidSource
     owner: str  -- a non-empty stripped string, else SEPackIndexEntryInvalidOwner
     licence: Optional[str] = None  -- None, else PackLicence(text=value).text, else SEPackIndexEntryInvalidLicence (raised from the PackLicence error)
     homepage: Optional[str] = None  -- None, else PackLink(url=value).url, else SEPackIndexEntryInvalidHomepage
     withdrawn: Optional[str] = None  -- the reason the entry was withdrawn: None, else a non-empty stripped string, else SEPackIndexEntryInvalidWithdrawn
     @property is_withdrawn -> bool: withdrawn is not None
   hscaffold.model.extension.registry.source.index.entry.exception (file pack_index_entry_exceptions.py):
     SEInvalidPackIndexEntryException(SEInvalidModelException), then, sorted, its subclasses: SEPackIndexEntryInvalidHomepage, SEPackIndexEntryInvalidKind, SEPackIndexEntryInvalidLicence, SEPackIndexEntryInvalidName, SEPackIndexEntryInvalidOwner, SEPackIndexEntryInvalidSource, SEPackIndexEntryInvalidWithdrawn

4. hscaffold.model.extension.registry.source.index.index
   class PackIndex(BaseModel)
     FILE_NAME: ClassVar[str] = "hscaffold-index.yaml"
     packs: List[PackIndexEntry] = Field(default_factory=list)
       - None becomes [];
       - not a list or tuple: SEPackIndexInvalidPacks;
       - mappings are validated as PackIndexEntry, whose exceptions propagate;
       - two entries with one name: SEPackIndexDuplicateName;
       - entries are kept in the order of the file.
     find(self, name: str) -> Optional[PackIndexEntry]
   hscaffold.model.extension.registry.source.index.exception (file pack_index_exceptions.py):
     SEInvalidPackIndexException(SEInvalidModelException), SEPackIndexDuplicateName, SEPackIndexInvalidPacks

5. hscaffold.model.extension.registry.source.index.match.match
   class PackIndexMatch(BaseModel)
     entry: PackIndexEntry  -- a PackIndexEntry or a mapping that validates as one, else SEPackIndexMatchInvalidEntry
     index: str  -- the index and its tag, "&lt;url>@&lt;tag>": stripped, non-empty, no whitespace and holding "@", else SEPackIndexMatchInvalidIndex
   hscaffold.model.extension.registry.source.index.match.exception (file pack_index_match_exceptions.py):
     SEInvalidPackIndexMatchException(SEInvalidModelException), SEPackIndexMatchInvalidEntry, SEPackIndexMatchInvalidIndex

### <a id="k11"></a>K11: Licence, homepage and index fields of PackManifest, PackPin and PackPreview

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K09](#k09) | [K13](#k13), [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/registry/source/manifest/manifest.py`
- `src/hscaffold/model/extension/registry/source/manifest/exception/__init__.py`
- `src/hscaffold/model/extension/registry/source/manifest/exception/pack_manifest_exceptions.py`
- `src/hscaffold/model/extension/registry/source/pin/pin.py`
- `src/hscaffold/model/extension/registry/source/pin/exception/__init__.py`
- `src/hscaffold/model/extension/registry/source/pin/exception/pack_pin_exceptions.py`
- `src/hscaffold/model/extension/registry/source/preview/preview.py`
- `src/hscaffold/model/extension/registry/source/preview/exception/__init__.py`
- `src/hscaffold/model/extension/registry/source/preview/exception/pack_preview_exceptions.py`

**Done when:** `uv run pytest tests/model/extension/registry/source -n 2` passes. `uv run pytest tests/extension/registry -n 2` still passes for the tests that existed before. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/extension/registry/source` passes.

**Brief:**

Add these optional fields, their validators and their exceptions, exactly as the interface below says:
- `licence` and `homepage` to `PackManifest`;
- `licence` and `index` to `PackPin`;
- `homepage`, `previous_licence`, `licence_changed` and `terms()` to `PackPreview`.

The licence and homepage rules call the existing `PackLicence` and `PackLink` models, as PackManifest calls `EngineRange`, raising the model's own exception from theirs. Change no existing field, default or exception. A lock, manifest or preview written before this ticket must read and dump unchanged (D47). The lock writer already drops None fields.

Specifications:
- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1, 6 and 7.
- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md): `licence` (or `not stated`) and `index` (`https://example.org/packs-index@2026.12`).
- D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Rules: AGENT.md, Models (D37). A validator per field raising its own exception, exceptions sorted after the base and re-exported in a sorted `__all__`, the Attributes docstrings listing the new fields and constants, no logging.

Interface (the tests and the code meet on it): The existing models of hscaffold.model.extension.registry.source gain optional fields. Every existing field, default and exception is unchanged, so an existing pin, manifest or preview validates and dumps as before (D47).

They use two new models:
- PackLicence (hscaffold.model.extension.registry.source.licence.licence): text: str, ClassVar NOT_STATED = "not stated"; raises SEPackLicenceInvalidText; accepts an SPDX identifier or expression, or "proprietary &lt;http(s) url>".
- PackLink (hscaffold.model.extension.registry.source.link.link): url: str, an http(s) URL without a credential; raises SEPackLinkInvalidUrl.

Each new validator is `@field_validator(mode="before")`, named `validate_<field>` with no `@classmethod`, and raises `Exc(cause, action)`. The new exceptions are added to the model's grouped exceptions file, after its base class and sorted, and re-exported in the sorted `__all__` of its exception package.

1. hscaffold.model.extension.registry.source.manifest.manifest.PackManifest
   + licence: Optional[str] = None  -- None stays None, else PackLicence(text=value).text, else SEPackManifestInvalidLicence (raised from the PackLicence error)
   + homepage: Optional[str] = None  -- None stays None, else PackLink(url=value).url, else SEPackManifestInvalidHomepage
   hscaffold.model.extension.registry.source.manifest.exception adds SEPackManifestInvalidHomepage(SEInvalidPackManifestException) and SEPackManifestInvalidLicence(SEInvalidPackManifestException).

2. hscaffold.model.extension.registry.source.pin.pin.PackPin
   + licence: Optional[str] = None  -- None, PackLicence.NOT_STATED or PackLicence(text=value).text, else SEPackPinInvalidLicence
   + index: Optional[str] = None  -- the pack index and its tag the name was resolved through, "&lt;url>@&lt;tag>". None, else stripped, non-empty, no whitespace, holding "@", with no password and no user name on an http(s) URL; else SEPackPinInvalidIndex.
   hscaffold.model.extension.registry.source.pin.exception adds SEPackPinInvalidIndex(SEInvalidPackPinException) and SEPackPinInvalidLicence(SEInvalidPackPinException).
   The lock is rendered with exclude_none, so both keys are left out when they are None.

3. hscaffold.model.extension.registry.source.preview.preview.PackPreview
   + NOT_STATED: ClassVar[str] = "not stated"
   + homepage: Optional[str] = None  -- None, else PackLink(url=value).url, else SEPackPreviewInvalidHomepage
   + previous_licence: Optional[str] = None  -- the licence of the pin in force, set when the licence changed: None, PackLicence.NOT_STATED or a PackLicence text, else SEPackPreviewInvalidPreviousLicence
   + licence_changed: bool = False  -- None becomes False; anything but a bool: SEPackPreviewInvalidLicenceChanged
   + terms(self) -> List[str]: the lines, in this order:
     - "source: &lt;pin.source>";
     - "index: &lt;pin.index>", only when pin.index is set;
     - "licence: &lt;pin.licence or 'not stated'>";
     - "homepage: &lt;homepage>", only when homepage is set;
     - "licence changed: &lt;previous_licence or 'not stated'> -> &lt;pin.licence or 'not stated'>", only when licence_changed.
   hscaffold.model.extension.registry.source.preview.exception adds SEPackPreviewInvalidHomepage, SEPackPreviewInvalidLicenceChanged and SEPackPreviewInvalidPreviousLicence, each a subclass of SEInvalidPackPreviewException.

### <a id="k13"></a>K13: PackIndexFile: read a signed pack index and resolve a name

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K10](#k10), [K11](#k11), [K12](#k12) | [K14](#k14), [K17](#k17), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/registry/source/index/__init__.py`
- `src/hscaffold/extension/registry/source/index/index.py`
- `src/hscaffold/extension/registry/source/exception/__init__.py`
- `src/hscaffold/extension/registry/source/exception/pack_source_errors.py`

**Done when:** `uv run pytest tests/extension/registry/source/index tests/extension/registry/source/exception -n 2` passes. `uv run pytest tests/extension/registry -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/extension/registry/source` passes.

**Brief:**

Create `PackIndexFile`, which reads a pack index from its Git repository at the tag pinned in `packs.index`, refuses an index whose tag is unsigned or does not verify, resolves a pack name through the indexes in order, and lists the pinned packs whose entry is now withdrawn. Also add the five new pack source errors. Follow the interface below exactly.

Reuse what exists:
- `PackRepository.clone` and `signature_of` for Git, with the person's own Git configuration and credentials (criterion 10);
- `FileTree.discard` or `remove` to delete the temporary checkout;
- the temporary-folder pattern of `PackSource._make_folder` (&lt;root>/.hscaffold/index-*);
- the YAML reading pattern of `PackManifestFile.load`.

Nothing is ever pushed or written to the index repository (criterion 5). The temporary folder is removed on every path (TKT-27).

Specifications:
- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1 to 5 and 8.
- REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md).
- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md).
- The security budget (docs/specs/05-non-functional/security.md): never log a URL, a source, Git's output or a typed value. Log `type(error).__name__`.

Rules (AGENT.md):
- Logging: the logger last and stored by the class, lazy arguments, ERROR just before each raise, every function of several statements logs.
- Async methods after the sync ones within each banner.
- Messages: one sentence per line, the first ending with `# noqa: E501`.
- Errors added to pack_source_errors.py after SEPackSourceError, sorted, and re-exported in the sorted `__all__` of exception/__init__.py.
- Layers: extension imports only extension, core and model.

Interface (the tests and the code meet on it): 1. hscaffold.extension.registry.source.exception (file pack_source_errors.py) gains five subclasses of SEPackSourceError, each built as Error(cause: str, action: str) and re-exported in the sorted __all__:
   - SEPackSourceIndexError: an index file is missing, unreadable, not a mapping or invalid, or holds the name under another kind.
   - SEPackSourceIndexMissingError: a pack is named without a URL and packs.index lists no index. Its cause names `packs.index`. Its action gives the URL form: give the Git URL of the pack instead, or add packs.index.
   - SEPackSourceIndexNameError: no index of packs.index holds the name.
   - SEPackSourceIndexUnsignedError: the tag of an index is unsigned or does not verify against the person's Git trust.
   - SEPackSourceWithdrawnError: the entry of the name is withdrawn. Its cause quotes the reason.

2. hscaffold.extension.registry.source.index.index
   class PackIndexFile
     TEMP_FOLDER: ClassVar[str] = ".hscaffold"
     TEMP_PREFIX: ClassVar[str] = "index-"
     __init__(self, root: Path, repository: Optional[PackRepository] = None, logger: Optional[Logger] = None) -> None
       attributes:
       - root (Path);
       - repository (PackRepository of hscaffold.extension.registry.source.repository.repository, a new one when None);
       - tree (FileTree of hscaffold.core.file.tree.tree);
       - logger.
     load(self, folder: Path) -> PackIndex   (sync)
       Reads folder / PackIndex.FILE_NAME as UTF-8 YAML with the top key `packs`. A file that is missing, unreadable, not YAML, not a mapping or invalid (any SEInvalidModelException or pydantic ValidationError) raises SEPackSourceIndexError.
     async read(self, index: PackIndexConfig) -> PackIndex
       - Clones index.url at index.tag (PackRepository.clone) into a new folder &lt;root>/.hscaffold/index-*.
       - Reads PackRepository.signature_of(index.url, folder, index.tag). PackPin.UNSIGNED, or an SEPackSourceSignatureError, raises SEPackSourceIndexUnsignedError, raised from the cause. SEPackSourceUnreachableError passes through.
       - Then calls load(folder).
       - The folder is removed on every path.
       - Only clone, cat-file and verify-tag run, so nothing is written to the index repository.
     async resolve(self, kind: PackKind, name: str, indexes: Sequence[PackIndexConfig]) -> PackIndexMatch
       - An empty indexes list raises SEPackSourceIndexMissingError, and nothing is read.
       - Reads the indexes in order and stops at the first whose PackIndex.find(name) holds the name. No later index is read.
       - When that entry's kind differs from kind: SEPackSourceIndexError. When it is withdrawn: SEPackSourceWithdrawnError, quoting the reason. Otherwise it returns PackIndexMatch(entry=entry, index=index.reference).
       - When no index holds the name: SEPackSourceIndexNameError.
       - An index that does not verify raises SEPackSourceIndexUnsignedError, and no name is resolved from it.
     async withdrawn(self, pins: Sequence[PackPin], indexes: Sequence[PackIndexConfig]) -> List[PackIndexMatch]
       - Looks only at the pins whose `index` is set.
       - Reads, once each, every configured index whose url equals the part of pin.index before its last "@".
       - Returns, in the order of the pins, a PackIndexMatch(entry=entry, index=&lt;the configured index's reference>) for each pin whose name and kind an index entry holds as withdrawn.
       - With no pin holding an index, or no indexes, it returns [] and runs no Git.
       - The errors of read() pass through.
     It never logs a URL, a source or Git's output.

The models it uses:
- PackIndex (hscaffold.model.extension.registry.source.index.index): FILE_NAME = "hscaffold-index.yaml", packs: List[PackIndexEntry], find(name) -> Optional[PackIndexEntry].
- PackIndexEntry (hscaffold.model.extension.registry.source.index.entry.entry): name, kind: PackKind, source, owner, licence, homepage, withdrawn: Optional[str] (the reason), is_withdrawn.
- PackIndexMatch (hscaffold.model.extension.registry.source.index.match.match): entry: PackIndexEntry, index: str.
- PackIndexConfig (hscaffold.model.core.config.harness.pack.index.index): url, tag, reference = "&lt;url>@&lt;tag>".
- PackPin (hscaffold.model.extension.registry.source.pin.pin), with the new index: Optional[str] and licence: Optional[str].
- PackKind (hscaffold.model.extension.registry.source.enums).

### <a id="k16"></a>K16: The licence lines in the workflow update preview

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K11](#k11) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/workflow/preview/preview.py`

**Done when:** `uv run pytest tests/module/lifecycle/workflow -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/lifecycle/workflow/preview/preview.py` passes.

**Brief:**

Make `WorkflowUpdatePreview._show_changes` print, under each offered change, the lines of `change.preview.terms()`: the source, the index when set, the licence or `licence: not stated`, the homepage when set, and the licence change when there is one, as the interface below says. The update then asks its existing question (WriteApproval) before anything is written, so the licence change is shown and asked about as any other change. The logs keep counts only, never a source.

Specifications:
- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 6 and 7.
- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).
- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md).

Rules: AGENT.md module layer, logging and docstrings. Add any new template constant to Attributes.

Interface (the tests and the code meet on it): hscaffold.module.lifecycle.workflow.preview.preview.WorkflowUpdatePreview (existing; constructor and display(self, shown: WorkflowUpdatePlan) -> None unchanged)
  ~ _show_changes(self, changes: List[PackChange]) -> None
      After each change line (LineKind.RUNNING, unchanged), prints each line of change.preview.terms() as LineKind.INFORMATION, indented by two spaces:
      - "  source: &lt;source>";
      - "  index: &lt;index>", when set;
      - "  licence: &lt;licence or not stated>";
      - "  homepage: &lt;homepage>", when set;
      - "  licence changed: &lt;old or not stated> -> &lt;new or not stated>", when change.preview.licence_changed.

What it uses:
- PackChange (hscaffold.model.module.lifecycle.workflow.change.change): preview: PackPreview, current: PackPin, differences: List[str].
- PackPreview (hscaffold.model.extension.registry.source.preview.preview), with the new fields homepage: Optional[str] = None, previous_licence: Optional[str] = None, licence_changed: bool = False, and terms() -> List[str], which gives the lines above without the indent.
- PackPin, with the new licence: Optional[str] = None and index: Optional[str] = None.

### <a id="k14"></a>K14: PackSource and Registry.fetch: resolve pack names and record licences

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K13](#k13) | [K15](#k15), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/registry/source/source.py`
- `src/hscaffold/extension/registry/registry.py`

**Done when:** `uv run pytest tests/extension/registry -n 2` passes. `uv run pytest tests/module/rule/pack tests/module/lifecycle/workflow -n 2` passes for the tests that existed before. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/extension/registry` passes.

**Brief:**

Extend `PackSource.preview` so that a pack named without a URL is resolved through the given `packs.index` indexes with `PackIndexFile`. Record the manifest's licence and the index in the pin, fill the preview's homepage and licence change, and pass the indexes through `Registry.fetch`, exactly as the interface below says.

Keep every existing behaviour: with `indexes` None and a Git source, the preview is today's, but for the new optional fields (D47, criterion 12). A refused name writes nothing, not even the temporary checkout (BR-F3-08). The person's own Git credentials are used as today, and no entitlement is ever stored, checked or reported (criterion 10). Never log the source, the resolved URL or the index URL. Add `index` and `NAME_PATTERN` to the Attributes docstring.

Specifications:
- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1, 2, 6, 7 and 8.
- REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md).
- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md).
- UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md).
- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md).
- D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Rules: AGENT.md logging, messages, docstrings (Args, Returns and Raises updated), and async methods after the sync ones.

Interface (the tests and the code meet on it): hscaffold.extension.registry.source.source.PackSource (existing; constructor unchanged: __init__(self, root: Path, engine_version: Optional[str] = None, logger: Optional[Logger] = None))
  + NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
  + attribute index: PackIndexFile = PackIndexFile(root, self.repository)  (hscaffold.extension.registry.source.index.index)
  + is_name(self, source: str) -> bool: True when source.strip() matches NAME_PATTERN and root / source.strip() does not exist. A URL, a path holding "/", "\\", ":" or ".", or an existing folder is a source.
  ~ async preview(self, kind: PackKind, source: str, version: Optional[str] = None, indexes: Optional[Sequence[PackIndexConfig]] = None) -> PackPreview
     - A name (is_name):
       - match = await self.index.resolve(kind, name, indexes or []). That call raises SEPackSourceIndexMissingError, SEPackSourceIndexNameError, SEPackSourceIndexUnsignedError, SEPackSourceIndexError or SEPackSourceWithdrawnError, and writes nothing, not even a checkout.
       - Then the pack is fetched from match.entry.source exactly as a Git source would be.
       - A manifest name that differs from the name raises SEPackSourceManifestError.
       - pin.index = match.index.
     - A source: as today. pin.index is the index of the pin in force when that pin's source equals this source, else None.
     - pin.licence = manifest.licence, which is None when the manifest states none, so the lock leaves the key out. preview.homepage = manifest.homepage.
     - With current = the lock's pin of this kind and manifest name: preview.licence_changed = current is not None and current.licence != manifest.licence, and preview.previous_licence = current.licence when it changed, else None.
     - Every existing error and behaviour is unchanged. With indexes None and a source, the preview is today's, but for the new optional fields.
  install, discard, remove and pinned are unchanged. The lock written by install records pin.licence and pin.index.

hscaffold.extension.registry.registry.Registry
  ~ async fetch(self, kind: PackKind, source: str, version: Optional[str] = None, indexes: Optional[Sequence[PackIndexConfig]] = None) -> PackPreview: passes indexes on to PackSource.preview.

What it uses:
- PackIndexFile.resolve(kind: PackKind, name: str, indexes: Sequence[PackIndexConfig]) -> PackIndexMatch.
- PackIndexConfig (hscaffold.model.core.config.harness.pack.index.index): url: str, tag: str, reference -> "&lt;url>@&lt;tag>".
- PackIndexMatch (hscaffold.model.extension.registry.source.index.match.match): entry: PackIndexEntry, index: str. PackIndexEntry has name, kind, source, owner, licence, homepage and withdrawn.
- PackPin: + licence: Optional[str], + index: Optional[str].
- PackManifest: + licence: Optional[str], + homepage: Optional[str].
- PackPreview: + homepage: Optional[str], + previous_licence: Optional[str], + licence_changed: bool, terms() -> List[str] ("source: ...", "index: ..." when set, "licence: &lt;licence or not stated>", "homepage: ..." when set, "licence changed: &lt;old or not stated> -> &lt;new or not stated>" when changed).
- The errors of hscaffold.extension.registry.source.exception: SEPackSourceIndexError, SEPackSourceIndexMissingError, SEPackSourceIndexNameError, SEPackSourceIndexUnsignedError, SEPackSourceWithdrawnError.

### <a id="k17"></a>K17: hscaffold doctor warns about a withdrawn pinned pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K08](#k08), [K12](#k12), [K13](#k13) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/doctor/withdrawal/__init__.py`
- `src/hscaffold/module/lifecycle/doctor/withdrawal/withdrawal.py`
- `src/hscaffold/module/lifecycle/doctor/doctor.py`

**Done when:** `uv run pytest tests/module/lifecycle/doctor -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/lifecycle/doctor` passes.

**Brief:**

Create `PackWithdrawalCheck`, which turns the pinned packs whose pack-index entry is now withdrawn into doctor warnings, and wire it into `Doctor.diagnose`, as the interface below says. Model it on `TeamCheck` (src/hscaffold/module/lifecycle/doctor/team/team.py).

The check never raises. Any `SEPackSourceError` (a bad lock, an unreachable or unsigned index) becomes one warning. It writes nothing. A project without `packs.index`, or whose pins record no index, runs no Git and gets today's report (D47). Never log a URL or a reason text that could quote a source: log counts and type names.

Specifications:
- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criterion 5: doctor warns with the reason and changes nothing.
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- The security budget (docs/specs/05-non-functional/security.md).

Rules (AGENT.md):
- The logger last and stored by the class.
- src never passes a logger.
- The new `withdrawals` keyword added to Doctor's Args and Attributes docstrings.
- Async methods after the sync ones.
- The module layer imports engine, extension, core and model only.

Interface (the tests and the code meet on it): 1. hscaffold.module.lifecycle.doctor.withdrawal.withdrawal
   class PackWithdrawalCheck
     SUBJECT: ClassVar[str] = "packs.index"
     __init__(self, root: Path, index: Optional[PackIndexFile] = None, lock: Optional[PackLockFile] = None, logger: Optional[Logger] = None) -> None
       attributes: root, index (PackIndexFile(root) when None), lock (PackLockFile() when None), logger
     async checks(self, config: HarnessConfig) -> List[DoctorCheck]
       - Returns [] and runs no Git when config.packs is None, its index list is empty, or no pin of the lock (PackLockFile.read(root).packs) records an index.
       - For each match of await self.index.withdrawn(pins, config.packs.index), one DoctorCheck(section=CheckSection.PROJECT_SCOPE, status=CheckStatus.WARN, subject=&lt;pin name, match.entry.name>, detail=f"withdrawn from the pack index {match.index}: {match.entry.withdrawn}", fix="Remove the pack, or replace it with another one.").
       - An SEPackSourceError (a lock that cannot be read, or an index unreachable, unsigned or invalid) gives one DoctorCheck(section=CheckSection.PROJECT_SCOPE, status=CheckStatus.WARN, subject=SUBJECT, detail=error.cause, fix=error.action). It never raises.
       - It writes nothing: the lock, the store and harness.yaml are unchanged.

2. hscaffold.module.lifecycle.doctor.doctor.Doctor (existing)
   ~ __init__(self, roots: ScopeRoots, engine_version: str, scope: Optional[AiToolScope] = None, drift_only: bool = False, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, git_host: bool = True, packs: Optional[PackSet] = None, withdrawals: Optional[PackWithdrawalCheck] = None, logger: Optional[Logger] = None) -> None
       withdrawals is a new keyword, just before logger. Its default is PackWithdrawalCheck(roots.of(AiToolScope.PROJECT)), and it is kept in the attribute withdrawals.
   ~ async diagnose(self) -> Diagnostic
       When config is not None, drift_only is False and the project scope is installed, extends the checks with await self.withdrawals.checks(config). The warnings appear in the "Project scope (.)" section and count in Diagnostic.warnings. A project without packs.index gets today's report.

What it uses:
- DoctorCheck (hscaffold.model.module.lifecycle.doctor.check.check): section, status, subject, detail, fix.
- CheckSection and CheckStatus (hscaffold.model.module.lifecycle.doctor.check.enums).
- PackIndexFile.withdrawn(pins: Sequence[PackPin], indexes: Sequence[PackIndexConfig]) -> List[PackIndexMatch] (hscaffold.extension.registry.source.index.index). PackIndexMatch has entry: PackIndexEntry (whose withdrawn is the reason) and index: str ("&lt;url>@&lt;tag>").
- PackLockFile.read(root: Path) -> PackLock (hscaffold.extension.registry.source.lock.lock).
- SEPackSourceError (hscaffold.extension.registry.source.exception).
- HarnessConfig.packs: Optional[PacksConfig], with index: List[PackIndexConfig] (url, tag).

### <a id="k15"></a>K15: rule pack add by name, and the licence in the rule pack preview

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K06](#k06), [K12](#k12), [K14](#k14) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/pack/install/install.py`

**Done when:** `uv run pytest tests/module/rule/pack -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/rule/pack/install/install.py` passes.

**Brief:**

Make `RulePackInstall` do two things, as the interface below says:
- `add` passes the project's `packs.index` to `PackSource.preview`, so a rule pack can be added by name;
- `_show` prints the preview's terms lines (source, index, licence or `licence: not stated`, homepage, licence change) before the existing single question, so a licence change is shown and asked about before anything is written.

The flow, its question, `--yes` and every refusal stay as they are. The PackSource errors of a name that cannot be resolved propagate and nothing is written. Never log the source.

Specifications:
- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1, 2, 5, 6 and 7.
- UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md).
- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).
- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Rules: AGENT.md module layer (it uses extension and model only), logging, docstrings.

Interface (the tests and the code meet on it): hscaffold.module.rule.pack.install.install.RulePackInstall (existing; constructor unchanged)
  ~ async add(self, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode
      Calls self.source.preview(PackKind.RULE, source, version, indexes), with indexes = config.packs.index when config.packs is set, else []. A pack name resolves through packs.index. The PackSource errors propagate and nothing is written (no change to harness.yaml, the lock, the store or the rules):
      - SEPackSourceIndexMissingError, naming packs.index and the URL form;
      - SEPackSourceIndexNameError;
      - SEPackSourceIndexUnsignedError;
      - SEPackSourceWithdrawnError, with the reason.
  ~ async update(self, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode: unchanged; calls self.source.preview(PackKind.RULE, current.source, version).
  ~ _show(self, preview: PackPreview, rules: Sequence[RulePackRule], backlogs: Dict[str, int], added: int) -> None
      - After the line "Pack &lt;name> &lt;version>, signature &lt;signature>.", and before the rule lines, prints each line of preview.terms() as LineKind.INFORMATION: the source, the index when set, "licence: &lt;licence>" or "licence: not stated", the homepage when set, and "licence changed: &lt;old> -> &lt;new>" when the licence changed.
      - The existing single confirmation (QUESTION, --yes) then asks before anything is written.
  The recorded RulePack keeps source=pin.source, the Git URL the name resolved to. The lock records licence and index through PackSource.install.

What it uses:
- PackPreview.terms() -> List[str] (hscaffold.model.extension.registry.source.preview.preview).
- PacksConfig.index: List[PackIndexConfig] (hscaffold.model.core.config.harness.pack.config; PackIndexConfig has url and tag).
- HarnessConfig.packs: Optional[PacksConfig].
- The errors of hscaffold.extension.registry.source.exception.

### <a id="k18"></a>K18: READMEs of the registry, the configuration models and the models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/registry/README.md`
- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/model/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/registry` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` print nothing.

**Brief:**

Update three READMEs for the pack index and pack licences, following the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md).

- src/hscaffold/extension/registry/README.md: describe `PackIndexFile` and its place in how packs are installed:
  - how a name is resolved through `packs.index` in order, the first index that holds it winning;
  - the index is one `hscaffold-index.yaml` in a Git repository, signed by its tag, and an unsigned or unverified index is refused;
  - withdrawn entries;
  - the `licence` and `homepage` of a manifest, shown in the preview and recorded in the lock, never enforced;
  - the `index` and `licence` lock fields;
  - the engine never writes to an index.
  Update its Mermaid diagram with the index.
- src/hscaffold/model/core/config/README.md: the new `packs.index` section (`url`, `tag`, read in order) and the models `PacksConfig` and `PackIndexConfig`.
- src/hscaffold/model/README.md: name the new registry models (`PackLicence`, `PackLink`, `PackIndex`, `PackIndexEntry`, `PackIndexMatch`) where it lists the registry's models.

Specifications: REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md), E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md).

Describe the code as built: read it first. Write British English with no em dash. Draw no graph and touch no `.graphify/` folder (TKT-29).

### <a id="k19"></a>K19: READMEs of the lifecycle and rule modules

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K15](#k15), [K16](#k16), [K17](#k17) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/README.md`
- `src/hscaffold/module/rule/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` print nothing.

**Brief:**

Update two READMEs, following the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md).

- src/hscaffold/module/rule/README.md:
  - `rule pack add` takes a pack name resolved through `packs.index`, as well as a Git source;
  - a project without `packs.index` is refused with the key and the URL form named, and nothing written;
  - the preview shows the source, the index, the licence (or `licence: not stated`) and the homepage;
  - a licence change is shown before the single question.
- src/hscaffold/module/lifecycle/README.md:
  - the `workflow update` preview shows the same lines under each offered change;
  - `doctor` warns, in the project scope section, about each pinned pack whose index entry is withdrawn, with its reason, and changes nothing (`PackWithdrawalCheck`).
  Update the Mermaid diagram where it shows the doctor's checks.

Specifications: REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).

Describe the code as built. Write British English with no em dash. Draw no graph and touch no `.graphify/` folder.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the new licence, link and pack index models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/registry/source/licence/test_licence.py",
      "tests/model/extension/registry/source/link/test_link.py",
      "tests/model/extension/registry/source/index/test_index.py",
      "tests/model/extension/registry/source/index/entry/test_entry.py",
      "tests/model/extension/registry/source/index/match/test_match.py"
    ],
    "brief": "Write the pytest tests of five new Pydantic models of T9.41, before their code exists, against the interface below. The models are `PackLink`, `PackLicence`, `PackIndexEntry`, `PackIndex` and `PackIndexMatch`.\n\nSpecifications:\n- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 3 and 6: an index entry holds a kebab-case `name` unique in the index, `kind`, `source` (a Git URL) and `owner`, and optionally `licence`, `homepage`, and `withdrawn` with a reason. A licence is an SPDX identifier, or `proprietary` with a URL to its terms.\n- D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): the engine shows and records a licence, never enforces one.\n- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md): the lock's `licence` and `index`.\n\nRules (AGENT.md, Tests):\n- One `Test<Model>` class per file.\n- Every model gets the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`, plus one test per rule below, named as sentences and using `pytest.mark.parametrize` for cases of one behaviour.\n- Assert the specific exception (`pytest.raises(SEPackLicenceInvalidText)`), imported from its exception package. A refused value outside the field's own validator surfaces as that exception or as a pydantic `ValidationError` wrapping it: assert the specific class the interface names.\n- No `__init__.py` and no mocks.\n\nCover at least these:\n- SPDX identifiers and expressions accepted (`Apache-2.0`, `MIT`, `MIT OR Apache-2.0`).\n- `proprietary https://example.org/terms` accepted, with `terms` giving the URL.\n- Refused: bare `proprietary`, `not stated`, an empty licence, and a proprietary URL with a password.\n- A link with a non-http(s) scheme, whitespace or a user name refused.\n- A non-kebab-case entry name, an unknown kind, a credential in the source and an empty owner refused.\n- `withdrawn` keeps its reason, and `is_withdrawn` follows it.\n- An index with two entries of one name refused, `find` returning the entry or `None`, and `FILE_NAME` equal to `hscaffold-index.yaml`.\n- A match whose index has no `@` refused.\n\nInterface (the tests and the code meet on it): All models are pydantic `BaseModel`s with `model_config = ConfigDict(extra=\"forbid\", frozen=True)`.\n- Every field has a `Field(description=...)` and a `@field_validator(mode=\"before\")` named `validate_<field>` (no `@classmethod`) that raises its own exception.\n- Each exception is built as `Exc(cause: str, action: str)`, as the existing `PackManifest` exceptions are.\n- Exceptions subclass `hscaffold.core.exception.SEInvalidModelException` and are imported from their exception package, whose `__init__.py` re-exports them in a sorted `__all__`.\n\n1. hscaffold.model.extension.registry.source.link.link\n   class PackLink(BaseModel)\n     SCHEMES: ClassVar[Tuple[str, ...]] = (\"http\", \"https\")\n     url: str  -- stripped. Refused with SEPackLinkInvalidUrl: a non-string, an empty string, any whitespace, a scheme outside SCHEMES, no host, a user name or a password.\n   hscaffold.model.extension.registry.source.link.exception (file pack_link_exceptions.py):\n     SEInvalidPackLinkException(SEInvalidModelException)\n     SEPackLinkInvalidUrl(SEInvalidPackLinkException)\n\n2. hscaffold.model.extension.registry.source.licence.licence\n   class PackLicence(BaseModel)\n     PROPRIETARY: ClassVar[str] = \"proprietary\"\n     NOT_STATED: ClassVar[str] = \"not stated\"\n     SPDX_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9][A-Za-z0-9.+-]*( (AND|OR|WITH) [A-Za-z0-9][A-Za-z0-9.+-]*)*$\"\n     text: str  -- stripped. Accepted:\n       - an SPDX identifier or expression matching SPDX_PATTERN whose lower-case form is not \"proprietary\" (Apache-2.0, MIT, \"MIT OR Apache-2.0\");\n       - \"proprietary <url>\" (one space), whose url PackLink accepts.\n       Refused with SEPackLicenceInvalidText: a non-string, empty text, \"proprietary\" without a URL, a proprietary URL PackLink refuses (raised from the PackLink error), \"not stated\", anything else.\n     @property terms -> Optional[str]: the URL of a proprietary licence, else None.\n   hscaffold.model.extension.registry.source.licence.exception (file pack_licence_exceptions.py):\n     SEInvalidPackLicenceException(SEInvalidModelException)\n     SEPackLicenceInvalidText(SEInvalidPackLicenceException)\n\n3. hscaffold.model.extension.registry.source.index.entry.entry\n   class PackIndexEntry(BaseModel)\n     NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n     CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]] = (\"http\", \"https\")\n     name: str  -- kebab-case, stripped, else SEPackIndexEntryInvalidName\n     kind: PackKind (hscaffold.model.extension.registry.source.enums)  -- a PackKind or its value, else SEPackIndexEntryInvalidKind\n     source: str  -- a Git URL or path: stripped, non-empty, no whitespace, no password and no user name on an http(s) URL (the rule of PackPin.source), else SEPackIndexEntryInvalidSource\n     owner: str  -- a non-empty stripped string, else SEPackIndexEntryInvalidOwner\n     licence: Optional[str] = None  -- None, else PackLicence(text=value).text, else SEPackIndexEntryInvalidLicence (raised from the PackLicence error)\n     homepage: Optional[str] = None  -- None, else PackLink(url=value).url, else SEPackIndexEntryInvalidHomepage\n     withdrawn: Optional[str] = None  -- the reason the entry was withdrawn: None, else a non-empty stripped string, else SEPackIndexEntryInvalidWithdrawn\n     @property is_withdrawn -> bool: withdrawn is not None\n   hscaffold.model.extension.registry.source.index.entry.exception (file pack_index_entry_exceptions.py):\n     SEInvalidPackIndexEntryException(SEInvalidModelException), then, sorted, its subclasses: SEPackIndexEntryInvalidHomepage, SEPackIndexEntryInvalidKind, SEPackIndexEntryInvalidLicence, SEPackIndexEntryInvalidName, SEPackIndexEntryInvalidOwner, SEPackIndexEntryInvalidSource, SEPackIndexEntryInvalidWithdrawn\n\n4. hscaffold.model.extension.registry.source.index.index\n   class PackIndex(BaseModel)\n     FILE_NAME: ClassVar[str] = \"hscaffold-index.yaml\"\n     packs: List[PackIndexEntry] = Field(default_factory=list)\n       - None becomes [];\n       - not a list or tuple: SEPackIndexInvalidPacks;\n       - mappings are validated as PackIndexEntry, whose exceptions propagate;\n       - two entries with one name: SEPackIndexDuplicateName;\n       - entries are kept in the order of the file.\n     find(self, name: str) -> Optional[PackIndexEntry]\n   hscaffold.model.extension.registry.source.index.exception (file pack_index_exceptions.py):\n     SEInvalidPackIndexException(SEInvalidModelException), SEPackIndexDuplicateName, SEPackIndexInvalidPacks\n\n5. hscaffold.model.extension.registry.source.index.match.match\n   class PackIndexMatch(BaseModel)\n     entry: PackIndexEntry  -- a PackIndexEntry or a mapping that validates as one, else SEPackIndexMatchInvalidEntry\n     index: str  -- the index and its tag, \"<url>@<tag>\": stripped, non-empty, no whitespace and holding \"@\", else SEPackIndexMatchInvalidIndex\n   hscaffold.model.extension.registry.source.index.match.exception (file pack_index_match_exceptions.py):\n     SEInvalidPackIndexMatchException(SEInvalidModelException), SEPackIndexMatchInvalidEntry, SEPackIndexMatchInvalidIndex",
    "done_when": "`uv run ruff check tests/model/extension/registry/source/licence tests/model/extension/registry/source/link tests/model/extension/registry/source/index` passes. `uv run pytest tests/model/extension/registry/source/licence tests/model/extension/registry/source/link tests/model/extension/registry/source/index -n 2` fails only because the modules of the interface do not exist yet.",
    "interface": "All models are pydantic `BaseModel`s with `model_config = ConfigDict(extra=\"forbid\", frozen=True)`.\n- Every field has a `Field(description=...)` and a `@field_validator(mode=\"before\")` named `validate_<field>` (no `@classmethod`) that raises its own exception.\n- Each exception is built as `Exc(cause: str, action: str)`, as the existing `PackManifest` exceptions are.\n- Exceptions subclass `hscaffold.core.exception.SEInvalidModelException` and are imported from their exception package, whose `__init__.py` re-exports them in a sorted `__all__`.\n\n1. hscaffold.model.extension.registry.source.link.link\n   class PackLink(BaseModel)\n     SCHEMES: ClassVar[Tuple[str, ...]] = (\"http\", \"https\")\n     url: str  -- stripped. Refused with SEPackLinkInvalidUrl: a non-string, an empty string, any whitespace, a scheme outside SCHEMES, no host, a user name or a password.\n   hscaffold.model.extension.registry.source.link.exception (file pack_link_exceptions.py):\n     SEInvalidPackLinkException(SEInvalidModelException)\n     SEPackLinkInvalidUrl(SEInvalidPackLinkException)\n\n2. hscaffold.model.extension.registry.source.licence.licence\n   class PackLicence(BaseModel)\n     PROPRIETARY: ClassVar[str] = \"proprietary\"\n     NOT_STATED: ClassVar[str] = \"not stated\"\n     SPDX_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9][A-Za-z0-9.+-]*( (AND|OR|WITH) [A-Za-z0-9][A-Za-z0-9.+-]*)*$\"\n     text: str  -- stripped. Accepted:\n       - an SPDX identifier or expression matching SPDX_PATTERN whose lower-case form is not \"proprietary\" (Apache-2.0, MIT, \"MIT OR Apache-2.0\");\n       - \"proprietary <url>\" (one space), whose url PackLink accepts.\n       Refused with SEPackLicenceInvalidText: a non-string, empty text, \"proprietary\" without a URL, a proprietary URL PackLink refuses (raised from the PackLink error), \"not stated\", anything else.\n     @property terms -> Optional[str]: the URL of a proprietary licence, else None.\n   hscaffold.model.extension.registry.source.licence.exception (file pack_licence_exceptions.py):\n     SEInvalidPackLicenceException(SEInvalidModelException)\n     SEPackLicenceInvalidText(SEInvalidPackLicenceException)\n\n3. hscaffold.model.extension.registry.source.index.entry.entry\n   class PackIndexEntry(BaseModel)\n     NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n     CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]] = (\"http\", \"https\")\n     name: str  -- kebab-case, stripped, else SEPackIndexEntryInvalidName\n     kind: PackKind (hscaffold.model.extension.registry.source.enums)  -- a PackKind or its value, else SEPackIndexEntryInvalidKind\n     source: str  -- a Git URL or path: stripped, non-empty, no whitespace, no password and no user name on an http(s) URL (the rule of PackPin.source), else SEPackIndexEntryInvalidSource\n     owner: str  -- a non-empty stripped string, else SEPackIndexEntryInvalidOwner\n     licence: Optional[str] = None  -- None, else PackLicence(text=value).text, else SEPackIndexEntryInvalidLicence (raised from the PackLicence error)\n     homepage: Optional[str] = None  -- None, else PackLink(url=value).url, else SEPackIndexEntryInvalidHomepage\n     withdrawn: Optional[str] = None  -- the reason the entry was withdrawn: None, else a non-empty stripped string, else SEPackIndexEntryInvalidWithdrawn\n     @property is_withdrawn -> bool: withdrawn is not None\n   hscaffold.model.extension.registry.source.index.entry.exception (file pack_index_entry_exceptions.py):\n     SEInvalidPackIndexEntryException(SEInvalidModelException), then, sorted, its subclasses: SEPackIndexEntryInvalidHomepage, SEPackIndexEntryInvalidKind, SEPackIndexEntryInvalidLicence, SEPackIndexEntryInvalidName, SEPackIndexEntryInvalidOwner, SEPackIndexEntryInvalidSource, SEPackIndexEntryInvalidWithdrawn\n\n4. hscaffold.model.extension.registry.source.index.index\n   class PackIndex(BaseModel)\n     FILE_NAME: ClassVar[str] = \"hscaffold-index.yaml\"\n     packs: List[PackIndexEntry] = Field(default_factory=list)\n       - None becomes [];\n       - not a list or tuple: SEPackIndexInvalidPacks;\n       - mappings are validated as PackIndexEntry, whose exceptions propagate;\n       - two entries with one name: SEPackIndexDuplicateName;\n       - entries are kept in the order of the file.\n     find(self, name: str) -> Optional[PackIndexEntry]\n   hscaffold.model.extension.registry.source.index.exception (file pack_index_exceptions.py):\n     SEInvalidPackIndexException(SEInvalidModelException), SEPackIndexDuplicateName, SEPackIndexInvalidPacks\n\n5. hscaffold.model.extension.registry.source.index.match.match\n   class PackIndexMatch(BaseModel)\n     entry: PackIndexEntry  -- a PackIndexEntry or a mapping that validates as one, else SEPackIndexMatchInvalidEntry\n     index: str  -- the index and its tag, \"<url>@<tag>\": stripped, non-empty, no whitespace and holding \"@\", else SEPackIndexMatchInvalidIndex\n   hscaffold.model.extension.registry.source.index.match.exception (file pack_index_match_exceptions.py):\n     SEInvalidPackIndexMatchException(SEInvalidModelException), SEPackIndexMatchInvalidEntry, SEPackIndexMatchInvalidIndex",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the licence, homepage and index fields of the manifest, pin and preview",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/registry/source/manifest/test_manifest.py",
      "tests/model/extension/registry/source/pin/test_pin.py",
      "tests/model/extension/registry/source/preview/test_preview.py"
    ],
    "brief": "Extend the existing tests of `PackManifest`, `PackPin` and `PackPreview` for their new optional fields, against the interface below. Leave every existing test as it is: a pin, manifest or preview without the new fields must validate and dump exactly as before (D47, criterion 12).\n\nSpecifications:\n- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1, 6 and 7.\n- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md): the lock fields `licence` and `index`.\n- D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nTests to add:\n- A manifest with an SPDX licence and a homepage, and a manifest with `proprietary https://...`.\n- A bad licence refused with SEPackManifestInvalidLicence, and a bad homepage with SEPackManifestInvalidHomepage.\n- A pin with `licence: not stated` or an SPDX licence and `index: https://example.org/index@2026.12`.\n- A pin index without `@`, with whitespace or with a credential refused with SEPackPinInvalidIndex.\n- A pin dumped with `exclude_none=True` holding neither key when they are None.\n- `PackPreview.terms()` for:\n  - a pack with no licence (`licence: not stated`, no homepage line);\n  - a pack with a licence and a homepage;\n  - a pin with an index (the `index:` line);\n  - a licence change (`licence changed: MIT -> Apache-2.0`, and `not stated -> MIT` when previous_licence is None).\n- `licence_changed` that is not a bool refused, and None becoming False.\n\nFollow AGENT.md, Tests: assert the specific exception, sentence names, parametrize, no mocks, and keep one Test class per file.\n\nInterface (the tests and the code meet on it): The existing models of hscaffold.model.extension.registry.source gain optional fields. Every existing field, default and exception is unchanged, so an existing pin, manifest or preview validates and dumps as before (D47).\n\nThey use two new models:\n- PackLicence (hscaffold.model.extension.registry.source.licence.licence): text: str, ClassVar NOT_STATED = \"not stated\"; raises SEPackLicenceInvalidText; accepts an SPDX identifier or expression, or \"proprietary <http(s) url>\".\n- PackLink (hscaffold.model.extension.registry.source.link.link): url: str, an http(s) URL without a credential; raises SEPackLinkInvalidUrl.\n\nEach new validator is `@field_validator(mode=\"before\")`, named `validate_<field>` with no `@classmethod`, and raises `Exc(cause, action)`. The new exceptions are added to the model's grouped exceptions file, after its base class and sorted, and re-exported in the sorted `__all__` of its exception package.\n\n1. hscaffold.model.extension.registry.source.manifest.manifest.PackManifest\n   + licence: Optional[str] = None  -- None stays None, else PackLicence(text=value).text, else SEPackManifestInvalidLicence (raised from the PackLicence error)\n   + homepage: Optional[str] = None  -- None stays None, else PackLink(url=value).url, else SEPackManifestInvalidHomepage\n   hscaffold.model.extension.registry.source.manifest.exception adds SEPackManifestInvalidHomepage(SEInvalidPackManifestException) and SEPackManifestInvalidLicence(SEInvalidPackManifestException).\n\n2. hscaffold.model.extension.registry.source.pin.pin.PackPin\n   + licence: Optional[str] = None  -- None, PackLicence.NOT_STATED or PackLicence(text=value).text, else SEPackPinInvalidLicence\n   + index: Optional[str] = None  -- the pack index and its tag the name was resolved through, \"<url>@<tag>\". None, else stripped, non-empty, no whitespace, holding \"@\", with no password and no user name on an http(s) URL; else SEPackPinInvalidIndex.\n   hscaffold.model.extension.registry.source.pin.exception adds SEPackPinInvalidIndex(SEInvalidPackPinException) and SEPackPinInvalidLicence(SEInvalidPackPinException).\n   The lock is rendered with exclude_none, so both keys are left out when they are None.\n\n3. hscaffold.model.extension.registry.source.preview.preview.PackPreview\n   + NOT_STATED: ClassVar[str] = \"not stated\"\n   + homepage: Optional[str] = None  -- None, else PackLink(url=value).url, else SEPackPreviewInvalidHomepage\n   + previous_licence: Optional[str] = None  -- the licence of the pin in force, set when the licence changed: None, PackLicence.NOT_STATED or a PackLicence text, else SEPackPreviewInvalidPreviousLicence\n   + licence_changed: bool = False  -- None becomes False; anything but a bool: SEPackPreviewInvalidLicenceChanged\n   + terms(self) -> List[str]: the lines, in this order:\n     - \"source: <pin.source>\";\n     - \"index: <pin.index>\", only when pin.index is set;\n     - \"licence: <pin.licence or 'not stated'>\";\n     - \"homepage: <homepage>\", only when homepage is set;\n     - \"licence changed: <previous_licence or 'not stated'> -> <pin.licence or 'not stated'>\", only when licence_changed.\n   hscaffold.model.extension.registry.source.preview.exception adds SEPackPreviewInvalidHomepage, SEPackPreviewInvalidLicenceChanged and SEPackPreviewInvalidPreviousLicence, each a subclass of SEInvalidPackPreviewException.",
    "done_when": "`uv run ruff check tests/model/extension/registry/source/manifest tests/model/extension/registry/source/pin tests/model/extension/registry/source/preview` passes. The existing tests of those three files still pass, and the new ones fail only because the new fields, `terms()` and the new exceptions do not exist yet.",
    "interface": "The existing models of hscaffold.model.extension.registry.source gain optional fields. Every existing field, default and exception is unchanged, so an existing pin, manifest or preview validates and dumps as before (D47).\n\nThey use two new models:\n- PackLicence (hscaffold.model.extension.registry.source.licence.licence): text: str, ClassVar NOT_STATED = \"not stated\"; raises SEPackLicenceInvalidText; accepts an SPDX identifier or expression, or \"proprietary <http(s) url>\".\n- PackLink (hscaffold.model.extension.registry.source.link.link): url: str, an http(s) URL without a credential; raises SEPackLinkInvalidUrl.\n\nEach new validator is `@field_validator(mode=\"before\")`, named `validate_<field>` with no `@classmethod`, and raises `Exc(cause, action)`. The new exceptions are added to the model's grouped exceptions file, after its base class and sorted, and re-exported in the sorted `__all__` of its exception package.\n\n1. hscaffold.model.extension.registry.source.manifest.manifest.PackManifest\n   + licence: Optional[str] = None  -- None stays None, else PackLicence(text=value).text, else SEPackManifestInvalidLicence (raised from the PackLicence error)\n   + homepage: Optional[str] = None  -- None stays None, else PackLink(url=value).url, else SEPackManifestInvalidHomepage\n   hscaffold.model.extension.registry.source.manifest.exception adds SEPackManifestInvalidHomepage(SEInvalidPackManifestException) and SEPackManifestInvalidLicence(SEInvalidPackManifestException).\n\n2. hscaffold.model.extension.registry.source.pin.pin.PackPin\n   + licence: Optional[str] = None  -- None, PackLicence.NOT_STATED or PackLicence(text=value).text, else SEPackPinInvalidLicence\n   + index: Optional[str] = None  -- the pack index and its tag the name was resolved through, \"<url>@<tag>\". None, else stripped, non-empty, no whitespace, holding \"@\", with no password and no user name on an http(s) URL; else SEPackPinInvalidIndex.\n   hscaffold.model.extension.registry.source.pin.exception adds SEPackPinInvalidIndex(SEInvalidPackPinException) and SEPackPinInvalidLicence(SEInvalidPackPinException).\n   The lock is rendered with exclude_none, so both keys are left out when they are None.\n\n3. hscaffold.model.extension.registry.source.preview.preview.PackPreview\n   + NOT_STATED: ClassVar[str] = \"not stated\"\n   + homepage: Optional[str] = None  -- None, else PackLink(url=value).url, else SEPackPreviewInvalidHomepage\n   + previous_licence: Optional[str] = None  -- the licence of the pin in force, set when the licence changed: None, PackLicence.NOT_STATED or a PackLicence text, else SEPackPreviewInvalidPreviousLicence\n   + licence_changed: bool = False  -- None becomes False; anything but a bool: SEPackPreviewInvalidLicenceChanged\n   + terms(self) -> List[str]: the lines, in this order:\n     - \"source: <pin.source>\";\n     - \"index: <pin.index>\", only when pin.index is set;\n     - \"licence: <pin.licence or 'not stated'>\";\n     - \"homepage: <homepage>\", only when homepage is set;\n     - \"licence changed: <previous_licence or 'not stated'> -> <pin.licence or 'not stated'>\", only when licence_changed.\n   hscaffold.model.extension.registry.source.preview.exception adds SEPackPreviewInvalidHomepage, SEPackPreviewInvalidLicenceChanged and SEPackPreviewInvalidPreviousLicence, each a subclass of SEInvalidPackPreviewException.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of packs.index in the harness configuration",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/harness/pack/test_config.py",
      "tests/model/core/config/harness/pack/index/test_index.py",
      "tests/model/core/config/harness/config/test_config.py"
    ],
    "brief": "Write the tests of the new `packs` section of harness.yaml (`PacksConfig`) and of its `index` items (`PackIndexConfig`), and add to the existing `TestHarnessConfig` the tests of its new optional `packs` field, against the interface below.\n\nSpecifications:\n- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1 and 2: `packs.index` is a list of Git URLs, each with a pinned tag, read in order.\n- I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): `packs` holds the pack indexes names are resolved through.\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a harness.yaml without `packs` behaves as today.\n\nWrite the six model tests of each model (AGENT.md, Tests). Then cover:\n- The kebab-case keys `url` and `tag`, and an unknown key refused by the HarnessSection base (SEHarnessConfigUnknownKey).\n- A missing `tag` refused (SEHarnessConfigMissingKey).\n- A URL with a password or with whitespace refused (SEPackIndexConfigInvalidUrl), and an empty tag refused (SEPackIndexConfigInvalidTag).\n- `reference` equal to `<url>@<tag>`.\n- `index` None becoming [], the order kept, a non-list refused, and one url listed twice refused (SEPacksConfigInvalidIndex).\n- In the existing tests/model/core/config/harness/config/test_config.py, add tests in the existing class: a harness.yaml mapping with `packs: {index: [...]}` validating to a PacksConfig, and one without `packs` leaving `packs` None and dumping exactly as before.\n\nLeave the existing tests unchanged.\n\nInterface (the tests and the code meet on it): 1. hscaffold.model.core.config.harness.pack.index.index\n   class PackIndexConfig(HarnessSection)  (hscaffold.model.core.config.harness_section.HarnessSection: keys are kebab-case; unknown keys raise SEHarnessConfigUnknownKey, missing required keys SEHarnessConfigMissingKey, credential keys SEHarnessConfigCredential)\n     SECTION: ClassVar[str] = \"packs.index\"\n     url: str  -- required: the Git URL or path of the index repository. Stripped, non-empty, no whitespace, no password and no user name on an http(s) URL; else SEPackIndexConfigInvalidUrl.\n     tag: str  -- required: the pinned tag. Stripped, non-empty, no whitespace; else SEPackIndexConfigInvalidTag.\n     @property reference -> str: f\"{url}@{tag}\"\n   hscaffold.model.core.config.harness.pack.index.exception (file pack_index_config_exceptions.py): SEInvalidPackIndexConfigException(SEInvalidModelException of hscaffold.core.exception.base_exceptions), SEPackIndexConfigInvalidTag, SEPackIndexConfigInvalidUrl\n\n2. hscaffold.model.core.config.harness.pack.config\n   class PacksConfig(HarnessSection)\n     SECTION: ClassVar[str] = \"packs\"\n     index: List[PackIndexConfig] = Field(default_factory=list)\n       - None becomes [];\n       - not a list: SEPacksConfigInvalidIndex;\n       - items are mappings validated as PackIndexConfig;\n       - one url listed twice: SEPacksConfigInvalidIndex;\n       - the order is kept, since it is the resolution order.\n   hscaffold.model.core.config.harness.pack.exception (file packs_config_exceptions.py): SEInvalidPacksConfigException(SEInvalidModelException), SEPacksConfigInvalidIndex\n\n3. hscaffold.model.core.config.harness.config.config.HarnessConfig (existing)\n   + packs: Optional[PacksConfig] = None (key `packs`), with validate_packs(cls, value: JsonValue) -> Union[JsonValue, PacksConfig]: None stays None, else the value, left to PacksConfig.\n   A harness.yaml without `packs` validates and dumps exactly as before.\n\nEach validator is `@field_validator(mode=\"before\")`, named `validate_<field>` with no `@classmethod`, and raises `Exc(cause, action)`. Each exception package re-exports its exceptions in a sorted `__all__`.",
    "done_when": "`uv run ruff check tests/model/core/config/harness` passes. `uv run pytest tests/model/core/config/harness -n 2` fails only because `PacksConfig`, `PackIndexConfig` and `HarnessConfig.packs` do not exist yet, and every test that existed before still passes.",
    "interface": "1. hscaffold.model.core.config.harness.pack.index.index\n   class PackIndexConfig(HarnessSection)  (hscaffold.model.core.config.harness_section.HarnessSection: keys are kebab-case; unknown keys raise SEHarnessConfigUnknownKey, missing required keys SEHarnessConfigMissingKey, credential keys SEHarnessConfigCredential)\n     SECTION: ClassVar[str] = \"packs.index\"\n     url: str  -- required: the Git URL or path of the index repository. Stripped, non-empty, no whitespace, no password and no user name on an http(s) URL; else SEPackIndexConfigInvalidUrl.\n     tag: str  -- required: the pinned tag. Stripped, non-empty, no whitespace; else SEPackIndexConfigInvalidTag.\n     @property reference -> str: f\"{url}@{tag}\"\n   hscaffold.model.core.config.harness.pack.index.exception (file pack_index_config_exceptions.py): SEInvalidPackIndexConfigException(SEInvalidModelException of hscaffold.core.exception.base_exceptions), SEPackIndexConfigInvalidTag, SEPackIndexConfigInvalidUrl\n\n2. hscaffold.model.core.config.harness.pack.config\n   class PacksConfig(HarnessSection)\n     SECTION: ClassVar[str] = \"packs\"\n     index: List[PackIndexConfig] = Field(default_factory=list)\n       - None becomes [];\n       - not a list: SEPacksConfigInvalidIndex;\n       - items are mappings validated as PackIndexConfig;\n       - one url listed twice: SEPacksConfigInvalidIndex;\n       - the order is kept, since it is the resolution order.\n   hscaffold.model.core.config.harness.pack.exception (file packs_config_exceptions.py): SEInvalidPacksConfigException(SEInvalidModelException), SEPacksConfigInvalidIndex\n\n3. hscaffold.model.core.config.harness.config.config.HarnessConfig (existing)\n   + packs: Optional[PacksConfig] = None (key `packs`), with validate_packs(cls, value: JsonValue) -> Union[JsonValue, PacksConfig]: None stays None, else the value, left to PacksConfig.\n   A harness.yaml without `packs` validates and dumps exactly as before.\n\nEach validator is `@field_validator(mode=\"before\")`, named `validate_<field>` with no `@classmethod`, and raises `Exc(cause, action)`. Each exception package re-exports its exceptions in a sorted `__all__`.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of PackIndexFile with two local signed indexes",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/registry/source/index/test_index.py",
      "tests/extension/registry/source/exception/test_pack_source_errors.py"
    ],
    "brief": "Write the tests of `PackIndexFile`, which reads a pack index from a Git repository at a pinned tag, checks the tag's signature and resolves names. Also extend the existing tests of the pack source errors with the five new errors. Follow the interface below.\n\nSpecifications:\n- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1 to 5, and its Tests section: two local Git indexes with signed tags.\n- REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md): an index that does not verify is refused as an unsigned pack is.\n- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md).\n\nBuild the indexes with the existing `local_source` fixture of tests/extension/registry/source/conftest.py and its `LocalSource` helper (tests/extension/registry/source/local_source.py), which this folder inherits:\n- `local_source(\"index-a\").with_file(\"hscaffold-index.yaml\", text).tag(\"v1\")` for a trusted SSH-signed tag;\n- `signing=\"none\"` for an unsigned annotated tag;\n- `signing=\"untrusted\"` for a signature Git does not trust.\n\nThe index YAML has the top key `packs:`, a list of entries with the keys `name`, `kind`, `source`, `owner`, `licence`, `homepage` and `withdrawn` (the reason). Edit neither local_source.py nor the conftest. Run the coroutines through `asyncio.run` (the `async-test` convention). Use real Git, no mocks.\n\nCover:\n- `load` of a valid folder, a missing file, bad YAML and an invalid entry (SEPackSourceIndexError).\n- `read` of a signed index returning its entries.\n- An unsigned index and an untrusted signature both refused with SEPackSourceIndexUnsignedError.\n- `<root>/.hscaffold` holding no `index-*` folder after each read, failed ones included.\n- The index repository unchanged after a read: same HEAD, the same tags and the same files (criterion 5).\n- `resolve`:\n  - a name in the first index;\n  - a name found only in the second index;\n  - a name in both indexes, where the first wins and the match's index is the first reference;\n  - an empty list of indexes (SEPackSourceIndexMissingError, whose cause names `packs.index`);\n  - a name in no index (SEPackSourceIndexNameError);\n  - another kind (SEPackSourceIndexError);\n  - a withdrawn entry (SEPackSourceWithdrawnError, its message quoting the reason);\n  - an unsigned first index stopping the resolution (no name resolved from it).\n- `withdrawn`: a pin whose recorded index holds its entry withdrawn returned, a pin with no index ignored, and no indexes giving [].\n\nThe tests skip, as LocalSource does, where ssh-keygen is missing, and they pass on Windows, macOS and Linux (criterion 11).\n\nInterface (the tests and the code meet on it): 1. hscaffold.extension.registry.source.exception (file pack_source_errors.py) gains five subclasses of SEPackSourceError, each built as Error(cause: str, action: str) and re-exported in the sorted __all__:\n   - SEPackSourceIndexError: an index file is missing, unreadable, not a mapping or invalid, or holds the name under another kind.\n   - SEPackSourceIndexMissingError: a pack is named without a URL and packs.index lists no index. Its cause names `packs.index`. Its action gives the URL form: give the Git URL of the pack instead, or add packs.index.\n   - SEPackSourceIndexNameError: no index of packs.index holds the name.\n   - SEPackSourceIndexUnsignedError: the tag of an index is unsigned or does not verify against the person's Git trust.\n   - SEPackSourceWithdrawnError: the entry of the name is withdrawn. Its cause quotes the reason.\n\n2. hscaffold.extension.registry.source.index.index\n   class PackIndexFile\n     TEMP_FOLDER: ClassVar[str] = \".hscaffold\"\n     TEMP_PREFIX: ClassVar[str] = \"index-\"\n     __init__(self, root: Path, repository: Optional[PackRepository] = None, logger: Optional[Logger] = None) -> None\n       attributes:\n       - root (Path);\n       - repository (PackRepository of hscaffold.extension.registry.source.repository.repository, a new one when None);\n       - tree (FileTree of hscaffold.core.file.tree.tree);\n       - logger.\n     load(self, folder: Path) -> PackIndex   (sync)\n       Reads folder / PackIndex.FILE_NAME as UTF-8 YAML with the top key `packs`. A file that is missing, unreadable, not YAML, not a mapping or invalid (any SEInvalidModelException or pydantic ValidationError) raises SEPackSourceIndexError.\n     async read(self, index: PackIndexConfig) -> PackIndex\n       - Clones index.url at index.tag (PackRepository.clone) into a new folder <root>/.hscaffold/index-*.\n       - Reads PackRepository.signature_of(index.url, folder, index.tag). PackPin.UNSIGNED, or an SEPackSourceSignatureError, raises SEPackSourceIndexUnsignedError, raised from the cause. SEPackSourceUnreachableError passes through.\n       - Then calls load(folder).\n       - The folder is removed on every path.\n       - Only clone, cat-file and verify-tag run, so nothing is written to the index repository.\n     async resolve(self, kind: PackKind, name: str, indexes: Sequence[PackIndexConfig]) -> PackIndexMatch\n       - An empty indexes list raises SEPackSourceIndexMissingError, and nothing is read.\n       - Reads the indexes in order and stops at the first whose PackIndex.find(name) holds the name. No later index is read.\n       - When that entry's kind differs from kind: SEPackSourceIndexError. When it is withdrawn: SEPackSourceWithdrawnError, quoting the reason. Otherwise it returns PackIndexMatch(entry=entry, index=index.reference).\n       - When no index holds the name: SEPackSourceIndexNameError.\n       - An index that does not verify raises SEPackSourceIndexUnsignedError, and no name is resolved from it.\n     async withdrawn(self, pins: Sequence[PackPin], indexes: Sequence[PackIndexConfig]) -> List[PackIndexMatch]\n       - Looks only at the pins whose `index` is set.\n       - Reads, once each, every configured index whose url equals the part of pin.index before its last \"@\".\n       - Returns, in the order of the pins, a PackIndexMatch(entry=entry, index=<the configured index's reference>) for each pin whose name and kind an index entry holds as withdrawn.\n       - With no pin holding an index, or no indexes, it returns [] and runs no Git.\n       - The errors of read() pass through.\n     It never logs a URL, a source or Git's output.\n\nThe models it uses:\n- PackIndex (hscaffold.model.extension.registry.source.index.index): FILE_NAME = \"hscaffold-index.yaml\", packs: List[PackIndexEntry], find(name) -> Optional[PackIndexEntry].\n- PackIndexEntry (hscaffold.model.extension.registry.source.index.entry.entry): name, kind: PackKind, source, owner, licence, homepage, withdrawn: Optional[str] (the reason), is_withdrawn.\n- PackIndexMatch (hscaffold.model.extension.registry.source.index.match.match): entry: PackIndexEntry, index: str.\n- PackIndexConfig (hscaffold.model.core.config.harness.pack.index.index): url, tag, reference = \"<url>@<tag>\".\n- PackPin (hscaffold.model.extension.registry.source.pin.pin), with the new index: Optional[str] and licence: Optional[str].\n- PackKind (hscaffold.model.extension.registry.source.enums).",
    "done_when": "`uv run ruff check tests/extension/registry/source/index tests/extension/registry/source/exception` passes. `uv run pytest tests/extension/registry/source/index tests/extension/registry/source/exception -n 2` fails only because `PackIndexFile` and the new errors do not exist yet, and the tests that existed before still pass.",
    "interface": "1. hscaffold.extension.registry.source.exception (file pack_source_errors.py) gains five subclasses of SEPackSourceError, each built as Error(cause: str, action: str) and re-exported in the sorted __all__:\n   - SEPackSourceIndexError: an index file is missing, unreadable, not a mapping or invalid, or holds the name under another kind.\n   - SEPackSourceIndexMissingError: a pack is named without a URL and packs.index lists no index. Its cause names `packs.index`. Its action gives the URL form: give the Git URL of the pack instead, or add packs.index.\n   - SEPackSourceIndexNameError: no index of packs.index holds the name.\n   - SEPackSourceIndexUnsignedError: the tag of an index is unsigned or does not verify against the person's Git trust.\n   - SEPackSourceWithdrawnError: the entry of the name is withdrawn. Its cause quotes the reason.\n\n2. hscaffold.extension.registry.source.index.index\n   class PackIndexFile\n     TEMP_FOLDER: ClassVar[str] = \".hscaffold\"\n     TEMP_PREFIX: ClassVar[str] = \"index-\"\n     __init__(self, root: Path, repository: Optional[PackRepository] = None, logger: Optional[Logger] = None) -> None\n       attributes:\n       - root (Path);\n       - repository (PackRepository of hscaffold.extension.registry.source.repository.repository, a new one when None);\n       - tree (FileTree of hscaffold.core.file.tree.tree);\n       - logger.\n     load(self, folder: Path) -> PackIndex   (sync)\n       Reads folder / PackIndex.FILE_NAME as UTF-8 YAML with the top key `packs`. A file that is missing, unreadable, not YAML, not a mapping or invalid (any SEInvalidModelException or pydantic ValidationError) raises SEPackSourceIndexError.\n     async read(self, index: PackIndexConfig) -> PackIndex\n       - Clones index.url at index.tag (PackRepository.clone) into a new folder <root>/.hscaffold/index-*.\n       - Reads PackRepository.signature_of(index.url, folder, index.tag). PackPin.UNSIGNED, or an SEPackSourceSignatureError, raises SEPackSourceIndexUnsignedError, raised from the cause. SEPackSourceUnreachableError passes through.\n       - Then calls load(folder).\n       - The folder is removed on every path.\n       - Only clone, cat-file and verify-tag run, so nothing is written to the index repository.\n     async resolve(self, kind: PackKind, name: str, indexes: Sequence[PackIndexConfig]) -> PackIndexMatch\n       - An empty indexes list raises SEPackSourceIndexMissingError, and nothing is read.\n       - Reads the indexes in order and stops at the first whose PackIndex.find(name) holds the name. No later index is read.\n       - When that entry's kind differs from kind: SEPackSourceIndexError. When it is withdrawn: SEPackSourceWithdrawnError, quoting the reason. Otherwise it returns PackIndexMatch(entry=entry, index=index.reference).\n       - When no index holds the name: SEPackSourceIndexNameError.\n       - An index that does not verify raises SEPackSourceIndexUnsignedError, and no name is resolved from it.\n     async withdrawn(self, pins: Sequence[PackPin], indexes: Sequence[PackIndexConfig]) -> List[PackIndexMatch]\n       - Looks only at the pins whose `index` is set.\n       - Reads, once each, every configured index whose url equals the part of pin.index before its last \"@\".\n       - Returns, in the order of the pins, a PackIndexMatch(entry=entry, index=<the configured index's reference>) for each pin whose name and kind an index entry holds as withdrawn.\n       - With no pin holding an index, or no indexes, it returns [] and runs no Git.\n       - The errors of read() pass through.\n     It never logs a URL, a source or Git's output.\n\nThe models it uses:\n- PackIndex (hscaffold.model.extension.registry.source.index.index): FILE_NAME = \"hscaffold-index.yaml\", packs: List[PackIndexEntry], find(name) -> Optional[PackIndexEntry].\n- PackIndexEntry (hscaffold.model.extension.registry.source.index.entry.entry): name, kind: PackKind, source, owner, licence, homepage, withdrawn: Optional[str] (the reason), is_withdrawn.\n- PackIndexMatch (hscaffold.model.extension.registry.source.index.match.match): entry: PackIndexEntry, index: str.\n- PackIndexConfig (hscaffold.model.core.config.harness.pack.index.index): url, tag, reference = \"<url>@<tag>\".\n- PackPin (hscaffold.model.extension.registry.source.pin.pin), with the new index: Optional[str] and licence: Optional[str].\n- PackKind (hscaffold.model.extension.registry.source.enums).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of name resolution and licences in PackSource and Registry.fetch",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/registry/source/test_source.py",
      "tests/extension/registry/test_registry.py"
    ],
    "brief": "Add to the existing `TestPackSource` (tests/extension/registry/source/test_source.py) and `TestRegistry` (tests/extension/registry/test_registry.py) the tests of name resolution through pack indexes and of pack licences, against the interface below. Leave every existing test unchanged: with no indexes and a Git source, `preview` behaves as today (criterion 12).\n\nSpecifications:\n- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1, 2, 3, 5, 6, 7 and 8.\n- REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md).\n- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md): the lock fields `licence` and `index`.\n- UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md).\n- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nUse the `local_source` fixture and `LocalSource` helper as the existing tests do, for both the packs and two signed indexes. A pack manifest with a licence is `with_file(\"hscaffold-pack.yaml\", ...)` or `with_manifest` plus the extra lines. Index YAML has the top key `packs:` and entries `name`, `kind`, `source` (the pack's `LocalSource.url`), `owner`, and optionally `licence`, `homepage` and `withdrawn`. Use asyncio.run and no mocks.\n\nCover:\n- A name resolved from the first index, then a name only in the second. The pin's source is the entry's URL and pin.index is `<url>@<tag>` of that index. After install, the lock holds `index` and `licence` beside the pin.\n- A name with no indexes refused (SEPackSourceIndexMissingError) with no `.hscaffold/pack-*` or `index-*` folder left and no lock written.\n- An unsigned index refused (SEPackSourceIndexUnsignedError) and a withdrawn entry refused (SEPackSourceWithdrawnError with the reason), each writing nothing.\n- An index entry whose pack manifest names another pack refused (SEPackSourceManifestError).\n- `is_name`: true for `team-rules`; false for a file URL, `./team-rules`, a path holding `/`, and an existing folder of that name under the root.\n- A pack with a licence and a homepage: pin.licence, preview.homepage, and `terms()` showing both with the source.\n- A pack without a licence: pin.licence None, the lock without a `licence` key, and `terms()` holding `licence: not stated`.\n- A licence change between two versions: install 1.0.0 with MIT, then preview 1.1.0 with Apache-2.0, giving licence_changed True and previous_licence `MIT`. Two versions with the same licence give False.\n- The person's own Git configuration used, with no credential stored: a URL with a password still refused by SEPackSourceCredentialError.\n- `Registry.fetch(kind, name, indexes=[...])` passing the indexes through to the preview.\n\nInterface (the tests and the code meet on it): hscaffold.extension.registry.source.source.PackSource (existing; constructor unchanged: __init__(self, root: Path, engine_version: Optional[str] = None, logger: Optional[Logger] = None))\n  + NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n  + attribute index: PackIndexFile = PackIndexFile(root, self.repository)  (hscaffold.extension.registry.source.index.index)\n  + is_name(self, source: str) -> bool: True when source.strip() matches NAME_PATTERN and root / source.strip() does not exist. A URL, a path holding \"/\", \"\\\\\", \":\" or \".\", or an existing folder is a source.\n  ~ async preview(self, kind: PackKind, source: str, version: Optional[str] = None, indexes: Optional[Sequence[PackIndexConfig]] = None) -> PackPreview\n     - A name (is_name):\n       - match = await self.index.resolve(kind, name, indexes or []). That call raises SEPackSourceIndexMissingError, SEPackSourceIndexNameError, SEPackSourceIndexUnsignedError, SEPackSourceIndexError or SEPackSourceWithdrawnError, and writes nothing, not even a checkout.\n       - Then the pack is fetched from match.entry.source exactly as a Git source would be.\n       - A manifest name that differs from the name raises SEPackSourceManifestError.\n       - pin.index = match.index.\n     - A source: as today. pin.index is the index of the pin in force when that pin's source equals this source, else None.\n     - pin.licence = manifest.licence, which is None when the manifest states none, so the lock leaves the key out. preview.homepage = manifest.homepage.\n     - With current = the lock's pin of this kind and manifest name: preview.licence_changed = current is not None and current.licence != manifest.licence, and preview.previous_licence = current.licence when it changed, else None.\n     - Every existing error and behaviour is unchanged. With indexes None and a source, the preview is today's, but for the new optional fields.\n  install, discard, remove and pinned are unchanged. The lock written by install records pin.licence and pin.index.\n\nhscaffold.extension.registry.registry.Registry\n  ~ async fetch(self, kind: PackKind, source: str, version: Optional[str] = None, indexes: Optional[Sequence[PackIndexConfig]] = None) -> PackPreview: passes indexes on to PackSource.preview.\n\nWhat it uses:\n- PackIndexFile.resolve(kind: PackKind, name: str, indexes: Sequence[PackIndexConfig]) -> PackIndexMatch.\n- PackIndexConfig (hscaffold.model.core.config.harness.pack.index.index): url: str, tag: str, reference -> \"<url>@<tag>\".\n- PackIndexMatch (hscaffold.model.extension.registry.source.index.match.match): entry: PackIndexEntry, index: str. PackIndexEntry has name, kind, source, owner, licence, homepage and withdrawn.\n- PackPin: + licence: Optional[str], + index: Optional[str].\n- PackManifest: + licence: Optional[str], + homepage: Optional[str].\n- PackPreview: + homepage: Optional[str], + previous_licence: Optional[str], + licence_changed: bool, terms() -> List[str] (\"source: ...\", \"index: ...\" when set, \"licence: <licence or not stated>\", \"homepage: ...\" when set, \"licence changed: <old or not stated> -> <new or not stated>\" when changed).\n- The errors of hscaffold.extension.registry.source.exception: SEPackSourceIndexError, SEPackSourceIndexMissingError, SEPackSourceIndexNameError, SEPackSourceIndexUnsignedError, SEPackSourceWithdrawnError.",
    "done_when": "`uv run ruff check tests/extension/registry/source/test_source.py tests/extension/registry/test_registry.py` passes. The existing tests of both files still pass, and the new ones fail only because the interface below is not built yet.",
    "interface": "hscaffold.extension.registry.source.source.PackSource (existing; constructor unchanged: __init__(self, root: Path, engine_version: Optional[str] = None, logger: Optional[Logger] = None))\n  + NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n  + attribute index: PackIndexFile = PackIndexFile(root, self.repository)  (hscaffold.extension.registry.source.index.index)\n  + is_name(self, source: str) -> bool: True when source.strip() matches NAME_PATTERN and root / source.strip() does not exist. A URL, a path holding \"/\", \"\\\\\", \":\" or \".\", or an existing folder is a source.\n  ~ async preview(self, kind: PackKind, source: str, version: Optional[str] = None, indexes: Optional[Sequence[PackIndexConfig]] = None) -> PackPreview\n     - A name (is_name):\n       - match = await self.index.resolve(kind, name, indexes or []). That call raises SEPackSourceIndexMissingError, SEPackSourceIndexNameError, SEPackSourceIndexUnsignedError, SEPackSourceIndexError or SEPackSourceWithdrawnError, and writes nothing, not even a checkout.\n       - Then the pack is fetched from match.entry.source exactly as a Git source would be.\n       - A manifest name that differs from the name raises SEPackSourceManifestError.\n       - pin.index = match.index.\n     - A source: as today. pin.index is the index of the pin in force when that pin's source equals this source, else None.\n     - pin.licence = manifest.licence, which is None when the manifest states none, so the lock leaves the key out. preview.homepage = manifest.homepage.\n     - With current = the lock's pin of this kind and manifest name: preview.licence_changed = current is not None and current.licence != manifest.licence, and preview.previous_licence = current.licence when it changed, else None.\n     - Every existing error and behaviour is unchanged. With indexes None and a source, the preview is today's, but for the new optional fields.\n  install, discard, remove and pinned are unchanged. The lock written by install records pin.licence and pin.index.\n\nhscaffold.extension.registry.registry.Registry\n  ~ async fetch(self, kind: PackKind, source: str, version: Optional[str] = None, indexes: Optional[Sequence[PackIndexConfig]] = None) -> PackPreview: passes indexes on to PackSource.preview.\n\nWhat it uses:\n- PackIndexFile.resolve(kind: PackKind, name: str, indexes: Sequence[PackIndexConfig]) -> PackIndexMatch.\n- PackIndexConfig (hscaffold.model.core.config.harness.pack.index.index): url: str, tag: str, reference -> \"<url>@<tag>\".\n- PackIndexMatch (hscaffold.model.extension.registry.source.index.match.match): entry: PackIndexEntry, index: str. PackIndexEntry has name, kind, source, owner, licence, homepage and withdrawn.\n- PackPin: + licence: Optional[str], + index: Optional[str].\n- PackManifest: + licence: Optional[str], + homepage: Optional[str].\n- PackPreview: + homepage: Optional[str], + previous_licence: Optional[str], + licence_changed: bool, terms() -> List[str] (\"source: ...\", \"index: ...\" when set, \"licence: <licence or not stated>\", \"homepage: ...\" when set, \"licence changed: <old or not stated> -> <new or not stated>\" when changed).\n- The errors of hscaffold.extension.registry.source.exception: SEPackSourceIndexError, SEPackSourceIndexMissingError, SEPackSourceIndexNameError, SEPackSourceIndexUnsignedError, SEPackSourceWithdrawnError.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of rule pack add by name and of the licence in the rule pack preview",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/pack/install/test_index.py",
      "tests/module/rule/pack/install/test_licence.py"
    ],
    "brief": "Write two new test files for `RulePackInstall` (the flow of `rule pack add` and `rule pack update`), against the interface below:\n- test_index.py, class `TestRulePackIndex`: adding by name through `packs.index`.\n- test_licence.py, class `TestRulePackLicence`: the licence, homepage and source shown in the preview, and a licence change shown and asked about.\n\nThis folder holds three test files today, so it holds five afterwards: add no other file. Leave the existing test_add.py, test_update.py and test_refusal.py unchanged (criterion 12).\n\nSpecifications:\n- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1, 2, 5, 6 and 7.\n- UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md).\n- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md): nothing is written without the person's approval.\n- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md).\n- D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).\n\nBuild the projects, packs and console the way the existing tests of this folder do: read them and reuse their fixtures and helpers from the conftest files above. Build the rule packs and two signed indexes with `tests.extension.registry.source.local_source.LocalSource`. If the Git signing configuration that fixture sets is not reachable from here, write the same setup as a fixture inside your own test file. Edit no other file. Write harness.yaml with `packs: {index: [{url: <index url>, tag: v1}]}` for the cases that need it. Use asyncio.run and no mocks.\n\nCover:\n- `add(\"team-rules\")` resolving the name in the second index when the first lacks it. The rules are written, `rules.packs` records the entry's Git URL, and hscaffold.lock records `index` and `licence`.\n- `add(\"team-rules\")` with no `packs` key raising SEPackSourceIndexMissingError, whose message names packs.index. harness.yaml, the lock, the store and the rule files are unchanged.\n- A withdrawn entry raising SEPackSourceWithdrawnError with its reason, writing nothing.\n- An unsigned index raising SEPackSourceIndexUnsignedError, writing nothing.\n- The preview printing `source: ...`, `licence: Apache-2.0` and `homepage: ...` for a pack stating them, and `licence: not stated` for one that states none.\n- An update from a pack version with MIT to one with Apache-2.0 printing `licence changed: MIT -> Apache-2.0` before the question. A declined answer leaves every file unchanged.\n\nInterface (the tests and the code meet on it): hscaffold.module.rule.pack.install.install.RulePackInstall (existing; constructor unchanged)\n  ~ async add(self, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n      Calls self.source.preview(PackKind.RULE, source, version, indexes), with indexes = config.packs.index when config.packs is set, else []. A pack name resolves through packs.index. The PackSource errors propagate and nothing is written (no change to harness.yaml, the lock, the store or the rules):\n      - SEPackSourceIndexMissingError, naming packs.index and the URL form;\n      - SEPackSourceIndexNameError;\n      - SEPackSourceIndexUnsignedError;\n      - SEPackSourceWithdrawnError, with the reason.\n  ~ async update(self, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode: unchanged; calls self.source.preview(PackKind.RULE, current.source, version).\n  ~ _show(self, preview: PackPreview, rules: Sequence[RulePackRule], backlogs: Dict[str, int], added: int) -> None\n      - After the line \"Pack <name> <version>, signature <signature>.\", and before the rule lines, prints each line of preview.terms() as LineKind.INFORMATION: the source, the index when set, \"licence: <licence>\" or \"licence: not stated\", the homepage when set, and \"licence changed: <old> -> <new>\" when the licence changed.\n      - The existing single confirmation (QUESTION, --yes) then asks before anything is written.\n  The recorded RulePack keeps source=pin.source, the Git URL the name resolved to. The lock records licence and index through PackSource.install.\n\nWhat it uses:\n- PackPreview.terms() -> List[str] (hscaffold.model.extension.registry.source.preview.preview).\n- PacksConfig.index: List[PackIndexConfig] (hscaffold.model.core.config.harness.pack.config; PackIndexConfig has url and tag).\n- HarnessConfig.packs: Optional[PacksConfig].\n- The errors of hscaffold.extension.registry.source.exception.",
    "done_when": "`uv run ruff check tests/module/rule/pack/install` passes. `uv run pytest tests/module/rule/pack/install -n 2` keeps the existing tests passing, and the new ones fail only because the interface is not built yet.",
    "interface": "hscaffold.module.rule.pack.install.install.RulePackInstall (existing; constructor unchanged)\n  ~ async add(self, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n      Calls self.source.preview(PackKind.RULE, source, version, indexes), with indexes = config.packs.index when config.packs is set, else []. A pack name resolves through packs.index. The PackSource errors propagate and nothing is written (no change to harness.yaml, the lock, the store or the rules):\n      - SEPackSourceIndexMissingError, naming packs.index and the URL form;\n      - SEPackSourceIndexNameError;\n      - SEPackSourceIndexUnsignedError;\n      - SEPackSourceWithdrawnError, with the reason.\n  ~ async update(self, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode: unchanged; calls self.source.preview(PackKind.RULE, current.source, version).\n  ~ _show(self, preview: PackPreview, rules: Sequence[RulePackRule], backlogs: Dict[str, int], added: int) -> None\n      - After the line \"Pack <name> <version>, signature <signature>.\", and before the rule lines, prints each line of preview.terms() as LineKind.INFORMATION: the source, the index when set, \"licence: <licence>\" or \"licence: not stated\", the homepage when set, and \"licence changed: <old> -> <new>\" when the licence changed.\n      - The existing single confirmation (QUESTION, --yes) then asks before anything is written.\n  The recorded RulePack keeps source=pin.source, the Git URL the name resolved to. The lock records licence and index through PackSource.install.\n\nWhat it uses:\n- PackPreview.terms() -> List[str] (hscaffold.model.extension.registry.source.preview.preview).\n- PacksConfig.index: List[PackIndexConfig] (hscaffold.model.core.config.harness.pack.config; PackIndexConfig has url and tag).\n- HarnessConfig.packs: Optional[PacksConfig].\n- The errors of hscaffold.extension.registry.source.exception.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the licence lines in the workflow update preview",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/workflow/preview/test_preview.py"
    ],
    "brief": "Add to the existing `TestWorkflowUpdatePreview` the tests of the terms lines printed under each offered change, against the interface below. Leave the existing tests unchanged.\n\nThe folder tests/module/lifecycle/workflow/update/update/ is at the five-file limit, so the licence change of `workflow update` is tested here, through the preview of a `PackChange`.\n\nSpecifications:\n- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 6 and 7.\n- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).\n- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md).\n\nBuild `PackChange` objects whose `PackPreview` has:\n- a pin with licence `Apache-2.0` and a homepage;\n- a pin with no licence;\n- licence_changed True with previous_licence `MIT`.\n\nCheck the console output, captured as the existing tests capture it:\n- the change line, then `  source: ...`, `  licence: Apache-2.0` and `  homepage: ...`;\n- `  licence: not stated` for the pin with no licence;\n- `  licence changed: MIT -> Apache-2.0` for the change.\n\nNo mocks.\n\nInterface (the tests and the code meet on it): hscaffold.module.lifecycle.workflow.preview.preview.WorkflowUpdatePreview (existing; constructor and display(self, shown: WorkflowUpdatePlan) -> None unchanged)\n  ~ _show_changes(self, changes: List[PackChange]) -> None\n      After each change line (LineKind.RUNNING, unchanged), prints each line of change.preview.terms() as LineKind.INFORMATION, indented by two spaces:\n      - \"  source: <source>\";\n      - \"  index: <index>\", when set;\n      - \"  licence: <licence or not stated>\";\n      - \"  homepage: <homepage>\", when set;\n      - \"  licence changed: <old or not stated> -> <new or not stated>\", when change.preview.licence_changed.\n\nWhat it uses:\n- PackChange (hscaffold.model.module.lifecycle.workflow.change.change): preview: PackPreview, current: PackPin, differences: List[str].\n- PackPreview (hscaffold.model.extension.registry.source.preview.preview), with the new fields homepage: Optional[str] = None, previous_licence: Optional[str] = None, licence_changed: bool = False, and terms() -> List[str], which gives the lines above without the indent.\n- PackPin, with the new licence: Optional[str] = None and index: Optional[str] = None.",
    "done_when": "`uv run ruff check tests/module/lifecycle/workflow/preview/test_preview.py` passes. The existing tests pass, and the new ones fail only because `PackPreview.terms()` and the new lines do not exist yet.",
    "interface": "hscaffold.module.lifecycle.workflow.preview.preview.WorkflowUpdatePreview (existing; constructor and display(self, shown: WorkflowUpdatePlan) -> None unchanged)\n  ~ _show_changes(self, changes: List[PackChange]) -> None\n      After each change line (LineKind.RUNNING, unchanged), prints each line of change.preview.terms() as LineKind.INFORMATION, indented by two spaces:\n      - \"  source: <source>\";\n      - \"  index: <index>\", when set;\n      - \"  licence: <licence or not stated>\";\n      - \"  homepage: <homepage>\", when set;\n      - \"  licence changed: <old or not stated> -> <new or not stated>\", when change.preview.licence_changed.\n\nWhat it uses:\n- PackChange (hscaffold.model.module.lifecycle.workflow.change.change): preview: PackPreview, current: PackPin, differences: List[str].\n- PackPreview (hscaffold.model.extension.registry.source.preview.preview), with the new fields homepage: Optional[str] = None, previous_licence: Optional[str] = None, licence_changed: bool = False, and terms() -> List[str], which gives the lines above without the indent.\n- PackPin, with the new licence: Optional[str] = None and index: Optional[str] = None.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the doctor warning for a withdrawn pinned pack",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/doctor/withdrawal/conftest.py",
      "tests/module/lifecycle/doctor/withdrawal/test_withdrawal.py",
      "tests/module/lifecycle/doctor/withdrawal/test_section.py"
    ],
    "brief": "Write the tests of the new doctor check `PackWithdrawalCheck` in test_withdrawal.py (class `TestPackWithdrawalCheck`), and of its warnings in the Doctor report in test_section.py (class `TestWithdrawalSection`), against the interface below.\n\nThe folder tests/module/lifecycle/doctor/ is at the five-file limit, so these go in the new sub-folder withdrawal/, beside team/, which tests the Team section the same way.\n\nSpecifications:\n- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criterion 5: on a project that pinned a withdrawn entry, `hscaffold doctor` warns with the reason and changes nothing.\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project without packs.index gets today's report.\n\nIn conftest.py, write the Git signing setup as fixtures, as tests/extension/registry/source/conftest.py does (GIT_CONFIG_GLOBAL with an SSH allowed-signers file). Build the signed indexes with `tests.extension.registry.source.local_source.LocalSource`. Write a hscaffold.lock whose pin records `index: <url>@v1` with `PackLockFile().write`, and a harness.yaml with `packs.index`. For test_section.py, reuse the Doctor fixtures and helpers of tests/module/lifecycle/doctor/conftest.py and helpers.py, imported by full path; edit neither. Use asyncio.run and no mocks.\n\nCover:\n- A pinned pack whose entry is withdrawn: one WARN check with the pin's name as subject, the reason in the detail and section PROJECT_SCOPE.\n- No `packs` key, an empty index, or no pin with an index: [] and no Git run. Check that the index folder's repository is never cloned, for instance by pointing the url at a missing path.\n- An unsigned index, and an unreachable one: one WARN check with subject `packs.index`, never an exception.\n- The lock, the store and harness.yaml unchanged byte for byte after `checks`.\n- Doctor.diagnose on an installed project scope with a withdrawn pin: the warning in the \"Project scope (.)\" section of the printed report, and Diagnostic.warnings counting it.\n- Doctor on a project without packs.index printing what it printed before.\n\nInterface (the tests and the code meet on it): 1. hscaffold.module.lifecycle.doctor.withdrawal.withdrawal\n   class PackWithdrawalCheck\n     SUBJECT: ClassVar[str] = \"packs.index\"\n     __init__(self, root: Path, index: Optional[PackIndexFile] = None, lock: Optional[PackLockFile] = None, logger: Optional[Logger] = None) -> None\n       attributes: root, index (PackIndexFile(root) when None), lock (PackLockFile() when None), logger\n     async checks(self, config: HarnessConfig) -> List[DoctorCheck]\n       - Returns [] and runs no Git when config.packs is None, its index list is empty, or no pin of the lock (PackLockFile.read(root).packs) records an index.\n       - For each match of await self.index.withdrawn(pins, config.packs.index), one DoctorCheck(section=CheckSection.PROJECT_SCOPE, status=CheckStatus.WARN, subject=<pin name, match.entry.name>, detail=f\"withdrawn from the pack index {match.index}: {match.entry.withdrawn}\", fix=\"Remove the pack, or replace it with another one.\").\n       - An SEPackSourceError (a lock that cannot be read, or an index unreachable, unsigned or invalid) gives one DoctorCheck(section=CheckSection.PROJECT_SCOPE, status=CheckStatus.WARN, subject=SUBJECT, detail=error.cause, fix=error.action). It never raises.\n       - It writes nothing: the lock, the store and harness.yaml are unchanged.\n\n2. hscaffold.module.lifecycle.doctor.doctor.Doctor (existing)\n   ~ __init__(self, roots: ScopeRoots, engine_version: str, scope: Optional[AiToolScope] = None, drift_only: bool = False, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, git_host: bool = True, packs: Optional[PackSet] = None, withdrawals: Optional[PackWithdrawalCheck] = None, logger: Optional[Logger] = None) -> None\n       withdrawals is a new keyword, just before logger. Its default is PackWithdrawalCheck(roots.of(AiToolScope.PROJECT)), and it is kept in the attribute withdrawals.\n   ~ async diagnose(self) -> Diagnostic\n       When config is not None, drift_only is False and the project scope is installed, extends the checks with await self.withdrawals.checks(config). The warnings appear in the \"Project scope (.)\" section and count in Diagnostic.warnings. A project without packs.index gets today's report.\n\nWhat it uses:\n- DoctorCheck (hscaffold.model.module.lifecycle.doctor.check.check): section, status, subject, detail, fix.\n- CheckSection and CheckStatus (hscaffold.model.module.lifecycle.doctor.check.enums).\n- PackIndexFile.withdrawn(pins: Sequence[PackPin], indexes: Sequence[PackIndexConfig]) -> List[PackIndexMatch] (hscaffold.extension.registry.source.index.index). PackIndexMatch has entry: PackIndexEntry (whose withdrawn is the reason) and index: str (\"<url>@<tag>\").\n- PackLockFile.read(root: Path) -> PackLock (hscaffold.extension.registry.source.lock.lock).\n- SEPackSourceError (hscaffold.extension.registry.source.exception).\n- HarnessConfig.packs: Optional[PacksConfig], with index: List[PackIndexConfig] (url, tag).",
    "done_when": "`uv run ruff check tests/module/lifecycle/doctor/withdrawal` passes. `uv run pytest tests/module/lifecycle/doctor/withdrawal -n 2` fails only because `PackWithdrawalCheck` and the `withdrawals` argument of Doctor do not exist yet.",
    "interface": "1. hscaffold.module.lifecycle.doctor.withdrawal.withdrawal\n   class PackWithdrawalCheck\n     SUBJECT: ClassVar[str] = \"packs.index\"\n     __init__(self, root: Path, index: Optional[PackIndexFile] = None, lock: Optional[PackLockFile] = None, logger: Optional[Logger] = None) -> None\n       attributes: root, index (PackIndexFile(root) when None), lock (PackLockFile() when None), logger\n     async checks(self, config: HarnessConfig) -> List[DoctorCheck]\n       - Returns [] and runs no Git when config.packs is None, its index list is empty, or no pin of the lock (PackLockFile.read(root).packs) records an index.\n       - For each match of await self.index.withdrawn(pins, config.packs.index), one DoctorCheck(section=CheckSection.PROJECT_SCOPE, status=CheckStatus.WARN, subject=<pin name, match.entry.name>, detail=f\"withdrawn from the pack index {match.index}: {match.entry.withdrawn}\", fix=\"Remove the pack, or replace it with another one.\").\n       - An SEPackSourceError (a lock that cannot be read, or an index unreachable, unsigned or invalid) gives one DoctorCheck(section=CheckSection.PROJECT_SCOPE, status=CheckStatus.WARN, subject=SUBJECT, detail=error.cause, fix=error.action). It never raises.\n       - It writes nothing: the lock, the store and harness.yaml are unchanged.\n\n2. hscaffold.module.lifecycle.doctor.doctor.Doctor (existing)\n   ~ __init__(self, roots: ScopeRoots, engine_version: str, scope: Optional[AiToolScope] = None, drift_only: bool = False, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, git_host: bool = True, packs: Optional[PackSet] = None, withdrawals: Optional[PackWithdrawalCheck] = None, logger: Optional[Logger] = None) -> None\n       withdrawals is a new keyword, just before logger. Its default is PackWithdrawalCheck(roots.of(AiToolScope.PROJECT)), and it is kept in the attribute withdrawals.\n   ~ async diagnose(self) -> Diagnostic\n       When config is not None, drift_only is False and the project scope is installed, extends the checks with await self.withdrawals.checks(config). The warnings appear in the \"Project scope (.)\" section and count in Diagnostic.warnings. A project without packs.index gets today's report.\n\nWhat it uses:\n- DoctorCheck (hscaffold.model.module.lifecycle.doctor.check.check): section, status, subject, detail, fix.\n- CheckSection and CheckStatus (hscaffold.model.module.lifecycle.doctor.check.enums).\n- PackIndexFile.withdrawn(pins: Sequence[PackPin], indexes: Sequence[PackIndexConfig]) -> List[PackIndexMatch] (hscaffold.extension.registry.source.index.index). PackIndexMatch has entry: PackIndexEntry (whose withdrawn is the reason) and index: str (\"<url>@<tag>\").\n- PackLockFile.read(root: Path) -> PackLock (hscaffold.extension.registry.source.lock.lock).\n- SEPackSourceError (hscaffold.extension.registry.source.exception).\n- HarnessConfig.packs: Optional[PacksConfig], with index: List[PackIndexConfig] (url, tag).",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "The PackLicence and PackLink models",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/extension/registry/source/licence/__init__.py",
      "src/hscaffold/model/extension/registry/source/licence/licence.py",
      "src/hscaffold/model/extension/registry/source/licence/exception/__init__.py",
      "src/hscaffold/model/extension/registry/source/licence/exception/pack_licence_exceptions.py",
      "src/hscaffold/model/extension/registry/source/link/__init__.py",
      "src/hscaffold/model/extension/registry/source/link/link.py",
      "src/hscaffold/model/extension/registry/source/link/exception/__init__.py",
      "src/hscaffold/model/extension/registry/source/link/exception/pack_link_exceptions.py"
    ],
    "brief": "Create the models `PackLink` (an http(s) URL without a credential) and `PackLicence` (an SPDX identifier or expression, or `proprietary <URL>`), with their exceptions, exactly as the interface below says (items 1 and 2 only). Items 3 to 5 are another task's. Write the licence and link logic once: the manifest, the pin, the preview and the index entry call these models, as PackManifest calls `EngineRange`.\n\nSpecifications:\n- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criterion 6.\n- D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): the engine checks the form only and never enforces a licence.\n- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md).\n\nRules: AGENT.md, Models (D37). Models import only hscaffold.model and hscaffold.core.exception, and never log. Use `Field(description=...)` and `validate_<field>` with mode=\"before\" and no `@classmethod`. Use extra=\"forbid\" and frozen=True. Exceptions are grouped in `<model>_exceptions.py`, base first, re-exported in a sorted `__all__`. Messages: `Invalid <field>: {value!r}.` then `Must be ...`. Also follow the Google docstrings with Attributes, and the import groups. Model the files on src/hscaffold/model/extension/registry/source/range/.\n\nInterface (the tests and the code meet on it): All models are pydantic `BaseModel`s with `model_config = ConfigDict(extra=\"forbid\", frozen=True)`.\n- Every field has a `Field(description=...)` and a `@field_validator(mode=\"before\")` named `validate_<field>` (no `@classmethod`) that raises its own exception.\n- Each exception is built as `Exc(cause: str, action: str)`, as the existing `PackManifest` exceptions are.\n- Exceptions subclass `hscaffold.core.exception.SEInvalidModelException` and are imported from their exception package, whose `__init__.py` re-exports them in a sorted `__all__`.\n\n1. hscaffold.model.extension.registry.source.link.link\n   class PackLink(BaseModel)\n     SCHEMES: ClassVar[Tuple[str, ...]] = (\"http\", \"https\")\n     url: str  -- stripped. Refused with SEPackLinkInvalidUrl: a non-string, an empty string, any whitespace, a scheme outside SCHEMES, no host, a user name or a password.\n   hscaffold.model.extension.registry.source.link.exception (file pack_link_exceptions.py):\n     SEInvalidPackLinkException(SEInvalidModelException)\n     SEPackLinkInvalidUrl(SEInvalidPackLinkException)\n\n2. hscaffold.model.extension.registry.source.licence.licence\n   class PackLicence(BaseModel)\n     PROPRIETARY: ClassVar[str] = \"proprietary\"\n     NOT_STATED: ClassVar[str] = \"not stated\"\n     SPDX_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9][A-Za-z0-9.+-]*( (AND|OR|WITH) [A-Za-z0-9][A-Za-z0-9.+-]*)*$\"\n     text: str  -- stripped. Accepted:\n       - an SPDX identifier or expression matching SPDX_PATTERN whose lower-case form is not \"proprietary\" (Apache-2.0, MIT, \"MIT OR Apache-2.0\");\n       - \"proprietary <url>\" (one space), whose url PackLink accepts.\n       Refused with SEPackLicenceInvalidText: a non-string, empty text, \"proprietary\" without a URL, a proprietary URL PackLink refuses (raised from the PackLink error), \"not stated\", anything else.\n     @property terms -> Optional[str]: the URL of a proprietary licence, else None.\n   hscaffold.model.extension.registry.source.licence.exception (file pack_licence_exceptions.py):\n     SEInvalidPackLicenceException(SEInvalidModelException)\n     SEPackLicenceInvalidText(SEInvalidPackLicenceException)\n\n3. hscaffold.model.extension.registry.source.index.entry.entry\n   class PackIndexEntry(BaseModel)\n     NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n     CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]] = (\"http\", \"https\")\n     name: str  -- kebab-case, stripped, else SEPackIndexEntryInvalidName\n     kind: PackKind (hscaffold.model.extension.registry.source.enums)  -- a PackKind or its value, else SEPackIndexEntryInvalidKind\n     source: str  -- a Git URL or path: stripped, non-empty, no whitespace, no password and no user name on an http(s) URL (the rule of PackPin.source), else SEPackIndexEntryInvalidSource\n     owner: str  -- a non-empty stripped string, else SEPackIndexEntryInvalidOwner\n     licence: Optional[str] = None  -- None, else PackLicence(text=value).text, else SEPackIndexEntryInvalidLicence (raised from the PackLicence error)\n     homepage: Optional[str] = None  -- None, else PackLink(url=value).url, else SEPackIndexEntryInvalidHomepage\n     withdrawn: Optional[str] = None  -- the reason the entry was withdrawn: None, else a non-empty stripped string, else SEPackIndexEntryInvalidWithdrawn\n     @property is_withdrawn -> bool: withdrawn is not None\n   hscaffold.model.extension.registry.source.index.entry.exception (file pack_index_entry_exceptions.py):\n     SEInvalidPackIndexEntryException(SEInvalidModelException), then, sorted, its subclasses: SEPackIndexEntryInvalidHomepage, SEPackIndexEntryInvalidKind, SEPackIndexEntryInvalidLicence, SEPackIndexEntryInvalidName, SEPackIndexEntryInvalidOwner, SEPackIndexEntryInvalidSource, SEPackIndexEntryInvalidWithdrawn\n\n4. hscaffold.model.extension.registry.source.index.index\n   class PackIndex(BaseModel)\n     FILE_NAME: ClassVar[str] = \"hscaffold-index.yaml\"\n     packs: List[PackIndexEntry] = Field(default_factory=list)\n       - None becomes [];\n       - not a list or tuple: SEPackIndexInvalidPacks;\n       - mappings are validated as PackIndexEntry, whose exceptions propagate;\n       - two entries with one name: SEPackIndexDuplicateName;\n       - entries are kept in the order of the file.\n     find(self, name: str) -> Optional[PackIndexEntry]\n   hscaffold.model.extension.registry.source.index.exception (file pack_index_exceptions.py):\n     SEInvalidPackIndexException(SEInvalidModelException), SEPackIndexDuplicateName, SEPackIndexInvalidPacks\n\n5. hscaffold.model.extension.registry.source.index.match.match\n   class PackIndexMatch(BaseModel)\n     entry: PackIndexEntry  -- a PackIndexEntry or a mapping that validates as one, else SEPackIndexMatchInvalidEntry\n     index: str  -- the index and its tag, \"<url>@<tag>\": stripped, non-empty, no whitespace and holding \"@\", else SEPackIndexMatchInvalidIndex\n   hscaffold.model.extension.registry.source.index.match.exception (file pack_index_match_exceptions.py):\n     SEInvalidPackIndexMatchException(SEInvalidModelException), SEPackIndexMatchInvalidEntry, SEPackIndexMatchInvalidIndex",
    "done_when": "`uv run pytest tests/model/extension/registry/source/licence tests/model/extension/registry/source/link -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/extension/registry/source/licence src/hscaffold/model/extension/registry/source/link` passes.",
    "interface": "All models are pydantic `BaseModel`s with `model_config = ConfigDict(extra=\"forbid\", frozen=True)`.\n- Every field has a `Field(description=...)` and a `@field_validator(mode=\"before\")` named `validate_<field>` (no `@classmethod`) that raises its own exception.\n- Each exception is built as `Exc(cause: str, action: str)`, as the existing `PackManifest` exceptions are.\n- Exceptions subclass `hscaffold.core.exception.SEInvalidModelException` and are imported from their exception package, whose `__init__.py` re-exports them in a sorted `__all__`.\n\n1. hscaffold.model.extension.registry.source.link.link\n   class PackLink(BaseModel)\n     SCHEMES: ClassVar[Tuple[str, ...]] = (\"http\", \"https\")\n     url: str  -- stripped. Refused with SEPackLinkInvalidUrl: a non-string, an empty string, any whitespace, a scheme outside SCHEMES, no host, a user name or a password.\n   hscaffold.model.extension.registry.source.link.exception (file pack_link_exceptions.py):\n     SEInvalidPackLinkException(SEInvalidModelException)\n     SEPackLinkInvalidUrl(SEInvalidPackLinkException)\n\n2. hscaffold.model.extension.registry.source.licence.licence\n   class PackLicence(BaseModel)\n     PROPRIETARY: ClassVar[str] = \"proprietary\"\n     NOT_STATED: ClassVar[str] = \"not stated\"\n     SPDX_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9][A-Za-z0-9.+-]*( (AND|OR|WITH) [A-Za-z0-9][A-Za-z0-9.+-]*)*$\"\n     text: str  -- stripped. Accepted:\n       - an SPDX identifier or expression matching SPDX_PATTERN whose lower-case form is not \"proprietary\" (Apache-2.0, MIT, \"MIT OR Apache-2.0\");\n       - \"proprietary <url>\" (one space), whose url PackLink accepts.\n       Refused with SEPackLicenceInvalidText: a non-string, empty text, \"proprietary\" without a URL, a proprietary URL PackLink refuses (raised from the PackLink error), \"not stated\", anything else.\n     @property terms -> Optional[str]: the URL of a proprietary licence, else None.\n   hscaffold.model.extension.registry.source.licence.exception (file pack_licence_exceptions.py):\n     SEInvalidPackLicenceException(SEInvalidModelException)\n     SEPackLicenceInvalidText(SEInvalidPackLicenceException)\n\n3. hscaffold.model.extension.registry.source.index.entry.entry\n   class PackIndexEntry(BaseModel)\n     NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n     CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]] = (\"http\", \"https\")\n     name: str  -- kebab-case, stripped, else SEPackIndexEntryInvalidName\n     kind: PackKind (hscaffold.model.extension.registry.source.enums)  -- a PackKind or its value, else SEPackIndexEntryInvalidKind\n     source: str  -- a Git URL or path: stripped, non-empty, no whitespace, no password and no user name on an http(s) URL (the rule of PackPin.source), else SEPackIndexEntryInvalidSource\n     owner: str  -- a non-empty stripped string, else SEPackIndexEntryInvalidOwner\n     licence: Optional[str] = None  -- None, else PackLicence(text=value).text, else SEPackIndexEntryInvalidLicence (raised from the PackLicence error)\n     homepage: Optional[str] = None  -- None, else PackLink(url=value).url, else SEPackIndexEntryInvalidHomepage\n     withdrawn: Optional[str] = None  -- the reason the entry was withdrawn: None, else a non-empty stripped string, else SEPackIndexEntryInvalidWithdrawn\n     @property is_withdrawn -> bool: withdrawn is not None\n   hscaffold.model.extension.registry.source.index.entry.exception (file pack_index_entry_exceptions.py):\n     SEInvalidPackIndexEntryException(SEInvalidModelException), then, sorted, its subclasses: SEPackIndexEntryInvalidHomepage, SEPackIndexEntryInvalidKind, SEPackIndexEntryInvalidLicence, SEPackIndexEntryInvalidName, SEPackIndexEntryInvalidOwner, SEPackIndexEntryInvalidSource, SEPackIndexEntryInvalidWithdrawn\n\n4. hscaffold.model.extension.registry.source.index.index\n   class PackIndex(BaseModel)\n     FILE_NAME: ClassVar[str] = \"hscaffold-index.yaml\"\n     packs: List[PackIndexEntry] = Field(default_factory=list)\n       - None becomes [];\n       - not a list or tuple: SEPackIndexInvalidPacks;\n       - mappings are validated as PackIndexEntry, whose exceptions propagate;\n       - two entries with one name: SEPackIndexDuplicateName;\n       - entries are kept in the order of the file.\n     find(self, name: str) -> Optional[PackIndexEntry]\n   hscaffold.model.extension.registry.source.index.exception (file pack_index_exceptions.py):\n     SEInvalidPackIndexException(SEInvalidModelException), SEPackIndexDuplicateName, SEPackIndexInvalidPacks\n\n5. hscaffold.model.extension.registry.source.index.match.match\n   class PackIndexMatch(BaseModel)\n     entry: PackIndexEntry  -- a PackIndexEntry or a mapping that validates as one, else SEPackIndexMatchInvalidEntry\n     index: str  -- the index and its tag, \"<url>@<tag>\": stripped, non-empty, no whitespace and holding \"@\", else SEPackIndexMatchInvalidIndex\n   hscaffold.model.extension.registry.source.index.match.exception (file pack_index_match_exceptions.py):\n     SEInvalidPackIndexMatchException(SEInvalidModelException), SEPackIndexMatchInvalidEntry, SEPackIndexMatchInvalidIndex",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "The packs.index section of harness.yaml",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/model/core/config/harness/pack/__init__.py",
      "src/hscaffold/model/core/config/harness/pack/config.py",
      "src/hscaffold/model/core/config/harness/pack/exception/__init__.py",
      "src/hscaffold/model/core/config/harness/pack/exception/packs_config_exceptions.py",
      "src/hscaffold/model/core/config/harness/pack/index/__init__.py",
      "src/hscaffold/model/core/config/harness/pack/index/index.py",
      "src/hscaffold/model/core/config/harness/pack/index/exception/__init__.py",
      "src/hscaffold/model/core/config/harness/pack/index/exception/pack_index_config_exceptions.py",
      "src/hscaffold/model/core/config/harness/config/config.py"
    ],
    "brief": "Add the `packs` section of harness.yaml with its key `index`, a list of `{url, tag}` mappings read in order, and the optional field `packs` of `HarnessConfig`, exactly as the interface below says. TICKET.md's assumption puts them under model/core/config/harness/. Write them like `BoardConfig` (src/hscaffold/model/core/config/board/): `HarnessSection` subclasses with kebab-case keys and their grouped exceptions. A harness.yaml without `packs` must validate and dump exactly as today (D47, criterion 12).\n\nSpecifications:\n- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1 and 2.\n- I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): `packs` and `packs.index`.\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nRules: AGENT.md, Models (D37), Data names (D38: kebab-case keys), the exception and docstring rules. Add `packs` to the Attributes docstring of HarnessConfig.\n\nInterface (the tests and the code meet on it): 1. hscaffold.model.core.config.harness.pack.index.index\n   class PackIndexConfig(HarnessSection)  (hscaffold.model.core.config.harness_section.HarnessSection: keys are kebab-case; unknown keys raise SEHarnessConfigUnknownKey, missing required keys SEHarnessConfigMissingKey, credential keys SEHarnessConfigCredential)\n     SECTION: ClassVar[str] = \"packs.index\"\n     url: str  -- required: the Git URL or path of the index repository. Stripped, non-empty, no whitespace, no password and no user name on an http(s) URL; else SEPackIndexConfigInvalidUrl.\n     tag: str  -- required: the pinned tag. Stripped, non-empty, no whitespace; else SEPackIndexConfigInvalidTag.\n     @property reference -> str: f\"{url}@{tag}\"\n   hscaffold.model.core.config.harness.pack.index.exception (file pack_index_config_exceptions.py): SEInvalidPackIndexConfigException(SEInvalidModelException of hscaffold.core.exception.base_exceptions), SEPackIndexConfigInvalidTag, SEPackIndexConfigInvalidUrl\n\n2. hscaffold.model.core.config.harness.pack.config\n   class PacksConfig(HarnessSection)\n     SECTION: ClassVar[str] = \"packs\"\n     index: List[PackIndexConfig] = Field(default_factory=list)\n       - None becomes [];\n       - not a list: SEPacksConfigInvalidIndex;\n       - items are mappings validated as PackIndexConfig;\n       - one url listed twice: SEPacksConfigInvalidIndex;\n       - the order is kept, since it is the resolution order.\n   hscaffold.model.core.config.harness.pack.exception (file packs_config_exceptions.py): SEInvalidPacksConfigException(SEInvalidModelException), SEPacksConfigInvalidIndex\n\n3. hscaffold.model.core.config.harness.config.config.HarnessConfig (existing)\n   + packs: Optional[PacksConfig] = None (key `packs`), with validate_packs(cls, value: JsonValue) -> Union[JsonValue, PacksConfig]: None stays None, else the value, left to PacksConfig.\n   A harness.yaml without `packs` validates and dumps exactly as before.\n\nEach validator is `@field_validator(mode=\"before\")`, named `validate_<field>` with no `@classmethod`, and raises `Exc(cause, action)`. Each exception package re-exports its exceptions in a sorted `__all__`.",
    "done_when": "`uv run pytest tests/model/core/config -n 2` passes. `uv run pytest tests/core/config -n 2` passes unchanged. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/core/config/harness` passes.",
    "interface": "1. hscaffold.model.core.config.harness.pack.index.index\n   class PackIndexConfig(HarnessSection)  (hscaffold.model.core.config.harness_section.HarnessSection: keys are kebab-case; unknown keys raise SEHarnessConfigUnknownKey, missing required keys SEHarnessConfigMissingKey, credential keys SEHarnessConfigCredential)\n     SECTION: ClassVar[str] = \"packs.index\"\n     url: str  -- required: the Git URL or path of the index repository. Stripped, non-empty, no whitespace, no password and no user name on an http(s) URL; else SEPackIndexConfigInvalidUrl.\n     tag: str  -- required: the pinned tag. Stripped, non-empty, no whitespace; else SEPackIndexConfigInvalidTag.\n     @property reference -> str: f\"{url}@{tag}\"\n   hscaffold.model.core.config.harness.pack.index.exception (file pack_index_config_exceptions.py): SEInvalidPackIndexConfigException(SEInvalidModelException of hscaffold.core.exception.base_exceptions), SEPackIndexConfigInvalidTag, SEPackIndexConfigInvalidUrl\n\n2. hscaffold.model.core.config.harness.pack.config\n   class PacksConfig(HarnessSection)\n     SECTION: ClassVar[str] = \"packs\"\n     index: List[PackIndexConfig] = Field(default_factory=list)\n       - None becomes [];\n       - not a list: SEPacksConfigInvalidIndex;\n       - items are mappings validated as PackIndexConfig;\n       - one url listed twice: SEPacksConfigInvalidIndex;\n       - the order is kept, since it is the resolution order.\n   hscaffold.model.core.config.harness.pack.exception (file packs_config_exceptions.py): SEInvalidPacksConfigException(SEInvalidModelException), SEPacksConfigInvalidIndex\n\n3. hscaffold.model.core.config.harness.config.config.HarnessConfig (existing)\n   + packs: Optional[PacksConfig] = None (key `packs`), with validate_packs(cls, value: JsonValue) -> Union[JsonValue, PacksConfig]: None stays None, else the value, left to PacksConfig.\n   A harness.yaml without `packs` validates and dumps exactly as before.\n\nEach validator is `@field_validator(mode=\"before\")`, named `validate_<field>` with no `@classmethod`, and raises `Exc(cause, action)`. Each exception package re-exports its exceptions in a sorted `__all__`.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "The pack index models: PackIndexEntry, PackIndex and PackIndexMatch",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K09"
    ],
    "files": [
      "src/hscaffold/model/extension/registry/source/index/__init__.py",
      "src/hscaffold/model/extension/registry/source/index/index.py",
      "src/hscaffold/model/extension/registry/source/index/exception/__init__.py",
      "src/hscaffold/model/extension/registry/source/index/exception/pack_index_exceptions.py",
      "src/hscaffold/model/extension/registry/source/index/entry/__init__.py",
      "src/hscaffold/model/extension/registry/source/index/entry/entry.py",
      "src/hscaffold/model/extension/registry/source/index/entry/exception/__init__.py",
      "src/hscaffold/model/extension/registry/source/index/entry/exception/pack_index_entry_exceptions.py",
      "src/hscaffold/model/extension/registry/source/index/match/__init__.py",
      "src/hscaffold/model/extension/registry/source/index/match/match.py",
      "src/hscaffold/model/extension/registry/source/index/match/exception/__init__.py",
      "src/hscaffold/model/extension/registry/source/index/match/exception/pack_index_match_exceptions.py"
    ],
    "brief": "Create the models of a pack index: `PackIndexEntry`, `PackIndex` (the content of `hscaffold-index.yaml`) and `PackIndexMatch` (an entry with the `<url>@<tag>` of the index it was found in), with their exceptions, exactly as items 3 to 5 of the interface below say. `PackLicence` and `PackLink` (items 1 and 2) already exist: call them for `licence` and `homepage`, raising the entry's own exception from theirs. Write the source rule as PackPin.source writes it (src/hscaffold/model/extension/registry/source/pin/pin.py).\n\nSpecifications:\n- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 3, 4 and 5: each entry holds a kebab-case name unique in the index, kind, source, owner, and optionally licence, homepage and withdrawn with a reason. The engine never writes an index.\n- D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).\n\nRules: AGENT.md, Models (D37). Never log, extra=\"forbid\", frozen=True, a validator per field raising its own exception, grouped exceptions re-exported in a sorted `__all__`, Google docstrings, no `@classmethod`, import groups.\n\nInterface (the tests and the code meet on it): All models are pydantic `BaseModel`s with `model_config = ConfigDict(extra=\"forbid\", frozen=True)`.\n- Every field has a `Field(description=...)` and a `@field_validator(mode=\"before\")` named `validate_<field>` (no `@classmethod`) that raises its own exception.\n- Each exception is built as `Exc(cause: str, action: str)`, as the existing `PackManifest` exceptions are.\n- Exceptions subclass `hscaffold.core.exception.SEInvalidModelException` and are imported from their exception package, whose `__init__.py` re-exports them in a sorted `__all__`.\n\n1. hscaffold.model.extension.registry.source.link.link\n   class PackLink(BaseModel)\n     SCHEMES: ClassVar[Tuple[str, ...]] = (\"http\", \"https\")\n     url: str  -- stripped. Refused with SEPackLinkInvalidUrl: a non-string, an empty string, any whitespace, a scheme outside SCHEMES, no host, a user name or a password.\n   hscaffold.model.extension.registry.source.link.exception (file pack_link_exceptions.py):\n     SEInvalidPackLinkException(SEInvalidModelException)\n     SEPackLinkInvalidUrl(SEInvalidPackLinkException)\n\n2. hscaffold.model.extension.registry.source.licence.licence\n   class PackLicence(BaseModel)\n     PROPRIETARY: ClassVar[str] = \"proprietary\"\n     NOT_STATED: ClassVar[str] = \"not stated\"\n     SPDX_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9][A-Za-z0-9.+-]*( (AND|OR|WITH) [A-Za-z0-9][A-Za-z0-9.+-]*)*$\"\n     text: str  -- stripped. Accepted:\n       - an SPDX identifier or expression matching SPDX_PATTERN whose lower-case form is not \"proprietary\" (Apache-2.0, MIT, \"MIT OR Apache-2.0\");\n       - \"proprietary <url>\" (one space), whose url PackLink accepts.\n       Refused with SEPackLicenceInvalidText: a non-string, empty text, \"proprietary\" without a URL, a proprietary URL PackLink refuses (raised from the PackLink error), \"not stated\", anything else.\n     @property terms -> Optional[str]: the URL of a proprietary licence, else None.\n   hscaffold.model.extension.registry.source.licence.exception (file pack_licence_exceptions.py):\n     SEInvalidPackLicenceException(SEInvalidModelException)\n     SEPackLicenceInvalidText(SEInvalidPackLicenceException)\n\n3. hscaffold.model.extension.registry.source.index.entry.entry\n   class PackIndexEntry(BaseModel)\n     NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n     CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]] = (\"http\", \"https\")\n     name: str  -- kebab-case, stripped, else SEPackIndexEntryInvalidName\n     kind: PackKind (hscaffold.model.extension.registry.source.enums)  -- a PackKind or its value, else SEPackIndexEntryInvalidKind\n     source: str  -- a Git URL or path: stripped, non-empty, no whitespace, no password and no user name on an http(s) URL (the rule of PackPin.source), else SEPackIndexEntryInvalidSource\n     owner: str  -- a non-empty stripped string, else SEPackIndexEntryInvalidOwner\n     licence: Optional[str] = None  -- None, else PackLicence(text=value).text, else SEPackIndexEntryInvalidLicence (raised from the PackLicence error)\n     homepage: Optional[str] = None  -- None, else PackLink(url=value).url, else SEPackIndexEntryInvalidHomepage\n     withdrawn: Optional[str] = None  -- the reason the entry was withdrawn: None, else a non-empty stripped string, else SEPackIndexEntryInvalidWithdrawn\n     @property is_withdrawn -> bool: withdrawn is not None\n   hscaffold.model.extension.registry.source.index.entry.exception (file pack_index_entry_exceptions.py):\n     SEInvalidPackIndexEntryException(SEInvalidModelException), then, sorted, its subclasses: SEPackIndexEntryInvalidHomepage, SEPackIndexEntryInvalidKind, SEPackIndexEntryInvalidLicence, SEPackIndexEntryInvalidName, SEPackIndexEntryInvalidOwner, SEPackIndexEntryInvalidSource, SEPackIndexEntryInvalidWithdrawn\n\n4. hscaffold.model.extension.registry.source.index.index\n   class PackIndex(BaseModel)\n     FILE_NAME: ClassVar[str] = \"hscaffold-index.yaml\"\n     packs: List[PackIndexEntry] = Field(default_factory=list)\n       - None becomes [];\n       - not a list or tuple: SEPackIndexInvalidPacks;\n       - mappings are validated as PackIndexEntry, whose exceptions propagate;\n       - two entries with one name: SEPackIndexDuplicateName;\n       - entries are kept in the order of the file.\n     find(self, name: str) -> Optional[PackIndexEntry]\n   hscaffold.model.extension.registry.source.index.exception (file pack_index_exceptions.py):\n     SEInvalidPackIndexException(SEInvalidModelException), SEPackIndexDuplicateName, SEPackIndexInvalidPacks\n\n5. hscaffold.model.extension.registry.source.index.match.match\n   class PackIndexMatch(BaseModel)\n     entry: PackIndexEntry  -- a PackIndexEntry or a mapping that validates as one, else SEPackIndexMatchInvalidEntry\n     index: str  -- the index and its tag, \"<url>@<tag>\": stripped, non-empty, no whitespace and holding \"@\", else SEPackIndexMatchInvalidIndex\n   hscaffold.model.extension.registry.source.index.match.exception (file pack_index_match_exceptions.py):\n     SEInvalidPackIndexMatchException(SEInvalidModelException), SEPackIndexMatchInvalidEntry, SEPackIndexMatchInvalidIndex",
    "done_when": "`uv run pytest tests/model/extension/registry/source/index -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/extension/registry/source/index` passes.",
    "interface": "All models are pydantic `BaseModel`s with `model_config = ConfigDict(extra=\"forbid\", frozen=True)`.\n- Every field has a `Field(description=...)` and a `@field_validator(mode=\"before\")` named `validate_<field>` (no `@classmethod`) that raises its own exception.\n- Each exception is built as `Exc(cause: str, action: str)`, as the existing `PackManifest` exceptions are.\n- Exceptions subclass `hscaffold.core.exception.SEInvalidModelException` and are imported from their exception package, whose `__init__.py` re-exports them in a sorted `__all__`.\n\n1. hscaffold.model.extension.registry.source.link.link\n   class PackLink(BaseModel)\n     SCHEMES: ClassVar[Tuple[str, ...]] = (\"http\", \"https\")\n     url: str  -- stripped. Refused with SEPackLinkInvalidUrl: a non-string, an empty string, any whitespace, a scheme outside SCHEMES, no host, a user name or a password.\n   hscaffold.model.extension.registry.source.link.exception (file pack_link_exceptions.py):\n     SEInvalidPackLinkException(SEInvalidModelException)\n     SEPackLinkInvalidUrl(SEInvalidPackLinkException)\n\n2. hscaffold.model.extension.registry.source.licence.licence\n   class PackLicence(BaseModel)\n     PROPRIETARY: ClassVar[str] = \"proprietary\"\n     NOT_STATED: ClassVar[str] = \"not stated\"\n     SPDX_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9][A-Za-z0-9.+-]*( (AND|OR|WITH) [A-Za-z0-9][A-Za-z0-9.+-]*)*$\"\n     text: str  -- stripped. Accepted:\n       - an SPDX identifier or expression matching SPDX_PATTERN whose lower-case form is not \"proprietary\" (Apache-2.0, MIT, \"MIT OR Apache-2.0\");\n       - \"proprietary <url>\" (one space), whose url PackLink accepts.\n       Refused with SEPackLicenceInvalidText: a non-string, empty text, \"proprietary\" without a URL, a proprietary URL PackLink refuses (raised from the PackLink error), \"not stated\", anything else.\n     @property terms -> Optional[str]: the URL of a proprietary licence, else None.\n   hscaffold.model.extension.registry.source.licence.exception (file pack_licence_exceptions.py):\n     SEInvalidPackLicenceException(SEInvalidModelException)\n     SEPackLicenceInvalidText(SEInvalidPackLicenceException)\n\n3. hscaffold.model.extension.registry.source.index.entry.entry\n   class PackIndexEntry(BaseModel)\n     NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n     CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]] = (\"http\", \"https\")\n     name: str  -- kebab-case, stripped, else SEPackIndexEntryInvalidName\n     kind: PackKind (hscaffold.model.extension.registry.source.enums)  -- a PackKind or its value, else SEPackIndexEntryInvalidKind\n     source: str  -- a Git URL or path: stripped, non-empty, no whitespace, no password and no user name on an http(s) URL (the rule of PackPin.source), else SEPackIndexEntryInvalidSource\n     owner: str  -- a non-empty stripped string, else SEPackIndexEntryInvalidOwner\n     licence: Optional[str] = None  -- None, else PackLicence(text=value).text, else SEPackIndexEntryInvalidLicence (raised from the PackLicence error)\n     homepage: Optional[str] = None  -- None, else PackLink(url=value).url, else SEPackIndexEntryInvalidHomepage\n     withdrawn: Optional[str] = None  -- the reason the entry was withdrawn: None, else a non-empty stripped string, else SEPackIndexEntryInvalidWithdrawn\n     @property is_withdrawn -> bool: withdrawn is not None\n   hscaffold.model.extension.registry.source.index.entry.exception (file pack_index_entry_exceptions.py):\n     SEInvalidPackIndexEntryException(SEInvalidModelException), then, sorted, its subclasses: SEPackIndexEntryInvalidHomepage, SEPackIndexEntryInvalidKind, SEPackIndexEntryInvalidLicence, SEPackIndexEntryInvalidName, SEPackIndexEntryInvalidOwner, SEPackIndexEntryInvalidSource, SEPackIndexEntryInvalidWithdrawn\n\n4. hscaffold.model.extension.registry.source.index.index\n   class PackIndex(BaseModel)\n     FILE_NAME: ClassVar[str] = \"hscaffold-index.yaml\"\n     packs: List[PackIndexEntry] = Field(default_factory=list)\n       - None becomes [];\n       - not a list or tuple: SEPackIndexInvalidPacks;\n       - mappings are validated as PackIndexEntry, whose exceptions propagate;\n       - two entries with one name: SEPackIndexDuplicateName;\n       - entries are kept in the order of the file.\n     find(self, name: str) -> Optional[PackIndexEntry]\n   hscaffold.model.extension.registry.source.index.exception (file pack_index_exceptions.py):\n     SEInvalidPackIndexException(SEInvalidModelException), SEPackIndexDuplicateName, SEPackIndexInvalidPacks\n\n5. hscaffold.model.extension.registry.source.index.match.match\n   class PackIndexMatch(BaseModel)\n     entry: PackIndexEntry  -- a PackIndexEntry or a mapping that validates as one, else SEPackIndexMatchInvalidEntry\n     index: str  -- the index and its tag, \"<url>@<tag>\": stripped, non-empty, no whitespace and holding \"@\", else SEPackIndexMatchInvalidIndex\n   hscaffold.model.extension.registry.source.index.match.exception (file pack_index_match_exceptions.py):\n     SEInvalidPackIndexMatchException(SEInvalidModelException), SEPackIndexMatchInvalidEntry, SEPackIndexMatchInvalidIndex",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "Licence, homepage and index fields of PackManifest, PackPin and PackPreview",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09"
    ],
    "files": [
      "src/hscaffold/model/extension/registry/source/manifest/manifest.py",
      "src/hscaffold/model/extension/registry/source/manifest/exception/__init__.py",
      "src/hscaffold/model/extension/registry/source/manifest/exception/pack_manifest_exceptions.py",
      "src/hscaffold/model/extension/registry/source/pin/pin.py",
      "src/hscaffold/model/extension/registry/source/pin/exception/__init__.py",
      "src/hscaffold/model/extension/registry/source/pin/exception/pack_pin_exceptions.py",
      "src/hscaffold/model/extension/registry/source/preview/preview.py",
      "src/hscaffold/model/extension/registry/source/preview/exception/__init__.py",
      "src/hscaffold/model/extension/registry/source/preview/exception/pack_preview_exceptions.py"
    ],
    "brief": "Add these optional fields, their validators and their exceptions, exactly as the interface below says:\n- `licence` and `homepage` to `PackManifest`;\n- `licence` and `index` to `PackPin`;\n- `homepage`, `previous_licence`, `licence_changed` and `terms()` to `PackPreview`.\n\nThe licence and homepage rules call the existing `PackLicence` and `PackLink` models, as PackManifest calls `EngineRange`, raising the model's own exception from theirs. Change no existing field, default or exception. A lock, manifest or preview written before this ticket must read and dump unchanged (D47). The lock writer already drops None fields.\n\nSpecifications:\n- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1, 6 and 7.\n- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md): `licence` (or `not stated`) and `index` (`https://example.org/packs-index@2026.12`).\n- D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nRules: AGENT.md, Models (D37). A validator per field raising its own exception, exceptions sorted after the base and re-exported in a sorted `__all__`, the Attributes docstrings listing the new fields and constants, no logging.\n\nInterface (the tests and the code meet on it): The existing models of hscaffold.model.extension.registry.source gain optional fields. Every existing field, default and exception is unchanged, so an existing pin, manifest or preview validates and dumps as before (D47).\n\nThey use two new models:\n- PackLicence (hscaffold.model.extension.registry.source.licence.licence): text: str, ClassVar NOT_STATED = \"not stated\"; raises SEPackLicenceInvalidText; accepts an SPDX identifier or expression, or \"proprietary <http(s) url>\".\n- PackLink (hscaffold.model.extension.registry.source.link.link): url: str, an http(s) URL without a credential; raises SEPackLinkInvalidUrl.\n\nEach new validator is `@field_validator(mode=\"before\")`, named `validate_<field>` with no `@classmethod`, and raises `Exc(cause, action)`. The new exceptions are added to the model's grouped exceptions file, after its base class and sorted, and re-exported in the sorted `__all__` of its exception package.\n\n1. hscaffold.model.extension.registry.source.manifest.manifest.PackManifest\n   + licence: Optional[str] = None  -- None stays None, else PackLicence(text=value).text, else SEPackManifestInvalidLicence (raised from the PackLicence error)\n   + homepage: Optional[str] = None  -- None stays None, else PackLink(url=value).url, else SEPackManifestInvalidHomepage\n   hscaffold.model.extension.registry.source.manifest.exception adds SEPackManifestInvalidHomepage(SEInvalidPackManifestException) and SEPackManifestInvalidLicence(SEInvalidPackManifestException).\n\n2. hscaffold.model.extension.registry.source.pin.pin.PackPin\n   + licence: Optional[str] = None  -- None, PackLicence.NOT_STATED or PackLicence(text=value).text, else SEPackPinInvalidLicence\n   + index: Optional[str] = None  -- the pack index and its tag the name was resolved through, \"<url>@<tag>\". None, else stripped, non-empty, no whitespace, holding \"@\", with no password and no user name on an http(s) URL; else SEPackPinInvalidIndex.\n   hscaffold.model.extension.registry.source.pin.exception adds SEPackPinInvalidIndex(SEInvalidPackPinException) and SEPackPinInvalidLicence(SEInvalidPackPinException).\n   The lock is rendered with exclude_none, so both keys are left out when they are None.\n\n3. hscaffold.model.extension.registry.source.preview.preview.PackPreview\n   + NOT_STATED: ClassVar[str] = \"not stated\"\n   + homepage: Optional[str] = None  -- None, else PackLink(url=value).url, else SEPackPreviewInvalidHomepage\n   + previous_licence: Optional[str] = None  -- the licence of the pin in force, set when the licence changed: None, PackLicence.NOT_STATED or a PackLicence text, else SEPackPreviewInvalidPreviousLicence\n   + licence_changed: bool = False  -- None becomes False; anything but a bool: SEPackPreviewInvalidLicenceChanged\n   + terms(self) -> List[str]: the lines, in this order:\n     - \"source: <pin.source>\";\n     - \"index: <pin.index>\", only when pin.index is set;\n     - \"licence: <pin.licence or 'not stated'>\";\n     - \"homepage: <homepage>\", only when homepage is set;\n     - \"licence changed: <previous_licence or 'not stated'> -> <pin.licence or 'not stated'>\", only when licence_changed.\n   hscaffold.model.extension.registry.source.preview.exception adds SEPackPreviewInvalidHomepage, SEPackPreviewInvalidLicenceChanged and SEPackPreviewInvalidPreviousLicence, each a subclass of SEInvalidPackPreviewException.",
    "done_when": "`uv run pytest tests/model/extension/registry/source -n 2` passes. `uv run pytest tests/extension/registry -n 2` still passes for the tests that existed before. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/extension/registry/source` passes.",
    "interface": "The existing models of hscaffold.model.extension.registry.source gain optional fields. Every existing field, default and exception is unchanged, so an existing pin, manifest or preview validates and dumps as before (D47).\n\nThey use two new models:\n- PackLicence (hscaffold.model.extension.registry.source.licence.licence): text: str, ClassVar NOT_STATED = \"not stated\"; raises SEPackLicenceInvalidText; accepts an SPDX identifier or expression, or \"proprietary <http(s) url>\".\n- PackLink (hscaffold.model.extension.registry.source.link.link): url: str, an http(s) URL without a credential; raises SEPackLinkInvalidUrl.\n\nEach new validator is `@field_validator(mode=\"before\")`, named `validate_<field>` with no `@classmethod`, and raises `Exc(cause, action)`. The new exceptions are added to the model's grouped exceptions file, after its base class and sorted, and re-exported in the sorted `__all__` of its exception package.\n\n1. hscaffold.model.extension.registry.source.manifest.manifest.PackManifest\n   + licence: Optional[str] = None  -- None stays None, else PackLicence(text=value).text, else SEPackManifestInvalidLicence (raised from the PackLicence error)\n   + homepage: Optional[str] = None  -- None stays None, else PackLink(url=value).url, else SEPackManifestInvalidHomepage\n   hscaffold.model.extension.registry.source.manifest.exception adds SEPackManifestInvalidHomepage(SEInvalidPackManifestException) and SEPackManifestInvalidLicence(SEInvalidPackManifestException).\n\n2. hscaffold.model.extension.registry.source.pin.pin.PackPin\n   + licence: Optional[str] = None  -- None, PackLicence.NOT_STATED or PackLicence(text=value).text, else SEPackPinInvalidLicence\n   + index: Optional[str] = None  -- the pack index and its tag the name was resolved through, \"<url>@<tag>\". None, else stripped, non-empty, no whitespace, holding \"@\", with no password and no user name on an http(s) URL; else SEPackPinInvalidIndex.\n   hscaffold.model.extension.registry.source.pin.exception adds SEPackPinInvalidIndex(SEInvalidPackPinException) and SEPackPinInvalidLicence(SEInvalidPackPinException).\n   The lock is rendered with exclude_none, so both keys are left out when they are None.\n\n3. hscaffold.model.extension.registry.source.preview.preview.PackPreview\n   + NOT_STATED: ClassVar[str] = \"not stated\"\n   + homepage: Optional[str] = None  -- None, else PackLink(url=value).url, else SEPackPreviewInvalidHomepage\n   + previous_licence: Optional[str] = None  -- the licence of the pin in force, set when the licence changed: None, PackLicence.NOT_STATED or a PackLicence text, else SEPackPreviewInvalidPreviousLicence\n   + licence_changed: bool = False  -- None becomes False; anything but a bool: SEPackPreviewInvalidLicenceChanged\n   + terms(self) -> List[str]: the lines, in this order:\n     - \"source: <pin.source>\";\n     - \"index: <pin.index>\", only when pin.index is set;\n     - \"licence: <pin.licence or 'not stated'>\";\n     - \"homepage: <homepage>\", only when homepage is set;\n     - \"licence changed: <previous_licence or 'not stated'> -> <pin.licence or 'not stated'>\", only when licence_changed.\n   hscaffold.model.extension.registry.source.preview.exception adds SEPackPreviewInvalidHomepage, SEPackPreviewInvalidLicenceChanged and SEPackPreviewInvalidPreviousLicence, each a subclass of SEInvalidPackPreviewException.",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "PackIndexFile: read a signed pack index and resolve a name",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K10",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/extension/registry/source/index/__init__.py",
      "src/hscaffold/extension/registry/source/index/index.py",
      "src/hscaffold/extension/registry/source/exception/__init__.py",
      "src/hscaffold/extension/registry/source/exception/pack_source_errors.py"
    ],
    "brief": "Create `PackIndexFile`, which reads a pack index from its Git repository at the tag pinned in `packs.index`, refuses an index whose tag is unsigned or does not verify, resolves a pack name through the indexes in order, and lists the pinned packs whose entry is now withdrawn. Also add the five new pack source errors. Follow the interface below exactly.\n\nReuse what exists:\n- `PackRepository.clone` and `signature_of` for Git, with the person's own Git configuration and credentials (criterion 10);\n- `FileTree.discard` or `remove` to delete the temporary checkout;\n- the temporary-folder pattern of `PackSource._make_folder` (<root>/.hscaffold/index-*);\n- the YAML reading pattern of `PackManifestFile.load`.\n\nNothing is ever pushed or written to the index repository (criterion 5). The temporary folder is removed on every path (TKT-27).\n\nSpecifications:\n- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1 to 5 and 8.\n- REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md).\n- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md).\n- The security budget (docs/specs/05-non-functional/security.md): never log a URL, a source, Git's output or a typed value. Log `type(error).__name__`.\n\nRules (AGENT.md):\n- Logging: the logger last and stored by the class, lazy arguments, ERROR just before each raise, every function of several statements logs.\n- Async methods after the sync ones within each banner.\n- Messages: one sentence per line, the first ending with `# noqa: E501`.\n- Errors added to pack_source_errors.py after SEPackSourceError, sorted, and re-exported in the sorted `__all__` of exception/__init__.py.\n- Layers: extension imports only extension, core and model.\n\nInterface (the tests and the code meet on it): 1. hscaffold.extension.registry.source.exception (file pack_source_errors.py) gains five subclasses of SEPackSourceError, each built as Error(cause: str, action: str) and re-exported in the sorted __all__:\n   - SEPackSourceIndexError: an index file is missing, unreadable, not a mapping or invalid, or holds the name under another kind.\n   - SEPackSourceIndexMissingError: a pack is named without a URL and packs.index lists no index. Its cause names `packs.index`. Its action gives the URL form: give the Git URL of the pack instead, or add packs.index.\n   - SEPackSourceIndexNameError: no index of packs.index holds the name.\n   - SEPackSourceIndexUnsignedError: the tag of an index is unsigned or does not verify against the person's Git trust.\n   - SEPackSourceWithdrawnError: the entry of the name is withdrawn. Its cause quotes the reason.\n\n2. hscaffold.extension.registry.source.index.index\n   class PackIndexFile\n     TEMP_FOLDER: ClassVar[str] = \".hscaffold\"\n     TEMP_PREFIX: ClassVar[str] = \"index-\"\n     __init__(self, root: Path, repository: Optional[PackRepository] = None, logger: Optional[Logger] = None) -> None\n       attributes:\n       - root (Path);\n       - repository (PackRepository of hscaffold.extension.registry.source.repository.repository, a new one when None);\n       - tree (FileTree of hscaffold.core.file.tree.tree);\n       - logger.\n     load(self, folder: Path) -> PackIndex   (sync)\n       Reads folder / PackIndex.FILE_NAME as UTF-8 YAML with the top key `packs`. A file that is missing, unreadable, not YAML, not a mapping or invalid (any SEInvalidModelException or pydantic ValidationError) raises SEPackSourceIndexError.\n     async read(self, index: PackIndexConfig) -> PackIndex\n       - Clones index.url at index.tag (PackRepository.clone) into a new folder <root>/.hscaffold/index-*.\n       - Reads PackRepository.signature_of(index.url, folder, index.tag). PackPin.UNSIGNED, or an SEPackSourceSignatureError, raises SEPackSourceIndexUnsignedError, raised from the cause. SEPackSourceUnreachableError passes through.\n       - Then calls load(folder).\n       - The folder is removed on every path.\n       - Only clone, cat-file and verify-tag run, so nothing is written to the index repository.\n     async resolve(self, kind: PackKind, name: str, indexes: Sequence[PackIndexConfig]) -> PackIndexMatch\n       - An empty indexes list raises SEPackSourceIndexMissingError, and nothing is read.\n       - Reads the indexes in order and stops at the first whose PackIndex.find(name) holds the name. No later index is read.\n       - When that entry's kind differs from kind: SEPackSourceIndexError. When it is withdrawn: SEPackSourceWithdrawnError, quoting the reason. Otherwise it returns PackIndexMatch(entry=entry, index=index.reference).\n       - When no index holds the name: SEPackSourceIndexNameError.\n       - An index that does not verify raises SEPackSourceIndexUnsignedError, and no name is resolved from it.\n     async withdrawn(self, pins: Sequence[PackPin], indexes: Sequence[PackIndexConfig]) -> List[PackIndexMatch]\n       - Looks only at the pins whose `index` is set.\n       - Reads, once each, every configured index whose url equals the part of pin.index before its last \"@\".\n       - Returns, in the order of the pins, a PackIndexMatch(entry=entry, index=<the configured index's reference>) for each pin whose name and kind an index entry holds as withdrawn.\n       - With no pin holding an index, or no indexes, it returns [] and runs no Git.\n       - The errors of read() pass through.\n     It never logs a URL, a source or Git's output.\n\nThe models it uses:\n- PackIndex (hscaffold.model.extension.registry.source.index.index): FILE_NAME = \"hscaffold-index.yaml\", packs: List[PackIndexEntry], find(name) -> Optional[PackIndexEntry].\n- PackIndexEntry (hscaffold.model.extension.registry.source.index.entry.entry): name, kind: PackKind, source, owner, licence, homepage, withdrawn: Optional[str] (the reason), is_withdrawn.\n- PackIndexMatch (hscaffold.model.extension.registry.source.index.match.match): entry: PackIndexEntry, index: str.\n- PackIndexConfig (hscaffold.model.core.config.harness.pack.index.index): url, tag, reference = \"<url>@<tag>\".\n- PackPin (hscaffold.model.extension.registry.source.pin.pin), with the new index: Optional[str] and licence: Optional[str].\n- PackKind (hscaffold.model.extension.registry.source.enums).",
    "done_when": "`uv run pytest tests/extension/registry/source/index tests/extension/registry/source/exception -n 2` passes. `uv run pytest tests/extension/registry -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/extension/registry/source` passes.",
    "interface": "1. hscaffold.extension.registry.source.exception (file pack_source_errors.py) gains five subclasses of SEPackSourceError, each built as Error(cause: str, action: str) and re-exported in the sorted __all__:\n   - SEPackSourceIndexError: an index file is missing, unreadable, not a mapping or invalid, or holds the name under another kind.\n   - SEPackSourceIndexMissingError: a pack is named without a URL and packs.index lists no index. Its cause names `packs.index`. Its action gives the URL form: give the Git URL of the pack instead, or add packs.index.\n   - SEPackSourceIndexNameError: no index of packs.index holds the name.\n   - SEPackSourceIndexUnsignedError: the tag of an index is unsigned or does not verify against the person's Git trust.\n   - SEPackSourceWithdrawnError: the entry of the name is withdrawn. Its cause quotes the reason.\n\n2. hscaffold.extension.registry.source.index.index\n   class PackIndexFile\n     TEMP_FOLDER: ClassVar[str] = \".hscaffold\"\n     TEMP_PREFIX: ClassVar[str] = \"index-\"\n     __init__(self, root: Path, repository: Optional[PackRepository] = None, logger: Optional[Logger] = None) -> None\n       attributes:\n       - root (Path);\n       - repository (PackRepository of hscaffold.extension.registry.source.repository.repository, a new one when None);\n       - tree (FileTree of hscaffold.core.file.tree.tree);\n       - logger.\n     load(self, folder: Path) -> PackIndex   (sync)\n       Reads folder / PackIndex.FILE_NAME as UTF-8 YAML with the top key `packs`. A file that is missing, unreadable, not YAML, not a mapping or invalid (any SEInvalidModelException or pydantic ValidationError) raises SEPackSourceIndexError.\n     async read(self, index: PackIndexConfig) -> PackIndex\n       - Clones index.url at index.tag (PackRepository.clone) into a new folder <root>/.hscaffold/index-*.\n       - Reads PackRepository.signature_of(index.url, folder, index.tag). PackPin.UNSIGNED, or an SEPackSourceSignatureError, raises SEPackSourceIndexUnsignedError, raised from the cause. SEPackSourceUnreachableError passes through.\n       - Then calls load(folder).\n       - The folder is removed on every path.\n       - Only clone, cat-file and verify-tag run, so nothing is written to the index repository.\n     async resolve(self, kind: PackKind, name: str, indexes: Sequence[PackIndexConfig]) -> PackIndexMatch\n       - An empty indexes list raises SEPackSourceIndexMissingError, and nothing is read.\n       - Reads the indexes in order and stops at the first whose PackIndex.find(name) holds the name. No later index is read.\n       - When that entry's kind differs from kind: SEPackSourceIndexError. When it is withdrawn: SEPackSourceWithdrawnError, quoting the reason. Otherwise it returns PackIndexMatch(entry=entry, index=index.reference).\n       - When no index holds the name: SEPackSourceIndexNameError.\n       - An index that does not verify raises SEPackSourceIndexUnsignedError, and no name is resolved from it.\n     async withdrawn(self, pins: Sequence[PackPin], indexes: Sequence[PackIndexConfig]) -> List[PackIndexMatch]\n       - Looks only at the pins whose `index` is set.\n       - Reads, once each, every configured index whose url equals the part of pin.index before its last \"@\".\n       - Returns, in the order of the pins, a PackIndexMatch(entry=entry, index=<the configured index's reference>) for each pin whose name and kind an index entry holds as withdrawn.\n       - With no pin holding an index, or no indexes, it returns [] and runs no Git.\n       - The errors of read() pass through.\n     It never logs a URL, a source or Git's output.\n\nThe models it uses:\n- PackIndex (hscaffold.model.extension.registry.source.index.index): FILE_NAME = \"hscaffold-index.yaml\", packs: List[PackIndexEntry], find(name) -> Optional[PackIndexEntry].\n- PackIndexEntry (hscaffold.model.extension.registry.source.index.entry.entry): name, kind: PackKind, source, owner, licence, homepage, withdrawn: Optional[str] (the reason), is_withdrawn.\n- PackIndexMatch (hscaffold.model.extension.registry.source.index.match.match): entry: PackIndexEntry, index: str.\n- PackIndexConfig (hscaffold.model.core.config.harness.pack.index.index): url, tag, reference = \"<url>@<tag>\".\n- PackPin (hscaffold.model.extension.registry.source.pin.pin), with the new index: Optional[str] and licence: Optional[str].\n- PackKind (hscaffold.model.extension.registry.source.enums).",
    "wave": 4
  },
  {
    "id": "K16",
    "title": "The licence lines in the workflow update preview",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/workflow/preview/preview.py"
    ],
    "brief": "Make `WorkflowUpdatePreview._show_changes` print, under each offered change, the lines of `change.preview.terms()`: the source, the index when set, the licence or `licence: not stated`, the homepage when set, and the licence change when there is one, as the interface below says. The update then asks its existing question (WriteApproval) before anything is written, so the licence change is shown and asked about as any other change. The logs keep counts only, never a source.\n\nSpecifications:\n- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 6 and 7.\n- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).\n- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md).\n\nRules: AGENT.md module layer, logging and docstrings. Add any new template constant to Attributes.\n\nInterface (the tests and the code meet on it): hscaffold.module.lifecycle.workflow.preview.preview.WorkflowUpdatePreview (existing; constructor and display(self, shown: WorkflowUpdatePlan) -> None unchanged)\n  ~ _show_changes(self, changes: List[PackChange]) -> None\n      After each change line (LineKind.RUNNING, unchanged), prints each line of change.preview.terms() as LineKind.INFORMATION, indented by two spaces:\n      - \"  source: <source>\";\n      - \"  index: <index>\", when set;\n      - \"  licence: <licence or not stated>\";\n      - \"  homepage: <homepage>\", when set;\n      - \"  licence changed: <old or not stated> -> <new or not stated>\", when change.preview.licence_changed.\n\nWhat it uses:\n- PackChange (hscaffold.model.module.lifecycle.workflow.change.change): preview: PackPreview, current: PackPin, differences: List[str].\n- PackPreview (hscaffold.model.extension.registry.source.preview.preview), with the new fields homepage: Optional[str] = None, previous_licence: Optional[str] = None, licence_changed: bool = False, and terms() -> List[str], which gives the lines above without the indent.\n- PackPin, with the new licence: Optional[str] = None and index: Optional[str] = None.",
    "done_when": "`uv run pytest tests/module/lifecycle/workflow -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/lifecycle/workflow/preview/preview.py` passes.",
    "interface": "hscaffold.module.lifecycle.workflow.preview.preview.WorkflowUpdatePreview (existing; constructor and display(self, shown: WorkflowUpdatePlan) -> None unchanged)\n  ~ _show_changes(self, changes: List[PackChange]) -> None\n      After each change line (LineKind.RUNNING, unchanged), prints each line of change.preview.terms() as LineKind.INFORMATION, indented by two spaces:\n      - \"  source: <source>\";\n      - \"  index: <index>\", when set;\n      - \"  licence: <licence or not stated>\";\n      - \"  homepage: <homepage>\", when set;\n      - \"  licence changed: <old or not stated> -> <new or not stated>\", when change.preview.licence_changed.\n\nWhat it uses:\n- PackChange (hscaffold.model.module.lifecycle.workflow.change.change): preview: PackPreview, current: PackPin, differences: List[str].\n- PackPreview (hscaffold.model.extension.registry.source.preview.preview), with the new fields homepage: Optional[str] = None, previous_licence: Optional[str] = None, licence_changed: bool = False, and terms() -> List[str], which gives the lines above without the indent.\n- PackPin, with the new licence: Optional[str] = None and index: Optional[str] = None.",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "PackSource and Registry.fetch: resolve pack names and record licences",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K13"
    ],
    "files": [
      "src/hscaffold/extension/registry/source/source.py",
      "src/hscaffold/extension/registry/registry.py"
    ],
    "brief": "Extend `PackSource.preview` so that a pack named without a URL is resolved through the given `packs.index` indexes with `PackIndexFile`. Record the manifest's licence and the index in the pin, fill the preview's homepage and licence change, and pass the indexes through `Registry.fetch`, exactly as the interface below says.\n\nKeep every existing behaviour: with `indexes` None and a Git source, the preview is today's, but for the new optional fields (D47, criterion 12). A refused name writes nothing, not even the temporary checkout (BR-F3-08). The person's own Git credentials are used as today, and no entitlement is ever stored, checked or reported (criterion 10). Never log the source, the resolved URL or the index URL. Add `index` and `NAME_PATTERN` to the Attributes docstring.\n\nSpecifications:\n- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1, 2, 6, 7 and 8.\n- REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md).\n- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md).\n- UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md).\n- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md).\n- D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nRules: AGENT.md logging, messages, docstrings (Args, Returns and Raises updated), and async methods after the sync ones.\n\nInterface (the tests and the code meet on it): hscaffold.extension.registry.source.source.PackSource (existing; constructor unchanged: __init__(self, root: Path, engine_version: Optional[str] = None, logger: Optional[Logger] = None))\n  + NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n  + attribute index: PackIndexFile = PackIndexFile(root, self.repository)  (hscaffold.extension.registry.source.index.index)\n  + is_name(self, source: str) -> bool: True when source.strip() matches NAME_PATTERN and root / source.strip() does not exist. A URL, a path holding \"/\", \"\\\\\", \":\" or \".\", or an existing folder is a source.\n  ~ async preview(self, kind: PackKind, source: str, version: Optional[str] = None, indexes: Optional[Sequence[PackIndexConfig]] = None) -> PackPreview\n     - A name (is_name):\n       - match = await self.index.resolve(kind, name, indexes or []). That call raises SEPackSourceIndexMissingError, SEPackSourceIndexNameError, SEPackSourceIndexUnsignedError, SEPackSourceIndexError or SEPackSourceWithdrawnError, and writes nothing, not even a checkout.\n       - Then the pack is fetched from match.entry.source exactly as a Git source would be.\n       - A manifest name that differs from the name raises SEPackSourceManifestError.\n       - pin.index = match.index.\n     - A source: as today. pin.index is the index of the pin in force when that pin's source equals this source, else None.\n     - pin.licence = manifest.licence, which is None when the manifest states none, so the lock leaves the key out. preview.homepage = manifest.homepage.\n     - With current = the lock's pin of this kind and manifest name: preview.licence_changed = current is not None and current.licence != manifest.licence, and preview.previous_licence = current.licence when it changed, else None.\n     - Every existing error and behaviour is unchanged. With indexes None and a source, the preview is today's, but for the new optional fields.\n  install, discard, remove and pinned are unchanged. The lock written by install records pin.licence and pin.index.\n\nhscaffold.extension.registry.registry.Registry\n  ~ async fetch(self, kind: PackKind, source: str, version: Optional[str] = None, indexes: Optional[Sequence[PackIndexConfig]] = None) -> PackPreview: passes indexes on to PackSource.preview.\n\nWhat it uses:\n- PackIndexFile.resolve(kind: PackKind, name: str, indexes: Sequence[PackIndexConfig]) -> PackIndexMatch.\n- PackIndexConfig (hscaffold.model.core.config.harness.pack.index.index): url: str, tag: str, reference -> \"<url>@<tag>\".\n- PackIndexMatch (hscaffold.model.extension.registry.source.index.match.match): entry: PackIndexEntry, index: str. PackIndexEntry has name, kind, source, owner, licence, homepage and withdrawn.\n- PackPin: + licence: Optional[str], + index: Optional[str].\n- PackManifest: + licence: Optional[str], + homepage: Optional[str].\n- PackPreview: + homepage: Optional[str], + previous_licence: Optional[str], + licence_changed: bool, terms() -> List[str] (\"source: ...\", \"index: ...\" when set, \"licence: <licence or not stated>\", \"homepage: ...\" when set, \"licence changed: <old or not stated> -> <new or not stated>\" when changed).\n- The errors of hscaffold.extension.registry.source.exception: SEPackSourceIndexError, SEPackSourceIndexMissingError, SEPackSourceIndexNameError, SEPackSourceIndexUnsignedError, SEPackSourceWithdrawnError.",
    "done_when": "`uv run pytest tests/extension/registry -n 2` passes. `uv run pytest tests/module/rule/pack tests/module/lifecycle/workflow -n 2` passes for the tests that existed before. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/extension/registry` passes.",
    "interface": "hscaffold.extension.registry.source.source.PackSource (existing; constructor unchanged: __init__(self, root: Path, engine_version: Optional[str] = None, logger: Optional[Logger] = None))\n  + NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n  + attribute index: PackIndexFile = PackIndexFile(root, self.repository)  (hscaffold.extension.registry.source.index.index)\n  + is_name(self, source: str) -> bool: True when source.strip() matches NAME_PATTERN and root / source.strip() does not exist. A URL, a path holding \"/\", \"\\\\\", \":\" or \".\", or an existing folder is a source.\n  ~ async preview(self, kind: PackKind, source: str, version: Optional[str] = None, indexes: Optional[Sequence[PackIndexConfig]] = None) -> PackPreview\n     - A name (is_name):\n       - match = await self.index.resolve(kind, name, indexes or []). That call raises SEPackSourceIndexMissingError, SEPackSourceIndexNameError, SEPackSourceIndexUnsignedError, SEPackSourceIndexError or SEPackSourceWithdrawnError, and writes nothing, not even a checkout.\n       - Then the pack is fetched from match.entry.source exactly as a Git source would be.\n       - A manifest name that differs from the name raises SEPackSourceManifestError.\n       - pin.index = match.index.\n     - A source: as today. pin.index is the index of the pin in force when that pin's source equals this source, else None.\n     - pin.licence = manifest.licence, which is None when the manifest states none, so the lock leaves the key out. preview.homepage = manifest.homepage.\n     - With current = the lock's pin of this kind and manifest name: preview.licence_changed = current is not None and current.licence != manifest.licence, and preview.previous_licence = current.licence when it changed, else None.\n     - Every existing error and behaviour is unchanged. With indexes None and a source, the preview is today's, but for the new optional fields.\n  install, discard, remove and pinned are unchanged. The lock written by install records pin.licence and pin.index.\n\nhscaffold.extension.registry.registry.Registry\n  ~ async fetch(self, kind: PackKind, source: str, version: Optional[str] = None, indexes: Optional[Sequence[PackIndexConfig]] = None) -> PackPreview: passes indexes on to PackSource.preview.\n\nWhat it uses:\n- PackIndexFile.resolve(kind: PackKind, name: str, indexes: Sequence[PackIndexConfig]) -> PackIndexMatch.\n- PackIndexConfig (hscaffold.model.core.config.harness.pack.index.index): url: str, tag: str, reference -> \"<url>@<tag>\".\n- PackIndexMatch (hscaffold.model.extension.registry.source.index.match.match): entry: PackIndexEntry, index: str. PackIndexEntry has name, kind, source, owner, licence, homepage and withdrawn.\n- PackPin: + licence: Optional[str], + index: Optional[str].\n- PackManifest: + licence: Optional[str], + homepage: Optional[str].\n- PackPreview: + homepage: Optional[str], + previous_licence: Optional[str], + licence_changed: bool, terms() -> List[str] (\"source: ...\", \"index: ...\" when set, \"licence: <licence or not stated>\", \"homepage: ...\" when set, \"licence changed: <old or not stated> -> <new or not stated>\" when changed).\n- The errors of hscaffold.extension.registry.source.exception: SEPackSourceIndexError, SEPackSourceIndexMissingError, SEPackSourceIndexNameError, SEPackSourceIndexUnsignedError, SEPackSourceWithdrawnError.",
    "wave": 5
  },
  {
    "id": "K17",
    "title": "hscaffold doctor warns about a withdrawn pinned pack",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/doctor/withdrawal/__init__.py",
      "src/hscaffold/module/lifecycle/doctor/withdrawal/withdrawal.py",
      "src/hscaffold/module/lifecycle/doctor/doctor.py"
    ],
    "brief": "Create `PackWithdrawalCheck`, which turns the pinned packs whose pack-index entry is now withdrawn into doctor warnings, and wire it into `Doctor.diagnose`, as the interface below says. Model it on `TeamCheck` (src/hscaffold/module/lifecycle/doctor/team/team.py).\n\nThe check never raises. Any `SEPackSourceError` (a bad lock, an unreachable or unsigned index) becomes one warning. It writes nothing. A project without `packs.index`, or whose pins record no index, runs no Git and gets today's report (D47). Never log a URL or a reason text that could quote a source: log counts and type names.\n\nSpecifications:\n- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criterion 5: doctor warns with the reason and changes nothing.\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- The security budget (docs/specs/05-non-functional/security.md).\n\nRules (AGENT.md):\n- The logger last and stored by the class.\n- src never passes a logger.\n- The new `withdrawals` keyword added to Doctor's Args and Attributes docstrings.\n- Async methods after the sync ones.\n- The module layer imports engine, extension, core and model only.\n\nInterface (the tests and the code meet on it): 1. hscaffold.module.lifecycle.doctor.withdrawal.withdrawal\n   class PackWithdrawalCheck\n     SUBJECT: ClassVar[str] = \"packs.index\"\n     __init__(self, root: Path, index: Optional[PackIndexFile] = None, lock: Optional[PackLockFile] = None, logger: Optional[Logger] = None) -> None\n       attributes: root, index (PackIndexFile(root) when None), lock (PackLockFile() when None), logger\n     async checks(self, config: HarnessConfig) -> List[DoctorCheck]\n       - Returns [] and runs no Git when config.packs is None, its index list is empty, or no pin of the lock (PackLockFile.read(root).packs) records an index.\n       - For each match of await self.index.withdrawn(pins, config.packs.index), one DoctorCheck(section=CheckSection.PROJECT_SCOPE, status=CheckStatus.WARN, subject=<pin name, match.entry.name>, detail=f\"withdrawn from the pack index {match.index}: {match.entry.withdrawn}\", fix=\"Remove the pack, or replace it with another one.\").\n       - An SEPackSourceError (a lock that cannot be read, or an index unreachable, unsigned or invalid) gives one DoctorCheck(section=CheckSection.PROJECT_SCOPE, status=CheckStatus.WARN, subject=SUBJECT, detail=error.cause, fix=error.action). It never raises.\n       - It writes nothing: the lock, the store and harness.yaml are unchanged.\n\n2. hscaffold.module.lifecycle.doctor.doctor.Doctor (existing)\n   ~ __init__(self, roots: ScopeRoots, engine_version: str, scope: Optional[AiToolScope] = None, drift_only: bool = False, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, git_host: bool = True, packs: Optional[PackSet] = None, withdrawals: Optional[PackWithdrawalCheck] = None, logger: Optional[Logger] = None) -> None\n       withdrawals is a new keyword, just before logger. Its default is PackWithdrawalCheck(roots.of(AiToolScope.PROJECT)), and it is kept in the attribute withdrawals.\n   ~ async diagnose(self) -> Diagnostic\n       When config is not None, drift_only is False and the project scope is installed, extends the checks with await self.withdrawals.checks(config). The warnings appear in the \"Project scope (.)\" section and count in Diagnostic.warnings. A project without packs.index gets today's report.\n\nWhat it uses:\n- DoctorCheck (hscaffold.model.module.lifecycle.doctor.check.check): section, status, subject, detail, fix.\n- CheckSection and CheckStatus (hscaffold.model.module.lifecycle.doctor.check.enums).\n- PackIndexFile.withdrawn(pins: Sequence[PackPin], indexes: Sequence[PackIndexConfig]) -> List[PackIndexMatch] (hscaffold.extension.registry.source.index.index). PackIndexMatch has entry: PackIndexEntry (whose withdrawn is the reason) and index: str (\"<url>@<tag>\").\n- PackLockFile.read(root: Path) -> PackLock (hscaffold.extension.registry.source.lock.lock).\n- SEPackSourceError (hscaffold.extension.registry.source.exception).\n- HarnessConfig.packs: Optional[PacksConfig], with index: List[PackIndexConfig] (url, tag).",
    "done_when": "`uv run pytest tests/module/lifecycle/doctor -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/lifecycle/doctor` passes.",
    "interface": "1. hscaffold.module.lifecycle.doctor.withdrawal.withdrawal\n   class PackWithdrawalCheck\n     SUBJECT: ClassVar[str] = \"packs.index\"\n     __init__(self, root: Path, index: Optional[PackIndexFile] = None, lock: Optional[PackLockFile] = None, logger: Optional[Logger] = None) -> None\n       attributes: root, index (PackIndexFile(root) when None), lock (PackLockFile() when None), logger\n     async checks(self, config: HarnessConfig) -> List[DoctorCheck]\n       - Returns [] and runs no Git when config.packs is None, its index list is empty, or no pin of the lock (PackLockFile.read(root).packs) records an index.\n       - For each match of await self.index.withdrawn(pins, config.packs.index), one DoctorCheck(section=CheckSection.PROJECT_SCOPE, status=CheckStatus.WARN, subject=<pin name, match.entry.name>, detail=f\"withdrawn from the pack index {match.index}: {match.entry.withdrawn}\", fix=\"Remove the pack, or replace it with another one.\").\n       - An SEPackSourceError (a lock that cannot be read, or an index unreachable, unsigned or invalid) gives one DoctorCheck(section=CheckSection.PROJECT_SCOPE, status=CheckStatus.WARN, subject=SUBJECT, detail=error.cause, fix=error.action). It never raises.\n       - It writes nothing: the lock, the store and harness.yaml are unchanged.\n\n2. hscaffold.module.lifecycle.doctor.doctor.Doctor (existing)\n   ~ __init__(self, roots: ScopeRoots, engine_version: str, scope: Optional[AiToolScope] = None, drift_only: bool = False, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, git_host: bool = True, packs: Optional[PackSet] = None, withdrawals: Optional[PackWithdrawalCheck] = None, logger: Optional[Logger] = None) -> None\n       withdrawals is a new keyword, just before logger. Its default is PackWithdrawalCheck(roots.of(AiToolScope.PROJECT)), and it is kept in the attribute withdrawals.\n   ~ async diagnose(self) -> Diagnostic\n       When config is not None, drift_only is False and the project scope is installed, extends the checks with await self.withdrawals.checks(config). The warnings appear in the \"Project scope (.)\" section and count in Diagnostic.warnings. A project without packs.index gets today's report.\n\nWhat it uses:\n- DoctorCheck (hscaffold.model.module.lifecycle.doctor.check.check): section, status, subject, detail, fix.\n- CheckSection and CheckStatus (hscaffold.model.module.lifecycle.doctor.check.enums).\n- PackIndexFile.withdrawn(pins: Sequence[PackPin], indexes: Sequence[PackIndexConfig]) -> List[PackIndexMatch] (hscaffold.extension.registry.source.index.index). PackIndexMatch has entry: PackIndexEntry (whose withdrawn is the reason) and index: str (\"<url>@<tag>\").\n- PackLockFile.read(root: Path) -> PackLock (hscaffold.extension.registry.source.lock.lock).\n- SEPackSourceError (hscaffold.extension.registry.source.exception).\n- HarnessConfig.packs: Optional[PacksConfig], with index: List[PackIndexConfig] (url, tag).",
    "wave": 5
  },
  {
    "id": "K15",
    "title": "rule pack add by name, and the licence in the rule pack preview",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K12",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/rule/pack/install/install.py"
    ],
    "brief": "Make `RulePackInstall` do two things, as the interface below says:\n- `add` passes the project's `packs.index` to `PackSource.preview`, so a rule pack can be added by name;\n- `_show` prints the preview's terms lines (source, index, licence or `licence: not stated`, homepage, licence change) before the existing single question, so a licence change is shown and asked about before anything is written.\n\nThe flow, its question, `--yes` and every refusal stay as they are. The PackSource errors of a name that cannot be resolved propagate and nothing is written. Never log the source.\n\nSpecifications:\n- REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), criteria 1, 2, 5, 6 and 7.\n- UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md).\n- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).\n- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nRules: AGENT.md module layer (it uses extension and model only), logging, docstrings.\n\nInterface (the tests and the code meet on it): hscaffold.module.rule.pack.install.install.RulePackInstall (existing; constructor unchanged)\n  ~ async add(self, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n      Calls self.source.preview(PackKind.RULE, source, version, indexes), with indexes = config.packs.index when config.packs is set, else []. A pack name resolves through packs.index. The PackSource errors propagate and nothing is written (no change to harness.yaml, the lock, the store or the rules):\n      - SEPackSourceIndexMissingError, naming packs.index and the URL form;\n      - SEPackSourceIndexNameError;\n      - SEPackSourceIndexUnsignedError;\n      - SEPackSourceWithdrawnError, with the reason.\n  ~ async update(self, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode: unchanged; calls self.source.preview(PackKind.RULE, current.source, version).\n  ~ _show(self, preview: PackPreview, rules: Sequence[RulePackRule], backlogs: Dict[str, int], added: int) -> None\n      - After the line \"Pack <name> <version>, signature <signature>.\", and before the rule lines, prints each line of preview.terms() as LineKind.INFORMATION: the source, the index when set, \"licence: <licence>\" or \"licence: not stated\", the homepage when set, and \"licence changed: <old> -> <new>\" when the licence changed.\n      - The existing single confirmation (QUESTION, --yes) then asks before anything is written.\n  The recorded RulePack keeps source=pin.source, the Git URL the name resolved to. The lock records licence and index through PackSource.install.\n\nWhat it uses:\n- PackPreview.terms() -> List[str] (hscaffold.model.extension.registry.source.preview.preview).\n- PacksConfig.index: List[PackIndexConfig] (hscaffold.model.core.config.harness.pack.config; PackIndexConfig has url and tag).\n- HarnessConfig.packs: Optional[PacksConfig].\n- The errors of hscaffold.extension.registry.source.exception.",
    "done_when": "`uv run pytest tests/module/rule/pack -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/rule/pack/install/install.py` passes.",
    "interface": "hscaffold.module.rule.pack.install.install.RulePackInstall (existing; constructor unchanged)\n  ~ async add(self, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n      Calls self.source.preview(PackKind.RULE, source, version, indexes), with indexes = config.packs.index when config.packs is set, else []. A pack name resolves through packs.index. The PackSource errors propagate and nothing is written (no change to harness.yaml, the lock, the store or the rules):\n      - SEPackSourceIndexMissingError, naming packs.index and the URL form;\n      - SEPackSourceIndexNameError;\n      - SEPackSourceIndexUnsignedError;\n      - SEPackSourceWithdrawnError, with the reason.\n  ~ async update(self, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode: unchanged; calls self.source.preview(PackKind.RULE, current.source, version).\n  ~ _show(self, preview: PackPreview, rules: Sequence[RulePackRule], backlogs: Dict[str, int], added: int) -> None\n      - After the line \"Pack <name> <version>, signature <signature>.\", and before the rule lines, prints each line of preview.terms() as LineKind.INFORMATION: the source, the index when set, \"licence: <licence>\" or \"licence: not stated\", the homepage when set, and \"licence changed: <old> -> <new>\" when the licence changed.\n      - The existing single confirmation (QUESTION, --yes) then asks before anything is written.\n  The recorded RulePack keeps source=pin.source, the Git URL the name resolved to. The lock records licence and index through PackSource.install.\n\nWhat it uses:\n- PackPreview.terms() -> List[str] (hscaffold.model.extension.registry.source.preview.preview).\n- PacksConfig.index: List[PackIndexConfig] (hscaffold.model.core.config.harness.pack.config; PackIndexConfig has url and tag).\n- HarnessConfig.packs: Optional[PacksConfig].\n- The errors of hscaffold.extension.registry.source.exception.",
    "wave": 6
  },
  {
    "id": "K18",
    "title": "READMEs of the registry, the configuration models and the models",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K11",
      "K12",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/extension/registry/README.md",
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/model/README.md"
    ],
    "brief": "Update three READMEs for the pack index and pack licences, following the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md).\n\n- src/hscaffold/extension/registry/README.md: describe `PackIndexFile` and its place in how packs are installed:\n  - how a name is resolved through `packs.index` in order, the first index that holds it winning;\n  - the index is one `hscaffold-index.yaml` in a Git repository, signed by its tag, and an unsigned or unverified index is refused;\n  - withdrawn entries;\n  - the `licence` and `homepage` of a manifest, shown in the preview and recorded in the lock, never enforced;\n  - the `index` and `licence` lock fields;\n  - the engine never writes to an index.\n  Update its Mermaid diagram with the index.\n- src/hscaffold/model/core/config/README.md: the new `packs.index` section (`url`, `tag`, read in order) and the models `PacksConfig` and `PackIndexConfig`.\n- src/hscaffold/model/README.md: name the new registry models (`PackLicence`, `PackLink`, `PackIndex`, `PackIndexEntry`, `PackIndexMatch`) where it lists the registry's models.\n\nSpecifications: REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md), E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md).\n\nDescribe the code as built: read it first. Write British English with no em dash. Draw no graph and touch no `.graphify/` folder (TKT-29).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/registry` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` print nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K19",
    "title": "READMEs of the lifecycle and rule modules",
    "agent": "doc-writer",
    "depends_on": [
      "K15",
      "K16",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/README.md",
      "src/hscaffold/module/rule/README.md"
    ],
    "brief": "Update two READMEs, following the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md).\n\n- src/hscaffold/module/rule/README.md:\n  - `rule pack add` takes a pack name resolved through `packs.index`, as well as a Git source;\n  - a project without `packs.index` is refused with the key and the URL form named, and nothing written;\n  - the preview shows the source, the index, the licence (or `licence: not stated`) and the homepage;\n  - a licence change is shown before the single question.\n- src/hscaffold/module/lifecycle/README.md:\n  - the `workflow update` preview shows the same lines under each offered change;\n  - `doctor` warns, in the project scope section, about each pinned pack whose index entry is withdrawn, with its reason, and changes nothing (`PackWithdrawalCheck`).\n  Update the Mermaid diagram where it shows the doctor's checks.\n\nSpecifications: REQ-T01-11 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).\n\nDescribe the code as built. Write British English with no em dash. Draw no graph and touch no `.graphify/` folder.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` print nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
