🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D62 Optional releases defined in the roadmap

# 📜 D62 Optional releases defined in the roadmap

**Status:** ✅ decided by the owner on 2026-12-29

## 🗺️ Context

A project releases a version when a person starts it: `hscaffold release [<version>]` runs every suite, writes the
changelog, the release notes and the test reports on a release branch, then merges, tags and publishes the host's
release with the notes ([UC-F6-06](../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md),
[BR-F6-03](../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md)).
The roadmap does not say which step leads to which release, and the release produces no artefact: no package for the
language's index, no container image, no binary, no archive. The host's release holds the notes only
([I-T03-01](../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md),
`create_release(tag, notes)`).

On 2026-12-29 the owner asked that a project may optionally define its releases in the roadmap of its specifications,
each reached when a given step is reached, and that a release produce its artefact (a package, a Docker image, and so
on) and a release note.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **Releases defined in the roadmap, each reached when every ticket of its step is merged, proposed to the person, then built, noted and published through the release flow of F6** | The plan of releases sits beside the plan of work, the engine knows when a release is due and what to build, and the person still starts every release. The language packs and the Git host adapters each gain optional operations |
| Releases defined in `harness.yaml` | One configuration file, but the releases leave the specifications the roadmap is read from, and a product owner who writes the roadmap does not write the configuration |
| A reached release starts by itself | No step for the person, but a release publishes what cannot be taken back, and starting one is a person's action ([REQ-T08-04](../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)) |
| Keep releases by hand, and add artefacts only | Smallest change, but the roadmap still says nothing of releases, which the owner asked for |

## 🔑 Choice

A project may define none, one or several releases in its roadmap. Each release is reached when its step is reached,
and the release flow of [F6](../../02-functional/f06-board-gitflow-and-release/README.md) then builds its artefacts and
writes its release note, once the person starts it.

- **Where (Proposed).** One table of the page `docs/specs/00-vision/roadmap/releases.md`, beside the phase pages: one
  row per release, with its version, its name, the step that reaches it and the artefacts it produces
  ([E-F6-05](../../02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md),
  [UC-F6-10](../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md)).
  The version is the release's key, so that no new kind of ID is needed.
- **The step (Proposed).** A phase done, an epic done, or a list of tickets, each reached once every one of its
  tickets is merged on the development branch. A milestone of the project-management tool is a phase
  ([UC-F6-01](../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)),
  so it is written as its phase. These three kinds are read from the roadmap's own IDs and from the one definition of
  done, and need no tool ([BR-F6-10](../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md)).
- **Reached is proposed, never started (Proposed).** The engine shows a reached release in the report, the board view
  and `hscaffold release --list`, and the person starts it ([UC-F6-11](../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md)).
  Nothing is merged, tagged or published by the engine on its own.
- **The artefacts.** Each language pack writes the version into its manifests and builds and publishes its package; the
  engine builds a container image, a binary or an archive from the project's settings, in `release.artefacts` of
  `harness.yaml` (Proposed); all are built at the version and checksummed before the tag, attached to the host's
  release after it, and published to an index or registry only where an artefact names one
  ([REQ-T02-07](../../03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md),
  [BR-F6-11](../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)).
- **The release note.** Written from the tickets and the changes the release contains, as today, and naming each
  artefact with its checksum and where it is published.
- **Without a definition**, a project keeps today's behaviour, and a release by hand stays possible beside the defined
  ones ([D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 🖋️ Decided by

The owner, on 2026-12-29: releases optional, defined in the roadmap of the specifications, each reached at a step, each
producing its artefacts and a release note. Where they are written, the kinds of step, the start left to the person and
the publication opt-in per artefact are proposed by Claude (Proposed), as the most conservative reading.

## 🌱 Consequences

- [📝 UC-F6-10](../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md),
  [📝 UC-F6-11](../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md),
  [📏 BR-F6-10](../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md),
  [📏 BR-F6-11](../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md),
  [🗃️ E-F6-05](../../02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md),
  [🔀 FL-F6-03](../../02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md)
  and [📌 REQ-T02-07](../../03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md)
  specify it.
- The language pack interface gains two optional operations, and the Git host adapter interface an optional way to
  attach files to the host's release, each with a default, so that no pack or adapter already written breaks
  ([I-T02-01](../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md),
  [I-T03-01](../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)).
- The release record gains the definition it made and its artefacts ([E-F6-03](../../02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md)).
- This repository's own 1.0.0 is published by the last ticket of P9 through [UC-F6-06](../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md)
  ([D65](../distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)); its own channels stay those
  of [T10](../../03-technical/t10-distribution/README.md), which its one pipeline builds.
- It rules out a release that starts by itself, a release tagged without the artefacts it names, and an artefact
  published twice under one version.

## 🔗 Related

[D17 Install channels](../distribution/d17-install-channels.md), [D3 Language packs](d3-language-packs.md),
[D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md),
[D63 The bootstrap harness's improvements become the engine's](../technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md),
[F6 Board, GitFlow and release](../../02-functional/f06-board-gitflow-and-release/README.md)

---

⬅️ [D61 Extensible at every level: team-owned files, layered packs, company and personal levels](d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) · ⬆️ [Up](README.md) · ➡️ [D68 Every command in the catalogue, and specifications that follow the code](d68-every-command-in-the-catalogue-and-specifications-that-follow-the-code.md)
