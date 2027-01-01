<p align="center">
  <h1 align="center">🧾 <code>model/engine/managed/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The models of managed files</b>: a <b>template</b>, a <b>rendered file</b>, a <b>managed file</b>, a <b>manifest entry</b>
  and the <b>manifest</b> of a scope, each a <b>Pydantic model</b> that <b>refuses</b> a bad field and says <b>which field</b>
  is wrong and <b>what it must be</b>.
</p>

> [!NOTE]
> **Status:** the models of the managed files are complete: the MCP server safety models (`McpServer`, `McpFinding`, `McpAnswerRecord`, `McpToolList`), the key-managed settings (`SettingsSpec` and `SettingsPart`), the managed keys of a manifest entry (`ManagedKey`) and the TOML override format are in place. T1.01 writes the models `Template` and `RenderedFile`, with their exceptions. T1.02 adds `ManagedFile`,
> `ManifestEntry` and `Manifest`, the kind enum `ManagedFileKind`, and their exceptions. T1.03 adds `Override` and
> `OverrideReport`, the enums `OverrideFormat` and `OverrideMode`, and their exceptions. The reading and writing of the
> manifest and of the overrides are in [`managed/`](../../../engine/managed/README.md), which uses these models. T1.04 adds
> `DriftFinding` and `DriftReport`, the enum `DriftState`, and their exceptions. The drift check itself is run by `DriftCheck`
> of [`managed/`](../../../engine/managed/README.md). The names of the overrides folder
> and of the extend header are **Proposed**, pending the owner's confirmation. T2.04 adds `PackOwnership`, the folders
> one language pack owns in a generation, with its three exceptions. T4.16 adds the safety scan models in
> [`safety/scan/`](safety/scan/): the enums `SafetyScanKind` and `SafetyScanAnswer`, `SafetyScanFinding`,
> `SafetyScanPattern` and `SafetyScanQuestion`, with their exceptions. The scan itself is run by `SafetyScan` of
> [`managed/`](../../../engine/managed/README.md). T3.29 adds the three-way merge models `FileMerge` and `MergeHunk`, the enums `MergeHunkKind` and
> `OverlapChoice`, the override mode `OverrideMode.THREE_WAY`, and their exceptions. The merge itself is run by `ThreeWayMerge` of
> [`managed/`](../../../engine/managed/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🧪 Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

A managed file is a file of a project that the engine writes from a template, and that the engine can later check for
drift. This folder holds the models that describe it, one entity or one operation per folder, an entity's parts in sub-folders of it, as the
[one class per entity](../../../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md) rule asks:

| Folder | Entity | Holds |
| --- | --- | --- |
| [`template/`](../../core/file/template/) | `Template` | One template, its id, its version and the file it is read from |
| [`rendered/file/`](rendered/file/) | `RenderedFile` | One rendered text, with the id and version of the template that produced it |
| [`file/`](file/) | `ManagedFile` | One file the tool generates in a scope: its path, tool, kind, template and override |
| [`manifest/`](manifest/) | `Manifest`, `ManifestEntry`, `ManagedKey` | The managed files of one scope, with the engine version and the manifest version, and in [`entry/`](manifest/entry/) each managed file with the `sha256:` hash of its content and, in [`key/`](manifest/key/), the keys a key-managed file holds, each with its hash |
| [`override/`](override/) | `Override`, `OverrideReport` | One override of a generated file, and the outcome of merging the overrides of one generation |
| [`merge/`](merge/) | `FileMerge`, `MergeHunk` | The three-way merge of one overridden managed file, with its base, team and engine texts, and in [`hunk/`](merge/hunk/) each hunk of the merge |
| [`drift/`](drift/) | `DriftFinding`, `DriftReport` | One managed file that failed the drift check, with its path, its state and the system's reason, and the verdict of one drift check of one scope, with its findings sorted by path |
| [`pack/ownership/`](pack/ownership/) | `PackOwnership` | The folders one language pack owns in a generation, relative to the root, defaulting to `.` (the whole root), and whether it owns a path or overlaps another pack |
| [`safety/scan/`](safety/scan/) | `SafetyScanFinding`, `SafetyScanPattern`, `SafetyScanQuestion` | One thing that looks fishy in a skill or a hook, one line pattern of the catalogue, and the question asked about a finding, with its options and the recommended one first |
| [`safety/mcp/`](safety/mcp/) | `McpServer`, `McpFinding`, `McpAnswerRecord`, `McpToolList` | One MCP server entry as a file declares it, one thing the check warns about in it, the answer the person gave for it, and the tool list of one server for one AI coding tool |
| [`settings/`](settings/) | `SettingsSpec`, `SettingsPart` | The declaration of one key-managed file, its format and the keys that hold its MCP servers, and the harness's part of that file, with the keys it writes |
| [`layer/`](layer/) | `PackBase`, `LayerChange`, `PackExtension`, `PackItem`, `PackOverlap`, `PackMerge`, `LayerPolicy` | The base an extension names, one change it makes to that base, the extension itself, one keyed item of a pack, one setting both sides changed, the result of a three-way merge, and what an extension of one kind of pack may change |

The enum of the folder, `ManagedFileKind`, is in [`enums.py`](../../core/file/enums.py), and the enums of the overrides,
`OverrideFormat` (`json`, `text`, `toml` and `yaml`) and `OverrideMode`, are in [`override/enums.py`](override/enums.py).
The enums of the MCP check, `McpAnswer`, `McpFindingKind` and `McpServerOwner`, are in [`safety/mcp/enums.py`](safety/mcp/enums.py),
and the format of a key-managed file, `SettingsFormat` (`json` or `toml`), is in [`settings/enums.py`](settings/enums.py). The state of a drift finding,
`DriftState`, is in [`drift/finding/enums.py`](drift/finding/enums.py). The enums of the merge, `MergeHunkKind` and
`OverlapChoice`, are in [`merge/enums.py`](merge/enums.py). The models deliver the following specifications:

| Delivers | Specification |
| --- | --- |
| Templates rendered with the project's configuration, each with an id and a version | [REQ-T07-01](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md) |
| The manifest of managed files, which records each file with its hash, id and version, and the hash of each key a file holds | [REQ-T07-02](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md) |
| The manifest file of a scope, with its fields | [E-F3-01](../../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md) |
| The layout of the template and override folders | [I-T07-01](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md) |
| Every MCP file is merged key by key, TOML included | [REQ-T07-11](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) |
| MCP servers are checked before they are written | [REQ-T13-14](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md) |
| The layer rule of the models | [D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) |
| Overrides merged at every generation | [REQ-T07-03](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md) |
| An override is never overwritten | [BR-F3-02](../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md) |
| The override file of a project | [E-F3-02](../../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md) |
| An overridden managed file is merged three ways, and its hunks are kept or flagged | [BR-F3-10](../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md) |
| The three-way merge of an overridden managed file | [REQ-T07-07](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md) |
| The drift check of the managed files, its findings and its exit code | [REQ-T07-04](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md) |
| The hand-edited managed files of a project, found by the check | [UC-F3-04](../../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md) |
| A hand-edited managed file fails the check and is never overwritten silently | [BR-F3-03](../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md) |
| Several language packs in one repository, each owning its folders | [REQ-T02-04](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md) |
| The language pack interface, which the folders of a pack are read through | [I-T02-01](../../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) |
| The platforms the engine runs on, whose paths use forward slashes | [NFR-PLAT-03](../../../../../docs/specs/05-non-functional/platforms.md) |
| Skills and hooks scanned before they are written | [REQ-T08-06](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md) |
| Keep today's behaviour, and ask when in doubt | [D47](../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) |

## 💼 Business logic

- **Every managed file says which template wrote it.** The manifest records the id and the version of the template for
  each file ([E-F3-01](../../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)),
  so that a later run knows whether the file is out of date. The `RenderedFile` carries those two values with its text
  ([REQ-T07-01](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md), criterion 4).
- **Only a file of the manifest is managed** ([BR-F3-01](../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)).
  `Manifest.is_managed` tells whether a path is listed, and the engine never touches any other file.
- **A path stays inside its root.** A managed file's path and override must stay inside the root of the scope, with no
  backslash, no drive letter and no `..` segment, so that a manifest cannot point the engine outside the project.
- **A team-owned file is marked in the manifest.** A file the team wrote is listed with the owner `team`, so the engine
  can tell it from its own files: `Manifest.is_team_owned` answers for one path, and `Manifest.team_files` lists them.
  Its entry names no template and no override ([REQ-T07-10](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md)).
- **A manifest lists each path once.** Two entries with the same path are refused, because a path has one hash.
- **A template with no id or no version is refused.** Both are needed to name a template in the manifest, so an empty
  one never reaches a file.
- **An override stays inside its folder.** The `Override` path is relative to the scope root, with no leading slash,
  no drive letter and no `..` segment, and its mode is `replace` by default, `extend` or `three-way`.
- **A report never contradicts itself.** `OverrideReport` refuses an applied path that is not merged and a skipped path
  that is merged, so a skipped file is never written by mistake.
- **The text is kept byte for byte.** A rendered file is written as the template produced it, so the drift check
  compares like with like.
- **A hand-edited file is reported, not hidden.** A `DriftFinding` names a managed file that is drifted, missing or
  unreadable, and its reason when the system gives one, so the check can say what it found
  ([REQ-T07-04](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md)).
  The check reports it, and a managed file is never overwritten silently
  ([BR-F3-03](../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)).
- **An overridden file is merged three ways.** An override in the `three-way` mode is the team's whole file. At upgrade
  the engine compares the team's text with its previous render (the base) and its new render, and keeps each change
  that one side made. Where both sides changed the same lines differently, the hunk is an overlap, and the person
  chooses the text ([BR-F3-10](../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md)).
  A `FileMerge` holds the three texts and its hunks, so the choice is always visible before a file is written
  ([REQ-T07-07](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md)).
- **A key-managed file is merged key by key.** A `SettingsSpec` declares a file that holds several keys, in JSON or TOML,
  and a `SettingsPart` holds the keys the harness writes in it. The manifest records one `ManagedKey` per key with its
  hash, so a key the team changed is seen without the rest of the file being rewritten
  ([REQ-T07-11](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md)).
- **An MCP server is checked before it is written.** An `McpServer` is one server entry as a file declares it. The check
  returns an `McpFinding` for each thing it warns about (a credential, a remote address that is not `https`, an unpinned
  package, external content). A credential refuses the entry whatever the person answers, and a finding never quotes its
  value. The person's answer is kept as an `McpAnswerRecord`, bound to the digest of the entry, so a changed entry is asked
  again ([REQ-T13-14](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md)).
  An `McpToolList` writes the tools a server enables under the key of each AI coding tool.
- **A project of several packs owns each folder once.** `PackOwnership` lists the folders one language pack owns. A
  single-pack project keeps the default `.`, which owns the whole root, so it is unchanged. Two packs never own
  overlapping folders, and `PackOwnership.overlaps` finds the first clash
  ([REQ-T02-04](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md)).
- **A drift report has one state per path.** `DriftReport` refuses two states for one path and a repeated detail, keeps
  one `DRIFTED` finding per drifted key of a settings file, and sorts its findings by path, so the same check always
  reads the same. It is clean when it holds no finding, and its exit code is `0` when
  clean and `1` otherwise ([UC-F3-04](../../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md)).
- **A skill or a hook is scanned before it is written.** A `SafetyScanFinding` names the file, its line, its kind, the
  pattern that matched and what looks fishy, and never the matched text, so the report does not repeat a secret
  ([REQ-T08-06](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md)).
- **When in doubt, the person decides.** A `SafetyScanQuestion` offers two to four answers, the recommended one first,
  always with `write` (keep the file as it is) and `other` (a free answer). Its default is `skip`, `write`, `other`
  ([D47](../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## ⚙️ How it works

```mermaid
classDiagram
    class ManagedFile {
        +str path
        +str tool
        +ManagedFileKind kind
        +str template
        +Optional~str~ override
    }
    class ManifestEntry {
        +str hash
        +ManifestOwner owner
    }
    class Manifest {
        +int manifest_version
        +str engine_version
        +AiToolScope scope
        +str root
        +List~ManifestEntry~ files
        +entry(path)
        +is_managed(path)
    }
    class ManagedFileKind {
        <<enumeration>>
    }
    class PackOwnership {
        +str pack
        +List~str~ folders
        +owns(path)
        +overlaps(other)
    }
    class Override {
        +str path
        +OverrideMode mode
        +str content
    }
    class OverrideReport {
        +Dict merged
        +List applied
        +Dict skipped
        +List orphans
    }
    class OverrideMode {
        <<enumeration>>
    }
    class OverrideFormat {
        <<enumeration>>
    }
    ManifestEntry --|> ManagedFile
    Manifest o-- ManifestEntry
    ManagedFile --> ManagedFileKind
    Override --> OverrideMode
    note for OverrideReport "Holds paths and texts only, not Override models"
    class FileMerge {
        +str path
        +str base_text
        +str team_text
        +str engine_text
        +List~MergeHunk~ hunks
        +merged_hunks()
        +overlaps()
        +has_overlap()
        +engine_changes()
    }
    class MergeHunk {
        +MergeHunkKind kind
        +int start_line
        +List~str~ base_lines
        +List~str~ team_lines
        +List~str~ engine_lines
        +kept_lines()
        +is_engine_change()
    }
    class MergeHunkKind {
        <<enumeration>>
    }
    class OverlapChoice {
        <<enumeration>>
    }
    FileMerge o-- MergeHunk
    MergeHunk --> MergeHunkKind
    class SettingsFormat {
        <<enumeration>>
    }
    class SettingsSpec {
        +str path
        +SettingsFormat format
        +Optional~str~ servers
        +Optional~str~ tool_list
    }
    class SettingsPart {
        +str path
        +Dict data
    }
    class ManagedKey {
        +str key
        +str hash
    }
    class McpServer {
        +str name
        +str path
        +McpServerOwner owner
        +Optional~str~ command
        +Optional~str~ url
        +List~str~ enabled_tools
        +bool fetches_external
        +shown()
    }
    class McpFinding {
        +str server
        +str path
        +McpFindingKind kind
        +str subject
        +str what
        +refused()
    }
    class McpAnswerRecord {
        +str server
        +str digest
        +McpFindingKind kind
        +McpAnswer answer
    }
    class McpToolList {
        +str server
        +Optional~str~ key
        +List~str~ tools
        +Optional~str~ lack
    }
    class McpFindingKind {
        <<enumeration>>
    }
    class McpAnswer {
        <<enumeration>>
    }
    class McpServerOwner {
        <<enumeration>>
    }
    SettingsSpec --> SettingsFormat
    SettingsPart --> SettingsSpec
    ManifestEntry o-- ManagedKey
    McpServer --> McpServerOwner
    McpFinding --> McpFindingKind
    McpAnswerRecord --> McpAnswer
    McpAnswerRecord --> McpFindingKind
    class SafetyScanKind {
        <<enumeration>>
    }
    class SafetyScanAnswer {
        <<enumeration>>
    }
    class SafetyScanFinding {
        +str path
        +int line
        +SafetyScanKind kind
        +str check
        +str what
        +location()
    }
    class SafetyScanPattern {
        +str name
        +SafetyScanKind kind
        +str pattern
        +str what
        +matches(line)
    }
    class SafetyScanQuestion {
        +SafetyScanFinding finding
        +List~SafetyScanAnswer~ options
        +recommended()
    }
    SafetyScanFinding --> SafetyScanKind
    SafetyScanPattern --> SafetyScanKind
    SafetyScanQuestion --> SafetyScanFinding
    SafetyScanQuestion --> SafetyScanAnswer
    class PackBase {
        +str name
        +str range
        +text()
        +contains(version)
    }
    class PackExtension {
        +str name
        +str version
        +str engine
        +PackBase extends
        +str base
        +List~LayerChange~ changes
        +with_base(base)
        +without(key)
    }
    class LayerChange {
        +LayerOperation operation
        +str key
        +Optional~str~ after
        +Dict fields
        +Optional~str~ reason
    }
    class LayerOperation {
        <<enumeration>>
    }
    class PackItem {
        +str key
        +Dict fields
        +str origin
    }
    class PackOverlap {
        +str key
        +str setting
        +JsonValue base
        +JsonValue extension
        +JsonValue offered
    }
    class PackMerge {
        +List~PackItem~ items
        +List~PackOverlap~ overlaps
        +clean()
    }
    class LayerPolicy {
        +List~LayerOperation~ operations
        +List~str~ settings
        +List~str~ appendable
        +List~str~ protected
        +allows(change)
    }
    class OverlapChoice {
        <<enumeration>>
    }
    PackExtension --> PackBase
    PackExtension o-- LayerChange
    LayerChange --> LayerOperation
    PackMerge o-- PackItem
    PackMerge o-- PackOverlap
    LayerPolicy --> LayerOperation
```

Each model is a frozen Pydantic model with `extra="forbid"`, so an unknown key is refused. The mechanism, in the order it
runs:

1. **Each field is validated by its own validator.** A `@field_validator` named `validate_<field>`, with
   `mode="before"`, reads the raw value and raises its model's own exception. It does not rely on Pydantic's coercion,
   so a number is never turned into a text, and a `bool` is never read as a number.
2. **A failure names the field.** The exception message reads `Invalid <field>: <value>.` followed by what the field
   must be, so the person sees which key is wrong.
3. **Cross-field rules run last.** `Manifest.validate_unique_paths` runs after every field is valid, and refuses two
   entries that share a path.
4. **The keys are kebab-case.** `Manifest` and `ManifestEntry` read and write their keys with `-` in place of `_`, as
   [D38](../../../../../docs/specs/06-decisions/technical/d38-kebab-case-data-names.md) asks, so the file reads
   `manifest-version` and `engine-version`.
5. **The models never log.** They raise, and the code that calls them logs the error at `ERROR` before it exits
   ([D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)). They import
   only `hscaffold.model` and `hscaffold.core.exception`.

### 🧩 `Template`

[`templates/template.py`](../../core/file/template/template.py) holds `Template`, which has three fields:

| Field | Rule | Exception when refused |
| --- | --- | --- |
| `id` | A non-empty string, stripped of its spaces at both ends | `SETemplateInvalidId` |
| `version` | A non-empty string, stripped of its spaces at both ends | `SETemplateInvalidVersion` |
| `path` | A `Path`, or a non-empty string that Pydantic turns into one; a string is stripped | `SETemplateInvalidPath` |

The exceptions are in [`template/exception/template_exceptions.py`](../../core/file/template/exception/template_exceptions.py).
`SEInvalidTemplateException` is the base, derived from `SEInvalidModelException` of
[`hscaffold.core.exception`](../../../core/exception/).

### 🧩 `RenderedFile`

[`rendered/file/file.py`](rendered/file/file.py) holds `RenderedFile`, which has three fields:

| Field | Rule | Exception when refused |
| --- | --- | --- |
| `text` | A string, empty or not, never stripped, since the text is kept byte for byte | `SERenderedFileInvalidText` |
| `template_id` | A non-empty string, stripped of its spaces at both ends | `SERenderedFileInvalidTemplateId` |
| `template_version` | A non-empty string, stripped of its spaces at both ends | `SERenderedFileInvalidTemplateVersion` |

The exceptions are in
[`rendered/file/exception/rendered_file_exceptions.py`](rendered/file/exception/rendered_file_exceptions.py), with
`SEInvalidRenderedFileException` as their base.

### 🧩 `ManagedFile`

[`file/file.py`](file/file.py) holds `ManagedFile`, one file of a scope, without its
hash. Its fields are `path`, the path relative to the root, `tool`, the AI tool the file is made for, `kind`, a
`ManagedFileKind`, `template`, the id of the template it is rendered from, and `override`, the project's own file that
replaces the template, or nothing.

| Field | Rule | Exception when refused |
| --- | --- | --- |
| `path` | Stripped, relative, inside the root; `_inside_root` refuses any path that would leave it | `SEManagedFileInvalidPath` |
| `tool` | A non-empty string | `SEManagedFileInvalidTool` |
| `kind` | A `ManagedFileKind` or its value | `SEManagedFileInvalidKind` |
| `template` | A non-empty string | `SEManagedFileInvalidTemplate` |
| `override` | `None`, or a path inside the root | `SEManagedFileInvalidOverride` |

The kinds are listed in [`enums.py`](../../core/file/enums.py): `agent`, `ci`, `command`, `hook`, `instructions`, `permissions`, `rule`,
`skeleton` and `skill`, each a file the engine writes for an AI tool or for the project skeleton. The exceptions are in
[`file/exception/managed_file_exceptions.py`](file/exception/managed_file_exceptions.py), with
`SEInvalidManagedFileException` as their base.

### 🧩 `ManifestEntry`

[`manifest/entry/entry.py`](manifest/entry/entry.py) holds `ManifestEntry`, a `ManagedFile` with one
more field, `hash`. The hash must be `sha256:` followed by sixty-four lowercase hexadecimal digits, the form
`TextFile.digest` writes, and any other value raises `SEManifestEntryInvalidHash`.

`owner` is a `ManifestOwner`, `engine` by default, and any other value raises `SEManifestEntryInvalidOwner`. A `None`
owner reads as the engine's. An engine entry is written without its `owner` key, so an older manifest keeps its bytes.

A team-owned entry, one whose owner is `team`, names nothing of the engine's: its `tool` is `team`, its `template` is
`none` and it has no `override`. Any other team entry is refused with `SEManifestEntryInvalidTeamEntry`, so the team's
file never looks like a generated one. `is_team_owned` tells whether an entry is the team's.

The rule is in [REQ-T07-10](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md) and in [E-F3-01](../../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md).

### 🧩 `ManifestOwner`

[`manifest/entry/enums.py`](manifest/entry/enums.py) holds `ManifestOwner`, a unique `StrEnum` of the two owners of a
managed file: `engine`, which generates the file and keeps it up to date, and `team`, which wrote the file, and which the
engine never rewrites.

### 🧩 `Manifest`

[`manifest/manifest.py`](manifest/manifest.py) holds `Manifest`, the manifest of one scope. The file it describes is
`.hscaffold/manifest.json` in the project, or `~/.hscaffold/manifest.json` at global scope.

| Field | Rule | Exception when refused |
| --- | --- | --- |
| `manifest_version` | An integer the engine reads, currently `1` | `SEManifestInvalidManifestVersion` |
| `engine_version` | A non-empty string, stripped | `SEManifestInvalidEngineVersion` |
| `scope` | An `AiToolScope`, `project` or `global` | `SEManifestInvalidScope` |
| `root` | A non-empty string with no backslash, stripped | `SEManifestInvalidRoot` |
| `files` | A list of `ManifestEntry` | `SEManifestInvalidFiles` |

`Manifest.entry(path)` finds the entry of one path, and `Manifest.is_managed(path)` tells whether a path is listed.
`Manifest.engine_files` and `Manifest.team_files` list the entries of each owner, in manifest order, and
`Manifest.is_team_owned(path)` tells whether the entry whose path equals `path` exactly is the team's. A manifest that
lists one path twice is refused with `SEManifestDuplicatePath`. The exceptions are in
[`manifest/exception/manifest_exceptions.py`](manifest/exception/manifest_exceptions.py), with
`SEInvalidManifestException` as their base.

### 🧩 `Override`

[`override/override.py`](override/override.py) holds `Override`, the text that replaces or extends one generated file.

| Field | Rule | Exception when refused |
| --- | --- | --- |
| `path` | The target's path relative to the scope root, with `/` separators, no leading slash, no drive letter and no `..` | `SEOverrideInvalidPath` |
| `mode` | An `OverrideMode`, `replace` by default, `extend` or `three-way` | `SEOverrideInvalidMode` |
| `content` | A string, kept as it is | `SEOverrideInvalidContent` |

The enums are in [`override/enums.py`](override/enums.py). `OverrideMode` holds `extend`, `replace` and `three-way`, the
last one the team's whole file, merged three ways at upgrade ([E-F3-02](../../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md)), and
`OverrideFormat` holds `json`, `text` and `yaml`, the format of the text an override holds. The exceptions are in
[`override/exception/override_exceptions.py`](override/exception/override_exceptions.py), with
`SEInvalidOverrideException` as their base.

### 🧩 `OverrideReport`

[`override/report.py`](override/report.py) holds `OverrideReport`, the outcome of merging the
overrides of one generation.

| Field | Rule | Exception when refused |
| --- | --- | --- |
| `merged` | A dictionary from each target path to the text to write | `SEOverrideReportInvalidMerged` |
| `applied` | The target paths whose override was merged | `SEOverrideReportInvalidApplied` |
| `skipped` | Each target path whose render was skipped, mapped to the problem | `SEOverrideReportInvalidSkipped` |
| `orphans` | The override paths that no generated target matches | `SEOverrideReportInvalidOrphans` |

A path that is applied must be in `merged`, and a path that is skipped must not be. The exceptions are in
[`override/exception/override_report_exceptions.py`](override/exception/override_report_exceptions.py), with
`SEInvalidOverrideReportException` as their base.

### 🧩 `FileMerge`

[`merge/merge.py`](merge/merge.py) holds `FileMerge`, the three-way merge of one overridden managed file. It keeps the
three texts it merged, the engine's previous render (`base_text`), the team's override (`team_text`) and the engine's
new render (`engine_text`), and the hunks that came out of the merge, sorted by start line.

| Field | Rule | Exception when refused |
| --- | --- | --- |
| `path` | A non-empty relative path with `/` separators, no drive letter, no leading slash and no `..` segment. A backslash is read as a separator | `SEFileMergeInvalidPath` |
| `base_text` | A string, `""` for `None` | `SEFileMergeInvalidBaseText` |
| `team_text` | A string, `""` for `None` | `SEFileMergeInvalidTeamText` |
| `engine_text` | A string, `""` for `None` | `SEFileMergeInvalidEngineText` |
| `hunks` | A list of `MergeHunk`, or of their dictionaries, `[]` for `None`, sorted by `start_line` | `SEFileMergeInvalidHunks` |

Its properties split the hunks: `merged_hunks` are those that merged cleanly, `overlaps` are those where both sides changed
the same lines, `has_overlap` tells whether any hunk is an overlap, and `engine_changes` are those the engine changed.

The exceptions are in [`merge/exception/file_merge_exceptions.py`](merge/exception/file_merge_exceptions.py), with
`SEInvalidFileMergeException` as their base.

### 🧩 `MergeHunk`

[`merge/hunk/hunk.py`](merge/hunk/hunk.py) holds `MergeHunk`, one hunk of a three-way merge: the lines of the base, the
team and the engine at one place of the file. Its `kind` is a `MergeHunkKind` from [`merge/enums.py`](merge/enums.py):
`merged`, when one side changed the lines or both made the same change, and `overlap`, when both sides changed the same
lines differently.

| Field | Rule | Exception when refused |
| --- | --- | --- |
| `kind` | A `MergeHunkKind` or its value | `SEMergeHunkInvalidKind` |
| `start_line` | An int of at least `START_LINE_MIN`, which is `1`; a `bool` is refused. It is the line of the base where the hunk starts, or one past the end for an insertion | `SEMergeHunkInvalidStartLine` |
| `base_lines` | A list of strings, each with its newline, `[]` for `None` | `SEMergeHunkInvalidBaseLines` |
| `team_lines` | A list of strings, each with its newline, `[]` for `None` | `SEMergeHunkInvalidTeamLines` |
| `engine_lines` | A list of strings, each with its newline, `[]` for `None` | `SEMergeHunkInvalidEngineLines` |

`kept_lines` is the text the merge keeps for the hunk: the engine's lines when one side changed cleanly and the team's
lines are the base, and the team's lines otherwise. `is_engine_change` tells whether the engine changed these lines from
the base.

The exceptions are in [`merge/hunk/exception/merge_hunk_exceptions.py`](merge/hunk/exception/merge_hunk_exceptions.py),
with `SEInvalidMergeHunkException` as their base.

`OverlapChoice`, the other enum of the merge, holds `engine` and `team`: the text kept where both sides overlap, with
`team` the recommended choice. No model field uses it yet, so the choice is made by the code that merges the files.

The merge models validate and raise, and never log. They import only `hscaffold.model` and `hscaffold.core.exception`
([D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)).

### 🧩 `PackOwnership`

[`pack/ownership/ownership.py`](pack/ownership/ownership.py) holds `PackOwnership`, the folders one language
pack owns in a generation. It is the link between a pack and the managed files it may write, as
[I-T02-01](../../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) describes.

| Field | Rule | Exception when refused |
| --- | --- | --- |
| `pack` | A non-empty string, stripped | `SEPackOwnershipInvalidPack` |
| `folders` | A non-empty list of folders, distinct once case-folded, relative to the root, with forward slashes, or only `.`. The default is `["."]`, which owns the whole root. A trailing slash is dropped | `SEPackOwnershipInvalidFolders` |

The folder rules are these. A folder holds no backslash, no leading slash and no drive letter, and no empty, `.` or `..`
segment, except the single `.`. Two folders are distinct once case-folded, so `Docs` and `docs` are refused. `.` may not
sit beside another folder, because it already covers them.

- `owns(path)` tells whether the pack owns a path: `True` for every path when the folder is `.`, and otherwise when the
  path is a folder or lies inside one, compared case-folded.
- `overlaps(other)` returns the first folder of this pack that shares a path with a folder of `other`, or `None`. Two
  folders overlap when they are equal, one is inside the other, or either is `.`.

The exceptions are in [`pack/ownership/exception/pack_ownership_exceptions.py`](pack/ownership/exception/pack_ownership_exceptions.py),
with `SEInvalidPackOwnershipException` as their base, and they are the three of the model: the base, the invalid pack and
the invalid folders. The model validates and raises, and never logs
([D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)). The
[non-functional rule on platforms](../../../../../docs/specs/05-non-functional/platforms.md) is why the separator is always
`/`, whatever the system.

### 🧩 Layer models (`layer/`)

[`layer/`](layer/) holds the models of a layered pack, the way a workflow, agent or rule pack extends another pack
and holds only its changes to it ([REQ-T06-26](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md)).
The engine applies the changes on top of the base's pinned version, and merges them three ways when the base changes,
as [D43](../../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) and
[E-F3-04](../../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md) describe.

| Model | File | Holds | Rule |
| --- | --- | --- | --- |
| `PackBase` | [`layer/base/base.py`](layer/base/base.py) | The base an extension names, written `<name>@<range>`, with the name in kebab-case | Split from a text, the name must match the kebab-case pattern and the range must be an `EngineRange` |
| `LayerChange` | [`layer/change/change.py`](layer/change/change.py) | One change to the base: its operation, the key it changes, `after` for `add`, the `fields` of `add`, `replace`, `change` and `append`, and `reason` for `off` | The key is a non-empty string, `after` and `reason` are only for the operations that take them, and fields must hold the rules of the operation |
| `PackExtension` | [`layer/extension/extension.py`](layer/extension/extension.py) | The one file format of an extension of any kind (workflow, agent or rule), with its name, version, engine range, `extends`, the optional `base` version it was last merged with, and its `changes` | Keys of `changes` are unique, so there is one change at most for each key; `with_base` pins the base version and `without` drops a change |
| `PackItem` | [`layer/item/item.py`](layer/item/item.py) | One keyed item of a pack (a workflow step, an agent definition, a rule), with its fields and the name of the pack that set it (`origin`) | The key is non-empty, the fields are a mapping and the origin is a non-empty string |
| `PackOverlap` | [`layer/overlap/overlap.py`](layer/overlap/overlap.py) | A change of the extension and a change of the base on one setting of one item, with the base value, the extension's value and the new base's value | The setting is a field name or `WHOLE` (the whole item) |
| `PackMerge` | [`layer/merge/merge.py`](layer/merge/merge.py) | The result of a three-way merge: the merged items and the overlaps | Items and overlaps are lists, and item keys are unique |
| `LayerPolicy` | [`layer/policy/policy.py`](layer/policy/policy.py) | What an extension of one kind of pack may change: its operations, the fields a `change` may set, the fields an `append` may extend, and the protected keys | The operations are `LayerOperation` values, and `allows` tells whether a change is permitted |

The enums are in [`layer/enums.py`](layer/enums.py). `LayerOperation` is what one change does to an item of its base:
`add`, `append`, `change`, `off`, `remove` or `replace`. `OverlapChoice` says which side wins when an extension and a
newer base change the same setting: `keep-extension` or `take-base`.

An extension is written as one YAML file. Here is a workflow extension of `default`, which keeps the version range of
`default` it extends and the base version it was last merged with. The `engine` range is illustrative:

```yaml
name: team-workflow
version: 1.0.0
engine: ">=2,<3"
extends: default@>=1,<2
base: 1.4.0
changes:
  - operation: add
    key: security-review
    after: review
    fields:
      agent: security-reviewer
  - operation: change
    key: implement
    fields:
      tier: high
  - operation: off
    key: lint
    reason: The team runs its linter in CI.
```

The exceptions are in the `exception/` folder of each model, or `layer/*/exception/`, with the base of each model as
the first class: `SEInvalidPackBaseException`, `SEInvalidLayerChangeException`, `SEInvalidPackExtensionException`,
`SEInvalidPackItemException`, `SEInvalidPackOverlapException`, `SEInvalidPackMergeException` and
`SEInvalidLayerPolicyException`. Each refused field has its own subclass, such as `SEPackExtensionInvalidExtends` or
`SELayerChangeInvalidOperation`. The models validate and raise, and never log
([D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)).

### 🧩 `DriftFinding`

[`drift/finding/finding.py`](drift/finding/finding.py) holds `DriftFinding`, one managed file that failed
the drift check. Its state is a `DriftState` from [`drift/finding/enums.py`](drift/finding/enums.py): `drifted` when
the file differs from the manifest, `missing` when it is listed but absent, and `unreadable` when the system cannot read
it.

| Field | Rule | Exception when refused |
| --- | --- | --- |
| `path` | A non-empty string, stripped | `SEDriftFindingInvalidPath` |
| `state` | A `DriftState` or its value | `SEDriftFindingInvalidState` |
| `detail` | `None`, or a non-empty string, stripped: the system's reason for an unreadable file, or the name of one drifted key of a settings file | `SEDriftFindingInvalidDetail` |

The exceptions are in [`drift/finding/exception/drift_finding_exceptions.py`](drift/finding/exception/drift_finding_exceptions.py),
with `SEInvalidDriftFindingException` as their base.

### 🧩 `DriftReport`

[`drift/report/report.py`](drift/report/report.py) holds `DriftReport`, the verdict of one drift check of
one scope. Its one field, `findings`, is a list of `DriftFinding` that defaults to empty, and it is sorted by path when
it is built.

| Member | Rule | Exception when refused |
| --- | --- | --- |
| `findings` | A list or tuple of findings, or of their dictionaries, with one state per path, and no path repeated with the same detail | `SEDriftReportInvalidFindings` |
| `is_clean` | `True` when there is no finding | none |
| `exit_code` | `ExitCode.SUCCESS` when clean, `ExitCode.FAILURE` otherwise, from `hscaffold.core.exception` | none |

The exceptions are in [`drift/report/exception/drift_report_exceptions.py`](drift/report/exception/drift_report_exceptions.py),
with `SEInvalidDriftReportException` as their base.

The drift models validate and raise, and never log. They import only `hscaffold.model` and `hscaffold.core.exception`
([D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)). The manifest that
the check compares against is the `Manifest` of T1.02, described above.

### 🧩 `SafetyScanKind` and `SafetyScanAnswer`

[`safety/scan/enums.py`](safety/scan/enums.py) holds the two enums of the scan. `SafetyScanKind` says what a finding
or a pattern looks like: `command` (a dangerous command), `network` (a call to the network, such as a download piped
into a shell) or `secret` (a literal that looks like a credential). `SafetyScanAnswer` holds the answers a person can
give: `skip`, `write` and `other`.

### 🧩 `SafetyScanFinding`

[`safety/scan/finding/finding.py`](safety/scan/finding/finding.py) holds one thing in a
skill or a hook that looks fishy, before the file is written. Its `location` property joins the path and the line.

| Field | Rule | Exception when refused |
| --- | --- | --- |
| `path` | A relative path with `/`, with no backslash, no colon, no absolute start and no empty, `.` or `..` segment | `SESafetyScanFindingInvalidPath` |
| `line` | An integer from `LINE_MIN`, which is `1`; a `bool` is refused | `SESafetyScanFindingInvalidLine` |
| `kind` | A `SafetyScanKind` or its value | `SESafetyScanFindingInvalidKind` |
| `check` | A non-empty string without whitespace: the name of the pattern that matched | `SESafetyScanFindingInvalidCheck` |
| `what` | A non-empty description of what looks fishy, never the matched text | `SESafetyScanFindingInvalidWhat` |

The exceptions are in [`safety/scan/finding/exception/`](safety/scan/finding/exception/), with
`SEInvalidSafetyScanFindingException` as their base.

### 🧩 `SafetyScanPattern`

[`safety/scan/pattern/pattern.py`](safety/scan/pattern/pattern.py) holds one line pattern
of the catalogue. Its `matches` method searches the pattern in one line.

| Field | Rule | Exception when refused |
| --- | --- | --- |
| `name` | A kebab-case name, which a finding carries as its `check` | `SESafetyScanPatternInvalidName` |
| `kind` | A `SafetyScanKind` or its value | `SESafetyScanPatternInvalidKind` |
| `pattern` | A non-empty Python regular expression that compiles, kept as given | `SESafetyScanPatternInvalidPattern` |
| `what` | A non-empty description of what a match looks like | `SESafetyScanPatternInvalidWhat` |

The exceptions are in [`safety/scan/pattern/exception/`](safety/scan/pattern/exception/), with
`SEInvalidSafetyScanPatternException` as their base.

### 🧩 `SafetyScanQuestion`

[`safety/scan/question/question.py`](safety/scan/question/question.py) holds the question
asked about one finding. Its `recommended` property is the first option.

| Field | Rule | Exception when refused |
| --- | --- | --- |
| `finding` | A `SafetyScanFinding`, or a mapping that validates as one | `SESafetyScanQuestionInvalidFinding` |
| `options` | Two to four distinct answers, with `write` and `other`, the recommended one first. `None` gives the default `skip`, `write`, `other` | `SESafetyScanQuestionInvalidOptions` |

The exceptions are in [`safety/scan/question/exception/`](safety/scan/question/exception/), with
`SEInvalidSafetyScanQuestionException` as their base.

The safety scan models validate and raise, and never log. They import only `hscaffold.model` and
`hscaffold.core.exception` ([D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)).

### The exceptions of the entry and of the safety scan

Each model has a base that derives from `SEInvalidModelException` and one subclass per refused field or rule. The other models' exceptions are described with them above.

[`manifest/entry/exception/manifest_entry_exceptions.py`](manifest/entry/exception/manifest_entry_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidManifestEntryException` | An invalid ManifestEntry is provided. |
| `SEManifestEntryInvalidHash` | `hash` is not `sha256:` followed by 64 lower-case hex digits (stripped first) |

[`safety/scan/finding/exception/safety_scan_finding_exceptions.py`](safety/scan/finding/exception/safety_scan_finding_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidSafetyScanFindingException` | An invalid SafetyScanFinding is provided. |
| `SESafetyScanFindingInvalidCheck` | `check` is no string, is empty once stripped, or holds whitespace |
| `SESafetyScanFindingInvalidKind` | `kind` is neither a `SafetyScanKind` nor one of its values |
| `SESafetyScanFindingInvalidLine` | `line` is a `bool`, is no integer or is below `LINE_MIN` (1) |
| `SESafetyScanFindingInvalidPath` | `path` is no string, is empty, is absolute, holds a backslash or a colon, or has an empty, `.` or `..` segment |
| `SESafetyScanFindingInvalidWhat` | `what` is no string or is empty once stripped |

[`safety/scan/pattern/exception/safety_scan_pattern_exceptions.py`](safety/scan/pattern/exception/safety_scan_pattern_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidSafetyScanPatternException` | An invalid SafetyScanPattern is provided. |
| `SESafetyScanPatternInvalidKind` | `kind` is neither a `SafetyScanKind` nor one of its values |
| `SESafetyScanPatternInvalidName` | `name` is no string or is not kebab-case |
| `SESafetyScanPatternInvalidPattern` | `pattern` is no string, is empty, or does not compile as a regular expression |
| `SESafetyScanPatternInvalidWhat` | `what` is no string or is empty once stripped |

[`safety/scan/question/exception/safety_scan_question_exceptions.py`](safety/scan/question/exception/safety_scan_question_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidSafetyScanQuestionException` | An invalid SafetyScanQuestion is provided. |
| `SESafetyScanQuestionInvalidFinding` | `finding` is neither a `SafetyScanFinding` nor a mapping |
| `SESafetyScanQuestionInvalidOptions` | `options` is no list of answers, has fewer than 2 or more than 4, repeats one, or lacks `write` or `other` |

### Layers of an override

`OverrideLayer` is one override file merged into a target: its `path`, relative to the scope root, and the sha256
`hash` of its bytes. It has no level field and traces no single line. The `layers` of the override report and of the
manifest list these files in the order they were applied, the company's first, then the project's
([`D61`](../../../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).

### Lists of entries

`PackItem.fields`, `LayerChange.fields` and `ResolvedWorkflowPack.origins` hold a list of entries, one per field or
origin name, where they held a mapping (K57, K58). Their written form is the mapping it was, so the files keep their
shape, and a name that repeats is refused by the field that holds it.

## 🕸️ Code graph

![Code graph of model/managed](.graphify/graph.svg)

The graph draws every class and function of this folder as a node, grouped by community. A solid edge is a call or an
inheritance, and a dashed edge is a link the analysis infers. Here every edge is extracted from the code, and the
communities are the models with their exceptions. Among the nodes it shows are `Manifest`, `ManagedFile`, `Override`,
`FileMerge`, `MergeHunk` and `DriftReport`. Redraw it with:

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/engine/managed
```

## 📁 Structure

```text
managed/
├── __init__.py              # Package marker, no code
├── drift/                   # DriftFinding and DriftReport, the findings and the verdict of a drift check
│   ├── finding/             # DriftFinding, one managed file that failed the drift check
│   │   ├── enums.py         # DriftState: drifted, missing or unreadable
│   │   ├── finding.py       # Path, state and detail, with their validators
│   │   └── exception/       # SEInvalidDriftFindingException and its field errors
│   └── report/              # DriftReport, the verdict of one drift check
│       ├── report.py        # Findings sorted by path, is_clean and exit_code
│       └── exception/       # SEInvalidDriftReportException and its field errors
├── file/                    # ManagedFile, one file the tool generates
│   ├── file.py              # Path, tool, kind, template and override, with their validators
│   └── exception/           # SEInvalidManagedFileException and its field errors
├── layer/                   # The layered packs: a pack that extends another and holds only its changes
│   ├── base/                # PackBase, the base an extension names as <name>@<range>
│   ├── change/              # LayerChange, one change an extension makes to its base
│   ├── extension/           # PackExtension, the extension with its changes, one at most for each key
│   ├── item/                # PackItem, one keyed item of a pack, as the layering works on it
│   ├── merge/               # PackMerge, the result of a three-way merge
│   ├── overlap/             # PackOverlap, a change of both sides on one setting of one item
│   ├── policy/              # LayerPolicy, what an extension of one kind of pack may change
│   └── enums.py             # LayerOperation and OverlapChoice
├── manifest/                # Manifest, ManifestEntry and ManagedKey, the managed files of one scope
│   ├── manifest.py          # Version, engine version, scope, root and files, with their validators
│   ├── entry/               # ManifestEntry, a managed file with its hash, its owner and its keys
│   │   ├── entry.py         # The hash, checked against the sha256 form, the keys, and the team-entry rule
│   │   ├── enums.py         # ManifestOwner: engine or team
│   │   └── exception/       # SEInvalidManifestEntryException, SEManifestEntryInvalidHash, the owner and team-entry refusals
│   ├── key/                 # ManagedKey, one key a key-managed file holds, with its hash
│   │   ├── key.py           # The dotted key and the sha256 hash, with their validators
│   │   └── exception/       # SEInvalidManagedKeyException, SEManagedKeyInvalidKey and SEManagedKeyInvalidHash
│   └── exception/           # SEInvalidManifestException and its field errors
├── merge/                   # FileMerge and MergeHunk, the three-way merge of an overridden file
│   ├── enums.py             # MergeHunkKind and OverlapChoice
│   ├── merge.py             # Path and the three texts, with their validators and the hunk properties
│   ├── exception/           # SEInvalidFileMergeException and its field errors
│   └── hunk/                # MergeHunk, one hunk of the merge
│       ├── hunk.py          # Kind, start line and the three line lists, with their validators and properties
│       └── exception/       # SEInvalidMergeHunkException and its field errors
├── override/                # Override and OverrideReport, the overrides of a generation
│   ├── enums.py             # OverrideFormat and OverrideMode
│   ├── override.py          # Path, mode and content of one override, with their validators
│   ├── report.py            # Merged, applied, skipped and orphans, with their validators
│   └── exception/           # SEInvalidOverrideException and SEInvalidOverrideReportException, with their field errors
├── pack/
│   └── ownership/           # PackOwnership, the folders one language pack owns
│       ├── ownership.py     # Pack and folders, with their validators, owns and overlaps
│       └── exception/       # SEInvalidPackOwnershipException and its field errors
├── rendered/
│   └── file/                # RenderedFile, the text a template renders to
│       ├── file.py          # Text, template id and template version, with their validators
│       └── exception/       # SEInvalidRenderedFileException and its field errors
├── settings/                # SettingsSpec and SettingsPart, the key-managed files and the keys the harness writes in them
│   ├── enums.py             # SettingsFormat: json or toml
│   ├── part/                # SettingsPart, the harness's keys of one key-managed file
│   │   ├── part.py          # Path and data, with their validators
│   │   └── exception/       # SEInvalidSettingsPartException, SESettingsPartInvalidPath and SESettingsPartInvalidData
│   └── spec/                # SettingsSpec, the declaration of one key-managed file
│       ├── spec.py          # Path, format, servers and tool list, with their validators
│       └── exception/       # SEInvalidSettingsSpecException and its field errors, for the path, format, servers and tool list
└── safety/
    ├── mcp/                 # McpServer, McpFinding, McpAnswerRecord and McpToolList, the check of MCP servers
    │   ├── enums.py         # McpAnswer, McpFindingKind and McpServerOwner
    │   ├── server/          # McpServer, one MCP server entry as a file declares it
    │   ├── finding/         # McpFinding, one thing the check warns about
    │   ├── answer/          # McpAnswerRecord, the answer the person gave to one finding
    │   └── tool/            # McpToolList, the tools one server enables for one AI coding tool
    └── scan/                # SafetyScanFinding, SafetyScanPattern and SafetyScanQuestion, the safety scan
        ├── enums.py         # SafetyScanKind and SafetyScanAnswer
        ├── finding/         # SafetyScanFinding, one thing that looks fishy
        │   ├── finding.py   # Path, line, kind, check and what, with their validators
        │   └── exception/   # SEInvalidSafetyScanFindingException and its field errors
        ├── pattern/         # SafetyScanPattern, one line pattern of the catalogue
        │   ├── pattern.py   # Name, kind, pattern and what, with their validators and matches
        │   └── exception/   # SEInvalidSafetyScanPatternException and its field errors
        └── question/        # SafetyScanQuestion, the question asked about a finding
            ├── question.py  # Finding and options, with their validators and recommended
            └── exception/   # SEInvalidSafetyScanQuestionException and its field errors
```

## 🧪 Testing

```bash
uv run pytest tests/model/core/file -n 2
```

## 📖 Related documentation

- [Managed files](../../../engine/managed/README.md), the reader, writer and generator that use these models.
- [Configuration of harness.yaml](../../core/config/README.md), the values the templates read.
- [T7 Templates and managed files](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/README.md), the capability these models belong to.
- [D15, managed files plus overrides](../../../../../docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md).

<p align="center"><sub>Part of <a href="../../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
