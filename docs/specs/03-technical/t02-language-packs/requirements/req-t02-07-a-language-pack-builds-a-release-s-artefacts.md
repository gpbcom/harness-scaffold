🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🧩 [T2 Language packs](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T02-07 A language pack builds a release's artefacts

# 📌 REQ-T02-07 A language pack builds a release's artefacts

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Each language pack must say how to write a release's version into its manifests and how to build and publish its
language's package, and the engine must build the other kinds of artefact (a container image, a binary, an archive)
from the project's settings, all as neutral steps that the Git host adapter renders into the release workflow, so that
every artefact of a release is built at its version, checksummed and published the same way whatever the language.

## 💭 Why

A release produces its artefacts and its release note ([BR-F6-11](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md),
[D62](../../../06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md)). The engine knows no language
([REQ-T02-01](req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)): how a Python project sets its
version and builds a wheel, or a TypeScript one packs a tarball, is the pack's to say, as its checks and CI steps are
([I-T02-01](../interfaces/i-t02-01-language-pack-interface.md)). An image, a binary or an archive is no language's, so
it comes from the project's settings. The engine's own channels ([T10](../../t10-distribution/README.md)) are built by
its own pipeline and stay out of this requirement.

## ☑️ Acceptance criteria

1. Given the pack interface, when it is read, then it has two optional operations with empty defaults, so that its
   version and the packs already written do not change (Proposed names): `release_version(version, folders)`, the
   commands that write the version into the pack's manifests, and `release_artefacts(config)`, the package artefacts
   of the pack, each with its build command, the files it makes (by pattern) and its publish command.
2. Given the Python pack, when a release `1.2.0` is built, then it writes the version with `uv version 1.2.0`, builds
   the source and binary distributions with `uv build` into `dist/`, and publishes them with `uv publish` to the index
   the artefact names ([uv: building and publishing a package](https://docs.astral.sh/uv/guides/package/)).
3. Given the TypeScript pack, when a release `1.2.0` is built, then it writes the version with
   `pnpm version 1.2.0 --no-git-tag-version` in each package of the artefact, packs it with `pnpm pack`, and publishes
   it with `pnpm publish` to the registry the artefact names ([pnpm version](https://pnpm.io/cli/version),
   [pnpm pack](https://pnpm.io/cli/pack), [pnpm publish](https://pnpm.io/cli/publish)).
4. Given the generic pack ([REQ-T02-06](req-t02-06-a-generic-language-pack.md)), when a release is built, then its
   version, build and publish commands are those its `harness.yaml` entry gives, and with none it builds no package.
5. Given an artefact of kind `image` in `release.artefacts` (its `dockerfile`, `context`, `image` and `registry`), when
   the release is built, then the engine builds it with `docker buildx build`, tags it `<image>:<version>` and pushes it
   to the registry after the tag ([Docker: buildx build](https://docs.docker.com/reference/cli/docker/buildx/build/)).
6. Given an artefact of kind `archive` (its `paths`) or `binary` (its `command` and its `outputs`), when the release is
   built, then the engine makes a `.tar.gz` and a `.zip` of the paths, or runs the project's command and takes its
   outputs, each named with the version.
7. Given every artefact built, when its files exist, then each has its SHA-256 checksum recorded, and a file whose name
   or metadata gives another version than the release's is refused.
8. Given the neutral steps of every artefact, when the Git host adapter renders the release workflow, then they appear
   in order: the version, the builds, the checksums, then after the tag the host's release with the files attached
   ([GitHub release assets](https://docs.github.com/en/rest/releases/assets), [GitLab release links](https://docs.gitlab.com/user/project/releases/release_fields/),
   [Bitbucket Downloads](https://support.atlassian.com/bitbucket-cloud/docs/deploy-build-artifacts-to-bitbucket-downloads/)),
   then each publication, the secret of each read from the host by its `credential-key`
   ([REQ-T03-06](../../t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)).
9. Given an artefact already on its index or registry at the release's version, when the publication runs again, then
   it is skipped when its checksum matches and refused when it differs, never overwritten.
10. Given a project that declares no artefact, when the release workflow is rendered, then it is byte for byte the one
    rendered today ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Artefacts of a sample release built at another version than the release's: 0. Release workflows of a project with no
artefact that differ from today's: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md),
[T3 Git host adapters](../../t03-git-host-adapters/README.md).

## 🧪 Tests

The contract suite of `tests/contract/` checks the two operations of every registered pack, their defaults and their
models. A sample Python project and a sample TypeScript one are built at `1.2.0` into a temporary folder, and their
files' versions read back; a local registry and a local index stand in for the publications, the second run skipping
and a changed file refused. An image and an archive are built from a sample project where Docker is installed. The
rendered release workflow of each host passes its syntax check. On Windows, macOS and Linux, the image on Linux only.

## ❓ Open questions

None.

---

⬅️ [REQ-T02-06 A generic language pack](req-t02-06-a-generic-language-pack.md) · ⬆️ [Up](README.md)
