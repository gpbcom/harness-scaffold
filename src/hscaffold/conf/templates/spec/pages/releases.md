# {{icon:template}} Releases template

**Status:** {{badge:done:specified}}

The releases page lists the releases planned on the roadmap, one row each. Copy this file to
`00-vision/roadmap/releases.md`, the path `release.definitions-file` names, and add a row only for a release the
person asks for. A project with no release needs no such page.

## {{icon:fields}} Fields

| Version | Name | Reached when | Artefacts |
| --- | --- | --- | --- |

## {{icon:format}} Format and validation

- **Version:** `x.y.z` of Semantic Versioning, used once in the page, and never changed once its tag exists.
- **Name:** short, the title of the release notes.
- **Reached when:** one kind of step of the roadmap: a phase, an epic or a list of tickets, each written as a plain ID
  or a link to its page. A step is never used by two rows.
- **Artefacts:** names declared in `release.artefacts` of `harness.yaml`, `all` (the default when empty) or `none` for
  the release notes and the tag only.

Rows are sorted by version. The state of a release is never written: it is worked out from the roadmap, the development
branch and the tags.
