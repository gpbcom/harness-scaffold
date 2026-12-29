🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F6-05 Release definition

# 🗃️ E-F6-05 Release definition

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A release definition is one planned release of a project's roadmap: its version, the step of the roadmap that reaches
it, and the artefacts it produces. A project defines none, one or several
([D62](../../../06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md),
[BR-F6-10](../business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md)). The engine reads
the definitions to tell the person when a release is reached, and the release flow reads the one it makes
([UC-F6-11](../use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md)).

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `version` | string | yes | `x.y.z` of [Semantic Versioning](https://semver.org/), unique in the page; its key, never changed once the tag exists | `1.0.0` |
| `name` | string | yes | Short, the title of the release notes | `First public release` |
| `reached-when` | step | yes | One kind of step and its references: a phase (`P2`), an epic (`E3.1`), or a list of tickets (`T2.04, T2.05`), each an ID of the roadmap. A milestone of the project-management tool is a phase ([UC-F6-01](../use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)), so it is written as its phase (Proposed) | `P9` |
| `artefacts` | list | no | Names of `release.artefacts` in `harness.yaml`, `all` (the default when empty) or `none` for the notes and the tag only ([BR-F6-11](../business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)) | `pypi-package, binaries` |
| `state` | see Lifecycle | derived | Never written in the page: computed from the roadmap, the development branch and the tags | `reached` |

The artefacts it names are declared once for the project, in `release.artefacts` of `harness.yaml` (Proposed key,
[I-T01-02](../../../03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)): each with a `name`, a
`kind` (`package`, `image`, `binary` or `archive`), what builds it (a language pack and its folder for a package, the
project's settings for the other kinds), where it is published (`publish-to`, none by default) and the `credential-key`
of the secret that publication needs, which names a secret of the host and never holds one
([REQ-T02-07](../../../03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md)).

## 🧬 Relations

- Its step names phases, epics or tickets of the roadmap's phase pages and ticket graph
  ([E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md), [E-F6-01](e-f6-01-board-item.md)).
- Once made, it is the `definition` of one release record ([E-F6-03](e-f6-03-release.md)), with the same version and
  tag.
- Its artefacts are built by the language packs and the project's settings
  ([I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)).

## ♻️ Lifecycle

| State | Means | Moved by |
| --- | --- | --- |
| `pending` | A ticket of its step is not merged on the development branch yet | A merge of the last one |
| `reached` | Every ticket of its step is merged, and its tag does not exist | The person starting it ([UC-F6-11](../use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md)) |
| `releasing` | A release with its version is running on the host ([E-F6-03](e-f6-03-release.md) from `requested` to `returned`) | The release ending |
| `failed` | Its last release run failed before the tag: nothing published | A new run |
| `released` | The tag `v<version>` exists. Terminal | None |

A ticket whose issue was closed without anything merged does not hold its step. A ticket reopened after the release
changes nothing: a released definition stays released.

## 📍 Where it is stored

In the project's specifications, beside the roadmap's phase pages: one table of the page
`docs/specs/00-vision/roadmap/releases.md` (Proposed path, `release.definitions-file`), one row per release, sorted by
version. The page is optional: a project without it defines no release. The state is never stored.

## 🛂 Format and validation

A Markdown table with the columns `Version`, `Name`, `Reached when` and `Artefacts`, read as the phase pages are, its
IDs written as plain IDs or links to their pages. `hscaffold spec check` and `hscaffold release --list` (Proposed)
refuse, naming the row: a version that is not `x.y.z`, used twice, or out of order; a step that mixes kinds or names an
ID the roadmap does not hold; two rows on the same step; an artefact name `harness.yaml` does not declare; and a row
not `released` whose version is at or below the last tag. A refused page defines no release until it is fixed, and the
error says so; the rest of the engine works on.

## 🔗 Used by

[UC-F6-10](../use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md), [UC-F6-11](../use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md),
[UC-F6-06](../use-cases/uc-f6-06-release-a-version.md), [FL-F6-03](../flows/fl-f6-03-from-a-reached-step-to-a-published-release.md).

## ❓ Open questions

None.

---

⬅️ [E-F6-04 Pull request watch](e-f6-04-pull-request-watch.md) · ⬆️ [Up](README.md)
