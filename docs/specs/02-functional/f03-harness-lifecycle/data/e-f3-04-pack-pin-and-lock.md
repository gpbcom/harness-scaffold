🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F3-04 Pack pin and lock

# 🗃️ E-F3-04 Pack pin and lock

**Status:** ✅ specified

## 🧭 Purpose

A pin names one pack or one model catalogue a project uses, at one version. The lock file holds every pin with its source, signature and hash, so that two machines install the same bytes and a rollback is the previous pin ([D43](../../../06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [REQ-T01-07](../../../03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)).

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `kind` | enum | yes | `workflow`, `agent`, `rule`, `language`, `catalogue`, `skill`, `hook`, `mcp-server` ([REQ-T01-12](../../../03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md)) or `company` ([REQ-T01-13](../../../03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md)) | `workflow` |
| `name` | string | yes | The pack's name, kebab-case | `default` |
| `source` | string | yes | A Git URL, a registry name, or `engine` for a pack shipped with the engine | `https://example.org/team/rules-pack` |
| `version` | string | yes | An exact version, never "latest" | `1.2.0` |
| `engine` | string | yes | The range of engines it runs on | `>=0.4,<0.6` |
| `signature` | string | yes | The signature checked at install, or `unsigned` when the person trusted the source by name | `ed25519:...` |
| `hash` | string | yes | `sha256` of the pack's files, as they are in the store | `sha256:ab12...` |
| `previous` | string | no | The version it replaced, for the rollback | `1.1.0` |
| `base` | string | no | For a pack that extends another, the base and the version it was merged with ([REQ-T06-26](../../../03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md)) | `default@1.4.0` |
| `licence` | string | no | The licence the pack states, or `not stated` ([REQ-T01-11](../../../03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md)) | `Apache-2.0` |
| `index` | string | no | The pack index and its tag the name was resolved through, when it was | `https://example.org/packs-index@2026.12` |

## 🧬 Relations

- Pinned in `harness.yaml` (`orchestrator.workflow`, `catalogues`, `packs`, `rules.packs`) and recorded here.
- The files a pack generates are in the manifest ([E-F3-01](e-f3-01-manifest-of-managed-files.md)), each with the pack's version and hash.
- Written by [UC-F3-08](../use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md) and [UC-F3-09](../use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md).

## ♻️ Lifecycle

| State | Meaning | Moved by |
| --- | --- | --- |
| Pinned | The pack is installed at a version | `hscaffold pack add` |
| Updated | A newer version replaced it, the previous one kept | `hscaffold workflow update` |
| Rolled back | The previous pin is in force again | `hscaffold workflow update --rollback` |
| Removed | The pack and its pin are gone | `hscaffold pack remove` |

Each move follows a preview and the person's confirmation ([BR-F3-08](../business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).

## 📍 Where it is stored

The lock file at the project root (Proposed: `hscaffold.lock`), committed with the project, and one in the user's folder for the global scope (Proposed: `~/.hscaffold/hscaffold.lock`). The packs fetched from a source are in the pack store (Proposed: `.hscaffold/packs/`). The packs the team writes are in the project's own packs folders, such as `.hscaffold/workflows/` ([REQ-T06-26](../../../03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md)), and the overrides folder holds only overrides of managed files. It holds no credential.

## 🛂 Format and validation

YAML, written with sorted keys, UTF-8, `\n` line endings. The engine validates it when it reads it: an unknown kind, a missing hash, a version that is a range, or a hash that does not match the store makes the commands refuse it, name the pack and the field, and write nothing.

## 🔗 Used by

[UC-F3-08](../use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), [UC-F3-09](../use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md), [UC-F3-01](../use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-05](../use-cases/uc-f3-05-diagnose-an-installation.md).

## ❓ Open questions

None.

---

⬅️ [E-F3-03 Installation scope](e-f3-03-installation-scope.md) · ⬆️ [Up](README.md)
