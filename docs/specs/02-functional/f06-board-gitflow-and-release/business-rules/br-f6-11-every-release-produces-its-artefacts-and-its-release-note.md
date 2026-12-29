🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F6-11 Every release produces its artefacts and its release note

# 📏 BR-F6-11 Every release produces its artefacts and its release note

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A release produces every artefact it names and its release note, or nothing: each artefact is built at the release's
version from the release branch, and checksummed, before any pull request, merge or tag; the release note is written
from the tickets and the changes it contains and names each artefact with its checksum and where it is published; and
a published artefact is never replaced, so a release run again publishes only what is missing.

## 💭 Why

The owner asked on 2026-12-29 that a release produce an artefact (a package, a container image, and so on) and a
release note ([D62](../../../06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md)). A release whose
tag exists without its artefacts, or whose artefacts were built from another commit or at another version, cannot be
trusted. [BR-F6-03](br-f6-03-a-release-reaches-the-main-branch-by-itself.md) already stops a release on a failing
suite before any tag; a failed build is the same failure. Package indexes refuse a version published twice, so a
re-run that publishes again would fail or, worse, publish other bytes under the same version.

## 🔎 Examples

| Case | Result |
|---|---|
| A project that declares no artefact | The release note and the tag, as today; the note says no artefact was built |
| A definition with `artefacts: none` | The same, for that release |
| The Python package and the binaries, every build passes | Both built at the version, checksummed, attached to the host's release; the note lists each file, its SHA-256 and its address |
| The image build fails | Nothing written on the release branch, no pull request, no tag; the failing step and its log are printed |
| A package whose manifest still says `0.9.0` for release `1.0.0` | The pack writes `1.0.0` first; a built file at another version is refused |
| An artefact with `publish-to: pypi` | Published to that index after the tag, with the host's secret named by its `credential-key` |
| An artefact with no `publish-to` | Attached to the host's release only, published nowhere else |
| The index publication fails after the tag | The tag stays; the release is reported incomplete, and the command run again publishes that artefact only |
| The same version is already on the index with the same checksum | Counted as published, nothing sent |
| The same version is already on the index with another checksum | Refused, left to a person, never overwritten |
| Plain Git | The artefacts are built locally into `release.artefacts-dir`, the note written, and the publication listed as not done |

## 📍 Applies to

- [📝 UC-F6-11](../use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md)
- [📝 UC-F6-06](../use-cases/uc-f6-06-release-a-version.md)
- [🗃️ E-F6-03](../data/e-f6-03-release.md)
- [🗃️ E-F6-05](../data/e-f6-05-release-definition.md)
- [🔀 FL-F6-03](../flows/fl-f6-03-from-a-reached-step-to-a-published-release.md)
- [📌 REQ-T02-07](../../../03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md)

## 🚧 Exceptions

A person may publish an artefact by hand after a failure, with their own credential; the engine then counts it as
published when its checksum matches. A host with no release assets lists the artefacts in the note with where they are
published, and attaches nothing (Proposed).

## 🎛️ Configurable

Which artefacts a project declares, what builds each and where it is published: `release.artefacts` (Proposed).
Publication outside the host's release is off for an artefact until its `publish-to` names a target. The rule itself,
build before tag and never replace, is not configurable.

## ❓ Open questions

None.

---

⬅️ [BR-F6-10 A release is optional, and reached when its step is reached](br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md) · ⬆️ [Up](README.md)
