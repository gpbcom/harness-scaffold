# 🎫 T9.65: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The two new pack operations are optional, with empty defaults, and do not change the interface version ([TICKET.md](TICKET.md), [I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations)).
- Artefacts of a release without a checksum: 0 ([security](../../specs/05-non-functional/security.md#measure)).
- Bytes that differ between two systems for the same generated files: 0 ([platforms](../../specs/05-non-functional/platforms.md#measure)).
- T9.65 publishes nothing, the rendered release workflow and the publication are T9.66's ([TICKET.md](TICKET.md)).
- The rules of [`AGENT.md`](../../../AGENT.md): layers, one class per file, at most five files per folder, Pydantic models with a validator per field, no raw dictionary returned, logging before each raise.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Who runs the builds | Neutral steps only | A new runnable that starts processes | Nothing runs until T9.66 |
| [📜 D2](#d2) | What the operations return | Engine models `CiStep` and `ReleaseArtefact` | None named | Packs share the adapters' step model |
| [📜 D3](#d3) | Keys of the generic pack's commands | A `release` key of its `languages` entry | None named | New keys the specifications do not name |
| [📜 D4](#d4) | `release` on a pack without commands | Refused | Ignored silently | One more way a file is rejected |
| [📜 D5](#d5) | Are the operations required | Optional, outside `OPERATIONS` | Abstract operations | A pack can forget them unnoticed |
| [📜 D6](#d6) | Shape of the artefact model | One flat model with an owner table | A subclass per kind | A new field is added by hand to the table |
| [📜 D7](#d7) | Keys of the `release` section | Only `artefacts` and `artefacts-dir` | All keys of the schema page | Other keys wait for their tickets |
| [📜 D8](#d8) | Publishing address | `publish-to` is a URL, no command without it | A default index | A package without it is never published |
| [📜 D9](#d9) | The Python commands | `uv` whatever the toolchain | The toolchain's own tool | Poetry projects are versioned by `uv` |
| [📜 D10](#d10) | A package that cannot be built | Raise an error | Skip it | The whole release is refused |
| [📜 D11](#d11) | Same archive bytes everywhere | Fix all metadata | Library defaults | Executable bits are lost |
| [📜 D12](#d12) | Tar format and compression | PAX, UTF-8, level 9 | Library defaults | Slowest compression |
| [📜 D13](#d13) | Reading archive members | All in memory | Streaming from disk | Memory grows with the archive |
| [📜 D14](#d14) | Writing the `.tar.gz` | `BytesIO` then one write | Stream gzip into the file | Holds the compressed archive in memory |
| [📜 D15](#d15) | Members outside the project | Refused | Follow every link | Shared outside files cannot be archived |
| [📜 D16](#d16) | Matching the paths | Literal first, then `Path.glob` | `glob.glob` | `**` depends on the Python version |
| [📜 D17](#d17) | Checksum file format | `sha256sum` format beside the artefacts | None named | A format the specifications do not fix |
| [📜 D18](#d18) | Naming a recorded file | Resolved folders, own name | Resolve the whole path | Two resolutions per file |
| [📜 D19](#d19) | Which files are refused for their version | Name and package metadata | None named | A name without version passes this check |
| [📜 D20](#d20) | Reading metadata | In memory, one catch | Extract to a temporary folder | A whole member is held in memory |
| [📜 D21](#d21) | Parsing the `Version:` header | Line by line | `email.parser` | No folded headers |
| [📜 D22](#d22) | Private validators of nested models | Pass-through validators | No validator | Methods that do nothing |
| [📜 D23](#d23) | Keys that need one another | One model validator | Two validators | Check order picks the exception |
| [📜 D24](#d24) | Relative-path rule of the configuration | One pattern on the artefact model | A shared helper class | Dense expression, shared constant |
| [📜 D25](#d25) | Finding shell operators | Two `shlex` splits | One POSIX split | Splits twice |
| [📜 D26](#d26) | Validators shared by fields | One per rule | One per field | Names are not all `validate_<field>` |
| [📜 D27](#d27) | Errors that may hold a secret | Report the type only | Quote the value | Less precise message |
| [📜 D28](#d28) | Checking file patterns of `ReleaseArtefact` | Reuse `RelativePath` | A pattern checker | Glob syntax is not checked |
| [📜 D29](#d29) | Path check of `ArtefactFile` | Reuse `RelativePath` | Inline check | A board model imports a pack model helper |
| [📜 D30](#d30) | Refusing `release` in `configured` | A second condition | One combined condition | A few repeated lines |
| [📜 D31](#d31) | Logging the base defaults | No log call | Log at `DEBUG` | An unused default leaves no trace |
| [📜 D32](#d32) | Python filter of entries | Comprehension with a comparison | `match`/`case` or loop | None of note |
| [📜 D33](#d33) | Python command lines | `ClassVar` tuples | Literals or `TOOLCHAINS` | Do not follow the toolchain |
| [📜 D34](#d34) | Generic artefacts' source | The `config` argument | `self.declared` | A second entry lookup |
| [📜 D35](#d35) | Narrowing for mypy | A local for the build command | A loop or `assert` | One extra name |
| [📜 D36](#d36) | Empty `__init__.py` | Empty | Docstring and future import | No package description |
| [📜 D37](#d37) | Rendering one entry | Helper returning `None` for an archive | Loop or pre-filter | An `Optional` return |
| [📜 D38](#d38) | Asking packs for artefacts | Once per entry | Cache | Repeated calls |
| [📜 D39](#d39) | Operations in the interface page | Prose, signatures and a model row | A new section or the table | Operations are not in the table |
| [📜 D40](#d40) | Form of the README sections | Table, flowchart, list | Prose only or sequence diagram | None recorded |
| [📜 D41](#d41) | Placement in the pack READMEs | Before Code graph | After Structure or Usage | None recorded |
| [📜 D42](#d42) | `configured` in the docs | Mention `release` too | Commands only | A longer sentence |
| [📜 D43](#d43) | Generic README example | `dist/*.zip` under a working folder | `packaging/dist/*.zip` | One mental step for the reader |
| [📜 D44](#d44) | Configuration README example | Under a `generic` entry | Python id, or no example | Python-like commands under a generic id |
| [📜 D45](#d45) | What the README says reads `release` | Name T9.66 as not yet built | Keep the claim | Text to update in T9.66 |
| [📜 D46](#d46) | How packs are tested | Commands as data | Run `uv`, `pnpm` and Docker | Tools are never run |
| [📜 D47](#d47) | Contract suite | Unchanged | Add the check | Requirement's contract check is missing |
| [📜 D48](#d48) | Container READMEs | Left to the run | Change them | A pack README is out of date |
| [📜 D49](#d49) | Test of fields of another kind | Table and loop | One case per pair | Failure does not name the kind |
| [📜 D50](#d50) | Test that commands are not quoted | Marker word | Exact strings | Message text not checked |
| [📜 D51](#d51) | Bad-value cases for `files` | Include a build | Files alone | More setup |
| [📜 D52](#d52) | Two rules broken at once | Not tested | Pin the winner | Behaviour untested |
| [📜 D53](#d53) | Six-test rule without defaults | Assert required and `None` refused | Drop the tests | A loose test name |
| [📜 D54](#d54) | Testing base defaults | On `FakeLanguagePack` | A second stand-in | Fake must never override them |
| [📜 D55](#d55) | Making the optional test fail first | Assert the method exists | Absence checks only | Extra assertion |
| [📜 D56](#d56) | Comparing built models | Whole models | Field by field | New non-default fields break tests |
| [📜 D57](#d57) | Tests beyond the brief | Added | Brief only | More tests |
| [📜 D58](#d58) | Comparing with and without `release` | Pack against pack | Literal lists | One literal assertion still needed |
| [📜 D59](#d59) | Pack without an artefact of the name | Use the fake pack | A second stand-in | Depends on the base default |
| [📜 D60](#d60) | Order between packs | Not tested | A second stand-in | Left to review |
| [📜 D61](#d61) | Proving stable bytes | Two copies and header checks | Golden digest | Drift between machines not caught |
| [📜 D62](#d62) | `encoding` on `tarfile.open` | Pass `utf-8` | Another call | Argument only decodes names |
| [📜 D63](#d63) | Sample packages in tests | Built in `tmp_path` | Committed binaries | Metadata members only |
| [📜 D64](#d64) | Testing `sha256sums.txt` | Literal lines from records | Record real files first | `record` and `write` not chained |
| [📜 D65](#d65) | Test dictionary types for mypy | `Dict[str, JsonValue]` annotations | `cast` or ignore | Wider types than the data |
| [📜 D66](#d66) | `data` in the TypeScript test | No annotation | Annotate | None |
| [📜 D67](#d67) | `extractfile` result in tests | `assert` not `None` | `type: ignore` or `cast` | Two more lines |

## <a id="d1"></a>📜 D1: Who runs the builds

**Chosen:** neutral steps only · **Where:** [`src/hscaffold/module/board/release/artefact/step/step.py:18`](../../../src/hscaffold/module/board/release/artefact/step/step.py#L18) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The engine returns steps and does the file work itself | The Git host adapters already render `CiStep`; running belongs to T9.66 | A release cannot be built end to end yet |
| A new `AsyncRunnable` that starts the builds | Would build here | Duplicates work of T9.66 and adds a runnable |

**Trade-off:** no process is started in this ticket. **Revisit when:** T9.66 decides how the steps run.

## <a id="d2"></a>📜 D2: What the operations return

**Chosen:** `release_version` returns `CiStep`, `release_artefacts` returns `ReleaseArtefact` · **Where:** [`src/hscaffold/extension/pack/pack.py:145`](../../../src/hscaffold/extension/pack/pack.py#L145) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Engine models | No raw dictionary returned; adapters render `CiStep` | Version writing is bound to the CI step shape |
| A new step model for releases | Could carry release-only data | No specification asks for it |

**Trade-off:** one shared step model. **Revisit when:** a release step needs data `CiStep` cannot hold.

## <a id="d3"></a>📜 D3: Keys of the generic pack's commands

**Chosen:** a `release` key of the `languages` entry with `version`, `build`, `files`, `publish` · **Where:** [`src/hscaffold/model/core/config/language/release/config.py:18`](../../../src/hscaffold/model/core/config/language/release/config.py#L18) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A new optional key, each command shaped like the five existing ones | Reuses `LanguageCommandConfig`; `{version}` is replaced in the version arguments | The specifications name no keys |
| Keys under the `release` section | Keeps release settings together | The generic pack takes its commands from its `languages` entry (REQ-T02-06) |

**Trade-off:** an unconfirmed schema. **Revisit when:** the owner names the keys.

## <a id="d4"></a>📜 D4: `release` on a pack that takes no commands

**Chosen:** refused with `SELanguagePackCommandsRefusedError` · **Where:** [`src/hscaffold/extension/pack/pack.py:199`](../../../src/hscaffold/extension/pack/pack.py#L199) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse, as `commands` is refused | A setting is never silently ignored | A file that was tolerated elsewhere now fails |
| Ignore it | No new refusal | The person would think it takes effect |

**Trade-off:** stricter files. **Revisit when:** the Python or TypeScript pack takes release settings.

## <a id="d5"></a>📜 D5: Optional operations

**Chosen:** outside `OPERATIONS`, `INTERFACE_VERSION` stays "1" · **Where:** [`src/hscaffold/extension/pack/pack.py:145-172`](../../../src/hscaffold/extension/pack/pack.py#L145-L172) · **Source:** plan, I-T02-01

| Option | For | Against |
| --- | --- | --- |
| ✅ Concrete methods returning `[]` | Existing packs do not change | Nothing forces a pack to implement them |
| Abstract operations | Every pack would implement them | Breaks existing packs and the interface version |

**Trade-off:** silence from a pack means it builds no package. **Revisit when:** the interface version changes.

## <a id="d6"></a>📜 D6: Shape of the artefact model

**Chosen:** one flat model, a table of the owning kind per field and a `match` for needed fields · **Where:** [`src/hscaffold/model/core/config/release/artefact/config.py:232`](../../../src/hscaffold/model/core/config/release/artefact/config.py#L232) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Flat model | As the plan's interface pins it | A new field must be added to the table by hand |
| A subclass per kind in a discriminated union | Each kind holds only its fields | More classes and files; not the pinned interface |

**Trade-off:** the table is kept by hand. **Revisit when:** kinds gain many fields.

## <a id="d7"></a>📜 D7: Keys of the `release` section

**Chosen:** `artefacts` and `artefacts-dir` (default `artefacts`) · **Where:** [`src/hscaffold/model/core/config/release/config.py:19`](../../../src/hscaffold/model/core/config/release/config.py#L19) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Only what this ticket needs | No key without behaviour | `notes-dir`, `groups` and others are refused until T9.64 and T9.66 |
| All keys of the [`harness.yaml` schema page](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md) | Complete at once | Settings nothing reads |

**Trade-off:** the section grows later; the default folder is a choice the specifications do not give. **Revisit when:** T9.64 or T9.66 add their keys.

## <a id="d8"></a>📜 D8: Publication target

**Chosen:** `publish-to` is the index or registry URL, with no publish command without it · **Where:** [`src/hscaffold/extension/pack/python/python.py:378`](../../../src/hscaffold/extension/pack/python/python.py#L378) · **Source:** plan, E-F6-05

| Option | For | Against |
| --- | --- | --- |
| ✅ None by default | E-F6-05 says none by default | A package without it is not published |
| The tool's default index | Less configuration | Could publish somewhere the person did not name |

**Trade-off:** publication must be declared. **Revisit when:** E-F6-05 gives a default.

## <a id="d9"></a>📜 D9: The Python commands

**Chosen:** `uv version`, `uv build --out-dir dist`, `uv publish` · **Where:** [`src/hscaffold/extension/pack/python/python.py:100-103`](../../../src/hscaffold/extension/pack/python/python.py#L100-L103) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `uv` for every toolchain | REQ-T02-07 names only `uv`; `release_version` gets no configuration; `--out-dir dist` keeps files in the folder inside a workspace | A poetry project is versioned by `uv` |
| The toolchain's own tool | Follows the project | `release_version` cannot know the toolchain |

**Trade-off:** poetry projects need `uv` at release. **Revisit when:** a poetry release is requested.

## <a id="d10"></a>📜 D10: A declared package that cannot be built

**Chosen:** raise `SEArtefactPackMissingError` · **Where:** [`src/hscaffold/module/board/release/artefact/step/step.py:50`](../../../src/hscaffold/module/board/release/artefact/step/step.py#L50) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Raise | The person declared the artefact | One bad entry refuses the release |
| Skip it | The other artefacts build | A release could miss a package unnoticed |

**Trade-off:** strictness over partial output. **Revisit when:** partial releases are wanted.

## <a id="d11"></a>📜 D11: The same archive bytes on every system

**Chosen:** mode `0o644`, time 1980-01-01, uid and gid 0, no owner names, zip system 3, gzip header with no time or name, a top folder `<name>-<version>/` · **Where:** [`src/hscaffold/module/board/release/artefact/archive/archive.py:35-40`](../../../src/hscaffold/module/board/release/artefact/archive/archive.py#L35-L40) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Fix every field | Meets the platforms measure | An executable bit is not kept |
| Keep the files' metadata | Modes survive | Bytes differ between systems and checkouts |

**Trade-off:** scripts in an archive are not executable after extraction. **Revisit when:** archives must ship executables.

## <a id="d12"></a>📜 D12: Tar format and compression level

**Chosen:** PAX with UTF-8 names, deflate level 9 · **Where:** [`src/hscaffold/module/board/release/artefact/archive/archive.py:89`](../../../src/hscaffold/module/board/release/artefact/archive/archive.py#L89) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Set both | Output does not follow a Python version's defaults; long and non-ASCII names work | Level 9 is the slowest |
| Library defaults, or GNU or USTAR | Less code | Defaults can change; USTAR limits names |

**Trade-off:** time for determinism. **Revisit when:** archive time matters.

## <a id="d13"></a>📜 D13: Reading members

**Chosen:** read each member once into memory and write both archives from that list · **Where:** [`src/hscaffold/module/board/release/artefact/archive/archive.py:182`](../../../src/hscaffold/module/board/release/artefact/archive/archive.py#L182) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ In memory | Both archives surely hold the same bytes; simple | Memory grows with the files |
| Stream from disk into each archive | Low memory | A file could change between the two reads |

**Trade-off:** memory, listed as a follow-up. **Revisit when:** large archives appear.

## <a id="d14"></a>📜 D14: Writing the `.tar.gz`

**Chosen:** build in a `BytesIO`, then `write_bytes` · **Where:** [`src/hscaffold/module/board/release/artefact/archive/archive.py:96-113`](../../../src/hscaffold/module/board/release/artefact/archive/archive.py#L96-L113) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ `BytesIO` | No file handle; no encoding scanner hit on a binary open | Compressed archive held in memory |
| Stream gzip into the file | Low memory | More handling |

**Trade-off:** memory for simplicity. **Revisit when:** large archives appear.

## <a id="d15"></a>📜 D15: Members outside the project

**Chosen:** refuse a file that resolves outside the project root · **Where:** [`src/hscaffold/module/board/release/artefact/archive/archive.py:155`](../../../src/hscaffold/module/board/release/artefact/archive/archive.py#L155) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse outside targets | No file of the machine can be published | Shared files linked from outside cannot be archived |
| Follow every link | Nothing refused | Can publish secrets |
| Refuse every link | Simplest | Blocks harmless links inside the project |

**Trade-off:** safety over convenience. **Revisit when:** a project needs outside shared files.

## <a id="d16"></a>📜 D16: Matching paths

**Chosen:** a literal file or folder first, then `Path.glob` · **Where:** [`src/hscaffold/module/board/release/artefact/archive/archive.py:54`](../../../src/hscaffold/module/board/release/artefact/archive/archive.py#L54) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ `Path.glob` | Hidden files match; names with brackets work literally | `**` and case sensitivity follow Python and the system |
| `glob.glob` with `root_dir` and `recursive=True` | Familiar semantics | Not chosen by the worker; no further reason recorded |

**Trade-off:** pattern meaning may differ between systems. **Revisit when:** a system matches differently.

## <a id="d17"></a>📜 D17: Checksum file

**Chosen:** `sha256sums.txt`, `<hex>  <path>` lines sorted by path with LF endings · **Where:** [`src/hscaffold/module/board/release/artefact/checksum/checksum.py:140`](../../../src/hscaffold/module/board/release/artefact/checksum/checksum.py#L140) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The `sha256sum` format | Stable bytes; the common tool reads it | Specifications only say the checksum is recorded |
| Another format | None named | None named |

**Trade-off:** a chosen format. **Revisit when:** T9.66 or the owner fixes one.

## <a id="d18"></a>📜 D18: Naming a recorded file

**Chosen:** resolved parent folders plus the file's own name, with both that and the fully resolved file inside the root · **Where:** [`src/hscaffold/module/board/release/artefact/checksum/checksum.py:38`](../../../src/hscaffold/module/board/release/artefact/checksum/checksum.py#L38) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep the link's name | The published name is in the file; no escape | Two resolutions per file |
| Record the target's name | One resolution | Wrong name in the checksum file |
| Compare paths as text | Cheap | `..` or a link could escape |

**Trade-off:** a little more I/O. **Revisit when:** never expected.

## <a id="d19"></a>📜 D19: Files refused for their version

**Chosen:** an `x.y.z` in the name, or the wheel, sdist or npm metadata version, that differs · **Where:** [`src/hscaffold/module/board/release/artefact/version/version.py:221`](../../../src/hscaffold/module/board/release/artefact/version/version.py#L221) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Name and metadata | Covers what REQ-T02-07 names | A name with no version passes the name check |
| Require a version in every name | Stricter | Would refuse files that carry it in metadata only |

**Trade-off:** versionless names pass. **Revisit when:** a package format gains no readable metadata.

## <a id="d20"></a>📜 D20: Reading package metadata

**Chosen:** read the member in memory and catch archive errors once in `metadata_version` · **Where:** [`src/hscaffold/module/board/release/artefact/version/version.py:176`](../../../src/hscaffold/module/board/release/artefact/version/version.py#L176) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ In memory, one catch | Nothing written to disk; one log and raise site | A whole member is in memory |
| Extract to a temporary folder | Usable with file tools | Writes and cleanup |
| Catch in each reader | Local handling | Three copies |

**Trade-off:** memory of one small member. **Revisit when:** metadata grows large.

## <a id="d21"></a>📜 D21: Parsing `Version:`

**Chosen:** line by line, stopping at the first empty line · **Where:** [`src/hscaffold/module/board/release/artefact/version/version.py:57`](../../../src/hscaffold/module/board/release/artefact/version/version.py#L57) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Line by line | Never reads a `Version:` line of the description; keeps to the brief's module list | No folded headers, which a version does not use |
| `email.parser.HeaderParser` | Full header parsing | Outside the brief's list |
| A multiline regular expression | Short | Could match the description |

**Trade-off:** minimal parsing. **Revisit when:** metadata uses folded headers.

## <a id="d22"></a>📜 D22: Validators of nested-model fields

**Chosen:** `validate_version`, `validate_build`, `validate_publish` and `validate_release` return the raw value · **Where:** [`src/hscaffold/model/core/config/language/release/config.py:43`](../../../src/hscaffold/model/core/config/language/release/config.py#L43), [`src/hscaffold/model/core/config/language/config.py:119`](../../../src/hscaffold/model/core/config/language/config.py#L119) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Pass-through validators | Keeps one `validate_<field>` per field; nested exceptions reach the caller | Methods that do nothing |
| No validator | Less code | Breaks the [`AGENT.md`](../../../AGENT.md) validator rule |
| Build and wrap inside the validator | One exception type | Hides the nested errors |

**Trade-off:** boilerplate for consistency. **Revisit when:** the rule exempts nested models.

## <a id="d23"></a>📜 D23: Keys that need one another

**Chosen:** one after-mode model validator · **Where:** [`src/hscaffold/model/core/config/language/release/config.py:113`](../../../src/hscaffold/model/core/config/language/release/config.py#L113) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ One validator | One place to read the dependencies | The check order decides which exception is raised |
| Two validators | One per exception | Dependencies split |

**Trade-off:** order-dependent error. **Revisit when:** a caller relies on a given exception.

## <a id="d24"></a>📜 D24: Relative-path rule of the configuration

**Chosen:** a `PATH_PATTERN` class constant, reused by `ReleaseConfig` · **Where:** [`src/hscaffold/model/core/config/release/artefact/config.py:55`](../../../src/hscaffold/model/core/config/release/artefact/config.py#L55), [`src/hscaffold/model/core/config/release/config.py:72`](../../../src/hscaffold/model/core/config/release/config.py#L72) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ One expression | One definition, no new file | Dense; `ReleaseConfig` depends on the artefact model |
| A shared helper class | Explicit | New file |
| `PurePosixPath` checks in each validator | Readable | Repeated |

**Trade-off:** coupling between two models. Elsewhere in this ticket `RelativePath` is used ([D28](#d28)), so two path checks now exist. **Revisit when:** the two rules drift.

## <a id="d25"></a>📜 D25: Finding shell operators

**Chosen:** `shlex` non-POSIX split for operators, POSIX split for quoting and escapes · **Where:** [`src/hscaffold/model/core/config/release/artefact/config.py:188-194`](../../../src/hscaffold/model/core/config/release/artefact/config.py#L188-L194) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Two splits | A quoted `"\|"` stays a valid argument | Splits twice |
| POSIX split only | One split | Cannot tell a quoted operator from a bare one |
| A regular expression | No tokenising | Harder to get quoting right |

**Trade-off:** a second split. **Revisit when:** commands need another parser.

## <a id="d26"></a>📜 D26: Validators shared by fields

**Chosen:** `validate_text` and `validate_path` shared, naming the field through `ValidationInfo` · **Where:** [`src/hscaffold/model/core/config/release/artefact/config.py:114`](../../../src/hscaffold/model/core/config/release/artefact/config.py#L114) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Shared | Less duplication, allowed by [`AGENT.md`](../../../AGENT.md) | Not all named `validate_<field>` |
| One per field | Uniform names | Repeated code |

**Trade-off:** naming uniformity. **Revisit when:** fields need different messages.

## <a id="d27"></a>📜 D27: Errors on values that may be secrets

**Chosen:** `publish_to` and `credential_key` errors report the type only · **Where:** [`src/hscaffold/model/extension/pack/release/artefact/artefact.py:186`](../../../src/hscaffold/model/extension/pack/release/artefact/artefact.py#L186) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Type only | Never prints a URL with credentials or a mistyped secret | Less precise |
| `{value!r}` as usual | Matches the field message form | Could leak a secret |

**Trade-off:** precision for safety. **Revisit when:** never expected.

## <a id="d28"></a>📜 D28: File patterns of `ReleaseArtefact`

**Chosen:** the existing `RelativePath` checker, root refused · **Where:** [`src/hscaffold/model/extension/pack/release/artefact/artefact.py:155`](../../../src/hscaffold/model/extension/pack/release/artefact/artefact.py#L155) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse `RelativePath` | One definition of a relative path | Glob syntax is not validated |
| A pattern checker | Could check globs | New code |
| `allow_root=True` | Looser | The root is no file pattern |

**Trade-off:** bad globs surface when matching. **Revisit when:** bad patterns are reported.

## <a id="d29"></a>📜 D29: Path of `ArtefactFile`

**Chosen:** `RelativePath().is_relative(value, allow_root=False)` · **Where:** [`src/hscaffold/model/module/board/release/artefact/file/file.py:72`](../../../src/hscaffold/model/module/board/release/artefact/file/file.py#L72) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse the pack helper | Written once; covers `..`, `~`, backslash and drive letter | A board model imports a helper under `model/extension/pack` |
| Inline check as `ReleaseRecord.validate_path` does | No cross-folder import | A second copy of the rule |

**Trade-off:** an import across model folders, inside the same layer. **Revisit when:** the helper moves to a common place.

## <a id="d30"></a>📜 D30: Refusal conditions in `configured`

**Chosen:** a second condition with its own log line and message · **Where:** [`src/hscaffold/extension/pack/pack.py:199-205`](../../../src/hscaffold/extension/pack/pack.py#L199-L205) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Second condition | The `commands` refusal is unchanged; explicit messages | A few repeated lines |
| One combined condition | Shorter | Message built from whichever key is set |

**Trade-off:** duplication. **Revisit when:** a third refused key appears.

## <a id="d31"></a>📜 D31: Logging the base defaults

**Chosen:** single-statement `return []`, no log, like `lacks` · **Where:** [`src/hscaffold/extension/pack/pack.py:145`](../../../src/hscaffold/extension/pack/pack.py#L145) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ No log | A one-statement body is exempt from the logging rule | An unused default leaves no trace |
| Log at `DEBUG` like `code_models` | Traceable | More lines |

**Trade-off:** less tracing. **Revisit when:** the default does work.

## <a id="d32"></a>📜 D32: Python filter of the entries

**Chosen:** comprehension comparing `kind` and `pack` · **Where:** [`src/hscaffold/extension/pack/python/python.py:401`](../../../src/hscaffold/extension/pack/python/python.py#L401) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Comparison | Only one kind matters | [`AGENT.md`](../../../AGENT.md) prefers `match`/`case` on enums |
| `match`/`case` | Follows that preference | One useful branch only |
| Explicit loop | Readable | Longer |

**Trade-off:** a comparison on an enum. **Revisit when:** another kind is handled.

## <a id="d33"></a>📜 D33: Holding the Python command lines

**Chosen:** four `ClassVar` tuples copied into new lists on each call · **Where:** [`src/hscaffold/extension/pack/python/python.py:100-103`](../../../src/hscaffold/extension/pack/python/python.py#L100-L103) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ `ClassVar` tuples | Kept beside `TOOLCHAINS`; no shared mutable list | Do not follow the selected toolchain (REQ-T02-07 names `uv`) |
| Literal lists in the methods | Local | Scattered |
| Entries in `TOOLCHAINS` | Per toolchain | Specification names one tool |

**Trade-off:** see [D9](#d9). **Revisit when:** toolchains differ at release.

## <a id="d34"></a>📜 D34: Source of the generic artefacts

**Chosen:** `release_artefacts` reads the entry from its `config`, `release_version` reads `self.declared` · **Where:** [`src/hscaffold/extension/pack/generic/generic.py:334`](../../../src/hscaffold/extension/pack/generic/generic.py#L334) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Follow the pinned interface | Matches the signatures | Two sources; a second lookup, even for an unconfigured pack |
| `self.declared` in both | One source | Ignores the argument |

**Trade-off:** the two methods could disagree for an unconfigured pack. **Revisit when:** `release_version` receives the configuration.

## <a id="d35"></a>📜 D35: Narrowing for mypy

**Chosen:** bind the build command to a local before the comprehension · **Where:** [`src/hscaffold/extension/pack/generic/generic.py:334`](../../../src/hscaffold/extension/pack/generic/generic.py#L334) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ A local | mypy keeps the narrowing | One extra name |
| `assert` or a loop | Also narrows | More code |

**Trade-off:** none of note. **Revisit when:** never expected.

## <a id="d36"></a>📜 D36: Package `__init__.py` files

**Chosen:** empty, like the sibling `release/` packages · **Where:** [`src/hscaffold/module/board/release/artefact/__init__.py`](../../../src/hscaffold/module/board/release/artefact/__init__.py) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Empty | Consistent with neighbours | No package description |
| Docstring and future import | Self-describing | Differs from neighbours |

**Trade-off:** consistency. **Revisit when:** the siblings change.

## <a id="d37"></a>📜 D37: Rendering one entry

**Chosen:** a private helper that returns `None` for an archive, dropped by `build_steps` · **Where:** [`src/hscaffold/module/board/release/artefact/step/step.py:82`](../../../src/hscaffold/module/board/release/artefact/step/step.py#L82) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Exhaustive `match` in a helper | mypy catches a new kind | `Optional` return |
| `match` appending inside the loop | No `None` | Longer method |
| Filter archives out first | No `None` | Splits the kind logic |

**Trade-off:** an `Optional`. **Revisit when:** kinds give several steps.

## <a id="d38"></a>📜 D38: Asking a pack for its artefacts

**Chosen:** once per package entry, no cache · **Where:** [`src/hscaffold/module/board/release/artefact/step/step.py:73`](../../../src/hscaffold/module/board/release/artefact/step/step.py#L73) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ No cache | Stateless; packs are pure | Repeated calls |
| Cache per `build_steps` | Fewer calls | State for little gain |

**Trade-off:** a little time with many packages. **Revisit when:** a pack call becomes costly.

## <a id="d39"></a>📜 D39: Operations in the interface page

**Chosen:** prose under Operations, signatures after `mergeable_files`, a Models row · **Where:** [`docs/technical/interfaces/language-pack.md:37-43`](../../../docs/technical/interfaces/language-pack.md#L37-L43) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ Prose and signatures | The test fixes the table to `OPERATIONS` and the heading order | Operations are not in a table |
| A new section | Separate | Upsets the heading order |
| Rows in the Operations table | Visible | The table lists exactly `OPERATIONS` |

**Trade-off:** less visible. **Revisit when:** more optional operations need their own section.

## <a id="d40"></a>📜 D40: Form of the pack README sections

**Chosen:** a table of operation to steps, a Mermaid flowchart and a numbered list · **Where:** [`src/hscaffold/extension/pack/python/README.md:550`](../../../src/hscaffold/extension/pack/python/README.md#L550), [`src/hscaffold/extension/pack/typescript/README.md:442`](../../../src/hscaffold/extension/pack/typescript/README.md#L442), [`src/hscaffold/extension/pack/generic/README.md:151`](../../../src/hscaffold/extension/pack/generic/README.md#L151) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ Flowchart and list | Shows the branch on `publish-to`; order is readable | Said twice |
| Prose only | Short | No picture |
| A sequence diagram | Shows calls | Hides the branch |

**Trade-off:** some repetition. **Revisit when:** the flow grows.

## <a id="d41"></a>📜 D41: Placement of the Release section

**Chosen:** just before Code graph, with its table-of-contents entry above it · **Where:** [`src/hscaffold/extension/pack/generic/README.md:151`](../../../src/hscaffold/extension/pack/generic/README.md#L151) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ Before Code graph | Keeps the graph paragraph and image untouched (TKT-29) | Far from Usage |
| After Structure or Usage, or before Related documentation | Near usage | Not chosen; no further reason recorded |

**Trade-off:** position. **Revisit when:** the README shape changes.

## <a id="d42"></a>📜 D42: Documenting the refusal

**Chosen:** say `configured` refuses `release` as well as `commands` · **Where:** [`docs/technical/interfaces/language-pack.md:42-43`](../../../docs/technical/interfaces/language-pack.md#L42-L43) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ Mention both | Matches [`src/hscaffold/extension/pack/pack.py`](../../../src/hscaffold/extension/pack/pack.py) | Longer sentence |
| Commands only | Unchanged | Incomplete |

**Trade-off:** length. **Revisit when:** the refusal changes.

## <a id="d43"></a>📜 D43: Generic README example patterns

**Chosen:** `dist/*.zip` under `working-folder: packaging`, with a sentence that patterns are relative to it · **Where:** [`src/hscaffold/extension/pack/generic/README.md:172-177`](../../../src/hscaffold/extension/pack/generic/README.md#L172-L177) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ Relative to the working folder | Keeps the key and matches `release_artefacts` | One mental step |
| Drop the working folder | Simpler | Loses the key in the example |
| Say relative to the project root | Reads naturally | Not how the files resolve |

**Trade-off:** reader effort. **Revisit when:** resolution changes.

## <a id="d44"></a>📜 D44: Configuration README example

**Chosen:** the `release` example under a `generic` entry, saying only a command-taking pack accepts it · **Where:** [`src/hscaffold/model/core/config/README.md:672-678`](../../../src/hscaffold/model/core/config/README.md#L672-L678) · **Source:** K23

| Option | For | Against |
| --- | --- | --- |
| ✅ A `generic` entry | A configuration the engine accepts | Python-like commands under a generic id |
| Keep `python` and call it optional for every pack | Familiar | Refused by the engine |
| Prose only | No wrong example | No example |

**Trade-off:** odd example commands. **Revisit when:** other packs take `release`.

## <a id="d45"></a>📜 D45: What reads the `release` section

**Chosen:** name the release flow as T9.66's and credit the artefact steps · **Where:** [`src/hscaffold/model/core/config/README.md:640-645`](../../../src/hscaffold/model/core/config/README.md#L640-L645) · **Source:** K23

| Option | For | Against |
| --- | --- | --- |
| ✅ State what exists | Matches the code | Needs updating in T9.66 |
| Say the release flow reads it | Stable text | Not true today |

**Trade-off:** a later edit. **Revisit when:** T9.66 lands.

## <a id="d46"></a>📜 D46: How the packs are tested

**Chosen:** commands checked as data, file work tested on real sample files · **Where:** [`tests/extension/pack/python/release/test_release.py:44`](../../../tests/extension/pack/python/release/test_release.py#L44) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Data and sample files | No tools or network in CI | `uv`, `pnpm` and Docker behaviour is never verified |
| Run the real tools | Real proof | Needs tools and network |

**Trade-off:** confidence in the commands rests on reading. **Revisit when:** T9.66 runs them.

## <a id="d47"></a>📜 D47: The contract suite

**Chosen:** unchanged, defaults tested in `tests/extension/pack/` · **Where:** [`tests/extension/pack/test_release.py:37`](../../../tests/extension/pack/test_release.py#L37) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Test per pack | Inside the ticket's areas | The requirement's contract check on every registered pack is missing |
| Add to the contract suite | Covers new packs | Outside the areas |

**Trade-off:** a follow-up. **Revisit when:** a pack is added.

## <a id="d48"></a>📜 D48: Container READMEs

**Chosen:** left to the run, including [`src/hscaffold/extension/pack/README.md`](../../../src/hscaffold/extension/pack/README.md) · **Where:** [PLAN.md](PLAN.md) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave them | Follows the planner instructions and TKT-29 | The pack README does not mention the new operations |
| Change them | Complete | Container files are shared |

**Trade-off:** a follow-up. **Revisit when:** the follow-up is taken.

## <a id="d49"></a>📜 D49: Test of fields of another kind

**Chosen:** a table of (key, value, forbidding kinds), looping inside each case · **Where:** [`tests/model/core/config/release/artefact/test_config.py:220`](../../../tests/model/core/config/release/artefact/test_config.py#L220) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Table and loop | Short, easy to check against the interface | A failure names the key, not the kind |
| One case per (kind, key) | Precise ids | Long |
| A test per kind | Grouped | Repetitive |

**Trade-off:** diagnostics. **Revisit when:** failures are hard to place.

## <a id="d50"></a>📜 D50: Checking a rejected command is not quoted

**Chosen:** search the message for a marker word · **Where:** [`tests/model/core/config/release/artefact/test_config.py:254`](../../../tests/model/core/config/release/artefact/test_config.py#L254) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Marker | Independent of wording the interface leaves open | Does not check the message text |
| Assert exact strings | Checks wording | Brittle |

**Trade-off:** wording unchecked. **Revisit when:** wording is pinned.

## <a id="d51"></a>📜 D51: Bad-value cases for `files`

**Chosen:** always include a build command · **Where:** [`tests/model/core/config/language/release/test_config.py:78`](../../../tests/model/core/config/language/release/test_config.py#L78) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ With a build | Only the files validator can refuse | More setup |
| Files alone | Shorter | The "files without build" rule could hide a missing validator |

**Trade-off:** setup. **Revisit when:** never expected.

## <a id="d52"></a>📜 D52: Two rules broken at once, and `release: {}`

**Chosen:** no test · **Where:** [`tests/model/core/config/language/release/test_config.py:106`](../../../tests/model/core/config/language/release/test_config.py#L106) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave free | The implementer is not bound where the plan pins nothing | Untested |
| Pin the winner and the writing of an empty release | Defined behaviour | The plan does not say |

**Trade-off:** open behaviour. **Revisit when:** the behaviour is specified.

## <a id="d53"></a>📜 D53: The six tests for a model without defaults

**Chosen:** `test_defaults` asserts every field is required, `test_none_becomes_the_default` that `None` raises · **Where:** [`tests/model/module/board/release/artefact/file/test_file.py:26-50`](../../../tests/model/module/board/release/artefact/file/test_file.py#L26-L50) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep six names | Keeps the rule's names without pinning unplanned behaviour | One name fits loosely |
| Leave two out | Honest names | The six-test rule forbids it |
| Assert the missing-key error | More checks | The plan does not pin it |

**Trade-off:** naming. **Revisit when:** the rule changes.

## <a id="d54"></a>📜 D54: Testing the base defaults

**Chosen:** on `FakeLanguagePack`, asserting its methods are those of `LanguagePack` · **Where:** [`tests/extension/pack/test_release.py:51-55`](../../../tests/extension/pack/test_release.py#L51-L55) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ The fake pack | No new file in a folder at five files | The fake must never override them |
| A second stand-in | Isolated | A new file |
| Call unbound base methods on a real pack | No stand-in | The real packs override them |

**Trade-off:** a constraint on the fake. **Revisit when:** the fake needs them.

## <a id="d55"></a>📜 D55: Testing that an operation is optional

**Chosen:** also assert the method exists and is callable · **Where:** [`tests/extension/pack/test_release.py:37`](../../../tests/extension/pack/test_release.py#L37) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Assert existence too | Fails before the feature exists | Extra assertion |
| Absence checks only | Minimal | Pass without the feature |

**Trade-off:** none of note. **Revisit when:** never expected.

## <a id="d56"></a>📜 D56: Comparing built models

**Chosen:** compare whole `CiStep` and `ReleaseArtefact` values · **Where:** [`tests/extension/pack/python/release/test_release.py:44`](../../../tests/extension/pack/python/release/test_release.py#L44), [`tests/extension/pack/typescript/release/test_release.py:64`](../../../tests/extension/pack/typescript/release/test_release.py#L64), [`tests/module/board/release/artefact/step/test_step.py:41`](../../../tests/module/board/release/artefact/step/test_step.py#L41) · **Source:** K05, K06, K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Whole models | One assertion pins every field, defaults included | A new non-default field fails the test; stricter than asked on `tool_versions` |
| Field by field | Tolerant | Misses fields |

**Trade-off:** brittleness for coverage. **Revisit when:** the models often gain fields.

## <a id="d57"></a>📜 D57: Tests beyond the briefs

**Chosen:** add tests for behaviour the pinned interfaces state (order, carried keys, no release, ignored folders) · **Where:** [`tests/extension/pack/generic/release/test_release.py:81`](../../../tests/extension/pack/generic/release/test_release.py#L81), [`tests/extension/pack/python/release/test_release.py:80`](../../../tests/extension/pack/python/release/test_release.py#L80), [`tests/extension/pack/typescript/release/test_release.py:73`](../../../tests/extension/pack/typescript/release/test_release.py#L73) · **Source:** K05, K06, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Add them | Each pinned branch is covered before the code | More tests |
| Only the brief's bullets | Smaller | Clauses untested |

**Trade-off:** maintenance. **Revisit when:** never expected.

## <a id="d58"></a>📜 D58: Commands unaffected by `release`

**Chosen:** compare a pack with a release key against the same entry without it · **Where:** [`tests/extension/pack/generic/release/test_release.py:125`](../../../tests/extension/pack/generic/release/test_release.py#L125) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare two packs | States the property directly | Needs one literal assertion against both being empty |
| Literal command and lack lists | Explicit | Repeats lists tested elsewhere |

**Trade-off:** indirection. **Revisit when:** never expected.

## <a id="d59"></a>📜 D59: A pack that returns no artefact of the name

**Chosen:** the plain `FakeLanguagePack` · **Where:** [`tests/module/board/release/artefact/step/test_step.py:152`](../../../tests/module/board/release/artefact/step/test_step.py#L152) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ The fake | No file beyond the brief | Depends on the base default (K15) |
| A second stand-in | Independent | Another file |

**Trade-off:** coupling to the default. **Revisit when:** the fake overrides it.

## <a id="d60"></a>📜 D60: Order between packs in `version_steps`

**Chosen:** not tested · **Where:** [`tests/module/board/release/artefact/step/stand_in_pack.py:14`](../../../tests/module/board/release/artefact/step/stand_in_pack.py#L14) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ One stand-in | As the brief lists | Order between packs is left to review |
| A second stand-in with another id | Tests order | An extra file |

**Trade-off:** one untested clause. **Revisit when:** order matters to T9.66.

## <a id="d61"></a>📜 D61: Proving the bytes are stable

**Chosen:** two copies with other folders, times and modes, plus tar, gzip and zip metadata checks · **Where:** [`tests/module/board/release/artefact/archive/test_archive.py:144`](../../../tests/module/board/release/artefact/archive/test_archive.py#L144) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Copies and headers | Covers the known sources of variation | No drift between machines is caught |
| A golden archive or digest | Catches drift | Depends on the zlib version; cannot be written before the code |

**Trade-off:** cross-machine drift. **Revisit when:** CI on three systems can compare digests.

## <a id="d62"></a>📜 D62: `encoding` on `tarfile.open` in tests

**Chosen:** pass `encoding="utf-8"` · **Where:** [`tests/module/board/release/artefact/archive/test_archive.py:89`](../../../tests/module/board/release/artefact/archive/test_archive.py#L89), [`tests/module/board/release/artefact/version/test_version.py:34`](../../../tests/module/board/release/artefact/version/test_version.py#L34) · **Source:** K09, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Pass it | Meets the file-encoding convention, as the repository already does | Only affects member names and headers |
| Another call (`TarFile` over `GzipFile`) | Scanner does not see it | Works around the scanner |

**Trade-off:** none of note. **Revisit when:** the scanner changes.

## <a id="d63"></a>📜 D63: Sample packages in the version tests

**Chosen:** built in `tmp_path` with `zipfile` and `tarfile` by static helpers · **Where:** [`tests/module/board/release/artefact/version/test_version.py:20`](../../../tests/module/board/release/artefact/version/test_version.py#L20) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Built in the test | Readable, no extra files | Only the metadata members |
| Committed binaries | Real shape | Opaque files |
| A shared `helpers.py` | Reuse | Only one test class |
| A real build backend | Real packages | Needs tools |

**Trade-off:** realism. **Revisit when:** a real package is refused wrongly.

## <a id="d64"></a>📜 D64: Testing `sha256sums.txt`

**Chosen:** byte comparison against literal lines from hand-built records · **Where:** [`tests/module/board/release/artefact/checksum/test_checksum.py:74`](../../../tests/module/board/release/artefact/checksum/test_checksum.py#L74) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Literal lines | `write` tested alone, line endings exact | `record` and `write` are not chained |
| Record real files first | End to end | Couples two behaviours |

**Trade-off:** no chained test. **Revisit when:** T9.66 adds a flow test.

## <a id="d65"></a>📜 D65: Test dictionary types for mypy

**Chosen:** annotate sample dictionaries as `Dict[str, JsonValue]` and copy lists with `[*artefacts]` · **Where:** [`tests/extension/pack/generic/release/test_release.py:16`](../../../tests/extension/pack/generic/release/test_release.py#L16), [`tests/extension/pack/typescript/release/test_release.py:31`](../../../tests/extension/pack/typescript/release/test_release.py#L31), [`tests/module/board/release/artefact/step/test_step.py:18`](../../../tests/module/board/release/artefact/step/test_step.py#L18) · **Source:** K06, K07, K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Annotate | One annotation clears the invariance errors, no check hidden | Wider than the string-only data |
| `cast` or `type: ignore` | No annotation change | Hides the type |
| `dict()` copies or `Sequence[Mapping]` parameters | Precise data types | More edits at call sites |

**Trade-off:** looser annotations. **Revisit when:** never expected.

## <a id="d66"></a>📜 D66: `data` in the TypeScript test helper

**Chosen:** no annotation · **Where:** [`tests/extension/pack/typescript/release/test_release.py:20`](../../../tests/extension/pack/typescript/release/test_release.py#L20) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave it | mypy passes without it | The request suggested it might be needed |
| Annotate `Dict[str, JsonValue]` | Explicit | An edit to a correct file |

**Trade-off:** none. **Revisit when:** mypy reports it.

## <a id="d67"></a>📜 D67: `extractfile` result in tests

**Chosen:** `assert extracted is not None` · **Where:** [`tests/module/board/release/artefact/archive/test_archive.py:93`](../../../tests/module/board/release/artefact/archive/test_archive.py#L93) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Assert | A bad member fails clearly; checker not silenced | Two more lines |
| `type: ignore` or `cast` | Shorter | Hides the problem |

**Trade-off:** none of note. **Revisit when:** never expected.

## 🧐 Assumptions behind the choices

None.
