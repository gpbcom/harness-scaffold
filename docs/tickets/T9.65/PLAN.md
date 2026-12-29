# 🎫 T9.65: A release's artefacts, built by the language packs

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations)
- [📌 REQ-T02-07](../../specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md)
- [📌 REQ-T02-06: A generic language pack](../../specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md)
- [📏 BR-F6-11: Every release produces its artefacts and its release note](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)
- [📝 UC-F6-11: Make a release when its step is reached](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md)
- [🗃️ E-F6-05: Release definition](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md)
- [🔀 FL-F6-03: From a reached step to a published release](../../specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md)
- [📜 D62: Optional releases defined in the roadmap](../../specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md)
- [Language pack interface](../../technical/interfaces/language-pack.md#signatures)
- [🔌 I-T01-02: `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)
- [Security](../../specs/05-non-functional/security.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.65 adds two optional operations to the language pack interface, `release_version(version, folders)` and `release_artefacts(config)`. Both default to empty lists and do not change INTERFACE_VERSION "1". The Python, TypeScript and generic packs implement them. The engine builds the other artefacts as neutral steps in `src/hscaffold/module/board/release/artefact/`: the image step with `docker buildx build` and the binary step running its project command. It also does the file side of the build itself: archives as .tar.gz and .zip with the same bytes on every system, binary outputs renamed with the version, SHA-256 checksums in `sha256sums.txt`, and refusal of any file whose name or metadata gives another version. Two layers of models carry this: the `release` section of harness.yaml (`ReleaseConfig`, `ReleaseArtefactConfig`, `ArtefactKind`, `HarnessConfig.release`), the generic pack's new `languages[].release` key (`LanguageReleaseConfig`), the pack model `ReleaseArtefact` and the module model `ArtefactFile`. The plan has 23 tasks. Wave 1 is 10 test-writers, one per behaviour. Then come 11 implementers, each on one module or pack and each pinned to the same interface as its tests. Two doc-writers follow: one for the language-pack interface page and the three pack READMEs, one for the READMEs of module/board, model/core/config and model/module/board. The READMEs of the container folders, including `src/hscaffold/extension/pack/README.md`, are left to the run. No task touches `pyproject.toml`, `uv.lock`, `.graphify/` or any file another ticket holds (none are open).

## 🧐 Assumptions

- REQ-T02-07, BR-F6-11, UC-F6-11, FL-F6-03 and E-F6-05 are proposed, waiting for the owner's confirmation; the ticket keeps their Proposed names (`release_version`, `release_artefacts`, `ReleaseArtefact`, `release.artefacts`) as written.
- The roadmap row does not split REQ-T02-07 with T9.66: criteria 8 to 10 of the requirement (the rendered release workflow, the publication and its skip or refusal) are taken as T9.66's, whose areas hold the Git host release code. T9.65 gives the publish commands and the neutral steps and publishes nothing.
- The ticket's areas name no configuration model: the models of `release.artefacts` and of `ReleaseArtefact`, under `src/hscaffold/model/`, are taken as part of the ticket, since `release_artefacts(config)` needs them.
- The specifications do not name the keys of a generic pack's `languages` entry that give its version, build and publish commands; the most conservative new optional keys are chosen in the plan and recorded.
- The ticket graph gives T9.65 no prerequisite, so the build takes the release's version as an input and reads no release definition of T9.64.
- The generic pack's version, build and publish commands come from a new optional `release` key of its `languages` entry. It holds `version`, `build` and `publish` (each a command with `command` and `working-folder`, like the five commands) and `files` (patterns of the built files). Every `{version}` in the version command's arguments is replaced by the release's version. The specifications name no keys, so these new optional keys are the most conservative choice, as TICKET.md allows.
- A pack that takes no commands (Python, TypeScript) refuses a `release` key in its `languages` entry with the existing `SELanguagePackCommandsRefusedError`, as it refuses `commands`, rather than ignoring it silently. The two operations stay outside OPERATIONS, and INTERFACE_VERSION stays "1".
- The two operations return existing or new engine models: `release_version` returns neutral `CiStep`s, the model the Git host adapters already render, and `release_artefacts` returns `ReleaseArtefact`s.
- A package artefact of `release.artefacts` names its pack and folder with the keys `pack` and `folder` (E-F6-05: "a language pack and its folder for a package"). The image keys `dockerfile`, `context`, `image` and `registry`, the binary keys `command` and `outputs`, and the archive key `paths` are those REQ-T02-07 names. A key of another kind is refused. When unset, `dockerfile` is `Dockerfile` and `context` is `.`.
- `publish-to` is the URL of the index or registry. The Python pack's publish command is `uv publish --publish-url <publish-to>`, the TypeScript one `pnpm publish --registry <publish-to>`. An artefact without `publish-to` has no publish command, since E-F6-05 says none by default. T9.65 publishes nothing: running the publication, skipping an already published file and the rendered release workflow belong to T9.66, as TICKET.md says.
- The Python build is `uv build --out-dir dist` in the artefact's folder, so the distributions land in that folder's `dist/` even inside a uv workspace. Its files are `dist/*.tar.gz` and `dist/*.whl`. The version is always written with `uv version`, even for the poetry toolchain, since `release_version` gets no configuration and REQ-T02-07 names only uv.
- The `release` model holds only the keys this ticket needs, `artefacts` and `artefacts-dir`. No model of the section exists today, and `notes-dir`, `groups`, `first-version` and `definitions-file` join it with their own tickets (T9.64, T9.66). `artefacts-dir` defaults to `artefacts`, since the specifications give no default.
- The engine starts no process in this ticket. The image and binary builds are neutral steps that the release flow runs (T9.66), and the engine does the file side itself: archives, renamed outputs, checksums and the version check. This avoids a new AsyncRunnable for work whose running belongs to T9.66.
- To meet the Platforms budget (no byte difference between systems), every archive member gets mode 0o644, mtime 1980-01-01, uid and gid 0, no owner names, zip create_system 3, and a gzip header with no time or name. An executable bit is therefore not kept in an archive. Members sit under a top folder `<name>-<version>/`.
- The checksums are written to `sha256sums.txt` in the `sha256sum` format (`<hex>  <path>`), sorted by path, with LF endings, beside the artefacts. The specifications say only that each checksum is recorded.
- A file is refused when an `x.y.z` in its name differs from the release's version, or when its package metadata does: `Version:` of a wheel's METADATA or an sdist's PKG-INFO, or `version` of an npm tarball's `package/package.json`. A name with no version is not refused by this check.
- A package artefact whose pack is not given, or whose pack returns no artefact of its name (for example a generic pack with no `release.build`), raises `SEArtefactPackMissingError` rather than being skipped, since the person declared an artefact that cannot be built.
- The pack tests check the commands as data, on sample project configurations, and do not run uv, pnpm or Docker, which would need tools and network in CI. The module's file operations are tested on real sample files (wheels, sdists and npm tarballs built with zipfile and tarfile).
- The contract suite of `tests/contract/` and its fake pack are not changed: the defaults of the two operations are tested in `tests/extension/pack/test_release.py`, inside the ticket's areas.
- `src/hscaffold/extension/pack/README.md` and the other container READMEs (`src/hscaffold/README.md`, `src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`, `src/hscaffold/extension/README.md`) are left to the run, as TKT-29 and the planner instructions say.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | 8 of 10 |
| 2 | [K11](#k11), [K12](#k12), [K14](#k14) | 3 of 3 |
| 3 | [K13](#k13) | 1 of 1 |
| 4 | [K15](#k15) | 1 of 1 |
| 5 | [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19) | 4 of 4 |
| 6 | [K20](#k20), [K21](#k21), [K22](#k22) | 3 of 3 |
| 7 | [K23](#k23) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the release section models of harness.yaml | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K02](#k02) Tests of the release key of a languages entry | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K03](#k03) Tests of the ReleaseArtefact and ArtefactFile models | 🧪 test-writer | none | [K14](#k14), [K13](#k13) |
| 1 | [K04](#k04) Tests of the two optional release operations of the pack interface | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K05](#k05) Tests of the Python pack's release operations | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K06](#k06) Tests of the TypeScript pack's release operations | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K07](#k07) Tests of the generic pack's release operations | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K08](#k08) Tests of the artefact errors and the neutral build steps | 🧪 test-writer | none | [K19](#k19) |
| 1 | [K09](#k09) Tests of the archives and the binary outputs | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K10](#k10) Tests of the checksums and the version check of built files | 🧪 test-writer | none | [K21](#k21) |
| 2 | [K11](#k11) The release section models of harness.yaml | 🐍 implementer | [K01](#k01) | [K13](#k13), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20), [K23](#k23) |
| 2 | [K12](#k12) The release key of a languages entry | 🐍 implementer | [K02](#k02) | [K15](#k15), [K18](#k18), [K23](#k23) |
| 2 | [K14](#k14) The ArtefactFile model of a built file and its checksum | 🐍 implementer | [K03](#k03) | [K21](#k21), [K23](#k23) |
| 3 | [K13](#k13) The ReleaseArtefact model of the pack interface | 🐍 implementer | [K03](#k03), [K11](#k11) | [K15](#k15), [K23](#k23) |
| 4 | [K15](#k15) The two optional release operations of LanguagePack | 🐍 implementer | [K04](#k04), [K12](#k12), [K13](#k13) | [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K22](#k22) |
| 5 | [K16](#k16) The Python pack's release version and package | 🐍 implementer | [K05](#k05), [K11](#k11), [K15](#k15) | [K22](#k22) |
| 5 | [K17](#k17) The TypeScript pack's release version and package | 🐍 implementer | [K06](#k06), [K11](#k11), [K15](#k15) | [K22](#k22) |
| 5 | [K18](#k18) The generic pack's release commands from its harness.yaml entry | 🐍 implementer | [K07](#k07), [K11](#k11), [K12](#k12), [K15](#k15) | [K22](#k22) |
| 5 | [K19](#k19) The artefact errors and the neutral version and build steps | 🐍 implementer | [K08](#k08), [K11](#k11), [K15](#k15) | [K20](#k20), [K21](#k21), [K23](#k23) |
| 6 | [K20](#k20) The archives and the binary outputs named with the version | 🐍 implementer | [K09](#k09), [K11](#k11), [K19](#k19) | [K23](#k23) |
| 6 | [K21](#k21) The checksums and the version check of built files | 🐍 implementer | [K10](#k10), [K14](#k14), [K19](#k19) | [K23](#k23) |
| 6 | [K22](#k22) The language pack interface page and the three pack READMEs | 📝 doc-writer | [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18) | none |
| 7 | [K23](#k23) The READMEs of the release artefacts module and of the models it adds | 📝 doc-writer | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K19](#k19), [K20](#k20), [K21](#k21) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the release section models of harness.yaml"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the release key of a languages entry"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the ReleaseArtefact and ArtefactFile models"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the two optional release operations of the pack interface"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the Python pack's release operations"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the TypeScript pack's release operations"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the generic pack's release operations"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the artefact errors and the neutral build steps"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of the archives and the binary outputs"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests of the checksums and the version check of built files"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K11["K11 · 🐍 implementer<br/>The release section models of harness.yaml"]:::implementer
    K12["K12 · 🐍 implementer<br/>The release key of a languages entry"]:::implementer
    K14["K14 · 🐍 implementer<br/>The ArtefactFile model of a built file and its checksum"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K13["K13 · 🐍 implementer<br/>The ReleaseArtefact model of the pack interface"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K15["K15 · 🐍 implementer<br/>The two optional release operations of LanguagePack"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K16["K16 · 🐍 implementer<br/>The Python pack's release version and package"]:::implementer
    K17["K17 · 🐍 implementer<br/>The TypeScript pack's release version and package"]:::implementer
    K18["K18 · 🐍 implementer<br/>The generic pack's release commands from its harness.yaml entry"]:::implementer
    K19["K19 · 🐍 implementer<br/>The artefact errors and the neutral version and build steps"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K20["K20 · 🐍 implementer<br/>The archives and the binary outputs named with the version"]:::implementer
    K21["K21 · 🐍 implementer<br/>The checksums and the version check of built files"]:::implementer
    K22["K22 · 📝 doc-writer<br/>The language pack interface page and the three pack READMEs"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K23["K23 · 📝 doc-writer<br/>The READMEs of the release artefacts module and of the models it adds"]:::doc_writer
  end
  K01 --> K11
  K02 --> K12
  K03 --> K14
  K03 --> K13
  K11 --> K13
  K04 --> K15
  K12 --> K15
  K13 --> K15
  K05 --> K16
  K11 --> K16
  K15 --> K16
  K06 --> K17
  K11 --> K17
  K15 --> K17
  K07 --> K18
  K11 --> K18
  K12 --> K18
  K15 --> K18
  K08 --> K19
  K11 --> K19
  K15 --> K19
  K09 --> K20
  K11 --> K20
  K19 --> K20
  K10 --> K21
  K14 --> K21
  K19 --> K21
  K15 --> K22
  K16 --> K22
  K17 --> K22
  K18 --> K22
  K11 --> K23
  K12 --> K23
  K13 --> K23
  K14 --> K23
  K19 --> K23
  K20 --> K23
  K21 --> K23
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the release section models of harness.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/release/test_config.py`
- `tests/model/core/config/release/test_enums.py`
- `tests/model/core/config/release/artefact/test_config.py`
- `tests/model/core/config/harness/config/test_release.py`

**Done when:** The four files exist and `uv run ruff check tests/model/core/config/release tests/model/core/config/harness/config/test_release.py` passes. `uv run pytest tests/model/core/config/release tests/model/core/config/harness/config/test_release.py -n 2` fails only because the pinned modules are missing or their behaviour is not yet there, never on a syntax error.

**Brief:**

Write the tests, before the code, of the models of the `release` section of harness.yaml: `ArtefactKind`, `ReleaseArtefactConfig`, `ReleaseConfig` and the new `HarnessConfig.release` field, exactly as the interface pins them.

Specifications: E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md): each artefact of `release.artefacts` has a `name`, a `kind` (`package`, `image`, `binary`, `archive`), what builds it, `publish-to` and `credential-key`. I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): the `release` section holds `artefacts` and `artefacts-dir`. REQ-T02-07 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md), criteria 5 and 6: an image has `dockerfile`, `context`, `image` and `registry`, a binary has `command` and `outputs`, an archive has `paths`. BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md).

What to write:
- `tests/model/core/config/release/test_enums.py`: one `TestEnums` class. The four values of `ArtefactKind` are kebab-case and unique.
- `tests/model/core/config/release/artefact/test_config.py`: `TestReleaseArtefactConfig` with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). Add, parametrised: each kind with its required keys is valid; each missing required field and each field of another kind raises `SEReleaseArtefactConfigKindMismatch`; a name like `my package` or `/x` raises `SEReleaseArtefactConfigInvalidName`; a folder `../x`, `/x` or `a\b` raises `SEReleaseArtefactConfigInvalidPath`; a command holding `&&` or a line break raises `SEReleaseArtefactConfigInvalidCommand` and its message does not quote the command; `command_arguments` splits `go build -o bin/app ./cmd` into its arguments.
- `tests/model/core/config/release/test_config.py`: `TestReleaseConfig` with the six model tests. The defaults are `artefacts == []` and `artefacts_dir == "artefacts"`. Two artefacts with the same name raise `SEReleaseConfigInvalidArtefacts`. A bad `artefacts-dir` raises `SEReleaseConfigInvalidArtefactsDir`.
- `tests/model/core/config/harness/config/test_release.py`: `TestHarnessConfigRelease`. Without a `release` key, `HarnessConfig.release is None`. With one, it holds a `ReleaseConfig`. An unknown key under `release` raises the `SEHarnessConfigUnknownKey` of `hscaffold.model.core.config.harness.config.exception`. A plain value for `credential-key` is accepted, since the key ends in `-key`.

A minimal valid HarnessConfig is `{"project": {"name": "demo"}, "languages": ["python"], "git": {"host": "github"}, "project-management": {"tool": "none"}, "ai-tools": [{"id": "claude-code", "scope": "project"}]}`.

Rules: AGENT.md "Tests": one `Test<Subject>` class per file, no `__init__.py`, sentence names, the specific exception in `pytest.raises`, `pytest.mark.parametrize` for cases, no mocks. Import exceptions from their `exception` package.

Interface (the tests and the code meet on it): Module hscaffold.model.core.config.release.enums (src/hscaffold/model/core/config/release/enums.py):
    @unique
    class ArtefactKind(StrEnum):
        ARCHIVE = "archive"
        BINARY = "binary"
        IMAGE = "image"
        PACKAGE = "package"

Module hscaffold.model.core.config.release.artefact.config (src/hscaffold/model/core/config/release/artefact/config.py):
    class ReleaseArtefactConfig(HarnessSection):   # hscaffold.model.core.config.harness_section.HarnessSection: frozen, extra keys refused, kebab-case keys
        SECTION: ClassVar[str] = "release.artefacts"
        NAME_PATTERN: ClassVar[str] = r"[A-Za-z0-9][A-Za-z0-9._-]*"
        SHELL_OPERATORS: ClassVar[Tuple[str, ...]] = ("&&", "||", "|", ";", "&", ">", ">>", "&lt;")
        name: str                          # key name, required, stripped, re.fullmatch(NAME_PATTERN)
        kind: ArtefactKind                 # key kind, required
        pack: Optional[str] = None         # key pack: the id of the language pack that builds a package
        folder: str = "."                  # key folder: relative POSIX folder the artefact is built in
        publish_to: Optional[str] = None   # key publish-to: the index or registry URL, None = not published
        credential_key: Optional[str] = None  # key credential-key: names a secret of the host, never holds one
        dockerfile: Optional[str] = None   # key dockerfile (image only): relative POSIX path, None = "Dockerfile"
        context: Optional[str] = None      # key context (image only): relative POSIX folder, None = "."
        image: Optional[str] = None        # key image (image only): the image name, tagged &lt;image>:&lt;version>
        registry: Optional[str] = None     # key registry (image only)
        command: Optional[str] = None      # key command (binary only): one command line
        outputs: List[str] = []            # key outputs (binary only): relative POSIX paths the command makes
        paths: List[str] = []              # key paths (archive only): relative POSIX files, folders or glob patterns

        @property
        def command_arguments(self) -> List[str]: ...   # shlex.split(command, posix=True), [] when command is None

    Validators (mode="before", None becomes the default):
        name -> SEReleaseArtefactConfigInvalidName (not a string, empty, or not matching NAME_PATTERN)
        kind -> SEReleaseArtefactConfigInvalidKind (not an ArtefactKind value)
        pack, publish_to, credential_key, image, registry -> SEReleaseArtefactConfigInvalidText (neither None nor a non-empty string; kept stripped)
        folder, dockerfile, context -> SEReleaseArtefactConfigInvalidPath (not a string, empty, holds a backslash or a ".." part, starts with "/" or "~", or has a drive letter)
        command -> SEReleaseArtefactConfigInvalidCommand (not a one-line string, an unclosed quote, or an argument in SHELL_OPERATORS; the message never quotes the command)
        outputs, paths -> SEReleaseArtefactConfigInvalidPaths (not a list of strings each passing the path rule)
        @model_validator(mode="after") -> SEReleaseArtefactConfigKindMismatch: a field its kind needs is missing (package: pack; image: image; binary: command and non-empty outputs; archive: non-empty paths), or a field of another kind is set (pack on a non-package; dockerfile, context, image or registry on a non-image; command or outputs on a non-binary; paths on a non-archive)

    Exceptions in release_artefact_config_exceptions.py, re-exported by hscaffold.model.core.config.release.artefact.exception in a sorted __all__, base first, each built (message, action) like those of src/hscaffold/model/core/config/board/exception/board_config_exceptions.py:
        SEInvalidReleaseArtefactConfigException (base)
        SEReleaseArtefactConfigInvalidCommand, SEReleaseArtefactConfigInvalidKind, SEReleaseArtefactConfigInvalidName, SEReleaseArtefactConfigInvalidPath, SEReleaseArtefactConfigInvalidPaths, SEReleaseArtefactConfigInvalidText, SEReleaseArtefactConfigKindMismatch (each a subclass of the base)

Module hscaffold.model.core.config.release.config (src/hscaffold/model/core/config/release/config.py):
    class ReleaseConfig(HarnessSection):
        SECTION: ClassVar[str] = "release"
        artefacts: List[ReleaseArtefactConfig] = []   # key artefacts, None -> []
        artefacts_dir: str = "artefacts"               # key artefacts-dir: relative POSIX folder, None -> "artefacts"
    Validators: artefacts not a list -> SEReleaseConfigInvalidArtefacts; artefacts_dir failing the path rule -> SEReleaseConfigInvalidArtefactsDir; @model_validator(mode="after"): two artefacts with the same name -> SEReleaseConfigInvalidArtefacts
    Exceptions in release_config_exceptions.py, re-exported by hscaffold.model.core.config.release.exception: SEInvalidReleaseConfigException (base), SEReleaseConfigInvalidArtefacts, SEReleaseConfigInvalidArtefactsDir

HarnessConfig (hscaffold.model.core.config.harness.config.config, src/hscaffold/model/core/config/harness/config/config.py) gains:
    release: Optional[ReleaseConfig] = Field(default=None, ...)   # key release, absent unless the file writes it
    @field_validator("release", mode="before") def validate_release(cls, value: JsonValue) -> Union[JsonValue, ReleaseConfig]   # None -> None, else the value, left to ReleaseConfig like validate_board
    A harness.yaml without release validates and dumps as it does today, as the board section does.

### <a id="k02"></a>K02: Tests of the release key of a languages entry

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/language/release/test_config.py`
- `tests/model/core/config/language/test_release.py`

**Done when:** Both files exist and `uv run ruff check tests/model/core/config/language/release tests/model/core/config/language/test_release.py` passes. `uv run pytest tests/model/core/config/language/release tests/model/core/config/language/test_release.py -n 2` fails only because the pinned module or field is missing, never on a syntax error.

**Brief:**

Write the tests, before the code, of the new optional `release` key of a `languages` entry of harness.yaml. The generic pack takes its version, build and publish commands from it, exactly as the interface pins it.

Specifications: REQ-T02-07 criterion 4 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the generic pack's version, build and publish commands are those its harness.yaml entry gives, and with none it builds no package. REQ-T02-06 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md). I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).

What to write:
- `tests/model/core/config/language/release/test_config.py`: `TestLanguageReleaseConfig` with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). Add:
  - `build` without `files`, or `files` without `build`, raises `SELanguageReleaseConfigInvalidFiles`.
  - `publish` without `build` raises `SELanguageReleaseConfigInvalidPublish`.
  - A file pattern `../x` or `/x` raises `SELanguageReleaseConfigInvalidFiles`.
  - `version_arguments("1.2.0")` of `{"command": "mvn versions:set -DnewVersion={version}"}` gives `["mvn", "versions:set", "-DnewVersion=1.2.0"]`, and gives `[]` when `version` is None.
  - A shell operator in a command raises the `SELanguageCommandConfigInvalidCommand` of `hscaffold.model.core.config.language.command.exception`.
- `tests/model/core/config/language/test_release.py`: `TestLanguageConfigRelease`.
  - An entry without `release` still dumps as its bare id, or as before.
  - An entry with `release` validates, holds a `LanguageReleaseConfig`, and dumps `release` after `commands` without None values.
  - It round-trips through `model_validate(model_dump(mode="json"))`.

Rules: AGENT.md "Tests": one `Test<Subject>` class per file, sentence names, specific exceptions, parametrize, no mocks.

Interface (the tests and the code meet on it): Module hscaffold.model.core.config.language.release.config (src/hscaffold/model/core/config/language/release/config.py):
    class LanguageReleaseConfig(HarnessSection):   # hscaffold.model.core.config.harness_section.HarnessSection
        SECTION: ClassVar[str] = "languages.release"
        VERSION_PLACEHOLDER: ClassVar[str] = "{version}"
        version: Optional[LanguageCommandConfig] = None   # key version: the command that writes a release's version
        build: Optional[LanguageCommandConfig] = None     # key build: the command that builds the package
        files: List[str] = []                             # key files: patterns of the files the build makes, relative to build.working_folder
        publish: Optional[LanguageCommandConfig] = None   # key publish: the command that publishes them
        (LanguageCommandConfig is hscaffold.model.core.config.language.command.config.LanguageCommandConfig: keys command and working-folder, property arguments -> List[str])

        def version_arguments(self, version: str) -> List[str]: ...   # the arguments of self.version with every VERSION_PLACEHOLDER replaced by version, [] when self.version is None

    Validators: files (mode="before", None -> []) -> SELanguageReleaseConfigInvalidFiles when it is not a list of non-empty relative POSIX patterns (no backslash, no ".." part, no leading "/" or "~", no drive letter)
    @model_validator(mode="after"): build set with files empty, or files set without build -> SELanguageReleaseConfigInvalidFiles; publish set without build -> SELanguageReleaseConfigInvalidPublish
    Exceptions in language_release_config_exceptions.py, re-exported by hscaffold.model.core.config.language.release.exception in a sorted __all__, base first, built (message, action) like src/hscaffold/model/core/config/language/exception/language_config_exceptions.py:
        SEInvalidLanguageReleaseConfigException (base), SELanguageReleaseConfigInvalidFiles, SELanguageReleaseConfigInvalidPublish

LanguageConfig (hscaffold.model.core.config.language.config, src/hscaffold/model/core/config/language/config.py) gains:
    release: Optional[LanguageReleaseConfig] = Field(default=None, ...)   # key release
    @field_validator("release", mode="before") def validate_release(cls, value: JsonValue) -> Union[JsonValue, LanguageReleaseConfig]   # None -> None, else the value
    serialize_entry: the bare id only when toolchain, commands and release are all None; otherwise the mapping as today, plus "release": self.release.model_dump(mode="json", exclude_none=True) written after "commands" when release is set.

### <a id="k03"></a>K03: Tests of the ReleaseArtefact and ArtefactFile models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/pack/release/artefact/test_artefact.py`
- `tests/model/module/board/release/artefact/file/test_file.py`

**Done when:** Both files exist and `uv run ruff check tests/model/extension/pack/release tests/model/module/board/release/artefact` passes. `uv run pytest tests/model/extension/pack/release tests/model/module/board/release/artefact -n 2` fails only because the pinned modules are missing, never on a syntax error.

**Brief:**

Write the tests, before the code, of two Pydantic models, exactly as the interface pins them. `ReleaseArtefact` is the package artefact a language pack returns. `ArtefactFile` is one built file and its SHA-256 checksum, as the engine records it.

Specifications: I-T02-01, "Data exchanged" (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): a `ReleaseArtefact` holds a name, a kind (`package`), a build command, file patterns, a publish command, the index it publishes to and its `credential-key`. REQ-T02-07 criterion 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md) and BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md): every artefact file has its SHA-256 checksum recorded. Security budget (docs/specs/05-non-functional/security.md).

What to write:
- `tests/model/extension/pack/release/artefact/test_artefact.py`: `TestReleaseArtefact` with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). The model is frozen. Parametrise the bad values: an empty build, a non-string argument, empty files, `../x` as a file or working folder, and kind `image` (only `package` is accepted). Each raises its own exception.
- `tests/model/module/board/release/artefact/file/test_file.py`: `TestArtefactFile` with the six model tests. A sha256 that is not 64 hex digits raises `SEArtefactFileInvalidSha256`. An upper-case digest is kept lower-case. A path `../x`, `/x` or `a\\b` raises `SEArtefactFileInvalidPath`. An empty artefact name raises `SEArtefactFileInvalidArtefact`.

Rules: AGENT.md "Tests". Import exceptions from their `exception` package.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.pack.release.artefact.artefact (src/hscaffold/model/extension/pack/release/artefact/artefact.py):
    class ReleaseArtefact(BaseModel):
        model_config = ConfigDict(extra="forbid", frozen=True)
        NAME_PATTERN: ClassVar[str] = r"[A-Za-z0-9][A-Za-z0-9._-]*"
        name: str                                  # non-empty, stripped, re.fullmatch(NAME_PATTERN)
        kind: ArtefactKind = ArtefactKind.PACKAGE  # hscaffold.model.core.config.release.enums.ArtefactKind; only PACKAGE accepted
        build: List[str]                           # the program and its arguments: non-empty list of non-empty strings, stripped
        working_folder: str = "."                  # relative POSIX folder (RelativePath().is_relative(value, allow_root=True) of hscaffold.model.extension.pack.relative.path.path), None -> "."
        files: List[str]                           # patterns of the files the build makes, relative to working_folder: non-empty list of relative POSIX patterns
        publish: List[str] = []                    # the publish command, [] = not published; a list of non-empty strings, None -> []
        publish_to: Optional[str] = None           # the index or registry URL, None or a non-empty stripped string
        credential_key: Optional[str] = None       # names a secret of the host, None or a non-empty stripped string
    Validators (mode="before") and their exceptions, in release_artefact_exceptions.py, re-exported by hscaffold.model.extension.pack.release.artefact.exception in a sorted __all__, base first, built (message, action) like src/hscaffold/model/extension/pack/ci/step/exception/ci_step_exceptions.py:
        SEInvalidReleaseArtefactException (base)
        SEReleaseArtefactInvalidBuild (build), SEReleaseArtefactInvalidCredentialKey (credential_key), SEReleaseArtefactInvalidFiles (files), SEReleaseArtefactInvalidKind (kind not PACKAGE or not an ArtefactKind value), SEReleaseArtefactInvalidName (name), SEReleaseArtefactInvalidPublish (publish), SEReleaseArtefactInvalidPublishTo (publish_to), SEReleaseArtefactInvalidWorkingFolder (working_folder)

Module hscaffold.model.module.board.release.artefact.file.file (src/hscaffold/model/module/board/release/artefact/file/file.py):
    class ArtefactFile(BaseModel):
        model_config = ConfigDict(extra="forbid", frozen=True)
        artefact: str   # the name of the artefact the file belongs to, non-empty, stripped
        path: str       # the file's relative POSIX path: no backslash, no ".." part, no leading "/" or "~", no drive letter
        sha256: str     # its SHA-256 digest: stripped and lower-cased, then exactly 64 characters of [0-9a-f]
    Exceptions in artefact_file_exceptions.py, re-exported by hscaffold.model.module.board.release.artefact.file.exception in a sorted __all__, base first:
        SEInvalidArtefactFileException (base), SEArtefactFileInvalidArtefact, SEArtefactFileInvalidPath, SEArtefactFileInvalidSha256

### <a id="k04"></a>K04: Tests of the two optional release operations of the pack interface

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/extension/pack/test_release.py`

**Done when:** The file exists and `uv run ruff check tests/extension/pack/test_release.py` passes. `uv run pytest tests/extension/pack/test_release.py -n 2` fails only because the operations or the `release` key are missing, never on a syntax error.

**Brief:**

Write the tests, before the code, of the two optional operations the `LanguagePack` interface gains, `release_version` and `release_artefacts`, and of the `configured` refusal of a `release` key, exactly as the interface pins them.

Specifications: REQ-T02-07 criterion 1 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): two optional operations with empty defaults, so that the interface version and the packs already written do not change. I-T02-01, Operations and Versioning (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): a new optional operation with a default keeps the version. The technical page docs/technical/interfaces/language-pack.md. BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md).

What to write, in `tests/extension/pack/test_release.py`, one class `TestReleaseOperations`:
- `release_version` and `release_artefacts` are neither in `LanguagePack.OPERATIONS`, nor in `LanguagePack.CONTRACT.operations`, nor in `LanguagePack.__abstractmethods__`.
- `LanguagePack.INTERFACE_VERSION == "1"`.
- The `FakeLanguagePack` of `tests/contract/language/pack/fake/pack.py` returns `[]` for both, and so does the base for any version and folders.
- `PythonPack().configured(config)` and `TypeScriptPack().configured(config)` raise `SELanguagePackCommandsRefusedError` (`hscaffold.model.extension.pack.exception`), naming the pack id, when their `languages` entry sets `release`, for example `{"id": "python", "release": {"build": {"command": "make dist"}, "files": ["dist/*"]}}`.
- Without a `release` key, `configured` still returns the pack itself.

Build the HarnessConfig as `tests/extension/pack/test_optional_operation.py` does: `{"project": {"name": "demo"}, "languages": [entry], "git": {"host": "github"}, "project-management": {"tool": "none"}, "ai-tools": [{"id": "claude-code", "scope": "project"}]}`.

The folder `tests/extension/pack/` holds 4 of its 5 Python files, so this file is its fifth and last. Rules: AGENT.md "Tests".

Interface (the tests and the code meet on it): src/hscaffold/extension/pack/pack.py, class LanguagePack(ABC). Two methods join the "Publicly Exposed Methods" banner, right after mergeable_files. They are not abstract and not in OPERATIONS. CONTRACT is unchanged and INTERFACE_VERSION stays "1":
    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...
        # The commands that write a release's version into the pack's manifests, one neutral step each. The base returns [].
    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...
        # The pack's package artefacts. The base returns [].
    def configured(self, config: HarnessConfig) -> LanguagePack: ...
        # Unchanged, but also raises SELanguagePackCommandsRefusedError (hscaffold.model.extension.pack.exception) when the pack's languages entry sets release (LanguageConfig.release is not None) and TAKES_COMMANDS is False. Its message names the pack id. Otherwise it returns self.
Uses:
    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = ".")
    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name: str, kind: ArtefactKind = PACKAGE, build: List[str], working_folder: str = ".", files: List[str], publish: List[str] = [], publish_to: Optional[str] = None, credential_key: Optional[str] = None)
    HarnessConfig: hscaffold.model.core.config.harness.config.config.HarnessConfig, with release: Optional[ReleaseConfig]
    LanguageConfig.release: Optional[LanguageReleaseConfig] (hscaffold.model.core.config.language.release.config.LanguageReleaseConfig: version, build, publish: Optional[LanguageCommandConfig], files: List[str])

### <a id="k05"></a>K05: Tests of the Python pack's release operations

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/extension/pack/python/release/test_release.py`

**Done when:** The file exists and `uv run ruff check tests/extension/pack/python/release` passes. `uv run pytest tests/extension/pack/python/release -n 2` fails only because the operations are not implemented, never on a syntax error.

**Brief:**

Write the tests, before the code, of `PythonPack.release_version` and `PythonPack.release_artefacts`, exactly as the interface pins them.

Specifications: REQ-T02-07 criterion 2 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the pack writes the version with `uv version 1.2.0`, builds the source and binary distributions with `uv build` into `dist/`, and publishes them with `uv publish` to the index the artefact names. I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md): `publish-to` is none by default. BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md).

What to write, in `tests/extension/pack/python/release/test_release.py`, one class `TestPythonRelease`, on a sample project config at release `1.2.0`:
- `release_version("1.2.0", [".", "packages/core"])` gives two `CiStep`s named `release-version`, with arguments `["uv", "version", "1.2.0"]`, in those working folders and in that order. With no folder it gives `[]`.
- `release_artefacts(config)`, for `release.artefacts` holding one python package (`folder: packages/core`, `publish-to: https://test.pypi.org/legacy/`, `credential-key: pypi-token-key`), a typescript package and an image, gives exactly one `ReleaseArtefact`. Its build is `["uv", "build", "--out-dir", "dist"]`, its working folder `packages/core`, its files `["dist/*.tar.gz", "dist/*.whl"]`, its publish `["uv", "publish", "--publish-url", "https://test.pypi.org/legacy/"]`, and it carries `publish_to` and `credential_key`.
- Without `publish-to`, `publish == []`.
- Without a `release` section, or with no python package, it gives `[]`.
- Two calls give the same answer.

Build the HarnessConfig from `{"project": {"name": "demo"}, "languages": ["python", "typescript"], "git": {"host": "github"}, "project-management": {"tool": "none"}, "ai-tools": [{"id": "claude-code", "scope": "project"}], "release": {...}}`. `tests/extension/pack/python/` is full (5 of 5), so the file goes in the new sub-folder `release/`. Rules: AGENT.md "Tests".

Interface (the tests and the code meet on it): src/hscaffold/extension/pack/python/python.py, class PythonPack(LanguagePack), overrides, under "Publicly Exposed Methods":
    RELEASE_VERSION_COMMAND: ClassVar[Tuple[str, ...]] = ("uv", "version")
    RELEASE_BUILD_COMMAND: ClassVar[Tuple[str, ...]] = ("uv", "build", "--out-dir", "dist")
    RELEASE_FILES: ClassVar[Tuple[str, ...]] = ("dist/*.tar.gz", "dist/*.whl")
    RELEASE_PUBLISH_COMMAND: ClassVar[Tuple[str, ...]] = ("uv", "publish", "--publish-url")
    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...
        # One CiStep per folder, in order: CiStep(name="release-version", arguments=["uv", "version", version], working_folder=folder). [] for no folder.
    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...
        # [] when config.release is None. Otherwise one ReleaseArtefact per entry of config.release.artefacts with kind ArtefactKind.PACKAGE and pack == "python", in order:
        #   ReleaseArtefact(name=entry.name, kind=ArtefactKind.PACKAGE, build=["uv", "build", "--out-dir", "dist"], working_folder=entry.folder,
        #                   files=["dist/*.tar.gz", "dist/*.whl"], publish=["uv", "publish", "--publish-url", entry.publish_to] if entry.publish_to else [],
        #                   publish_to=entry.publish_to, credential_key=entry.credential_key)
Uses:
    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name, arguments, tool_versions={}, working_folder=".")
    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name, kind, build, working_folder, files, publish, publish_to, credential_key)
    ArtefactKind: hscaffold.model.core.config.release.enums.ArtefactKind (ARCHIVE, BINARY, IMAGE, PACKAGE)
    ReleaseConfig.artefacts: List[ReleaseArtefactConfig] (hscaffold.model.core.config.release.artefact.config: name, kind, pack, folder, publish_to, credential_key, ...)
    HarnessConfig.release: Optional[ReleaseConfig]

### <a id="k06"></a>K06: Tests of the TypeScript pack's release operations

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/extension/pack/typescript/release/test_release.py`

**Done when:** The file exists and `uv run ruff check tests/extension/pack/typescript/release` passes. `uv run pytest tests/extension/pack/typescript/release -n 2` fails only because the operations are not implemented, never on a syntax error.

**Brief:**

Write the tests, before the code, of `TypeScriptPack.release_version` and `TypeScriptPack.release_artefacts`, exactly as the interface pins them.

Specifications: REQ-T02-07 criterion 3 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the pack writes the version with `pnpm version 1.2.0 --no-git-tag-version` in each package of the artefact, packs it with `pnpm pack`, and publishes it with `pnpm publish` to the registry the artefact names. I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md).

What to write, in `tests/extension/pack/typescript/release/test_release.py`, one class `TestTypeScriptRelease`, on a sample project config at release `1.2.0`:
- `release_version("1.2.0", ["packages/ui", "packages/api"])` gives one `CiStep` per folder, named `release-version`, with arguments `["pnpm", "version", "1.2.0", "--no-git-tag-version"]`, in that order.
- `release_artefacts(config)`, with a typescript package (`folder: packages/ui`, `publish-to: https://registry.npmjs.org/`) beside a python one, gives exactly one `ReleaseArtefact`. Its build is `["pnpm", "pack"]`, its working folder `packages/ui`, its files `["*.tgz"]`, and its publish `["pnpm", "publish", "--registry", "https://registry.npmjs.org/"]`.
- Without `publish-to`, `publish == []`. Without a `release` section, it gives `[]`.
- Two calls give the same answer.

Build the HarnessConfig from `{"project": {"name": "demo"}, "languages": ["python", "typescript"], "git": {"host": "github"}, "project-management": {"tool": "none"}, "ai-tools": [{"id": "claude-code", "scope": "project"}], "release": {...}}`. Rules: AGENT.md "Tests".

Interface (the tests and the code meet on it): src/hscaffold/extension/pack/typescript/typescript.py, class TypeScriptPack(LanguagePack), overrides, under "Publicly Exposed Methods":
    RELEASE_VERSION_COMMAND: ClassVar[Tuple[str, ...]] = ("pnpm", "version")
    RELEASE_VERSION_FLAGS: ClassVar[Tuple[str, ...]] = ("--no-git-tag-version",)
    RELEASE_BUILD_COMMAND: ClassVar[Tuple[str, ...]] = ("pnpm", "pack")
    RELEASE_FILES: ClassVar[Tuple[str, ...]] = ("*.tgz",)
    RELEASE_PUBLISH_COMMAND: ClassVar[Tuple[str, ...]] = ("pnpm", "publish", "--registry")
    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...
        # One CiStep per folder, in order: CiStep(name="release-version", arguments=["pnpm", "version", version, "--no-git-tag-version"], working_folder=folder). [] for no folder.
    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...
        # [] when config.release is None. Otherwise one ReleaseArtefact per entry of config.release.artefacts with kind ArtefactKind.PACKAGE and pack == "typescript", in order:
        #   ReleaseArtefact(name=entry.name, kind=ArtefactKind.PACKAGE, build=["pnpm", "pack"], working_folder=entry.folder, files=["*.tgz"],
        #                   publish=["pnpm", "publish", "--registry", entry.publish_to] if entry.publish_to else [],
        #                   publish_to=entry.publish_to, credential_key=entry.credential_key)
Uses:
    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name, arguments, tool_versions={}, working_folder=".")
    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name, kind, build, working_folder, files, publish, publish_to, credential_key)
    ArtefactKind: hscaffold.model.core.config.release.enums.ArtefactKind (ARCHIVE, BINARY, IMAGE, PACKAGE)
    ReleaseConfig.artefacts: List[ReleaseArtefactConfig] (hscaffold.model.core.config.release.artefact.config: name, kind, pack, folder, publish_to, credential_key, ...)
    HarnessConfig.release: Optional[ReleaseConfig]

### <a id="k07"></a>K07: Tests of the generic pack's release operations

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/extension/pack/generic/release/test_release.py`

**Done when:** The file exists and `uv run ruff check tests/extension/pack/generic/release` passes. `uv run pytest tests/extension/pack/generic/release -n 2` fails only because the operations or the `release` key are missing, never on a syntax error.

**Brief:**

Write the tests, before the code, of `GenericPack.release_version` and `GenericPack.release_artefacts`, exactly as the interface pins them.

Specifications: REQ-T02-07 criterion 4 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the generic pack's version, build and publish commands are those its harness.yaml entry gives, and with none it builds no package. REQ-T02-06 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md). I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md).

What to write, in `tests/extension/pack/generic/release/test_release.py`, one class `TestGenericRelease`. Use an entry `{"id": "generic", "release": {"version": {"command": "mvn versions:set -DnewVersion={version}", "working-folder": "app"}, "build": {"command": "mvn package", "working-folder": "app"}, "files": ["target/*.jar"], "publish": {"command": "mvn deploy", "working-folder": "app"}}}` and a `release.artefacts` entry `{"name": "jar", "kind": "package", "pack": "generic"}`:
- `GenericPack().configured(config).release_version("1.2.0", ["."])` gives one step named `release-version`, with arguments `["mvn", "versions:set", "-DnewVersion=1.2.0"]`, in `app`.
- `release_artefacts(config)` gives one `ReleaseArtefact`, built `["mvn", "package"]` in `app`, with files `["target/*.jar"]` and publish `["mvn", "deploy"]`.
- An entry with no `release`, or a bare `generic`, gives `[]` for both: no package is built.
- An entry with `build` and `files` but no `publish` gives `publish == []`.
- `configured` accepts the `release` key, since the pack takes its commands.
- The five commands and `lacks()` are unchanged by a `release` key.

Build the HarnessConfig from `{"project": {"name": "demo"}, "languages": [entry], "git": {"host": "github"}, "project-management": {"tool": "none"}, "ai-tools": [{"id": "claude-code", "scope": "project"}], "release": {"artefacts": [...]}}`. `tests/extension/pack/generic/` holds 4 of its 5 files, so the file goes in the new sub-folder `release/`. Rules: AGENT.md "Tests".

Interface (the tests and the code meet on it): src/hscaffold/extension/pack/generic/generic.py, class GenericPack(LanguagePack), overrides, under "Publicly Exposed Methods":
    RELEASE_VERSION_STEP: ClassVar[str] = "release-version"
    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...
        # [] when self.declared is None, self.declared.release is None or its version is None. Otherwise one step:
        #   CiStep(name="release-version", arguments=self.declared.release.version_arguments(version), working_folder=self.declared.release.version.working_folder)
        # The folders are not used: the entry's working-folder says where the command runs.
    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...
        # entry = the languages entry of config with id "generic". [] when there is none, when entry.release is None or entry.release.build is None, or when config.release is None.
        # Otherwise one ReleaseArtefact per entry of config.release.artefacts with kind ArtefactKind.PACKAGE and pack == "generic", in order:
        #   ReleaseArtefact(name=artefact.name, kind=ArtefactKind.PACKAGE, build=entry.release.build.arguments, working_folder=entry.release.build.working_folder,
        #                   files=list(entry.release.files), publish=entry.release.publish.arguments if entry.release.publish else [],
        #                   publish_to=artefact.publish_to, credential_key=artefact.credential_key)
    configured(config) is unchanged: it returns GenericPack(entry) and accepts an entry with release.
Uses:
    LanguageConfig.release: Optional[LanguageReleaseConfig] (hscaffold.model.core.config.language.release.config.LanguageReleaseConfig: version, build, publish: Optional[LanguageCommandConfig]; files: List[str]; VERSION_PLACEHOLDER = "{version}"; def version_arguments(self, version: str) -> List[str])
    LanguageCommandConfig: command, working_folder, property arguments -> List[str]
    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name, arguments, tool_versions={}, working_folder=".")
    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name, kind, build, working_folder, files, publish, publish_to, credential_key)
    ArtefactKind: hscaffold.model.core.config.release.enums.ArtefactKind
    HarnessConfig.release: Optional[ReleaseConfig], ReleaseConfig.artefacts: List[ReleaseArtefactConfig]

### <a id="k08"></a>K08: Tests of the artefact errors and the neutral build steps

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/module/board/release/artefact/exception/test_artefact_errors.py`
- `tests/module/board/release/artefact/step/test_step.py`
- `tests/module/board/release/artefact/step/stand_in_pack.py`

**Done when:** The three files exist and `uv run ruff check tests/module/board/release/artefact/exception tests/module/board/release/artefact/step` passes. `uv run pytest tests/module/board/release/artefact/exception tests/module/board/release/artefact/step -n 2` fails only because the pinned modules are missing, never on a syntax error.

**Brief:**

Write the tests, before the code, of the error family of the release artefacts and of `ArtefactSteps`, which renders a release's version and build steps as neutral `CiStep`s, exactly as the interface pins them.

Specifications: REQ-T02-07 criteria 5 and 6 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): an image is built with `docker buildx build`, tagged `<image>:<version>`; a binary runs the project's command. FL-F6-03 step 6 (docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md): the version is written into each manifest, then every artefact is built. UC-F6-11 steps 7 and 8 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). D62 (docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md).

What to write:
- `tests/module/board/release/artefact/exception/test_artefact_errors.py`: `TestArtefactErrors`. Every error subclasses `SEArtefactError`, which subclasses the `SEError` of `hscaffold.core.exception`. Each has its pinned `EXIT_CODE` (`ExitCode` of `hscaffold.core.exception.enums`). `__all__` is sorted.
- `tests/module/board/release/artefact/step/stand_in_pack.py`: one class `StandInPack(FakeLanguagePack)` (from `tests.contract.language.pack.fake.pack`). It keeps the fake's id `fake` and overrides `release_version` (one step `release-version`, `["fake-version", version]`, per folder) and `release_artefacts` (one `ReleaseArtefact` per `package` entry with `pack: fake`, built `["fake-build"]` in its folder, files `["out/*"]`).
- `tests/module/board/release/artefact/step/test_step.py`: `TestArtefactSteps`, on a sample config:
  - An image `{name: app-image, kind: image, image: ghcr.io/acme/app, folder: ., dockerfile: docker/Dockerfile, context: .}` gives `["docker", "buildx", "build", "--file", "docker/Dockerfile", "--tag", "ghcr.io/acme/app:1.2.0", "."]`. Without dockerfile and context it uses `Dockerfile` and `.`.
  - A binary gives its `command_arguments` in its folder.
  - An archive gives no step.
  - A `fake` package gives the stand-in's version step, then its build step named `build-<name>`, and the build steps follow `release.artefacts` order.
  - `steps` is `version_steps + build_steps`.
  - No `release` section gives `[]`.
  - A version `1.2` raises the `SEReleaseVersionRefused` of `hscaffold.module.board.release.exception`.
  - A package whose pack is not among `packs`, or whose pack returns no artefact of its name, raises `SEArtefactPackMissingError`.
  - The same input gives the same steps.

Build the HarnessConfig from `{"project": {"name": "demo"}, "languages": [], "git": {"host": "github"}, "project-management": {"tool": "none"}, "ai-tools": [{"id": "claude-code", "scope": "project"}], "release": {"artefacts": [...]}}`. Rules: AGENT.md "Tests": a helper class gets its own file, no mocks.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.artefact.exception (src/hscaffold/module/board/release/artefact/exception/__init__.py re-exports artefact_errors.py in a sorted __all__):
    class SEArtefactError(SEError)                       # hscaffold.core.exception.SEError; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE; "Base class for every error raised while building a release's artefacts."
    class SEArtefactFileMissingError(SEArtefactError)        # EXIT_CODE = ExitCode.FAILURE: a path, output or pattern gives no file, or a file is outside its root
    class SEArtefactMetadataUnreadableError(SEArtefactError) # EXIT_CODE = ExitCode.FAILURE: a package file whose metadata cannot be read
    class SEArtefactPackMissingError(SEArtefactError)        # EXIT_CODE = ExitCode.USAGE: a package artefact whose pack is not given, or whose pack returns no artefact of its name
    class SEArtefactVersionMismatchError(SEArtefactError)    # EXIT_CODE = ExitCode.FAILURE: a file whose name or metadata gives another version than the release's
    Each is built (message, action), like SEReleaseError of src/hscaffold/module/board/release/exception/release_errors.py.

Module hscaffold.module.board.release.artefact.step.step (src/hscaffold/module/board/release/artefact/step/step.py):
    class ArtefactSteps:
        DOCKER_BUILD: ClassVar[Tuple[str, ...]] = ("docker", "buildx", "build")
        DEFAULT_DOCKERFILE: ClassVar[str] = "Dockerfile"
        DEFAULT_CONTEXT: ClassVar[str] = "."
        BUILD_PREFIX: ClassVar[str] = "build-"
        def __init__(self, logger: Optional[Logger] = None) -> None
        def version_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]
            # Checks version with ReleaseVersions().parse (hscaffold.module.board.release.version.version), raising SEReleaseVersionRefused. [] when config.release is None.
            # For each pack, in the order given: folders = the folder of every config.release.artefacts entry with kind PACKAGE and pack == pack.describe().id, de-duplicated in order.
            # When there are folders, extends with pack.release_version(version, folders).
        def build_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]
            # Checks version the same way. [] when config.release is None. One step per config.release.artefacts entry, in its order, chosen with match/case on entry.kind:
            #   PACKAGE: the pack of packs with describe().id == entry.pack, and the ReleaseArtefact of pack.release_artefacts(config) named entry.name; either missing raises SEArtefactPackMissingError.
            #            CiStep(name="build-" + entry.name, arguments=artefact.build, working_folder=artefact.working_folder)
            #   IMAGE:   CiStep(name="build-" + entry.name, arguments=["docker", "buildx", "build", "--file", entry.dockerfile or "Dockerfile", "--tag", f"{entry.image}:{version}", entry.context or "."], working_folder=entry.folder)
            #   BINARY:  CiStep(name="build-" + entry.name, arguments=entry.command_arguments, working_folder=entry.folder)
            #   ARCHIVE: no step, since ArtefactArchive makes it
        def steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]   # version_steps + build_steps
Uses:
    LanguagePack (hscaffold.extension.pack.pack): describe().id, release_version(version: str, folders: Sequence[str]) -> List[CiStep], release_artefacts(config: HarnessConfig) -> List[ReleaseArtefact]
    CiStep (hscaffold.model.extension.pack.ci.step.step): name, arguments, tool_versions, working_folder
    ReleaseArtefact (hscaffold.model.extension.pack.release.artefact.artefact): name, kind, build, working_folder, files, publish, publish_to, credential_key
    ReleaseArtefactConfig (hscaffold.model.core.config.release.artefact.config): name, kind, pack, folder, publish_to, credential_key, dockerfile, context, image, registry, command, outputs, paths, property command_arguments
    ArtefactKind (hscaffold.model.core.config.release.enums): ARCHIVE, BINARY, IMAGE, PACKAGE
    HarnessConfig.release: Optional[ReleaseConfig] (artefacts, artefacts_dir)

### <a id="k09"></a>K09: Tests of the archives and the binary outputs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/module/board/release/artefact/archive/test_archive.py`
- `tests/module/board/release/artefact/output/test_output.py`

**Done when:** Both files exist and `uv run ruff check tests/module/board/release/artefact/archive tests/module/board/release/artefact/output` passes. `uv run pytest tests/module/board/release/artefact/archive tests/module/board/release/artefact/output -n 2` fails only because the pinned modules are missing, never on a syntax error.

**Brief:**

Write the tests, before the code, of `ArtefactArchive` and `ArtefactOutputs`, exactly as the interface pins them. `ArtefactArchive` makes an archive artefact as a `.tar.gz` and a `.zip` of its paths. `ArtefactOutputs` takes a binary artefact's outputs, each named with the version.

Specifications: REQ-T02-07 criterion 6 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the engine makes a `.tar.gz` and a `.zip` of the paths, or runs the project's command and takes its outputs, each named with the version. BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). Platforms budget (docs/specs/05-non-functional/platforms.md): the bytes of the same generated files never differ between two systems.

What to write, on a sample project in `tmp_path`:
- `tests/module/board/release/artefact/archive/test_archive.py`: `TestArtefactArchive`.
  - `make` writes `<name>-1.2.0.tar.gz` and `<name>-1.2.0.zip` in `out_dir` (created if missing) and returns them in that order.
  - Both hold the same members, each `<name>-1.2.0/<member>`, sorted: a listed file, every file below a listed folder, and every file a glob pattern matches.
  - Two runs, and two copies of the project in different folders with different file times, give byte-identical archives.
  - Every tar member has mtime 315532800, uid and gid 0, empty uname and gname, and mode 0o644. Every zip entry has date `(1980, 1, 1, 0, 0, 0)` and create_system 3.
  - A path that gives no file raises `SEArtefactFileMissingError`.
  - `members` lists the relative POSIX paths.
- `tests/module/board/release/artefact/output/test_output.py`: `TestArtefactOutputs`.
  - `versioned_name`, parametrised: `app` gives `app-1.2.0`, `app.exe` gives `app-1.2.0.exe`, `tool.tar.gz` gives `tool-1.2.0.tar.gz`, and `app-1.2.0.exe` is unchanged.
  - `collect` copies each output, byte for byte, into `out_dir` under its versioned name, in order.
  - A missing output raises `SEArtefactFileMissingError`.

Build the `ReleaseArtefactConfig`s with `model_validate` of `{"name": "docs", "kind": "archive", "paths": [...]}` and `{"name": "cli", "kind": "binary", "command": "make cli", "outputs": ["bin/app"]}`. Rules: AGENT.md "Tests". Use real files with `encoding="utf-8"` and no mocks.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.artefact.archive.archive (src/hscaffold/module/board/release/artefact/archive/archive.py):
    class ArtefactArchive:
        TIMESTAMP_S: ClassVar[int] = 315532800          # 1980-01-01T00:00:00Z, the mtime of every member
        ZIP_DATE: ClassVar[Tuple[int, int, int, int, int, int]] = (1980, 1, 1, 0, 0, 0)
        FILE_MODE: ClassVar[int] = 0o644
        ZIP_SYSTEM: ClassVar[int] = 3
        SUFFIXES: ClassVar[Tuple[str, ...]] = (".tar.gz", ".zip")
        def __init__(self, logger: Optional[Logger] = None) -> None
        def members(self, root: Path, artefact: ReleaseArtefactConfig) -> List[str]
            # The POSIX paths, relative to root / artefact.folder, of every file artefact.paths give: a file, every file below a folder, or every file a glob pattern matches. Sorted, de-duplicated.
            # Raises SEArtefactFileMissingError when a path gives no file.
        def make(self, root: Path, artefact: ReleaseArtefactConfig, version: str, out_dir: Path) -> List[Path]
            # Creates out_dir and writes out_dir / f"{artefact.name}-{version}.tar.gz" and out_dir / f"{artefact.name}-{version}.zip". Returns [tar_gz, zip].
            # Every member is named f"{artefact.name}-{version}/{member}", in the order of members(), with its bytes read unchanged.
            # Same bytes on every system and every run: tar members with mtime TIMESTAMP_S, uid 0, gid 0, uname "", gname "", mode FILE_MODE; gzip header mtime 0 and no file name;
            # zip entries with date_time ZIP_DATE, create_system ZIP_SYSTEM, external_attr FILE_MODE &lt;&lt; 16, ZIP_DEFLATED.
            # Raises SEArtefactFileMissingError (from members).

Module hscaffold.module.board.release.artefact.output.output (src/hscaffold/module/board/release/artefact/output/output.py):
    class ArtefactOutputs:
        def __init__(self, logger: Optional[Logger] = None) -> None
        def versioned_name(self, name: str, version: str) -> str
            # name unchanged when it already holds version. Otherwise f"-{version}" goes before the first suffix of a name whose dot is not its first character ("app.exe" -> "app-1.2.0.exe", "tool.tar.gz" -> "tool-1.2.0.tar.gz"), or at its end ("app" -> "app-1.2.0").
        def collect(self, root: Path, artefact: ReleaseArtefactConfig, version: str, out_dir: Path) -> List[Path]
            # Creates out_dir. Copies each of artefact.outputs (relative to root / artefact.folder), in order and byte for byte, to out_dir / versioned_name(Path(output).name, version). Returns the copies in order.
            # Raises SEArtefactFileMissingError for an output that is not a file.
Uses:
    ReleaseArtefactConfig (hscaffold.model.core.config.release.artefact.config): name, kind, folder, outputs, paths, ...
    SEArtefactFileMissingError (hscaffold.module.board.release.artefact.exception), a subclass of SEArtefactError(SEError), built (message, action)

### <a id="k10"></a>K10: Tests of the checksums and the version check of built files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/module/board/release/artefact/checksum/test_checksum.py`
- `tests/module/board/release/artefact/version/test_version.py`

**Done when:** Both files exist and `uv run ruff check tests/module/board/release/artefact/checksum tests/module/board/release/artefact/version` passes. `uv run pytest tests/module/board/release/artefact/checksum tests/module/board/release/artefact/version -n 2` fails only because the pinned modules are missing, never on a syntax error.

**Brief:**

Write the tests, before the code, of `ArtefactChecksums` and `ArtefactVersionCheck`, exactly as the interface pins them. `ArtefactChecksums` finds the built files of an artefact, records the SHA-256 checksum of each and writes `sha256sums.txt`. `ArtefactVersionCheck` refuses a built file whose name or metadata gives another version than the release's.

Specifications: REQ-T02-07 criterion 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): every built file has its SHA-256 checksum recorded, and a file whose name or metadata gives another version than the release's is refused. BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 step 8 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). Security budget (docs/specs/05-non-functional/security.md): artefacts without a checksum, 0. Platforms budget (docs/specs/05-non-functional/platforms.md).

What to write, on sample files in `tmp_path`:
- `tests/module/board/release/artefact/checksum/test_checksum.py`: `TestArtefactChecksums`.
  - `find(folder, ["dist/*.whl", "dist/*.tar.gz"])` gives the matching files sorted. A pattern that matches nothing raises `SEArtefactFileMissingError`.
  - `record("pkg", files, root)` gives one `ArtefactFile` per file, in order, with its POSIX path relative to root and `hashlib.sha256` of its bytes. A missing file, or one outside root, raises `SEArtefactFileMissingError`.
  - `write(files, out_dir)` writes `out_dir/sha256sums.txt`, one `<sha256>  <path>` line per file sorted by path, with `\n` endings read back as bytes, and returns its path. Two writes give the same bytes.
- `tests/module/board/release/artefact/version/test_version.py`: `TestArtefactVersionCheck`.
  - `name_versions`, parametrised: `demo-1.2.0-py3-none-any.whl` gives `["1.2.0"]`, `demo-1.2.0.tar.gz` gives `["1.2.0"]`, `app` gives `[]`, `lib-x86_64.so` gives `[]`.
  - `metadata_version` reads `Version:` from a sample wheel's `demo-1.2.0.dist-info/METADATA` (built with zipfile), from a sample sdist's `demo-1.2.0/PKG-INFO` (built with tarfile), and `version` from a sample npm tarball's `package/package.json`. It gives None for another file, or for a `.tar.gz` without `PKG-INFO`. A `.whl` that is no zip raises `SEArtefactMetadataUnreadableError`.
  - `check(files, "1.2.0")` passes for matching files. It raises `SEArtefactVersionMismatchError`, naming the file, for `demo-1.3.0.tar.gz`, and for a wheel named `1.2.0` whose METADATA says `1.1.0`.

Import `ArtefactFile` from `hscaffold.model.module.board.release.artefact.file.file`. Rules: AGENT.md "Tests". Use real files and no mocks.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.artefact.checksum.checksum (src/hscaffold/module/board/release/artefact/checksum/checksum.py):
    class ArtefactChecksums:
        FILE_NAME: ClassVar[str] = "sha256sums.txt"
        CHUNK_SIZE_BYTES: ClassVar[int] = 1048576
        def __init__(self, logger: Optional[Logger] = None) -> None
        def find(self, folder: Path, patterns: Sequence[str]) -> List[Path]
            # Every file below folder that a pattern matches (Path.glob), sorted by POSIX path, de-duplicated. Raises SEArtefactFileMissingError when a pattern matches no file.
        def record(self, artefact: str, files: Sequence[Path], root: Path) -> List[ArtefactFile]
            # One ArtefactFile(artefact=artefact, path=&lt;POSIX path relative to root>, sha256=&lt;lower-case hex SHA-256 of its bytes, read in CHUNK_SIZE_BYTES chunks>) per file, in the order given.
            # Raises SEArtefactFileMissingError for a file that does not exist or is outside root.
        def write(self, files: Sequence[ArtefactFile], out_dir: Path) -> Path
            # Creates out_dir and writes out_dir / FILE_NAME: one line f"{file.sha256}  {file.path}\n" per file, sorted by path, in UTF-8 with "\n" line endings on every system. Returns its path.

Module hscaffold.module.board.release.artefact.version.version (src/hscaffold/module/board/release/artefact/version/version.py):
    class ArtefactVersionCheck:
        VERSION_PATTERN: ClassVar[str] = r"(?&lt;![0-9.])[0-9]+\.[0-9]+\.[0-9]+(?![0-9]|\.[0-9])"
        def __init__(self, logger: Optional[Logger] = None) -> None
        def name_versions(self, name: str) -> List[str]
            # Every match of VERSION_PATTERN in a file name, in order.
        def metadata_version(self, file: Path) -> Optional[str]
            # ".whl": the "Version:" line of its "*.dist-info/METADATA". ".tar.gz": the "Version:" line of a "PKG-INFO" one folder deep, or None when there is none.
            # ".tgz": the "version" of "package/package.json". Any other file: None.
            # Raises SEArtefactMetadataUnreadableError for a .whl, .tar.gz or .tgz that is no readable archive, or whose metadata file holds no version.
        def check(self, files: Sequence[Path], version: str) -> None
            # Raises SEArtefactVersionMismatchError, naming the file, for the first file whose name holds a version other than version, or whose metadata_version is not None and differs from version.
Uses:
    ArtefactFile (hscaffold.model.module.board.release.artefact.file.file): artefact: str, path: str, sha256: str (64 lower-case hex)
    SEArtefactFileMissingError, SEArtefactMetadataUnreadableError, SEArtefactVersionMismatchError (hscaffold.module.board.release.artefact.exception), subclasses of SEArtefactError(SEError), built (message, action)

### <a id="k11"></a>K11: The release section models of harness.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K13](#k13), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/release/__init__.py`
- `src/hscaffold/model/core/config/release/enums.py`
- `src/hscaffold/model/core/config/release/config.py`
- `src/hscaffold/model/core/config/release/exception/__init__.py`
- `src/hscaffold/model/core/config/release/exception/release_config_exceptions.py`
- `src/hscaffold/model/core/config/release/artefact/__init__.py`
- `src/hscaffold/model/core/config/release/artefact/config.py`
- `src/hscaffold/model/core/config/release/artefact/exception/__init__.py`
- `src/hscaffold/model/core/config/release/artefact/exception/release_artefact_config_exceptions.py`
- `src/hscaffold/model/core/config/harness/config/config.py`
- `tests/model/core/config/harness/config/test_config.py`

**Done when:** `uv run pytest tests/model/core/config -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/core/config` and `uv run mypy src/hscaffold/model/core/config`.

**Brief:**

Implement the models of the `release` section of harness.yaml and add the section to `HarnessConfig`, exactly as the interface pins them, so that the tests K01 wrote pass.

Specifications: E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md): each artefact of `release.artefacts` has a `name`, a `kind` (`package`, `image`, `binary` or `archive`), what builds it (a language pack and its folder for a package, the project's settings for the other kinds), `publish-to` (none by default) and a `credential-key` that names a secret and never holds one. I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): the `release` section's `artefacts` and `artefacts-dir`. REQ-T02-07 criteria 5 and 6 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md).

How:
- Follow `src/hscaffold/model/core/config/board/` as the pattern: a `HarnessSection` model, its exceptions grouped in one file, base first and the others sorted, re-exported by `exception/__init__.py` in a sorted `__all__`.
- AGENT.md "Pydantic models": every field has a `Field(description=...)` and a `validate_<field>` (`mode="before"`) that raises its own exception. None becomes the default. Strings are stripped. A `bool` is refused where a string is expected.
- The enum goes in `release/enums.py`, with `@unique` and its members under `Attributes:`.
- Models never log, import only `hscaffold.model` and `hscaffold.core.exception`, and have no `@classmethod`.
- Add `release` to `HarnessConfig` exactly as `board` is: the field, `validate_release`, and its line under `Attributes:`. A file without `release` must behave and dump as today.
- If another test of `tests/` compares HarnessConfig's fields with a page and now fails, report it in `blocked_by` instead of changing that page.

Interface (the tests and the code meet on it): Module hscaffold.model.core.config.release.enums (src/hscaffold/model/core/config/release/enums.py):
    @unique
    class ArtefactKind(StrEnum):
        ARCHIVE = "archive"
        BINARY = "binary"
        IMAGE = "image"
        PACKAGE = "package"

Module hscaffold.model.core.config.release.artefact.config (src/hscaffold/model/core/config/release/artefact/config.py):
    class ReleaseArtefactConfig(HarnessSection):   # hscaffold.model.core.config.harness_section.HarnessSection: frozen, extra keys refused, kebab-case keys
        SECTION: ClassVar[str] = "release.artefacts"
        NAME_PATTERN: ClassVar[str] = r"[A-Za-z0-9][A-Za-z0-9._-]*"
        SHELL_OPERATORS: ClassVar[Tuple[str, ...]] = ("&&", "||", "|", ";", "&", ">", ">>", "&lt;")
        name: str                          # key name, required, stripped, re.fullmatch(NAME_PATTERN)
        kind: ArtefactKind                 # key kind, required
        pack: Optional[str] = None         # key pack: the id of the language pack that builds a package
        folder: str = "."                  # key folder: relative POSIX folder the artefact is built in
        publish_to: Optional[str] = None   # key publish-to: the index or registry URL, None = not published
        credential_key: Optional[str] = None  # key credential-key: names a secret of the host, never holds one
        dockerfile: Optional[str] = None   # key dockerfile (image only): relative POSIX path, None = "Dockerfile"
        context: Optional[str] = None      # key context (image only): relative POSIX folder, None = "."
        image: Optional[str] = None        # key image (image only): the image name, tagged &lt;image>:&lt;version>
        registry: Optional[str] = None     # key registry (image only)
        command: Optional[str] = None      # key command (binary only): one command line
        outputs: List[str] = []            # key outputs (binary only): relative POSIX paths the command makes
        paths: List[str] = []              # key paths (archive only): relative POSIX files, folders or glob patterns

        @property
        def command_arguments(self) -> List[str]: ...   # shlex.split(command, posix=True), [] when command is None

    Validators (mode="before", None becomes the default):
        name -> SEReleaseArtefactConfigInvalidName (not a string, empty, or not matching NAME_PATTERN)
        kind -> SEReleaseArtefactConfigInvalidKind (not an ArtefactKind value)
        pack, publish_to, credential_key, image, registry -> SEReleaseArtefactConfigInvalidText (neither None nor a non-empty string; kept stripped)
        folder, dockerfile, context -> SEReleaseArtefactConfigInvalidPath (not a string, empty, holds a backslash or a ".." part, starts with "/" or "~", or has a drive letter)
        command -> SEReleaseArtefactConfigInvalidCommand (not a one-line string, an unclosed quote, or an argument in SHELL_OPERATORS; the message never quotes the command)
        outputs, paths -> SEReleaseArtefactConfigInvalidPaths (not a list of strings each passing the path rule)
        @model_validator(mode="after") -> SEReleaseArtefactConfigKindMismatch: a field its kind needs is missing (package: pack; image: image; binary: command and non-empty outputs; archive: non-empty paths), or a field of another kind is set (pack on a non-package; dockerfile, context, image or registry on a non-image; command or outputs on a non-binary; paths on a non-archive)

    Exceptions in release_artefact_config_exceptions.py, re-exported by hscaffold.model.core.config.release.artefact.exception in a sorted __all__, base first, each built (message, action) like those of src/hscaffold/model/core/config/board/exception/board_config_exceptions.py:
        SEInvalidReleaseArtefactConfigException (base)
        SEReleaseArtefactConfigInvalidCommand, SEReleaseArtefactConfigInvalidKind, SEReleaseArtefactConfigInvalidName, SEReleaseArtefactConfigInvalidPath, SEReleaseArtefactConfigInvalidPaths, SEReleaseArtefactConfigInvalidText, SEReleaseArtefactConfigKindMismatch (each a subclass of the base)

Module hscaffold.model.core.config.release.config (src/hscaffold/model/core/config/release/config.py):
    class ReleaseConfig(HarnessSection):
        SECTION: ClassVar[str] = "release"
        artefacts: List[ReleaseArtefactConfig] = []   # key artefacts, None -> []
        artefacts_dir: str = "artefacts"               # key artefacts-dir: relative POSIX folder, None -> "artefacts"
    Validators: artefacts not a list -> SEReleaseConfigInvalidArtefacts; artefacts_dir failing the path rule -> SEReleaseConfigInvalidArtefactsDir; @model_validator(mode="after"): two artefacts with the same name -> SEReleaseConfigInvalidArtefacts
    Exceptions in release_config_exceptions.py, re-exported by hscaffold.model.core.config.release.exception: SEInvalidReleaseConfigException (base), SEReleaseConfigInvalidArtefacts, SEReleaseConfigInvalidArtefactsDir

HarnessConfig (hscaffold.model.core.config.harness.config.config, src/hscaffold/model/core/config/harness/config/config.py) gains:
    release: Optional[ReleaseConfig] = Field(default=None, ...)   # key release, absent unless the file writes it
    @field_validator("release", mode="before") def validate_release(cls, value: JsonValue) -> Union[JsonValue, ReleaseConfig]   # None -> None, else the value, left to ReleaseConfig like validate_board
    A harness.yaml without release validates and dumps as it does today, as the board section does.

### <a id="k12"></a>K12: The release key of a languages entry

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K15](#k15), [K18](#k18), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/language/release/__init__.py`
- `src/hscaffold/model/core/config/language/release/config.py`
- `src/hscaffold/model/core/config/language/release/exception/__init__.py`
- `src/hscaffold/model/core/config/language/release/exception/language_release_config_exceptions.py`
- `src/hscaffold/model/core/config/language/config.py`

**Done when:** `uv run pytest tests/model/core/config/language tests/extension/pack/generic/test_unchanged.py tests/extension/pack/generic/test_operations.py -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/core/config/language` and `uv run mypy src/hscaffold/model/core/config/language`.

**Brief:**

Implement `LanguageReleaseConfig` and the optional `release` key of `LanguageConfig`, exactly as the interface pins them, so that the tests K02 wrote pass. The generic pack reads its version, build and publish commands from this key.

Specifications: REQ-T02-07 criterion 4 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the generic pack's version, build and publish commands are those its harness.yaml entry gives, and with none it builds no package. REQ-T02-06 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md): the generic pack takes its commands from the project's `harness.yaml`. I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).

How:
- Follow `src/hscaffold/model/core/config/language/command/` as the pattern: a `HarnessSection` model, its grouped exceptions file, base first, re-exported in a sorted `__all__`.
- AGENT.md "Pydantic models": a `Field(description=...)` and a `validate_<field>` per field. Models never log, import only `hscaffold.model` and `hscaffold.core.exception`, and have no `@classmethod`.
- In `LanguageConfig`, add the field, `validate_release`, its line under `Attributes:`, and the `serialize_entry` change.
- Entries without `release` must dump exactly as today, which `tests/model/core/config/language` and `tests/extension/pack/generic` check.

Interface (the tests and the code meet on it): Module hscaffold.model.core.config.language.release.config (src/hscaffold/model/core/config/language/release/config.py):
    class LanguageReleaseConfig(HarnessSection):   # hscaffold.model.core.config.harness_section.HarnessSection
        SECTION: ClassVar[str] = "languages.release"
        VERSION_PLACEHOLDER: ClassVar[str] = "{version}"
        version: Optional[LanguageCommandConfig] = None   # key version: the command that writes a release's version
        build: Optional[LanguageCommandConfig] = None     # key build: the command that builds the package
        files: List[str] = []                             # key files: patterns of the files the build makes, relative to build.working_folder
        publish: Optional[LanguageCommandConfig] = None   # key publish: the command that publishes them
        (LanguageCommandConfig is hscaffold.model.core.config.language.command.config.LanguageCommandConfig: keys command and working-folder, property arguments -> List[str])

        def version_arguments(self, version: str) -> List[str]: ...   # the arguments of self.version with every VERSION_PLACEHOLDER replaced by version, [] when self.version is None

    Validators: files (mode="before", None -> []) -> SELanguageReleaseConfigInvalidFiles when it is not a list of non-empty relative POSIX patterns (no backslash, no ".." part, no leading "/" or "~", no drive letter)
    @model_validator(mode="after"): build set with files empty, or files set without build -> SELanguageReleaseConfigInvalidFiles; publish set without build -> SELanguageReleaseConfigInvalidPublish
    Exceptions in language_release_config_exceptions.py, re-exported by hscaffold.model.core.config.language.release.exception in a sorted __all__, base first, built (message, action) like src/hscaffold/model/core/config/language/exception/language_config_exceptions.py:
        SEInvalidLanguageReleaseConfigException (base), SELanguageReleaseConfigInvalidFiles, SELanguageReleaseConfigInvalidPublish

LanguageConfig (hscaffold.model.core.config.language.config, src/hscaffold/model/core/config/language/config.py) gains:
    release: Optional[LanguageReleaseConfig] = Field(default=None, ...)   # key release
    @field_validator("release", mode="before") def validate_release(cls, value: JsonValue) -> Union[JsonValue, LanguageReleaseConfig]   # None -> None, else the value
    serialize_entry: the bare id only when toolchain, commands and release are all None; otherwise the mapping as today, plus "release": self.release.model_dump(mode="json", exclude_none=True) written after "commands" when release is set.

### <a id="k14"></a>K14: The ArtefactFile model of a built file and its checksum

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K21](#k21), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/board/release/artefact/__init__.py`
- `src/hscaffold/model/module/board/release/artefact/file/__init__.py`
- `src/hscaffold/model/module/board/release/artefact/file/file.py`
- `src/hscaffold/model/module/board/release/artefact/file/exception/__init__.py`
- `src/hscaffold/model/module/board/release/artefact/file/exception/artefact_file_exceptions.py`

**Done when:** `uv run pytest tests/model/module/board/release -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/board/release/artefact` and `uv run mypy src/hscaffold/model/module/board/release/artefact`.

**Brief:**

Implement the `ArtefactFile` model and its exceptions, exactly as the interface pins them, so that `tests/model/module/board/release/artefact/file/test_file.py` (from K03) passes. The model is one built file of a release's artefact and its SHA-256 checksum.

Specifications: REQ-T02-07 criterion 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): every artefact built has its SHA-256 checksum recorded. BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md): each artefact is checksummed. UC-F6-11 step 8 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). Security budget (docs/specs/05-non-functional/security.md).

How:
- Follow `src/hscaffold/model/module/board/release/record/` as the pattern: a frozen `BaseModel` with `extra="forbid"`, a validator per field raising its own exception, and the grouped exceptions file re-exported in a sorted `__all__`.
- AGENT.md "Pydantic models" and "Exceptions" apply. No `@classmethod`, no logging. Leave `ReleaseArtefact` alone: it belongs to K13.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.pack.release.artefact.artefact (src/hscaffold/model/extension/pack/release/artefact/artefact.py):
    class ReleaseArtefact(BaseModel):
        model_config = ConfigDict(extra="forbid", frozen=True)
        NAME_PATTERN: ClassVar[str] = r"[A-Za-z0-9][A-Za-z0-9._-]*"
        name: str                                  # non-empty, stripped, re.fullmatch(NAME_PATTERN)
        kind: ArtefactKind = ArtefactKind.PACKAGE  # hscaffold.model.core.config.release.enums.ArtefactKind; only PACKAGE accepted
        build: List[str]                           # the program and its arguments: non-empty list of non-empty strings, stripped
        working_folder: str = "."                  # relative POSIX folder (RelativePath().is_relative(value, allow_root=True) of hscaffold.model.extension.pack.relative.path.path), None -> "."
        files: List[str]                           # patterns of the files the build makes, relative to working_folder: non-empty list of relative POSIX patterns
        publish: List[str] = []                    # the publish command, [] = not published; a list of non-empty strings, None -> []
        publish_to: Optional[str] = None           # the index or registry URL, None or a non-empty stripped string
        credential_key: Optional[str] = None       # names a secret of the host, None or a non-empty stripped string
    Validators (mode="before") and their exceptions, in release_artefact_exceptions.py, re-exported by hscaffold.model.extension.pack.release.artefact.exception in a sorted __all__, base first, built (message, action) like src/hscaffold/model/extension/pack/ci/step/exception/ci_step_exceptions.py:
        SEInvalidReleaseArtefactException (base)
        SEReleaseArtefactInvalidBuild (build), SEReleaseArtefactInvalidCredentialKey (credential_key), SEReleaseArtefactInvalidFiles (files), SEReleaseArtefactInvalidKind (kind not PACKAGE or not an ArtefactKind value), SEReleaseArtefactInvalidName (name), SEReleaseArtefactInvalidPublish (publish), SEReleaseArtefactInvalidPublishTo (publish_to), SEReleaseArtefactInvalidWorkingFolder (working_folder)

Module hscaffold.model.module.board.release.artefact.file.file (src/hscaffold/model/module/board/release/artefact/file/file.py):
    class ArtefactFile(BaseModel):
        model_config = ConfigDict(extra="forbid", frozen=True)
        artefact: str   # the name of the artefact the file belongs to, non-empty, stripped
        path: str       # the file's relative POSIX path: no backslash, no ".." part, no leading "/" or "~", no drive letter
        sha256: str     # its SHA-256 digest: stripped and lower-cased, then exactly 64 characters of [0-9a-f]
    Exceptions in artefact_file_exceptions.py, re-exported by hscaffold.model.module.board.release.artefact.file.exception in a sorted __all__, base first:
        SEInvalidArtefactFileException (base), SEArtefactFileInvalidArtefact, SEArtefactFileInvalidPath, SEArtefactFileInvalidSha256

### <a id="k13"></a>K13: The ReleaseArtefact model of the pack interface

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K11](#k11) | [K15](#k15), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/pack/release/__init__.py`
- `src/hscaffold/model/extension/pack/release/artefact/__init__.py`
- `src/hscaffold/model/extension/pack/release/artefact/artefact.py`
- `src/hscaffold/model/extension/pack/release/artefact/exception/__init__.py`
- `src/hscaffold/model/extension/pack/release/artefact/exception/release_artefact_exceptions.py`

**Done when:** `uv run pytest tests/model/extension/pack/release -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/extension/pack/release` and `uv run mypy src/hscaffold/model/extension/pack/release`.

**Brief:**

Implement the `ReleaseArtefact` model and its exceptions, exactly as the interface pins them, so that `tests/model/extension/pack/release/artefact/test_artefact.py` (from K03) passes.

Specifications: I-T02-01, "Data exchanged" (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): a `ReleaseArtefact` holds a name, a kind (`package`), a build command, file patterns, a publish command, the index it publishes to and its `credential-key`. These are the engine's models, defined once and imported by the packs. REQ-T02-07 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md). E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md).

How:
- Follow `src/hscaffold/model/extension/pack/ci/step/step.py` and its `exception/` folder as the pattern: a frozen `BaseModel` with `extra="forbid"`, a validator per field that raises its own exception, and `RelativePath` for the working folder.
- Import `ArtefactKind` from `hscaffold.model.core.config.release.enums` (written by K11).
- AGENT.md "Pydantic models" and "Exceptions" apply. No `@classmethod`, no logging. Leave `ArtefactFile` alone: it belongs to K14.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.pack.release.artefact.artefact (src/hscaffold/model/extension/pack/release/artefact/artefact.py):
    class ReleaseArtefact(BaseModel):
        model_config = ConfigDict(extra="forbid", frozen=True)
        NAME_PATTERN: ClassVar[str] = r"[A-Za-z0-9][A-Za-z0-9._-]*"
        name: str                                  # non-empty, stripped, re.fullmatch(NAME_PATTERN)
        kind: ArtefactKind = ArtefactKind.PACKAGE  # hscaffold.model.core.config.release.enums.ArtefactKind; only PACKAGE accepted
        build: List[str]                           # the program and its arguments: non-empty list of non-empty strings, stripped
        working_folder: str = "."                  # relative POSIX folder (RelativePath().is_relative(value, allow_root=True) of hscaffold.model.extension.pack.relative.path.path), None -> "."
        files: List[str]                           # patterns of the files the build makes, relative to working_folder: non-empty list of relative POSIX patterns
        publish: List[str] = []                    # the publish command, [] = not published; a list of non-empty strings, None -> []
        publish_to: Optional[str] = None           # the index or registry URL, None or a non-empty stripped string
        credential_key: Optional[str] = None       # names a secret of the host, None or a non-empty stripped string
    Validators (mode="before") and their exceptions, in release_artefact_exceptions.py, re-exported by hscaffold.model.extension.pack.release.artefact.exception in a sorted __all__, base first, built (message, action) like src/hscaffold/model/extension/pack/ci/step/exception/ci_step_exceptions.py:
        SEInvalidReleaseArtefactException (base)
        SEReleaseArtefactInvalidBuild (build), SEReleaseArtefactInvalidCredentialKey (credential_key), SEReleaseArtefactInvalidFiles (files), SEReleaseArtefactInvalidKind (kind not PACKAGE or not an ArtefactKind value), SEReleaseArtefactInvalidName (name), SEReleaseArtefactInvalidPublish (publish), SEReleaseArtefactInvalidPublishTo (publish_to), SEReleaseArtefactInvalidWorkingFolder (working_folder)

Module hscaffold.model.module.board.release.artefact.file.file (src/hscaffold/model/module/board/release/artefact/file/file.py):
    class ArtefactFile(BaseModel):
        model_config = ConfigDict(extra="forbid", frozen=True)
        artefact: str   # the name of the artefact the file belongs to, non-empty, stripped
        path: str       # the file's relative POSIX path: no backslash, no ".." part, no leading "/" or "~", no drive letter
        sha256: str     # its SHA-256 digest: stripped and lower-cased, then exactly 64 characters of [0-9a-f]
    Exceptions in artefact_file_exceptions.py, re-exported by hscaffold.model.module.board.release.artefact.file.exception in a sorted __all__, base first:
        SEInvalidArtefactFileException (base), SEArtefactFileInvalidArtefact, SEArtefactFileInvalidPath, SEArtefactFileInvalidSha256

### <a id="k15"></a>K15: The two optional release operations of LanguagePack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K12](#k12), [K13](#k13) | [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/pack.py`

**Done when:** `uv run pytest tests/extension/pack/test_release.py tests/extension/pack/test_optional_operation.py tests/extension/pack/test_pack.py tests/contract/language/pack -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/pack/pack.py` and `uv run mypy src/hscaffold/extension/pack/pack.py`.

**Brief:**

Add the optional operations `release_version` and `release_artefacts` to `LanguagePack`, with empty defaults, and the `configured` refusal of a `release` key, exactly as the interface pins them, so that the tests K04 wrote pass.

Specifications: REQ-T02-07 criterion 1 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): two optional operations with empty defaults, so that the interface version and the packs already written do not change. I-T02-01, Operations and Versioning (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): a new optional operation with a default keeps the version. The technical page docs/technical/interfaces/language-pack.md (K22 updates it). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). D62 (docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md).

How:
- Write the two methods like `mergeable_files` and `lacks`, with Google docstrings and a `Notes:` bullet saying they are optional operations of I-T02-01, neither abstract nor in `OPERATIONS`.
- Put them right after `mergeable_files`, the order K22 copies into the page's Signatures block.
- Extend `configured`: log at ERROR, then raise `SELanguagePackCommandsRefusedError` built as the `commands` refusal is, when the pack's entry sets `release` and the pack takes no commands. Messages follow AGENT.md "Messages".
- Leave `INTERFACE_VERSION`, `OPERATIONS` and `CONTRACT` unchanged.
- `tests/layout/documentation/technical/test_interface.py` will fail until K22 updates the page: that is expected, so do not edit the page.

Interface (the tests and the code meet on it): src/hscaffold/extension/pack/pack.py, class LanguagePack(ABC). Two methods join the "Publicly Exposed Methods" banner, right after mergeable_files. They are not abstract and not in OPERATIONS. CONTRACT is unchanged and INTERFACE_VERSION stays "1":
    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...
        # The commands that write a release's version into the pack's manifests, one neutral step each. The base returns [].
    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...
        # The pack's package artefacts. The base returns [].
    def configured(self, config: HarnessConfig) -> LanguagePack: ...
        # Unchanged, but also raises SELanguagePackCommandsRefusedError (hscaffold.model.extension.pack.exception) when the pack's languages entry sets release (LanguageConfig.release is not None) and TAKES_COMMANDS is False. Its message names the pack id. Otherwise it returns self.
Uses:
    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = ".")
    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name: str, kind: ArtefactKind = PACKAGE, build: List[str], working_folder: str = ".", files: List[str], publish: List[str] = [], publish_to: Optional[str] = None, credential_key: Optional[str] = None)
    HarnessConfig: hscaffold.model.core.config.harness.config.config.HarnessConfig, with release: Optional[ReleaseConfig]
    LanguageConfig.release: Optional[LanguageReleaseConfig] (hscaffold.model.core.config.language.release.config.LanguageReleaseConfig: version, build, publish: Optional[LanguageCommandConfig], files: List[str])

### <a id="k16"></a>K16: The Python pack's release version and package

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K11](#k11), [K15](#k15) | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/python/python.py`

**Done when:** `uv run pytest tests/extension/pack/python -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/pack/python/python.py` and `uv run mypy src/hscaffold/extension/pack/python/python.py`.

**Brief:**

Implement `PythonPack.release_version` and `PythonPack.release_artefacts`, exactly as the interface pins them, so that `tests/extension/pack/python/release/test_release.py` (from K05) passes.

Specifications: REQ-T02-07 criterion 2 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the pack writes the version with `uv version 1.2.0`, builds the source and binary distributions with `uv build` into `dist/`, and publishes them with `uv publish` to the index the artefact names. I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): the pack holds no state, calls no network, and only says what to run. E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md).

How:
- Keep the commands as `ClassVar` tuples beside `TOOLCHAINS`, and list each under `Attributes:`.
- Use `match`/`case`, or a comparison with `ArtefactKind.PACKAGE`, to pick the entries.
- Log at DEBUG how many steps and artefacts were listed, with lazy arguments.
- Change nothing else of the pack: its other tests in `tests/extension/pack/python` must still pass.

Interface (the tests and the code meet on it): src/hscaffold/extension/pack/python/python.py, class PythonPack(LanguagePack), overrides, under "Publicly Exposed Methods":
    RELEASE_VERSION_COMMAND: ClassVar[Tuple[str, ...]] = ("uv", "version")
    RELEASE_BUILD_COMMAND: ClassVar[Tuple[str, ...]] = ("uv", "build", "--out-dir", "dist")
    RELEASE_FILES: ClassVar[Tuple[str, ...]] = ("dist/*.tar.gz", "dist/*.whl")
    RELEASE_PUBLISH_COMMAND: ClassVar[Tuple[str, ...]] = ("uv", "publish", "--publish-url")
    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...
        # One CiStep per folder, in order: CiStep(name="release-version", arguments=["uv", "version", version], working_folder=folder). [] for no folder.
    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...
        # [] when config.release is None. Otherwise one ReleaseArtefact per entry of config.release.artefacts with kind ArtefactKind.PACKAGE and pack == "python", in order:
        #   ReleaseArtefact(name=entry.name, kind=ArtefactKind.PACKAGE, build=["uv", "build", "--out-dir", "dist"], working_folder=entry.folder,
        #                   files=["dist/*.tar.gz", "dist/*.whl"], publish=["uv", "publish", "--publish-url", entry.publish_to] if entry.publish_to else [],
        #                   publish_to=entry.publish_to, credential_key=entry.credential_key)
Uses:
    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name, arguments, tool_versions={}, working_folder=".")
    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name, kind, build, working_folder, files, publish, publish_to, credential_key)
    ArtefactKind: hscaffold.model.core.config.release.enums.ArtefactKind (ARCHIVE, BINARY, IMAGE, PACKAGE)
    ReleaseConfig.artefacts: List[ReleaseArtefactConfig] (hscaffold.model.core.config.release.artefact.config: name, kind, pack, folder, publish_to, credential_key, ...)
    HarnessConfig.release: Optional[ReleaseConfig]

### <a id="k17"></a>K17: The TypeScript pack's release version and package

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K11](#k11), [K15](#k15) | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/typescript/typescript.py`

**Done when:** `uv run pytest tests/extension/pack/typescript -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/pack/typescript/typescript.py` and `uv run mypy src/hscaffold/extension/pack/typescript/typescript.py`.

**Brief:**

Implement `TypeScriptPack.release_version` and `TypeScriptPack.release_artefacts`, exactly as the interface pins them, so that `tests/extension/pack/typescript/release/test_release.py` (from K06) passes.

Specifications: REQ-T02-07 criterion 3 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the pack writes the version with `pnpm version 1.2.0 --no-git-tag-version` in each package of the artefact, packs it with `pnpm pack`, and publishes it with `pnpm publish` to the registry the artefact names. I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md).

How:
- Keep the commands as `ClassVar` tuples, each under `Attributes:`.
- Log at DEBUG what was listed, with lazy arguments.
- Change nothing else of the pack: its other tests in `tests/extension/pack/typescript` must still pass.

Interface (the tests and the code meet on it): src/hscaffold/extension/pack/typescript/typescript.py, class TypeScriptPack(LanguagePack), overrides, under "Publicly Exposed Methods":
    RELEASE_VERSION_COMMAND: ClassVar[Tuple[str, ...]] = ("pnpm", "version")
    RELEASE_VERSION_FLAGS: ClassVar[Tuple[str, ...]] = ("--no-git-tag-version",)
    RELEASE_BUILD_COMMAND: ClassVar[Tuple[str, ...]] = ("pnpm", "pack")
    RELEASE_FILES: ClassVar[Tuple[str, ...]] = ("*.tgz",)
    RELEASE_PUBLISH_COMMAND: ClassVar[Tuple[str, ...]] = ("pnpm", "publish", "--registry")
    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...
        # One CiStep per folder, in order: CiStep(name="release-version", arguments=["pnpm", "version", version, "--no-git-tag-version"], working_folder=folder). [] for no folder.
    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...
        # [] when config.release is None. Otherwise one ReleaseArtefact per entry of config.release.artefacts with kind ArtefactKind.PACKAGE and pack == "typescript", in order:
        #   ReleaseArtefact(name=entry.name, kind=ArtefactKind.PACKAGE, build=["pnpm", "pack"], working_folder=entry.folder, files=["*.tgz"],
        #                   publish=["pnpm", "publish", "--registry", entry.publish_to] if entry.publish_to else [],
        #                   publish_to=entry.publish_to, credential_key=entry.credential_key)
Uses:
    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name, arguments, tool_versions={}, working_folder=".")
    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name, kind, build, working_folder, files, publish, publish_to, credential_key)
    ArtefactKind: hscaffold.model.core.config.release.enums.ArtefactKind (ARCHIVE, BINARY, IMAGE, PACKAGE)
    ReleaseConfig.artefacts: List[ReleaseArtefactConfig] (hscaffold.model.core.config.release.artefact.config: name, kind, pack, folder, publish_to, credential_key, ...)
    HarnessConfig.release: Optional[ReleaseConfig]

### <a id="k18"></a>K18: The generic pack's release commands from its harness.yaml entry

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K07](#k07), [K11](#k11), [K12](#k12), [K15](#k15) | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/generic/generic.py`

**Done when:** `uv run pytest tests/extension/pack/generic -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/pack/generic/generic.py` and `uv run mypy src/hscaffold/extension/pack/generic/generic.py`.

**Brief:**

Implement `GenericPack.release_version` and `GenericPack.release_artefacts`, exactly as the interface pins them, so that `tests/extension/pack/generic/release/test_release.py` (from K07) passes. They take the version, build and publish commands from the `release` key of the pack's `languages` entry, and give nothing when the entry declares none.

Specifications: REQ-T02-07 criterion 4 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the generic pack's version, build and publish commands are those its `harness.yaml` entry gives, and with none it builds no package. REQ-T02-06 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md). I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md).

How:
- Write them beside the other operations, logging at DEBUG when the entry declares nothing.
- Leave `configured`, the five commands, `lacks` and the proposals unchanged: the other tests of `tests/extension/pack/generic` must still pass.

Interface (the tests and the code meet on it): src/hscaffold/extension/pack/generic/generic.py, class GenericPack(LanguagePack), overrides, under "Publicly Exposed Methods":
    RELEASE_VERSION_STEP: ClassVar[str] = "release-version"
    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...
        # [] when self.declared is None, self.declared.release is None or its version is None. Otherwise one step:
        #   CiStep(name="release-version", arguments=self.declared.release.version_arguments(version), working_folder=self.declared.release.version.working_folder)
        # The folders are not used: the entry's working-folder says where the command runs.
    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...
        # entry = the languages entry of config with id "generic". [] when there is none, when entry.release is None or entry.release.build is None, or when config.release is None.
        # Otherwise one ReleaseArtefact per entry of config.release.artefacts with kind ArtefactKind.PACKAGE and pack == "generic", in order:
        #   ReleaseArtefact(name=artefact.name, kind=ArtefactKind.PACKAGE, build=entry.release.build.arguments, working_folder=entry.release.build.working_folder,
        #                   files=list(entry.release.files), publish=entry.release.publish.arguments if entry.release.publish else [],
        #                   publish_to=artefact.publish_to, credential_key=artefact.credential_key)
    configured(config) is unchanged: it returns GenericPack(entry) and accepts an entry with release.
Uses:
    LanguageConfig.release: Optional[LanguageReleaseConfig] (hscaffold.model.core.config.language.release.config.LanguageReleaseConfig: version, build, publish: Optional[LanguageCommandConfig]; files: List[str]; VERSION_PLACEHOLDER = "{version}"; def version_arguments(self, version: str) -> List[str])
    LanguageCommandConfig: command, working_folder, property arguments -> List[str]
    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name, arguments, tool_versions={}, working_folder=".")
    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name, kind, build, working_folder, files, publish, publish_to, credential_key)
    ArtefactKind: hscaffold.model.core.config.release.enums.ArtefactKind
    HarnessConfig.release: Optional[ReleaseConfig], ReleaseConfig.artefacts: List[ReleaseArtefactConfig]

### <a id="k19"></a>K19: The artefact errors and the neutral version and build steps

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K08](#k08), [K11](#k11), [K15](#k15) | [K20](#k20), [K21](#k21), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/release/artefact/__init__.py`
- `src/hscaffold/module/board/release/artefact/exception/__init__.py`
- `src/hscaffold/module/board/release/artefact/exception/artefact_errors.py`
- `src/hscaffold/module/board/release/artefact/step/__init__.py`
- `src/hscaffold/module/board/release/artefact/step/step.py`

**Done when:** `uv run pytest tests/module/board/release/artefact/exception tests/module/board/release/artefact/step -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/board/release/artefact` and `uv run mypy src/hscaffold/module/board/release/artefact`.

**Brief:**

Create the package `src/hscaffold/module/board/release/artefact/` with its error family and `ArtefactSteps`, exactly as the interface pins them, so that the tests K08 wrote pass. `ArtefactSteps` renders a release's neutral steps: the version written by each pack, then the build of every artefact (a package through its pack, an image with `docker buildx build`, a binary with the project's command).

Specifications: REQ-T02-07 criteria 5 and 6 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the engine builds the other kinds of artefact from the project's settings, all as neutral steps. FL-F6-03 step 6 (docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md). UC-F6-11 steps 7 and 8 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). D62 (docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md).

How:
- Errors: follow `src/hscaffold/module/board/release/exception/release_errors.py`: one family in `artefact_errors.py`, base first, then the others sorted, each with its `EXIT_CODE` under `Attributes:`. `exception/__init__.py` re-exports them in a sorted `__all__`.
- `ArtefactSteps` keeps no state but its logger and runs no command: it only returns `CiStep`s, which the release flow and the Git host adapters render (T9.66).
- Branch on `ArtefactKind` with `match`/`case`. Check the version with `ReleaseVersions().parse` of `hscaffold.module.board.release.version.version`.
- Log at ERROR before each raise, at INFO the number of steps rendered, and at DEBUG the decisions, all with lazy arguments.
- AGENT.md layers: `module` may import `extension`, `core` and `model`.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.artefact.exception (src/hscaffold/module/board/release/artefact/exception/__init__.py re-exports artefact_errors.py in a sorted __all__):
    class SEArtefactError(SEError)                       # hscaffold.core.exception.SEError; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE; "Base class for every error raised while building a release's artefacts."
    class SEArtefactFileMissingError(SEArtefactError)        # EXIT_CODE = ExitCode.FAILURE: a path, output or pattern gives no file, or a file is outside its root
    class SEArtefactMetadataUnreadableError(SEArtefactError) # EXIT_CODE = ExitCode.FAILURE: a package file whose metadata cannot be read
    class SEArtefactPackMissingError(SEArtefactError)        # EXIT_CODE = ExitCode.USAGE: a package artefact whose pack is not given, or whose pack returns no artefact of its name
    class SEArtefactVersionMismatchError(SEArtefactError)    # EXIT_CODE = ExitCode.FAILURE: a file whose name or metadata gives another version than the release's
    Each is built (message, action), like SEReleaseError of src/hscaffold/module/board/release/exception/release_errors.py.

Module hscaffold.module.board.release.artefact.step.step (src/hscaffold/module/board/release/artefact/step/step.py):
    class ArtefactSteps:
        DOCKER_BUILD: ClassVar[Tuple[str, ...]] = ("docker", "buildx", "build")
        DEFAULT_DOCKERFILE: ClassVar[str] = "Dockerfile"
        DEFAULT_CONTEXT: ClassVar[str] = "."
        BUILD_PREFIX: ClassVar[str] = "build-"
        def __init__(self, logger: Optional[Logger] = None) -> None
        def version_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]
            # Checks version with ReleaseVersions().parse (hscaffold.module.board.release.version.version), raising SEReleaseVersionRefused. [] when config.release is None.
            # For each pack, in the order given: folders = the folder of every config.release.artefacts entry with kind PACKAGE and pack == pack.describe().id, de-duplicated in order.
            # When there are folders, extends with pack.release_version(version, folders).
        def build_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]
            # Checks version the same way. [] when config.release is None. One step per config.release.artefacts entry, in its order, chosen with match/case on entry.kind:
            #   PACKAGE: the pack of packs with describe().id == entry.pack, and the ReleaseArtefact of pack.release_artefacts(config) named entry.name; either missing raises SEArtefactPackMissingError.
            #            CiStep(name="build-" + entry.name, arguments=artefact.build, working_folder=artefact.working_folder)
            #   IMAGE:   CiStep(name="build-" + entry.name, arguments=["docker", "buildx", "build", "--file", entry.dockerfile or "Dockerfile", "--tag", f"{entry.image}:{version}", entry.context or "."], working_folder=entry.folder)
            #   BINARY:  CiStep(name="build-" + entry.name, arguments=entry.command_arguments, working_folder=entry.folder)
            #   ARCHIVE: no step, since ArtefactArchive makes it
        def steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]   # version_steps + build_steps
Uses:
    LanguagePack (hscaffold.extension.pack.pack): describe().id, release_version(version: str, folders: Sequence[str]) -> List[CiStep], release_artefacts(config: HarnessConfig) -> List[ReleaseArtefact]
    CiStep (hscaffold.model.extension.pack.ci.step.step): name, arguments, tool_versions, working_folder
    ReleaseArtefact (hscaffold.model.extension.pack.release.artefact.artefact): name, kind, build, working_folder, files, publish, publish_to, credential_key
    ReleaseArtefactConfig (hscaffold.model.core.config.release.artefact.config): name, kind, pack, folder, publish_to, credential_key, dockerfile, context, image, registry, command, outputs, paths, property command_arguments
    ArtefactKind (hscaffold.model.core.config.release.enums): ARCHIVE, BINARY, IMAGE, PACKAGE
    HarnessConfig.release: Optional[ReleaseConfig] (artefacts, artefacts_dir)

### <a id="k20"></a>K20: The archives and the binary outputs named with the version

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K09](#k09), [K11](#k11), [K19](#k19) | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/release/artefact/archive/__init__.py`
- `src/hscaffold/module/board/release/artefact/archive/archive.py`
- `src/hscaffold/module/board/release/artefact/output/__init__.py`
- `src/hscaffold/module/board/release/artefact/output/output.py`

**Done when:** `uv run pytest tests/module/board/release/artefact/archive tests/module/board/release/artefact/output -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/board/release/artefact` and `uv run mypy src/hscaffold/module/board/release/artefact`.

**Brief:**

Implement `ArtefactArchive` and `ArtefactOutputs`, exactly as the interface pins them, so that the tests K09 wrote pass. `ArtefactArchive` makes an archive artefact as a `.tar.gz` and a `.zip` of its paths, with the same bytes on every system. `ArtefactOutputs` takes a binary artefact's outputs and names each with the version.

Specifications: REQ-T02-07 criterion 6 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the engine makes a `.tar.gz` and a `.zip` of the paths, or runs the project's command and takes its outputs, each named with the version. BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). Platforms budget (docs/specs/05-non-functional/platforms.md): the bytes of the same generated files never differ between two systems.

How:
- Standard library only: `tarfile`, `gzip`, `zipfile`, `shutil.copyfile`, `pathlib`.
- Build the tar inside a `gzip.GzipFile(filename="", mtime=0)` so that no time or name reaches the header. Fix every `TarInfo` and `ZipInfo` field the interface lists. Read every file as bytes and sort the members, so that nothing depends on the system, the file times or the order of a listing.
- Neither class starts a process: the binary's command is a step of `ArtefactSteps`, run by the release flow.
- Log at ERROR before each raise, at INFO each file written, at DEBUG the rest, all with lazy arguments.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.artefact.archive.archive (src/hscaffold/module/board/release/artefact/archive/archive.py):
    class ArtefactArchive:
        TIMESTAMP_S: ClassVar[int] = 315532800          # 1980-01-01T00:00:00Z, the mtime of every member
        ZIP_DATE: ClassVar[Tuple[int, int, int, int, int, int]] = (1980, 1, 1, 0, 0, 0)
        FILE_MODE: ClassVar[int] = 0o644
        ZIP_SYSTEM: ClassVar[int] = 3
        SUFFIXES: ClassVar[Tuple[str, ...]] = (".tar.gz", ".zip")
        def __init__(self, logger: Optional[Logger] = None) -> None
        def members(self, root: Path, artefact: ReleaseArtefactConfig) -> List[str]
            # The POSIX paths, relative to root / artefact.folder, of every file artefact.paths give: a file, every file below a folder, or every file a glob pattern matches. Sorted, de-duplicated.
            # Raises SEArtefactFileMissingError when a path gives no file.
        def make(self, root: Path, artefact: ReleaseArtefactConfig, version: str, out_dir: Path) -> List[Path]
            # Creates out_dir and writes out_dir / f"{artefact.name}-{version}.tar.gz" and out_dir / f"{artefact.name}-{version}.zip". Returns [tar_gz, zip].
            # Every member is named f"{artefact.name}-{version}/{member}", in the order of members(), with its bytes read unchanged.
            # Same bytes on every system and every run: tar members with mtime TIMESTAMP_S, uid 0, gid 0, uname "", gname "", mode FILE_MODE; gzip header mtime 0 and no file name;
            # zip entries with date_time ZIP_DATE, create_system ZIP_SYSTEM, external_attr FILE_MODE &lt;&lt; 16, ZIP_DEFLATED.
            # Raises SEArtefactFileMissingError (from members).

Module hscaffold.module.board.release.artefact.output.output (src/hscaffold/module/board/release/artefact/output/output.py):
    class ArtefactOutputs:
        def __init__(self, logger: Optional[Logger] = None) -> None
        def versioned_name(self, name: str, version: str) -> str
            # name unchanged when it already holds version. Otherwise f"-{version}" goes before the first suffix of a name whose dot is not its first character ("app.exe" -> "app-1.2.0.exe", "tool.tar.gz" -> "tool-1.2.0.tar.gz"), or at its end ("app" -> "app-1.2.0").
        def collect(self, root: Path, artefact: ReleaseArtefactConfig, version: str, out_dir: Path) -> List[Path]
            # Creates out_dir. Copies each of artefact.outputs (relative to root / artefact.folder), in order and byte for byte, to out_dir / versioned_name(Path(output).name, version). Returns the copies in order.
            # Raises SEArtefactFileMissingError for an output that is not a file.
Uses:
    ReleaseArtefactConfig (hscaffold.model.core.config.release.artefact.config): name, kind, folder, outputs, paths, ...
    SEArtefactFileMissingError (hscaffold.module.board.release.artefact.exception), a subclass of SEArtefactError(SEError), built (message, action)

### <a id="k21"></a>K21: The checksums and the version check of built files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K10](#k10), [K14](#k14), [K19](#k19) | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/release/artefact/checksum/__init__.py`
- `src/hscaffold/module/board/release/artefact/checksum/checksum.py`
- `src/hscaffold/module/board/release/artefact/version/__init__.py`
- `src/hscaffold/module/board/release/artefact/version/version.py`

**Done when:** `uv run pytest tests/module/board/release/artefact/checksum tests/module/board/release/artefact/version -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/board/release/artefact` and `uv run mypy src/hscaffold/module/board/release/artefact`.

**Brief:**

Implement `ArtefactChecksums` and `ArtefactVersionCheck`, exactly as the interface pins them, so that the tests K10 wrote pass. `ArtefactChecksums` finds an artefact's built files, records the SHA-256 checksum of each and writes `sha256sums.txt`. `ArtefactVersionCheck` refuses a built file whose name or metadata gives another version than the release's.

Specifications: REQ-T02-07 criterion 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): every built file has its SHA-256 checksum recorded, and a file whose name or metadata gives another version than the release's is refused. BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 step 8 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). Security budget (docs/specs/05-non-functional/security.md): artefacts of a release without a checksum, 0. Platforms budget (docs/specs/05-non-functional/platforms.md).

How:
- Standard library only: `hashlib`, `zipfile`, `tarfile`, `json`, `re`, `pathlib`.
- Write `sha256sums.txt` with `open(..., "w", encoding="utf-8", newline="\n")`, so that it has the same bytes on Windows.
- Read metadata without extracting anything to disk. Catch the specific archive errors (`zipfile.BadZipFile`, `tarfile.TarError`, `KeyError`, `json.JSONDecodeError`, `OSError`) as `error`, log at ERROR, then raise `SEArtefactMetadataUnreadableError` from the error.
- Log at ERROR before each raise, at INFO what was recorded and written, at DEBUG the rest, with lazy arguments.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.artefact.checksum.checksum (src/hscaffold/module/board/release/artefact/checksum/checksum.py):
    class ArtefactChecksums:
        FILE_NAME: ClassVar[str] = "sha256sums.txt"
        CHUNK_SIZE_BYTES: ClassVar[int] = 1048576
        def __init__(self, logger: Optional[Logger] = None) -> None
        def find(self, folder: Path, patterns: Sequence[str]) -> List[Path]
            # Every file below folder that a pattern matches (Path.glob), sorted by POSIX path, de-duplicated. Raises SEArtefactFileMissingError when a pattern matches no file.
        def record(self, artefact: str, files: Sequence[Path], root: Path) -> List[ArtefactFile]
            # One ArtefactFile(artefact=artefact, path=&lt;POSIX path relative to root>, sha256=&lt;lower-case hex SHA-256 of its bytes, read in CHUNK_SIZE_BYTES chunks>) per file, in the order given.
            # Raises SEArtefactFileMissingError for a file that does not exist or is outside root.
        def write(self, files: Sequence[ArtefactFile], out_dir: Path) -> Path
            # Creates out_dir and writes out_dir / FILE_NAME: one line f"{file.sha256}  {file.path}\n" per file, sorted by path, in UTF-8 with "\n" line endings on every system. Returns its path.

Module hscaffold.module.board.release.artefact.version.version (src/hscaffold/module/board/release/artefact/version/version.py):
    class ArtefactVersionCheck:
        VERSION_PATTERN: ClassVar[str] = r"(?&lt;![0-9.])[0-9]+\.[0-9]+\.[0-9]+(?![0-9]|\.[0-9])"
        def __init__(self, logger: Optional[Logger] = None) -> None
        def name_versions(self, name: str) -> List[str]
            # Every match of VERSION_PATTERN in a file name, in order.
        def metadata_version(self, file: Path) -> Optional[str]
            # ".whl": the "Version:" line of its "*.dist-info/METADATA". ".tar.gz": the "Version:" line of a "PKG-INFO" one folder deep, or None when there is none.
            # ".tgz": the "version" of "package/package.json". Any other file: None.
            # Raises SEArtefactMetadataUnreadableError for a .whl, .tar.gz or .tgz that is no readable archive, or whose metadata file holds no version.
        def check(self, files: Sequence[Path], version: str) -> None
            # Raises SEArtefactVersionMismatchError, naming the file, for the first file whose name holds a version other than version, or whose metadata_version is not None and differs from version.
Uses:
    ArtefactFile (hscaffold.model.module.board.release.artefact.file.file): artefact: str, path: str, sha256: str (64 lower-case hex)
    SEArtefactFileMissingError, SEArtefactMetadataUnreadableError, SEArtefactVersionMismatchError (hscaffold.module.board.release.artefact.exception), subclasses of SEArtefactError(SEError), built (message, action)

### <a id="k22"></a>K22: The language pack interface page and the three pack READMEs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18) | none |

**Files** (only this task may change them in its wave):

- `docs/technical/interfaces/language-pack.md`
- `src/hscaffold/extension/pack/python/README.md`
- `src/hscaffold/extension/pack/typescript/README.md`
- `src/hscaffold/extension/pack/generic/README.md`

**Done when:** `uv run pytest tests/layout/documentation/technical/test_interface.py tests/layout/documentation/test_site.py -n 2` passes. `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/python`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/typescript` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/generic` each print nothing.

**Brief:**

Document the two new optional operations of the language pack interface and what each shipped pack does for a release (TKT-29).

Specifications: I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): `release_version(version, folders)` and `release_artefacts(config)`, and the `ReleaseArtefact` model. REQ-T02-07 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md). REQ-T02-06 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). D62 (docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md).

What to write:
- `docs/technical/interfaces/language-pack.md`:
  - Add `release_version` and `release_artefacts` to the optional operations named under Operations. Do not add them to the Operations table, which lists exactly `OPERATIONS`.
  - Copy both signatures into the Signatures block, right after `mergeable_files`, exactly as `src/hscaffold/extension/pack/pack.py` writes them: `def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...` and `def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...`.
  - Add the row `ReleaseArtefact` | `hscaffold.model.extension.pack.release.artefact.artefact` to the Models table.
  - Say that `configured` also refuses a `release` key for a pack that takes no commands.
- `src/hscaffold/extension/pack/python/README.md`: the release operations, `uv version <version>`, `uv build --out-dir dist` (files `dist/*.tar.gz` and `dist/*.whl`) and `uv publish --publish-url <publish-to>`.
- `src/hscaffold/extension/pack/typescript/README.md`: `pnpm version <version> --no-git-tag-version` per package folder, `pnpm pack` (`*.tgz`) and `pnpm publish --registry <publish-to>`.
- `src/hscaffold/extension/pack/generic/README.md`: the new `release` key of its `languages` entry (`version` with its `{version}` placeholder, `build`, `files`, `publish`), with a short harness.yaml example, and the fact that without it no package is built.

Follow the `readme` skill (.claude/skills/readme/) for the README shape. Update the prose and the Mermaid diagram where the release adds a flow. Do not draw or touch any `.graphify/` folder, and do not change `src/hscaffold/extension/pack/README.md`, a container folder's README. Write in plain British English, with no em dash.

### <a id="k23"></a>K23: The READMEs of the release artefacts module and of the models it adds

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K19](#k19), [K20](#k20), [K21](#k21) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/README.md`
- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/model/module/board/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` each print nothing.

**Brief:**

Update the READMEs of the folders whose code this ticket changes (TKT-29): the new package `module/board/release/artefact/`, the new `release` section and the `languages[].release` key of `model/core/config/`, and the `ArtefactFile` model of `model/module/board/`.

Specifications: REQ-T02-07 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). FL-F6-03 (docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md). E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md). I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md). Security and Platforms budgets (docs/specs/05-non-functional/security.md, docs/specs/05-non-functional/platforms.md).

What to write:
- `src/hscaffold/module/board/README.md`: how a release's artefacts are built. `ArtefactSteps` renders the version steps of the packs, then one build step per artefact (a package through its pack, an image with `docker buildx build ... --tag <image>:<version>`, a binary with its command). `ArtefactArchive` makes the `.tar.gz` and `.zip`, with the same bytes on every system. `ArtefactOutputs` names a binary's outputs with the version. `ArtefactChecksums` records each SHA-256 in `sha256sums.txt`. `ArtefactVersionCheck` refuses a file of another version. Name the errors of `SEArtefactError`. Say that the publication and the rendered release workflow are T9.66's. Add a Mermaid flowchart of the order: version, builds, checks, checksums.
- `src/hscaffold/model/core/config/README.md`: the `release` section (`artefacts`, `artefacts-dir`), the keys of each kind of artefact, and the `release` key of a `languages` entry, with a short harness.yaml example.
- `src/hscaffold/model/module/board/README.md`: the `ArtefactFile` model.

Follow the `readme` skill (.claude/skills/readme/) for the shape. Do not draw or touch any `.graphify/` folder, and leave the container folders' READMEs (`src/hscaffold/README.md`, `src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`) alone. Write in plain British English, with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the release section models of harness.yaml",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/release/test_config.py",
      "tests/model/core/config/release/test_enums.py",
      "tests/model/core/config/release/artefact/test_config.py",
      "tests/model/core/config/harness/config/test_release.py"
    ],
    "brief": "Write the tests, before the code, of the models of the `release` section of harness.yaml: `ArtefactKind`, `ReleaseArtefactConfig`, `ReleaseConfig` and the new `HarnessConfig.release` field, exactly as the interface pins them.\n\nSpecifications: E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md): each artefact of `release.artefacts` has a `name`, a `kind` (`package`, `image`, `binary`, `archive`), what builds it, `publish-to` and `credential-key`. I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): the `release` section holds `artefacts` and `artefacts-dir`. REQ-T02-07 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md), criteria 5 and 6: an image has `dockerfile`, `context`, `image` and `registry`, a binary has `command` and `outputs`, an archive has `paths`. BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md).\n\nWhat to write:\n- `tests/model/core/config/release/test_enums.py`: one `TestEnums` class. The four values of `ArtefactKind` are kebab-case and unique.\n- `tests/model/core/config/release/artefact/test_config.py`: `TestReleaseArtefactConfig` with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). Add, parametrised: each kind with its required keys is valid; each missing required field and each field of another kind raises `SEReleaseArtefactConfigKindMismatch`; a name like `my package` or `/x` raises `SEReleaseArtefactConfigInvalidName`; a folder `../x`, `/x` or `a\\b` raises `SEReleaseArtefactConfigInvalidPath`; a command holding `&&` or a line break raises `SEReleaseArtefactConfigInvalidCommand` and its message does not quote the command; `command_arguments` splits `go build -o bin/app ./cmd` into its arguments.\n- `tests/model/core/config/release/test_config.py`: `TestReleaseConfig` with the six model tests. The defaults are `artefacts == []` and `artefacts_dir == \"artefacts\"`. Two artefacts with the same name raise `SEReleaseConfigInvalidArtefacts`. A bad `artefacts-dir` raises `SEReleaseConfigInvalidArtefactsDir`.\n- `tests/model/core/config/harness/config/test_release.py`: `TestHarnessConfigRelease`. Without a `release` key, `HarnessConfig.release is None`. With one, it holds a `ReleaseConfig`. An unknown key under `release` raises the `SEHarnessConfigUnknownKey` of `hscaffold.model.core.config.harness.config.exception`. A plain value for `credential-key` is accepted, since the key ends in `-key`.\n\nA minimal valid HarnessConfig is `{\"project\": {\"name\": \"demo\"}, \"languages\": [\"python\"], \"git\": {\"host\": \"github\"}, \"project-management\": {\"tool\": \"none\"}, \"ai-tools\": [{\"id\": \"claude-code\", \"scope\": \"project\"}]}`.\n\nRules: AGENT.md \"Tests\": one `Test<Subject>` class per file, no `__init__.py`, sentence names, the specific exception in `pytest.raises`, `pytest.mark.parametrize` for cases, no mocks. Import exceptions from their `exception` package.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.core.config.release.enums (src/hscaffold/model/core/config/release/enums.py):\n    @unique\n    class ArtefactKind(StrEnum):\n        ARCHIVE = \"archive\"\n        BINARY = \"binary\"\n        IMAGE = \"image\"\n        PACKAGE = \"package\"\n\nModule hscaffold.model.core.config.release.artefact.config (src/hscaffold/model/core/config/release/artefact/config.py):\n    class ReleaseArtefactConfig(HarnessSection):   # hscaffold.model.core.config.harness_section.HarnessSection: frozen, extra keys refused, kebab-case keys\n        SECTION: ClassVar[str] = \"release.artefacts\"\n        NAME_PATTERN: ClassVar[str] = r\"[A-Za-z0-9][A-Za-z0-9._-]*\"\n        SHELL_OPERATORS: ClassVar[Tuple[str, ...]] = (\"&&\", \"||\", \"|\", \";\", \"&\", \">\", \">>\", \"<\")\n        name: str                          # key name, required, stripped, re.fullmatch(NAME_PATTERN)\n        kind: ArtefactKind                 # key kind, required\n        pack: Optional[str] = None         # key pack: the id of the language pack that builds a package\n        folder: str = \".\"                  # key folder: relative POSIX folder the artefact is built in\n        publish_to: Optional[str] = None   # key publish-to: the index or registry URL, None = not published\n        credential_key: Optional[str] = None  # key credential-key: names a secret of the host, never holds one\n        dockerfile: Optional[str] = None   # key dockerfile (image only): relative POSIX path, None = \"Dockerfile\"\n        context: Optional[str] = None      # key context (image only): relative POSIX folder, None = \".\"\n        image: Optional[str] = None        # key image (image only): the image name, tagged <image>:<version>\n        registry: Optional[str] = None     # key registry (image only)\n        command: Optional[str] = None      # key command (binary only): one command line\n        outputs: List[str] = []            # key outputs (binary only): relative POSIX paths the command makes\n        paths: List[str] = []              # key paths (archive only): relative POSIX files, folders or glob patterns\n\n        @property\n        def command_arguments(self) -> List[str]: ...   # shlex.split(command, posix=True), [] when command is None\n\n    Validators (mode=\"before\", None becomes the default):\n        name -> SEReleaseArtefactConfigInvalidName (not a string, empty, or not matching NAME_PATTERN)\n        kind -> SEReleaseArtefactConfigInvalidKind (not an ArtefactKind value)\n        pack, publish_to, credential_key, image, registry -> SEReleaseArtefactConfigInvalidText (neither None nor a non-empty string; kept stripped)\n        folder, dockerfile, context -> SEReleaseArtefactConfigInvalidPath (not a string, empty, holds a backslash or a \"..\" part, starts with \"/\" or \"~\", or has a drive letter)\n        command -> SEReleaseArtefactConfigInvalidCommand (not a one-line string, an unclosed quote, or an argument in SHELL_OPERATORS; the message never quotes the command)\n        outputs, paths -> SEReleaseArtefactConfigInvalidPaths (not a list of strings each passing the path rule)\n        @model_validator(mode=\"after\") -> SEReleaseArtefactConfigKindMismatch: a field its kind needs is missing (package: pack; image: image; binary: command and non-empty outputs; archive: non-empty paths), or a field of another kind is set (pack on a non-package; dockerfile, context, image or registry on a non-image; command or outputs on a non-binary; paths on a non-archive)\n\n    Exceptions in release_artefact_config_exceptions.py, re-exported by hscaffold.model.core.config.release.artefact.exception in a sorted __all__, base first, each built (message, action) like those of src/hscaffold/model/core/config/board/exception/board_config_exceptions.py:\n        SEInvalidReleaseArtefactConfigException (base)\n        SEReleaseArtefactConfigInvalidCommand, SEReleaseArtefactConfigInvalidKind, SEReleaseArtefactConfigInvalidName, SEReleaseArtefactConfigInvalidPath, SEReleaseArtefactConfigInvalidPaths, SEReleaseArtefactConfigInvalidText, SEReleaseArtefactConfigKindMismatch (each a subclass of the base)\n\nModule hscaffold.model.core.config.release.config (src/hscaffold/model/core/config/release/config.py):\n    class ReleaseConfig(HarnessSection):\n        SECTION: ClassVar[str] = \"release\"\n        artefacts: List[ReleaseArtefactConfig] = []   # key artefacts, None -> []\n        artefacts_dir: str = \"artefacts\"               # key artefacts-dir: relative POSIX folder, None -> \"artefacts\"\n    Validators: artefacts not a list -> SEReleaseConfigInvalidArtefacts; artefacts_dir failing the path rule -> SEReleaseConfigInvalidArtefactsDir; @model_validator(mode=\"after\"): two artefacts with the same name -> SEReleaseConfigInvalidArtefacts\n    Exceptions in release_config_exceptions.py, re-exported by hscaffold.model.core.config.release.exception: SEInvalidReleaseConfigException (base), SEReleaseConfigInvalidArtefacts, SEReleaseConfigInvalidArtefactsDir\n\nHarnessConfig (hscaffold.model.core.config.harness.config.config, src/hscaffold/model/core/config/harness/config/config.py) gains:\n    release: Optional[ReleaseConfig] = Field(default=None, ...)   # key release, absent unless the file writes it\n    @field_validator(\"release\", mode=\"before\") def validate_release(cls, value: JsonValue) -> Union[JsonValue, ReleaseConfig]   # None -> None, else the value, left to ReleaseConfig like validate_board\n    A harness.yaml without release validates and dumps as it does today, as the board section does.",
    "done_when": "The four files exist and `uv run ruff check tests/model/core/config/release tests/model/core/config/harness/config/test_release.py` passes. `uv run pytest tests/model/core/config/release tests/model/core/config/harness/config/test_release.py -n 2` fails only because the pinned modules are missing or their behaviour is not yet there, never on a syntax error.",
    "interface": "Module hscaffold.model.core.config.release.enums (src/hscaffold/model/core/config/release/enums.py):\n    @unique\n    class ArtefactKind(StrEnum):\n        ARCHIVE = \"archive\"\n        BINARY = \"binary\"\n        IMAGE = \"image\"\n        PACKAGE = \"package\"\n\nModule hscaffold.model.core.config.release.artefact.config (src/hscaffold/model/core/config/release/artefact/config.py):\n    class ReleaseArtefactConfig(HarnessSection):   # hscaffold.model.core.config.harness_section.HarnessSection: frozen, extra keys refused, kebab-case keys\n        SECTION: ClassVar[str] = \"release.artefacts\"\n        NAME_PATTERN: ClassVar[str] = r\"[A-Za-z0-9][A-Za-z0-9._-]*\"\n        SHELL_OPERATORS: ClassVar[Tuple[str, ...]] = (\"&&\", \"||\", \"|\", \";\", \"&\", \">\", \">>\", \"<\")\n        name: str                          # key name, required, stripped, re.fullmatch(NAME_PATTERN)\n        kind: ArtefactKind                 # key kind, required\n        pack: Optional[str] = None         # key pack: the id of the language pack that builds a package\n        folder: str = \".\"                  # key folder: relative POSIX folder the artefact is built in\n        publish_to: Optional[str] = None   # key publish-to: the index or registry URL, None = not published\n        credential_key: Optional[str] = None  # key credential-key: names a secret of the host, never holds one\n        dockerfile: Optional[str] = None   # key dockerfile (image only): relative POSIX path, None = \"Dockerfile\"\n        context: Optional[str] = None      # key context (image only): relative POSIX folder, None = \".\"\n        image: Optional[str] = None        # key image (image only): the image name, tagged <image>:<version>\n        registry: Optional[str] = None     # key registry (image only)\n        command: Optional[str] = None      # key command (binary only): one command line\n        outputs: List[str] = []            # key outputs (binary only): relative POSIX paths the command makes\n        paths: List[str] = []              # key paths (archive only): relative POSIX files, folders or glob patterns\n\n        @property\n        def command_arguments(self) -> List[str]: ...   # shlex.split(command, posix=True), [] when command is None\n\n    Validators (mode=\"before\", None becomes the default):\n        name -> SEReleaseArtefactConfigInvalidName (not a string, empty, or not matching NAME_PATTERN)\n        kind -> SEReleaseArtefactConfigInvalidKind (not an ArtefactKind value)\n        pack, publish_to, credential_key, image, registry -> SEReleaseArtefactConfigInvalidText (neither None nor a non-empty string; kept stripped)\n        folder, dockerfile, context -> SEReleaseArtefactConfigInvalidPath (not a string, empty, holds a backslash or a \"..\" part, starts with \"/\" or \"~\", or has a drive letter)\n        command -> SEReleaseArtefactConfigInvalidCommand (not a one-line string, an unclosed quote, or an argument in SHELL_OPERATORS; the message never quotes the command)\n        outputs, paths -> SEReleaseArtefactConfigInvalidPaths (not a list of strings each passing the path rule)\n        @model_validator(mode=\"after\") -> SEReleaseArtefactConfigKindMismatch: a field its kind needs is missing (package: pack; image: image; binary: command and non-empty outputs; archive: non-empty paths), or a field of another kind is set (pack on a non-package; dockerfile, context, image or registry on a non-image; command or outputs on a non-binary; paths on a non-archive)\n\n    Exceptions in release_artefact_config_exceptions.py, re-exported by hscaffold.model.core.config.release.artefact.exception in a sorted __all__, base first, each built (message, action) like those of src/hscaffold/model/core/config/board/exception/board_config_exceptions.py:\n        SEInvalidReleaseArtefactConfigException (base)\n        SEReleaseArtefactConfigInvalidCommand, SEReleaseArtefactConfigInvalidKind, SEReleaseArtefactConfigInvalidName, SEReleaseArtefactConfigInvalidPath, SEReleaseArtefactConfigInvalidPaths, SEReleaseArtefactConfigInvalidText, SEReleaseArtefactConfigKindMismatch (each a subclass of the base)\n\nModule hscaffold.model.core.config.release.config (src/hscaffold/model/core/config/release/config.py):\n    class ReleaseConfig(HarnessSection):\n        SECTION: ClassVar[str] = \"release\"\n        artefacts: List[ReleaseArtefactConfig] = []   # key artefacts, None -> []\n        artefacts_dir: str = \"artefacts\"               # key artefacts-dir: relative POSIX folder, None -> \"artefacts\"\n    Validators: artefacts not a list -> SEReleaseConfigInvalidArtefacts; artefacts_dir failing the path rule -> SEReleaseConfigInvalidArtefactsDir; @model_validator(mode=\"after\"): two artefacts with the same name -> SEReleaseConfigInvalidArtefacts\n    Exceptions in release_config_exceptions.py, re-exported by hscaffold.model.core.config.release.exception: SEInvalidReleaseConfigException (base), SEReleaseConfigInvalidArtefacts, SEReleaseConfigInvalidArtefactsDir\n\nHarnessConfig (hscaffold.model.core.config.harness.config.config, src/hscaffold/model/core/config/harness/config/config.py) gains:\n    release: Optional[ReleaseConfig] = Field(default=None, ...)   # key release, absent unless the file writes it\n    @field_validator(\"release\", mode=\"before\") def validate_release(cls, value: JsonValue) -> Union[JsonValue, ReleaseConfig]   # None -> None, else the value, left to ReleaseConfig like validate_board\n    A harness.yaml without release validates and dumps as it does today, as the board section does.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the release key of a languages entry",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/language/release/test_config.py",
      "tests/model/core/config/language/test_release.py"
    ],
    "brief": "Write the tests, before the code, of the new optional `release` key of a `languages` entry of harness.yaml. The generic pack takes its version, build and publish commands from it, exactly as the interface pins it.\n\nSpecifications: REQ-T02-07 criterion 4 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the generic pack's version, build and publish commands are those its harness.yaml entry gives, and with none it builds no package. REQ-T02-06 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md). I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).\n\nWhat to write:\n- `tests/model/core/config/language/release/test_config.py`: `TestLanguageReleaseConfig` with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). Add:\n  - `build` without `files`, or `files` without `build`, raises `SELanguageReleaseConfigInvalidFiles`.\n  - `publish` without `build` raises `SELanguageReleaseConfigInvalidPublish`.\n  - A file pattern `../x` or `/x` raises `SELanguageReleaseConfigInvalidFiles`.\n  - `version_arguments(\"1.2.0\")` of `{\"command\": \"mvn versions:set -DnewVersion={version}\"}` gives `[\"mvn\", \"versions:set\", \"-DnewVersion=1.2.0\"]`, and gives `[]` when `version` is None.\n  - A shell operator in a command raises the `SELanguageCommandConfigInvalidCommand` of `hscaffold.model.core.config.language.command.exception`.\n- `tests/model/core/config/language/test_release.py`: `TestLanguageConfigRelease`.\n  - An entry without `release` still dumps as its bare id, or as before.\n  - An entry with `release` validates, holds a `LanguageReleaseConfig`, and dumps `release` after `commands` without None values.\n  - It round-trips through `model_validate(model_dump(mode=\"json\"))`.\n\nRules: AGENT.md \"Tests\": one `Test<Subject>` class per file, sentence names, specific exceptions, parametrize, no mocks.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.core.config.language.release.config (src/hscaffold/model/core/config/language/release/config.py):\n    class LanguageReleaseConfig(HarnessSection):   # hscaffold.model.core.config.harness_section.HarnessSection\n        SECTION: ClassVar[str] = \"languages.release\"\n        VERSION_PLACEHOLDER: ClassVar[str] = \"{version}\"\n        version: Optional[LanguageCommandConfig] = None   # key version: the command that writes a release's version\n        build: Optional[LanguageCommandConfig] = None     # key build: the command that builds the package\n        files: List[str] = []                             # key files: patterns of the files the build makes, relative to build.working_folder\n        publish: Optional[LanguageCommandConfig] = None   # key publish: the command that publishes them\n        (LanguageCommandConfig is hscaffold.model.core.config.language.command.config.LanguageCommandConfig: keys command and working-folder, property arguments -> List[str])\n\n        def version_arguments(self, version: str) -> List[str]: ...   # the arguments of self.version with every VERSION_PLACEHOLDER replaced by version, [] when self.version is None\n\n    Validators: files (mode=\"before\", None -> []) -> SELanguageReleaseConfigInvalidFiles when it is not a list of non-empty relative POSIX patterns (no backslash, no \"..\" part, no leading \"/\" or \"~\", no drive letter)\n    @model_validator(mode=\"after\"): build set with files empty, or files set without build -> SELanguageReleaseConfigInvalidFiles; publish set without build -> SELanguageReleaseConfigInvalidPublish\n    Exceptions in language_release_config_exceptions.py, re-exported by hscaffold.model.core.config.language.release.exception in a sorted __all__, base first, built (message, action) like src/hscaffold/model/core/config/language/exception/language_config_exceptions.py:\n        SEInvalidLanguageReleaseConfigException (base), SELanguageReleaseConfigInvalidFiles, SELanguageReleaseConfigInvalidPublish\n\nLanguageConfig (hscaffold.model.core.config.language.config, src/hscaffold/model/core/config/language/config.py) gains:\n    release: Optional[LanguageReleaseConfig] = Field(default=None, ...)   # key release\n    @field_validator(\"release\", mode=\"before\") def validate_release(cls, value: JsonValue) -> Union[JsonValue, LanguageReleaseConfig]   # None -> None, else the value\n    serialize_entry: the bare id only when toolchain, commands and release are all None; otherwise the mapping as today, plus \"release\": self.release.model_dump(mode=\"json\", exclude_none=True) written after \"commands\" when release is set.",
    "done_when": "Both files exist and `uv run ruff check tests/model/core/config/language/release tests/model/core/config/language/test_release.py` passes. `uv run pytest tests/model/core/config/language/release tests/model/core/config/language/test_release.py -n 2` fails only because the pinned module or field is missing, never on a syntax error.",
    "interface": "Module hscaffold.model.core.config.language.release.config (src/hscaffold/model/core/config/language/release/config.py):\n    class LanguageReleaseConfig(HarnessSection):   # hscaffold.model.core.config.harness_section.HarnessSection\n        SECTION: ClassVar[str] = \"languages.release\"\n        VERSION_PLACEHOLDER: ClassVar[str] = \"{version}\"\n        version: Optional[LanguageCommandConfig] = None   # key version: the command that writes a release's version\n        build: Optional[LanguageCommandConfig] = None     # key build: the command that builds the package\n        files: List[str] = []                             # key files: patterns of the files the build makes, relative to build.working_folder\n        publish: Optional[LanguageCommandConfig] = None   # key publish: the command that publishes them\n        (LanguageCommandConfig is hscaffold.model.core.config.language.command.config.LanguageCommandConfig: keys command and working-folder, property arguments -> List[str])\n\n        def version_arguments(self, version: str) -> List[str]: ...   # the arguments of self.version with every VERSION_PLACEHOLDER replaced by version, [] when self.version is None\n\n    Validators: files (mode=\"before\", None -> []) -> SELanguageReleaseConfigInvalidFiles when it is not a list of non-empty relative POSIX patterns (no backslash, no \"..\" part, no leading \"/\" or \"~\", no drive letter)\n    @model_validator(mode=\"after\"): build set with files empty, or files set without build -> SELanguageReleaseConfigInvalidFiles; publish set without build -> SELanguageReleaseConfigInvalidPublish\n    Exceptions in language_release_config_exceptions.py, re-exported by hscaffold.model.core.config.language.release.exception in a sorted __all__, base first, built (message, action) like src/hscaffold/model/core/config/language/exception/language_config_exceptions.py:\n        SEInvalidLanguageReleaseConfigException (base), SELanguageReleaseConfigInvalidFiles, SELanguageReleaseConfigInvalidPublish\n\nLanguageConfig (hscaffold.model.core.config.language.config, src/hscaffold/model/core/config/language/config.py) gains:\n    release: Optional[LanguageReleaseConfig] = Field(default=None, ...)   # key release\n    @field_validator(\"release\", mode=\"before\") def validate_release(cls, value: JsonValue) -> Union[JsonValue, LanguageReleaseConfig]   # None -> None, else the value\n    serialize_entry: the bare id only when toolchain, commands and release are all None; otherwise the mapping as today, plus \"release\": self.release.model_dump(mode=\"json\", exclude_none=True) written after \"commands\" when release is set.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the ReleaseArtefact and ArtefactFile models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/pack/release/artefact/test_artefact.py",
      "tests/model/module/board/release/artefact/file/test_file.py"
    ],
    "brief": "Write the tests, before the code, of two Pydantic models, exactly as the interface pins them. `ReleaseArtefact` is the package artefact a language pack returns. `ArtefactFile` is one built file and its SHA-256 checksum, as the engine records it.\n\nSpecifications: I-T02-01, \"Data exchanged\" (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): a `ReleaseArtefact` holds a name, a kind (`package`), a build command, file patterns, a publish command, the index it publishes to and its `credential-key`. REQ-T02-07 criterion 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md) and BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md): every artefact file has its SHA-256 checksum recorded. Security budget (docs/specs/05-non-functional/security.md).\n\nWhat to write:\n- `tests/model/extension/pack/release/artefact/test_artefact.py`: `TestReleaseArtefact` with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). The model is frozen. Parametrise the bad values: an empty build, a non-string argument, empty files, `../x` as a file or working folder, and kind `image` (only `package` is accepted). Each raises its own exception.\n- `tests/model/module/board/release/artefact/file/test_file.py`: `TestArtefactFile` with the six model tests. A sha256 that is not 64 hex digits raises `SEArtefactFileInvalidSha256`. An upper-case digest is kept lower-case. A path `../x`, `/x` or `a\\\\b` raises `SEArtefactFileInvalidPath`. An empty artefact name raises `SEArtefactFileInvalidArtefact`.\n\nRules: AGENT.md \"Tests\". Import exceptions from their `exception` package.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.pack.release.artefact.artefact (src/hscaffold/model/extension/pack/release/artefact/artefact.py):\n    class ReleaseArtefact(BaseModel):\n        model_config = ConfigDict(extra=\"forbid\", frozen=True)\n        NAME_PATTERN: ClassVar[str] = r\"[A-Za-z0-9][A-Za-z0-9._-]*\"\n        name: str                                  # non-empty, stripped, re.fullmatch(NAME_PATTERN)\n        kind: ArtefactKind = ArtefactKind.PACKAGE  # hscaffold.model.core.config.release.enums.ArtefactKind; only PACKAGE accepted\n        build: List[str]                           # the program and its arguments: non-empty list of non-empty strings, stripped\n        working_folder: str = \".\"                  # relative POSIX folder (RelativePath().is_relative(value, allow_root=True) of hscaffold.model.extension.pack.relative.path.path), None -> \".\"\n        files: List[str]                           # patterns of the files the build makes, relative to working_folder: non-empty list of relative POSIX patterns\n        publish: List[str] = []                    # the publish command, [] = not published; a list of non-empty strings, None -> []\n        publish_to: Optional[str] = None           # the index or registry URL, None or a non-empty stripped string\n        credential_key: Optional[str] = None       # names a secret of the host, None or a non-empty stripped string\n    Validators (mode=\"before\") and their exceptions, in release_artefact_exceptions.py, re-exported by hscaffold.model.extension.pack.release.artefact.exception in a sorted __all__, base first, built (message, action) like src/hscaffold/model/extension/pack/ci/step/exception/ci_step_exceptions.py:\n        SEInvalidReleaseArtefactException (base)\n        SEReleaseArtefactInvalidBuild (build), SEReleaseArtefactInvalidCredentialKey (credential_key), SEReleaseArtefactInvalidFiles (files), SEReleaseArtefactInvalidKind (kind not PACKAGE or not an ArtefactKind value), SEReleaseArtefactInvalidName (name), SEReleaseArtefactInvalidPublish (publish), SEReleaseArtefactInvalidPublishTo (publish_to), SEReleaseArtefactInvalidWorkingFolder (working_folder)\n\nModule hscaffold.model.module.board.release.artefact.file.file (src/hscaffold/model/module/board/release/artefact/file/file.py):\n    class ArtefactFile(BaseModel):\n        model_config = ConfigDict(extra=\"forbid\", frozen=True)\n        artefact: str   # the name of the artefact the file belongs to, non-empty, stripped\n        path: str       # the file's relative POSIX path: no backslash, no \"..\" part, no leading \"/\" or \"~\", no drive letter\n        sha256: str     # its SHA-256 digest: stripped and lower-cased, then exactly 64 characters of [0-9a-f]\n    Exceptions in artefact_file_exceptions.py, re-exported by hscaffold.model.module.board.release.artefact.file.exception in a sorted __all__, base first:\n        SEInvalidArtefactFileException (base), SEArtefactFileInvalidArtefact, SEArtefactFileInvalidPath, SEArtefactFileInvalidSha256",
    "done_when": "Both files exist and `uv run ruff check tests/model/extension/pack/release tests/model/module/board/release/artefact` passes. `uv run pytest tests/model/extension/pack/release tests/model/module/board/release/artefact -n 2` fails only because the pinned modules are missing, never on a syntax error.",
    "interface": "Module hscaffold.model.extension.pack.release.artefact.artefact (src/hscaffold/model/extension/pack/release/artefact/artefact.py):\n    class ReleaseArtefact(BaseModel):\n        model_config = ConfigDict(extra=\"forbid\", frozen=True)\n        NAME_PATTERN: ClassVar[str] = r\"[A-Za-z0-9][A-Za-z0-9._-]*\"\n        name: str                                  # non-empty, stripped, re.fullmatch(NAME_PATTERN)\n        kind: ArtefactKind = ArtefactKind.PACKAGE  # hscaffold.model.core.config.release.enums.ArtefactKind; only PACKAGE accepted\n        build: List[str]                           # the program and its arguments: non-empty list of non-empty strings, stripped\n        working_folder: str = \".\"                  # relative POSIX folder (RelativePath().is_relative(value, allow_root=True) of hscaffold.model.extension.pack.relative.path.path), None -> \".\"\n        files: List[str]                           # patterns of the files the build makes, relative to working_folder: non-empty list of relative POSIX patterns\n        publish: List[str] = []                    # the publish command, [] = not published; a list of non-empty strings, None -> []\n        publish_to: Optional[str] = None           # the index or registry URL, None or a non-empty stripped string\n        credential_key: Optional[str] = None       # names a secret of the host, None or a non-empty stripped string\n    Validators (mode=\"before\") and their exceptions, in release_artefact_exceptions.py, re-exported by hscaffold.model.extension.pack.release.artefact.exception in a sorted __all__, base first, built (message, action) like src/hscaffold/model/extension/pack/ci/step/exception/ci_step_exceptions.py:\n        SEInvalidReleaseArtefactException (base)\n        SEReleaseArtefactInvalidBuild (build), SEReleaseArtefactInvalidCredentialKey (credential_key), SEReleaseArtefactInvalidFiles (files), SEReleaseArtefactInvalidKind (kind not PACKAGE or not an ArtefactKind value), SEReleaseArtefactInvalidName (name), SEReleaseArtefactInvalidPublish (publish), SEReleaseArtefactInvalidPublishTo (publish_to), SEReleaseArtefactInvalidWorkingFolder (working_folder)\n\nModule hscaffold.model.module.board.release.artefact.file.file (src/hscaffold/model/module/board/release/artefact/file/file.py):\n    class ArtefactFile(BaseModel):\n        model_config = ConfigDict(extra=\"forbid\", frozen=True)\n        artefact: str   # the name of the artefact the file belongs to, non-empty, stripped\n        path: str       # the file's relative POSIX path: no backslash, no \"..\" part, no leading \"/\" or \"~\", no drive letter\n        sha256: str     # its SHA-256 digest: stripped and lower-cased, then exactly 64 characters of [0-9a-f]\n    Exceptions in artefact_file_exceptions.py, re-exported by hscaffold.model.module.board.release.artefact.file.exception in a sorted __all__, base first:\n        SEInvalidArtefactFileException (base), SEArtefactFileInvalidArtefact, SEArtefactFileInvalidPath, SEArtefactFileInvalidSha256",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the two optional release operations of the pack interface",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/pack/test_release.py"
    ],
    "brief": "Write the tests, before the code, of the two optional operations the `LanguagePack` interface gains, `release_version` and `release_artefacts`, and of the `configured` refusal of a `release` key, exactly as the interface pins them.\n\nSpecifications: REQ-T02-07 criterion 1 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): two optional operations with empty defaults, so that the interface version and the packs already written do not change. I-T02-01, Operations and Versioning (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): a new optional operation with a default keeps the version. The technical page docs/technical/interfaces/language-pack.md. BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md).\n\nWhat to write, in `tests/extension/pack/test_release.py`, one class `TestReleaseOperations`:\n- `release_version` and `release_artefacts` are neither in `LanguagePack.OPERATIONS`, nor in `LanguagePack.CONTRACT.operations`, nor in `LanguagePack.__abstractmethods__`.\n- `LanguagePack.INTERFACE_VERSION == \"1\"`.\n- The `FakeLanguagePack` of `tests/contract/language/pack/fake/pack.py` returns `[]` for both, and so does the base for any version and folders.\n- `PythonPack().configured(config)` and `TypeScriptPack().configured(config)` raise `SELanguagePackCommandsRefusedError` (`hscaffold.model.extension.pack.exception`), naming the pack id, when their `languages` entry sets `release`, for example `{\"id\": \"python\", \"release\": {\"build\": {\"command\": \"make dist\"}, \"files\": [\"dist/*\"]}}`.\n- Without a `release` key, `configured` still returns the pack itself.\n\nBuild the HarnessConfig as `tests/extension/pack/test_optional_operation.py` does: `{\"project\": {\"name\": \"demo\"}, \"languages\": [entry], \"git\": {\"host\": \"github\"}, \"project-management\": {\"tool\": \"none\"}, \"ai-tools\": [{\"id\": \"claude-code\", \"scope\": \"project\"}]}`.\n\nThe folder `tests/extension/pack/` holds 4 of its 5 Python files, so this file is its fifth and last. Rules: AGENT.md \"Tests\".\n\nInterface (the tests and the code meet on it): src/hscaffold/extension/pack/pack.py, class LanguagePack(ABC). Two methods join the \"Publicly Exposed Methods\" banner, right after mergeable_files. They are not abstract and not in OPERATIONS. CONTRACT is unchanged and INTERFACE_VERSION stays \"1\":\n    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...\n        # The commands that write a release's version into the pack's manifests, one neutral step each. The base returns [].\n    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...\n        # The pack's package artefacts. The base returns [].\n    def configured(self, config: HarnessConfig) -> LanguagePack: ...\n        # Unchanged, but also raises SELanguagePackCommandsRefusedError (hscaffold.model.extension.pack.exception) when the pack's languages entry sets release (LanguageConfig.release is not None) and TAKES_COMMANDS is False. Its message names the pack id. Otherwise it returns self.\nUses:\n    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = \".\")\n    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name: str, kind: ArtefactKind = PACKAGE, build: List[str], working_folder: str = \".\", files: List[str], publish: List[str] = [], publish_to: Optional[str] = None, credential_key: Optional[str] = None)\n    HarnessConfig: hscaffold.model.core.config.harness.config.config.HarnessConfig, with release: Optional[ReleaseConfig]\n    LanguageConfig.release: Optional[LanguageReleaseConfig] (hscaffold.model.core.config.language.release.config.LanguageReleaseConfig: version, build, publish: Optional[LanguageCommandConfig], files: List[str])",
    "done_when": "The file exists and `uv run ruff check tests/extension/pack/test_release.py` passes. `uv run pytest tests/extension/pack/test_release.py -n 2` fails only because the operations or the `release` key are missing, never on a syntax error.",
    "interface": "src/hscaffold/extension/pack/pack.py, class LanguagePack(ABC). Two methods join the \"Publicly Exposed Methods\" banner, right after mergeable_files. They are not abstract and not in OPERATIONS. CONTRACT is unchanged and INTERFACE_VERSION stays \"1\":\n    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...\n        # The commands that write a release's version into the pack's manifests, one neutral step each. The base returns [].\n    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...\n        # The pack's package artefacts. The base returns [].\n    def configured(self, config: HarnessConfig) -> LanguagePack: ...\n        # Unchanged, but also raises SELanguagePackCommandsRefusedError (hscaffold.model.extension.pack.exception) when the pack's languages entry sets release (LanguageConfig.release is not None) and TAKES_COMMANDS is False. Its message names the pack id. Otherwise it returns self.\nUses:\n    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = \".\")\n    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name: str, kind: ArtefactKind = PACKAGE, build: List[str], working_folder: str = \".\", files: List[str], publish: List[str] = [], publish_to: Optional[str] = None, credential_key: Optional[str] = None)\n    HarnessConfig: hscaffold.model.core.config.harness.config.config.HarnessConfig, with release: Optional[ReleaseConfig]\n    LanguageConfig.release: Optional[LanguageReleaseConfig] (hscaffold.model.core.config.language.release.config.LanguageReleaseConfig: version, build, publish: Optional[LanguageCommandConfig], files: List[str])",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the Python pack's release operations",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/pack/python/release/test_release.py"
    ],
    "brief": "Write the tests, before the code, of `PythonPack.release_version` and `PythonPack.release_artefacts`, exactly as the interface pins them.\n\nSpecifications: REQ-T02-07 criterion 2 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the pack writes the version with `uv version 1.2.0`, builds the source and binary distributions with `uv build` into `dist/`, and publishes them with `uv publish` to the index the artefact names. I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md): `publish-to` is none by default. BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md).\n\nWhat to write, in `tests/extension/pack/python/release/test_release.py`, one class `TestPythonRelease`, on a sample project config at release `1.2.0`:\n- `release_version(\"1.2.0\", [\".\", \"packages/core\"])` gives two `CiStep`s named `release-version`, with arguments `[\"uv\", \"version\", \"1.2.0\"]`, in those working folders and in that order. With no folder it gives `[]`.\n- `release_artefacts(config)`, for `release.artefacts` holding one python package (`folder: packages/core`, `publish-to: https://test.pypi.org/legacy/`, `credential-key: pypi-token-key`), a typescript package and an image, gives exactly one `ReleaseArtefact`. Its build is `[\"uv\", \"build\", \"--out-dir\", \"dist\"]`, its working folder `packages/core`, its files `[\"dist/*.tar.gz\", \"dist/*.whl\"]`, its publish `[\"uv\", \"publish\", \"--publish-url\", \"https://test.pypi.org/legacy/\"]`, and it carries `publish_to` and `credential_key`.\n- Without `publish-to`, `publish == []`.\n- Without a `release` section, or with no python package, it gives `[]`.\n- Two calls give the same answer.\n\nBuild the HarnessConfig from `{\"project\": {\"name\": \"demo\"}, \"languages\": [\"python\", \"typescript\"], \"git\": {\"host\": \"github\"}, \"project-management\": {\"tool\": \"none\"}, \"ai-tools\": [{\"id\": \"claude-code\", \"scope\": \"project\"}], \"release\": {...}}`. `tests/extension/pack/python/` is full (5 of 5), so the file goes in the new sub-folder `release/`. Rules: AGENT.md \"Tests\".\n\nInterface (the tests and the code meet on it): src/hscaffold/extension/pack/python/python.py, class PythonPack(LanguagePack), overrides, under \"Publicly Exposed Methods\":\n    RELEASE_VERSION_COMMAND: ClassVar[Tuple[str, ...]] = (\"uv\", \"version\")\n    RELEASE_BUILD_COMMAND: ClassVar[Tuple[str, ...]] = (\"uv\", \"build\", \"--out-dir\", \"dist\")\n    RELEASE_FILES: ClassVar[Tuple[str, ...]] = (\"dist/*.tar.gz\", \"dist/*.whl\")\n    RELEASE_PUBLISH_COMMAND: ClassVar[Tuple[str, ...]] = (\"uv\", \"publish\", \"--publish-url\")\n    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...\n        # One CiStep per folder, in order: CiStep(name=\"release-version\", arguments=[\"uv\", \"version\", version], working_folder=folder). [] for no folder.\n    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...\n        # [] when config.release is None. Otherwise one ReleaseArtefact per entry of config.release.artefacts with kind ArtefactKind.PACKAGE and pack == \"python\", in order:\n        #   ReleaseArtefact(name=entry.name, kind=ArtefactKind.PACKAGE, build=[\"uv\", \"build\", \"--out-dir\", \"dist\"], working_folder=entry.folder,\n        #                   files=[\"dist/*.tar.gz\", \"dist/*.whl\"], publish=[\"uv\", \"publish\", \"--publish-url\", entry.publish_to] if entry.publish_to else [],\n        #                   publish_to=entry.publish_to, credential_key=entry.credential_key)\nUses:\n    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name, arguments, tool_versions={}, working_folder=\".\")\n    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name, kind, build, working_folder, files, publish, publish_to, credential_key)\n    ArtefactKind: hscaffold.model.core.config.release.enums.ArtefactKind (ARCHIVE, BINARY, IMAGE, PACKAGE)\n    ReleaseConfig.artefacts: List[ReleaseArtefactConfig] (hscaffold.model.core.config.release.artefact.config: name, kind, pack, folder, publish_to, credential_key, ...)\n    HarnessConfig.release: Optional[ReleaseConfig]",
    "done_when": "The file exists and `uv run ruff check tests/extension/pack/python/release` passes. `uv run pytest tests/extension/pack/python/release -n 2` fails only because the operations are not implemented, never on a syntax error.",
    "interface": "src/hscaffold/extension/pack/python/python.py, class PythonPack(LanguagePack), overrides, under \"Publicly Exposed Methods\":\n    RELEASE_VERSION_COMMAND: ClassVar[Tuple[str, ...]] = (\"uv\", \"version\")\n    RELEASE_BUILD_COMMAND: ClassVar[Tuple[str, ...]] = (\"uv\", \"build\", \"--out-dir\", \"dist\")\n    RELEASE_FILES: ClassVar[Tuple[str, ...]] = (\"dist/*.tar.gz\", \"dist/*.whl\")\n    RELEASE_PUBLISH_COMMAND: ClassVar[Tuple[str, ...]] = (\"uv\", \"publish\", \"--publish-url\")\n    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...\n        # One CiStep per folder, in order: CiStep(name=\"release-version\", arguments=[\"uv\", \"version\", version], working_folder=folder). [] for no folder.\n    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...\n        # [] when config.release is None. Otherwise one ReleaseArtefact per entry of config.release.artefacts with kind ArtefactKind.PACKAGE and pack == \"python\", in order:\n        #   ReleaseArtefact(name=entry.name, kind=ArtefactKind.PACKAGE, build=[\"uv\", \"build\", \"--out-dir\", \"dist\"], working_folder=entry.folder,\n        #                   files=[\"dist/*.tar.gz\", \"dist/*.whl\"], publish=[\"uv\", \"publish\", \"--publish-url\", entry.publish_to] if entry.publish_to else [],\n        #                   publish_to=entry.publish_to, credential_key=entry.credential_key)\nUses:\n    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name, arguments, tool_versions={}, working_folder=\".\")\n    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name, kind, build, working_folder, files, publish, publish_to, credential_key)\n    ArtefactKind: hscaffold.model.core.config.release.enums.ArtefactKind (ARCHIVE, BINARY, IMAGE, PACKAGE)\n    ReleaseConfig.artefacts: List[ReleaseArtefactConfig] (hscaffold.model.core.config.release.artefact.config: name, kind, pack, folder, publish_to, credential_key, ...)\n    HarnessConfig.release: Optional[ReleaseConfig]",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the TypeScript pack's release operations",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/pack/typescript/release/test_release.py"
    ],
    "brief": "Write the tests, before the code, of `TypeScriptPack.release_version` and `TypeScriptPack.release_artefacts`, exactly as the interface pins them.\n\nSpecifications: REQ-T02-07 criterion 3 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the pack writes the version with `pnpm version 1.2.0 --no-git-tag-version` in each package of the artefact, packs it with `pnpm pack`, and publishes it with `pnpm publish` to the registry the artefact names. I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md).\n\nWhat to write, in `tests/extension/pack/typescript/release/test_release.py`, one class `TestTypeScriptRelease`, on a sample project config at release `1.2.0`:\n- `release_version(\"1.2.0\", [\"packages/ui\", \"packages/api\"])` gives one `CiStep` per folder, named `release-version`, with arguments `[\"pnpm\", \"version\", \"1.2.0\", \"--no-git-tag-version\"]`, in that order.\n- `release_artefacts(config)`, with a typescript package (`folder: packages/ui`, `publish-to: https://registry.npmjs.org/`) beside a python one, gives exactly one `ReleaseArtefact`. Its build is `[\"pnpm\", \"pack\"]`, its working folder `packages/ui`, its files `[\"*.tgz\"]`, and its publish `[\"pnpm\", \"publish\", \"--registry\", \"https://registry.npmjs.org/\"]`.\n- Without `publish-to`, `publish == []`. Without a `release` section, it gives `[]`.\n- Two calls give the same answer.\n\nBuild the HarnessConfig from `{\"project\": {\"name\": \"demo\"}, \"languages\": [\"python\", \"typescript\"], \"git\": {\"host\": \"github\"}, \"project-management\": {\"tool\": \"none\"}, \"ai-tools\": [{\"id\": \"claude-code\", \"scope\": \"project\"}], \"release\": {...}}`. Rules: AGENT.md \"Tests\".\n\nInterface (the tests and the code meet on it): src/hscaffold/extension/pack/typescript/typescript.py, class TypeScriptPack(LanguagePack), overrides, under \"Publicly Exposed Methods\":\n    RELEASE_VERSION_COMMAND: ClassVar[Tuple[str, ...]] = (\"pnpm\", \"version\")\n    RELEASE_VERSION_FLAGS: ClassVar[Tuple[str, ...]] = (\"--no-git-tag-version\",)\n    RELEASE_BUILD_COMMAND: ClassVar[Tuple[str, ...]] = (\"pnpm\", \"pack\")\n    RELEASE_FILES: ClassVar[Tuple[str, ...]] = (\"*.tgz\",)\n    RELEASE_PUBLISH_COMMAND: ClassVar[Tuple[str, ...]] = (\"pnpm\", \"publish\", \"--registry\")\n    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...\n        # One CiStep per folder, in order: CiStep(name=\"release-version\", arguments=[\"pnpm\", \"version\", version, \"--no-git-tag-version\"], working_folder=folder). [] for no folder.\n    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...\n        # [] when config.release is None. Otherwise one ReleaseArtefact per entry of config.release.artefacts with kind ArtefactKind.PACKAGE and pack == \"typescript\", in order:\n        #   ReleaseArtefact(name=entry.name, kind=ArtefactKind.PACKAGE, build=[\"pnpm\", \"pack\"], working_folder=entry.folder, files=[\"*.tgz\"],\n        #                   publish=[\"pnpm\", \"publish\", \"--registry\", entry.publish_to] if entry.publish_to else [],\n        #                   publish_to=entry.publish_to, credential_key=entry.credential_key)\nUses:\n    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name, arguments, tool_versions={}, working_folder=\".\")\n    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name, kind, build, working_folder, files, publish, publish_to, credential_key)\n    ArtefactKind: hscaffold.model.core.config.release.enums.ArtefactKind (ARCHIVE, BINARY, IMAGE, PACKAGE)\n    ReleaseConfig.artefacts: List[ReleaseArtefactConfig] (hscaffold.model.core.config.release.artefact.config: name, kind, pack, folder, publish_to, credential_key, ...)\n    HarnessConfig.release: Optional[ReleaseConfig]",
    "done_when": "The file exists and `uv run ruff check tests/extension/pack/typescript/release` passes. `uv run pytest tests/extension/pack/typescript/release -n 2` fails only because the operations are not implemented, never on a syntax error.",
    "interface": "src/hscaffold/extension/pack/typescript/typescript.py, class TypeScriptPack(LanguagePack), overrides, under \"Publicly Exposed Methods\":\n    RELEASE_VERSION_COMMAND: ClassVar[Tuple[str, ...]] = (\"pnpm\", \"version\")\n    RELEASE_VERSION_FLAGS: ClassVar[Tuple[str, ...]] = (\"--no-git-tag-version\",)\n    RELEASE_BUILD_COMMAND: ClassVar[Tuple[str, ...]] = (\"pnpm\", \"pack\")\n    RELEASE_FILES: ClassVar[Tuple[str, ...]] = (\"*.tgz\",)\n    RELEASE_PUBLISH_COMMAND: ClassVar[Tuple[str, ...]] = (\"pnpm\", \"publish\", \"--registry\")\n    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...\n        # One CiStep per folder, in order: CiStep(name=\"release-version\", arguments=[\"pnpm\", \"version\", version, \"--no-git-tag-version\"], working_folder=folder). [] for no folder.\n    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...\n        # [] when config.release is None. Otherwise one ReleaseArtefact per entry of config.release.artefacts with kind ArtefactKind.PACKAGE and pack == \"typescript\", in order:\n        #   ReleaseArtefact(name=entry.name, kind=ArtefactKind.PACKAGE, build=[\"pnpm\", \"pack\"], working_folder=entry.folder, files=[\"*.tgz\"],\n        #                   publish=[\"pnpm\", \"publish\", \"--registry\", entry.publish_to] if entry.publish_to else [],\n        #                   publish_to=entry.publish_to, credential_key=entry.credential_key)\nUses:\n    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name, arguments, tool_versions={}, working_folder=\".\")\n    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name, kind, build, working_folder, files, publish, publish_to, credential_key)\n    ArtefactKind: hscaffold.model.core.config.release.enums.ArtefactKind (ARCHIVE, BINARY, IMAGE, PACKAGE)\n    ReleaseConfig.artefacts: List[ReleaseArtefactConfig] (hscaffold.model.core.config.release.artefact.config: name, kind, pack, folder, publish_to, credential_key, ...)\n    HarnessConfig.release: Optional[ReleaseConfig]",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the generic pack's release operations",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/pack/generic/release/test_release.py"
    ],
    "brief": "Write the tests, before the code, of `GenericPack.release_version` and `GenericPack.release_artefacts`, exactly as the interface pins them.\n\nSpecifications: REQ-T02-07 criterion 4 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the generic pack's version, build and publish commands are those its harness.yaml entry gives, and with none it builds no package. REQ-T02-06 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md). I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md).\n\nWhat to write, in `tests/extension/pack/generic/release/test_release.py`, one class `TestGenericRelease`. Use an entry `{\"id\": \"generic\", \"release\": {\"version\": {\"command\": \"mvn versions:set -DnewVersion={version}\", \"working-folder\": \"app\"}, \"build\": {\"command\": \"mvn package\", \"working-folder\": \"app\"}, \"files\": [\"target/*.jar\"], \"publish\": {\"command\": \"mvn deploy\", \"working-folder\": \"app\"}}}` and a `release.artefacts` entry `{\"name\": \"jar\", \"kind\": \"package\", \"pack\": \"generic\"}`:\n- `GenericPack().configured(config).release_version(\"1.2.0\", [\".\"])` gives one step named `release-version`, with arguments `[\"mvn\", \"versions:set\", \"-DnewVersion=1.2.0\"]`, in `app`.\n- `release_artefacts(config)` gives one `ReleaseArtefact`, built `[\"mvn\", \"package\"]` in `app`, with files `[\"target/*.jar\"]` and publish `[\"mvn\", \"deploy\"]`.\n- An entry with no `release`, or a bare `generic`, gives `[]` for both: no package is built.\n- An entry with `build` and `files` but no `publish` gives `publish == []`.\n- `configured` accepts the `release` key, since the pack takes its commands.\n- The five commands and `lacks()` are unchanged by a `release` key.\n\nBuild the HarnessConfig from `{\"project\": {\"name\": \"demo\"}, \"languages\": [entry], \"git\": {\"host\": \"github\"}, \"project-management\": {\"tool\": \"none\"}, \"ai-tools\": [{\"id\": \"claude-code\", \"scope\": \"project\"}], \"release\": {\"artefacts\": [...]}}`. `tests/extension/pack/generic/` holds 4 of its 5 files, so the file goes in the new sub-folder `release/`. Rules: AGENT.md \"Tests\".\n\nInterface (the tests and the code meet on it): src/hscaffold/extension/pack/generic/generic.py, class GenericPack(LanguagePack), overrides, under \"Publicly Exposed Methods\":\n    RELEASE_VERSION_STEP: ClassVar[str] = \"release-version\"\n    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...\n        # [] when self.declared is None, self.declared.release is None or its version is None. Otherwise one step:\n        #   CiStep(name=\"release-version\", arguments=self.declared.release.version_arguments(version), working_folder=self.declared.release.version.working_folder)\n        # The folders are not used: the entry's working-folder says where the command runs.\n    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...\n        # entry = the languages entry of config with id \"generic\". [] when there is none, when entry.release is None or entry.release.build is None, or when config.release is None.\n        # Otherwise one ReleaseArtefact per entry of config.release.artefacts with kind ArtefactKind.PACKAGE and pack == \"generic\", in order:\n        #   ReleaseArtefact(name=artefact.name, kind=ArtefactKind.PACKAGE, build=entry.release.build.arguments, working_folder=entry.release.build.working_folder,\n        #                   files=list(entry.release.files), publish=entry.release.publish.arguments if entry.release.publish else [],\n        #                   publish_to=artefact.publish_to, credential_key=artefact.credential_key)\n    configured(config) is unchanged: it returns GenericPack(entry) and accepts an entry with release.\nUses:\n    LanguageConfig.release: Optional[LanguageReleaseConfig] (hscaffold.model.core.config.language.release.config.LanguageReleaseConfig: version, build, publish: Optional[LanguageCommandConfig]; files: List[str]; VERSION_PLACEHOLDER = \"{version}\"; def version_arguments(self, version: str) -> List[str])\n    LanguageCommandConfig: command, working_folder, property arguments -> List[str]\n    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name, arguments, tool_versions={}, working_folder=\".\")\n    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name, kind, build, working_folder, files, publish, publish_to, credential_key)\n    ArtefactKind: hscaffold.model.core.config.release.enums.ArtefactKind\n    HarnessConfig.release: Optional[ReleaseConfig], ReleaseConfig.artefacts: List[ReleaseArtefactConfig]",
    "done_when": "The file exists and `uv run ruff check tests/extension/pack/generic/release` passes. `uv run pytest tests/extension/pack/generic/release -n 2` fails only because the operations or the `release` key are missing, never on a syntax error.",
    "interface": "src/hscaffold/extension/pack/generic/generic.py, class GenericPack(LanguagePack), overrides, under \"Publicly Exposed Methods\":\n    RELEASE_VERSION_STEP: ClassVar[str] = \"release-version\"\n    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...\n        # [] when self.declared is None, self.declared.release is None or its version is None. Otherwise one step:\n        #   CiStep(name=\"release-version\", arguments=self.declared.release.version_arguments(version), working_folder=self.declared.release.version.working_folder)\n        # The folders are not used: the entry's working-folder says where the command runs.\n    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...\n        # entry = the languages entry of config with id \"generic\". [] when there is none, when entry.release is None or entry.release.build is None, or when config.release is None.\n        # Otherwise one ReleaseArtefact per entry of config.release.artefacts with kind ArtefactKind.PACKAGE and pack == \"generic\", in order:\n        #   ReleaseArtefact(name=artefact.name, kind=ArtefactKind.PACKAGE, build=entry.release.build.arguments, working_folder=entry.release.build.working_folder,\n        #                   files=list(entry.release.files), publish=entry.release.publish.arguments if entry.release.publish else [],\n        #                   publish_to=artefact.publish_to, credential_key=artefact.credential_key)\n    configured(config) is unchanged: it returns GenericPack(entry) and accepts an entry with release.\nUses:\n    LanguageConfig.release: Optional[LanguageReleaseConfig] (hscaffold.model.core.config.language.release.config.LanguageReleaseConfig: version, build, publish: Optional[LanguageCommandConfig]; files: List[str]; VERSION_PLACEHOLDER = \"{version}\"; def version_arguments(self, version: str) -> List[str])\n    LanguageCommandConfig: command, working_folder, property arguments -> List[str]\n    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name, arguments, tool_versions={}, working_folder=\".\")\n    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name, kind, build, working_folder, files, publish, publish_to, credential_key)\n    ArtefactKind: hscaffold.model.core.config.release.enums.ArtefactKind\n    HarnessConfig.release: Optional[ReleaseConfig], ReleaseConfig.artefacts: List[ReleaseArtefactConfig]",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the artefact errors and the neutral build steps",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/release/artefact/exception/test_artefact_errors.py",
      "tests/module/board/release/artefact/step/test_step.py",
      "tests/module/board/release/artefact/step/stand_in_pack.py"
    ],
    "brief": "Write the tests, before the code, of the error family of the release artefacts and of `ArtefactSteps`, which renders a release's version and build steps as neutral `CiStep`s, exactly as the interface pins them.\n\nSpecifications: REQ-T02-07 criteria 5 and 6 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): an image is built with `docker buildx build`, tagged `<image>:<version>`; a binary runs the project's command. FL-F6-03 step 6 (docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md): the version is written into each manifest, then every artefact is built. UC-F6-11 steps 7 and 8 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). D62 (docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md).\n\nWhat to write:\n- `tests/module/board/release/artefact/exception/test_artefact_errors.py`: `TestArtefactErrors`. Every error subclasses `SEArtefactError`, which subclasses the `SEError` of `hscaffold.core.exception`. Each has its pinned `EXIT_CODE` (`ExitCode` of `hscaffold.core.exception.enums`). `__all__` is sorted.\n- `tests/module/board/release/artefact/step/stand_in_pack.py`: one class `StandInPack(FakeLanguagePack)` (from `tests.contract.language.pack.fake.pack`). It keeps the fake's id `fake` and overrides `release_version` (one step `release-version`, `[\"fake-version\", version]`, per folder) and `release_artefacts` (one `ReleaseArtefact` per `package` entry with `pack: fake`, built `[\"fake-build\"]` in its folder, files `[\"out/*\"]`).\n- `tests/module/board/release/artefact/step/test_step.py`: `TestArtefactSteps`, on a sample config:\n  - An image `{name: app-image, kind: image, image: ghcr.io/acme/app, folder: ., dockerfile: docker/Dockerfile, context: .}` gives `[\"docker\", \"buildx\", \"build\", \"--file\", \"docker/Dockerfile\", \"--tag\", \"ghcr.io/acme/app:1.2.0\", \".\"]`. Without dockerfile and context it uses `Dockerfile` and `.`.\n  - A binary gives its `command_arguments` in its folder.\n  - An archive gives no step.\n  - A `fake` package gives the stand-in's version step, then its build step named `build-<name>`, and the build steps follow `release.artefacts` order.\n  - `steps` is `version_steps + build_steps`.\n  - No `release` section gives `[]`.\n  - A version `1.2` raises the `SEReleaseVersionRefused` of `hscaffold.module.board.release.exception`.\n  - A package whose pack is not among `packs`, or whose pack returns no artefact of its name, raises `SEArtefactPackMissingError`.\n  - The same input gives the same steps.\n\nBuild the HarnessConfig from `{\"project\": {\"name\": \"demo\"}, \"languages\": [], \"git\": {\"host\": \"github\"}, \"project-management\": {\"tool\": \"none\"}, \"ai-tools\": [{\"id\": \"claude-code\", \"scope\": \"project\"}], \"release\": {\"artefacts\": [...]}}`. Rules: AGENT.md \"Tests\": a helper class gets its own file, no mocks.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.artefact.exception (src/hscaffold/module/board/release/artefact/exception/__init__.py re-exports artefact_errors.py in a sorted __all__):\n    class SEArtefactError(SEError)                       # hscaffold.core.exception.SEError; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE; \"Base class for every error raised while building a release's artefacts.\"\n    class SEArtefactFileMissingError(SEArtefactError)        # EXIT_CODE = ExitCode.FAILURE: a path, output or pattern gives no file, or a file is outside its root\n    class SEArtefactMetadataUnreadableError(SEArtefactError) # EXIT_CODE = ExitCode.FAILURE: a package file whose metadata cannot be read\n    class SEArtefactPackMissingError(SEArtefactError)        # EXIT_CODE = ExitCode.USAGE: a package artefact whose pack is not given, or whose pack returns no artefact of its name\n    class SEArtefactVersionMismatchError(SEArtefactError)    # EXIT_CODE = ExitCode.FAILURE: a file whose name or metadata gives another version than the release's\n    Each is built (message, action), like SEReleaseError of src/hscaffold/module/board/release/exception/release_errors.py.\n\nModule hscaffold.module.board.release.artefact.step.step (src/hscaffold/module/board/release/artefact/step/step.py):\n    class ArtefactSteps:\n        DOCKER_BUILD: ClassVar[Tuple[str, ...]] = (\"docker\", \"buildx\", \"build\")\n        DEFAULT_DOCKERFILE: ClassVar[str] = \"Dockerfile\"\n        DEFAULT_CONTEXT: ClassVar[str] = \".\"\n        BUILD_PREFIX: ClassVar[str] = \"build-\"\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def version_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]\n            # Checks version with ReleaseVersions().parse (hscaffold.module.board.release.version.version), raising SEReleaseVersionRefused. [] when config.release is None.\n            # For each pack, in the order given: folders = the folder of every config.release.artefacts entry with kind PACKAGE and pack == pack.describe().id, de-duplicated in order.\n            # When there are folders, extends with pack.release_version(version, folders).\n        def build_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]\n            # Checks version the same way. [] when config.release is None. One step per config.release.artefacts entry, in its order, chosen with match/case on entry.kind:\n            #   PACKAGE: the pack of packs with describe().id == entry.pack, and the ReleaseArtefact of pack.release_artefacts(config) named entry.name; either missing raises SEArtefactPackMissingError.\n            #            CiStep(name=\"build-\" + entry.name, arguments=artefact.build, working_folder=artefact.working_folder)\n            #   IMAGE:   CiStep(name=\"build-\" + entry.name, arguments=[\"docker\", \"buildx\", \"build\", \"--file\", entry.dockerfile or \"Dockerfile\", \"--tag\", f\"{entry.image}:{version}\", entry.context or \".\"], working_folder=entry.folder)\n            #   BINARY:  CiStep(name=\"build-\" + entry.name, arguments=entry.command_arguments, working_folder=entry.folder)\n            #   ARCHIVE: no step, since ArtefactArchive makes it\n        def steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]   # version_steps + build_steps\nUses:\n    LanguagePack (hscaffold.extension.pack.pack): describe().id, release_version(version: str, folders: Sequence[str]) -> List[CiStep], release_artefacts(config: HarnessConfig) -> List[ReleaseArtefact]\n    CiStep (hscaffold.model.extension.pack.ci.step.step): name, arguments, tool_versions, working_folder\n    ReleaseArtefact (hscaffold.model.extension.pack.release.artefact.artefact): name, kind, build, working_folder, files, publish, publish_to, credential_key\n    ReleaseArtefactConfig (hscaffold.model.core.config.release.artefact.config): name, kind, pack, folder, publish_to, credential_key, dockerfile, context, image, registry, command, outputs, paths, property command_arguments\n    ArtefactKind (hscaffold.model.core.config.release.enums): ARCHIVE, BINARY, IMAGE, PACKAGE\n    HarnessConfig.release: Optional[ReleaseConfig] (artefacts, artefacts_dir)",
    "done_when": "The three files exist and `uv run ruff check tests/module/board/release/artefact/exception tests/module/board/release/artefact/step` passes. `uv run pytest tests/module/board/release/artefact/exception tests/module/board/release/artefact/step -n 2` fails only because the pinned modules are missing, never on a syntax error.",
    "interface": "Module hscaffold.module.board.release.artefact.exception (src/hscaffold/module/board/release/artefact/exception/__init__.py re-exports artefact_errors.py in a sorted __all__):\n    class SEArtefactError(SEError)                       # hscaffold.core.exception.SEError; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE; \"Base class for every error raised while building a release's artefacts.\"\n    class SEArtefactFileMissingError(SEArtefactError)        # EXIT_CODE = ExitCode.FAILURE: a path, output or pattern gives no file, or a file is outside its root\n    class SEArtefactMetadataUnreadableError(SEArtefactError) # EXIT_CODE = ExitCode.FAILURE: a package file whose metadata cannot be read\n    class SEArtefactPackMissingError(SEArtefactError)        # EXIT_CODE = ExitCode.USAGE: a package artefact whose pack is not given, or whose pack returns no artefact of its name\n    class SEArtefactVersionMismatchError(SEArtefactError)    # EXIT_CODE = ExitCode.FAILURE: a file whose name or metadata gives another version than the release's\n    Each is built (message, action), like SEReleaseError of src/hscaffold/module/board/release/exception/release_errors.py.\n\nModule hscaffold.module.board.release.artefact.step.step (src/hscaffold/module/board/release/artefact/step/step.py):\n    class ArtefactSteps:\n        DOCKER_BUILD: ClassVar[Tuple[str, ...]] = (\"docker\", \"buildx\", \"build\")\n        DEFAULT_DOCKERFILE: ClassVar[str] = \"Dockerfile\"\n        DEFAULT_CONTEXT: ClassVar[str] = \".\"\n        BUILD_PREFIX: ClassVar[str] = \"build-\"\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def version_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]\n            # Checks version with ReleaseVersions().parse (hscaffold.module.board.release.version.version), raising SEReleaseVersionRefused. [] when config.release is None.\n            # For each pack, in the order given: folders = the folder of every config.release.artefacts entry with kind PACKAGE and pack == pack.describe().id, de-duplicated in order.\n            # When there are folders, extends with pack.release_version(version, folders).\n        def build_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]\n            # Checks version the same way. [] when config.release is None. One step per config.release.artefacts entry, in its order, chosen with match/case on entry.kind:\n            #   PACKAGE: the pack of packs with describe().id == entry.pack, and the ReleaseArtefact of pack.release_artefacts(config) named entry.name; either missing raises SEArtefactPackMissingError.\n            #            CiStep(name=\"build-\" + entry.name, arguments=artefact.build, working_folder=artefact.working_folder)\n            #   IMAGE:   CiStep(name=\"build-\" + entry.name, arguments=[\"docker\", \"buildx\", \"build\", \"--file\", entry.dockerfile or \"Dockerfile\", \"--tag\", f\"{entry.image}:{version}\", entry.context or \".\"], working_folder=entry.folder)\n            #   BINARY:  CiStep(name=\"build-\" + entry.name, arguments=entry.command_arguments, working_folder=entry.folder)\n            #   ARCHIVE: no step, since ArtefactArchive makes it\n        def steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]   # version_steps + build_steps\nUses:\n    LanguagePack (hscaffold.extension.pack.pack): describe().id, release_version(version: str, folders: Sequence[str]) -> List[CiStep], release_artefacts(config: HarnessConfig) -> List[ReleaseArtefact]\n    CiStep (hscaffold.model.extension.pack.ci.step.step): name, arguments, tool_versions, working_folder\n    ReleaseArtefact (hscaffold.model.extension.pack.release.artefact.artefact): name, kind, build, working_folder, files, publish, publish_to, credential_key\n    ReleaseArtefactConfig (hscaffold.model.core.config.release.artefact.config): name, kind, pack, folder, publish_to, credential_key, dockerfile, context, image, registry, command, outputs, paths, property command_arguments\n    ArtefactKind (hscaffold.model.core.config.release.enums): ARCHIVE, BINARY, IMAGE, PACKAGE\n    HarnessConfig.release: Optional[ReleaseConfig] (artefacts, artefacts_dir)",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of the archives and the binary outputs",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/release/artefact/archive/test_archive.py",
      "tests/module/board/release/artefact/output/test_output.py"
    ],
    "brief": "Write the tests, before the code, of `ArtefactArchive` and `ArtefactOutputs`, exactly as the interface pins them. `ArtefactArchive` makes an archive artefact as a `.tar.gz` and a `.zip` of its paths. `ArtefactOutputs` takes a binary artefact's outputs, each named with the version.\n\nSpecifications: REQ-T02-07 criterion 6 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the engine makes a `.tar.gz` and a `.zip` of the paths, or runs the project's command and takes its outputs, each named with the version. BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). Platforms budget (docs/specs/05-non-functional/platforms.md): the bytes of the same generated files never differ between two systems.\n\nWhat to write, on a sample project in `tmp_path`:\n- `tests/module/board/release/artefact/archive/test_archive.py`: `TestArtefactArchive`.\n  - `make` writes `<name>-1.2.0.tar.gz` and `<name>-1.2.0.zip` in `out_dir` (created if missing) and returns them in that order.\n  - Both hold the same members, each `<name>-1.2.0/<member>`, sorted: a listed file, every file below a listed folder, and every file a glob pattern matches.\n  - Two runs, and two copies of the project in different folders with different file times, give byte-identical archives.\n  - Every tar member has mtime 315532800, uid and gid 0, empty uname and gname, and mode 0o644. Every zip entry has date `(1980, 1, 1, 0, 0, 0)` and create_system 3.\n  - A path that gives no file raises `SEArtefactFileMissingError`.\n  - `members` lists the relative POSIX paths.\n- `tests/module/board/release/artefact/output/test_output.py`: `TestArtefactOutputs`.\n  - `versioned_name`, parametrised: `app` gives `app-1.2.0`, `app.exe` gives `app-1.2.0.exe`, `tool.tar.gz` gives `tool-1.2.0.tar.gz`, and `app-1.2.0.exe` is unchanged.\n  - `collect` copies each output, byte for byte, into `out_dir` under its versioned name, in order.\n  - A missing output raises `SEArtefactFileMissingError`.\n\nBuild the `ReleaseArtefactConfig`s with `model_validate` of `{\"name\": \"docs\", \"kind\": \"archive\", \"paths\": [...]}` and `{\"name\": \"cli\", \"kind\": \"binary\", \"command\": \"make cli\", \"outputs\": [\"bin/app\"]}`. Rules: AGENT.md \"Tests\". Use real files with `encoding=\"utf-8\"` and no mocks.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.artefact.archive.archive (src/hscaffold/module/board/release/artefact/archive/archive.py):\n    class ArtefactArchive:\n        TIMESTAMP_S: ClassVar[int] = 315532800          # 1980-01-01T00:00:00Z, the mtime of every member\n        ZIP_DATE: ClassVar[Tuple[int, int, int, int, int, int]] = (1980, 1, 1, 0, 0, 0)\n        FILE_MODE: ClassVar[int] = 0o644\n        ZIP_SYSTEM: ClassVar[int] = 3\n        SUFFIXES: ClassVar[Tuple[str, ...]] = (\".tar.gz\", \".zip\")\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def members(self, root: Path, artefact: ReleaseArtefactConfig) -> List[str]\n            # The POSIX paths, relative to root / artefact.folder, of every file artefact.paths give: a file, every file below a folder, or every file a glob pattern matches. Sorted, de-duplicated.\n            # Raises SEArtefactFileMissingError when a path gives no file.\n        def make(self, root: Path, artefact: ReleaseArtefactConfig, version: str, out_dir: Path) -> List[Path]\n            # Creates out_dir and writes out_dir / f\"{artefact.name}-{version}.tar.gz\" and out_dir / f\"{artefact.name}-{version}.zip\". Returns [tar_gz, zip].\n            # Every member is named f\"{artefact.name}-{version}/{member}\", in the order of members(), with its bytes read unchanged.\n            # Same bytes on every system and every run: tar members with mtime TIMESTAMP_S, uid 0, gid 0, uname \"\", gname \"\", mode FILE_MODE; gzip header mtime 0 and no file name;\n            # zip entries with date_time ZIP_DATE, create_system ZIP_SYSTEM, external_attr FILE_MODE << 16, ZIP_DEFLATED.\n            # Raises SEArtefactFileMissingError (from members).\n\nModule hscaffold.module.board.release.artefact.output.output (src/hscaffold/module/board/release/artefact/output/output.py):\n    class ArtefactOutputs:\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def versioned_name(self, name: str, version: str) -> str\n            # name unchanged when it already holds version. Otherwise f\"-{version}\" goes before the first suffix of a name whose dot is not its first character (\"app.exe\" -> \"app-1.2.0.exe\", \"tool.tar.gz\" -> \"tool-1.2.0.tar.gz\"), or at its end (\"app\" -> \"app-1.2.0\").\n        def collect(self, root: Path, artefact: ReleaseArtefactConfig, version: str, out_dir: Path) -> List[Path]\n            # Creates out_dir. Copies each of artefact.outputs (relative to root / artefact.folder), in order and byte for byte, to out_dir / versioned_name(Path(output).name, version). Returns the copies in order.\n            # Raises SEArtefactFileMissingError for an output that is not a file.\nUses:\n    ReleaseArtefactConfig (hscaffold.model.core.config.release.artefact.config): name, kind, folder, outputs, paths, ...\n    SEArtefactFileMissingError (hscaffold.module.board.release.artefact.exception), a subclass of SEArtefactError(SEError), built (message, action)",
    "done_when": "Both files exist and `uv run ruff check tests/module/board/release/artefact/archive tests/module/board/release/artefact/output` passes. `uv run pytest tests/module/board/release/artefact/archive tests/module/board/release/artefact/output -n 2` fails only because the pinned modules are missing, never on a syntax error.",
    "interface": "Module hscaffold.module.board.release.artefact.archive.archive (src/hscaffold/module/board/release/artefact/archive/archive.py):\n    class ArtefactArchive:\n        TIMESTAMP_S: ClassVar[int] = 315532800          # 1980-01-01T00:00:00Z, the mtime of every member\n        ZIP_DATE: ClassVar[Tuple[int, int, int, int, int, int]] = (1980, 1, 1, 0, 0, 0)\n        FILE_MODE: ClassVar[int] = 0o644\n        ZIP_SYSTEM: ClassVar[int] = 3\n        SUFFIXES: ClassVar[Tuple[str, ...]] = (\".tar.gz\", \".zip\")\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def members(self, root: Path, artefact: ReleaseArtefactConfig) -> List[str]\n            # The POSIX paths, relative to root / artefact.folder, of every file artefact.paths give: a file, every file below a folder, or every file a glob pattern matches. Sorted, de-duplicated.\n            # Raises SEArtefactFileMissingError when a path gives no file.\n        def make(self, root: Path, artefact: ReleaseArtefactConfig, version: str, out_dir: Path) -> List[Path]\n            # Creates out_dir and writes out_dir / f\"{artefact.name}-{version}.tar.gz\" and out_dir / f\"{artefact.name}-{version}.zip\". Returns [tar_gz, zip].\n            # Every member is named f\"{artefact.name}-{version}/{member}\", in the order of members(), with its bytes read unchanged.\n            # Same bytes on every system and every run: tar members with mtime TIMESTAMP_S, uid 0, gid 0, uname \"\", gname \"\", mode FILE_MODE; gzip header mtime 0 and no file name;\n            # zip entries with date_time ZIP_DATE, create_system ZIP_SYSTEM, external_attr FILE_MODE << 16, ZIP_DEFLATED.\n            # Raises SEArtefactFileMissingError (from members).\n\nModule hscaffold.module.board.release.artefact.output.output (src/hscaffold/module/board/release/artefact/output/output.py):\n    class ArtefactOutputs:\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def versioned_name(self, name: str, version: str) -> str\n            # name unchanged when it already holds version. Otherwise f\"-{version}\" goes before the first suffix of a name whose dot is not its first character (\"app.exe\" -> \"app-1.2.0.exe\", \"tool.tar.gz\" -> \"tool-1.2.0.tar.gz\"), or at its end (\"app\" -> \"app-1.2.0\").\n        def collect(self, root: Path, artefact: ReleaseArtefactConfig, version: str, out_dir: Path) -> List[Path]\n            # Creates out_dir. Copies each of artefact.outputs (relative to root / artefact.folder), in order and byte for byte, to out_dir / versioned_name(Path(output).name, version). Returns the copies in order.\n            # Raises SEArtefactFileMissingError for an output that is not a file.\nUses:\n    ReleaseArtefactConfig (hscaffold.model.core.config.release.artefact.config): name, kind, folder, outputs, paths, ...\n    SEArtefactFileMissingError (hscaffold.module.board.release.artefact.exception), a subclass of SEArtefactError(SEError), built (message, action)",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests of the checksums and the version check of built files",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/release/artefact/checksum/test_checksum.py",
      "tests/module/board/release/artefact/version/test_version.py"
    ],
    "brief": "Write the tests, before the code, of `ArtefactChecksums` and `ArtefactVersionCheck`, exactly as the interface pins them. `ArtefactChecksums` finds the built files of an artefact, records the SHA-256 checksum of each and writes `sha256sums.txt`. `ArtefactVersionCheck` refuses a built file whose name or metadata gives another version than the release's.\n\nSpecifications: REQ-T02-07 criterion 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): every built file has its SHA-256 checksum recorded, and a file whose name or metadata gives another version than the release's is refused. BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 step 8 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). Security budget (docs/specs/05-non-functional/security.md): artefacts without a checksum, 0. Platforms budget (docs/specs/05-non-functional/platforms.md).\n\nWhat to write, on sample files in `tmp_path`:\n- `tests/module/board/release/artefact/checksum/test_checksum.py`: `TestArtefactChecksums`.\n  - `find(folder, [\"dist/*.whl\", \"dist/*.tar.gz\"])` gives the matching files sorted. A pattern that matches nothing raises `SEArtefactFileMissingError`.\n  - `record(\"pkg\", files, root)` gives one `ArtefactFile` per file, in order, with its POSIX path relative to root and `hashlib.sha256` of its bytes. A missing file, or one outside root, raises `SEArtefactFileMissingError`.\n  - `write(files, out_dir)` writes `out_dir/sha256sums.txt`, one `<sha256>  <path>` line per file sorted by path, with `\\n` endings read back as bytes, and returns its path. Two writes give the same bytes.\n- `tests/module/board/release/artefact/version/test_version.py`: `TestArtefactVersionCheck`.\n  - `name_versions`, parametrised: `demo-1.2.0-py3-none-any.whl` gives `[\"1.2.0\"]`, `demo-1.2.0.tar.gz` gives `[\"1.2.0\"]`, `app` gives `[]`, `lib-x86_64.so` gives `[]`.\n  - `metadata_version` reads `Version:` from a sample wheel's `demo-1.2.0.dist-info/METADATA` (built with zipfile), from a sample sdist's `demo-1.2.0/PKG-INFO` (built with tarfile), and `version` from a sample npm tarball's `package/package.json`. It gives None for another file, or for a `.tar.gz` without `PKG-INFO`. A `.whl` that is no zip raises `SEArtefactMetadataUnreadableError`.\n  - `check(files, \"1.2.0\")` passes for matching files. It raises `SEArtefactVersionMismatchError`, naming the file, for `demo-1.3.0.tar.gz`, and for a wheel named `1.2.0` whose METADATA says `1.1.0`.\n\nImport `ArtefactFile` from `hscaffold.model.module.board.release.artefact.file.file`. Rules: AGENT.md \"Tests\". Use real files and no mocks.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.artefact.checksum.checksum (src/hscaffold/module/board/release/artefact/checksum/checksum.py):\n    class ArtefactChecksums:\n        FILE_NAME: ClassVar[str] = \"sha256sums.txt\"\n        CHUNK_SIZE_BYTES: ClassVar[int] = 1048576\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def find(self, folder: Path, patterns: Sequence[str]) -> List[Path]\n            # Every file below folder that a pattern matches (Path.glob), sorted by POSIX path, de-duplicated. Raises SEArtefactFileMissingError when a pattern matches no file.\n        def record(self, artefact: str, files: Sequence[Path], root: Path) -> List[ArtefactFile]\n            # One ArtefactFile(artefact=artefact, path=<POSIX path relative to root>, sha256=<lower-case hex SHA-256 of its bytes, read in CHUNK_SIZE_BYTES chunks>) per file, in the order given.\n            # Raises SEArtefactFileMissingError for a file that does not exist or is outside root.\n        def write(self, files: Sequence[ArtefactFile], out_dir: Path) -> Path\n            # Creates out_dir and writes out_dir / FILE_NAME: one line f\"{file.sha256}  {file.path}\\n\" per file, sorted by path, in UTF-8 with \"\\n\" line endings on every system. Returns its path.\n\nModule hscaffold.module.board.release.artefact.version.version (src/hscaffold/module/board/release/artefact/version/version.py):\n    class ArtefactVersionCheck:\n        VERSION_PATTERN: ClassVar[str] = r\"(?<![0-9.])[0-9]+\\.[0-9]+\\.[0-9]+(?![0-9]|\\.[0-9])\"\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def name_versions(self, name: str) -> List[str]\n            # Every match of VERSION_PATTERN in a file name, in order.\n        def metadata_version(self, file: Path) -> Optional[str]\n            # \".whl\": the \"Version:\" line of its \"*.dist-info/METADATA\". \".tar.gz\": the \"Version:\" line of a \"PKG-INFO\" one folder deep, or None when there is none.\n            # \".tgz\": the \"version\" of \"package/package.json\". Any other file: None.\n            # Raises SEArtefactMetadataUnreadableError for a .whl, .tar.gz or .tgz that is no readable archive, or whose metadata file holds no version.\n        def check(self, files: Sequence[Path], version: str) -> None\n            # Raises SEArtefactVersionMismatchError, naming the file, for the first file whose name holds a version other than version, or whose metadata_version is not None and differs from version.\nUses:\n    ArtefactFile (hscaffold.model.module.board.release.artefact.file.file): artefact: str, path: str, sha256: str (64 lower-case hex)\n    SEArtefactFileMissingError, SEArtefactMetadataUnreadableError, SEArtefactVersionMismatchError (hscaffold.module.board.release.artefact.exception), subclasses of SEArtefactError(SEError), built (message, action)",
    "done_when": "Both files exist and `uv run ruff check tests/module/board/release/artefact/checksum tests/module/board/release/artefact/version` passes. `uv run pytest tests/module/board/release/artefact/checksum tests/module/board/release/artefact/version -n 2` fails only because the pinned modules are missing, never on a syntax error.",
    "interface": "Module hscaffold.module.board.release.artefact.checksum.checksum (src/hscaffold/module/board/release/artefact/checksum/checksum.py):\n    class ArtefactChecksums:\n        FILE_NAME: ClassVar[str] = \"sha256sums.txt\"\n        CHUNK_SIZE_BYTES: ClassVar[int] = 1048576\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def find(self, folder: Path, patterns: Sequence[str]) -> List[Path]\n            # Every file below folder that a pattern matches (Path.glob), sorted by POSIX path, de-duplicated. Raises SEArtefactFileMissingError when a pattern matches no file.\n        def record(self, artefact: str, files: Sequence[Path], root: Path) -> List[ArtefactFile]\n            # One ArtefactFile(artefact=artefact, path=<POSIX path relative to root>, sha256=<lower-case hex SHA-256 of its bytes, read in CHUNK_SIZE_BYTES chunks>) per file, in the order given.\n            # Raises SEArtefactFileMissingError for a file that does not exist or is outside root.\n        def write(self, files: Sequence[ArtefactFile], out_dir: Path) -> Path\n            # Creates out_dir and writes out_dir / FILE_NAME: one line f\"{file.sha256}  {file.path}\\n\" per file, sorted by path, in UTF-8 with \"\\n\" line endings on every system. Returns its path.\n\nModule hscaffold.module.board.release.artefact.version.version (src/hscaffold/module/board/release/artefact/version/version.py):\n    class ArtefactVersionCheck:\n        VERSION_PATTERN: ClassVar[str] = r\"(?<![0-9.])[0-9]+\\.[0-9]+\\.[0-9]+(?![0-9]|\\.[0-9])\"\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def name_versions(self, name: str) -> List[str]\n            # Every match of VERSION_PATTERN in a file name, in order.\n        def metadata_version(self, file: Path) -> Optional[str]\n            # \".whl\": the \"Version:\" line of its \"*.dist-info/METADATA\". \".tar.gz\": the \"Version:\" line of a \"PKG-INFO\" one folder deep, or None when there is none.\n            # \".tgz\": the \"version\" of \"package/package.json\". Any other file: None.\n            # Raises SEArtefactMetadataUnreadableError for a .whl, .tar.gz or .tgz that is no readable archive, or whose metadata file holds no version.\n        def check(self, files: Sequence[Path], version: str) -> None\n            # Raises SEArtefactVersionMismatchError, naming the file, for the first file whose name holds a version other than version, or whose metadata_version is not None and differs from version.\nUses:\n    ArtefactFile (hscaffold.model.module.board.release.artefact.file.file): artefact: str, path: str, sha256: str (64 lower-case hex)\n    SEArtefactFileMissingError, SEArtefactMetadataUnreadableError, SEArtefactVersionMismatchError (hscaffold.module.board.release.artefact.exception), subclasses of SEArtefactError(SEError), built (message, action)",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "The release section models of harness.yaml",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/core/config/release/__init__.py",
      "src/hscaffold/model/core/config/release/enums.py",
      "src/hscaffold/model/core/config/release/config.py",
      "src/hscaffold/model/core/config/release/exception/__init__.py",
      "src/hscaffold/model/core/config/release/exception/release_config_exceptions.py",
      "src/hscaffold/model/core/config/release/artefact/__init__.py",
      "src/hscaffold/model/core/config/release/artefact/config.py",
      "src/hscaffold/model/core/config/release/artefact/exception/__init__.py",
      "src/hscaffold/model/core/config/release/artefact/exception/release_artefact_config_exceptions.py",
      "src/hscaffold/model/core/config/harness/config/config.py",
      "tests/model/core/config/harness/config/test_config.py"
    ],
    "brief": "Implement the models of the `release` section of harness.yaml and add the section to `HarnessConfig`, exactly as the interface pins them, so that the tests K01 wrote pass.\n\nSpecifications: E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md): each artefact of `release.artefacts` has a `name`, a `kind` (`package`, `image`, `binary` or `archive`), what builds it (a language pack and its folder for a package, the project's settings for the other kinds), `publish-to` (none by default) and a `credential-key` that names a secret and never holds one. I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): the `release` section's `artefacts` and `artefacts-dir`. REQ-T02-07 criteria 5 and 6 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md).\n\nHow:\n- Follow `src/hscaffold/model/core/config/board/` as the pattern: a `HarnessSection` model, its exceptions grouped in one file, base first and the others sorted, re-exported by `exception/__init__.py` in a sorted `__all__`.\n- AGENT.md \"Pydantic models\": every field has a `Field(description=...)` and a `validate_<field>` (`mode=\"before\"`) that raises its own exception. None becomes the default. Strings are stripped. A `bool` is refused where a string is expected.\n- The enum goes in `release/enums.py`, with `@unique` and its members under `Attributes:`.\n- Models never log, import only `hscaffold.model` and `hscaffold.core.exception`, and have no `@classmethod`.\n- Add `release` to `HarnessConfig` exactly as `board` is: the field, `validate_release`, and its line under `Attributes:`. A file without `release` must behave and dump as today.\n- If another test of `tests/` compares HarnessConfig's fields with a page and now fails, report it in `blocked_by` instead of changing that page.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.core.config.release.enums (src/hscaffold/model/core/config/release/enums.py):\n    @unique\n    class ArtefactKind(StrEnum):\n        ARCHIVE = \"archive\"\n        BINARY = \"binary\"\n        IMAGE = \"image\"\n        PACKAGE = \"package\"\n\nModule hscaffold.model.core.config.release.artefact.config (src/hscaffold/model/core/config/release/artefact/config.py):\n    class ReleaseArtefactConfig(HarnessSection):   # hscaffold.model.core.config.harness_section.HarnessSection: frozen, extra keys refused, kebab-case keys\n        SECTION: ClassVar[str] = \"release.artefacts\"\n        NAME_PATTERN: ClassVar[str] = r\"[A-Za-z0-9][A-Za-z0-9._-]*\"\n        SHELL_OPERATORS: ClassVar[Tuple[str, ...]] = (\"&&\", \"||\", \"|\", \";\", \"&\", \">\", \">>\", \"<\")\n        name: str                          # key name, required, stripped, re.fullmatch(NAME_PATTERN)\n        kind: ArtefactKind                 # key kind, required\n        pack: Optional[str] = None         # key pack: the id of the language pack that builds a package\n        folder: str = \".\"                  # key folder: relative POSIX folder the artefact is built in\n        publish_to: Optional[str] = None   # key publish-to: the index or registry URL, None = not published\n        credential_key: Optional[str] = None  # key credential-key: names a secret of the host, never holds one\n        dockerfile: Optional[str] = None   # key dockerfile (image only): relative POSIX path, None = \"Dockerfile\"\n        context: Optional[str] = None      # key context (image only): relative POSIX folder, None = \".\"\n        image: Optional[str] = None        # key image (image only): the image name, tagged <image>:<version>\n        registry: Optional[str] = None     # key registry (image only)\n        command: Optional[str] = None      # key command (binary only): one command line\n        outputs: List[str] = []            # key outputs (binary only): relative POSIX paths the command makes\n        paths: List[str] = []              # key paths (archive only): relative POSIX files, folders or glob patterns\n\n        @property\n        def command_arguments(self) -> List[str]: ...   # shlex.split(command, posix=True), [] when command is None\n\n    Validators (mode=\"before\", None becomes the default):\n        name -> SEReleaseArtefactConfigInvalidName (not a string, empty, or not matching NAME_PATTERN)\n        kind -> SEReleaseArtefactConfigInvalidKind (not an ArtefactKind value)\n        pack, publish_to, credential_key, image, registry -> SEReleaseArtefactConfigInvalidText (neither None nor a non-empty string; kept stripped)\n        folder, dockerfile, context -> SEReleaseArtefactConfigInvalidPath (not a string, empty, holds a backslash or a \"..\" part, starts with \"/\" or \"~\", or has a drive letter)\n        command -> SEReleaseArtefactConfigInvalidCommand (not a one-line string, an unclosed quote, or an argument in SHELL_OPERATORS; the message never quotes the command)\n        outputs, paths -> SEReleaseArtefactConfigInvalidPaths (not a list of strings each passing the path rule)\n        @model_validator(mode=\"after\") -> SEReleaseArtefactConfigKindMismatch: a field its kind needs is missing (package: pack; image: image; binary: command and non-empty outputs; archive: non-empty paths), or a field of another kind is set (pack on a non-package; dockerfile, context, image or registry on a non-image; command or outputs on a non-binary; paths on a non-archive)\n\n    Exceptions in release_artefact_config_exceptions.py, re-exported by hscaffold.model.core.config.release.artefact.exception in a sorted __all__, base first, each built (message, action) like those of src/hscaffold/model/core/config/board/exception/board_config_exceptions.py:\n        SEInvalidReleaseArtefactConfigException (base)\n        SEReleaseArtefactConfigInvalidCommand, SEReleaseArtefactConfigInvalidKind, SEReleaseArtefactConfigInvalidName, SEReleaseArtefactConfigInvalidPath, SEReleaseArtefactConfigInvalidPaths, SEReleaseArtefactConfigInvalidText, SEReleaseArtefactConfigKindMismatch (each a subclass of the base)\n\nModule hscaffold.model.core.config.release.config (src/hscaffold/model/core/config/release/config.py):\n    class ReleaseConfig(HarnessSection):\n        SECTION: ClassVar[str] = \"release\"\n        artefacts: List[ReleaseArtefactConfig] = []   # key artefacts, None -> []\n        artefacts_dir: str = \"artefacts\"               # key artefacts-dir: relative POSIX folder, None -> \"artefacts\"\n    Validators: artefacts not a list -> SEReleaseConfigInvalidArtefacts; artefacts_dir failing the path rule -> SEReleaseConfigInvalidArtefactsDir; @model_validator(mode=\"after\"): two artefacts with the same name -> SEReleaseConfigInvalidArtefacts\n    Exceptions in release_config_exceptions.py, re-exported by hscaffold.model.core.config.release.exception: SEInvalidReleaseConfigException (base), SEReleaseConfigInvalidArtefacts, SEReleaseConfigInvalidArtefactsDir\n\nHarnessConfig (hscaffold.model.core.config.harness.config.config, src/hscaffold/model/core/config/harness/config/config.py) gains:\n    release: Optional[ReleaseConfig] = Field(default=None, ...)   # key release, absent unless the file writes it\n    @field_validator(\"release\", mode=\"before\") def validate_release(cls, value: JsonValue) -> Union[JsonValue, ReleaseConfig]   # None -> None, else the value, left to ReleaseConfig like validate_board\n    A harness.yaml without release validates and dumps as it does today, as the board section does.",
    "done_when": "`uv run pytest tests/model/core/config -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/core/config` and `uv run mypy src/hscaffold/model/core/config`.",
    "interface": "Module hscaffold.model.core.config.release.enums (src/hscaffold/model/core/config/release/enums.py):\n    @unique\n    class ArtefactKind(StrEnum):\n        ARCHIVE = \"archive\"\n        BINARY = \"binary\"\n        IMAGE = \"image\"\n        PACKAGE = \"package\"\n\nModule hscaffold.model.core.config.release.artefact.config (src/hscaffold/model/core/config/release/artefact/config.py):\n    class ReleaseArtefactConfig(HarnessSection):   # hscaffold.model.core.config.harness_section.HarnessSection: frozen, extra keys refused, kebab-case keys\n        SECTION: ClassVar[str] = \"release.artefacts\"\n        NAME_PATTERN: ClassVar[str] = r\"[A-Za-z0-9][A-Za-z0-9._-]*\"\n        SHELL_OPERATORS: ClassVar[Tuple[str, ...]] = (\"&&\", \"||\", \"|\", \";\", \"&\", \">\", \">>\", \"<\")\n        name: str                          # key name, required, stripped, re.fullmatch(NAME_PATTERN)\n        kind: ArtefactKind                 # key kind, required\n        pack: Optional[str] = None         # key pack: the id of the language pack that builds a package\n        folder: str = \".\"                  # key folder: relative POSIX folder the artefact is built in\n        publish_to: Optional[str] = None   # key publish-to: the index or registry URL, None = not published\n        credential_key: Optional[str] = None  # key credential-key: names a secret of the host, never holds one\n        dockerfile: Optional[str] = None   # key dockerfile (image only): relative POSIX path, None = \"Dockerfile\"\n        context: Optional[str] = None      # key context (image only): relative POSIX folder, None = \".\"\n        image: Optional[str] = None        # key image (image only): the image name, tagged <image>:<version>\n        registry: Optional[str] = None     # key registry (image only)\n        command: Optional[str] = None      # key command (binary only): one command line\n        outputs: List[str] = []            # key outputs (binary only): relative POSIX paths the command makes\n        paths: List[str] = []              # key paths (archive only): relative POSIX files, folders or glob patterns\n\n        @property\n        def command_arguments(self) -> List[str]: ...   # shlex.split(command, posix=True), [] when command is None\n\n    Validators (mode=\"before\", None becomes the default):\n        name -> SEReleaseArtefactConfigInvalidName (not a string, empty, or not matching NAME_PATTERN)\n        kind -> SEReleaseArtefactConfigInvalidKind (not an ArtefactKind value)\n        pack, publish_to, credential_key, image, registry -> SEReleaseArtefactConfigInvalidText (neither None nor a non-empty string; kept stripped)\n        folder, dockerfile, context -> SEReleaseArtefactConfigInvalidPath (not a string, empty, holds a backslash or a \"..\" part, starts with \"/\" or \"~\", or has a drive letter)\n        command -> SEReleaseArtefactConfigInvalidCommand (not a one-line string, an unclosed quote, or an argument in SHELL_OPERATORS; the message never quotes the command)\n        outputs, paths -> SEReleaseArtefactConfigInvalidPaths (not a list of strings each passing the path rule)\n        @model_validator(mode=\"after\") -> SEReleaseArtefactConfigKindMismatch: a field its kind needs is missing (package: pack; image: image; binary: command and non-empty outputs; archive: non-empty paths), or a field of another kind is set (pack on a non-package; dockerfile, context, image or registry on a non-image; command or outputs on a non-binary; paths on a non-archive)\n\n    Exceptions in release_artefact_config_exceptions.py, re-exported by hscaffold.model.core.config.release.artefact.exception in a sorted __all__, base first, each built (message, action) like those of src/hscaffold/model/core/config/board/exception/board_config_exceptions.py:\n        SEInvalidReleaseArtefactConfigException (base)\n        SEReleaseArtefactConfigInvalidCommand, SEReleaseArtefactConfigInvalidKind, SEReleaseArtefactConfigInvalidName, SEReleaseArtefactConfigInvalidPath, SEReleaseArtefactConfigInvalidPaths, SEReleaseArtefactConfigInvalidText, SEReleaseArtefactConfigKindMismatch (each a subclass of the base)\n\nModule hscaffold.model.core.config.release.config (src/hscaffold/model/core/config/release/config.py):\n    class ReleaseConfig(HarnessSection):\n        SECTION: ClassVar[str] = \"release\"\n        artefacts: List[ReleaseArtefactConfig] = []   # key artefacts, None -> []\n        artefacts_dir: str = \"artefacts\"               # key artefacts-dir: relative POSIX folder, None -> \"artefacts\"\n    Validators: artefacts not a list -> SEReleaseConfigInvalidArtefacts; artefacts_dir failing the path rule -> SEReleaseConfigInvalidArtefactsDir; @model_validator(mode=\"after\"): two artefacts with the same name -> SEReleaseConfigInvalidArtefacts\n    Exceptions in release_config_exceptions.py, re-exported by hscaffold.model.core.config.release.exception: SEInvalidReleaseConfigException (base), SEReleaseConfigInvalidArtefacts, SEReleaseConfigInvalidArtefactsDir\n\nHarnessConfig (hscaffold.model.core.config.harness.config.config, src/hscaffold/model/core/config/harness/config/config.py) gains:\n    release: Optional[ReleaseConfig] = Field(default=None, ...)   # key release, absent unless the file writes it\n    @field_validator(\"release\", mode=\"before\") def validate_release(cls, value: JsonValue) -> Union[JsonValue, ReleaseConfig]   # None -> None, else the value, left to ReleaseConfig like validate_board\n    A harness.yaml without release validates and dumps as it does today, as the board section does.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "The release key of a languages entry",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/core/config/language/release/__init__.py",
      "src/hscaffold/model/core/config/language/release/config.py",
      "src/hscaffold/model/core/config/language/release/exception/__init__.py",
      "src/hscaffold/model/core/config/language/release/exception/language_release_config_exceptions.py",
      "src/hscaffold/model/core/config/language/config.py"
    ],
    "brief": "Implement `LanguageReleaseConfig` and the optional `release` key of `LanguageConfig`, exactly as the interface pins them, so that the tests K02 wrote pass. The generic pack reads its version, build and publish commands from this key.\n\nSpecifications: REQ-T02-07 criterion 4 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the generic pack's version, build and publish commands are those its harness.yaml entry gives, and with none it builds no package. REQ-T02-06 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md): the generic pack takes its commands from the project's `harness.yaml`. I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).\n\nHow:\n- Follow `src/hscaffold/model/core/config/language/command/` as the pattern: a `HarnessSection` model, its grouped exceptions file, base first, re-exported in a sorted `__all__`.\n- AGENT.md \"Pydantic models\": a `Field(description=...)` and a `validate_<field>` per field. Models never log, import only `hscaffold.model` and `hscaffold.core.exception`, and have no `@classmethod`.\n- In `LanguageConfig`, add the field, `validate_release`, its line under `Attributes:`, and the `serialize_entry` change.\n- Entries without `release` must dump exactly as today, which `tests/model/core/config/language` and `tests/extension/pack/generic` check.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.core.config.language.release.config (src/hscaffold/model/core/config/language/release/config.py):\n    class LanguageReleaseConfig(HarnessSection):   # hscaffold.model.core.config.harness_section.HarnessSection\n        SECTION: ClassVar[str] = \"languages.release\"\n        VERSION_PLACEHOLDER: ClassVar[str] = \"{version}\"\n        version: Optional[LanguageCommandConfig] = None   # key version: the command that writes a release's version\n        build: Optional[LanguageCommandConfig] = None     # key build: the command that builds the package\n        files: List[str] = []                             # key files: patterns of the files the build makes, relative to build.working_folder\n        publish: Optional[LanguageCommandConfig] = None   # key publish: the command that publishes them\n        (LanguageCommandConfig is hscaffold.model.core.config.language.command.config.LanguageCommandConfig: keys command and working-folder, property arguments -> List[str])\n\n        def version_arguments(self, version: str) -> List[str]: ...   # the arguments of self.version with every VERSION_PLACEHOLDER replaced by version, [] when self.version is None\n\n    Validators: files (mode=\"before\", None -> []) -> SELanguageReleaseConfigInvalidFiles when it is not a list of non-empty relative POSIX patterns (no backslash, no \"..\" part, no leading \"/\" or \"~\", no drive letter)\n    @model_validator(mode=\"after\"): build set with files empty, or files set without build -> SELanguageReleaseConfigInvalidFiles; publish set without build -> SELanguageReleaseConfigInvalidPublish\n    Exceptions in language_release_config_exceptions.py, re-exported by hscaffold.model.core.config.language.release.exception in a sorted __all__, base first, built (message, action) like src/hscaffold/model/core/config/language/exception/language_config_exceptions.py:\n        SEInvalidLanguageReleaseConfigException (base), SELanguageReleaseConfigInvalidFiles, SELanguageReleaseConfigInvalidPublish\n\nLanguageConfig (hscaffold.model.core.config.language.config, src/hscaffold/model/core/config/language/config.py) gains:\n    release: Optional[LanguageReleaseConfig] = Field(default=None, ...)   # key release\n    @field_validator(\"release\", mode=\"before\") def validate_release(cls, value: JsonValue) -> Union[JsonValue, LanguageReleaseConfig]   # None -> None, else the value\n    serialize_entry: the bare id only when toolchain, commands and release are all None; otherwise the mapping as today, plus \"release\": self.release.model_dump(mode=\"json\", exclude_none=True) written after \"commands\" when release is set.",
    "done_when": "`uv run pytest tests/model/core/config/language tests/extension/pack/generic/test_unchanged.py tests/extension/pack/generic/test_operations.py -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/core/config/language` and `uv run mypy src/hscaffold/model/core/config/language`.",
    "interface": "Module hscaffold.model.core.config.language.release.config (src/hscaffold/model/core/config/language/release/config.py):\n    class LanguageReleaseConfig(HarnessSection):   # hscaffold.model.core.config.harness_section.HarnessSection\n        SECTION: ClassVar[str] = \"languages.release\"\n        VERSION_PLACEHOLDER: ClassVar[str] = \"{version}\"\n        version: Optional[LanguageCommandConfig] = None   # key version: the command that writes a release's version\n        build: Optional[LanguageCommandConfig] = None     # key build: the command that builds the package\n        files: List[str] = []                             # key files: patterns of the files the build makes, relative to build.working_folder\n        publish: Optional[LanguageCommandConfig] = None   # key publish: the command that publishes them\n        (LanguageCommandConfig is hscaffold.model.core.config.language.command.config.LanguageCommandConfig: keys command and working-folder, property arguments -> List[str])\n\n        def version_arguments(self, version: str) -> List[str]: ...   # the arguments of self.version with every VERSION_PLACEHOLDER replaced by version, [] when self.version is None\n\n    Validators: files (mode=\"before\", None -> []) -> SELanguageReleaseConfigInvalidFiles when it is not a list of non-empty relative POSIX patterns (no backslash, no \"..\" part, no leading \"/\" or \"~\", no drive letter)\n    @model_validator(mode=\"after\"): build set with files empty, or files set without build -> SELanguageReleaseConfigInvalidFiles; publish set without build -> SELanguageReleaseConfigInvalidPublish\n    Exceptions in language_release_config_exceptions.py, re-exported by hscaffold.model.core.config.language.release.exception in a sorted __all__, base first, built (message, action) like src/hscaffold/model/core/config/language/exception/language_config_exceptions.py:\n        SEInvalidLanguageReleaseConfigException (base), SELanguageReleaseConfigInvalidFiles, SELanguageReleaseConfigInvalidPublish\n\nLanguageConfig (hscaffold.model.core.config.language.config, src/hscaffold/model/core/config/language/config.py) gains:\n    release: Optional[LanguageReleaseConfig] = Field(default=None, ...)   # key release\n    @field_validator(\"release\", mode=\"before\") def validate_release(cls, value: JsonValue) -> Union[JsonValue, LanguageReleaseConfig]   # None -> None, else the value\n    serialize_entry: the bare id only when toolchain, commands and release are all None; otherwise the mapping as today, plus \"release\": self.release.model_dump(mode=\"json\", exclude_none=True) written after \"commands\" when release is set.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "The ArtefactFile model of a built file and its checksum",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/model/module/board/release/artefact/__init__.py",
      "src/hscaffold/model/module/board/release/artefact/file/__init__.py",
      "src/hscaffold/model/module/board/release/artefact/file/file.py",
      "src/hscaffold/model/module/board/release/artefact/file/exception/__init__.py",
      "src/hscaffold/model/module/board/release/artefact/file/exception/artefact_file_exceptions.py"
    ],
    "brief": "Implement the `ArtefactFile` model and its exceptions, exactly as the interface pins them, so that `tests/model/module/board/release/artefact/file/test_file.py` (from K03) passes. The model is one built file of a release's artefact and its SHA-256 checksum.\n\nSpecifications: REQ-T02-07 criterion 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): every artefact built has its SHA-256 checksum recorded. BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md): each artefact is checksummed. UC-F6-11 step 8 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). Security budget (docs/specs/05-non-functional/security.md).\n\nHow:\n- Follow `src/hscaffold/model/module/board/release/record/` as the pattern: a frozen `BaseModel` with `extra=\"forbid\"`, a validator per field raising its own exception, and the grouped exceptions file re-exported in a sorted `__all__`.\n- AGENT.md \"Pydantic models\" and \"Exceptions\" apply. No `@classmethod`, no logging. Leave `ReleaseArtefact` alone: it belongs to K13.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.pack.release.artefact.artefact (src/hscaffold/model/extension/pack/release/artefact/artefact.py):\n    class ReleaseArtefact(BaseModel):\n        model_config = ConfigDict(extra=\"forbid\", frozen=True)\n        NAME_PATTERN: ClassVar[str] = r\"[A-Za-z0-9][A-Za-z0-9._-]*\"\n        name: str                                  # non-empty, stripped, re.fullmatch(NAME_PATTERN)\n        kind: ArtefactKind = ArtefactKind.PACKAGE  # hscaffold.model.core.config.release.enums.ArtefactKind; only PACKAGE accepted\n        build: List[str]                           # the program and its arguments: non-empty list of non-empty strings, stripped\n        working_folder: str = \".\"                  # relative POSIX folder (RelativePath().is_relative(value, allow_root=True) of hscaffold.model.extension.pack.relative.path.path), None -> \".\"\n        files: List[str]                           # patterns of the files the build makes, relative to working_folder: non-empty list of relative POSIX patterns\n        publish: List[str] = []                    # the publish command, [] = not published; a list of non-empty strings, None -> []\n        publish_to: Optional[str] = None           # the index or registry URL, None or a non-empty stripped string\n        credential_key: Optional[str] = None       # names a secret of the host, None or a non-empty stripped string\n    Validators (mode=\"before\") and their exceptions, in release_artefact_exceptions.py, re-exported by hscaffold.model.extension.pack.release.artefact.exception in a sorted __all__, base first, built (message, action) like src/hscaffold/model/extension/pack/ci/step/exception/ci_step_exceptions.py:\n        SEInvalidReleaseArtefactException (base)\n        SEReleaseArtefactInvalidBuild (build), SEReleaseArtefactInvalidCredentialKey (credential_key), SEReleaseArtefactInvalidFiles (files), SEReleaseArtefactInvalidKind (kind not PACKAGE or not an ArtefactKind value), SEReleaseArtefactInvalidName (name), SEReleaseArtefactInvalidPublish (publish), SEReleaseArtefactInvalidPublishTo (publish_to), SEReleaseArtefactInvalidWorkingFolder (working_folder)\n\nModule hscaffold.model.module.board.release.artefact.file.file (src/hscaffold/model/module/board/release/artefact/file/file.py):\n    class ArtefactFile(BaseModel):\n        model_config = ConfigDict(extra=\"forbid\", frozen=True)\n        artefact: str   # the name of the artefact the file belongs to, non-empty, stripped\n        path: str       # the file's relative POSIX path: no backslash, no \"..\" part, no leading \"/\" or \"~\", no drive letter\n        sha256: str     # its SHA-256 digest: stripped and lower-cased, then exactly 64 characters of [0-9a-f]\n    Exceptions in artefact_file_exceptions.py, re-exported by hscaffold.model.module.board.release.artefact.file.exception in a sorted __all__, base first:\n        SEInvalidArtefactFileException (base), SEArtefactFileInvalidArtefact, SEArtefactFileInvalidPath, SEArtefactFileInvalidSha256",
    "done_when": "`uv run pytest tests/model/module/board/release -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/board/release/artefact` and `uv run mypy src/hscaffold/model/module/board/release/artefact`.",
    "interface": "Module hscaffold.model.extension.pack.release.artefact.artefact (src/hscaffold/model/extension/pack/release/artefact/artefact.py):\n    class ReleaseArtefact(BaseModel):\n        model_config = ConfigDict(extra=\"forbid\", frozen=True)\n        NAME_PATTERN: ClassVar[str] = r\"[A-Za-z0-9][A-Za-z0-9._-]*\"\n        name: str                                  # non-empty, stripped, re.fullmatch(NAME_PATTERN)\n        kind: ArtefactKind = ArtefactKind.PACKAGE  # hscaffold.model.core.config.release.enums.ArtefactKind; only PACKAGE accepted\n        build: List[str]                           # the program and its arguments: non-empty list of non-empty strings, stripped\n        working_folder: str = \".\"                  # relative POSIX folder (RelativePath().is_relative(value, allow_root=True) of hscaffold.model.extension.pack.relative.path.path), None -> \".\"\n        files: List[str]                           # patterns of the files the build makes, relative to working_folder: non-empty list of relative POSIX patterns\n        publish: List[str] = []                    # the publish command, [] = not published; a list of non-empty strings, None -> []\n        publish_to: Optional[str] = None           # the index or registry URL, None or a non-empty stripped string\n        credential_key: Optional[str] = None       # names a secret of the host, None or a non-empty stripped string\n    Validators (mode=\"before\") and their exceptions, in release_artefact_exceptions.py, re-exported by hscaffold.model.extension.pack.release.artefact.exception in a sorted __all__, base first, built (message, action) like src/hscaffold/model/extension/pack/ci/step/exception/ci_step_exceptions.py:\n        SEInvalidReleaseArtefactException (base)\n        SEReleaseArtefactInvalidBuild (build), SEReleaseArtefactInvalidCredentialKey (credential_key), SEReleaseArtefactInvalidFiles (files), SEReleaseArtefactInvalidKind (kind not PACKAGE or not an ArtefactKind value), SEReleaseArtefactInvalidName (name), SEReleaseArtefactInvalidPublish (publish), SEReleaseArtefactInvalidPublishTo (publish_to), SEReleaseArtefactInvalidWorkingFolder (working_folder)\n\nModule hscaffold.model.module.board.release.artefact.file.file (src/hscaffold/model/module/board/release/artefact/file/file.py):\n    class ArtefactFile(BaseModel):\n        model_config = ConfigDict(extra=\"forbid\", frozen=True)\n        artefact: str   # the name of the artefact the file belongs to, non-empty, stripped\n        path: str       # the file's relative POSIX path: no backslash, no \"..\" part, no leading \"/\" or \"~\", no drive letter\n        sha256: str     # its SHA-256 digest: stripped and lower-cased, then exactly 64 characters of [0-9a-f]\n    Exceptions in artefact_file_exceptions.py, re-exported by hscaffold.model.module.board.release.artefact.file.exception in a sorted __all__, base first:\n        SEInvalidArtefactFileException (base), SEArtefactFileInvalidArtefact, SEArtefactFileInvalidPath, SEArtefactFileInvalidSha256",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "The ReleaseArtefact model of the pack interface",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K11"
    ],
    "files": [
      "src/hscaffold/model/extension/pack/release/__init__.py",
      "src/hscaffold/model/extension/pack/release/artefact/__init__.py",
      "src/hscaffold/model/extension/pack/release/artefact/artefact.py",
      "src/hscaffold/model/extension/pack/release/artefact/exception/__init__.py",
      "src/hscaffold/model/extension/pack/release/artefact/exception/release_artefact_exceptions.py"
    ],
    "brief": "Implement the `ReleaseArtefact` model and its exceptions, exactly as the interface pins them, so that `tests/model/extension/pack/release/artefact/test_artefact.py` (from K03) passes.\n\nSpecifications: I-T02-01, \"Data exchanged\" (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): a `ReleaseArtefact` holds a name, a kind (`package`), a build command, file patterns, a publish command, the index it publishes to and its `credential-key`. These are the engine's models, defined once and imported by the packs. REQ-T02-07 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md). E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md).\n\nHow:\n- Follow `src/hscaffold/model/extension/pack/ci/step/step.py` and its `exception/` folder as the pattern: a frozen `BaseModel` with `extra=\"forbid\"`, a validator per field that raises its own exception, and `RelativePath` for the working folder.\n- Import `ArtefactKind` from `hscaffold.model.core.config.release.enums` (written by K11).\n- AGENT.md \"Pydantic models\" and \"Exceptions\" apply. No `@classmethod`, no logging. Leave `ArtefactFile` alone: it belongs to K14.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.pack.release.artefact.artefact (src/hscaffold/model/extension/pack/release/artefact/artefact.py):\n    class ReleaseArtefact(BaseModel):\n        model_config = ConfigDict(extra=\"forbid\", frozen=True)\n        NAME_PATTERN: ClassVar[str] = r\"[A-Za-z0-9][A-Za-z0-9._-]*\"\n        name: str                                  # non-empty, stripped, re.fullmatch(NAME_PATTERN)\n        kind: ArtefactKind = ArtefactKind.PACKAGE  # hscaffold.model.core.config.release.enums.ArtefactKind; only PACKAGE accepted\n        build: List[str]                           # the program and its arguments: non-empty list of non-empty strings, stripped\n        working_folder: str = \".\"                  # relative POSIX folder (RelativePath().is_relative(value, allow_root=True) of hscaffold.model.extension.pack.relative.path.path), None -> \".\"\n        files: List[str]                           # patterns of the files the build makes, relative to working_folder: non-empty list of relative POSIX patterns\n        publish: List[str] = []                    # the publish command, [] = not published; a list of non-empty strings, None -> []\n        publish_to: Optional[str] = None           # the index or registry URL, None or a non-empty stripped string\n        credential_key: Optional[str] = None       # names a secret of the host, None or a non-empty stripped string\n    Validators (mode=\"before\") and their exceptions, in release_artefact_exceptions.py, re-exported by hscaffold.model.extension.pack.release.artefact.exception in a sorted __all__, base first, built (message, action) like src/hscaffold/model/extension/pack/ci/step/exception/ci_step_exceptions.py:\n        SEInvalidReleaseArtefactException (base)\n        SEReleaseArtefactInvalidBuild (build), SEReleaseArtefactInvalidCredentialKey (credential_key), SEReleaseArtefactInvalidFiles (files), SEReleaseArtefactInvalidKind (kind not PACKAGE or not an ArtefactKind value), SEReleaseArtefactInvalidName (name), SEReleaseArtefactInvalidPublish (publish), SEReleaseArtefactInvalidPublishTo (publish_to), SEReleaseArtefactInvalidWorkingFolder (working_folder)\n\nModule hscaffold.model.module.board.release.artefact.file.file (src/hscaffold/model/module/board/release/artefact/file/file.py):\n    class ArtefactFile(BaseModel):\n        model_config = ConfigDict(extra=\"forbid\", frozen=True)\n        artefact: str   # the name of the artefact the file belongs to, non-empty, stripped\n        path: str       # the file's relative POSIX path: no backslash, no \"..\" part, no leading \"/\" or \"~\", no drive letter\n        sha256: str     # its SHA-256 digest: stripped and lower-cased, then exactly 64 characters of [0-9a-f]\n    Exceptions in artefact_file_exceptions.py, re-exported by hscaffold.model.module.board.release.artefact.file.exception in a sorted __all__, base first:\n        SEInvalidArtefactFileException (base), SEArtefactFileInvalidArtefact, SEArtefactFileInvalidPath, SEArtefactFileInvalidSha256",
    "done_when": "`uv run pytest tests/model/extension/pack/release -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/extension/pack/release` and `uv run mypy src/hscaffold/model/extension/pack/release`.",
    "interface": "Module hscaffold.model.extension.pack.release.artefact.artefact (src/hscaffold/model/extension/pack/release/artefact/artefact.py):\n    class ReleaseArtefact(BaseModel):\n        model_config = ConfigDict(extra=\"forbid\", frozen=True)\n        NAME_PATTERN: ClassVar[str] = r\"[A-Za-z0-9][A-Za-z0-9._-]*\"\n        name: str                                  # non-empty, stripped, re.fullmatch(NAME_PATTERN)\n        kind: ArtefactKind = ArtefactKind.PACKAGE  # hscaffold.model.core.config.release.enums.ArtefactKind; only PACKAGE accepted\n        build: List[str]                           # the program and its arguments: non-empty list of non-empty strings, stripped\n        working_folder: str = \".\"                  # relative POSIX folder (RelativePath().is_relative(value, allow_root=True) of hscaffold.model.extension.pack.relative.path.path), None -> \".\"\n        files: List[str]                           # patterns of the files the build makes, relative to working_folder: non-empty list of relative POSIX patterns\n        publish: List[str] = []                    # the publish command, [] = not published; a list of non-empty strings, None -> []\n        publish_to: Optional[str] = None           # the index or registry URL, None or a non-empty stripped string\n        credential_key: Optional[str] = None       # names a secret of the host, None or a non-empty stripped string\n    Validators (mode=\"before\") and their exceptions, in release_artefact_exceptions.py, re-exported by hscaffold.model.extension.pack.release.artefact.exception in a sorted __all__, base first, built (message, action) like src/hscaffold/model/extension/pack/ci/step/exception/ci_step_exceptions.py:\n        SEInvalidReleaseArtefactException (base)\n        SEReleaseArtefactInvalidBuild (build), SEReleaseArtefactInvalidCredentialKey (credential_key), SEReleaseArtefactInvalidFiles (files), SEReleaseArtefactInvalidKind (kind not PACKAGE or not an ArtefactKind value), SEReleaseArtefactInvalidName (name), SEReleaseArtefactInvalidPublish (publish), SEReleaseArtefactInvalidPublishTo (publish_to), SEReleaseArtefactInvalidWorkingFolder (working_folder)\n\nModule hscaffold.model.module.board.release.artefact.file.file (src/hscaffold/model/module/board/release/artefact/file/file.py):\n    class ArtefactFile(BaseModel):\n        model_config = ConfigDict(extra=\"forbid\", frozen=True)\n        artefact: str   # the name of the artefact the file belongs to, non-empty, stripped\n        path: str       # the file's relative POSIX path: no backslash, no \"..\" part, no leading \"/\" or \"~\", no drive letter\n        sha256: str     # its SHA-256 digest: stripped and lower-cased, then exactly 64 characters of [0-9a-f]\n    Exceptions in artefact_file_exceptions.py, re-exported by hscaffold.model.module.board.release.artefact.file.exception in a sorted __all__, base first:\n        SEInvalidArtefactFileException (base), SEArtefactFileInvalidArtefact, SEArtefactFileInvalidPath, SEArtefactFileInvalidSha256",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "The two optional release operations of LanguagePack",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/extension/pack/pack.py"
    ],
    "brief": "Add the optional operations `release_version` and `release_artefacts` to `LanguagePack`, with empty defaults, and the `configured` refusal of a `release` key, exactly as the interface pins them, so that the tests K04 wrote pass.\n\nSpecifications: REQ-T02-07 criterion 1 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): two optional operations with empty defaults, so that the interface version and the packs already written do not change. I-T02-01, Operations and Versioning (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): a new optional operation with a default keeps the version. The technical page docs/technical/interfaces/language-pack.md (K22 updates it). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). D62 (docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md).\n\nHow:\n- Write the two methods like `mergeable_files` and `lacks`, with Google docstrings and a `Notes:` bullet saying they are optional operations of I-T02-01, neither abstract nor in `OPERATIONS`.\n- Put them right after `mergeable_files`, the order K22 copies into the page's Signatures block.\n- Extend `configured`: log at ERROR, then raise `SELanguagePackCommandsRefusedError` built as the `commands` refusal is, when the pack's entry sets `release` and the pack takes no commands. Messages follow AGENT.md \"Messages\".\n- Leave `INTERFACE_VERSION`, `OPERATIONS` and `CONTRACT` unchanged.\n- `tests/layout/documentation/technical/test_interface.py` will fail until K22 updates the page: that is expected, so do not edit the page.\n\nInterface (the tests and the code meet on it): src/hscaffold/extension/pack/pack.py, class LanguagePack(ABC). Two methods join the \"Publicly Exposed Methods\" banner, right after mergeable_files. They are not abstract and not in OPERATIONS. CONTRACT is unchanged and INTERFACE_VERSION stays \"1\":\n    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...\n        # The commands that write a release's version into the pack's manifests, one neutral step each. The base returns [].\n    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...\n        # The pack's package artefacts. The base returns [].\n    def configured(self, config: HarnessConfig) -> LanguagePack: ...\n        # Unchanged, but also raises SELanguagePackCommandsRefusedError (hscaffold.model.extension.pack.exception) when the pack's languages entry sets release (LanguageConfig.release is not None) and TAKES_COMMANDS is False. Its message names the pack id. Otherwise it returns self.\nUses:\n    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = \".\")\n    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name: str, kind: ArtefactKind = PACKAGE, build: List[str], working_folder: str = \".\", files: List[str], publish: List[str] = [], publish_to: Optional[str] = None, credential_key: Optional[str] = None)\n    HarnessConfig: hscaffold.model.core.config.harness.config.config.HarnessConfig, with release: Optional[ReleaseConfig]\n    LanguageConfig.release: Optional[LanguageReleaseConfig] (hscaffold.model.core.config.language.release.config.LanguageReleaseConfig: version, build, publish: Optional[LanguageCommandConfig], files: List[str])",
    "done_when": "`uv run pytest tests/extension/pack/test_release.py tests/extension/pack/test_optional_operation.py tests/extension/pack/test_pack.py tests/contract/language/pack -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/pack/pack.py` and `uv run mypy src/hscaffold/extension/pack/pack.py`.",
    "interface": "src/hscaffold/extension/pack/pack.py, class LanguagePack(ABC). Two methods join the \"Publicly Exposed Methods\" banner, right after mergeable_files. They are not abstract and not in OPERATIONS. CONTRACT is unchanged and INTERFACE_VERSION stays \"1\":\n    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...\n        # The commands that write a release's version into the pack's manifests, one neutral step each. The base returns [].\n    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...\n        # The pack's package artefacts. The base returns [].\n    def configured(self, config: HarnessConfig) -> LanguagePack: ...\n        # Unchanged, but also raises SELanguagePackCommandsRefusedError (hscaffold.model.extension.pack.exception) when the pack's languages entry sets release (LanguageConfig.release is not None) and TAKES_COMMANDS is False. Its message names the pack id. Otherwise it returns self.\nUses:\n    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = \".\")\n    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name: str, kind: ArtefactKind = PACKAGE, build: List[str], working_folder: str = \".\", files: List[str], publish: List[str] = [], publish_to: Optional[str] = None, credential_key: Optional[str] = None)\n    HarnessConfig: hscaffold.model.core.config.harness.config.config.HarnessConfig, with release: Optional[ReleaseConfig]\n    LanguageConfig.release: Optional[LanguageReleaseConfig] (hscaffold.model.core.config.language.release.config.LanguageReleaseConfig: version, build, publish: Optional[LanguageCommandConfig], files: List[str])",
    "wave": 4
  },
  {
    "id": "K16",
    "title": "The Python pack's release version and package",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K11",
      "K15"
    ],
    "files": [
      "src/hscaffold/extension/pack/python/python.py"
    ],
    "brief": "Implement `PythonPack.release_version` and `PythonPack.release_artefacts`, exactly as the interface pins them, so that `tests/extension/pack/python/release/test_release.py` (from K05) passes.\n\nSpecifications: REQ-T02-07 criterion 2 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the pack writes the version with `uv version 1.2.0`, builds the source and binary distributions with `uv build` into `dist/`, and publishes them with `uv publish` to the index the artefact names. I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): the pack holds no state, calls no network, and only says what to run. E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md).\n\nHow:\n- Keep the commands as `ClassVar` tuples beside `TOOLCHAINS`, and list each under `Attributes:`.\n- Use `match`/`case`, or a comparison with `ArtefactKind.PACKAGE`, to pick the entries.\n- Log at DEBUG how many steps and artefacts were listed, with lazy arguments.\n- Change nothing else of the pack: its other tests in `tests/extension/pack/python` must still pass.\n\nInterface (the tests and the code meet on it): src/hscaffold/extension/pack/python/python.py, class PythonPack(LanguagePack), overrides, under \"Publicly Exposed Methods\":\n    RELEASE_VERSION_COMMAND: ClassVar[Tuple[str, ...]] = (\"uv\", \"version\")\n    RELEASE_BUILD_COMMAND: ClassVar[Tuple[str, ...]] = (\"uv\", \"build\", \"--out-dir\", \"dist\")\n    RELEASE_FILES: ClassVar[Tuple[str, ...]] = (\"dist/*.tar.gz\", \"dist/*.whl\")\n    RELEASE_PUBLISH_COMMAND: ClassVar[Tuple[str, ...]] = (\"uv\", \"publish\", \"--publish-url\")\n    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...\n        # One CiStep per folder, in order: CiStep(name=\"release-version\", arguments=[\"uv\", \"version\", version], working_folder=folder). [] for no folder.\n    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...\n        # [] when config.release is None. Otherwise one ReleaseArtefact per entry of config.release.artefacts with kind ArtefactKind.PACKAGE and pack == \"python\", in order:\n        #   ReleaseArtefact(name=entry.name, kind=ArtefactKind.PACKAGE, build=[\"uv\", \"build\", \"--out-dir\", \"dist\"], working_folder=entry.folder,\n        #                   files=[\"dist/*.tar.gz\", \"dist/*.whl\"], publish=[\"uv\", \"publish\", \"--publish-url\", entry.publish_to] if entry.publish_to else [],\n        #                   publish_to=entry.publish_to, credential_key=entry.credential_key)\nUses:\n    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name, arguments, tool_versions={}, working_folder=\".\")\n    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name, kind, build, working_folder, files, publish, publish_to, credential_key)\n    ArtefactKind: hscaffold.model.core.config.release.enums.ArtefactKind (ARCHIVE, BINARY, IMAGE, PACKAGE)\n    ReleaseConfig.artefacts: List[ReleaseArtefactConfig] (hscaffold.model.core.config.release.artefact.config: name, kind, pack, folder, publish_to, credential_key, ...)\n    HarnessConfig.release: Optional[ReleaseConfig]",
    "done_when": "`uv run pytest tests/extension/pack/python -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/pack/python/python.py` and `uv run mypy src/hscaffold/extension/pack/python/python.py`.",
    "interface": "src/hscaffold/extension/pack/python/python.py, class PythonPack(LanguagePack), overrides, under \"Publicly Exposed Methods\":\n    RELEASE_VERSION_COMMAND: ClassVar[Tuple[str, ...]] = (\"uv\", \"version\")\n    RELEASE_BUILD_COMMAND: ClassVar[Tuple[str, ...]] = (\"uv\", \"build\", \"--out-dir\", \"dist\")\n    RELEASE_FILES: ClassVar[Tuple[str, ...]] = (\"dist/*.tar.gz\", \"dist/*.whl\")\n    RELEASE_PUBLISH_COMMAND: ClassVar[Tuple[str, ...]] = (\"uv\", \"publish\", \"--publish-url\")\n    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...\n        # One CiStep per folder, in order: CiStep(name=\"release-version\", arguments=[\"uv\", \"version\", version], working_folder=folder). [] for no folder.\n    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...\n        # [] when config.release is None. Otherwise one ReleaseArtefact per entry of config.release.artefacts with kind ArtefactKind.PACKAGE and pack == \"python\", in order:\n        #   ReleaseArtefact(name=entry.name, kind=ArtefactKind.PACKAGE, build=[\"uv\", \"build\", \"--out-dir\", \"dist\"], working_folder=entry.folder,\n        #                   files=[\"dist/*.tar.gz\", \"dist/*.whl\"], publish=[\"uv\", \"publish\", \"--publish-url\", entry.publish_to] if entry.publish_to else [],\n        #                   publish_to=entry.publish_to, credential_key=entry.credential_key)\nUses:\n    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name, arguments, tool_versions={}, working_folder=\".\")\n    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name, kind, build, working_folder, files, publish, publish_to, credential_key)\n    ArtefactKind: hscaffold.model.core.config.release.enums.ArtefactKind (ARCHIVE, BINARY, IMAGE, PACKAGE)\n    ReleaseConfig.artefacts: List[ReleaseArtefactConfig] (hscaffold.model.core.config.release.artefact.config: name, kind, pack, folder, publish_to, credential_key, ...)\n    HarnessConfig.release: Optional[ReleaseConfig]",
    "wave": 5
  },
  {
    "id": "K17",
    "title": "The TypeScript pack's release version and package",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K11",
      "K15"
    ],
    "files": [
      "src/hscaffold/extension/pack/typescript/typescript.py"
    ],
    "brief": "Implement `TypeScriptPack.release_version` and `TypeScriptPack.release_artefacts`, exactly as the interface pins them, so that `tests/extension/pack/typescript/release/test_release.py` (from K06) passes.\n\nSpecifications: REQ-T02-07 criterion 3 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the pack writes the version with `pnpm version 1.2.0 --no-git-tag-version` in each package of the artefact, packs it with `pnpm pack`, and publishes it with `pnpm publish` to the registry the artefact names. I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md).\n\nHow:\n- Keep the commands as `ClassVar` tuples, each under `Attributes:`.\n- Log at DEBUG what was listed, with lazy arguments.\n- Change nothing else of the pack: its other tests in `tests/extension/pack/typescript` must still pass.\n\nInterface (the tests and the code meet on it): src/hscaffold/extension/pack/typescript/typescript.py, class TypeScriptPack(LanguagePack), overrides, under \"Publicly Exposed Methods\":\n    RELEASE_VERSION_COMMAND: ClassVar[Tuple[str, ...]] = (\"pnpm\", \"version\")\n    RELEASE_VERSION_FLAGS: ClassVar[Tuple[str, ...]] = (\"--no-git-tag-version\",)\n    RELEASE_BUILD_COMMAND: ClassVar[Tuple[str, ...]] = (\"pnpm\", \"pack\")\n    RELEASE_FILES: ClassVar[Tuple[str, ...]] = (\"*.tgz\",)\n    RELEASE_PUBLISH_COMMAND: ClassVar[Tuple[str, ...]] = (\"pnpm\", \"publish\", \"--registry\")\n    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...\n        # One CiStep per folder, in order: CiStep(name=\"release-version\", arguments=[\"pnpm\", \"version\", version, \"--no-git-tag-version\"], working_folder=folder). [] for no folder.\n    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...\n        # [] when config.release is None. Otherwise one ReleaseArtefact per entry of config.release.artefacts with kind ArtefactKind.PACKAGE and pack == \"typescript\", in order:\n        #   ReleaseArtefact(name=entry.name, kind=ArtefactKind.PACKAGE, build=[\"pnpm\", \"pack\"], working_folder=entry.folder, files=[\"*.tgz\"],\n        #                   publish=[\"pnpm\", \"publish\", \"--registry\", entry.publish_to] if entry.publish_to else [],\n        #                   publish_to=entry.publish_to, credential_key=entry.credential_key)\nUses:\n    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name, arguments, tool_versions={}, working_folder=\".\")\n    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name, kind, build, working_folder, files, publish, publish_to, credential_key)\n    ArtefactKind: hscaffold.model.core.config.release.enums.ArtefactKind (ARCHIVE, BINARY, IMAGE, PACKAGE)\n    ReleaseConfig.artefacts: List[ReleaseArtefactConfig] (hscaffold.model.core.config.release.artefact.config: name, kind, pack, folder, publish_to, credential_key, ...)\n    HarnessConfig.release: Optional[ReleaseConfig]",
    "done_when": "`uv run pytest tests/extension/pack/typescript -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/pack/typescript/typescript.py` and `uv run mypy src/hscaffold/extension/pack/typescript/typescript.py`.",
    "interface": "src/hscaffold/extension/pack/typescript/typescript.py, class TypeScriptPack(LanguagePack), overrides, under \"Publicly Exposed Methods\":\n    RELEASE_VERSION_COMMAND: ClassVar[Tuple[str, ...]] = (\"pnpm\", \"version\")\n    RELEASE_VERSION_FLAGS: ClassVar[Tuple[str, ...]] = (\"--no-git-tag-version\",)\n    RELEASE_BUILD_COMMAND: ClassVar[Tuple[str, ...]] = (\"pnpm\", \"pack\")\n    RELEASE_FILES: ClassVar[Tuple[str, ...]] = (\"*.tgz\",)\n    RELEASE_PUBLISH_COMMAND: ClassVar[Tuple[str, ...]] = (\"pnpm\", \"publish\", \"--registry\")\n    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...\n        # One CiStep per folder, in order: CiStep(name=\"release-version\", arguments=[\"pnpm\", \"version\", version, \"--no-git-tag-version\"], working_folder=folder). [] for no folder.\n    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...\n        # [] when config.release is None. Otherwise one ReleaseArtefact per entry of config.release.artefacts with kind ArtefactKind.PACKAGE and pack == \"typescript\", in order:\n        #   ReleaseArtefact(name=entry.name, kind=ArtefactKind.PACKAGE, build=[\"pnpm\", \"pack\"], working_folder=entry.folder, files=[\"*.tgz\"],\n        #                   publish=[\"pnpm\", \"publish\", \"--registry\", entry.publish_to] if entry.publish_to else [],\n        #                   publish_to=entry.publish_to, credential_key=entry.credential_key)\nUses:\n    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name, arguments, tool_versions={}, working_folder=\".\")\n    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name, kind, build, working_folder, files, publish, publish_to, credential_key)\n    ArtefactKind: hscaffold.model.core.config.release.enums.ArtefactKind (ARCHIVE, BINARY, IMAGE, PACKAGE)\n    ReleaseConfig.artefacts: List[ReleaseArtefactConfig] (hscaffold.model.core.config.release.artefact.config: name, kind, pack, folder, publish_to, credential_key, ...)\n    HarnessConfig.release: Optional[ReleaseConfig]",
    "wave": 5
  },
  {
    "id": "K18",
    "title": "The generic pack's release commands from its harness.yaml entry",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K11",
      "K12",
      "K15"
    ],
    "files": [
      "src/hscaffold/extension/pack/generic/generic.py"
    ],
    "brief": "Implement `GenericPack.release_version` and `GenericPack.release_artefacts`, exactly as the interface pins them, so that `tests/extension/pack/generic/release/test_release.py` (from K07) passes. They take the version, build and publish commands from the `release` key of the pack's `languages` entry, and give nothing when the entry declares none.\n\nSpecifications: REQ-T02-07 criterion 4 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the generic pack's version, build and publish commands are those its `harness.yaml` entry gives, and with none it builds no package. REQ-T02-06 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md). I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md).\n\nHow:\n- Write them beside the other operations, logging at DEBUG when the entry declares nothing.\n- Leave `configured`, the five commands, `lacks` and the proposals unchanged: the other tests of `tests/extension/pack/generic` must still pass.\n\nInterface (the tests and the code meet on it): src/hscaffold/extension/pack/generic/generic.py, class GenericPack(LanguagePack), overrides, under \"Publicly Exposed Methods\":\n    RELEASE_VERSION_STEP: ClassVar[str] = \"release-version\"\n    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...\n        # [] when self.declared is None, self.declared.release is None or its version is None. Otherwise one step:\n        #   CiStep(name=\"release-version\", arguments=self.declared.release.version_arguments(version), working_folder=self.declared.release.version.working_folder)\n        # The folders are not used: the entry's working-folder says where the command runs.\n    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...\n        # entry = the languages entry of config with id \"generic\". [] when there is none, when entry.release is None or entry.release.build is None, or when config.release is None.\n        # Otherwise one ReleaseArtefact per entry of config.release.artefacts with kind ArtefactKind.PACKAGE and pack == \"generic\", in order:\n        #   ReleaseArtefact(name=artefact.name, kind=ArtefactKind.PACKAGE, build=entry.release.build.arguments, working_folder=entry.release.build.working_folder,\n        #                   files=list(entry.release.files), publish=entry.release.publish.arguments if entry.release.publish else [],\n        #                   publish_to=artefact.publish_to, credential_key=artefact.credential_key)\n    configured(config) is unchanged: it returns GenericPack(entry) and accepts an entry with release.\nUses:\n    LanguageConfig.release: Optional[LanguageReleaseConfig] (hscaffold.model.core.config.language.release.config.LanguageReleaseConfig: version, build, publish: Optional[LanguageCommandConfig]; files: List[str]; VERSION_PLACEHOLDER = \"{version}\"; def version_arguments(self, version: str) -> List[str])\n    LanguageCommandConfig: command, working_folder, property arguments -> List[str]\n    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name, arguments, tool_versions={}, working_folder=\".\")\n    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name, kind, build, working_folder, files, publish, publish_to, credential_key)\n    ArtefactKind: hscaffold.model.core.config.release.enums.ArtefactKind\n    HarnessConfig.release: Optional[ReleaseConfig], ReleaseConfig.artefacts: List[ReleaseArtefactConfig]",
    "done_when": "`uv run pytest tests/extension/pack/generic -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/pack/generic/generic.py` and `uv run mypy src/hscaffold/extension/pack/generic/generic.py`.",
    "interface": "src/hscaffold/extension/pack/generic/generic.py, class GenericPack(LanguagePack), overrides, under \"Publicly Exposed Methods\":\n    RELEASE_VERSION_STEP: ClassVar[str] = \"release-version\"\n    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...\n        # [] when self.declared is None, self.declared.release is None or its version is None. Otherwise one step:\n        #   CiStep(name=\"release-version\", arguments=self.declared.release.version_arguments(version), working_folder=self.declared.release.version.working_folder)\n        # The folders are not used: the entry's working-folder says where the command runs.\n    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...\n        # entry = the languages entry of config with id \"generic\". [] when there is none, when entry.release is None or entry.release.build is None, or when config.release is None.\n        # Otherwise one ReleaseArtefact per entry of config.release.artefacts with kind ArtefactKind.PACKAGE and pack == \"generic\", in order:\n        #   ReleaseArtefact(name=artefact.name, kind=ArtefactKind.PACKAGE, build=entry.release.build.arguments, working_folder=entry.release.build.working_folder,\n        #                   files=list(entry.release.files), publish=entry.release.publish.arguments if entry.release.publish else [],\n        #                   publish_to=artefact.publish_to, credential_key=artefact.credential_key)\n    configured(config) is unchanged: it returns GenericPack(entry) and accepts an entry with release.\nUses:\n    LanguageConfig.release: Optional[LanguageReleaseConfig] (hscaffold.model.core.config.language.release.config.LanguageReleaseConfig: version, build, publish: Optional[LanguageCommandConfig]; files: List[str]; VERSION_PLACEHOLDER = \"{version}\"; def version_arguments(self, version: str) -> List[str])\n    LanguageCommandConfig: command, working_folder, property arguments -> List[str]\n    CiStep: hscaffold.model.extension.pack.ci.step.step.CiStep(name, arguments, tool_versions={}, working_folder=\".\")\n    ReleaseArtefact: hscaffold.model.extension.pack.release.artefact.artefact.ReleaseArtefact(name, kind, build, working_folder, files, publish, publish_to, credential_key)\n    ArtefactKind: hscaffold.model.core.config.release.enums.ArtefactKind\n    HarnessConfig.release: Optional[ReleaseConfig], ReleaseConfig.artefacts: List[ReleaseArtefactConfig]",
    "wave": 5
  },
  {
    "id": "K19",
    "title": "The artefact errors and the neutral version and build steps",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K11",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/board/release/artefact/__init__.py",
      "src/hscaffold/module/board/release/artefact/exception/__init__.py",
      "src/hscaffold/module/board/release/artefact/exception/artefact_errors.py",
      "src/hscaffold/module/board/release/artefact/step/__init__.py",
      "src/hscaffold/module/board/release/artefact/step/step.py"
    ],
    "brief": "Create the package `src/hscaffold/module/board/release/artefact/` with its error family and `ArtefactSteps`, exactly as the interface pins them, so that the tests K08 wrote pass. `ArtefactSteps` renders a release's neutral steps: the version written by each pack, then the build of every artefact (a package through its pack, an image with `docker buildx build`, a binary with the project's command).\n\nSpecifications: REQ-T02-07 criteria 5 and 6 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the engine builds the other kinds of artefact from the project's settings, all as neutral steps. FL-F6-03 step 6 (docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md). UC-F6-11 steps 7 and 8 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). D62 (docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md).\n\nHow:\n- Errors: follow `src/hscaffold/module/board/release/exception/release_errors.py`: one family in `artefact_errors.py`, base first, then the others sorted, each with its `EXIT_CODE` under `Attributes:`. `exception/__init__.py` re-exports them in a sorted `__all__`.\n- `ArtefactSteps` keeps no state but its logger and runs no command: it only returns `CiStep`s, which the release flow and the Git host adapters render (T9.66).\n- Branch on `ArtefactKind` with `match`/`case`. Check the version with `ReleaseVersions().parse` of `hscaffold.module.board.release.version.version`.\n- Log at ERROR before each raise, at INFO the number of steps rendered, and at DEBUG the decisions, all with lazy arguments.\n- AGENT.md layers: `module` may import `extension`, `core` and `model`.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.artefact.exception (src/hscaffold/module/board/release/artefact/exception/__init__.py re-exports artefact_errors.py in a sorted __all__):\n    class SEArtefactError(SEError)                       # hscaffold.core.exception.SEError; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE; \"Base class for every error raised while building a release's artefacts.\"\n    class SEArtefactFileMissingError(SEArtefactError)        # EXIT_CODE = ExitCode.FAILURE: a path, output or pattern gives no file, or a file is outside its root\n    class SEArtefactMetadataUnreadableError(SEArtefactError) # EXIT_CODE = ExitCode.FAILURE: a package file whose metadata cannot be read\n    class SEArtefactPackMissingError(SEArtefactError)        # EXIT_CODE = ExitCode.USAGE: a package artefact whose pack is not given, or whose pack returns no artefact of its name\n    class SEArtefactVersionMismatchError(SEArtefactError)    # EXIT_CODE = ExitCode.FAILURE: a file whose name or metadata gives another version than the release's\n    Each is built (message, action), like SEReleaseError of src/hscaffold/module/board/release/exception/release_errors.py.\n\nModule hscaffold.module.board.release.artefact.step.step (src/hscaffold/module/board/release/artefact/step/step.py):\n    class ArtefactSteps:\n        DOCKER_BUILD: ClassVar[Tuple[str, ...]] = (\"docker\", \"buildx\", \"build\")\n        DEFAULT_DOCKERFILE: ClassVar[str] = \"Dockerfile\"\n        DEFAULT_CONTEXT: ClassVar[str] = \".\"\n        BUILD_PREFIX: ClassVar[str] = \"build-\"\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def version_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]\n            # Checks version with ReleaseVersions().parse (hscaffold.module.board.release.version.version), raising SEReleaseVersionRefused. [] when config.release is None.\n            # For each pack, in the order given: folders = the folder of every config.release.artefacts entry with kind PACKAGE and pack == pack.describe().id, de-duplicated in order.\n            # When there are folders, extends with pack.release_version(version, folders).\n        def build_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]\n            # Checks version the same way. [] when config.release is None. One step per config.release.artefacts entry, in its order, chosen with match/case on entry.kind:\n            #   PACKAGE: the pack of packs with describe().id == entry.pack, and the ReleaseArtefact of pack.release_artefacts(config) named entry.name; either missing raises SEArtefactPackMissingError.\n            #            CiStep(name=\"build-\" + entry.name, arguments=artefact.build, working_folder=artefact.working_folder)\n            #   IMAGE:   CiStep(name=\"build-\" + entry.name, arguments=[\"docker\", \"buildx\", \"build\", \"--file\", entry.dockerfile or \"Dockerfile\", \"--tag\", f\"{entry.image}:{version}\", entry.context or \".\"], working_folder=entry.folder)\n            #   BINARY:  CiStep(name=\"build-\" + entry.name, arguments=entry.command_arguments, working_folder=entry.folder)\n            #   ARCHIVE: no step, since ArtefactArchive makes it\n        def steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]   # version_steps + build_steps\nUses:\n    LanguagePack (hscaffold.extension.pack.pack): describe().id, release_version(version: str, folders: Sequence[str]) -> List[CiStep], release_artefacts(config: HarnessConfig) -> List[ReleaseArtefact]\n    CiStep (hscaffold.model.extension.pack.ci.step.step): name, arguments, tool_versions, working_folder\n    ReleaseArtefact (hscaffold.model.extension.pack.release.artefact.artefact): name, kind, build, working_folder, files, publish, publish_to, credential_key\n    ReleaseArtefactConfig (hscaffold.model.core.config.release.artefact.config): name, kind, pack, folder, publish_to, credential_key, dockerfile, context, image, registry, command, outputs, paths, property command_arguments\n    ArtefactKind (hscaffold.model.core.config.release.enums): ARCHIVE, BINARY, IMAGE, PACKAGE\n    HarnessConfig.release: Optional[ReleaseConfig] (artefacts, artefacts_dir)",
    "done_when": "`uv run pytest tests/module/board/release/artefact/exception tests/module/board/release/artefact/step -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/board/release/artefact` and `uv run mypy src/hscaffold/module/board/release/artefact`.",
    "interface": "Module hscaffold.module.board.release.artefact.exception (src/hscaffold/module/board/release/artefact/exception/__init__.py re-exports artefact_errors.py in a sorted __all__):\n    class SEArtefactError(SEError)                       # hscaffold.core.exception.SEError; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE; \"Base class for every error raised while building a release's artefacts.\"\n    class SEArtefactFileMissingError(SEArtefactError)        # EXIT_CODE = ExitCode.FAILURE: a path, output or pattern gives no file, or a file is outside its root\n    class SEArtefactMetadataUnreadableError(SEArtefactError) # EXIT_CODE = ExitCode.FAILURE: a package file whose metadata cannot be read\n    class SEArtefactPackMissingError(SEArtefactError)        # EXIT_CODE = ExitCode.USAGE: a package artefact whose pack is not given, or whose pack returns no artefact of its name\n    class SEArtefactVersionMismatchError(SEArtefactError)    # EXIT_CODE = ExitCode.FAILURE: a file whose name or metadata gives another version than the release's\n    Each is built (message, action), like SEReleaseError of src/hscaffold/module/board/release/exception/release_errors.py.\n\nModule hscaffold.module.board.release.artefact.step.step (src/hscaffold/module/board/release/artefact/step/step.py):\n    class ArtefactSteps:\n        DOCKER_BUILD: ClassVar[Tuple[str, ...]] = (\"docker\", \"buildx\", \"build\")\n        DEFAULT_DOCKERFILE: ClassVar[str] = \"Dockerfile\"\n        DEFAULT_CONTEXT: ClassVar[str] = \".\"\n        BUILD_PREFIX: ClassVar[str] = \"build-\"\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def version_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]\n            # Checks version with ReleaseVersions().parse (hscaffold.module.board.release.version.version), raising SEReleaseVersionRefused. [] when config.release is None.\n            # For each pack, in the order given: folders = the folder of every config.release.artefacts entry with kind PACKAGE and pack == pack.describe().id, de-duplicated in order.\n            # When there are folders, extends with pack.release_version(version, folders).\n        def build_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]\n            # Checks version the same way. [] when config.release is None. One step per config.release.artefacts entry, in its order, chosen with match/case on entry.kind:\n            #   PACKAGE: the pack of packs with describe().id == entry.pack, and the ReleaseArtefact of pack.release_artefacts(config) named entry.name; either missing raises SEArtefactPackMissingError.\n            #            CiStep(name=\"build-\" + entry.name, arguments=artefact.build, working_folder=artefact.working_folder)\n            #   IMAGE:   CiStep(name=\"build-\" + entry.name, arguments=[\"docker\", \"buildx\", \"build\", \"--file\", entry.dockerfile or \"Dockerfile\", \"--tag\", f\"{entry.image}:{version}\", entry.context or \".\"], working_folder=entry.folder)\n            #   BINARY:  CiStep(name=\"build-\" + entry.name, arguments=entry.command_arguments, working_folder=entry.folder)\n            #   ARCHIVE: no step, since ArtefactArchive makes it\n        def steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]   # version_steps + build_steps\nUses:\n    LanguagePack (hscaffold.extension.pack.pack): describe().id, release_version(version: str, folders: Sequence[str]) -> List[CiStep], release_artefacts(config: HarnessConfig) -> List[ReleaseArtefact]\n    CiStep (hscaffold.model.extension.pack.ci.step.step): name, arguments, tool_versions, working_folder\n    ReleaseArtefact (hscaffold.model.extension.pack.release.artefact.artefact): name, kind, build, working_folder, files, publish, publish_to, credential_key\n    ReleaseArtefactConfig (hscaffold.model.core.config.release.artefact.config): name, kind, pack, folder, publish_to, credential_key, dockerfile, context, image, registry, command, outputs, paths, property command_arguments\n    ArtefactKind (hscaffold.model.core.config.release.enums): ARCHIVE, BINARY, IMAGE, PACKAGE\n    HarnessConfig.release: Optional[ReleaseConfig] (artefacts, artefacts_dir)",
    "wave": 5
  },
  {
    "id": "K20",
    "title": "The archives and the binary outputs named with the version",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K11",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/board/release/artefact/archive/__init__.py",
      "src/hscaffold/module/board/release/artefact/archive/archive.py",
      "src/hscaffold/module/board/release/artefact/output/__init__.py",
      "src/hscaffold/module/board/release/artefact/output/output.py"
    ],
    "brief": "Implement `ArtefactArchive` and `ArtefactOutputs`, exactly as the interface pins them, so that the tests K09 wrote pass. `ArtefactArchive` makes an archive artefact as a `.tar.gz` and a `.zip` of its paths, with the same bytes on every system. `ArtefactOutputs` takes a binary artefact's outputs and names each with the version.\n\nSpecifications: REQ-T02-07 criterion 6 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the engine makes a `.tar.gz` and a `.zip` of the paths, or runs the project's command and takes its outputs, each named with the version. BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). Platforms budget (docs/specs/05-non-functional/platforms.md): the bytes of the same generated files never differ between two systems.\n\nHow:\n- Standard library only: `tarfile`, `gzip`, `zipfile`, `shutil.copyfile`, `pathlib`.\n- Build the tar inside a `gzip.GzipFile(filename=\"\", mtime=0)` so that no time or name reaches the header. Fix every `TarInfo` and `ZipInfo` field the interface lists. Read every file as bytes and sort the members, so that nothing depends on the system, the file times or the order of a listing.\n- Neither class starts a process: the binary's command is a step of `ArtefactSteps`, run by the release flow.\n- Log at ERROR before each raise, at INFO each file written, at DEBUG the rest, all with lazy arguments.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.artefact.archive.archive (src/hscaffold/module/board/release/artefact/archive/archive.py):\n    class ArtefactArchive:\n        TIMESTAMP_S: ClassVar[int] = 315532800          # 1980-01-01T00:00:00Z, the mtime of every member\n        ZIP_DATE: ClassVar[Tuple[int, int, int, int, int, int]] = (1980, 1, 1, 0, 0, 0)\n        FILE_MODE: ClassVar[int] = 0o644\n        ZIP_SYSTEM: ClassVar[int] = 3\n        SUFFIXES: ClassVar[Tuple[str, ...]] = (\".tar.gz\", \".zip\")\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def members(self, root: Path, artefact: ReleaseArtefactConfig) -> List[str]\n            # The POSIX paths, relative to root / artefact.folder, of every file artefact.paths give: a file, every file below a folder, or every file a glob pattern matches. Sorted, de-duplicated.\n            # Raises SEArtefactFileMissingError when a path gives no file.\n        def make(self, root: Path, artefact: ReleaseArtefactConfig, version: str, out_dir: Path) -> List[Path]\n            # Creates out_dir and writes out_dir / f\"{artefact.name}-{version}.tar.gz\" and out_dir / f\"{artefact.name}-{version}.zip\". Returns [tar_gz, zip].\n            # Every member is named f\"{artefact.name}-{version}/{member}\", in the order of members(), with its bytes read unchanged.\n            # Same bytes on every system and every run: tar members with mtime TIMESTAMP_S, uid 0, gid 0, uname \"\", gname \"\", mode FILE_MODE; gzip header mtime 0 and no file name;\n            # zip entries with date_time ZIP_DATE, create_system ZIP_SYSTEM, external_attr FILE_MODE << 16, ZIP_DEFLATED.\n            # Raises SEArtefactFileMissingError (from members).\n\nModule hscaffold.module.board.release.artefact.output.output (src/hscaffold/module/board/release/artefact/output/output.py):\n    class ArtefactOutputs:\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def versioned_name(self, name: str, version: str) -> str\n            # name unchanged when it already holds version. Otherwise f\"-{version}\" goes before the first suffix of a name whose dot is not its first character (\"app.exe\" -> \"app-1.2.0.exe\", \"tool.tar.gz\" -> \"tool-1.2.0.tar.gz\"), or at its end (\"app\" -> \"app-1.2.0\").\n        def collect(self, root: Path, artefact: ReleaseArtefactConfig, version: str, out_dir: Path) -> List[Path]\n            # Creates out_dir. Copies each of artefact.outputs (relative to root / artefact.folder), in order and byte for byte, to out_dir / versioned_name(Path(output).name, version). Returns the copies in order.\n            # Raises SEArtefactFileMissingError for an output that is not a file.\nUses:\n    ReleaseArtefactConfig (hscaffold.model.core.config.release.artefact.config): name, kind, folder, outputs, paths, ...\n    SEArtefactFileMissingError (hscaffold.module.board.release.artefact.exception), a subclass of SEArtefactError(SEError), built (message, action)",
    "done_when": "`uv run pytest tests/module/board/release/artefact/archive tests/module/board/release/artefact/output -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/board/release/artefact` and `uv run mypy src/hscaffold/module/board/release/artefact`.",
    "interface": "Module hscaffold.module.board.release.artefact.archive.archive (src/hscaffold/module/board/release/artefact/archive/archive.py):\n    class ArtefactArchive:\n        TIMESTAMP_S: ClassVar[int] = 315532800          # 1980-01-01T00:00:00Z, the mtime of every member\n        ZIP_DATE: ClassVar[Tuple[int, int, int, int, int, int]] = (1980, 1, 1, 0, 0, 0)\n        FILE_MODE: ClassVar[int] = 0o644\n        ZIP_SYSTEM: ClassVar[int] = 3\n        SUFFIXES: ClassVar[Tuple[str, ...]] = (\".tar.gz\", \".zip\")\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def members(self, root: Path, artefact: ReleaseArtefactConfig) -> List[str]\n            # The POSIX paths, relative to root / artefact.folder, of every file artefact.paths give: a file, every file below a folder, or every file a glob pattern matches. Sorted, de-duplicated.\n            # Raises SEArtefactFileMissingError when a path gives no file.\n        def make(self, root: Path, artefact: ReleaseArtefactConfig, version: str, out_dir: Path) -> List[Path]\n            # Creates out_dir and writes out_dir / f\"{artefact.name}-{version}.tar.gz\" and out_dir / f\"{artefact.name}-{version}.zip\". Returns [tar_gz, zip].\n            # Every member is named f\"{artefact.name}-{version}/{member}\", in the order of members(), with its bytes read unchanged.\n            # Same bytes on every system and every run: tar members with mtime TIMESTAMP_S, uid 0, gid 0, uname \"\", gname \"\", mode FILE_MODE; gzip header mtime 0 and no file name;\n            # zip entries with date_time ZIP_DATE, create_system ZIP_SYSTEM, external_attr FILE_MODE << 16, ZIP_DEFLATED.\n            # Raises SEArtefactFileMissingError (from members).\n\nModule hscaffold.module.board.release.artefact.output.output (src/hscaffold/module/board/release/artefact/output/output.py):\n    class ArtefactOutputs:\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def versioned_name(self, name: str, version: str) -> str\n            # name unchanged when it already holds version. Otherwise f\"-{version}\" goes before the first suffix of a name whose dot is not its first character (\"app.exe\" -> \"app-1.2.0.exe\", \"tool.tar.gz\" -> \"tool-1.2.0.tar.gz\"), or at its end (\"app\" -> \"app-1.2.0\").\n        def collect(self, root: Path, artefact: ReleaseArtefactConfig, version: str, out_dir: Path) -> List[Path]\n            # Creates out_dir. Copies each of artefact.outputs (relative to root / artefact.folder), in order and byte for byte, to out_dir / versioned_name(Path(output).name, version). Returns the copies in order.\n            # Raises SEArtefactFileMissingError for an output that is not a file.\nUses:\n    ReleaseArtefactConfig (hscaffold.model.core.config.release.artefact.config): name, kind, folder, outputs, paths, ...\n    SEArtefactFileMissingError (hscaffold.module.board.release.artefact.exception), a subclass of SEArtefactError(SEError), built (message, action)",
    "wave": 6
  },
  {
    "id": "K21",
    "title": "The checksums and the version check of built files",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K14",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/board/release/artefact/checksum/__init__.py",
      "src/hscaffold/module/board/release/artefact/checksum/checksum.py",
      "src/hscaffold/module/board/release/artefact/version/__init__.py",
      "src/hscaffold/module/board/release/artefact/version/version.py"
    ],
    "brief": "Implement `ArtefactChecksums` and `ArtefactVersionCheck`, exactly as the interface pins them, so that the tests K10 wrote pass. `ArtefactChecksums` finds an artefact's built files, records the SHA-256 checksum of each and writes `sha256sums.txt`. `ArtefactVersionCheck` refuses a built file whose name or metadata gives another version than the release's.\n\nSpecifications: REQ-T02-07 criterion 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): every built file has its SHA-256 checksum recorded, and a file whose name or metadata gives another version than the release's is refused. BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 step 8 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). Security budget (docs/specs/05-non-functional/security.md): artefacts of a release without a checksum, 0. Platforms budget (docs/specs/05-non-functional/platforms.md).\n\nHow:\n- Standard library only: `hashlib`, `zipfile`, `tarfile`, `json`, `re`, `pathlib`.\n- Write `sha256sums.txt` with `open(..., \"w\", encoding=\"utf-8\", newline=\"\\n\")`, so that it has the same bytes on Windows.\n- Read metadata without extracting anything to disk. Catch the specific archive errors (`zipfile.BadZipFile`, `tarfile.TarError`, `KeyError`, `json.JSONDecodeError`, `OSError`) as `error`, log at ERROR, then raise `SEArtefactMetadataUnreadableError` from the error.\n- Log at ERROR before each raise, at INFO what was recorded and written, at DEBUG the rest, with lazy arguments.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.artefact.checksum.checksum (src/hscaffold/module/board/release/artefact/checksum/checksum.py):\n    class ArtefactChecksums:\n        FILE_NAME: ClassVar[str] = \"sha256sums.txt\"\n        CHUNK_SIZE_BYTES: ClassVar[int] = 1048576\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def find(self, folder: Path, patterns: Sequence[str]) -> List[Path]\n            # Every file below folder that a pattern matches (Path.glob), sorted by POSIX path, de-duplicated. Raises SEArtefactFileMissingError when a pattern matches no file.\n        def record(self, artefact: str, files: Sequence[Path], root: Path) -> List[ArtefactFile]\n            # One ArtefactFile(artefact=artefact, path=<POSIX path relative to root>, sha256=<lower-case hex SHA-256 of its bytes, read in CHUNK_SIZE_BYTES chunks>) per file, in the order given.\n            # Raises SEArtefactFileMissingError for a file that does not exist or is outside root.\n        def write(self, files: Sequence[ArtefactFile], out_dir: Path) -> Path\n            # Creates out_dir and writes out_dir / FILE_NAME: one line f\"{file.sha256}  {file.path}\\n\" per file, sorted by path, in UTF-8 with \"\\n\" line endings on every system. Returns its path.\n\nModule hscaffold.module.board.release.artefact.version.version (src/hscaffold/module/board/release/artefact/version/version.py):\n    class ArtefactVersionCheck:\n        VERSION_PATTERN: ClassVar[str] = r\"(?<![0-9.])[0-9]+\\.[0-9]+\\.[0-9]+(?![0-9]|\\.[0-9])\"\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def name_versions(self, name: str) -> List[str]\n            # Every match of VERSION_PATTERN in a file name, in order.\n        def metadata_version(self, file: Path) -> Optional[str]\n            # \".whl\": the \"Version:\" line of its \"*.dist-info/METADATA\". \".tar.gz\": the \"Version:\" line of a \"PKG-INFO\" one folder deep, or None when there is none.\n            # \".tgz\": the \"version\" of \"package/package.json\". Any other file: None.\n            # Raises SEArtefactMetadataUnreadableError for a .whl, .tar.gz or .tgz that is no readable archive, or whose metadata file holds no version.\n        def check(self, files: Sequence[Path], version: str) -> None\n            # Raises SEArtefactVersionMismatchError, naming the file, for the first file whose name holds a version other than version, or whose metadata_version is not None and differs from version.\nUses:\n    ArtefactFile (hscaffold.model.module.board.release.artefact.file.file): artefact: str, path: str, sha256: str (64 lower-case hex)\n    SEArtefactFileMissingError, SEArtefactMetadataUnreadableError, SEArtefactVersionMismatchError (hscaffold.module.board.release.artefact.exception), subclasses of SEArtefactError(SEError), built (message, action)",
    "done_when": "`uv run pytest tests/module/board/release/artefact/checksum tests/module/board/release/artefact/version -n 2` passes, as do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/board/release/artefact` and `uv run mypy src/hscaffold/module/board/release/artefact`.",
    "interface": "Module hscaffold.module.board.release.artefact.checksum.checksum (src/hscaffold/module/board/release/artefact/checksum/checksum.py):\n    class ArtefactChecksums:\n        FILE_NAME: ClassVar[str] = \"sha256sums.txt\"\n        CHUNK_SIZE_BYTES: ClassVar[int] = 1048576\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def find(self, folder: Path, patterns: Sequence[str]) -> List[Path]\n            # Every file below folder that a pattern matches (Path.glob), sorted by POSIX path, de-duplicated. Raises SEArtefactFileMissingError when a pattern matches no file.\n        def record(self, artefact: str, files: Sequence[Path], root: Path) -> List[ArtefactFile]\n            # One ArtefactFile(artefact=artefact, path=<POSIX path relative to root>, sha256=<lower-case hex SHA-256 of its bytes, read in CHUNK_SIZE_BYTES chunks>) per file, in the order given.\n            # Raises SEArtefactFileMissingError for a file that does not exist or is outside root.\n        def write(self, files: Sequence[ArtefactFile], out_dir: Path) -> Path\n            # Creates out_dir and writes out_dir / FILE_NAME: one line f\"{file.sha256}  {file.path}\\n\" per file, sorted by path, in UTF-8 with \"\\n\" line endings on every system. Returns its path.\n\nModule hscaffold.module.board.release.artefact.version.version (src/hscaffold/module/board/release/artefact/version/version.py):\n    class ArtefactVersionCheck:\n        VERSION_PATTERN: ClassVar[str] = r\"(?<![0-9.])[0-9]+\\.[0-9]+\\.[0-9]+(?![0-9]|\\.[0-9])\"\n        def __init__(self, logger: Optional[Logger] = None) -> None\n        def name_versions(self, name: str) -> List[str]\n            # Every match of VERSION_PATTERN in a file name, in order.\n        def metadata_version(self, file: Path) -> Optional[str]\n            # \".whl\": the \"Version:\" line of its \"*.dist-info/METADATA\". \".tar.gz\": the \"Version:\" line of a \"PKG-INFO\" one folder deep, or None when there is none.\n            # \".tgz\": the \"version\" of \"package/package.json\". Any other file: None.\n            # Raises SEArtefactMetadataUnreadableError for a .whl, .tar.gz or .tgz that is no readable archive, or whose metadata file holds no version.\n        def check(self, files: Sequence[Path], version: str) -> None\n            # Raises SEArtefactVersionMismatchError, naming the file, for the first file whose name holds a version other than version, or whose metadata_version is not None and differs from version.\nUses:\n    ArtefactFile (hscaffold.model.module.board.release.artefact.file.file): artefact: str, path: str, sha256: str (64 lower-case hex)\n    SEArtefactFileMissingError, SEArtefactMetadataUnreadableError, SEArtefactVersionMismatchError (hscaffold.module.board.release.artefact.exception), subclasses of SEArtefactError(SEError), built (message, action)",
    "wave": 6
  },
  {
    "id": "K22",
    "title": "The language pack interface page and the three pack READMEs",
    "agent": "doc-writer",
    "depends_on": [
      "K15",
      "K16",
      "K17",
      "K18"
    ],
    "files": [
      "docs/technical/interfaces/language-pack.md",
      "src/hscaffold/extension/pack/python/README.md",
      "src/hscaffold/extension/pack/typescript/README.md",
      "src/hscaffold/extension/pack/generic/README.md"
    ],
    "brief": "Document the two new optional operations of the language pack interface and what each shipped pack does for a release (TKT-29).\n\nSpecifications: I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): `release_version(version, folders)` and `release_artefacts(config)`, and the `ReleaseArtefact` model. REQ-T02-07 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md). REQ-T02-06 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). D62 (docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md).\n\nWhat to write:\n- `docs/technical/interfaces/language-pack.md`:\n  - Add `release_version` and `release_artefacts` to the optional operations named under Operations. Do not add them to the Operations table, which lists exactly `OPERATIONS`.\n  - Copy both signatures into the Signatures block, right after `mergeable_files`, exactly as `src/hscaffold/extension/pack/pack.py` writes them: `def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...` and `def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...`.\n  - Add the row `ReleaseArtefact` | `hscaffold.model.extension.pack.release.artefact.artefact` to the Models table.\n  - Say that `configured` also refuses a `release` key for a pack that takes no commands.\n- `src/hscaffold/extension/pack/python/README.md`: the release operations, `uv version <version>`, `uv build --out-dir dist` (files `dist/*.tar.gz` and `dist/*.whl`) and `uv publish --publish-url <publish-to>`.\n- `src/hscaffold/extension/pack/typescript/README.md`: `pnpm version <version> --no-git-tag-version` per package folder, `pnpm pack` (`*.tgz`) and `pnpm publish --registry <publish-to>`.\n- `src/hscaffold/extension/pack/generic/README.md`: the new `release` key of its `languages` entry (`version` with its `{version}` placeholder, `build`, `files`, `publish`), with a short harness.yaml example, and the fact that without it no package is built.\n\nFollow the `readme` skill (.claude/skills/readme/) for the README shape. Update the prose and the Mermaid diagram where the release adds a flow. Do not draw or touch any `.graphify/` folder, and do not change `src/hscaffold/extension/pack/README.md`, a container folder's README. Write in plain British English, with no em dash.",
    "done_when": "`uv run pytest tests/layout/documentation/technical/test_interface.py tests/layout/documentation/test_site.py -n 2` passes. `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/python`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/typescript` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/generic` each print nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K23",
    "title": "The READMEs of the release artefacts module and of the models it adds",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K12",
      "K13",
      "K14",
      "K19",
      "K20",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/board/README.md",
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/model/module/board/README.md"
    ],
    "brief": "Update the READMEs of the folders whose code this ticket changes (TKT-29): the new package `module/board/release/artefact/`, the new `release` section and the `languages[].release` key of `model/core/config/`, and the `ArtefactFile` model of `model/module/board/`.\n\nSpecifications: REQ-T02-07 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md). BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). FL-F6-03 (docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md). E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md). I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md). Security and Platforms budgets (docs/specs/05-non-functional/security.md, docs/specs/05-non-functional/platforms.md).\n\nWhat to write:\n- `src/hscaffold/module/board/README.md`: how a release's artefacts are built. `ArtefactSteps` renders the version steps of the packs, then one build step per artefact (a package through its pack, an image with `docker buildx build ... --tag <image>:<version>`, a binary with its command). `ArtefactArchive` makes the `.tar.gz` and `.zip`, with the same bytes on every system. `ArtefactOutputs` names a binary's outputs with the version. `ArtefactChecksums` records each SHA-256 in `sha256sums.txt`. `ArtefactVersionCheck` refuses a file of another version. Name the errors of `SEArtefactError`. Say that the publication and the rendered release workflow are T9.66's. Add a Mermaid flowchart of the order: version, builds, checks, checksums.\n- `src/hscaffold/model/core/config/README.md`: the `release` section (`artefacts`, `artefacts-dir`), the keys of each kind of artefact, and the `release` key of a `languages` entry, with a short harness.yaml example.\n- `src/hscaffold/model/module/board/README.md`: the `ArtefactFile` model.\n\nFollow the `readme` skill (.claude/skills/readme/) for the shape. Do not draw or touch any `.graphify/` folder, and leave the container folders' READMEs (`src/hscaffold/README.md`, `src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`) alone. Write in plain British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` each print nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
