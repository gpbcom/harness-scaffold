🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📄 [T7 Templates and managed files](../README.md) › 🔌 [Interfaces](README.md) › 🔌 I-T07-01 Template and override layout

# 🔌 I-T07-01 Template and override layout

**Status:** ✅ specified

**Built:** ⬜ not yet: `specs.templates`.

## 🧭 Purpose

The interface says how templates and overrides are laid out and how the engine turns them into the files of a scope: render, merge the overrides, compare with the manifest, write. It is implemented once, in `src/hscaffold/engine/managed/`; the packs and the adapters supply templates and file lists to it ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)). The names are Proposed, except what T7 and [D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md) state: templates, a manifest with hashes, an overrides folder, a drift check.

## 🕹️ Operations

| Operation | Inputs | Output | Errors |
| --- | --- | --- | --- |
| `render(template, config)` | A template id and the validated `harness.yaml` | The text of the file, its template id and version | `SETemplateVariableMissing`, `SETemplateNotFound` |
| `plan(scope, files, config)` | A scope, the `FileSpec` list of the adapters and packs, the configuration | A `ChangeSet`: for each file `create`, `change`, `remove`, `unchanged`, `drifted`, `missing`, `outdated`; the orphan overrides | `SEManifestInvalid`, `SEOverrideInvalid`, `SEPathOutsideRoot` |
| `apply(changeset, confirmed)` | A change set, the paths the person confirmed | The files written and the manifest | `SEWriteFailed` |
| `read_manifest(scope)` | A scope | The manifest ([E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)), or none | `SEManifestInvalid` |
| `check_drift(scope)` | A scope | The files drifted, missing and outdated; writes nothing | `SEManifestInvalid` |
| `hash(text)` | A text | `sha256:` and the hash of the text normalised as in [REQ-T07-05](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md) | none |
| `merge_override(generated, override)` | The generated text and the override ([E-F3-02](../../../02-functional/f03-harness-lifecycle/data/e-f3-02-override.md)) | The merged text | `SEOverrideInvalid` |
| `remove(scope)` | A scope | The files of the manifest removed, the overrides folder kept | `SEPathOutsideRoot` |

`plan` is the only function that decides what changes. `hscaffold upgrade`, `init`, `adopt`, the preview, `doctor` and `uninstall` all call it, so that what is shown is what is written ([REQ-T07-06](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md)).

## 🏷️ Data exchanged

- **Template**: a file of the pack or the adapter that renders it, plus its metadata: `id`, `version`, `kind`, `target` (the path it writes, which may hold variables), `scope` (the scopes it may be written to) and `repository-only` ([BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)). A shipped template is in `src/hscaffold/conf/templates/<owner>/`, where `<owner>` is the id of the pack or adapter, and its metadata is a section of `src/hscaffold/conf/app.yaml`; a third party's template is in a `templates/` folder beside its module, with its metadata in a `templates.yaml` there ([D56](../../../06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)).
- **Configuration**: the validated model of [I-T01-02](../../../03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md). Only `project`, `languages`, `git`, `project-management`, `ai-tools`, `modules`, `team`, `gui`, `specs`, `rules`, `tickets`, `orchestrator`, `board`, `release` and `qa` are visible to a template.
- **Override**: [E-F3-02](../../../02-functional/f03-harness-lifecycle/data/e-f3-02-override.md). It sits in the overrides folder at the same relative path as its target: the target `.claude/agents/planner.md` has its override at `.hscaffold/overrides/.claude/agents/planner.md`. A file replaces the generated one by default. A file that begins with the line `hscaffold-override: extend` in the comment form of its type (Proposed), which the language pack declares for its own files ([I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)) and the engine for the general formats, is appended to the generated text; for a JSON, YAML or TOML target, it is merged key by key, and lists and arrays are appended (Proposed, [REQ-T07-11](../requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md)). An override of a team-owned file is refused ([REQ-T07-10](../requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md)). An override of the neutral agent or skill source applies to every tool's file ([REQ-T05-15](../../t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md)).
- **Specification templates**: the folder named by `specs.templates` is laid out the same way, one file per page kind, and replaces the pack's template of that kind.
- **Manifest**: [E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md), at `.hscaffold/manifest.json` or `~/.hscaffold/manifest.json`.
- **ChangeSet**: the list `plan` returns, with the unified difference of each changed file.

## 🚨 Errors

| Error | Raised when | The engine reports it |
| --- | --- | --- |
| `SETemplateVariableMissing` | A template uses a variable the configuration does not hold | Names the variable and the template; nothing is written ([REQ-T07-01](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)) |
| `SETemplateNotFound` | A `FileSpec` names a template that does not exist | Names the adapter and the template; nothing is written |
| `SEOverrideInvalid` | An override leaves its folder, is not UTF-8, targets nothing, or breaks a structured target | Names the file and the problem; that file's render is skipped ([REQ-T07-03](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)) |
| `SEManifestInvalid` | A manifest has an unknown version, a path outside the root, a duplicate or a bad hash | Names the file and the field; nothing is written |
| `SEPathOutsideRoot` | A path would leave its scope's root | Refused; the command stops |
| `SEWriteFailed` | A file cannot be written | Restores what was written, removes what was created, exits non-zero and lists both ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)) |

## 🪛 Implementations

One, in `src/hscaffold/engine/managed/`. The templates are contributed by registered packs and adapters: a new third-party adapter or pack adds a `templates/` folder and a `templates.yaml` beside its module, and a shipped one adds its files to `src/hscaffold/conf/templates/<owner>/` and its section to `app.yaml`; neither needs a registration of its own. A third-party package's templates are found through the same entry point as its adapter ([I-T01-03](../../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)).

## 🔖 Versioning

Each template has its own `version`, written to the manifest, so that `plan` can tell an outdated file from a drifted one. The manifest and a third party's `templates.yaml` carry a schema version; the engine reads older ones and writes the newest, and refuses a newer one with both versions named. A change to the override syntax (the `extend` header) is a change to this interface and is announced in the changelog.

## 🧪 Tests

Contract and unit tests, on Windows, macOS and Linux: the same input renders the same bytes ([REQ-T07-01](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)); `plan` of a second run is empty; a replace and an extend override merge as stated and survive an upgrade; each state of `plan` (create, change, remove, unchanged, drifted, missing, outdated, orphan) is produced by its case; a path outside the root is refused; `apply` restores the files after a forced failure; the preview of a change set equals the tree written.

## ❓ Open questions

None.

---

⬆️ [Up](README.md)
