# 🎫 T9.07: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- One tag starts one pipeline that builds, verifies and publishes every channel ([REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md), [D17](../../specs/06-decisions/distribution/d17-install-channels.md), [TICKET.md](TICKET.md) criteria 1 to 8).
- Nothing is published before verification, a failure publishes nothing, and PyPI and the release come first ([TICKET.md](TICKET.md) criteria 2, 3 and 5).
- A second run on the same tag publishes nothing twice ([TICKET.md](TICKET.md) criterion 6).
- Credentials come from the secret store and no log prints one ([REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- No release artefact without a checksum, NFR-SEC-09 ([security](../../specs/05-non-functional/security.md)).
- No platform signing while [Q4](../../specs/07-questions/q4-code-signing-of-the-binaries.md) is open.
- The packaging workflows and scripts of T9.01 to T9.06 already exist, and the plan changes them as little as possible ([PLAN.md](PLAN.md)).
- No invented address for a destination repository (TKT-8).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the pipeline builds | Call the existing packaging workflows | Repeat their steps in one file | Small edits to three workflows, and some archives are rebuilt |
| [📜 D2](#d2) | Order of publishing | One chain after all verification | Publish the channels side by side | A slower publish, and a failure stops the later channels |
| [📜 D3](#d3) | Who publishes to PyPI | A job of the release workflow | The called PyPI workflow | PyPI's trusted publisher must be set to the new file |
| [📜 D4](#d4) | What publishes | A release tag equal to the project version | Any `v*` tag | A version bump must land before the tag |
| [📜 D5](#d5) | Re-running | Each channel skips what is there | Overwrite on each run | An existing wrong asset is kept |
| [📜 D6](#d6) | What is verified on clean machines | Release archives through the install scripts | Each published artefact on each system | Formula and manifests are proven on rebuilt archives |
| [📜 D7](#d7) | Where the logic lives | Standard-library scripts in the packaging folder | Shell inside the YAML | Three more scripts and their tests |
| [📜 D8](#d8) | Destinations not decided | Skip and report `not-configured` | Fail the run | A release can finish without three channels |
| [📜 D9](#d9) | How the push authenticates | HTTP header | Token in the clone URL | The base64 form is not masked yet |
| [📜 D10](#d10) | Where the install scripts are served | From the repository at the tag | Attached to the release | A longer install address |
| [📜 D11](#d11) | How failures are named | The run's jobs from the GitHub API | The results of the `needs` context | One more API call and `actions: read` |

## <a id="d1"></a>📜 D1: How the pipeline builds

**Chosen:** call the existing workflows, with the smallest change that makes them callable · **Where:** [`.github/workflows/release.yml:48-81`](../../../.github/workflows/release.yml#L48-L81) · **Source:** plan (K12, K13)

| Option | For | Against |
| --- | --- | --- |
| ✅ Call the workflows | One definition of each build, already tested. Only a trigger and one input change ([`.github/workflows/package-pypi.yml:61`](../../../.github/workflows/package-pypi.yml#L61)) | The Homebrew and winget workflows rebuild archives of their own |
| Repeat their steps in [`.github/workflows/release.yml`](../../../.github/workflows/release.yml) | One run could prove the very archives it publishes | Two copies of each build to keep in step, against the single-definition rule of [`AGENT.md`](../../../AGENT.md) |

**Trade-off:** the formula and manifests are verified on archives rebuilt from the same commit, not on the release's own.

**Revisit when:** rebuilt and released archives are seen to differ, or the run time of the rebuilds matters.

## <a id="d2"></a>📜 D2: Order of publishing

**Chosen:** PyPI, GitHub release, tap, winget, Scoop, each needing the one before, after all verification · **Where:** [`.github/workflows/release.yml:204-253`](../../../.github/workflows/release.yml#L204-L253) · **Source:** plan, from criterion 5

| Option | For | Against |
| --- | --- | --- |
| ✅ One chain | A channel never gets a release the earlier ones did not reach. Matches the Proposed order | Slower, and one failed channel leaves the later ones unpublished until a re-run |
| Side by side after verification | Faster, one failure does not hold the others | No fixed order, against criterion 5 |

**Trade-off:** speed for a predictable state after a failure, which a re-run completes (D5).

**Revisit when:** REQ-T10-07's Proposed order is changed or dropped.

## <a id="d3"></a>📜 D3: Who publishes to PyPI

**Chosen:** the `publish-pypi` job of the release workflow · **Where:** [`.github/workflows/release.yml:204-246`](../../../.github/workflows/release.yml#L204-L246) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Own job | Publishes only after every verification, and uploads the very artefact that was summed | The trusted publisher on PyPI must name the new file and the `pypi` environment |
| [`.github/workflows/package-pypi.yml`](../../../.github/workflows/package-pypi.yml) with `publish` | The publishing steps already exist there | It would publish before the other channels are verified, and a second call would clash on the `pypi-dist` artefact |

**Trade-off:** a setting the maintainer must make on PyPI, and the upload steps exist in two workflows.

**Revisit when:** PyPI allows a trusted publisher to name a called workflow and the order no longer matters.

## <a id="d4"></a>📜 D4: What makes a run publish

**Chosen:** a tag `v<x.y.z>` equal to `[project].version`, from a push or a manual run that is not dry. A manual run is dry by default · **Where:** [`packaging/release/plan.py:97-103`](../../../packaging/release/plan.py#L97-L103) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact release tag, matching version | Matches UC-F6-06 and criterion 4. A wrong version fails early ([`packaging/release/plan.py:91-93`](../../../packaging/release/plan.py#L91-L93)) | The version must be bumped before tagging |
| Any `v*` tag publishes | Simpler rule | A test tag would publish, and criterion 4 asks that a non-release tag publishes nothing |

**Trade-off:** pre-release tags can never publish.

**Revisit when:** pre-releases are wanted on a channel.

## <a id="d5"></a>📜 D5: Making a re-run harmless

**Chosen:** each channel asks what is there and adds only what is missing · **Where:** [`.github/workflows/release.yml:232-294`](../../../.github/workflows/release.yml#L232-L294), [`packaging/release/push.sh:49-54`](../../../packaging/release/push.sh#L49-L54) · **Source:** plan, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Add only the missing | Completes a half release and also a release that [`.github/workflows/automerge.yml`](../../../.github/workflows/automerge.yml) created already | An asset already attached is never replaced, even if wrong |
| Upload every asset again, replacing | Always ends with the files of the latest run | Replaces published files whose checksums people may already hold |

**Trade-off:** a bad asset is removed by hand.

**Revisit when:** a release has to be repaired often.

## <a id="d6"></a>📜 D6: What is verified on clean machines

**Chosen:** the release's archives, installed by the install scripts from a local server, on three systems. The other channels are proven by their own workflows · **Where:** [`.github/workflows/release.yml:84-154`](../../../.github/workflows/release.yml#L84-L154) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Archives plus channel workflows | The released bytes are installed before publishing, and existing checks are reused | Homebrew, winget and Scoop are checked on rebuilt archives |
| Install every channel's published artefact on each system | Proves exactly what users get | A published formula or package does not exist before publishing, which criterion 2 puts after verification |

**Trade-off:** verification is split across workflows, and nothing checks the Windows form of the local server yet (see the follow-ups in [EXPLAIN.md](EXPLAIN.md)).

**Revisit when:** the first dry run shows a gap, or [T9.12](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25) adds smoke tests of installs.

## <a id="d7"></a>📜 D7: Where the pipeline's logic lives

**Chosen:** small standard-library scripts in the packaging folder · **Where:** [`packaging/release/plan.py:14`](../../../packaging/release/plan.py#L14), [`packaging/release/assets.py:12`](../../../packaging/release/assets.py#L12), [`packaging/release/summary.py:13`](../../../packaging/release/summary.py#L13) · **Source:** plan (K01 to K04)

| Option | For | Against |
| --- | --- | --- |
| ✅ Scripts run by path with `uv run --no-project python` | Each is tested from a child process without GitHub. Follows the other scripts of the packaging folder | More files than inline shell |
| Shell inside the workflow | Fewer files | Only the YAML's text could be tested, not the decisions |
| A module of the engine in `src/hscaffold/` | The engine's conventions would check it | It is pipeline code, not part of the installed product, and would need a Typer command |

**Trade-off:** these scripts follow the packaging folder's style, not the engine's layers.

**Revisit when:** the engine itself releases other projects (UC-F6-06).

## <a id="d8"></a>📜 D8: Destinations that are not decided

**Chosen:** publish to the tap, winget and Scoop only when the repository variable and token are set, else report `not-configured` · **Where:** [`packaging/release/push.sh:22-27`](../../../packaging/release/push.sh#L22-L27) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Skip and report | Invents no address (TKT-8) and lets PyPI and the release go out | A run can succeed with three channels unpublished |
| Fail the run | A missing setting is noticed at once | No release is possible until all three repositories are decided |

**Trade-off:** the maintainer must read the summary.

**Revisit when:** the destinations are decided and become required.

## <a id="d9"></a>📜 D9: How the push authenticates

**Chosen:** a git `http.extraheader` · **Where:** [`packaging/release/push.sh:38-44`](../../../packaging/release/push.sh#L38-L44) · **Source:** plan (K11)

| Option | For | Against |
| --- | --- | --- |
| ✅ Header | The token is in no URL, stored remote or printed line | The base64 value is not masked by GitHub yet |
| Token in the clone URL | One line | A git error can print the URL, against REQ-T08-03 |

**Trade-off:** register the mask as the follow-up says.

**Revisit when:** a short-lived app token or a deploy key replaces the personal token.

## <a id="d10"></a>📜 D10: Where the install scripts are served from

**Chosen:** the repository at the tag · **Where:** [`packaging/release/summary.py:156`](../../../packaging/release/summary.py#L156) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Repository at the tag | Every attached file keeps a checksum, and [`packaging/checksums/sums.py`](../../../packaging/checksums/sums.py) stays unchanged | A longer address, outside the release page |
| Attach them to the release | The usual place to find them | [`packaging/checksums/sums.py`](../../../packaging/checksums/sums.py) refuses such files, and NFR-SEC-09 wants no artefact without a checksum |

**Trade-off:** the scripts are not covered by `SHA256SUMS`.

**Revisit when:** the checksum script accepts scripts.

## <a id="d11"></a>📜 D11: How failures are named

**Chosen:** the summary job reads the run's jobs and steps from the GitHub API · **Where:** [`.github/workflows/release.yml:406-411`](../../../.github/workflows/release.yml#L406-L411), [`packaging/release/summary.py:210`](../../../packaging/release/summary.py#L210) · **Source:** plan (K13)

| Option | For | Against |
| --- | --- | --- |
| ✅ GitHub API | Names the failed step and, through the matrix job name, the system, as criterion 3 asks | Needs `actions: read` and a call that can fail |
| The `needs` context only | Already passed for the channel states | Gives a result per job, with no step or matrix system |

**Trade-off:** the summary depends on the API being reachable.

**Revisit when:** GitHub exposes step results in the context.

## 🧐 Assumptions behind the choices

- [Q4](../../specs/07-questions/q4-code-signing-of-the-binaries.md) is open, so there is no signing step: supports [D1](#d1).
- The publishing order is Proposed and followed as written: supports [D2](#d2).
- The smallest change that makes the packaging workflows callable is part of this ticket: supports [D1](#d1).
- PyPI is published from the release workflow after verification: supports [D3](#d3).
- A release tag is `v<x.y.z>` equal to the project version, and anything else is a dry run: supports [D4](#d4).
- The verification is split across the channel workflows: supports [D6](#d6).
- No destination address is invented: supports [D8](#d8).
- The install scripts are served from the repository at the tag: supports [D10](#d10).
