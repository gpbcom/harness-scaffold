🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📖 [T11 Documentation](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T11-02 Documentation site published at each release

# 📌 REQ-T11-02 Documentation site published at each release

**Status:** ✅ specified

## 🗣️ Statement

Harness-Scaffold must publish its documentation as a MkDocs Material site on GitHub Pages at each release ([D18](../../../06-decisions/distribution/d18-mkdocs-material-site.md)), built from the Markdown of `docs/` and configured by `mkdocs.yml`, with a navigation, a search, and a build that fails on a broken link.

## 💭 Why

The manual and the technical documentation are Markdown in `docs/`, readable on GitHub and as a site ([D18](../../../06-decisions/distribution/d18-mkdocs-material-site.md)). The site is built by the release pipeline ([REQ-T10-07](../../../03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)) so that it always matches the released version.

## ☑️ Acceptance criteria

1. Given `mkdocs.yml`, when `mkdocs build --strict` runs, then it succeeds, with no warning, no missing page and no broken internal link.
2. Given the site, when it is opened, then it has a navigation with the user manual, the technical documentation, the guides, the benchmark of [REQ-T11-10](req-t11-10-the-published-benchmark.md) and the demo of [REQ-T11-09](req-t11-09-a-promotional-screencast-rendered-from-a-script.md), a search box, and the logo (the owner's, kept on 2026-12-28, [D23](../../../06-decisions/distribution/d23-logo-provided-by-the-owner.md)).
3. Given a release tag, when the release pipeline runs, then it builds the site and publishes it on GitHub Pages, and the manual page of the release opens at its public address.
4. Given a dry run or a branch that is not a release, when the pipeline runs, then the site is built and not published.
5. Given the site, when it is built, then it shows the version it documents, and the latest release replaces the one before it (older versions are not kept).
6. Given the content of `docs/specs/`, when the site is built, then the specifications of the tool are in the technical part or are left out (left out until the owner decides), and no page of the site is generated from a file that holds a credential ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
7. Given the Mermaid diagrams of the pages, when the site is built, then they are rendered, not shown as text.
8. Given the P0 skeleton, when the site is built, then it has an empty page and passes the same command.

## 📊 Measure

`mkdocs build --strict` passes: 0 warnings. Pages not reachable from the navigation: 0. Time from the tag to the published site is recorded (no target).

## 🚦 Priority

Must: the skeleton in P0, the publication in P9.

## 🔗 Capabilities served

[T11 Documentation](../../../03-technical/t11-documentation/README.md) is the capability. It serves every capability by publishing its manual chapter, and is published by [T10 Distribution](../../../03-technical/t10-distribution/README.md)'s pipeline.

## 🧪 Tests

- `mkdocs build --strict` in CI on every pull request that changes `docs/` or `mkdocs.yml`.
- A link check over the built site.
- The release dry run of [REQ-T10-07](../../../03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md), and a publication on a test tag to a test Pages target (T9.10).

## ❓ Open questions

None.

---

⬅️ [REQ-T11-01 README in the shape of the source project's](req-t11-01-readme-in-the-shape-of-simpleerp-s.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T11-03 User manual](req-t11-03-user-manual.md)
