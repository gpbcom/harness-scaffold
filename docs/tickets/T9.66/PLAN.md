# 🎫 T9.66: The release note and the flow from a reached step to a published release

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F6-11](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md)
- [📌 REQ-T02-07](../../specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md)
- [🗃️ E-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md)
- [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations)
- [📝 UC-F6-06: Release a version](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md)
- [📏 BR-F6-11: Every release produces its artefacts and its release note](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)
- [📏 BR-F6-10: A release is optional, and reached when its step is reached](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md)
- [📏 BR-F6-03: A release reaches the main branch by itself](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md)
- [🔀 FL-F6-03: From a reached step to a published release](../../specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md)
- [🗃️ E-F6-05: Release definition](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md)
- [📜 D62: Optional releases defined in the roadmap](../../specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md)
- [Git host interface](../../technical/interfaces/git-host.md#reserved-operations)
- [GitHub adapter](../../technical/adapters/github.md#operations-reserved-to-a-person)
- [Language pack interface](../../technical/interfaces/language-pack.md#signatures)
- [Security](../../specs/05-non-functional/security.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

I planned T9.66, the release note and the flow from a reached step to a published release (UC-F6-11, BR-F6-10, BR-F6-11, FL-F6-03, E-F6-03, E-F6-05, I-T03-01, REQ-T02-07 criteria 8 to 10, D62), as 40 tasks in three groups.

- **Tests first (K01 to K19).** Every test-writer task is in wave 1.
- **Code (K20 to K37).**
  - Models: `ReleaseArtefactRecord`, the `ReleaseRecord` fields `definition` and `artefacts`, and the definition states `failed` and `releasing`.
  - Git host interface: `create_release(tag, notes, assets)` plus two optional reads, `release_assets` and `secret_exists`. None of them changes `OPERATIONS`.
  - Uploads: `GitHostClient.upload`, used by the new `release/` code of GitHub (release assets), GitLab (generic package and release links) and Bitbucket (Downloads). Plain Git returns its off degradations.
  - Under `module/board/release/`, one class per task: the build of the artefacts and the publication of each artefact (both run as an `AsyncRunnable` built by a factory), a folder-backed index, the release note and `ARTEFACTS.md`, the choice of the reached release, the summary of what will be released, and the host-job steps after the tag.
  - Rendering: a new `release/` job part per host, used only when artefacts are declared, so a project with none renders byte for byte what it renders today.
  - The `ReleaseFlow` changes come last.
- **READMEs (K38 to K40).** Written after the code. K40 also documents the new template parts in `src/hscaffold/conf/README.md`.

**Three locked READMEs make the ticket wait.** Under TKT-29 the ticket must update `src/hscaffold/module/board/README.md`, held by T9.24, `src/hscaffold/module/setup/README.md`, held by T9.44, and `src/hscaffold/conf/README.md`, held by T9.24, T9.44 and T9.54, since the ticket adds templates under `conf/`. So T9.66 cannot start until T9.24, T9.44 and T9.54 merge. I planned around every other file another ticket holds. In particular, nothing changes `conf/app.yaml` or `command/`, so T9.54's `command/README.md` is not needed.

The relayed "claim and plan T9.66" was addressed to the coordinator. I claimed nothing and wrote no file.

## 🧐 Assumptions

- UC-F6-11, FL-F6-03, BR-F6-10, BR-F6-11, E-F6-05 and REQ-T02-07 are proposed, waiting for the owner's confirmation: their "(Proposed)" items (`release.artefacts`, `release.artefacts-dir`, `ARTEFACTS.md`, the assets of `create_release`, the order of two reached releases) are built as written.
- The roadmap row does not name REQ-T02-07: its criteria 8 to 10 are taken as this ticket's, since T9.65 left the rendered release workflow and the publication to it.
- The roadmap row's paths name no release workflow template (`conf/templates/adapter/git/<host>/pipeline/release.yml`), pipeline rendering, `conf/app.yaml`, model folder, command file nor `release/definition/`: whatever the flow needs there is taken as part of the ticket, for the plan to name.
- UC-F6-11 step 2 also shows a reached release in the progress report and the board view and sends a notification. The roadmap row and its paths name none of the three, so they are left out; no ticket is named for them.
- The missing secret of an artefact is checked before the start (UC-F6-11, error flow 2), but I-T03-01 names no operation that says whether a secret exists on the host: the plan takes the most conservative way and records it.
- The roadmap does not say how the `releasing` and `failed` states are read: they are taken from the host's release runs, since E-F6-03 says the tool keeps no state of its own.
- The specifications give no place in the tree for the address of the host release that `release --list` shows for a `released` row, which T9.64 left to this ticket: it is taken from the host, with no state stored.
- UC-F6-11, FL-F6-03, BR-F6-10, BR-F6-11, E-F6-05 and REQ-T02-07 are proposed, waiting for the owner's confirmation: their "(Proposed)" items (`release.artefacts`, `release.artefacts-dir`, `ARTEFACTS.md`, the assets of `create_release`, the order of two reached releases) are built as written.
- The roadmap row does not name REQ-T02-07: its criteria 8 to 10 are taken as this ticket's, since T9.65 left the rendered release workflow and the publication to it.
- The roadmap row's paths name no release workflow template (`conf/templates/adapter/git/<host>/pipeline/release.yml`), pipeline rendering, `conf/app.yaml`, model folder, command file nor `release/definition/`: whatever the flow needs there is taken as part of the ticket, for the plan to name.
- UC-F6-11 step 2 also shows a reached release in the progress report and the board view and sends a notification. The roadmap row and its paths name none of the three, so they are left out; no ticket is named for them.
- The missing secret of an artefact is checked before the start (UC-F6-11, error flow 2), but I-T03-01 names no operation that says whether a secret exists on the host: the plan takes the most conservative way and records it.
- The roadmap does not say how the `releasing` and `failed` states are read: they are taken from the host's release runs, since E-F6-03 says the tool keeps no state of its own.
- The specifications give no place in the tree for the address of the host release that `release --list` shows for a `released` row, which T9.64 left to this ticket: it is taken from the host, with no state stored.
- The relayed user message 'Yes, claim and plan T9.66' was addressed to the coordinator. The planner claimed nothing and changed nothing for it (TKT-19).
- TKT-29 makes the ticket update src/hscaffold/module/board/README.md (held by T9.24) and src/hscaffold/module/setup/README.md (held by T9.44). The plan cannot avoid either, so T9.66 waits for both of those tickets to merge.
- src/hscaffold/conf/README.md is held by T9.24, T9.44 and T9.54. TKT-29 makes the ticket update it, because the ticket adds template parts under conf/templates/ (board/release/definition-notes.md, artefacts.md, and adapter/git/<host>/pipeline/release/*.yml), so K40 owns it and T9.66 also waits for T9.54 to merge.
- No command option is added: command/README.md is held by T9.54, and a new option would make the ticket wait for it too. A --local run in the host's release job picks its work from the tag and one environment variable. With the tag absent it gathers the built files, checksums them and writes the documents. With the tag present it creates the host's release with the files. With HSCAFFOLD_RELEASE_ARTEFACT=<name> set it publishes that artefact.
- create_release(tag, notes, assets) attaches the files through each host's REST API: GitHub release assets, GitLab generic package files plus release links, and Bitbucket Downloads. Bitbucket's create_release still degrades because Bitbucket has no releases, but its files are uploaded. The byte upload is a new GitHostClient.upload in extension/adapter/http/git.py, which no open ticket holds. extension/adapter/http/client.py, held by T9.24, is not changed.
- I-T03-01 names no operation that says whether a secret exists on the host (UC-F6-11 error flow 2). The plan adds an optional, non-reserved read, secret_exists(name), that degrades by default. As the most conservative choice, both 'missing' and 'cannot tell' stop the release before anything starts and name the credential-key.
- The host secret, and the variable that holds it in the workflow, is named after the credential-key in upper case with every other character turned into an underscore ('pypi-token' becomes PYPI_TOKEN), because GitHub, GitLab and Bitbucket accept only such names.
- A run again after the tag must know what is already attached. The plan adds an optional read, release_assets(tag), that degrades by default. Like secret_exists, it is left out of OPERATIONS, so the interface version and the contract suite do not change.
- Only folder addresses (a path or file://), which the test stand-ins use, are read for 'same version already published' (FolderIndex). For an http(s) index or registry the engine reads no remote checksum in this ticket. It runs the pack's publish command, whose refusal of an existing version is reported as a failed publication and left to a person, so nothing is ever overwritten.
- No operation of I-T03-01 lists a host's runs, so the states releasing and failed are not read back from the host. The flow prints them for the run it follows (failed, or released at the end). --list still reads local data only and shows pending, reached or released, and no state is stored.
- BoardRecord holds no 'delivers' column. So the note lists each ticket of the step by its ID and title, and its features, use cases and rules are left to the title.
- A releases page that its check refuses means no release is defined for the flow (FL-F6-03: 'No release is defined until it is fixed'). The flow then behaves as UC-F6-06 does.
- A release by hand (no definition) still builds the artefacts that harness.yaml declares, as UC-F6-06's change says. With neither a definition nor an artefact, the flow, the documents and the rendered workflow stay byte for byte today's (D47).
- An image artefact's file is the 'docker image save' tar of <image>:<version>, so it has a SHA-256 like every other artefact (security budget: 0 artefacts without a checksum). Binaries and archives have no publish command in REQ-T02-07, so they are attached to the host's release only, even when they name a publish-to.
- A project with artefacts gets a new release job part per host (pipeline/release/job.yml), so the existing release.yml stays as it is and a project with no artefact renders the same bytes. The workflow's version and build commands are rendered with a sentinel version that is replaced by ${VERSION}.
- Plain Git gets no release/ sub-folder. Its three new methods are off degradations in plain.py, and the commands a person types for each publication are printed by the flow.
- The folders tests/module/board/release/release/ (5 of 5) and tests/module/board/release/definition/listing/ (4 of 5, 5 after this ticket) are at or near the limit. The new flow tests go in the new sub-folders release/definition/ and release/artefact/.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K41](#k41) | 8 of 20 |
| 2 | [K20](#k20), [K22](#k22), [K23](#k23), [K28](#k28) | 4 of 4 |
| 3 | [K21](#k21), [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27), [K29](#k29), [K30](#k30) | 7 of 7 |
| 4 | [K31](#k31), [K32](#k32), [K33](#k33), [K34](#k34), [K36](#k36), [K39](#k39) | 6 of 6 |
| 5 | [K35](#k35), [K40](#k40), [K42](#k42) | 3 of 3 |
| 6 | [K37](#k37) | 1 of 1 |
| 7 | [K38](#k38) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: the release artefact record model and its enums | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K02](#k02) Tests: the release record's definition and artefacts, and the new definition states | 🧪 test-writer | none | [K21](#k21) |
| 1 | [K03](#k03) Tests: create_release with assets and the two optional reads of the Git host interface | 🧪 test-writer | none | [K22](#k22) |
| 1 | [K04](#k04) Tests: the byte upload of the Git host HTTP client | 🧪 test-writer | none | [K23](#k23) |
| 1 | [K05](#k05) Tests: the GitHub release with its files attached | 🧪 test-writer | none | [K24](#k24) |
| 1 | [K06](#k06) Tests: the GitLab release with its files as release links | 🧪 test-writer | none | [K25](#k25) |
| 1 | [K07](#k07) Tests: the Bitbucket Downloads that hold a release's files | 🧪 test-writer | none | [K26](#k26) |
| 1 | [K08](#k08) Tests: plain Git attaches nothing and reads no secret | 🧪 test-writer | none | [K27](#k27) |
| 1 | [K09](#k09) Tests: the new errors of the release flow | 🧪 test-writer | none | [K28](#k28) |
| 1 | [K10](#k10) Tests: the publication decision, the publish steps and the folder index | 🧪 test-writer | none | [K29](#k29) |
| 1 | [K11](#k11) Tests: the build of a release's artefacts and its factory | 🧪 test-writer | none | [K30](#k30) |
| 1 | [K12](#k12) Tests: the publication run of one artefact and its factory | 🧪 test-writer | none | [K31](#k31) |
| 1 | [K13](#k13) Tests: the release note of a definition and ARTEFACTS.md | 🧪 test-writer | none | [K32](#k32) |
| 1 | [K14](#k14) Tests: the choice of the reached release and the statuses of the listing | 🧪 test-writer | none | [K33](#k33) |
| 1 | [K15](#k15) Tests: the summary of what will be released | 🧪 test-writer | none | [K34](#k34) |
| 1 | [K16](#k16) Tests: the host's release job after the tag | 🧪 test-writer | none | [K35](#k35) |
| 1 | [K17](#k17) Tests: the rendered release workflow with and without artefacts | 🧪 test-writer | none | [K36](#k36) |
| 1 | [K18](#k18) Tests: the release flow with defined releases, its choice, summary, confirmation and secrets | 🧪 test-writer | none | [K37](#k37) |
| 1 | [K19](#k19) Tests: the release flow building, attaching and publishing artefacts | 🧪 test-writer | none | [K37](#k37) |
| 2 | [K20](#k20) The release artefact record model, its enums and exceptions | 🐍 implementer | [K01](#k01) | [K21](#k21), [K29](#k29), [K30](#k30) |
| 2 | [K22](#k22) create_release with assets, release_assets and secret_exists on the Git host interface | 🐍 implementer | [K03](#k03) | [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27), [K39](#k39), [K35](#k35), [K42](#k42) |
| 2 | [K23](#k23) The byte upload of the Git host HTTP client | 🐍 implementer | [K04](#k04) | [K24](#k24), [K25](#k25), [K26](#k26), [K39](#k39) |
| 2 | [K28](#k28) The new errors of the release flow | 🐍 implementer | [K09](#k09) | [K29](#k29), [K30](#k30), [K33](#k33), [K37](#k37), [K38](#k38) |
| 3 | [K21](#k21) The release record's definition and artefacts, and the definition states failed and releasing | 🐍 implementer | [K02](#k02), [K20](#k20) | [K32](#k32), [K33](#k33), [K38](#k38) |
| 3 | [K24](#k24) The GitHub release with its files attached | 🐍 implementer | [K05](#k05), [K22](#k22), [K23](#k23) | [K39](#k39), [K37](#k37) |
| 3 | [K25](#k25) The GitLab release with its files as release links | 🐍 implementer | [K06](#k06), [K22](#k22), [K23](#k23) | [K39](#k39), [K37](#k37), [K42](#k42) |
| 3 | [K26](#k26) The Bitbucket Downloads of a release's files | 🐍 implementer | [K07](#k07), [K22](#k22), [K23](#k23) | [K39](#k39), [K37](#k37) |
| 3 | [K27](#k27) Plain Git: attach nothing, read no secret | 🐍 implementer | [K08](#k08), [K22](#k22) | [K39](#k39), [K37](#k37) |
| 3 | [K29](#k29) The publication decision, the publish steps and the folder index | 🐍 implementer | [K10](#k10), [K20](#k20), [K28](#k28) | [K31](#k31), [K34](#k34), [K36](#k36), [K38](#k38) |
| 3 | [K30](#k30) The build of a release's artefacts, an AsyncRunnable with its factory | 🐍 implementer | [K11](#k11), [K20](#k20), [K28](#k28) | [K35](#k35), [K38](#k38) |
| 4 | [K31](#k31) The publication run of one artefact, an AsyncRunnable with its factory | 🐍 implementer | [K12](#k12), [K29](#k29) | [K35](#k35), [K38](#k38) |
| 4 | [K32](#k32) The release note of a definition and ARTEFACTS.md | 🐍 implementer | [K13](#k13), [K21](#k21) | [K35](#k35), [K40](#k40), [K37](#k37), [K38](#k38) |
| 4 | [K33](#k33) The choice of the reached release and the statuses of the listing | 🐍 implementer | [K14](#k14), [K21](#k21), [K28](#k28) | [K37](#k37), [K38](#k38) |
| 4 | [K34](#k34) The summary of what will be released | 🐍 implementer | [K15](#k15), [K29](#k29) | [K37](#k37), [K38](#k38) |
| 4 | [K36](#k36) The rendered release workflow with the artefacts' steps | 🐍 implementer | [K17](#k17), [K29](#k29) | [K40](#k40) |
| 4 | [K39](#k39) READMEs of the Git host adapters and the Git host interface page | 📝 doc-writer | [K22](#k22), [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27) | [K42](#k42) |
| 5 | [K35](#k35) The host's release job: gather, attach and publish after the tag | 🐍 implementer | [K16](#k16), [K22](#k22), [K30](#k30), [K31](#k31), [K32](#k32) | [K37](#k37), [K38](#k38) |
| 5 | [K40](#k40) READMEs of the setup module and of conf: the release job with artefacts and the new templates | 📝 doc-writer | [K32](#k32), [K36](#k36) | none |
| 6 | [K37](#k37) The release flow from a reached step to a published release | 🐍 implementer | [K18](#k18), [K19](#k19), [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27), [K28](#k28), [K32](#k32), [K33](#k33), [K34](#k34), [K35](#k35) | [K38](#k38) |
| 7 | [K38](#k38) READMEs of the board module and of its models | 📝 doc-writer | [K21](#k21), [K28](#k28), [K29](#k29), [K30](#k30), [K31](#k31), [K32](#k32), [K33](#k33), [K34](#k34), [K35](#k35), [K37](#k37) | none |
| 1 | [K41](#k41) Tests: the GitLab package registry read from app.yaml | 🧪 test-writer | none | [K42](#k42) |
| 5 | [K42](#k42) The GitLab package registry in app.yaml, and git-host.md in step with GitHost | 🐍 implementer | [K41](#k41), [K22](#k22), [K25](#k25), [K39](#k39) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: the release artefact record model and its enums"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the release record's definition and artefacts, and the new definition states"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: create_release with assets and the two optional reads of the Git host interface"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the byte upload of the Git host HTTP client"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: the GitHub release with its files attached"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: the GitLab release with its files as release links"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: the Bitbucket Downloads that hold a release's files"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests: plain Git attaches nothing and reads no secret"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests: the new errors of the release flow"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests: the publication decision, the publish steps and the folder index"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Tests: the build of a release's artefacts and its factory"]:::test_writer
    K12["K12 · 🧪 test-writer<br/>Tests: the publication run of one artefact and its factory"]:::test_writer
    K13["K13 · 🧪 test-writer<br/>Tests: the release note of a definition and ARTEFACTS.md"]:::test_writer
    K14["K14 · 🧪 test-writer<br/>Tests: the choice of the reached release and the statuses of the listing"]:::test_writer
    K15["K15 · 🧪 test-writer<br/>Tests: the summary of what will be released"]:::test_writer
    K16["K16 · 🧪 test-writer<br/>Tests: the host's release job after the tag"]:::test_writer
    K17["K17 · 🧪 test-writer<br/>Tests: the rendered release workflow with and without artefacts"]:::test_writer
    K18["K18 · 🧪 test-writer<br/>Tests: the release flow with defined releases, its choice, summary, confirmation and secrets"]:::test_writer
    K19["K19 · 🧪 test-writer<br/>Tests: the release flow building, attaching and publishing artefacts"]:::test_writer
    K41["K41 · 🧪 test-writer<br/>Tests: the GitLab package registry read from app.yaml"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K20["K20 · 🐍 implementer<br/>The release artefact record model, its enums and exceptions"]:::implementer
    K22["K22 · 🐍 implementer<br/>create_release with assets, release_assets and secret_exists on the Git host interface"]:::implementer
    K23["K23 · 🐍 implementer<br/>The byte upload of the Git host HTTP client"]:::implementer
    K28["K28 · 🐍 implementer<br/>The new errors of the release flow"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K21["K21 · 🐍 implementer<br/>The release record's definition and artefacts, and the definition states failed and releasing"]:::implementer
    K24["K24 · 🐍 implementer<br/>The GitHub release with its files attached"]:::implementer
    K25["K25 · 🐍 implementer<br/>The GitLab release with its files as release links"]:::implementer
    K26["K26 · 🐍 implementer<br/>The Bitbucket Downloads of a release's files"]:::implementer
    K27["K27 · 🐍 implementer<br/>Plain Git: attach nothing, read no secret"]:::implementer
    K29["K29 · 🐍 implementer<br/>The publication decision, the publish steps and the folder index"]:::implementer
    K30["K30 · 🐍 implementer<br/>The build of a release's artefacts, an AsyncRunnable with its factory"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K31["K31 · 🐍 implementer<br/>The publication run of one artefact, an AsyncRunnable with its factory"]:::implementer
    K32["K32 · 🐍 implementer<br/>The release note of a definition and ARTEFACTS.md"]:::implementer
    K33["K33 · 🐍 implementer<br/>The choice of the reached release and the statuses of the listing"]:::implementer
    K34["K34 · 🐍 implementer<br/>The summary of what will be released"]:::implementer
    K36["K36 · 🐍 implementer<br/>The rendered release workflow with the artefacts' steps"]:::implementer
    K39["K39 · 📝 doc-writer<br/>READMEs of the Git host adapters and the Git host interface page"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K35["K35 · 🐍 implementer<br/>The host's release job: gather, attach and publish after the tag"]:::implementer
    K40["K40 · 📝 doc-writer<br/>READMEs of the setup module and of conf: the release job with artefacts and the new templates"]:::doc_writer
    K42["K42 · 🐍 implementer<br/>The GitLab package registry in app.yaml, and git-host.md in step with GitHost"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K37["K37 · 🐍 implementer<br/>The release flow from a reached step to a published release"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K38["K38 · 📝 doc-writer<br/>READMEs of the board module and of its models"]:::doc_writer
  end
  K01 --> K20
  K03 --> K22
  K04 --> K23
  K09 --> K28
  K02 --> K21
  K20 --> K21
  K05 --> K24
  K22 --> K24
  K23 --> K24
  K06 --> K25
  K22 --> K25
  K23 --> K25
  K07 --> K26
  K22 --> K26
  K23 --> K26
  K08 --> K27
  K22 --> K27
  K10 --> K29
  K20 --> K29
  K28 --> K29
  K11 --> K30
  K20 --> K30
  K28 --> K30
  K12 --> K31
  K29 --> K31
  K13 --> K32
  K21 --> K32
  K14 --> K33
  K21 --> K33
  K28 --> K33
  K15 --> K34
  K29 --> K34
  K17 --> K36
  K29 --> K36
  K22 --> K39
  K23 --> K39
  K24 --> K39
  K25 --> K39
  K26 --> K39
  K27 --> K39
  K16 --> K35
  K22 --> K35
  K30 --> K35
  K31 --> K35
  K32 --> K35
  K32 --> K40
  K36 --> K40
  K18 --> K37
  K19 --> K37
  K24 --> K37
  K25 --> K37
  K26 --> K37
  K27 --> K37
  K28 --> K37
  K32 --> K37
  K33 --> K37
  K34 --> K37
  K35 --> K37
  K21 --> K38
  K28 --> K38
  K29 --> K38
  K30 --> K38
  K31 --> K38
  K32 --> K38
  K33 --> K38
  K34 --> K38
  K35 --> K38
  K37 --> K38
  K41 --> K42
  K22 --> K42
  K25 --> K42
  K39 --> K42
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: the release artefact record model and its enums

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/model/module/board/release/artefact/record/test_record.py`
- `tests/model/module/board/release/artefact/record/test_enums.py`
- `tests/model/module/board/release/artefact/record/exception/test_release_artefact_record_exceptions.py`

**Done when:** `uv run pytest tests/model/module/board/release/artefact/record -n 2` collects every test, and they fail only because the pinned modules are missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the new per-artefact record of a release, as E-F6-03 lists it (name, kind, file, SHA-256, where it is published, state built/attached/published/failed). Specs: E-F6-03 docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md. Follow AGENT.md, Tests: one TestReleaseArtefactRecord class with the six model tests (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip), parametrised bad values that each assert its own exception, and kebab-case aliases (publish-to). One TestEnums class in test_enums.py for both enums (values kebab-case, members as pinned). One test class for the exceptions file: each exception subclasses the base, the base subclasses SEInvalidModelException, and the package re-exports them all in a sorted __all__. Model the tests on tests/model/module/board/release/record/test_record.py and tests/model/module/board/release/artefact/file/test_file.py. No mocks.

Interface (the tests and the code meet on it): Module hscaffold.model.module.board.release.artefact.record.enums (file src/hscaffold/model/module/board/release/artefact/record/enums.py):
- @unique class ArtefactState(StrEnum): ATTACHED = "attached", BUILT = "built", FAILED = "failed", PUBLISHED = "published".
- @unique class PublicationDecision(StrEnum): PUBLISH = "publish", REFUSE = "refuse", SKIP = "skip".
Module hscaffold.model.module.board.release.artefact.record.record:
- class ReleaseArtefactRecord(BaseModel): one built file of a release's artefact (E-F6-03). model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=False), as ReleaseRecord has.
  - SHA256_PATTERN: ClassVar[str] = r"[0-9a-f]{64}"
  - name: str (required; stripped; a non-string or an empty one raises SEReleaseArtefactRecordInvalidName)
  - kind: ArtefactKind (required; hscaffold.model.core.config.release.enums.ArtefactKind or its exact value; else SEReleaseArtefactRecordInvalidKind)
  - file: str (required; a relative POSIX path of a file, checked with RelativePath().is_relative(value, allow_root=False) of hscaffold.model.extension.pack.relative.path.path; stripped; else SEReleaseArtefactRecordInvalidFile)
  - sha256: str (required; stripped and lower-cased, must fully match SHA256_PATTERN; else SEReleaseArtefactRecordInvalidSha256)
  - publish_to: Optional[str] = None (alias publish-to; stripped; a non-string or an empty string raises SEReleaseArtefactRecordInvalidPublishTo)
  - address: Optional[str] = None (where the file is attached or published; stripped; a non-string or an empty string raises SEReleaseArtefactRecordInvalidAddress)
  - state: ArtefactState = ArtefactState.BUILT (None becomes BUILT; an ArtefactState or its exact value; else SEReleaseArtefactRecordInvalidState)
  - A missing required field is refused by its own exception: a mode="before" model validator sets it to None first, as ReleaseRecord.validate_required does.
Module hscaffold.model.module.board.release.artefact.record.exception (__init__.py re-exports every exception in a sorted __all__), defined in release_artefact_record_exceptions.py: SEInvalidReleaseArtefactRecordException(SEInvalidModelException, imported as release_record_exceptions.py imports it) first, then SEReleaseArtefactRecordInvalidAddress, SEReleaseArtefactRecordInvalidFile, SEReleaseArtefactRecordInvalidKind, SEReleaseArtefactRecordInvalidName, SEReleaseArtefactRecordInvalidPublishTo, SEReleaseArtefactRecordInvalidSha256, SEReleaseArtefactRecordInvalidState, each a subclass of SEInvalidReleaseArtefactRecordException.

### <a id="k02"></a>K02: Tests: the release record's definition and artefacts, and the new definition states

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/model/module/board/release/record/test_record.py`
- `tests/model/module/board/release/record/exception/test_release_record_exceptions.py`
- `tests/model/module/board/release/definition/test_enums.py`

**Done when:** `uv run pytest tests/model/module/board/release/record tests/model/module/board/release/definition/test_enums.py -n 2` collects every test. Only the new tests fail, and only because the pinned fields and members are missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Extend the existing tests of ReleaseRecord (tests/model/module/board/release/record/test_record.py) for its two new fields, `definition` and `artefacts` (E-F6-03 docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md). Cover the default (None and []), a valid construction with records, None becoming the default, a definition that is not the version, duplicated files, a non-list, and the round trip with kebab-case aliases. Keep every existing test passing as it is. Write or extend the test of the exceptions file so that it covers the two new exceptions and the sorted __all__. Extend tests/model/module/board/release/definition/test_enums.py for the new states FAILED and RELEASING (E-F6-05 docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md). Build the artefact records in the tests with the pinned ReleaseArtefactRecord.

Interface (the tests and the code meet on it): Module hscaffold.model.module.board.release.record.record, class ReleaseRecord(BaseModel): every field and validator kept. Two fields are added after pull_requests and before state:
- definition: Optional[str] = None (alias definition; the version of the release definition the release makes, None for a release by hand; stripped; a non-string, an empty string, or a value that is not equal to version raises SEReleaseRecordInvalidDefinition)
- artefacts: List[ReleaseArtefactRecord] = [] (ReleaseArtefactRecord of hscaffold.model.module.board.release.artefact.record.record; None becomes []; a non-list, an item that is neither a ReleaseArtefactRecord nor a dict, or two records with the same file raise SEReleaseRecordInvalidArtefacts)
Module hscaffold.model.module.board.release.record.exception: release_record_exceptions.py gains SEReleaseRecordInvalidArtefacts(SEInvalidReleaseRecordException) and SEReleaseRecordInvalidDefinition(SEInvalidReleaseRecordException), in name order after the base, and __init__.py re-exports them in its sorted __all__.
Module hscaffold.model.module.board.release.definition.enums, @unique class ReleaseDefinitionState(StrEnum) gains FAILED = "failed" (the last release run of the definition failed before its tag) and RELEASING = "releasing" (a release run of the definition is going on). Its members are FAILED, PENDING, REACHED, RELEASED, RELEASING, and their Attributes docstring lists each one.
ReleaseArtefactRecord (already pinned by its own task): fields name: str, kind: ArtefactKind, file: str, sha256: str, publish_to: Optional[str] = None, address: Optional[str] = None, state: ArtefactState = ArtefactState.BUILT.

### <a id="k03"></a>K03: Tests: create_release with assets and the two optional reads of the Git host interface

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/host/asset/test_asset.py`
- `tests/extension/adapter/git/host/asset/asset_host.py`
- `tests/extension/adapter/git/host/asset/stand_in.py`

**Done when:** `uv run pytest tests/extension/adapter/git/host/asset -n 2` collects every test, and they fail only because the pinned behaviour is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Test the extended Git host interface, I-T03-01 create_release(tag, notes, assets) (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, docs/technical/interfaces/git-host.md#reserved-operations). Write a minimal concrete GitHostAdapter in asset_host.py (one class) that records its _create_release calls and leaves _attach_assets, release_assets and secret_exists to the base. Test:
- an agent caller gets SEGitHostReservedError and nothing is called;
- with assets None or [], only _create_release runs and its answer is returned unchanged;
- with assets, the base attachment degrades and names the files and the tag;
- a release degradation is returned before an attachment one;
- release_assets and secret_exists degrade by default;
- OPERATIONS and RESERVED_OPERATIONS are unchanged.
Model the stand-in on tests/contract/git/host/fake/host.py. No mocks. BR-F6-11: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC). OPERATIONS, RESERVED_OPERATIONS, CAPABILITY_OPERATIONS, INTERFACE_VERSION and CONTRACT are unchanged, and so is the abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation].
- def create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]: calls self.check_caller("create_release") first, so an agent gets SEGitHostReservedError and nothing else runs. Then it calls self._create_release(tag, notes). Then, when assets holds at least one path, it calls self._attach_assets(tag, list(assets)), whatever _create_release returned. It returns the Degradation of _create_release when there is one, else the one of _attach_assets, else None. With assets None or empty it does exactly what it does today.
- def _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]: not abstract. By default it logs a WARNING and returns Degradation(operation="create_release", reason="&lt;DISPLAY_NAME, or ID when it is empty> attaches no file to a release.", instead="Attach &lt;the file names, comma-separated, in the order given> to the release &lt;tag> by hand.").
- def release_assets(self, tag: str) -> Union[List[str], Degradation]: not abstract and not in OPERATIONS. It gives the names of the files attached to the host's release of the tag, sorted. By default it returns Degradation(operation="release_assets", reason="&lt;DISPLAY_NAME or ID> lists no file of a release.", instead="Check the files of the release &lt;tag> on the host.").
- def secret_exists(self, name: str) -> Union[bool, Degradation]: not abstract, not in OPERATIONS and not reserved (it reads a name, never a value). It says whether the host's CI holds a secret or variable of that exact name. By default it returns Degradation(operation="secret_exists", reason="&lt;DISPLAY_NAME or ID> cannot say whether the secret &lt;name> exists.", instead="Check that the secret &lt;name> exists on the host.").
The test stand-ins that override the public create_release take the new assets parameter and pass it to super().

### <a id="k04"></a>K04: Tests: the byte upload of the Git host HTTP client

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/http/git/upload/test_upload.py`
- `tests/extension/adapter/http/git/upload/upload_server.py`
- `tests/extension/adapter/http/git/upload/upload_client.py`
- `tests/extension/adapter/http/git/upload/client.py`
- `tests/extension/adapter/http/git/upload/server.py`

**Done when:** `uv run pytest tests/extension/adapter/http/git/upload -n 2` collects every test, and they fail only because upload is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Test GitHostClient.upload, which the GitHub, GitLab and Bitbucket release code uses to attach a release's files (I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, security budget docs/specs/05-non-functional/security.md#measure).
- Write a local HTTP stand-in server (upload_server.py, one class, a real server on 127.0.0.1) that records the method, the path, the Content-Type, the Authorization header and the body bytes, and answers scripted statuses.
- Write a minimal GitHostClient subclass (upload_client.py) on the server's address, with a token from a stand-in CredentialStore, and one UPLOAD_HOSTS entry.
- Test that the bytes arrive unchanged with the content type, the method (POST and PUT) and the token, and that the JSON answer is decoded (an empty body gives None).
- Test that a URL on another host or another scheme raises SEGitHostRefusedError and that nothing reaches any server.
- Test that a 4xx/5xx answer raises the same error request() raises for it.
- Test that no token and no body is logged (caplog).
Do not import tests/extension/adapter/http/scripted_server.py or sample_client.py: T9.24 holds them.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):
- UPLOAD_HOSTS: ClassVar[Tuple[str, ...]] = (): the host names, besides the API address's own host, that may receive an upload with the token.
- def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue: sends data with method ("POST" or "PUT") to the absolute url, with the client's headers and the token, and with Content-Type set to content_type.
  - When the url's scheme is not the API address's scheme, or its host is neither the API address's host nor in UPLOAD_HOSTS, it raises SEGitHostRefusedError before anything is sent, so the token never goes to another host.
  - An answer that is no success raises the same error that request() raises for that status.
  - It returns the decoded JSON body, or None for an empty body.
  - It logs only the operation, the method, the host and the size in bytes, never the bytes or the token.

### <a id="k05"></a>K05: Tests: the GitHub release with its files attached

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/github/release/test_release.py`
- `tests/extension/adapter/git/github/release/stand_in_api.py`

**Done when:** `uv run pytest tests/extension/adapter/git/github/release -n 2` collects every test, and they fail only because the pinned module is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Test the GitHub release code: create the release, attach the files as release assets, list them, and tell whether a secret exists (I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, docs/technical/adapters/github.md#operations-reserved-to-a-person, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, REQ-T02-07 criterion 8 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md).
- Write a real local stand-in of the GitHub REST API (stand_in_api.py, one class) that serves releases by tag, an upload_url on its own host, asset uploads, and actions secrets.
- Point GitHubClient at it through an enterprise git.site, as tests/extension/adapter/git/github/client/conftest.py does.
- Test that an existing release is kept, never replaced; that a run again uploads only the missing files (AC10); that one refused upload still lets the next files be tried and that the degradation names the refused file; that names() is sorted; and that secret_exists answers True on 200 and False on 404.
- Through GitHubAdapter with a person caller, test that create_release(tag, notes, assets) creates the release and attaches the files, that an agent caller is refused, and that release_assets and secret_exists delegate.

Interface (the tests and the code meet on it): It is built on GitHostClient.upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue of hscaffold.extension.adapter.http.git.
Module hscaffold.extension.adapter.git.github.release.release, class GitHubRelease:
- UPLOAD_CONTENT_TYPE: ClassVar[str] = "application/octet-stream"
- def __init__(self, client: GitHubClient, repository: str, logger: Optional[Logger] = None) -> None. client is the GitHubClient of hscaffold.extension.adapter.git.github.client.client, and repository is the "repos/&lt;owner>/&lt;name>" path that GitHubAdapter._repository gives.
- def create(self, tag: str, notes: str) -> None: GET &lt;repository>/releases/tags/&lt;tag>. On SEGitHostNotFoundError it POSTs &lt;repository>/releases with {"tag_name": tag, "name": tag, "body": notes}. An existing release is kept unchanged, never replaced (BR-F6-11).
- def names(self, tag: str) -> List[str]: the names of the assets of the release of the tag, sorted, or [] when the release does not exist.
- def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]: reads the release's upload_url, with its "{?name,label}" part removed. It uploads each file whose name is not attached yet, in the order given, with client.upload("create_release", "POST", &lt;upload_url>?name=&lt;the URL-quoted file name>, UPLOAD_CONTENT_TYPE, &lt;the file's bytes>). A file already attached is skipped, so nothing is uploaded twice. An upload refused with an SEGitHostError leaves the next files to be tried. Once every file was tried it returns Degradation(operation="create_release", reason="GitHub refused the file &lt;names> of the release &lt;tag>.", instead="Attach &lt;names> to the release &lt;tag> by hand."), or None when every file is attached.
- def secret_exists(self, name: str) -> bool: GET &lt;repository>/actions/secrets/&lt;name>. It returns True when found and False on SEGitHostNotFoundError.
Module hscaffold.extension.adapter.git.github.client.client, class GitHubClient: UPLOAD_HOSTS = ("uploads.github.com",) for public GitHub. An enterprise site uploads to its own host, which is the API's host.
Module hscaffold.extension.adapter.git.github.github, class GitHubAdapter: _create_release(tag, notes) calls GitHubRelease.create. It overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], release_assets(self, tag: str) -> Union[List[str], Degradation] and secret_exists(self, name: str) -> Union[bool, Degradation], each through GitHubRelease. The base create_release(tag, notes, assets) of GitHostAdapter keeps its caller check, so an agent is refused.

### <a id="k06"></a>K06: Tests: the GitLab release with its files as release links

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K25](#k25) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/gitlab/release/test_release.py`
- `tests/extension/adapter/git/gitlab/release/stand_in_api.py`

**Done when:** `uv run pytest tests/extension/adapter/git/gitlab/release -n 2` collects every test, and they fail only because the pinned module is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Test the GitLab release code: create the release, upload each file to the project's generic package registry and link it to the release, list the links, and tell whether a CI/CD variable exists (I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, REQ-T02-07 criterion 8 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md).
- Write a real local stand-in of the GitLab REST API (stand_in_api.py, one class).
- Point GitLabApi at it, as tests/extension/adapter/git/gitlab/client/conftest.py does.
- Test that an existing release is kept; that a run again uploads and links only the files not linked yet; that a refusal names the file and lets the others be tried; that names() is sorted; and that secret_exists answers True or False.
- Through GitLabAdapter with a person caller, test that create_release(tag, notes, assets) creates the release and links the files, and that an agent is refused.

Interface (the tests and the code meet on it): It is built on GitHostClient.upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue of hscaffold.extension.adapter.http.git.
Module hscaffold.extension.adapter.git.gitlab.release.release, class GitLabRelease:
- PACKAGE_NAME: ClassVar[str] = "release"
- UPLOAD_CONTENT_TYPE: ClassVar[str] = "application/octet-stream"
- def __init__(self, api: GitLabApi, logger: Optional[Logger] = None) -> None. api is the GitLabApi of hscaffold.extension.adapter.git.gitlab.client.client.
- def create(self, tag: str, notes: str) -> None: GET the project's releases/&lt;tag>. On SEGitHostNotFoundError it POSTs releases with {"tag_name": tag, "description": notes}. An existing release is kept unchanged.
- def names(self, tag: str) -> List[str]: the names of the release's asset links, sorted, or [] when the release does not exist.
- def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]: for each file whose name has no link yet, it PUTs the file's bytes, through api.upload with UPLOAD_CONTENT_TYPE, to the project's packages/generic/&lt;PACKAGE_NAME>/&lt;the tag without its leading v>/&lt;file name>. Then it POSTs releases/&lt;tag>/assets/links with {"name": &lt;file name>, "url": &lt;the address of that package file>, "link_type": "package"}. A file that is already linked is skipped. Once every file was tried, refusals give Degradation(operation="create_release", reason="GitLab refused the file &lt;names> of the release &lt;tag>.", instead="Attach &lt;names> to the release &lt;tag> by hand."). It returns None when every file is linked.
- def secret_exists(self, name: str) -> bool: GET the project's variables/&lt;name>. It returns True when found and False on SEGitHostNotFoundError.
Module hscaffold.extension.adapter.git.gitlab.gitlab, class GitLabAdapter: _create_release(tag, notes) calls GitLabRelease.create. It overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], release_assets(self, tag: str) -> Union[List[str], Degradation] and secret_exists(self, name: str) -> Union[bool, Degradation], each through GitLabRelease.

### <a id="k07"></a>K07: Tests: the Bitbucket Downloads that hold a release's files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K26](#k26) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/bitbucket/release/test_release.py`
- `tests/extension/adapter/git/bitbucket/release/stand_in_api.py`

**Done when:** `uv run pytest tests/extension/adapter/git/bitbucket/release -n 2` collects every test, and they fail only because the pinned module is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Test the Bitbucket release code. Bitbucket has no releases, so create_release still degrades, but the files go to the repository's Downloads, and a pipeline variable is looked up by its key (I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, REQ-T02-07 criterion 8 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md).
- Write a real local stand-in of the Bitbucket Cloud API (stand_in_api.py, one class) that parses the multipart body and serves paged downloads and pipeline variables.
- Test that each multipart upload holds one 'files' part with the file name and the exact bytes; that a file already in Downloads is skipped; that refusals name the file; that names() reads every page, sorted; and that secret_exists reads every page of the variables.
- Through BitbucketAdapter with a person caller, test that create_release(tag, notes, assets) returns the release degradation of today while the files are uploaded, and that an agent is refused.

Interface (the tests and the code meet on it): It is built on GitHostClient.upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue of hscaffold.extension.adapter.http.git.
Module hscaffold.extension.adapter.git.bitbucket.release.release, class BitbucketDownloads:
- FIELD: ClassVar[str] = "files"
- def __init__(self, api: BitbucketApi, logger: Optional[Logger] = None) -> None. api is the BitbucketApi of hscaffold.extension.adapter.git.bitbucket.client.client.
- def names(self) -> List[str]: the names of the files in the repository's Downloads (GET the repository's downloads, every page), sorted.
- def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]: POSTs each file whose name is not in Downloads to the repository's downloads, through api.upload. The body is multipart/form-data with one part named FIELD, whose filename is the file's name, and the content type is "multipart/form-data; boundary=&lt;a boundary absent from the bytes>". A file already there is skipped. Once every file was tried, refusals give Degradation(operation="create_release", reason="Bitbucket refused the file &lt;names> of the release &lt;tag>.", instead="Upload &lt;names> to the Downloads of the repository by hand."). It returns None when every file is there.
- def secret_exists(self, name: str) -> bool: True when a repository pipeline variable (GET the repository's pipelines_config/variables, every page) has the key name, else False.
Module hscaffold.extension.adapter.git.bitbucket.bitbucket, class BitbucketAdapter: _create_release still returns its degradation, since Bitbucket has no releases. It overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], which uploads to Downloads, release_assets(self, tag: str) -> Union[List[str], Degradation], which gives the names in Downloads, and secret_exists(self, name: str) -> Union[bool, Degradation], each through BitbucketDownloads.

### <a id="k08"></a>K08: Tests: plain Git attaches nothing and reads no secret

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K27](#k27) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/plain/test_release.py`

**Done when:** `uv run pytest tests/extension/adapter/git/plain/test_release.py -n 2` collects every test, and they fail only because the pinned overrides are missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Test that on plain Git, create_release(tag, notes, assets) gives the off degradation of create_release and attaches nothing, and that release_assets and secret_exists give their off degradations (I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations: "a host with none gives a degradation and attaches nothing"; UC-F6-11 alternative flow 4 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). Build PlainGitAdapter as tests/extension/adapter/git/plain/test_plain.py does, with a person caller. One TestPlainRelease class.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.git.plain.plain, class PlainGitAdapter: overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], which returns self.off("create_release"); release_assets(self, tag: str) -> Union[List[str], Degradation], which returns self.off("release_assets"); and secret_exists(self, name: str) -> Union[bool, Degradation], which returns self.off("secret_exists"). So create_release(tag, notes, assets) of GitHostAdapter on plain Git gives the off degradation of create_release and attaches nothing.

### <a id="k09"></a>K09: Tests: the new errors of the release flow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K28](#k28) |

**Files** (only this task may change them in its wave):

- `tests/module/board/release/exception/test_release_errors.py`

**Done when:** `uv run pytest tests/module/board/release/exception -n 2` collects every test. Only the new ones fail, because the classes are missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Extend the test of module/board/release/exception for the six new errors. Each is an SEReleaseError, has its EXIT_CODE, keeps its message and action, and is re-exported in the sorted __all__ of the package. Keep the existing tests. Specs: UC-F6-11 error flows 1, 2, 6, 7 and 8 and alternative flow 2 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md), BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md), BR-F6-10 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md).

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.exception.release_errors, re-exported by hscaffold.module.board.release.exception in its sorted __all__. Each new error is a subclass of SEReleaseError, is built as SEError(message, action), and has EXIT_CODE: ClassVar[ExitCode]:
- SEReleaseBuildFailed (ExitCode.FAILURE): a version or build step of an artefact failed.
- SEReleaseNotReached (ExitCode.FAILURE): the step of the release asked for is not reached. Its message names the tickets left.
- SEReleaseOutOfOrder (ExitCode.USAGE): an earlier reached release of the page is not released yet. Its message names that version.
- SEReleasePublicationFailed (ExitCode.FAILURE): the publish command of an artefact failed.
- SEReleasePublicationRefused (ExitCode.FAILURE): the same version is on the index or registry with another checksum, and nothing is overwritten.
- SEReleaseSecretMissing (ExitCode.FAILURE): the secret of an artefact is missing. Its message names the credential-key.
The existing errors are unchanged, and the classes are in name order after SEReleaseError.

### <a id="k10"></a>K10: Tests: the publication decision, the publish steps and the folder index

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K29](#k29) |

**Files** (only this task may change them in its wave):

- `tests/module/board/release/publish/test_publish.py`
- `tests/module/board/release/publish/index/folder/test_folder.py`
- `tests/module/board/release/publish/publishing_pack.py`

**Done when:** `uv run pytest tests/module/board/release/publish/test_publish.py tests/module/board/release/publish/index -n 2` collects every test, and they fail only because the pinned modules are missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Test the publication rules (REQ-T02-07 criteria 5, 8 and 9 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, UC-F6-11 alternative flow 5 and error flow 8 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md).
- decide: a missing remote file is PUBLISH, an equal checksum (in any case) is SKIP, a different one is REFUSE.
- secret_name and credential_keys.
- publish_steps for a package (through a stand-in LanguagePack that returns a ReleaseArtefact; you may reuse tests/module/board/release/artefact/step/stand_in_pack.py by import), an image with and without a registry, and a binary or archive giving no step; [] without a release section; and SEReleaseVersionRefused.
- FolderIndex over a temporary folder: a relative folder, an absolute folder and a file:// address are handled, http(s) is not; the SHA-256 of a present file; None for an absent one.
Use asyncio.run for the coroutine, as AGENT.md asks.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.publish.publish, class ArtefactPublication:
- IMAGE_PUSH: ClassVar[Tuple[str, ...]] = ("docker", "push")
- PUBLISH_PREFIX: ClassVar[str] = "publish-"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def decide(self, local_sha256: str, remote_sha256: Optional[str]) -> PublicationDecision: None gives PUBLISH, an equal checksum ignoring case gives SKIP, and a different one gives REFUSE. PublicationDecision is from hscaffold.model.module.board.release.artefact.record.enums.
- def secret_name(self, credential_key: str) -> str: upper case, with every character outside A-Z, 0-9 and _ turned into _, so "pypi-token" gives "PYPI_TOKEN".
- def credential_keys(self, config: HarnessConfig) -> List[str]: the credential_key of each artefact of release.artefacts that has a publish_to and a credential_key, once each, in order. It returns [] without a release section.
- def publish_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]: one CiStep per artefact with a publish_to, in the order of release.artefacts, named PUBLISH_PREFIX + name.
  - A package runs its pack's ReleaseArtefact.publish, in the working folder that ArtefactSteps gives its build step.
  - An image runs IMAGE_PUSH + ["&lt;registry>/&lt;image>:&lt;version>"], or "&lt;image>:&lt;version>" without a registry, in its folder.
  - A binary or an archive has no step: it is only attached to the host's release.
  - It returns [] without a release section. It raises SEReleaseVersionRefused for a version that is not x.y.z, and SEArtefactPackMissingError as ArtefactSteps does.
Module hscaffold.module.board.release.publish.index.index, class ArtefactIndex(ABC):
- @abstractmethod async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]: the SHA-256 of the file of the record's name on its publish_to at the version, or None when it is not there.
Module hscaffold.module.board.release.publish.index.folder.folder, class FolderIndex(ArtefactIndex):
- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
- def handles(self, publish_to: str) -> bool: True for a file:// address or a path (a relative one is read from root), and False for http, https and any other scheme.
- async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]: the lower-case SHA-256 of &lt;folder>/&lt;the last part of record.file> when that file exists. It returns None when the file does not exist, or when publish_to is None or not handled.
ReleaseArtefactRecord, of hscaffold.model.module.board.release.artefact.record.record, has the fields name, kind, file, sha256, publish_to, address and state.

### <a id="k11"></a>K11: Tests: the build of a release's artefacts and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K30](#k30) |

**Files** (only this task may change them in its wave):

- `tests/module/board/release/build/test_build.py`
- `tests/module/board/release/build/stand_in_pack.py`
- `tests/module/board/release/build/factory/test_factory.py`
- `tests/module/board/release/build`
- `.gitignore`

**Done when:** `uv run pytest tests/module/board/release/build -n 2` collects every test, and they fail only because the pinned modules are missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Test the runnable that writes the version, builds every selected artefact into the artefacts folder, checks the versions and records the checksums (REQ-T02-07 criteria 5 to 7 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, UC-F6-11 error flows 5 and 6 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md, platforms docs/specs/05-non-functional/platforms.md#measure).
- Write a stand-in LanguagePack (stand_in_pack.py) whose version and build commands are `python -c` scripts that write a minimal real wheel (a zip with METADATA at the version) under a dist/ folder of a temporary project.
- Test: the records are sorted, each with its SHA-256 and sha256sums.txt written; names=[] or no release section runs nothing; names selects some artefacts; a failing build step sets failed_step and raises SEReleaseBuildFailed, with no later step run; a wheel at another version raises SEArtefactVersionMismatchError; run_steps=False only gathers the files already built; an archive and a binary output are gathered with their versioned names; two runs on the same tree give the same names; close() after a failed initialize is safe.
- The factory test: create() returns a new ArtefactBuild with the parameters given.
Leave the image out: it needs Docker. Use asyncio.run, and real processes, not mocks.

Plan change 2026-12-30: you own .gitignore. Its line 9, `build/`, is unanchored, so it ignores both tests/module/board/release/build/ (yours) and src/hscaffold/module/board/release/build/ (K30). Change that one line to `/build/`, so that only the root build folder stays ignored, and change nothing else in the file. Then hand off your three test files, which `handoff` skipped while they were ignored.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.build.build, class ArtefactBuild(AsyncRunnable):
- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, names: Optional[Sequence[str]] = None, run_steps: bool = True, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None. names holds the artefacts the release builds: None for every one of release.artefacts, [] for none. With run_steps False it only gathers the files that the workflow's steps already built. packs is the PackSet of hscaffold.module.setup.generation.pack.set, a new set when None.
- records: List[ReleaseArtefactRecord], set by run(): state BUILT, file relative to out_dir in POSIX form, publish_to from the artefact's configuration, sorted by file.
- checksum_file: Optional[Path]: out_dir / ArtefactChecksums.FILE_NAME once written, None when no artefact is selected.
- failed_step: Optional[str]: the name of the step that failed, else None.
- async def initialize(self) -> None: creates out_dir when an artefact is selected.
- async def run(self) -> None:
  - With run_steps, it runs the steps of ArtefactSteps().steps(&lt;the configuration of the selected artefacts only>, version, packs.packs(config)) in order, each through FixedCommandFactory(step.arguments, root / step.working_folder). At the first non-zero exit it sets failed_step and raises SEReleaseBuildFailed naming the step, and no later step runs.
  - It then gathers the files into out_dir: a package's files, found with ArtefactChecksums().find under its folder from the patterns of its pack's ReleaseArtefact.files and copied; a binary's ArtefactOutputs().collect; an archive's ArtefactArchive().make; and an image saved with docker image save --output &lt;out_dir>/&lt;name>-&lt;version>.tar &lt;image>:&lt;version>, run only with run_steps.
  - ArtefactVersionCheck().check(&lt;the package files>, version) raises SEArtefactVersionMismatchError for a file of another version.
  - Then it calls ArtefactChecksums().record per artefact and ArtefactChecksums().write(&lt;every record>, out_dir).
  - With no artefact selected, nothing runs and records stays []. Two runs on one tree give the same names: sorted POSIX paths, with no time or system in a name.
- async def close(self) -> None: safe after a failed or partial initialize.
Module hscaffold.module.board.release.build.factory.factory, class ArtefactBuildFactory(RunnableFactory[ArtefactBuild]):
- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, names: Optional[Sequence[str]] = None, run_steps: bool = True, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
- def create(self) -> ArtefactBuild: a new runnable, not yet initialised.
Errors: SEReleaseBuildFailed of hscaffold.module.board.release.exception; SEArtefactVersionMismatchError and SEArtefactFileMissingError of hscaffold.module.board.release.artefact.exception.

### <a id="k12"></a>K12: Tests: the publication run of one artefact and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K31](#k31) |

**Files** (only this task may change them in its wave):

- `tests/module/board/release/publish/run/test_run.py`
- `tests/module/board/release/publish/run/stand_in_index.py`
- `tests/module/board/release/publish/run/factory/test_factory.py`

**Done when:** `uv run pytest tests/module/board/release/publish/run -n 2` collects every test, and they fail only because the pinned modules are missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Test the runnable that publishes one artefact after the tag, skipping a file already published with the same checksum and refusing one published with another (REQ-T02-07 criterion 9 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, UC-F6-11 alternative flow 5 and error flows 2, 7 and 8 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md, security docs/specs/05-non-functional/security.md#measure).
- Write an ArtefactIndex stand-in (stand_in_index.py) that answers scripted checksums.
- Use a stand-in pack whose publish command is a `python -c` script that copies the file into a local index folder and fails when the variable of its secret is unset.
- Test: a first publication runs the command once; a second run is SKIP and runs nothing (AC10); a different checksum is REFUSE, runs nothing and raises SEReleasePublicationRefused (AC11); a missing secret variable raises SEReleaseSecretMissing naming the credential-key, with nothing run; a failing command raises SEReleasePublicationFailed; an artefact with no publish_to gives decision None; the secret value never appears in caplog or in the published records.
- The factory test: create() returns a new ArtefactPublishRun.
Use asyncio.run.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.publish.run.run, class ArtefactPublishRun(AsyncRunnable):
- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, records: Sequence[ReleaseArtefactRecord], name: str, index: Optional[ArtefactIndex] = None, environment: Optional[Mapping[str, str]] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None. name is the artefact to publish. index is FolderIndex(root) when None, and environment is os.environ when None.
- decision: Optional[PublicationDecision], set by run().
- published: List[ReleaseArtefactRecord]: the records of the artefact after run(). Their state is PUBLISHED, with address its publish_to, when the file was published now or skipped, and FAILED otherwise.
- async def initialize(self) -> None
- async def run(self) -> None:
  - For each record of the artefact it awaits index.sha256(record, version) and calls ArtefactPublication().decide(record.sha256, &lt;that remote checksum>).
  - Any REFUSE: decision is REFUSE, nothing runs, and SEReleasePublicationRefused names the file.
  - Every record SKIP: decision is SKIP and nothing runs.
  - Otherwise decision is PUBLISH, and the artefact's step of ArtefactPublication().publish_steps(config, version, packs.packs(config)), named "publish-&lt;name>", runs once through FixedCommandFactory(step.arguments, root / step.working_folder, environment).
  - The variable ArtefactPublication().secret_name(&lt;the artefact's credential_key>) must be set and not empty in environment, else SEReleaseSecretMissing names the credential-key and nothing runs.
  - A non-zero exit raises SEReleasePublicationFailed.
  - An artefact with no publish_to, or with no step, leaves decision None and published empty.
  - The secret's value is never logged or printed.
- async def close(self) -> None
Module hscaffold.module.board.release.publish.run.factory.factory, class ArtefactPublishRunFactory(RunnableFactory[ArtefactPublishRun]):
- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, records: Sequence[ReleaseArtefactRecord], name: str, index: Optional[ArtefactIndex] = None, environment: Optional[Mapping[str, str]] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
- def create(self) -> ArtefactPublishRun
ArtefactIndex(ABC), of hscaffold.module.board.release.publish.index.index, has @abstractmethod async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]. The errors come from hscaffold.module.board.release.exception.

### <a id="k13"></a>K13: Tests: the release note of a definition and ARTEFACTS.md

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K32](#k32) |

**Files** (only this task may change them in its wave):

- `tests/module/board/release/document/note/test_note.py`
- `tests/module/board/release/document/test_artefact.py`

**Done when:** `uv run pytest tests/module/board/release/document -n 2` collects every test. The new ones fail only because the pinned code is missing, and test_document.py still passes. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Test the release note and the list of artefacts (UC-F6-11 step 9 and alternative flow 3, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md, 'Files written'; BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md; E-F6-03 docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md; D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- test_note.py tests each method of ReleaseNote: the exact lines, the sort by file, NO_ARTEFACT, and the ATTACHED_ONLY target.
- test_artefact.py tests ReleaseDocuments.write with a definition, tickets and artefact records, in a temporary project:
  - RELEASE_NOTES.md holds the heading, each ticket, each change, the test summary and each artefact with its SHA-256;
  - ARTEFACTS.md is written and listed in the result;
  - a definition that says none gives NO_ARTEFACT;
  - with no definition and no artefact, the files and bytes are those of today (compare with a write made through the same call without the new parameters);
  - a failing suite or a missing report still writes nothing.
Build the records with the pinned models, and ReleaseDefinition and BoardRecord as tests/module/board/release/definition/listing/helpers.py does.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.document.note.note, class ReleaseNote:
- NO_ARTEFACT: ClassVar[str] = "No artefact was built."
- ATTACHED_ONLY: ClassVar[str] = "attached to the host's release"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def heading(self, definition: Optional[ReleaseDefinition]) -> str: "" for None, else "&lt;definition.name>, reached when &lt;definition.step joined by ', '> is done."
- def tickets(self, tickets: Sequence[BoardRecord]) -> str: one "- &lt;roadmap_id> &lt;title>" line per ticket, in the order given, joined by line feeds; "No ticket." for none.
- def artefacts(self, records: Sequence[ReleaseArtefactRecord]) -> str: one "- &lt;name> (&lt;kind value>): &lt;file>, SHA-256 &lt;sha256>, &lt;address, else publish_to, else ATTACHED_ONLY>" line per record, sorted by file, joined by line feeds; NO_ARTEFACT for none.
- def artefact_list(self, version: str, records: Sequence[ReleaseArtefactRecord]) -> str: the text of ARTEFACTS.md. It is "# Artefacts of v&lt;version>", a blank line, then the table "| Name | Kind | File | SHA-256 | Published to |" with its separator row "| --- | --- | --- | --- | --- |" and one row per record, sorted by file (the last cell is publish_to, else ATTACHED_ONLY). With no record, NO_ARTEFACT stands in place of the table. The text ends with one line feed.
Module hscaffold.module.board.release.document.document, class ReleaseDocuments:
- ARTEFACTS_FILE: ClassVar[str] = "ARTEFACTS.md"
- def artefacts_path(self, version: str) -> str: "docs/releases/v&lt;version>/ARTEFACTS.md"
- def write(self, record: ReleaseRecord, reports: Path, definition: Optional[ReleaseDefinition] = None, tickets: Sequence[BoardRecord] = ()) -> List[str]:
  - With definition None and record.artefacts empty, it writes the same files and bytes as today (D47).
  - Otherwise the release notes are filled from src/hscaffold/conf/templates/board/release/definition-notes.md, which takes the placeholders of notes.md plus heading, tickets and artefacts. ARTEFACTS.md is written from ReleaseNote().artefact_list(record.version, record.artefacts) in the same TextFile().replace_all.
  - The refusals, SEReleaseReportMissing and SEReleaseSuiteFailed, still come before any byte is written. The result is the sorted relative POSIX paths written.
  - paths(version) and changelog_section(record) are unchanged.
Types: ReleaseDefinition of hscaffold.model.module.board.release.definition.definition, BoardRecord of hscaffold.model.module.board.record.record, ReleaseArtefactRecord of hscaffold.model.module.board.release.artefact.record.record, and ReleaseRecord of hscaffold.model.module.board.release.record.record, which gains definition: Optional[str] and artefacts: List[ReleaseArtefactRecord].

### <a id="k14"></a>K14: Tests: the choice of the reached release and the statuses of the listing

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K33](#k33) |

**Files** (only this task may change them in its wave):

- `tests/module/board/release/definition/choice/test_choice.py`
- `tests/module/board/release/definition/listing/test_statuses.py`

**Done when:** `uv run pytest tests/module/board/release/definition/choice tests/module/board/release/definition/listing -n 2` collects every test. The new ones fail only because the pinned code is missing, and the existing listing tests pass. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Test which release `hscaffold release [<version>]` takes (UC-F6-11 trigger, alternative flows 1 and 2, error flow 1, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md; BR-F6-10 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md; UC-F6-06 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md; E-F6-05 docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md).
- test_choice.py:
  - the first reached release is taken with no version, and None comes back when none is reached;
  - a version no definition has gives None (a release by hand);
  - a pending one raises SEReleaseNotReached naming the tickets left;
  - the second of two reached releases raises SEReleaseOutOfOrder naming the first (AC5);
  - a released one is returned;
  - artefact_names for all, none, a list and no definition.
- test_statuses.py: ReleaseListing.statuses() over a sample roadmap, a releases page and a Git repository in a temporary folder:
  - None without a page and with a refused page, with nothing printed;
  - the statuses in page order, a release reached once the last ticket of P2 is merged (AC1);
  - tickets(definition) gives the board records of the step in roadmap order.
Reuse tests/module/board/release/definition/listing/helpers.py by import.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.definition.choice.choice, class ReleaseChoice:
- def __init__(self, logger: Optional[Logger] = None) -> None
- def choose(self, statuses: Sequence[ReleaseStatus], wanted: Optional[str]) -> Optional[ReleaseStatus]: statuses are in the order of the page.
  - With wanted None it returns the first status whose state is REACHED, or None when none is.
  - With wanted given, it returns None when no definition has that version (a release by hand, UC-F6-06), and the status when it is RELEASED.
  - A PENDING one raises SEReleaseNotReached, whose message names status.left joined by ', '.
  - A REACHED or FAILED one with a REACHED or FAILED status earlier in the page raises SEReleaseOutOfOrder naming that earlier version.
  - Otherwise it returns its status.
- def artefact_names(self, definition: Optional[ReleaseDefinition]) -> Optional[List[str]]: None when there is no definition, or when its artefacts is empty or holds only ReleaseDefinition.ALL; [] when it holds only ReleaseDefinition.NONE; else the names, in order.
Module hscaffold.module.board.release.definition.listing.listing, class ReleaseListing. show() prints and returns as today, now built on statuses().
- async def statuses(self) -> Optional[List[ReleaseStatus]]: None when the releases page does not exist, or when its check gives a finding (logged at WARNING, nothing printed); otherwise one status per definition, in page order, as show() lists them.
- def tickets(self, definition: ReleaseDefinition) -> List[BoardRecord]: the board records of the tickets of the definition's step (ReleaseSteps.tickets(definition.step_kind, definition.step)), in roadmap order; [] when the roadmap cannot be read.
Types: ReleaseStatus of hscaffold.model.module.board.release.definition.status.status; ReleaseDefinitionState, which gains FAILED and RELEASING; SEReleaseNotReached and SEReleaseOutOfOrder of hscaffold.module.board.release.exception.

### <a id="k15"></a>K15: Tests: the summary of what will be released

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K34](#k34) |

**Files** (only this task may change them in its wave):

- `tests/module/board/release/summary/test_summary.py`

**Done when:** `uv run pytest tests/module/board/release/summary -n 2` collects every test, and they fail only because the pinned module is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Test the lines the release prints before the confirmation, and with --dry-run (UC-F6-11 main flow step 4 and alternative flows 3 and 6, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md; BR-F6-10 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md).
- The exact lines for a definition with its tickets, changes with and without a number, an artefact with a publish_to and one without, no artefact (NO_ARTEFACT), and no definition (no version line).
- With commands, the version steps under a "version" line and each build-&lt;name>/publish-&lt;name> step under its artefact.
Build ReleaseArtefactConfig, CiStep, ReleaseChange, ReleaseDefinition and BoardRecord directly. One TestReleaseSummary class.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.summary.summary, class ReleaseSummary:
- VERSION_LINE: ClassVar[str] = "Release {version}: {name}, reached when {step} is done."
- TICKET_LINE: ClassVar[str] = "  {id} {title}"
- PULL_LINE: ClassVar[str] = "  #{number} {title}"
- ARTEFACT_LINE: ClassVar[str] = "  {name} ({kind}): {target}"
- ATTACHED_ONLY: ClassVar[str] = "attached to the host's release"
- VERSION_STEPS: ClassVar[str] = "  version"
- COMMAND_LINE: ClassVar[str] = "    {step}: {command}"
- NO_ARTEFACT: ClassVar[str] = "No artefact is built."
- def __init__(self, logger: Optional[Logger] = None) -> None
- def lines(self, version: str, definition: Optional[ReleaseDefinition], tickets: Sequence[BoardRecord], changes: Sequence[ReleaseChange], artefacts: Sequence[ReleaseArtefactConfig], commands: Sequence[CiStep] = ()) -> List[str]: the lines, in this order:
  - VERSION_LINE, only with a definition (step is definition.step joined by ', ');
  - one TICKET_LINE per ticket (roadmap_id, title);
  - one PULL_LINE per change with a number;
  - one ARTEFACT_LINE per artefact, in order (kind is its value, target its publish_to or ATTACHED_ONLY), or the single NO_ARTEFACT line when artefacts is empty;
  - with commands (a dry run), VERSION_STEPS followed by one COMMAND_LINE per step whose name starts with neither "build-" nor "publish-". Each step named build-&lt;name> or publish-&lt;name> gives a COMMAND_LINE right after the ARTEFACT_LINE of &lt;name> (step is the step's name, command shlex.join(step.arguments)).
Types: ReleaseArtefactConfig of hscaffold.model.core.config.release.artefact.config, CiStep of hscaffold.model.extension.pack.ci.step.step, ReleaseChange of hscaffold.model.module.board.release.change.change, ReleaseDefinition of hscaffold.model.module.board.release.definition.definition, and BoardRecord of hscaffold.model.module.board.record.record.

### <a id="k16"></a>K16: Tests: the host's release job after the tag

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K35](#k35) |

**Files** (only this task may change them in its wave):

- `tests/module/board/release/job/test_job.py`
- `tests/module/board/release/job/asset_host.py`
- `tests/module/board/release/job/stand_in_pack.py`

**Done when:** `uv run pytest tests/module/board/release/job -n 2` collects every test, and they fail only because the pinned module is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Test what a `--local` run in the host's release job does, gathering, attaching and publishing (UC-F6-11 steps 8 and 11, alternative flow 5, error flows 7 and 8, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md; FL-F6-03 docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md; BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md; I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations).
- Write a GitHostAdapter stand-in (asset_host.py) that records create_release calls and the files attached, and answers release_assets.
- Prepare an artefacts folder of built files in a temporary project, with a release section in the configuration.
- Test: out_dir resolves release.artefacts-dir for the version; artefact() reads the variable; gather() returns the records without running a build step; attach() calls create_release once with every file and marks the records attached, a second attach uploads nothing new, and a degraded host marks the files failed and prints its warning; publish() publishes into a local index folder, skips on a second run, and propagates the refusal of another checksum.
Use a stand-in pack whose publish command is a `python -c` copy, and asyncio.run.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.job.job, class ReleaseHostJob:
- ARTEFACT_VARIABLE: ClassVar[str] = "HSCAFFOLD_RELEASE_ARTEFACT"
- VERSION_PLACEHOLDER: ClassVar[str] = "&lt;version>"
- ATTACHED_LINE: ClassVar[str] = "Attached {file} to {tag}."
- PUBLISHED_LINE: ClassVar[str] = "Published {file} to {target}."
- SKIPPED_LINE: ClassVar[str] = "Already published: {file} to {target}."
- def __init__(self, root: Path, config: HarnessConfig, adapter: GitHostAdapter, console: TerminalConsole, environment: Mapping[str, str], packs: Optional[PackSet] = None, index: Optional[ArtefactIndex] = None, logger: Optional[Logger] = None) -> None
- def out_dir(self, version: str) -> Path: root / config.release.artefacts_dir, with VERSION_PLACEHOLDER replaced by the version. It uses ReleaseConfig's default artefacts_dir when config.release is None.
- def artefact(self) -> Optional[str]: the stripped value of ARTEFACT_VARIABLE in environment, or None when it is unset or empty.
- async def gather(self, version: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]: awaits ArtefactBuildFactory(root, config, version, self.out_dir(version), names, run_steps=False, packs=packs).create().execute() and returns the runnable's records; [] without artefacts.
- async def attach(self, version: str, notes: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]: gathers the records, then calls adapter.create_release("v" + version, notes, [out_dir / record.file for each record]) through asyncio.to_thread. Then it reads adapter.release_assets("v" + version). The records whose file name is listed get state ATTACHED and print one ATTACHED_LINE each. The others, all of them when release_assets degrades, get state FAILED. Every Degradation is printed as a WARNING line "&lt;reason> &lt;instead>".
- async def publish(self, version: str, name: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]: gathers the records, then awaits ArtefactPublishRunFactory(root, config, version, self.out_dir(version), records, name, index, environment, packs).create().execute(). It prints PUBLISHED_LINE, or SKIPPED_LINE when the decision is SKIP, per published record (target is its publish_to) and returns the run's published records. SEReleasePublicationRefused, SEReleasePublicationFailed and SEReleaseSecretMissing propagate.
Built on: ArtefactBuildFactory(root, config, version, out_dir, names=None, run_steps=True, packs=None, logger=None) of hscaffold.module.board.release.build.factory.factory; ArtefactPublishRunFactory(root, config, version, out_dir, records, name, index=None, environment=None, packs=None, logger=None) of hscaffold.module.board.release.publish.run.factory.factory; ArtefactIndex of hscaffold.module.board.release.publish.index.index; and GitHostAdapter.create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation] and release_assets(self, tag: str) -> Union[List[str], Degradation].

### <a id="k17"></a>K17: Tests: the rendered release workflow with and without artefacts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K36](#k36) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/pipeline/release/test_artefact.py`
- `tests/extension/adapter/git/pipeline/release/test_unchanged.py`
- `tests/extension/adapter/git/pipeline/release/today/github.txt`
- `tests/extension/adapter/git/pipeline/release/today/gitlab.txt`
- `tests/extension/adapter/git/pipeline/release/today/bitbucket.txt`

**Done when:** The three today/*.txt files hold today's renders. `uv run pytest tests/extension/adapter/git/pipeline/release -n 2` collects every test: test_unchanged.py passes now, and test_artefact.py fails only because the pinned code is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Test the release workflow each Git host renders (REQ-T02-07 criteria 8 and 10, docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md; AC12 and AC14 of docs/tickets/T9.66/TICKET.md; BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md; D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- **First, before any code changes**, render today's pipeline with PipelineRender().render(config) for github, gitlab and bitbucket with languages [python] and no release section, and save each text, unchanged, as today/&lt;host>.txt.
- test_unchanged.py: the rendered text, with no release section and with a release section of no artefact, equals that file byte for byte.
- test_artefact.py, with a release section declaring a Python package artefact with publish-to and credential-key (and an archive without publish-to), per host:
  - in order: the version step's command (with ${VERSION}, never the sentinel), the build step, `hscaffold release "$VERSION" --local` before the tag, the tag, then the host's release step, then the publish step with HSCAFFOLD_RELEASE_ARTEFACT and its secret (${{ secrets.PYPI_TOKEN }} on GitHub, $PYPI_TOKEN on GitLab and Bitbucket), then the way back;
  - the archive has no publish step;
  - nothing adds the artefacts folder to a commit;
  - HostSchema(host).problems(text) == [] (tests/extension/adapter/git/pipeline/host_schema.py);
  - ReleaseJobRender.has_artefacts.
Model the configuration on tests/extension/adapter/git/pipeline/test_release.py.

Interface (the tests and the code meet on it): Module hscaffold.module.setup.generation.pipeline.release.release, class ReleaseJobRender:
- FOLDER: ClassVar[str] = "release"
- JOB_PART: ClassVar[str] = "job.yml"
- STEP_PART: ClassVar[str] = "step.yml"
- PUBLISH_PART: ClassVar[str] = "publish.yml"
- SENTINEL_VERSION: ClassVar[str] = "9999.9999.9999"
- VERSION_VARIABLE: ClassVar[str] = "${VERSION}"
- def __init__(self, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
- def has_artefacts(self, config: HarnessConfig) -> bool: True when config.release names at least one artefact.
- def job(self, config: HarnessConfig, parts: Path, values: Dict[str, str]) -> str: "" when parts / FOLDER / JOB_PART does not exist. Otherwise it fills that part with values (the placeholders PipelineRender gives release.yml) plus four more:
  - "version-steps" and "build-steps": ArtefactSteps().version_steps and build_steps for SENTINEL_VERSION, each step filled from STEP_PART with name, folder, command and script, as PipelineRender fills step.yml, with SENTINEL_VERSION replaced by VERSION_VARIABLE;
  - "publish-steps": one PUBLISH_PART per step of ArtefactPublication().publish_steps, filled with name, artefact (the artefact's name) and secret (ArtefactPublication().secret_name of its credential_key, empty without one);
  - "artefacts-dir": release.artefacts-dir with &lt;version> replaced by VERSION_VARIABLE.
Module hscaffold.module.setup.generation.pipeline.render, class PipelineRender: render(config) and paths(config) keep their signatures. _release fills ReleaseJobRender().job(...) in place of release.yml when has_artefacts(config) is true and the host has a release/job.yml part. With no artefact declared, every rendered file is byte for byte today's.
Templates per host (github, gitlab, bitbucket), in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/release/:
- job.yml: the release job with artefacts. A first step tells whether the tag v$VERSION exists, and every step before the tag is skipped when it does. Then come the version steps and the build steps, then hscaffold release "$VERSION" --local (suites, version check, checksums, documents), then the release pull request, which commits only tracked changes, CHANGELOG.md and docs/releases/v$VERSION and never the artefacts folder, then the wait for its merge and the tag. Then hscaffold release "$VERSION" --local again, which makes the host's release with the files, then one publish.yml per publication, then the way back.
- step.yml: one neutral step of that job.
- publish.yml: one step running hscaffold release "$VERSION" --local, with HSCAFFOLD_RELEASE_ARTEFACT=&lt;artefact> and the variable &lt;secret> read from the host's secret of that name: ${{ secrets.&lt;secret> }} on GitHub, the masked CI/CD variable $&lt;secret> on GitLab, and the secured repository variable $&lt;secret> on Bitbucket.

### <a id="k18"></a>K18: Tests: the release flow with defined releases, its choice, summary, confirmation and secrets

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K37](#k37) |

**Files** (only this task may change them in its wave):

- `tests/module/board/release/release/stand_in_host.py`
- `tests/module/board/release/release/conftest.py`
- `tests/module/board/release/release/definition/test_definition.py`
- `tests/module/board/release/release/definition/test_summary.py`

**Done when:** `uv run pytest tests/module/board/release/release -n 2` collects every test. The existing tests pass, and the new ones fail only because the pinned behaviour is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Test ReleaseFlow.release() end to end on the stand-in host, for the acceptance criteria about definitions: AC1, AC3, AC4, AC5, AC6, AC7 and AC15 of docs/tickets/T9.66/TICKET.md (UC-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md, BR-F6-10 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md, UC-F6-06 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md, D62 docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md).
- Extend the existing stand-in (stand_in_host.py; keep every test of tests/module/board/release/release/ passing) so that it records the attached files, answers secret_exists from a settable set of missing names (or a degradation), and answers release_assets. Add fixtures to conftest.py if needed. The folder holds 5 files, so the new tests go in definition/.
- test_definition.py: --list shows 1.0.0 reached once P2's last ticket is merged and no workflow started (AC1); a decline starts nothing and returns 0, and an agent is refused (AC3); a pending release raises SEReleaseNotReached naming the tickets left, with nothing started (AC4); no version proposes the first reached one, and the second's version raises SEReleaseOutOfOrder (AC5); no releases page behaves as today, with the same lines and calls as the existing test_host.py (AC15).
- test_summary.py: the step-4 lines before the confirmation; --dry-run prints the build and publish commands and starts nothing (AC6); a missing or unknown secret raises SEReleaseSecretMissing naming the credential-key before any confirmation or start (AC7).
Build the sample roadmap, releases page and Git repository in a temporary folder as tests/module/board/release/definition/listing/helpers.py does, and use a stand-in pack through the packs parameter. Use asyncio.run.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.release, class ReleaseFlow(BoardFlow). The constructor and async def release(self) -> int keep their signatures. New ClassVars:
- DEFINITION_LINE: ClassVar[str] = "{version}  {name}  {state}": printed when the release of a definition ends, with state failed after a failing suite, build or run, and released once the followed run succeeded or a local release wrote its files.
- PUBLISH_LINE: ClassVar[str] = "Not done: publish {name}: {command}": printed for each publication a local release leaves to the person.
Behaviour of release(); the listing and the agent refusal are unchanged:
1. It reads ReleaseListing(root, config, console).statuses(). None means no release defined (or a refused page), and the version is chosen as today. With no artefact declared either, the flow prints and writes exactly what it does today.
2. ReleaseChoice().choose(statuses, self.version). SEReleaseNotReached and SEReleaseOutOfOrder propagate before anything is started, approved or written. The chosen definition's version is the release's version. With no version and none reached, it is UC-F6-06's next minor version.
3. After the PLAN line of today, it prints ReleaseSummary().lines(version, definition, ReleaseListing.tickets(definition) or [], changes, the selected artefacts of release.artefacts), when there is a definition or a declared artefact. With dry_run it passes as commands ArtefactSteps().steps(...) plus ArtefactPublication().publish_steps(...) for the version, then returns 0 with nothing started.
4. On a host with workflows and without --local, before the confirmation, it asks adapter.secret_exists(ArtefactPublication().secret_name(key)) for every key of ArtefactPublication().credential_keys(config). False or a Degradation raises SEReleaseSecretMissing naming the credential-key, and nothing is started. A decline prints DECLINED and returns 0. After the followed run it prints DEFINITION_LINE with released, or with failed before SEReleaseSuiteFailed propagates. When the definition's tag already exists (a release left incomplete after its tag), it asks the confirmation and starts the workflow again with the same input, so that only what is missing is attached or published.
5. A local release (plain Git, or --local by a person): it runs the suites, then ArtefactBuild through ArtefactBuildFactory(run_steps=True) into ReleaseHostJob.out_dir(version), with ReleaseChoice().artefact_names(definition), then ReleaseDocuments.write(&lt;record with definition and the artefacts' records>, reports, definition, tickets). A failing suite, SEReleaseBuildFailed, SEArtefactVersionMismatchError or SEArtefactFileMissingError leaves no document written, prints DEFINITION_LINE with failed, and propagates. Then come the NOT_DONE lines and COMMANDS of today, then one PUBLISH_LINE per step of ArtefactPublication().publish_steps.
6. The host's release job (self.local with the host's CI_FLAG set): with the tag absent, ReleaseHostJob.gather and then the documents, with no build step run because the workflow ran them. With the tag present and HSCAFFOLD_RELEASE_ARTEFACT empty, ReleaseHostJob.attach. With it set, ReleaseHostJob.publish of that artefact.
The stand-in of tests/module/board/release/release/stand_in_host.py records the attached files, answers secret_exists(name) with False for the names of a settable set (or a Degradation when asked to), and answers release_assets(tag) with the names attached. Errors come from hscaffold.module.board.release.exception.

### <a id="k19"></a>K19: Tests: the release flow building, attaching and publishing artefacts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K37](#k37) |

**Files** (only this task may change them in its wave):

- `tests/module/board/release/release/artefact/test_host.py`
- `tests/module/board/release/release/artefact/test_local.py`
- `tests/module/board/release/release/artefact/test_publication.py`
- `tests/module/board/release/release/artefact/asset_host.py`
- `tests/module/board/release/release/artefact/stand_in_pack.py`

**Done when:** `uv run pytest tests/module/board/release/release/artefact -n 2` collects every test, and they fail only because the pinned behaviour is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Test ReleaseFlow.release() with artefacts: AC2, AC8, AC9, AC10, AC11, AC13, AC14 and AC16 of docs/tickets/T9.66/TICKET.md (UC-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, FL-F6-03 docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md, E-F6-03 docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md, REQ-T02-07 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, platforms docs/specs/05-non-functional/platforms.md#measure).
- asset_host.py: one stand-in GitHostAdapter class of your own. Subclass the current tests.module.board.release.release.stand_in_host class and override _attach_assets, release_assets and secret_exists; another task changes that file in parallel.
- stand_in_pack.py: a stand-in Python-like pack that builds a real minimal wheel at the version and publishes it by copying into a local index folder.
- test_host.py, the host job (local with the CI_FLAG set):
  - with the tag absent, the files are gathered, ARTEFACTS.md and the note list each file with its SHA-256, and no build runs (AC2);
  - with the tag present, the files are attached to v1.0.0 and an artefact with no publish-to is sent nowhere else (AC9);
  - with HSCAFFOLD_RELEASE_ARTEFACT, that artefact is published.
- test_publication.py: a publication that failed runs again and publishes only that artefact, with nothing attached twice (AC10); the same version with the same checksum counts as published, and with another one it is refused with nothing overwritten (AC11).
- test_local.py, plain Git:
  - the artefacts are built into release.artefacts-dir, the note is written, the merge, tag and every publication are listed as not done with their commands, and the definition is released (AC13);
  - a failing build or a wheel of another version leaves no document, no tag and no branch, and prints the definition failed (AC8);
  - no artefact declared, or a definition saying none, builds and publishes nothing and the note says No artefact was built. (AC14);
  - two builds of one tree give the same list and names (AC16).
The real Python pack may be used where `uv` is on PATH (skip otherwise). Use asyncio.run.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.release, class ReleaseFlow(BoardFlow). The constructor and async def release(self) -> int keep their signatures. New ClassVars:
- DEFINITION_LINE: ClassVar[str] = "{version}  {name}  {state}": printed when the release of a definition ends, with state failed after a failing suite, build or run, and released once the followed run succeeded or a local release wrote its files.
- PUBLISH_LINE: ClassVar[str] = "Not done: publish {name}: {command}": printed for each publication a local release leaves to the person.
Behaviour of release(); the listing and the agent refusal are unchanged:
1. It reads ReleaseListing(root, config, console).statuses(). None means no release defined (or a refused page), and the version is chosen as today. With no artefact declared either, the flow prints and writes exactly what it does today.
2. ReleaseChoice().choose(statuses, self.version). SEReleaseNotReached and SEReleaseOutOfOrder propagate before anything is started, approved or written. The chosen definition's version is the release's version. With no version and none reached, it is UC-F6-06's next minor version.
3. After the PLAN line of today, it prints ReleaseSummary().lines(version, definition, ReleaseListing.tickets(definition) or [], changes, the selected artefacts of release.artefacts), when there is a definition or a declared artefact. With dry_run it passes as commands ArtefactSteps().steps(...) plus ArtefactPublication().publish_steps(...) for the version, then returns 0 with nothing started.
4. On a host with workflows and without --local, before the confirmation, it asks adapter.secret_exists(ArtefactPublication().secret_name(key)) for every key of ArtefactPublication().credential_keys(config). False or a Degradation raises SEReleaseSecretMissing naming the credential-key, and nothing is started. A decline prints DECLINED and returns 0. After the followed run it prints DEFINITION_LINE with released, or with failed before SEReleaseSuiteFailed propagates. When the definition's tag already exists (a release left incomplete after its tag), it asks the confirmation and starts the workflow again with the same input, so that only what is missing is attached or published.
5. A local release (plain Git, or --local by a person): it runs the suites, then ArtefactBuild through ArtefactBuildFactory(run_steps=True) into ReleaseHostJob.out_dir(version), with ReleaseChoice().artefact_names(definition), then ReleaseDocuments.write(&lt;record with definition and the artefacts' records>, reports, definition, tickets). A failing suite, SEReleaseBuildFailed, SEArtefactVersionMismatchError or SEArtefactFileMissingError leaves no document written, prints DEFINITION_LINE with failed, and propagates. Then come the NOT_DONE lines and COMMANDS of today, then one PUBLISH_LINE per step of ArtefactPublication().publish_steps.
6. The host's release job (self.local with the host's CI_FLAG set): with the tag absent, ReleaseHostJob.gather and then the documents, with no build step run because the workflow ran them. With the tag present and HSCAFFOLD_RELEASE_ARTEFACT empty, ReleaseHostJob.attach. With it set, ReleaseHostJob.publish of that artefact.
The stand-in of tests/module/board/release/release/stand_in_host.py records the attached files, answers secret_exists(name) with False for the names of a settable set (or a Degradation when asked to), and answers release_assets(tag) with the names attached. Errors come from hscaffold.module.board.release.exception.

### <a id="k20"></a>K20: The release artefact record model, its enums and exceptions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K21](#k21), [K29](#k29), [K30](#k30) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/board/release/artefact/record/__init__.py`
- `src/hscaffold/model/module/board/release/artefact/record/record.py`
- `src/hscaffold/model/module/board/release/artefact/record/enums.py`
- `src/hscaffold/model/module/board/release/artefact/record/exception/__init__.py`
- `src/hscaffold/model/module/board/release/artefact/record/exception/release_artefact_record_exceptions.py`

**Done when:** `uv run pytest tests/model/module/board/release/artefact/record -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src tests` and `uv run mypy src` report nothing on the new files.

**Brief:**

Create the per-artefact record of a release that E-F6-03 lists (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md), exactly as the interface pins it. Follow AGENT.md: Pydantic models (D37), one validator per field raising its own exception, mode="before", no @classmethod, no logging in model/, kebab-case enum values (D38), and the grouped exception file with its sorted re-export. Model it on src/hscaffold/model/module/board/release/record/record.py and artefact/file/file.py.

Interface (the tests and the code meet on it): Module hscaffold.model.module.board.release.artefact.record.enums (file src/hscaffold/model/module/board/release/artefact/record/enums.py):
- @unique class ArtefactState(StrEnum): ATTACHED = "attached", BUILT = "built", FAILED = "failed", PUBLISHED = "published".
- @unique class PublicationDecision(StrEnum): PUBLISH = "publish", REFUSE = "refuse", SKIP = "skip".
Module hscaffold.model.module.board.release.artefact.record.record:
- class ReleaseArtefactRecord(BaseModel): one built file of a release's artefact (E-F6-03). model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=False), as ReleaseRecord has.
  - SHA256_PATTERN: ClassVar[str] = r"[0-9a-f]{64}"
  - name: str (required; stripped; a non-string or an empty one raises SEReleaseArtefactRecordInvalidName)
  - kind: ArtefactKind (required; hscaffold.model.core.config.release.enums.ArtefactKind or its exact value; else SEReleaseArtefactRecordInvalidKind)
  - file: str (required; a relative POSIX path of a file, checked with RelativePath().is_relative(value, allow_root=False) of hscaffold.model.extension.pack.relative.path.path; stripped; else SEReleaseArtefactRecordInvalidFile)
  - sha256: str (required; stripped and lower-cased, must fully match SHA256_PATTERN; else SEReleaseArtefactRecordInvalidSha256)
  - publish_to: Optional[str] = None (alias publish-to; stripped; a non-string or an empty string raises SEReleaseArtefactRecordInvalidPublishTo)
  - address: Optional[str] = None (where the file is attached or published; stripped; a non-string or an empty string raises SEReleaseArtefactRecordInvalidAddress)
  - state: ArtefactState = ArtefactState.BUILT (None becomes BUILT; an ArtefactState or its exact value; else SEReleaseArtefactRecordInvalidState)
  - A missing required field is refused by its own exception: a mode="before" model validator sets it to None first, as ReleaseRecord.validate_required does.
Module hscaffold.model.module.board.release.artefact.record.exception (__init__.py re-exports every exception in a sorted __all__), defined in release_artefact_record_exceptions.py: SEInvalidReleaseArtefactRecordException(SEInvalidModelException, imported as release_record_exceptions.py imports it) first, then SEReleaseArtefactRecordInvalidAddress, SEReleaseArtefactRecordInvalidFile, SEReleaseArtefactRecordInvalidKind, SEReleaseArtefactRecordInvalidName, SEReleaseArtefactRecordInvalidPublishTo, SEReleaseArtefactRecordInvalidSha256, SEReleaseArtefactRecordInvalidState, each a subclass of SEInvalidReleaseArtefactRecordException.

### <a id="k22"></a>K22: create_release with assets, release_assets and secret_exists on the Git host interface

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27), [K39](#k39), [K35](#k35), [K42](#k42) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/host.py`
- `tests/contract/mcp/server/fake/host.py`
- `tests/module/board/publication/publication/stand_in_host.py`

**Done when:** `uv run pytest tests/extension/adapter/git/host/asset tests/contract tests/module/board/publication -n 2` passes, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Extend GitHostAdapter as the interface pins it: I-T03-01 create_release(tag, notes, assets) (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, docs/technical/interfaces/git-host.md#reserved-operations), plus the two optional reads. A host that does not override them degrades and never raises, so every existing adapter and stand-in keeps working, and OPERATIONS, the contract and the interface version do not change. Update the two test stand-ins that override the public create_release so that they take and pass on the assets parameter. Follow AGENT.md: the banners, async after sync, a WARNING log on each degradation, Google docstrings, and Sequence and Path from typing and pathlib.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC). OPERATIONS, RESERVED_OPERATIONS, CAPABILITY_OPERATIONS, INTERFACE_VERSION and CONTRACT are unchanged, and so is the abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation].
- def create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]: calls self.check_caller("create_release") first, so an agent gets SEGitHostReservedError and nothing else runs. Then it calls self._create_release(tag, notes). Then, when assets holds at least one path, it calls self._attach_assets(tag, list(assets)), whatever _create_release returned. It returns the Degradation of _create_release when there is one, else the one of _attach_assets, else None. With assets None or empty it does exactly what it does today.
- def _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]: not abstract. By default it logs a WARNING and returns Degradation(operation="create_release", reason="&lt;DISPLAY_NAME, or ID when it is empty> attaches no file to a release.", instead="Attach &lt;the file names, comma-separated, in the order given> to the release &lt;tag> by hand.").
- def release_assets(self, tag: str) -> Union[List[str], Degradation]: not abstract and not in OPERATIONS. It gives the names of the files attached to the host's release of the tag, sorted. By default it returns Degradation(operation="release_assets", reason="&lt;DISPLAY_NAME or ID> lists no file of a release.", instead="Check the files of the release &lt;tag> on the host.").
- def secret_exists(self, name: str) -> Union[bool, Degradation]: not abstract, not in OPERATIONS and not reserved (it reads a name, never a value). It says whether the host's CI holds a secret or variable of that exact name. By default it returns Degradation(operation="secret_exists", reason="&lt;DISPLAY_NAME or ID> cannot say whether the secret &lt;name> exists.", instead="Check that the secret &lt;name> exists on the host.").
The test stand-ins that override the public create_release take the new assets parameter and pass it to super().

### <a id="k23"></a>K23: The byte upload of the Git host HTTP client

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K24](#k24), [K25](#k25), [K26](#k26), [K39](#k39) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/http/git.py`

**Done when:** `uv run pytest tests/extension/adapter/http/git/upload -n 2` passes. The existing tests of tests/extension/adapter/git pass. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Add GitHostClient.upload and UPLOAD_HOSTS as pinned, built on HttpClient._send and the existing answer handling of git.py. The token must never be sent to a host outside the API's own host and UPLOAD_HOSTS (security docs/specs/05-non-functional/security.md#measure; I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations). Do not change src/hscaffold/extension/adapter/http/client.py or guard.py: T9.24 holds them. Log only the operation, the method, the host and the size.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):
- UPLOAD_HOSTS: ClassVar[Tuple[str, ...]] = (): the host names, besides the API address's own host, that may receive an upload with the token.
- def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue: sends data with method ("POST" or "PUT") to the absolute url, with the client's headers and the token, and with Content-Type set to content_type.
  - When the url's scheme is not the API address's scheme, or its host is neither the API address's host nor in UPLOAD_HOSTS, it raises SEGitHostRefusedError before anything is sent, so the token never goes to another host.
  - An answer that is no success raises the same error that request() raises for that status.
  - It returns the decoded JSON body, or None for an empty body.
  - It logs only the operation, the method, the host and the size in bytes, never the bytes or the token.

### <a id="k28"></a>K28: The new errors of the release flow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K09](#k09) | [K29](#k29), [K30](#k30), [K33](#k33), [K37](#k37), [K38](#k38) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/release/exception/release_errors.py`
- `src/hscaffold/module/board/release/exception/__init__.py`

**Done when:** `uv run pytest tests/module/board/release/exception -n 2` passes, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Add the six errors of the release flow to release_errors.py, in name order after the base, each with its EXIT_CODE and a docstring in AGENT.md's exception style ('Raised when ...'), and re-export them in the sorted __all__. Specs: UC-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, BR-F6-10 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.exception.release_errors, re-exported by hscaffold.module.board.release.exception in its sorted __all__. Each new error is a subclass of SEReleaseError, is built as SEError(message, action), and has EXIT_CODE: ClassVar[ExitCode]:
- SEReleaseBuildFailed (ExitCode.FAILURE): a version or build step of an artefact failed.
- SEReleaseNotReached (ExitCode.FAILURE): the step of the release asked for is not reached. Its message names the tickets left.
- SEReleaseOutOfOrder (ExitCode.USAGE): an earlier reached release of the page is not released yet. Its message names that version.
- SEReleasePublicationFailed (ExitCode.FAILURE): the publish command of an artefact failed.
- SEReleasePublicationRefused (ExitCode.FAILURE): the same version is on the index or registry with another checksum, and nothing is overwritten.
- SEReleaseSecretMissing (ExitCode.FAILURE): the secret of an artefact is missing. Its message names the credential-key.
The existing errors are unchanged, and the classes are in name order after SEReleaseError.

### <a id="k21"></a>K21: The release record's definition and artefacts, and the definition states failed and releasing

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K20](#k20) | [K32](#k32), [K33](#k33), [K38](#k38) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/board/release/record/record.py`
- `src/hscaffold/model/module/board/release/record/exception/release_record_exceptions.py`
- `src/hscaffold/model/module/board/release/record/exception/__init__.py`
- `src/hscaffold/model/module/board/release/definition/enums.py`

**Done when:** `uv run pytest tests/model/module/board/release -n 2` and `uv run pytest tests/module/board/release/definition -n 2` pass, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Add the `definition` and `artefacts` fields of E-F6-03 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md) to ReleaseRecord, with their exceptions. Add the states `failed` and `releasing` of E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md) to ReleaseDefinitionState, sorted, listed under Attributes. Change nothing else of either model. Follow AGENT.md's Pydantic and exception rules.

Interface (the tests and the code meet on it): Module hscaffold.model.module.board.release.record.record, class ReleaseRecord(BaseModel): every field and validator kept. Two fields are added after pull_requests and before state:
- definition: Optional[str] = None (alias definition; the version of the release definition the release makes, None for a release by hand; stripped; a non-string, an empty string, or a value that is not equal to version raises SEReleaseRecordInvalidDefinition)
- artefacts: List[ReleaseArtefactRecord] = [] (ReleaseArtefactRecord of hscaffold.model.module.board.release.artefact.record.record; None becomes []; a non-list, an item that is neither a ReleaseArtefactRecord nor a dict, or two records with the same file raise SEReleaseRecordInvalidArtefacts)
Module hscaffold.model.module.board.release.record.exception: release_record_exceptions.py gains SEReleaseRecordInvalidArtefacts(SEInvalidReleaseRecordException) and SEReleaseRecordInvalidDefinition(SEInvalidReleaseRecordException), in name order after the base, and __init__.py re-exports them in its sorted __all__.
Module hscaffold.model.module.board.release.definition.enums, @unique class ReleaseDefinitionState(StrEnum) gains FAILED = "failed" (the last release run of the definition failed before its tag) and RELEASING = "releasing" (a release run of the definition is going on). Its members are FAILED, PENDING, REACHED, RELEASED, RELEASING, and their Attributes docstring lists each one.
ReleaseArtefactRecord (already pinned by its own task): fields name: str, kind: ArtefactKind, file: str, sha256: str, publish_to: Optional[str] = None, address: Optional[str] = None, state: ArtefactState = ArtefactState.BUILT.

### <a id="k24"></a>K24: The GitHub release with its files attached

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K22](#k22), [K23](#k23) | [K39](#k39), [K37](#k37) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/github/release/__init__.py`
- `src/hscaffold/extension/adapter/git/github/release/release.py`
- `src/hscaffold/extension/adapter/git/github/github.py`
- `src/hscaffold/extension/adapter/git/github/client/client.py`
- `tests/contract/git/host/github/recording/contract.json`
- `tests/extension/adapter/git/github/github/repository/test_tracking.py`

**Done when:** `uv run pytest tests/extension/adapter/git/github -n 2` passes, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create the GitHub release code, which creates the release once, attaches the files as release assets and never uploads one twice (BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, docs/technical/adapters/github.md#operations-reserved-to-a-person, REQ-T02-07 criterion 8 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md). Wire it into GitHubAdapter and set UPLOAD_HOSTS on GitHubClient. The adapter imports the engine's interfaces, never another adapter (pack-adapter-imports). Log every refusal at WARNING, and ERROR before each raise.

Interface (the tests and the code meet on it): It is built on GitHostClient.upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue of hscaffold.extension.adapter.http.git.
Module hscaffold.extension.adapter.git.github.release.release, class GitHubRelease:
- UPLOAD_CONTENT_TYPE: ClassVar[str] = "application/octet-stream"
- def __init__(self, client: GitHubClient, repository: str, logger: Optional[Logger] = None) -> None. client is the GitHubClient of hscaffold.extension.adapter.git.github.client.client, and repository is the "repos/&lt;owner>/&lt;name>" path that GitHubAdapter._repository gives.
- def create(self, tag: str, notes: str) -> None: GET &lt;repository>/releases/tags/&lt;tag>. On SEGitHostNotFoundError it POSTs &lt;repository>/releases with {"tag_name": tag, "name": tag, "body": notes}. An existing release is kept unchanged, never replaced (BR-F6-11).
- def names(self, tag: str) -> List[str]: the names of the assets of the release of the tag, sorted, or [] when the release does not exist.
- def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]: reads the release's upload_url, with its "{?name,label}" part removed. It uploads each file whose name is not attached yet, in the order given, with client.upload("create_release", "POST", &lt;upload_url>?name=&lt;the URL-quoted file name>, UPLOAD_CONTENT_TYPE, &lt;the file's bytes>). A file already attached is skipped, so nothing is uploaded twice. An upload refused with an SEGitHostError leaves the next files to be tried. Once every file was tried it returns Degradation(operation="create_release", reason="GitHub refused the file &lt;names> of the release &lt;tag>.", instead="Attach &lt;names> to the release &lt;tag> by hand."), or None when every file is attached.
- def secret_exists(self, name: str) -> bool: GET &lt;repository>/actions/secrets/&lt;name>. It returns True when found and False on SEGitHostNotFoundError.
Module hscaffold.extension.adapter.git.github.client.client, class GitHubClient: UPLOAD_HOSTS = ("uploads.github.com",) for public GitHub. An enterprise site uploads to its own host, which is the API's host.
Module hscaffold.extension.adapter.git.github.github, class GitHubAdapter: _create_release(tag, notes) calls GitHubRelease.create. It overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], release_assets(self, tag: str) -> Union[List[str], Degradation] and secret_exists(self, name: str) -> Union[bool, Degradation], each through GitHubRelease. The base create_release(tag, notes, assets) of GitHostAdapter keeps its caller check, so an agent is refused.

### <a id="k25"></a>K25: The GitLab release with its files as release links

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K22](#k22), [K23](#k23) | [K39](#k39), [K37](#k37), [K42](#k42) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/gitlab/release/__init__.py`
- `src/hscaffold/extension/adapter/git/gitlab/release/release.py`
- `src/hscaffold/extension/adapter/git/gitlab/gitlab.py`
- `tests/contract/git/host/gitlab/cassette/contract.yaml`

**Done when:** `uv run pytest tests/extension/adapter/git/gitlab -n 2` passes, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create the GitLab release code: the release created once, each file uploaded to the project's generic package registry and linked to the release, never twice (I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, REQ-T02-07 criterion 8 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). Wire it into GitLabAdapter, whose self.api is the GitLabApi. Import no other adapter.

Interface (the tests and the code meet on it): It is built on GitHostClient.upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue of hscaffold.extension.adapter.http.git.
Module hscaffold.extension.adapter.git.gitlab.release.release, class GitLabRelease:
- PACKAGE_NAME: ClassVar[str] = "release"
- UPLOAD_CONTENT_TYPE: ClassVar[str] = "application/octet-stream"
- def __init__(self, api: GitLabApi, logger: Optional[Logger] = None) -> None. api is the GitLabApi of hscaffold.extension.adapter.git.gitlab.client.client.
- def create(self, tag: str, notes: str) -> None: GET the project's releases/&lt;tag>. On SEGitHostNotFoundError it POSTs releases with {"tag_name": tag, "description": notes}. An existing release is kept unchanged.
- def names(self, tag: str) -> List[str]: the names of the release's asset links, sorted, or [] when the release does not exist.
- def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]: for each file whose name has no link yet, it PUTs the file's bytes, through api.upload with UPLOAD_CONTENT_TYPE, to the project's packages/generic/&lt;PACKAGE_NAME>/&lt;the tag without its leading v>/&lt;file name>. Then it POSTs releases/&lt;tag>/assets/links with {"name": &lt;file name>, "url": &lt;the address of that package file>, "link_type": "package"}. A file that is already linked is skipped. Once every file was tried, refusals give Degradation(operation="create_release", reason="GitLab refused the file &lt;names> of the release &lt;tag>.", instead="Attach &lt;names> to the release &lt;tag> by hand."). It returns None when every file is linked.
- def secret_exists(self, name: str) -> bool: GET the project's variables/&lt;name>. It returns True when found and False on SEGitHostNotFoundError.
Module hscaffold.extension.adapter.git.gitlab.gitlab, class GitLabAdapter: _create_release(tag, notes) calls GitLabRelease.create. It overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], release_assets(self, tag: str) -> Union[List[str], Degradation] and secret_exists(self, name: str) -> Union[bool, Degradation], each through GitLabRelease.

### <a id="k26"></a>K26: The Bitbucket Downloads of a release's files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K07](#k07), [K22](#k22), [K23](#k23) | [K39](#k39), [K37](#k37) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/bitbucket/release/__init__.py`
- `src/hscaffold/extension/adapter/git/bitbucket/release/release.py`
- `src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py`

**Done when:** `uv run pytest tests/extension/adapter/git/bitbucket -n 2` passes, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create the Bitbucket release code: the files uploaded to the repository's Downloads as multipart form data, never twice, and pipeline variables looked up by key (I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, REQ-T02-07 criterion 8 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). Wire it into BitbucketAdapter, whose self.api is the BitbucketApi. Bitbucket's _create_release keeps its degradation. Import no other adapter.

Interface (the tests and the code meet on it): It is built on GitHostClient.upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue of hscaffold.extension.adapter.http.git.
Module hscaffold.extension.adapter.git.bitbucket.release.release, class BitbucketDownloads:
- FIELD: ClassVar[str] = "files"
- def __init__(self, api: BitbucketApi, logger: Optional[Logger] = None) -> None. api is the BitbucketApi of hscaffold.extension.adapter.git.bitbucket.client.client.
- def names(self) -> List[str]: the names of the files in the repository's Downloads (GET the repository's downloads, every page), sorted.
- def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]: POSTs each file whose name is not in Downloads to the repository's downloads, through api.upload. The body is multipart/form-data with one part named FIELD, whose filename is the file's name, and the content type is "multipart/form-data; boundary=&lt;a boundary absent from the bytes>". A file already there is skipped. Once every file was tried, refusals give Degradation(operation="create_release", reason="Bitbucket refused the file &lt;names> of the release &lt;tag>.", instead="Upload &lt;names> to the Downloads of the repository by hand."). It returns None when every file is there.
- def secret_exists(self, name: str) -> bool: True when a repository pipeline variable (GET the repository's pipelines_config/variables, every page) has the key name, else False.
Module hscaffold.extension.adapter.git.bitbucket.bitbucket, class BitbucketAdapter: _create_release still returns its degradation, since Bitbucket has no releases. It overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], which uploads to Downloads, release_assets(self, tag: str) -> Union[List[str], Degradation], which gives the names in Downloads, and secret_exists(self, name: str) -> Union[bool, Degradation], each through BitbucketDownloads.

### <a id="k27"></a>K27: Plain Git: attach nothing, read no secret

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K08](#k08), [K22](#k22) | [K39](#k39), [K37](#k37) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/plain/plain.py`

**Done when:** `uv run pytest tests/extension/adapter/git/plain -n 2` passes, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Override the three new methods in PlainGitAdapter so that plain Git gives its off degradations and attaches nothing (I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations; UC-F6-11 alternative flow 4 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). Use the existing self.off(...) helper.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.git.plain.plain, class PlainGitAdapter: overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], which returns self.off("create_release"); release_assets(self, tag: str) -> Union[List[str], Degradation], which returns self.off("release_assets"); and secret_exists(self, name: str) -> Union[bool, Degradation], which returns self.off("secret_exists"). So create_release(tag, notes, assets) of GitHostAdapter on plain Git gives the off degradation of create_release and attaches nothing.

### <a id="k29"></a>K29: The publication decision, the publish steps and the folder index

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K10](#k10), [K20](#k20), [K28](#k28) | [K31](#k31), [K34](#k34), [K36](#k36), [K38](#k38) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/release/publish/__init__.py`
- `src/hscaffold/module/board/release/publish/publish.py`
- `src/hscaffold/module/board/release/publish/index/__init__.py`
- `src/hscaffold/module/board/release/publish/index/index.py`
- `src/hscaffold/module/board/release/publish/index/folder/__init__.py`
- `src/hscaffold/module/board/release/publish/index/folder/folder.py`

**Done when:** `uv run pytest tests/module/board/release/publish/test_publish.py tests/module/board/release/publish/index -n 2` passes, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create ArtefactPublication, the abstract ArtefactIndex and FolderIndex as pinned (REQ-T02-07 criteria 5, 8 and 9 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, UC-F6-11 alternative flow 5 and error flow 8 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). Nothing here runs a process: the publish steps are data, as ArtefactSteps' are (src/hscaffold/module/board/release/artefact/step/step.py). Reuse that class's pack lookup rules rather than copying them; a small shared helper is fine if needed. Branch on ArtefactKind with match/case. Hash with ArtefactChecksums' chunked reading, and read files off the event loop.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.publish.publish, class ArtefactPublication:
- IMAGE_PUSH: ClassVar[Tuple[str, ...]] = ("docker", "push")
- PUBLISH_PREFIX: ClassVar[str] = "publish-"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def decide(self, local_sha256: str, remote_sha256: Optional[str]) -> PublicationDecision: None gives PUBLISH, an equal checksum ignoring case gives SKIP, and a different one gives REFUSE. PublicationDecision is from hscaffold.model.module.board.release.artefact.record.enums.
- def secret_name(self, credential_key: str) -> str: upper case, with every character outside A-Z, 0-9 and _ turned into _, so "pypi-token" gives "PYPI_TOKEN".
- def credential_keys(self, config: HarnessConfig) -> List[str]: the credential_key of each artefact of release.artefacts that has a publish_to and a credential_key, once each, in order. It returns [] without a release section.
- def publish_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]: one CiStep per artefact with a publish_to, in the order of release.artefacts, named PUBLISH_PREFIX + name.
  - A package runs its pack's ReleaseArtefact.publish, in the working folder that ArtefactSteps gives its build step.
  - An image runs IMAGE_PUSH + ["&lt;registry>/&lt;image>:&lt;version>"], or "&lt;image>:&lt;version>" without a registry, in its folder.
  - A binary or an archive has no step: it is only attached to the host's release.
  - It returns [] without a release section. It raises SEReleaseVersionRefused for a version that is not x.y.z, and SEArtefactPackMissingError as ArtefactSteps does.
Module hscaffold.module.board.release.publish.index.index, class ArtefactIndex(ABC):
- @abstractmethod async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]: the SHA-256 of the file of the record's name on its publish_to at the version, or None when it is not there.
Module hscaffold.module.board.release.publish.index.folder.folder, class FolderIndex(ArtefactIndex):
- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
- def handles(self, publish_to: str) -> bool: True for a file:// address or a path (a relative one is read from root), and False for http, https and any other scheme.
- async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]: the lower-case SHA-256 of &lt;folder>/&lt;the last part of record.file> when that file exists. It returns None when the file does not exist, or when publish_to is None or not handled.
ReleaseArtefactRecord, of hscaffold.model.module.board.release.artefact.record.record, has the fields name, kind, file, sha256, publish_to, address and state.

### <a id="k30"></a>K30: The build of a release's artefacts, an AsyncRunnable with its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K11](#k11), [K20](#k20), [K28](#k28) | [K35](#k35), [K38](#k38) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/release/build/__init__.py`
- `src/hscaffold/module/board/release/build/build.py`
- `src/hscaffold/module/board/release/build/factory/__init__.py`
- `src/hscaffold/module/board/release/build/factory/factory.py`

**Done when:** `uv run pytest tests/module/board/release/build -n 2` passes, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create ArtefactBuild and ArtefactBuildFactory as pinned. They write the version, build the selected artefacts, gather their files into the artefacts folder, check their versions and record their SHA-256 (REQ-T02-07 criteria 5 to 7 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, UC-F6-11 error flows 5 and 6 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md, platforms docs/specs/05-non-functional/platforms.md#measure).
- Reuse T9.65's ArtefactSteps, ArtefactOutputs, ArtefactArchive, ArtefactVersionCheck and ArtefactChecksums of src/hscaffold/module/board/release/artefact/, and run processes only through FixedCommandFactory, as ReleaseSuites (src/hscaffold/module/board/release/suite/suite.py) does.
- Follow the lifecycle rules of AGENT.md: one runnable per run, built only by its factory; no step output logged or kept; names sorted POSIX paths, so they are the same on every system.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.build.build, class ArtefactBuild(AsyncRunnable):
- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, names: Optional[Sequence[str]] = None, run_steps: bool = True, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None. names holds the artefacts the release builds: None for every one of release.artefacts, [] for none. With run_steps False it only gathers the files that the workflow's steps already built. packs is the PackSet of hscaffold.module.setup.generation.pack.set, a new set when None.
- records: List[ReleaseArtefactRecord], set by run(): state BUILT, file relative to out_dir in POSIX form, publish_to from the artefact's configuration, sorted by file.
- checksum_file: Optional[Path]: out_dir / ArtefactChecksums.FILE_NAME once written, None when no artefact is selected.
- failed_step: Optional[str]: the name of the step that failed, else None.
- async def initialize(self) -> None: creates out_dir when an artefact is selected.
- async def run(self) -> None:
  - With run_steps, it runs the steps of ArtefactSteps().steps(&lt;the configuration of the selected artefacts only>, version, packs.packs(config)) in order, each through FixedCommandFactory(step.arguments, root / step.working_folder). At the first non-zero exit it sets failed_step and raises SEReleaseBuildFailed naming the step, and no later step runs.
  - It then gathers the files into out_dir: a package's files, found with ArtefactChecksums().find under its folder from the patterns of its pack's ReleaseArtefact.files and copied; a binary's ArtefactOutputs().collect; an archive's ArtefactArchive().make; and an image saved with docker image save --output &lt;out_dir>/&lt;name>-&lt;version>.tar &lt;image>:&lt;version>, run only with run_steps.
  - ArtefactVersionCheck().check(&lt;the package files>, version) raises SEArtefactVersionMismatchError for a file of another version.
  - Then it calls ArtefactChecksums().record per artefact and ArtefactChecksums().write(&lt;every record>, out_dir).
  - With no artefact selected, nothing runs and records stays []. Two runs on one tree give the same names: sorted POSIX paths, with no time or system in a name.
- async def close(self) -> None: safe after a failed or partial initialize.
Module hscaffold.module.board.release.build.factory.factory, class ArtefactBuildFactory(RunnableFactory[ArtefactBuild]):
- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, names: Optional[Sequence[str]] = None, run_steps: bool = True, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
- def create(self) -> ArtefactBuild: a new runnable, not yet initialised.
Errors: SEReleaseBuildFailed of hscaffold.module.board.release.exception; SEArtefactVersionMismatchError and SEArtefactFileMissingError of hscaffold.module.board.release.artefact.exception.

### <a id="k31"></a>K31: The publication run of one artefact, an AsyncRunnable with its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K12](#k12), [K29](#k29) | [K35](#k35), [K38](#k38) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/release/publish/run/__init__.py`
- `src/hscaffold/module/board/release/publish/run/run.py`
- `src/hscaffold/module/board/release/publish/run/factory/__init__.py`
- `src/hscaffold/module/board/release/publish/run/factory/factory.py`

**Done when:** `uv run pytest tests/module/board/release/publish/run -n 2` passes, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create ArtefactPublishRun and its factory as pinned. They publish one artefact after the tag, skip a file already on its index with the same checksum, and refuse one with another checksum, never overwriting it (REQ-T02-07 criterion 9 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, UC-F6-11 error flows 2, 7 and 8 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). The secret is read from the environment variable named by ArtefactPublication.secret_name and passed only to the process; it is never logged, printed or written (security docs/specs/05-non-functional/security.md#measure). Processes run through FixedCommandFactory with its environment parameter.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.publish.run.run, class ArtefactPublishRun(AsyncRunnable):
- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, records: Sequence[ReleaseArtefactRecord], name: str, index: Optional[ArtefactIndex] = None, environment: Optional[Mapping[str, str]] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None. name is the artefact to publish. index is FolderIndex(root) when None, and environment is os.environ when None.
- decision: Optional[PublicationDecision], set by run().
- published: List[ReleaseArtefactRecord]: the records of the artefact after run(). Their state is PUBLISHED, with address its publish_to, when the file was published now or skipped, and FAILED otherwise.
- async def initialize(self) -> None
- async def run(self) -> None:
  - For each record of the artefact it awaits index.sha256(record, version) and calls ArtefactPublication().decide(record.sha256, &lt;that remote checksum>).
  - Any REFUSE: decision is REFUSE, nothing runs, and SEReleasePublicationRefused names the file.
  - Every record SKIP: decision is SKIP and nothing runs.
  - Otherwise decision is PUBLISH, and the artefact's step of ArtefactPublication().publish_steps(config, version, packs.packs(config)), named "publish-&lt;name>", runs once through FixedCommandFactory(step.arguments, root / step.working_folder, environment).
  - The variable ArtefactPublication().secret_name(&lt;the artefact's credential_key>) must be set and not empty in environment, else SEReleaseSecretMissing names the credential-key and nothing runs.
  - A non-zero exit raises SEReleasePublicationFailed.
  - An artefact with no publish_to, or with no step, leaves decision None and published empty.
  - The secret's value is never logged or printed.
- async def close(self) -> None
Module hscaffold.module.board.release.publish.run.factory.factory, class ArtefactPublishRunFactory(RunnableFactory[ArtefactPublishRun]):
- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, records: Sequence[ReleaseArtefactRecord], name: str, index: Optional[ArtefactIndex] = None, environment: Optional[Mapping[str, str]] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
- def create(self) -> ArtefactPublishRun
ArtefactIndex(ABC), of hscaffold.module.board.release.publish.index.index, has @abstractmethod async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]. The errors come from hscaffold.module.board.release.exception.

### <a id="k32"></a>K32: The release note of a definition and ARTEFACTS.md

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K13](#k13), [K21](#k21) | [K35](#k35), [K40](#k40), [K37](#k37), [K38](#k38) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/release/document/document.py`
- `src/hscaffold/module/board/release/document/note/__init__.py`
- `src/hscaffold/module/board/release/document/note/note.py`
- `src/hscaffold/conf/templates/board/release/definition-notes.md`
- `src/hscaffold/conf/templates/board/release/artefacts.md`

**Done when:** `uv run pytest tests/module/board/release/document -n 2` passes, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create ReleaseNote and extend ReleaseDocuments.write as pinned. The note of a release made from a definition opens with its name and step, lists its tickets, changes, test summary and each artefact with its checksum and address. ARTEFACTS.md is written beside it, and a release with no artefact says so (UC-F6-11 step 9, alternative flow 3 and 'Files written', docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md; BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md; E-F6-03 docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md). A release with no definition and no artefact writes exactly today's files (D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), so notes.md and report.md stay unchanged and the new texts come from the two new templates (data placement: Markdown only in conf/templates/&lt;owner>/). Everything is still checked and rendered before the first byte is written, in UTF-8 with LF. Do not edit src/hscaffold/conf/README.md: K40 documents the two new templates there.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.document.note.note, class ReleaseNote:
- NO_ARTEFACT: ClassVar[str] = "No artefact was built."
- ATTACHED_ONLY: ClassVar[str] = "attached to the host's release"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def heading(self, definition: Optional[ReleaseDefinition]) -> str: "" for None, else "&lt;definition.name>, reached when &lt;definition.step joined by ', '> is done."
- def tickets(self, tickets: Sequence[BoardRecord]) -> str: one "- &lt;roadmap_id> &lt;title>" line per ticket, in the order given, joined by line feeds; "No ticket." for none.
- def artefacts(self, records: Sequence[ReleaseArtefactRecord]) -> str: one "- &lt;name> (&lt;kind value>): &lt;file>, SHA-256 &lt;sha256>, &lt;address, else publish_to, else ATTACHED_ONLY>" line per record, sorted by file, joined by line feeds; NO_ARTEFACT for none.
- def artefact_list(self, version: str, records: Sequence[ReleaseArtefactRecord]) -> str: the text of ARTEFACTS.md. It is "# Artefacts of v&lt;version>", a blank line, then the table "| Name | Kind | File | SHA-256 | Published to |" with its separator row "| --- | --- | --- | --- | --- |" and one row per record, sorted by file (the last cell is publish_to, else ATTACHED_ONLY). With no record, NO_ARTEFACT stands in place of the table. The text ends with one line feed.
Module hscaffold.module.board.release.document.document, class ReleaseDocuments:
- ARTEFACTS_FILE: ClassVar[str] = "ARTEFACTS.md"
- def artefacts_path(self, version: str) -> str: "docs/releases/v&lt;version>/ARTEFACTS.md"
- def write(self, record: ReleaseRecord, reports: Path, definition: Optional[ReleaseDefinition] = None, tickets: Sequence[BoardRecord] = ()) -> List[str]:
  - With definition None and record.artefacts empty, it writes the same files and bytes as today (D47).
  - Otherwise the release notes are filled from src/hscaffold/conf/templates/board/release/definition-notes.md, which takes the placeholders of notes.md plus heading, tickets and artefacts. ARTEFACTS.md is written from ReleaseNote().artefact_list(record.version, record.artefacts) in the same TextFile().replace_all.
  - The refusals, SEReleaseReportMissing and SEReleaseSuiteFailed, still come before any byte is written. The result is the sorted relative POSIX paths written.
  - paths(version) and changelog_section(record) are unchanged.
Types: ReleaseDefinition of hscaffold.model.module.board.release.definition.definition, BoardRecord of hscaffold.model.module.board.record.record, ReleaseArtefactRecord of hscaffold.model.module.board.release.artefact.record.record, and ReleaseRecord of hscaffold.model.module.board.release.record.record, which gains definition: Optional[str] and artefacts: List[ReleaseArtefactRecord].

### <a id="k33"></a>K33: The choice of the reached release and the statuses of the listing

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K14](#k14), [K21](#k21), [K28](#k28) | [K37](#k37), [K38](#k38) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/release/definition/choice/__init__.py`
- `src/hscaffold/module/board/release/definition/choice/choice.py`
- `src/hscaffold/module/board/release/definition/listing/listing.py`

**Done when:** `uv run pytest tests/module/board/release/definition tests/module/board/release/release/listing -n 2` passes, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create ReleaseChoice. Give ReleaseListing statuses() and tickets(), and make show() use statuses(), so that the listing and the release flow compute the states the same way, from local data, with nothing stored (UC-F6-11 trigger, alternative flows 1 and 2 and error flow 1, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md; BR-F6-10 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md; E-F6-05 docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md; FL-F6-03 'The definition is refused', docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md). show() must print and return exactly as today. Each raise is logged at ERROR, one sentence per line (the exception-and-log-messages skill).

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.definition.choice.choice, class ReleaseChoice:
- def __init__(self, logger: Optional[Logger] = None) -> None
- def choose(self, statuses: Sequence[ReleaseStatus], wanted: Optional[str]) -> Optional[ReleaseStatus]: statuses are in the order of the page.
  - With wanted None it returns the first status whose state is REACHED, or None when none is.
  - With wanted given, it returns None when no definition has that version (a release by hand, UC-F6-06), and the status when it is RELEASED.
  - A PENDING one raises SEReleaseNotReached, whose message names status.left joined by ', '.
  - A REACHED or FAILED one with a REACHED or FAILED status earlier in the page raises SEReleaseOutOfOrder naming that earlier version.
  - Otherwise it returns its status.
- def artefact_names(self, definition: Optional[ReleaseDefinition]) -> Optional[List[str]]: None when there is no definition, or when its artefacts is empty or holds only ReleaseDefinition.ALL; [] when it holds only ReleaseDefinition.NONE; else the names, in order.
Module hscaffold.module.board.release.definition.listing.listing, class ReleaseListing. show() prints and returns as today, now built on statuses().
- async def statuses(self) -> Optional[List[ReleaseStatus]]: None when the releases page does not exist, or when its check gives a finding (logged at WARNING, nothing printed); otherwise one status per definition, in page order, as show() lists them.
- def tickets(self, definition: ReleaseDefinition) -> List[BoardRecord]: the board records of the tickets of the definition's step (ReleaseSteps.tickets(definition.step_kind, definition.step)), in roadmap order; [] when the roadmap cannot be read.
Types: ReleaseStatus of hscaffold.model.module.board.release.definition.status.status; ReleaseDefinitionState, which gains FAILED and RELEASING; SEReleaseNotReached and SEReleaseOutOfOrder of hscaffold.module.board.release.exception.

### <a id="k34"></a>K34: The summary of what will be released

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K15](#k15), [K29](#k29) | [K37](#k37), [K38](#k38) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/release/summary/__init__.py`
- `src/hscaffold/module/board/release/summary/summary.py`

**Done when:** `uv run pytest tests/module/board/release/summary -n 2` passes, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create ReleaseSummary as pinned. It gives the lines the release prints before the confirmation, and with --dry-run the build and publish commands of each artefact: the version, the step and its tickets, the pull requests since the last tag, and each artefact with where it is published (UC-F6-11 step 4 and alternative flows 3 and 6, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md; BR-F6-10 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md). It returns lines and prints nothing itself. No secret appears in a line, only credential-key names.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.summary.summary, class ReleaseSummary:
- VERSION_LINE: ClassVar[str] = "Release {version}: {name}, reached when {step} is done."
- TICKET_LINE: ClassVar[str] = "  {id} {title}"
- PULL_LINE: ClassVar[str] = "  #{number} {title}"
- ARTEFACT_LINE: ClassVar[str] = "  {name} ({kind}): {target}"
- ATTACHED_ONLY: ClassVar[str] = "attached to the host's release"
- VERSION_STEPS: ClassVar[str] = "  version"
- COMMAND_LINE: ClassVar[str] = "    {step}: {command}"
- NO_ARTEFACT: ClassVar[str] = "No artefact is built."
- def __init__(self, logger: Optional[Logger] = None) -> None
- def lines(self, version: str, definition: Optional[ReleaseDefinition], tickets: Sequence[BoardRecord], changes: Sequence[ReleaseChange], artefacts: Sequence[ReleaseArtefactConfig], commands: Sequence[CiStep] = ()) -> List[str]: the lines, in this order:
  - VERSION_LINE, only with a definition (step is definition.step joined by ', ');
  - one TICKET_LINE per ticket (roadmap_id, title);
  - one PULL_LINE per change with a number;
  - one ARTEFACT_LINE per artefact, in order (kind is its value, target its publish_to or ATTACHED_ONLY), or the single NO_ARTEFACT line when artefacts is empty;
  - with commands (a dry run), VERSION_STEPS followed by one COMMAND_LINE per step whose name starts with neither "build-" nor "publish-". Each step named build-&lt;name> or publish-&lt;name> gives a COMMAND_LINE right after the ARTEFACT_LINE of &lt;name> (step is the step's name, command shlex.join(step.arguments)).
Types: ReleaseArtefactConfig of hscaffold.model.core.config.release.artefact.config, CiStep of hscaffold.model.extension.pack.ci.step.step, ReleaseChange of hscaffold.model.module.board.release.change.change, ReleaseDefinition of hscaffold.model.module.board.release.definition.definition, and BoardRecord of hscaffold.model.module.board.record.record.

### <a id="k36"></a>K36: The rendered release workflow with the artefacts' steps

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K17](#k17), [K29](#k29) | [K40](#k40) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/generation/pipeline/render.py`
- `src/hscaffold/module/setup/generation/pipeline/release/__init__.py`
- `src/hscaffold/module/setup/generation/pipeline/release/release.py`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/release/job.yml`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/release/step.yml`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/release/publish.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/release/job.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/release/step.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/release/publish.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/release/job.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/release/step.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/release/publish.yml`

**Done when:** `uv run pytest tests/extension/adapter/git/pipeline tests/module/setup -n 2` passes, test_unchanged.py included, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Render the release workflow of each host with the artefacts' neutral steps in order: the version, the builds, the checksums, then after the tag the host's release with the files, then each publication with its secret read from the host by its credential-key (REQ-T02-07 criteria 8 and 10, docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md; REQ-T03-06 docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md; BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md; BR-F6-03 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md; UC-F6-11 'Files written', docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md).
- Put the logic in the new ReleaseJobRender and call it from PipelineRender._release only when artefacts are declared. With none, nothing in the output may change by one byte (the today/*.txt goldens), so leave every existing release.yml untouched.
- Hosts differ only by their templates: no branch on a host's name in code.
- The artefact job commits the manifests, CHANGELOG.md and docs/releases/v$VERSION, never the artefacts folder. Before the tag, it skips every step when the tag v$VERSION already exists, so that a run again only attaches and publishes what is missing.
- Each rendered workflow must pass HostSchema.
- Do not edit src/hscaffold/conf/README.md or src/hscaffold/module/setup/README.md: K40 documents the parts in both.

Interface (the tests and the code meet on it): Module hscaffold.module.setup.generation.pipeline.release.release, class ReleaseJobRender:
- FOLDER: ClassVar[str] = "release"
- JOB_PART: ClassVar[str] = "job.yml"
- STEP_PART: ClassVar[str] = "step.yml"
- PUBLISH_PART: ClassVar[str] = "publish.yml"
- SENTINEL_VERSION: ClassVar[str] = "9999.9999.9999"
- VERSION_VARIABLE: ClassVar[str] = "${VERSION}"
- def __init__(self, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
- def has_artefacts(self, config: HarnessConfig) -> bool: True when config.release names at least one artefact.
- def job(self, config: HarnessConfig, parts: Path, values: Dict[str, str]) -> str: "" when parts / FOLDER / JOB_PART does not exist. Otherwise it fills that part with values (the placeholders PipelineRender gives release.yml) plus four more:
  - "version-steps" and "build-steps": ArtefactSteps().version_steps and build_steps for SENTINEL_VERSION, each step filled from STEP_PART with name, folder, command and script, as PipelineRender fills step.yml, with SENTINEL_VERSION replaced by VERSION_VARIABLE;
  - "publish-steps": one PUBLISH_PART per step of ArtefactPublication().publish_steps, filled with name, artefact (the artefact's name) and secret (ArtefactPublication().secret_name of its credential_key, empty without one);
  - "artefacts-dir": release.artefacts-dir with &lt;version> replaced by VERSION_VARIABLE.
Module hscaffold.module.setup.generation.pipeline.render, class PipelineRender: render(config) and paths(config) keep their signatures. _release fills ReleaseJobRender().job(...) in place of release.yml when has_artefacts(config) is true and the host has a release/job.yml part. With no artefact declared, every rendered file is byte for byte today's.
Templates per host (github, gitlab, bitbucket), in src/hscaffold/conf/templates/adapter/git/&lt;host>/pipeline/release/:
- job.yml: the release job with artefacts. A first step tells whether the tag v$VERSION exists, and every step before the tag is skipped when it does. Then come the version steps and the build steps, then hscaffold release "$VERSION" --local (suites, version check, checksums, documents), then the release pull request, which commits only tracked changes, CHANGELOG.md and docs/releases/v$VERSION and never the artefacts folder, then the wait for its merge and the tag. Then hscaffold release "$VERSION" --local again, which makes the host's release with the files, then one publish.yml per publication, then the way back.
- step.yml: one neutral step of that job.
- publish.yml: one step running hscaffold release "$VERSION" --local, with HSCAFFOLD_RELEASE_ARTEFACT=&lt;artefact> and the variable &lt;secret> read from the host's secret of that name: ${{ secrets.&lt;secret> }} on GitHub, the masked CI/CD variable $&lt;secret> on GitLab, and the secured repository variable $&lt;secret> on Bitbucket.

### <a id="k39"></a>K39: READMEs of the Git host adapters and the Git host interface page

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K22](#k22), [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27) | [K42](#k42) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/README.md`
- `src/hscaffold/extension/adapter/git/github/README.md`
- `src/hscaffold/extension/adapter/git/gitlab/README.md`
- `src/hscaffold/extension/adapter/git/bitbucket/README.md`
- `src/hscaffold/extension/adapter/git/plain/README.md`
- `docs/technical/interfaces/git-host.md`
- `docs/technical/adapters/github.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git`, and the same for src/hscaffold/extension/adapter/git/github, .../gitlab, .../bitbucket and .../plain, print nothing.

**Brief:**

Document, in the shape of the readme skill (.claude/skills/readme/), with prose and Mermaid that match the code (TKT-29):
- create_release(tag, notes, assets) and the optional release_assets and secret_exists in the Git host README and in docs/technical/interfaces/git-host.md (its reserved operations);
- GitHostClient.upload and its allowed hosts;
- each adapter's release/ code: GitHub release assets, GitLab generic package and release links, Bitbucket Downloads, and plain Git's off degradations;
- the upload of the files by the engine, in docs/technical/adapters/github.md.
Link I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md) and REQ-T02-07 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md). Draw no graph and touch no .graphify/ folder.

### <a id="k35"></a>K35: The host's release job: gather, attach and publish after the tag

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K16](#k16), [K22](#k22), [K30](#k30), [K31](#k31), [K32](#k32) | [K37](#k37), [K38](#k38) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/release/job/__init__.py`
- `src/hscaffold/module/board/release/job/job.py`

**Done when:** `uv run pytest tests/module/board/release/job -n 2` passes, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create ReleaseHostJob as pinned. It is the part of a `--local` run in the host's release job that gathers the files the workflow built, creates the host's release with the files attached through create_release(tag, notes, assets), and publishes one artefact with its secret, all able to run again with nothing done twice (UC-F6-11 steps 8 and 11 and error flows 7 and 8, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md; FL-F6-03 docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md; BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md; I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations; D62 docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md). Build the runnables only through their factories. Call the adapter's synchronous methods through asyncio.to_thread, as ReleaseFlow does. Print through the TerminalConsole with LineKind, and never print or log a secret.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.job.job, class ReleaseHostJob:
- ARTEFACT_VARIABLE: ClassVar[str] = "HSCAFFOLD_RELEASE_ARTEFACT"
- VERSION_PLACEHOLDER: ClassVar[str] = "&lt;version>"
- ATTACHED_LINE: ClassVar[str] = "Attached {file} to {tag}."
- PUBLISHED_LINE: ClassVar[str] = "Published {file} to {target}."
- SKIPPED_LINE: ClassVar[str] = "Already published: {file} to {target}."
- def __init__(self, root: Path, config: HarnessConfig, adapter: GitHostAdapter, console: TerminalConsole, environment: Mapping[str, str], packs: Optional[PackSet] = None, index: Optional[ArtefactIndex] = None, logger: Optional[Logger] = None) -> None
- def out_dir(self, version: str) -> Path: root / config.release.artefacts_dir, with VERSION_PLACEHOLDER replaced by the version. It uses ReleaseConfig's default artefacts_dir when config.release is None.
- def artefact(self) -> Optional[str]: the stripped value of ARTEFACT_VARIABLE in environment, or None when it is unset or empty.
- async def gather(self, version: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]: awaits ArtefactBuildFactory(root, config, version, self.out_dir(version), names, run_steps=False, packs=packs).create().execute() and returns the runnable's records; [] without artefacts.
- async def attach(self, version: str, notes: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]: gathers the records, then calls adapter.create_release("v" + version, notes, [out_dir / record.file for each record]) through asyncio.to_thread. Then it reads adapter.release_assets("v" + version). The records whose file name is listed get state ATTACHED and print one ATTACHED_LINE each. The others, all of them when release_assets degrades, get state FAILED. Every Degradation is printed as a WARNING line "&lt;reason> &lt;instead>".
- async def publish(self, version: str, name: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]: gathers the records, then awaits ArtefactPublishRunFactory(root, config, version, self.out_dir(version), records, name, index, environment, packs).create().execute(). It prints PUBLISHED_LINE, or SKIPPED_LINE when the decision is SKIP, per published record (target is its publish_to) and returns the run's published records. SEReleasePublicationRefused, SEReleasePublicationFailed and SEReleaseSecretMissing propagate.
Built on: ArtefactBuildFactory(root, config, version, out_dir, names=None, run_steps=True, packs=None, logger=None) of hscaffold.module.board.release.build.factory.factory; ArtefactPublishRunFactory(root, config, version, out_dir, records, name, index=None, environment=None, packs=None, logger=None) of hscaffold.module.board.release.publish.run.factory.factory; ArtefactIndex of hscaffold.module.board.release.publish.index.index; and GitHostAdapter.create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation] and release_assets(self, tag: str) -> Union[List[str], Degradation].

### <a id="k40"></a>K40: READMEs of the setup module and of conf: the release job with artefacts and the new templates

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K32](#k32), [K36](#k36) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/README.md`
- `src/hscaffold/conf/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.

**Brief:**

Update two READMEs, in the readme skill's shape (.claude/skills/readme/), each with a Mermaid diagram (TKT-29).
- src/hscaffold/module/setup/README.md, where it describes PipelineRender and the release job. Explain:
  - ReleaseJobRender;
  - the per-host parts release/job.yml, step.yml and publish.yml, with their placeholders: version-steps, build-steps, publish-steps, artefacts-dir, and the secret of each publication;
  - the order of the steps, and the skip of the steps before the tag on a run again;
  - that the workflow is unchanged byte for byte when no artefact is declared.
  Specs: REQ-T02-07 criteria 8 and 10 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md), REQ-T03-06 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- src/hscaffold/conf/README.md, where it lists the templates. Add:
  - conf/templates/board/release/definition-notes.md, the release note of a release made from a definition, with the placeholders of notes.md plus heading, tickets and artefacts;
  - conf/templates/board/release/artefacts.md;
  - conf/templates/adapter/git/&lt;host>/pipeline/release/job.yml, step.yml and publish.yml for github, gitlab and bitbucket, used only when artefacts are declared.
  Specs: UC-F6-11 'Files written' (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md), BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md), REQ-T02-07.
  Change nothing else in it: other tickets change other sections.
- Draw no graph and touch no .graphify/ folder.
T9.44 holds module/setup/README.md, and T9.24, T9.44 and T9.54 hold conf/README.md. The ticket starts only once those tickets are merged.

### <a id="k37"></a>K37: The release flow from a reached step to a published release

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K18](#k18), [K19](#k19), [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27), [K28](#k28), [K32](#k32), [K33](#k33), [K34](#k34), [K35](#k35) | [K38](#k38) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/release/release.py`

**Done when:** `uv run pytest tests/module/board/release -n 2` passes, the existing release tests included, and `uv run pytest tests/convention -n 2` and `uv run mypy src` pass.

**Brief:**

Change ReleaseFlow, as the interface pins it, so that `hscaffold release [<version>]` follows UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md) and FL-F6-03 (docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md), with BR-F6-10 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md), BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md), BR-F6-03 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md), E-F6-03 and E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/), UC-F6-06 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md) and D62 (docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md).
- Choose the reached release, say what will be released, check the artefacts' secrets before the confirmation, build locally on plain Git, write the note with the definition, tickets and artefacts, and in the host's job gather, attach or publish through ReleaseHostJob.
- Keep everything ReleaseFlow does today:
  - an agent never starts a release, and a listing starts nothing;
  - the approval;
  - the flow never commits, merges, tags or pushes;
  - with no release defined and no artefact declared, the same lines and files as today (D47).
- Delegate to the new classes, and keep release.py a thin sequence of calls, moving any new logic into private helpers. Compose rather than duplicate.
- Do not touch src/hscaffold/command/: the host job's steps are selected by the tag and HSCAFFOLD_RELEASE_ARTEFACT, with no new option.

Interface (the tests and the code meet on it): Module hscaffold.module.board.release.release, class ReleaseFlow(BoardFlow). The constructor and async def release(self) -> int keep their signatures. New ClassVars:
- DEFINITION_LINE: ClassVar[str] = "{version}  {name}  {state}": printed when the release of a definition ends, with state failed after a failing suite, build or run, and released once the followed run succeeded or a local release wrote its files.
- PUBLISH_LINE: ClassVar[str] = "Not done: publish {name}: {command}": printed for each publication a local release leaves to the person.
Behaviour of release(); the listing and the agent refusal are unchanged:
1. It reads ReleaseListing(root, config, console).statuses(). None means no release defined (or a refused page), and the version is chosen as today. With no artefact declared either, the flow prints and writes exactly what it does today.
2. ReleaseChoice().choose(statuses, self.version). SEReleaseNotReached and SEReleaseOutOfOrder propagate before anything is started, approved or written. The chosen definition's version is the release's version. With no version and none reached, it is UC-F6-06's next minor version.
3. After the PLAN line of today, it prints ReleaseSummary().lines(version, definition, ReleaseListing.tickets(definition) or [], changes, the selected artefacts of release.artefacts), when there is a definition or a declared artefact. With dry_run it passes as commands ArtefactSteps().steps(...) plus ArtefactPublication().publish_steps(...) for the version, then returns 0 with nothing started.
4. On a host with workflows and without --local, before the confirmation, it asks adapter.secret_exists(ArtefactPublication().secret_name(key)) for every key of ArtefactPublication().credential_keys(config). False or a Degradation raises SEReleaseSecretMissing naming the credential-key, and nothing is started. A decline prints DECLINED and returns 0. After the followed run it prints DEFINITION_LINE with released, or with failed before SEReleaseSuiteFailed propagates. When the definition's tag already exists (a release left incomplete after its tag), it asks the confirmation and starts the workflow again with the same input, so that only what is missing is attached or published.
5. A local release (plain Git, or --local by a person): it runs the suites, then ArtefactBuild through ArtefactBuildFactory(run_steps=True) into ReleaseHostJob.out_dir(version), with ReleaseChoice().artefact_names(definition), then ReleaseDocuments.write(&lt;record with definition and the artefacts' records>, reports, definition, tickets). A failing suite, SEReleaseBuildFailed, SEArtefactVersionMismatchError or SEArtefactFileMissingError leaves no document written, prints DEFINITION_LINE with failed, and propagates. Then come the NOT_DONE lines and COMMANDS of today, then one PUBLISH_LINE per step of ArtefactPublication().publish_steps.
6. The host's release job (self.local with the host's CI_FLAG set): with the tag absent, ReleaseHostJob.gather and then the documents, with no build step run because the workflow ran them. With the tag present and HSCAFFOLD_RELEASE_ARTEFACT empty, ReleaseHostJob.attach. With it set, ReleaseHostJob.publish of that artefact.
The stand-in of tests/module/board/release/release/stand_in_host.py records the attached files, answers secret_exists(name) with False for the names of a settable set (or a Degradation when asked to), and answers release_assets(tag) with the names attached. Errors come from hscaffold.module.board.release.exception.

### <a id="k38"></a>K38: READMEs of the board module and of its models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K21](#k21), [K28](#k28), [K29](#k29), [K30](#k30), [K31](#k31), [K32](#k32), [K33](#k33), [K34](#k34), [K35](#k35), [K37](#k37) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/README.md`
- `src/hscaffold/model/module/board/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` print nothing.

**Brief:**

Update the README of src/hscaffold/module/board/ (the section on the release flow and its artefacts) and of src/hscaffold/model/module/board/, in the shape of the readme skill (.claude/skills/readme/), with prose and Mermaid diagrams that match the code (TKT-29).
- Cover the reached release and its choice, the summary, the secrets check, the build into release.artefacts-dir, the note and ARTEFACTS.md, the host job's gather, attach and publish, the skip and refusal of a publication, and the definition's failed and released lines. Cover the new model ReleaseArtefactRecord, the record's definition and artefacts, and the new definition states.
- Remove the sentence saying the publication and the rendered workflow belong to T9.66.
- Link UC-F6-11, FL-F6-03, BR-F6-10, BR-F6-11, E-F6-03, E-F6-05, REQ-T02-07 and D62 by relative path (docs/specs/02-functional/f06-board-gitflow-and-release/..., docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md).
- Draw no graph and touch no .graphify/ folder.
T9.24 holds src/hscaffold/module/board/README.md: the ticket starts only once T9.24 is merged.

### <a id="k41"></a>K41: Tests: the GitLab package registry read from app.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K42](#k42) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/adapter/git/gitlab/registry/test_registry.py`
- `tests/model/extension/adapter/git/gitlab/registry/exception/test_gitlab_package_registry_exceptions.py`

**Done when:** The two test files fail only because the model and its section do not exist yet, and load before the hand-off (TKT-4).

**Brief:**

Test the model of GitLab's package registry, the data the GitLab release uploads its files to, now read from src/hscaffold/conf/app.yaml instead of a string in the code (AGENT.md, Data and enums: data goes in YAML catalogues; tests/extension/pack/test_language_name.py refuses a pack's name in engine code, and the registry's word is also a pack's name; I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, REQ-T02-07 criterion 8 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md).
- test_registry.py: one TestGitLabPackageRegistry class with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip), the fields having no default, and a test that the section of the shipped app.yaml (AppConfigFile().section(GitLabPackageRegistry.SECTION)) loads.
- test_gitlab_package_registry_exceptions.py: one class, each exception subclasses its base, the base subclasses SEInvalidModelException, and each is re-exported.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.adapter.git.gitlab.registry.registry, class GitLabPackageRegistry(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True):
- SECTION: ClassVar[str] = "gitlab-package-registry", the top-level section of src/hscaffold/conf/app.yaml that it loads.
- kind: str, the kind of GitLab package registry the release files go to; app.yaml holds the GitLab API's word for its generic registry.
- package: str, the package that holds the files; app.yaml holds "release".
- Each field: required, stripped, refused when empty, not a string, a bool, or holding a "/", each with its own exception.
Module hscaffold.model.extension.adapter.git.gitlab.registry.exception (re-exported by its __init__.py, sorted __all__), file gitlab_package_registry_exceptions.py: SEInvalidGitLabPackageRegistryException(SEInvalidModelException) first, then SEGitLabPackageRegistryInvalidKind and SEGitLabPackageRegistryInvalidPackage, both subclasses of it.

### <a id="k42"></a>K42: The GitLab package registry in app.yaml, and git-host.md in step with GitHost

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K41](#k41), [K22](#k22), [K25](#k25), [K39](#k39) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/app.yaml`
- `src/hscaffold/model/extension/adapter/git/gitlab/__init__.py`
- `src/hscaffold/model/extension/adapter/git/gitlab/registry/__init__.py`
- `src/hscaffold/model/extension/adapter/git/gitlab/registry/registry.py`
- `src/hscaffold/model/extension/adapter/git/gitlab/registry/exception/__init__.py`
- `src/hscaffold/extension/adapter/git/gitlab/release/release.py`
- `src/hscaffold/extension/adapter/git/host.py`
- `docs/technical/interfaces/git-host.md`
- `tests/extension/adapter/git/gitlab/release/test_release.py`
- `src/hscaffold/model/extension/adapter/git/gitlab/registry/exception/git_lab_package_registry_exceptions.py`

**Done when:** tests/extension/pack/test_language_name.py, tests/layout/documentation/technical/test_interface.py, the tests of K41 and tests/extension/adapter/git/gitlab pass, with tests/convention.

**Brief:**

Fix the three checks the verifier found failing (TKT-19), by design and never by an exemption: tests/extension/pack/test_language_name.py, test_interface.py's test_the_signatures_match_the_class[git-host.md] and test_the_operations_are_those_of_the_class[git-host.md]. Change no test.
- Add a top-level section gitlab-package-registry to src/hscaffold/conf/app.yaml, with kind (the GitLab API's word for its generic package registry) and package: release. Add it as a new top-level section only, and change no other section: app.yaml is merged section by section with other tickets.
- Write GitLabPackageRegistry and its exceptions, as the interface says, in the model rules of AGENT.md (Field descriptions, validate_&lt;field> validators in mode before, each raising its own exception, a message per Messages).
- In GitLabRelease (src/hscaffold/extension/adapter/git/gitlab/release/release.py), remove PACKAGE_NAME and the registry's literal word: _upload_and_link builds /packages/&lt;kind>/&lt;package>/&lt;version>/&lt;file> from GitLabPackageRegistry.model_validate(AppConfigFile().section(GitLabPackageRegistry.SECTION)), read once and kept on the instance, as extension/registry/source/manifest/manifest.py reads its section. A missing or invalid section is logged at ERROR and raised as SEGitHostRefusedError from the error. Update the Attributes of its docstring.
- Keep release_assets and secret_exists out of GitHostAdapter.OPERATIONS, as the plan's assumption, K22's interface and tests/extension/adapter/git/host/asset/test_asset.py say: the two optional reads add no operation, so OPERATIONS keeps its 29 names and the interface version does not change. Instead, in docs/technical/interfaces/git-host.md, remove the release_assets and secret_exists rows from the Operations table, so that test_the_operations_are_those_of_the_class[git-host.md] holds; keep their signatures and the prose that explains them. Change no test. Leave RESERVED_OPERATIONS and the capability lists unchanged.
- In docs/technical/interfaces/git-host.md, remove `def _attach_assets(...)` from the signature block, which holds the public and abstract methods only; keep the prose that explains it.
- In tests/extension/adapter/git/gitlab/release/test_release.py, replace only the assertion on GitLabRelease.PACKAGE_NAME (line 52) with one that the uploaded URL's package is the section's package; keep every other test, whose URLs stay /packages/&lt;kind>/release/&lt;version>/&lt;file>.
- Keep every URL GitLab is sent unchanged, so tests/contract/git/host/gitlab/cassette/contract.yaml still holds.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.adapter.git.gitlab.registry.registry, class GitLabPackageRegistry(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True):
- SECTION: ClassVar[str] = "gitlab-package-registry", the top-level section of src/hscaffold/conf/app.yaml that it loads.
- kind: str, the kind of GitLab package registry the release files go to; app.yaml holds the GitLab API's word for its generic registry.
- package: str, the package that holds the files; app.yaml holds "release".
- Each field: required, stripped, refused when empty, not a string, a bool, or holding a "/", each with its own exception.
Module hscaffold.model.extension.adapter.git.gitlab.registry.exception (re-exported by its __init__.py, sorted __all__), file gitlab_package_registry_exceptions.py: SEInvalidGitLabPackageRegistryException(SEInvalidModelException) first, then SEGitLabPackageRegistryInvalidKind and SEGitLabPackageRegistryInvalidPackage, both subclasses of it.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: the release artefact record model and its enums",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/board/release/artefact/record/test_record.py",
      "tests/model/module/board/release/artefact/record/test_enums.py",
      "tests/model/module/board/release/artefact/record/exception/test_release_artefact_record_exceptions.py"
    ],
    "brief": "Write the tests of the new per-artefact record of a release, as E-F6-03 lists it (name, kind, file, SHA-256, where it is published, state built/attached/published/failed). Specs: E-F6-03 docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md. Follow AGENT.md, Tests: one TestReleaseArtefactRecord class with the six model tests (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip), parametrised bad values that each assert its own exception, and kebab-case aliases (publish-to). One TestEnums class in test_enums.py for both enums (values kebab-case, members as pinned). One test class for the exceptions file: each exception subclasses the base, the base subclasses SEInvalidModelException, and the package re-exports them all in a sorted __all__. Model the tests on tests/model/module/board/release/record/test_record.py and tests/model/module/board/release/artefact/file/test_file.py. No mocks.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.board.release.artefact.record.enums (file src/hscaffold/model/module/board/release/artefact/record/enums.py):\n- @unique class ArtefactState(StrEnum): ATTACHED = \"attached\", BUILT = \"built\", FAILED = \"failed\", PUBLISHED = \"published\".\n- @unique class PublicationDecision(StrEnum): PUBLISH = \"publish\", REFUSE = \"refuse\", SKIP = \"skip\".\nModule hscaffold.model.module.board.release.artefact.record.record:\n- class ReleaseArtefactRecord(BaseModel): one built file of a release's artefact (E-F6-03). model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=False), as ReleaseRecord has.\n  - SHA256_PATTERN: ClassVar[str] = r\"[0-9a-f]{64}\"\n  - name: str (required; stripped; a non-string or an empty one raises SEReleaseArtefactRecordInvalidName)\n  - kind: ArtefactKind (required; hscaffold.model.core.config.release.enums.ArtefactKind or its exact value; else SEReleaseArtefactRecordInvalidKind)\n  - file: str (required; a relative POSIX path of a file, checked with RelativePath().is_relative(value, allow_root=False) of hscaffold.model.extension.pack.relative.path.path; stripped; else SEReleaseArtefactRecordInvalidFile)\n  - sha256: str (required; stripped and lower-cased, must fully match SHA256_PATTERN; else SEReleaseArtefactRecordInvalidSha256)\n  - publish_to: Optional[str] = None (alias publish-to; stripped; a non-string or an empty string raises SEReleaseArtefactRecordInvalidPublishTo)\n  - address: Optional[str] = None (where the file is attached or published; stripped; a non-string or an empty string raises SEReleaseArtefactRecordInvalidAddress)\n  - state: ArtefactState = ArtefactState.BUILT (None becomes BUILT; an ArtefactState or its exact value; else SEReleaseArtefactRecordInvalidState)\n  - A missing required field is refused by its own exception: a mode=\"before\" model validator sets it to None first, as ReleaseRecord.validate_required does.\nModule hscaffold.model.module.board.release.artefact.record.exception (__init__.py re-exports every exception in a sorted __all__), defined in release_artefact_record_exceptions.py: SEInvalidReleaseArtefactRecordException(SEInvalidModelException, imported as release_record_exceptions.py imports it) first, then SEReleaseArtefactRecordInvalidAddress, SEReleaseArtefactRecordInvalidFile, SEReleaseArtefactRecordInvalidKind, SEReleaseArtefactRecordInvalidName, SEReleaseArtefactRecordInvalidPublishTo, SEReleaseArtefactRecordInvalidSha256, SEReleaseArtefactRecordInvalidState, each a subclass of SEInvalidReleaseArtefactRecordException.",
    "done_when": "`uv run pytest tests/model/module/board/release/artefact/record -n 2` collects every test, and they fail only because the pinned modules are missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.model.module.board.release.artefact.record.enums (file src/hscaffold/model/module/board/release/artefact/record/enums.py):\n- @unique class ArtefactState(StrEnum): ATTACHED = \"attached\", BUILT = \"built\", FAILED = \"failed\", PUBLISHED = \"published\".\n- @unique class PublicationDecision(StrEnum): PUBLISH = \"publish\", REFUSE = \"refuse\", SKIP = \"skip\".\nModule hscaffold.model.module.board.release.artefact.record.record:\n- class ReleaseArtefactRecord(BaseModel): one built file of a release's artefact (E-F6-03). model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=False), as ReleaseRecord has.\n  - SHA256_PATTERN: ClassVar[str] = r\"[0-9a-f]{64}\"\n  - name: str (required; stripped; a non-string or an empty one raises SEReleaseArtefactRecordInvalidName)\n  - kind: ArtefactKind (required; hscaffold.model.core.config.release.enums.ArtefactKind or its exact value; else SEReleaseArtefactRecordInvalidKind)\n  - file: str (required; a relative POSIX path of a file, checked with RelativePath().is_relative(value, allow_root=False) of hscaffold.model.extension.pack.relative.path.path; stripped; else SEReleaseArtefactRecordInvalidFile)\n  - sha256: str (required; stripped and lower-cased, must fully match SHA256_PATTERN; else SEReleaseArtefactRecordInvalidSha256)\n  - publish_to: Optional[str] = None (alias publish-to; stripped; a non-string or an empty string raises SEReleaseArtefactRecordInvalidPublishTo)\n  - address: Optional[str] = None (where the file is attached or published; stripped; a non-string or an empty string raises SEReleaseArtefactRecordInvalidAddress)\n  - state: ArtefactState = ArtefactState.BUILT (None becomes BUILT; an ArtefactState or its exact value; else SEReleaseArtefactRecordInvalidState)\n  - A missing required field is refused by its own exception: a mode=\"before\" model validator sets it to None first, as ReleaseRecord.validate_required does.\nModule hscaffold.model.module.board.release.artefact.record.exception (__init__.py re-exports every exception in a sorted __all__), defined in release_artefact_record_exceptions.py: SEInvalidReleaseArtefactRecordException(SEInvalidModelException, imported as release_record_exceptions.py imports it) first, then SEReleaseArtefactRecordInvalidAddress, SEReleaseArtefactRecordInvalidFile, SEReleaseArtefactRecordInvalidKind, SEReleaseArtefactRecordInvalidName, SEReleaseArtefactRecordInvalidPublishTo, SEReleaseArtefactRecordInvalidSha256, SEReleaseArtefactRecordInvalidState, each a subclass of SEInvalidReleaseArtefactRecordException.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the release record's definition and artefacts, and the new definition states",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/board/release/record/test_record.py",
      "tests/model/module/board/release/record/exception/test_release_record_exceptions.py",
      "tests/model/module/board/release/definition/test_enums.py"
    ],
    "brief": "Extend the existing tests of ReleaseRecord (tests/model/module/board/release/record/test_record.py) for its two new fields, `definition` and `artefacts` (E-F6-03 docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md). Cover the default (None and []), a valid construction with records, None becoming the default, a definition that is not the version, duplicated files, a non-list, and the round trip with kebab-case aliases. Keep every existing test passing as it is. Write or extend the test of the exceptions file so that it covers the two new exceptions and the sorted __all__. Extend tests/model/module/board/release/definition/test_enums.py for the new states FAILED and RELEASING (E-F6-05 docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md). Build the artefact records in the tests with the pinned ReleaseArtefactRecord.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.board.release.record.record, class ReleaseRecord(BaseModel): every field and validator kept. Two fields are added after pull_requests and before state:\n- definition: Optional[str] = None (alias definition; the version of the release definition the release makes, None for a release by hand; stripped; a non-string, an empty string, or a value that is not equal to version raises SEReleaseRecordInvalidDefinition)\n- artefacts: List[ReleaseArtefactRecord] = [] (ReleaseArtefactRecord of hscaffold.model.module.board.release.artefact.record.record; None becomes []; a non-list, an item that is neither a ReleaseArtefactRecord nor a dict, or two records with the same file raise SEReleaseRecordInvalidArtefacts)\nModule hscaffold.model.module.board.release.record.exception: release_record_exceptions.py gains SEReleaseRecordInvalidArtefacts(SEInvalidReleaseRecordException) and SEReleaseRecordInvalidDefinition(SEInvalidReleaseRecordException), in name order after the base, and __init__.py re-exports them in its sorted __all__.\nModule hscaffold.model.module.board.release.definition.enums, @unique class ReleaseDefinitionState(StrEnum) gains FAILED = \"failed\" (the last release run of the definition failed before its tag) and RELEASING = \"releasing\" (a release run of the definition is going on). Its members are FAILED, PENDING, REACHED, RELEASED, RELEASING, and their Attributes docstring lists each one.\nReleaseArtefactRecord (already pinned by its own task): fields name: str, kind: ArtefactKind, file: str, sha256: str, publish_to: Optional[str] = None, address: Optional[str] = None, state: ArtefactState = ArtefactState.BUILT.",
    "done_when": "`uv run pytest tests/model/module/board/release/record tests/model/module/board/release/definition/test_enums.py -n 2` collects every test. Only the new tests fail, and only because the pinned fields and members are missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.model.module.board.release.record.record, class ReleaseRecord(BaseModel): every field and validator kept. Two fields are added after pull_requests and before state:\n- definition: Optional[str] = None (alias definition; the version of the release definition the release makes, None for a release by hand; stripped; a non-string, an empty string, or a value that is not equal to version raises SEReleaseRecordInvalidDefinition)\n- artefacts: List[ReleaseArtefactRecord] = [] (ReleaseArtefactRecord of hscaffold.model.module.board.release.artefact.record.record; None becomes []; a non-list, an item that is neither a ReleaseArtefactRecord nor a dict, or two records with the same file raise SEReleaseRecordInvalidArtefacts)\nModule hscaffold.model.module.board.release.record.exception: release_record_exceptions.py gains SEReleaseRecordInvalidArtefacts(SEInvalidReleaseRecordException) and SEReleaseRecordInvalidDefinition(SEInvalidReleaseRecordException), in name order after the base, and __init__.py re-exports them in its sorted __all__.\nModule hscaffold.model.module.board.release.definition.enums, @unique class ReleaseDefinitionState(StrEnum) gains FAILED = \"failed\" (the last release run of the definition failed before its tag) and RELEASING = \"releasing\" (a release run of the definition is going on). Its members are FAILED, PENDING, REACHED, RELEASED, RELEASING, and their Attributes docstring lists each one.\nReleaseArtefactRecord (already pinned by its own task): fields name: str, kind: ArtefactKind, file: str, sha256: str, publish_to: Optional[str] = None, address: Optional[str] = None, state: ArtefactState = ArtefactState.BUILT.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: create_release with assets and the two optional reads of the Git host interface",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/host/asset/test_asset.py",
      "tests/extension/adapter/git/host/asset/asset_host.py",
      "tests/extension/adapter/git/host/asset/stand_in.py"
    ],
    "brief": "Test the extended Git host interface, I-T03-01 create_release(tag, notes, assets) (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, docs/technical/interfaces/git-host.md#reserved-operations). Write a minimal concrete GitHostAdapter in asset_host.py (one class) that records its _create_release calls and leaves _attach_assets, release_assets and secret_exists to the base. Test:\n- an agent caller gets SEGitHostReservedError and nothing is called;\n- with assets None or [], only _create_release runs and its answer is returned unchanged;\n- with assets, the base attachment degrades and names the files and the tag;\n- a release degradation is returned before an attachment one;\n- release_assets and secret_exists degrade by default;\n- OPERATIONS and RESERVED_OPERATIONS are unchanged.\nModel the stand-in on tests/contract/git/host/fake/host.py. No mocks. BR-F6-11: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC). OPERATIONS, RESERVED_OPERATIONS, CAPABILITY_OPERATIONS, INTERFACE_VERSION and CONTRACT are unchanged, and so is the abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation].\n- def create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]: calls self.check_caller(\"create_release\") first, so an agent gets SEGitHostReservedError and nothing else runs. Then it calls self._create_release(tag, notes). Then, when assets holds at least one path, it calls self._attach_assets(tag, list(assets)), whatever _create_release returned. It returns the Degradation of _create_release when there is one, else the one of _attach_assets, else None. With assets None or empty it does exactly what it does today.\n- def _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]: not abstract. By default it logs a WARNING and returns Degradation(operation=\"create_release\", reason=\"<DISPLAY_NAME, or ID when it is empty> attaches no file to a release.\", instead=\"Attach <the file names, comma-separated, in the order given> to the release <tag> by hand.\").\n- def release_assets(self, tag: str) -> Union[List[str], Degradation]: not abstract and not in OPERATIONS. It gives the names of the files attached to the host's release of the tag, sorted. By default it returns Degradation(operation=\"release_assets\", reason=\"<DISPLAY_NAME or ID> lists no file of a release.\", instead=\"Check the files of the release <tag> on the host.\").\n- def secret_exists(self, name: str) -> Union[bool, Degradation]: not abstract, not in OPERATIONS and not reserved (it reads a name, never a value). It says whether the host's CI holds a secret or variable of that exact name. By default it returns Degradation(operation=\"secret_exists\", reason=\"<DISPLAY_NAME or ID> cannot say whether the secret <name> exists.\", instead=\"Check that the secret <name> exists on the host.\").\nThe test stand-ins that override the public create_release take the new assets parameter and pass it to super().",
    "done_when": "`uv run pytest tests/extension/adapter/git/host/asset -n 2` collects every test, and they fail only because the pinned behaviour is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC). OPERATIONS, RESERVED_OPERATIONS, CAPABILITY_OPERATIONS, INTERFACE_VERSION and CONTRACT are unchanged, and so is the abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation].\n- def create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]: calls self.check_caller(\"create_release\") first, so an agent gets SEGitHostReservedError and nothing else runs. Then it calls self._create_release(tag, notes). Then, when assets holds at least one path, it calls self._attach_assets(tag, list(assets)), whatever _create_release returned. It returns the Degradation of _create_release when there is one, else the one of _attach_assets, else None. With assets None or empty it does exactly what it does today.\n- def _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]: not abstract. By default it logs a WARNING and returns Degradation(operation=\"create_release\", reason=\"<DISPLAY_NAME, or ID when it is empty> attaches no file to a release.\", instead=\"Attach <the file names, comma-separated, in the order given> to the release <tag> by hand.\").\n- def release_assets(self, tag: str) -> Union[List[str], Degradation]: not abstract and not in OPERATIONS. It gives the names of the files attached to the host's release of the tag, sorted. By default it returns Degradation(operation=\"release_assets\", reason=\"<DISPLAY_NAME or ID> lists no file of a release.\", instead=\"Check the files of the release <tag> on the host.\").\n- def secret_exists(self, name: str) -> Union[bool, Degradation]: not abstract, not in OPERATIONS and not reserved (it reads a name, never a value). It says whether the host's CI holds a secret or variable of that exact name. By default it returns Degradation(operation=\"secret_exists\", reason=\"<DISPLAY_NAME or ID> cannot say whether the secret <name> exists.\", instead=\"Check that the secret <name> exists on the host.\").\nThe test stand-ins that override the public create_release take the new assets parameter and pass it to super().",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the byte upload of the Git host HTTP client",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/http/git/upload/test_upload.py",
      "tests/extension/adapter/http/git/upload/upload_server.py",
      "tests/extension/adapter/http/git/upload/upload_client.py",
      "tests/extension/adapter/http/git/upload/client.py",
      "tests/extension/adapter/http/git/upload/server.py"
    ],
    "brief": "Test GitHostClient.upload, which the GitHub, GitLab and Bitbucket release code uses to attach a release's files (I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, security budget docs/specs/05-non-functional/security.md#measure).\n- Write a local HTTP stand-in server (upload_server.py, one class, a real server on 127.0.0.1) that records the method, the path, the Content-Type, the Authorization header and the body bytes, and answers scripted statuses.\n- Write a minimal GitHostClient subclass (upload_client.py) on the server's address, with a token from a stand-in CredentialStore, and one UPLOAD_HOSTS entry.\n- Test that the bytes arrive unchanged with the content type, the method (POST and PUT) and the token, and that the JSON answer is decoded (an empty body gives None).\n- Test that a URL on another host or another scheme raises SEGitHostRefusedError and that nothing reaches any server.\n- Test that a 4xx/5xx answer raises the same error request() raises for it.\n- Test that no token and no body is logged (caplog).\nDo not import tests/extension/adapter/http/scripted_server.py or sample_client.py: T9.24 holds them.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- UPLOAD_HOSTS: ClassVar[Tuple[str, ...]] = (): the host names, besides the API address's own host, that may receive an upload with the token.\n- def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue: sends data with method (\"POST\" or \"PUT\") to the absolute url, with the client's headers and the token, and with Content-Type set to content_type.\n  - When the url's scheme is not the API address's scheme, or its host is neither the API address's host nor in UPLOAD_HOSTS, it raises SEGitHostRefusedError before anything is sent, so the token never goes to another host.\n  - An answer that is no success raises the same error that request() raises for that status.\n  - It returns the decoded JSON body, or None for an empty body.\n  - It logs only the operation, the method, the host and the size in bytes, never the bytes or the token.",
    "done_when": "`uv run pytest tests/extension/adapter/http/git/upload -n 2` collects every test, and they fail only because upload is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- UPLOAD_HOSTS: ClassVar[Tuple[str, ...]] = (): the host names, besides the API address's own host, that may receive an upload with the token.\n- def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue: sends data with method (\"POST\" or \"PUT\") to the absolute url, with the client's headers and the token, and with Content-Type set to content_type.\n  - When the url's scheme is not the API address's scheme, or its host is neither the API address's host nor in UPLOAD_HOSTS, it raises SEGitHostRefusedError before anything is sent, so the token never goes to another host.\n  - An answer that is no success raises the same error that request() raises for that status.\n  - It returns the decoded JSON body, or None for an empty body.\n  - It logs only the operation, the method, the host and the size in bytes, never the bytes or the token.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: the GitHub release with its files attached",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/github/release/test_release.py",
      "tests/extension/adapter/git/github/release/stand_in_api.py"
    ],
    "brief": "Test the GitHub release code: create the release, attach the files as release assets, list them, and tell whether a secret exists (I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, docs/technical/adapters/github.md#operations-reserved-to-a-person, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, REQ-T02-07 criterion 8 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md).\n- Write a real local stand-in of the GitHub REST API (stand_in_api.py, one class) that serves releases by tag, an upload_url on its own host, asset uploads, and actions secrets.\n- Point GitHubClient at it through an enterprise git.site, as tests/extension/adapter/git/github/client/conftest.py does.\n- Test that an existing release is kept, never replaced; that a run again uploads only the missing files (AC10); that one refused upload still lets the next files be tried and that the degradation names the refused file; that names() is sorted; and that secret_exists answers True on 200 and False on 404.\n- Through GitHubAdapter with a person caller, test that create_release(tag, notes, assets) creates the release and attaches the files, that an agent caller is refused, and that release_assets and secret_exists delegate.\n\nInterface (the tests and the code meet on it): It is built on GitHostClient.upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue of hscaffold.extension.adapter.http.git.\nModule hscaffold.extension.adapter.git.github.release.release, class GitHubRelease:\n- UPLOAD_CONTENT_TYPE: ClassVar[str] = \"application/octet-stream\"\n- def __init__(self, client: GitHubClient, repository: str, logger: Optional[Logger] = None) -> None. client is the GitHubClient of hscaffold.extension.adapter.git.github.client.client, and repository is the \"repos/<owner>/<name>\" path that GitHubAdapter._repository gives.\n- def create(self, tag: str, notes: str) -> None: GET <repository>/releases/tags/<tag>. On SEGitHostNotFoundError it POSTs <repository>/releases with {\"tag_name\": tag, \"name\": tag, \"body\": notes}. An existing release is kept unchanged, never replaced (BR-F6-11).\n- def names(self, tag: str) -> List[str]: the names of the assets of the release of the tag, sorted, or [] when the release does not exist.\n- def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]: reads the release's upload_url, with its \"{?name,label}\" part removed. It uploads each file whose name is not attached yet, in the order given, with client.upload(\"create_release\", \"POST\", <upload_url>?name=<the URL-quoted file name>, UPLOAD_CONTENT_TYPE, <the file's bytes>). A file already attached is skipped, so nothing is uploaded twice. An upload refused with an SEGitHostError leaves the next files to be tried. Once every file was tried it returns Degradation(operation=\"create_release\", reason=\"GitHub refused the file <names> of the release <tag>.\", instead=\"Attach <names> to the release <tag> by hand.\"), or None when every file is attached.\n- def secret_exists(self, name: str) -> bool: GET <repository>/actions/secrets/<name>. It returns True when found and False on SEGitHostNotFoundError.\nModule hscaffold.extension.adapter.git.github.client.client, class GitHubClient: UPLOAD_HOSTS = (\"uploads.github.com\",) for public GitHub. An enterprise site uploads to its own host, which is the API's host.\nModule hscaffold.extension.adapter.git.github.github, class GitHubAdapter: _create_release(tag, notes) calls GitHubRelease.create. It overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], release_assets(self, tag: str) -> Union[List[str], Degradation] and secret_exists(self, name: str) -> Union[bool, Degradation], each through GitHubRelease. The base create_release(tag, notes, assets) of GitHostAdapter keeps its caller check, so an agent is refused.",
    "done_when": "`uv run pytest tests/extension/adapter/git/github/release -n 2` collects every test, and they fail only because the pinned module is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "It is built on GitHostClient.upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue of hscaffold.extension.adapter.http.git.\nModule hscaffold.extension.adapter.git.github.release.release, class GitHubRelease:\n- UPLOAD_CONTENT_TYPE: ClassVar[str] = \"application/octet-stream\"\n- def __init__(self, client: GitHubClient, repository: str, logger: Optional[Logger] = None) -> None. client is the GitHubClient of hscaffold.extension.adapter.git.github.client.client, and repository is the \"repos/<owner>/<name>\" path that GitHubAdapter._repository gives.\n- def create(self, tag: str, notes: str) -> None: GET <repository>/releases/tags/<tag>. On SEGitHostNotFoundError it POSTs <repository>/releases with {\"tag_name\": tag, \"name\": tag, \"body\": notes}. An existing release is kept unchanged, never replaced (BR-F6-11).\n- def names(self, tag: str) -> List[str]: the names of the assets of the release of the tag, sorted, or [] when the release does not exist.\n- def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]: reads the release's upload_url, with its \"{?name,label}\" part removed. It uploads each file whose name is not attached yet, in the order given, with client.upload(\"create_release\", \"POST\", <upload_url>?name=<the URL-quoted file name>, UPLOAD_CONTENT_TYPE, <the file's bytes>). A file already attached is skipped, so nothing is uploaded twice. An upload refused with an SEGitHostError leaves the next files to be tried. Once every file was tried it returns Degradation(operation=\"create_release\", reason=\"GitHub refused the file <names> of the release <tag>.\", instead=\"Attach <names> to the release <tag> by hand.\"), or None when every file is attached.\n- def secret_exists(self, name: str) -> bool: GET <repository>/actions/secrets/<name>. It returns True when found and False on SEGitHostNotFoundError.\nModule hscaffold.extension.adapter.git.github.client.client, class GitHubClient: UPLOAD_HOSTS = (\"uploads.github.com\",) for public GitHub. An enterprise site uploads to its own host, which is the API's host.\nModule hscaffold.extension.adapter.git.github.github, class GitHubAdapter: _create_release(tag, notes) calls GitHubRelease.create. It overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], release_assets(self, tag: str) -> Union[List[str], Degradation] and secret_exists(self, name: str) -> Union[bool, Degradation], each through GitHubRelease. The base create_release(tag, notes, assets) of GitHostAdapter keeps its caller check, so an agent is refused.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: the GitLab release with its files as release links",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/gitlab/release/test_release.py",
      "tests/extension/adapter/git/gitlab/release/stand_in_api.py"
    ],
    "brief": "Test the GitLab release code: create the release, upload each file to the project's generic package registry and link it to the release, list the links, and tell whether a CI/CD variable exists (I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, REQ-T02-07 criterion 8 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md).\n- Write a real local stand-in of the GitLab REST API (stand_in_api.py, one class).\n- Point GitLabApi at it, as tests/extension/adapter/git/gitlab/client/conftest.py does.\n- Test that an existing release is kept; that a run again uploads and links only the files not linked yet; that a refusal names the file and lets the others be tried; that names() is sorted; and that secret_exists answers True or False.\n- Through GitLabAdapter with a person caller, test that create_release(tag, notes, assets) creates the release and links the files, and that an agent is refused.\n\nInterface (the tests and the code meet on it): It is built on GitHostClient.upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue of hscaffold.extension.adapter.http.git.\nModule hscaffold.extension.adapter.git.gitlab.release.release, class GitLabRelease:\n- PACKAGE_NAME: ClassVar[str] = \"release\"\n- UPLOAD_CONTENT_TYPE: ClassVar[str] = \"application/octet-stream\"\n- def __init__(self, api: GitLabApi, logger: Optional[Logger] = None) -> None. api is the GitLabApi of hscaffold.extension.adapter.git.gitlab.client.client.\n- def create(self, tag: str, notes: str) -> None: GET the project's releases/<tag>. On SEGitHostNotFoundError it POSTs releases with {\"tag_name\": tag, \"description\": notes}. An existing release is kept unchanged.\n- def names(self, tag: str) -> List[str]: the names of the release's asset links, sorted, or [] when the release does not exist.\n- def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]: for each file whose name has no link yet, it PUTs the file's bytes, through api.upload with UPLOAD_CONTENT_TYPE, to the project's packages/generic/<PACKAGE_NAME>/<the tag without its leading v>/<file name>. Then it POSTs releases/<tag>/assets/links with {\"name\": <file name>, \"url\": <the address of that package file>, \"link_type\": \"package\"}. A file that is already linked is skipped. Once every file was tried, refusals give Degradation(operation=\"create_release\", reason=\"GitLab refused the file <names> of the release <tag>.\", instead=\"Attach <names> to the release <tag> by hand.\"). It returns None when every file is linked.\n- def secret_exists(self, name: str) -> bool: GET the project's variables/<name>. It returns True when found and False on SEGitHostNotFoundError.\nModule hscaffold.extension.adapter.git.gitlab.gitlab, class GitLabAdapter: _create_release(tag, notes) calls GitLabRelease.create. It overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], release_assets(self, tag: str) -> Union[List[str], Degradation] and secret_exists(self, name: str) -> Union[bool, Degradation], each through GitLabRelease.",
    "done_when": "`uv run pytest tests/extension/adapter/git/gitlab/release -n 2` collects every test, and they fail only because the pinned module is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "It is built on GitHostClient.upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue of hscaffold.extension.adapter.http.git.\nModule hscaffold.extension.adapter.git.gitlab.release.release, class GitLabRelease:\n- PACKAGE_NAME: ClassVar[str] = \"release\"\n- UPLOAD_CONTENT_TYPE: ClassVar[str] = \"application/octet-stream\"\n- def __init__(self, api: GitLabApi, logger: Optional[Logger] = None) -> None. api is the GitLabApi of hscaffold.extension.adapter.git.gitlab.client.client.\n- def create(self, tag: str, notes: str) -> None: GET the project's releases/<tag>. On SEGitHostNotFoundError it POSTs releases with {\"tag_name\": tag, \"description\": notes}. An existing release is kept unchanged.\n- def names(self, tag: str) -> List[str]: the names of the release's asset links, sorted, or [] when the release does not exist.\n- def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]: for each file whose name has no link yet, it PUTs the file's bytes, through api.upload with UPLOAD_CONTENT_TYPE, to the project's packages/generic/<PACKAGE_NAME>/<the tag without its leading v>/<file name>. Then it POSTs releases/<tag>/assets/links with {\"name\": <file name>, \"url\": <the address of that package file>, \"link_type\": \"package\"}. A file that is already linked is skipped. Once every file was tried, refusals give Degradation(operation=\"create_release\", reason=\"GitLab refused the file <names> of the release <tag>.\", instead=\"Attach <names> to the release <tag> by hand.\"). It returns None when every file is linked.\n- def secret_exists(self, name: str) -> bool: GET the project's variables/<name>. It returns True when found and False on SEGitHostNotFoundError.\nModule hscaffold.extension.adapter.git.gitlab.gitlab, class GitLabAdapter: _create_release(tag, notes) calls GitLabRelease.create. It overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], release_assets(self, tag: str) -> Union[List[str], Degradation] and secret_exists(self, name: str) -> Union[bool, Degradation], each through GitLabRelease.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: the Bitbucket Downloads that hold a release's files",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/bitbucket/release/test_release.py",
      "tests/extension/adapter/git/bitbucket/release/stand_in_api.py"
    ],
    "brief": "Test the Bitbucket release code. Bitbucket has no releases, so create_release still degrades, but the files go to the repository's Downloads, and a pipeline variable is looked up by its key (I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, REQ-T02-07 criterion 8 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md).\n- Write a real local stand-in of the Bitbucket Cloud API (stand_in_api.py, one class) that parses the multipart body and serves paged downloads and pipeline variables.\n- Test that each multipart upload holds one 'files' part with the file name and the exact bytes; that a file already in Downloads is skipped; that refusals name the file; that names() reads every page, sorted; and that secret_exists reads every page of the variables.\n- Through BitbucketAdapter with a person caller, test that create_release(tag, notes, assets) returns the release degradation of today while the files are uploaded, and that an agent is refused.\n\nInterface (the tests and the code meet on it): It is built on GitHostClient.upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue of hscaffold.extension.adapter.http.git.\nModule hscaffold.extension.adapter.git.bitbucket.release.release, class BitbucketDownloads:\n- FIELD: ClassVar[str] = \"files\"\n- def __init__(self, api: BitbucketApi, logger: Optional[Logger] = None) -> None. api is the BitbucketApi of hscaffold.extension.adapter.git.bitbucket.client.client.\n- def names(self) -> List[str]: the names of the files in the repository's Downloads (GET the repository's downloads, every page), sorted.\n- def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]: POSTs each file whose name is not in Downloads to the repository's downloads, through api.upload. The body is multipart/form-data with one part named FIELD, whose filename is the file's name, and the content type is \"multipart/form-data; boundary=<a boundary absent from the bytes>\". A file already there is skipped. Once every file was tried, refusals give Degradation(operation=\"create_release\", reason=\"Bitbucket refused the file <names> of the release <tag>.\", instead=\"Upload <names> to the Downloads of the repository by hand.\"). It returns None when every file is there.\n- def secret_exists(self, name: str) -> bool: True when a repository pipeline variable (GET the repository's pipelines_config/variables, every page) has the key name, else False.\nModule hscaffold.extension.adapter.git.bitbucket.bitbucket, class BitbucketAdapter: _create_release still returns its degradation, since Bitbucket has no releases. It overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], which uploads to Downloads, release_assets(self, tag: str) -> Union[List[str], Degradation], which gives the names in Downloads, and secret_exists(self, name: str) -> Union[bool, Degradation], each through BitbucketDownloads.",
    "done_when": "`uv run pytest tests/extension/adapter/git/bitbucket/release -n 2` collects every test, and they fail only because the pinned module is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "It is built on GitHostClient.upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue of hscaffold.extension.adapter.http.git.\nModule hscaffold.extension.adapter.git.bitbucket.release.release, class BitbucketDownloads:\n- FIELD: ClassVar[str] = \"files\"\n- def __init__(self, api: BitbucketApi, logger: Optional[Logger] = None) -> None. api is the BitbucketApi of hscaffold.extension.adapter.git.bitbucket.client.client.\n- def names(self) -> List[str]: the names of the files in the repository's Downloads (GET the repository's downloads, every page), sorted.\n- def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]: POSTs each file whose name is not in Downloads to the repository's downloads, through api.upload. The body is multipart/form-data with one part named FIELD, whose filename is the file's name, and the content type is \"multipart/form-data; boundary=<a boundary absent from the bytes>\". A file already there is skipped. Once every file was tried, refusals give Degradation(operation=\"create_release\", reason=\"Bitbucket refused the file <names> of the release <tag>.\", instead=\"Upload <names> to the Downloads of the repository by hand.\"). It returns None when every file is there.\n- def secret_exists(self, name: str) -> bool: True when a repository pipeline variable (GET the repository's pipelines_config/variables, every page) has the key name, else False.\nModule hscaffold.extension.adapter.git.bitbucket.bitbucket, class BitbucketAdapter: _create_release still returns its degradation, since Bitbucket has no releases. It overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], which uploads to Downloads, release_assets(self, tag: str) -> Union[List[str], Degradation], which gives the names in Downloads, and secret_exists(self, name: str) -> Union[bool, Degradation], each through BitbucketDownloads.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests: plain Git attaches nothing and reads no secret",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/plain/test_release.py"
    ],
    "brief": "Test that on plain Git, create_release(tag, notes, assets) gives the off degradation of create_release and attaches nothing, and that release_assets and secret_exists give their off degradations (I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations: \"a host with none gives a degradation and attaches nothing\"; UC-F6-11 alternative flow 4 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). Build PlainGitAdapter as tests/extension/adapter/git/plain/test_plain.py does, with a person caller. One TestPlainRelease class.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.git.plain.plain, class PlainGitAdapter: overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], which returns self.off(\"create_release\"); release_assets(self, tag: str) -> Union[List[str], Degradation], which returns self.off(\"release_assets\"); and secret_exists(self, name: str) -> Union[bool, Degradation], which returns self.off(\"secret_exists\"). So create_release(tag, notes, assets) of GitHostAdapter on plain Git gives the off degradation of create_release and attaches nothing.",
    "done_when": "`uv run pytest tests/extension/adapter/git/plain/test_release.py -n 2` collects every test, and they fail only because the pinned overrides are missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.extension.adapter.git.plain.plain, class PlainGitAdapter: overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], which returns self.off(\"create_release\"); release_assets(self, tag: str) -> Union[List[str], Degradation], which returns self.off(\"release_assets\"); and secret_exists(self, name: str) -> Union[bool, Degradation], which returns self.off(\"secret_exists\"). So create_release(tag, notes, assets) of GitHostAdapter on plain Git gives the off degradation of create_release and attaches nothing.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests: the new errors of the release flow",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/release/exception/test_release_errors.py"
    ],
    "brief": "Extend the test of module/board/release/exception for the six new errors. Each is an SEReleaseError, has its EXIT_CODE, keeps its message and action, and is re-exported in the sorted __all__ of the package. Keep the existing tests. Specs: UC-F6-11 error flows 1, 2, 6, 7 and 8 and alternative flow 2 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md), BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md), BR-F6-10 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.exception.release_errors, re-exported by hscaffold.module.board.release.exception in its sorted __all__. Each new error is a subclass of SEReleaseError, is built as SEError(message, action), and has EXIT_CODE: ClassVar[ExitCode]:\n- SEReleaseBuildFailed (ExitCode.FAILURE): a version or build step of an artefact failed.\n- SEReleaseNotReached (ExitCode.FAILURE): the step of the release asked for is not reached. Its message names the tickets left.\n- SEReleaseOutOfOrder (ExitCode.USAGE): an earlier reached release of the page is not released yet. Its message names that version.\n- SEReleasePublicationFailed (ExitCode.FAILURE): the publish command of an artefact failed.\n- SEReleasePublicationRefused (ExitCode.FAILURE): the same version is on the index or registry with another checksum, and nothing is overwritten.\n- SEReleaseSecretMissing (ExitCode.FAILURE): the secret of an artefact is missing. Its message names the credential-key.\nThe existing errors are unchanged, and the classes are in name order after SEReleaseError.",
    "done_when": "`uv run pytest tests/module/board/release/exception -n 2` collects every test. Only the new ones fail, because the classes are missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.board.release.exception.release_errors, re-exported by hscaffold.module.board.release.exception in its sorted __all__. Each new error is a subclass of SEReleaseError, is built as SEError(message, action), and has EXIT_CODE: ClassVar[ExitCode]:\n- SEReleaseBuildFailed (ExitCode.FAILURE): a version or build step of an artefact failed.\n- SEReleaseNotReached (ExitCode.FAILURE): the step of the release asked for is not reached. Its message names the tickets left.\n- SEReleaseOutOfOrder (ExitCode.USAGE): an earlier reached release of the page is not released yet. Its message names that version.\n- SEReleasePublicationFailed (ExitCode.FAILURE): the publish command of an artefact failed.\n- SEReleasePublicationRefused (ExitCode.FAILURE): the same version is on the index or registry with another checksum, and nothing is overwritten.\n- SEReleaseSecretMissing (ExitCode.FAILURE): the secret of an artefact is missing. Its message names the credential-key.\nThe existing errors are unchanged, and the classes are in name order after SEReleaseError.",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests: the publication decision, the publish steps and the folder index",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/release/publish/test_publish.py",
      "tests/module/board/release/publish/index/folder/test_folder.py",
      "tests/module/board/release/publish/publishing_pack.py"
    ],
    "brief": "Test the publication rules (REQ-T02-07 criteria 5, 8 and 9 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, UC-F6-11 alternative flow 5 and error flow 8 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md).\n- decide: a missing remote file is PUBLISH, an equal checksum (in any case) is SKIP, a different one is REFUSE.\n- secret_name and credential_keys.\n- publish_steps for a package (through a stand-in LanguagePack that returns a ReleaseArtefact; you may reuse tests/module/board/release/artefact/step/stand_in_pack.py by import), an image with and without a registry, and a binary or archive giving no step; [] without a release section; and SEReleaseVersionRefused.\n- FolderIndex over a temporary folder: a relative folder, an absolute folder and a file:// address are handled, http(s) is not; the SHA-256 of a present file; None for an absent one.\nUse asyncio.run for the coroutine, as AGENT.md asks.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.publish.publish, class ArtefactPublication:\n- IMAGE_PUSH: ClassVar[Tuple[str, ...]] = (\"docker\", \"push\")\n- PUBLISH_PREFIX: ClassVar[str] = \"publish-\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def decide(self, local_sha256: str, remote_sha256: Optional[str]) -> PublicationDecision: None gives PUBLISH, an equal checksum ignoring case gives SKIP, and a different one gives REFUSE. PublicationDecision is from hscaffold.model.module.board.release.artefact.record.enums.\n- def secret_name(self, credential_key: str) -> str: upper case, with every character outside A-Z, 0-9 and _ turned into _, so \"pypi-token\" gives \"PYPI_TOKEN\".\n- def credential_keys(self, config: HarnessConfig) -> List[str]: the credential_key of each artefact of release.artefacts that has a publish_to and a credential_key, once each, in order. It returns [] without a release section.\n- def publish_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]: one CiStep per artefact with a publish_to, in the order of release.artefacts, named PUBLISH_PREFIX + name.\n  - A package runs its pack's ReleaseArtefact.publish, in the working folder that ArtefactSteps gives its build step.\n  - An image runs IMAGE_PUSH + [\"<registry>/<image>:<version>\"], or \"<image>:<version>\" without a registry, in its folder.\n  - A binary or an archive has no step: it is only attached to the host's release.\n  - It returns [] without a release section. It raises SEReleaseVersionRefused for a version that is not x.y.z, and SEArtefactPackMissingError as ArtefactSteps does.\nModule hscaffold.module.board.release.publish.index.index, class ArtefactIndex(ABC):\n- @abstractmethod async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]: the SHA-256 of the file of the record's name on its publish_to at the version, or None when it is not there.\nModule hscaffold.module.board.release.publish.index.folder.folder, class FolderIndex(ArtefactIndex):\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def handles(self, publish_to: str) -> bool: True for a file:// address or a path (a relative one is read from root), and False for http, https and any other scheme.\n- async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]: the lower-case SHA-256 of <folder>/<the last part of record.file> when that file exists. It returns None when the file does not exist, or when publish_to is None or not handled.\nReleaseArtefactRecord, of hscaffold.model.module.board.release.artefact.record.record, has the fields name, kind, file, sha256, publish_to, address and state.",
    "done_when": "`uv run pytest tests/module/board/release/publish/test_publish.py tests/module/board/release/publish/index -n 2` collects every test, and they fail only because the pinned modules are missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.board.release.publish.publish, class ArtefactPublication:\n- IMAGE_PUSH: ClassVar[Tuple[str, ...]] = (\"docker\", \"push\")\n- PUBLISH_PREFIX: ClassVar[str] = \"publish-\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def decide(self, local_sha256: str, remote_sha256: Optional[str]) -> PublicationDecision: None gives PUBLISH, an equal checksum ignoring case gives SKIP, and a different one gives REFUSE. PublicationDecision is from hscaffold.model.module.board.release.artefact.record.enums.\n- def secret_name(self, credential_key: str) -> str: upper case, with every character outside A-Z, 0-9 and _ turned into _, so \"pypi-token\" gives \"PYPI_TOKEN\".\n- def credential_keys(self, config: HarnessConfig) -> List[str]: the credential_key of each artefact of release.artefacts that has a publish_to and a credential_key, once each, in order. It returns [] without a release section.\n- def publish_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]: one CiStep per artefact with a publish_to, in the order of release.artefacts, named PUBLISH_PREFIX + name.\n  - A package runs its pack's ReleaseArtefact.publish, in the working folder that ArtefactSteps gives its build step.\n  - An image runs IMAGE_PUSH + [\"<registry>/<image>:<version>\"], or \"<image>:<version>\" without a registry, in its folder.\n  - A binary or an archive has no step: it is only attached to the host's release.\n  - It returns [] without a release section. It raises SEReleaseVersionRefused for a version that is not x.y.z, and SEArtefactPackMissingError as ArtefactSteps does.\nModule hscaffold.module.board.release.publish.index.index, class ArtefactIndex(ABC):\n- @abstractmethod async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]: the SHA-256 of the file of the record's name on its publish_to at the version, or None when it is not there.\nModule hscaffold.module.board.release.publish.index.folder.folder, class FolderIndex(ArtefactIndex):\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def handles(self, publish_to: str) -> bool: True for a file:// address or a path (a relative one is read from root), and False for http, https and any other scheme.\n- async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]: the lower-case SHA-256 of <folder>/<the last part of record.file> when that file exists. It returns None when the file does not exist, or when publish_to is None or not handled.\nReleaseArtefactRecord, of hscaffold.model.module.board.release.artefact.record.record, has the fields name, kind, file, sha256, publish_to, address and state.",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Tests: the build of a release's artefacts and its factory",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/release/build/test_build.py",
      "tests/module/board/release/build/stand_in_pack.py",
      "tests/module/board/release/build/factory/test_factory.py",
      "tests/module/board/release/build",
      ".gitignore"
    ],
    "brief": "Test the runnable that writes the version, builds every selected artefact into the artefacts folder, checks the versions and records the checksums (REQ-T02-07 criteria 5 to 7 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, UC-F6-11 error flows 5 and 6 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md, platforms docs/specs/05-non-functional/platforms.md#measure).\n- Write a stand-in LanguagePack (stand_in_pack.py) whose version and build commands are `python -c` scripts that write a minimal real wheel (a zip with METADATA at the version) under a dist/ folder of a temporary project.\n- Test: the records are sorted, each with its SHA-256 and sha256sums.txt written; names=[] or no release section runs nothing; names selects some artefacts; a failing build step sets failed_step and raises SEReleaseBuildFailed, with no later step run; a wheel at another version raises SEArtefactVersionMismatchError; run_steps=False only gathers the files already built; an archive and a binary output are gathered with their versioned names; two runs on the same tree give the same names; close() after a failed initialize is safe.\n- The factory test: create() returns a new ArtefactBuild with the parameters given.\nLeave the image out: it needs Docker. Use asyncio.run, and real processes, not mocks.\n\nPlan change 2026-12-30: you own .gitignore. Its line 9, `build/`, is unanchored, so it ignores both tests/module/board/release/build/ (yours) and src/hscaffold/module/board/release/build/ (K30). Change that one line to `/build/`, so that only the root build folder stays ignored, and change nothing else in the file. Then hand off your three test files, which `handoff` skipped while they were ignored.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.build.build, class ArtefactBuild(AsyncRunnable):\n- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, names: Optional[Sequence[str]] = None, run_steps: bool = True, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None. names holds the artefacts the release builds: None for every one of release.artefacts, [] for none. With run_steps False it only gathers the files that the workflow's steps already built. packs is the PackSet of hscaffold.module.setup.generation.pack.set, a new set when None.\n- records: List[ReleaseArtefactRecord], set by run(): state BUILT, file relative to out_dir in POSIX form, publish_to from the artefact's configuration, sorted by file.\n- checksum_file: Optional[Path]: out_dir / ArtefactChecksums.FILE_NAME once written, None when no artefact is selected.\n- failed_step: Optional[str]: the name of the step that failed, else None.\n- async def initialize(self) -> None: creates out_dir when an artefact is selected.\n- async def run(self) -> None:\n  - With run_steps, it runs the steps of ArtefactSteps().steps(<the configuration of the selected artefacts only>, version, packs.packs(config)) in order, each through FixedCommandFactory(step.arguments, root / step.working_folder). At the first non-zero exit it sets failed_step and raises SEReleaseBuildFailed naming the step, and no later step runs.\n  - It then gathers the files into out_dir: a package's files, found with ArtefactChecksums().find under its folder from the patterns of its pack's ReleaseArtefact.files and copied; a binary's ArtefactOutputs().collect; an archive's ArtefactArchive().make; and an image saved with docker image save --output <out_dir>/<name>-<version>.tar <image>:<version>, run only with run_steps.\n  - ArtefactVersionCheck().check(<the package files>, version) raises SEArtefactVersionMismatchError for a file of another version.\n  - Then it calls ArtefactChecksums().record per artefact and ArtefactChecksums().write(<every record>, out_dir).\n  - With no artefact selected, nothing runs and records stays []. Two runs on one tree give the same names: sorted POSIX paths, with no time or system in a name.\n- async def close(self) -> None: safe after a failed or partial initialize.\nModule hscaffold.module.board.release.build.factory.factory, class ArtefactBuildFactory(RunnableFactory[ArtefactBuild]):\n- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, names: Optional[Sequence[str]] = None, run_steps: bool = True, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def create(self) -> ArtefactBuild: a new runnable, not yet initialised.\nErrors: SEReleaseBuildFailed of hscaffold.module.board.release.exception; SEArtefactVersionMismatchError and SEArtefactFileMissingError of hscaffold.module.board.release.artefact.exception.",
    "done_when": "`uv run pytest tests/module/board/release/build -n 2` collects every test, and they fail only because the pinned modules are missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.board.release.build.build, class ArtefactBuild(AsyncRunnable):\n- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, names: Optional[Sequence[str]] = None, run_steps: bool = True, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None. names holds the artefacts the release builds: None for every one of release.artefacts, [] for none. With run_steps False it only gathers the files that the workflow's steps already built. packs is the PackSet of hscaffold.module.setup.generation.pack.set, a new set when None.\n- records: List[ReleaseArtefactRecord], set by run(): state BUILT, file relative to out_dir in POSIX form, publish_to from the artefact's configuration, sorted by file.\n- checksum_file: Optional[Path]: out_dir / ArtefactChecksums.FILE_NAME once written, None when no artefact is selected.\n- failed_step: Optional[str]: the name of the step that failed, else None.\n- async def initialize(self) -> None: creates out_dir when an artefact is selected.\n- async def run(self) -> None:\n  - With run_steps, it runs the steps of ArtefactSteps().steps(<the configuration of the selected artefacts only>, version, packs.packs(config)) in order, each through FixedCommandFactory(step.arguments, root / step.working_folder). At the first non-zero exit it sets failed_step and raises SEReleaseBuildFailed naming the step, and no later step runs.\n  - It then gathers the files into out_dir: a package's files, found with ArtefactChecksums().find under its folder from the patterns of its pack's ReleaseArtefact.files and copied; a binary's ArtefactOutputs().collect; an archive's ArtefactArchive().make; and an image saved with docker image save --output <out_dir>/<name>-<version>.tar <image>:<version>, run only with run_steps.\n  - ArtefactVersionCheck().check(<the package files>, version) raises SEArtefactVersionMismatchError for a file of another version.\n  - Then it calls ArtefactChecksums().record per artefact and ArtefactChecksums().write(<every record>, out_dir).\n  - With no artefact selected, nothing runs and records stays []. Two runs on one tree give the same names: sorted POSIX paths, with no time or system in a name.\n- async def close(self) -> None: safe after a failed or partial initialize.\nModule hscaffold.module.board.release.build.factory.factory, class ArtefactBuildFactory(RunnableFactory[ArtefactBuild]):\n- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, names: Optional[Sequence[str]] = None, run_steps: bool = True, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def create(self) -> ArtefactBuild: a new runnable, not yet initialised.\nErrors: SEReleaseBuildFailed of hscaffold.module.board.release.exception; SEArtefactVersionMismatchError and SEArtefactFileMissingError of hscaffold.module.board.release.artefact.exception.",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "Tests: the publication run of one artefact and its factory",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/release/publish/run/test_run.py",
      "tests/module/board/release/publish/run/stand_in_index.py",
      "tests/module/board/release/publish/run/factory/test_factory.py"
    ],
    "brief": "Test the runnable that publishes one artefact after the tag, skipping a file already published with the same checksum and refusing one published with another (REQ-T02-07 criterion 9 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, UC-F6-11 alternative flow 5 and error flows 2, 7 and 8 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md, security docs/specs/05-non-functional/security.md#measure).\n- Write an ArtefactIndex stand-in (stand_in_index.py) that answers scripted checksums.\n- Use a stand-in pack whose publish command is a `python -c` script that copies the file into a local index folder and fails when the variable of its secret is unset.\n- Test: a first publication runs the command once; a second run is SKIP and runs nothing (AC10); a different checksum is REFUSE, runs nothing and raises SEReleasePublicationRefused (AC11); a missing secret variable raises SEReleaseSecretMissing naming the credential-key, with nothing run; a failing command raises SEReleasePublicationFailed; an artefact with no publish_to gives decision None; the secret value never appears in caplog or in the published records.\n- The factory test: create() returns a new ArtefactPublishRun.\nUse asyncio.run.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.publish.run.run, class ArtefactPublishRun(AsyncRunnable):\n- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, records: Sequence[ReleaseArtefactRecord], name: str, index: Optional[ArtefactIndex] = None, environment: Optional[Mapping[str, str]] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None. name is the artefact to publish. index is FolderIndex(root) when None, and environment is os.environ when None.\n- decision: Optional[PublicationDecision], set by run().\n- published: List[ReleaseArtefactRecord]: the records of the artefact after run(). Their state is PUBLISHED, with address its publish_to, when the file was published now or skipped, and FAILED otherwise.\n- async def initialize(self) -> None\n- async def run(self) -> None:\n  - For each record of the artefact it awaits index.sha256(record, version) and calls ArtefactPublication().decide(record.sha256, <that remote checksum>).\n  - Any REFUSE: decision is REFUSE, nothing runs, and SEReleasePublicationRefused names the file.\n  - Every record SKIP: decision is SKIP and nothing runs.\n  - Otherwise decision is PUBLISH, and the artefact's step of ArtefactPublication().publish_steps(config, version, packs.packs(config)), named \"publish-<name>\", runs once through FixedCommandFactory(step.arguments, root / step.working_folder, environment).\n  - The variable ArtefactPublication().secret_name(<the artefact's credential_key>) must be set and not empty in environment, else SEReleaseSecretMissing names the credential-key and nothing runs.\n  - A non-zero exit raises SEReleasePublicationFailed.\n  - An artefact with no publish_to, or with no step, leaves decision None and published empty.\n  - The secret's value is never logged or printed.\n- async def close(self) -> None\nModule hscaffold.module.board.release.publish.run.factory.factory, class ArtefactPublishRunFactory(RunnableFactory[ArtefactPublishRun]):\n- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, records: Sequence[ReleaseArtefactRecord], name: str, index: Optional[ArtefactIndex] = None, environment: Optional[Mapping[str, str]] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def create(self) -> ArtefactPublishRun\nArtefactIndex(ABC), of hscaffold.module.board.release.publish.index.index, has @abstractmethod async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]. The errors come from hscaffold.module.board.release.exception.",
    "done_when": "`uv run pytest tests/module/board/release/publish/run -n 2` collects every test, and they fail only because the pinned modules are missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.board.release.publish.run.run, class ArtefactPublishRun(AsyncRunnable):\n- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, records: Sequence[ReleaseArtefactRecord], name: str, index: Optional[ArtefactIndex] = None, environment: Optional[Mapping[str, str]] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None. name is the artefact to publish. index is FolderIndex(root) when None, and environment is os.environ when None.\n- decision: Optional[PublicationDecision], set by run().\n- published: List[ReleaseArtefactRecord]: the records of the artefact after run(). Their state is PUBLISHED, with address its publish_to, when the file was published now or skipped, and FAILED otherwise.\n- async def initialize(self) -> None\n- async def run(self) -> None:\n  - For each record of the artefact it awaits index.sha256(record, version) and calls ArtefactPublication().decide(record.sha256, <that remote checksum>).\n  - Any REFUSE: decision is REFUSE, nothing runs, and SEReleasePublicationRefused names the file.\n  - Every record SKIP: decision is SKIP and nothing runs.\n  - Otherwise decision is PUBLISH, and the artefact's step of ArtefactPublication().publish_steps(config, version, packs.packs(config)), named \"publish-<name>\", runs once through FixedCommandFactory(step.arguments, root / step.working_folder, environment).\n  - The variable ArtefactPublication().secret_name(<the artefact's credential_key>) must be set and not empty in environment, else SEReleaseSecretMissing names the credential-key and nothing runs.\n  - A non-zero exit raises SEReleasePublicationFailed.\n  - An artefact with no publish_to, or with no step, leaves decision None and published empty.\n  - The secret's value is never logged or printed.\n- async def close(self) -> None\nModule hscaffold.module.board.release.publish.run.factory.factory, class ArtefactPublishRunFactory(RunnableFactory[ArtefactPublishRun]):\n- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, records: Sequence[ReleaseArtefactRecord], name: str, index: Optional[ArtefactIndex] = None, environment: Optional[Mapping[str, str]] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def create(self) -> ArtefactPublishRun\nArtefactIndex(ABC), of hscaffold.module.board.release.publish.index.index, has @abstractmethod async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]. The errors come from hscaffold.module.board.release.exception.",
    "wave": 1
  },
  {
    "id": "K13",
    "title": "Tests: the release note of a definition and ARTEFACTS.md",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/release/document/note/test_note.py",
      "tests/module/board/release/document/test_artefact.py"
    ],
    "brief": "Test the release note and the list of artefacts (UC-F6-11 step 9 and alternative flow 3, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md, 'Files written'; BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md; E-F6-03 docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md; D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- test_note.py tests each method of ReleaseNote: the exact lines, the sort by file, NO_ARTEFACT, and the ATTACHED_ONLY target.\n- test_artefact.py tests ReleaseDocuments.write with a definition, tickets and artefact records, in a temporary project:\n  - RELEASE_NOTES.md holds the heading, each ticket, each change, the test summary and each artefact with its SHA-256;\n  - ARTEFACTS.md is written and listed in the result;\n  - a definition that says none gives NO_ARTEFACT;\n  - with no definition and no artefact, the files and bytes are those of today (compare with a write made through the same call without the new parameters);\n  - a failing suite or a missing report still writes nothing.\nBuild the records with the pinned models, and ReleaseDefinition and BoardRecord as tests/module/board/release/definition/listing/helpers.py does.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.document.note.note, class ReleaseNote:\n- NO_ARTEFACT: ClassVar[str] = \"No artefact was built.\"\n- ATTACHED_ONLY: ClassVar[str] = \"attached to the host's release\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def heading(self, definition: Optional[ReleaseDefinition]) -> str: \"\" for None, else \"<definition.name>, reached when <definition.step joined by ', '> is done.\"\n- def tickets(self, tickets: Sequence[BoardRecord]) -> str: one \"- <roadmap_id> <title>\" line per ticket, in the order given, joined by line feeds; \"No ticket.\" for none.\n- def artefacts(self, records: Sequence[ReleaseArtefactRecord]) -> str: one \"- <name> (<kind value>): <file>, SHA-256 <sha256>, <address, else publish_to, else ATTACHED_ONLY>\" line per record, sorted by file, joined by line feeds; NO_ARTEFACT for none.\n- def artefact_list(self, version: str, records: Sequence[ReleaseArtefactRecord]) -> str: the text of ARTEFACTS.md. It is \"# Artefacts of v<version>\", a blank line, then the table \"| Name | Kind | File | SHA-256 | Published to |\" with its separator row \"| --- | --- | --- | --- | --- |\" and one row per record, sorted by file (the last cell is publish_to, else ATTACHED_ONLY). With no record, NO_ARTEFACT stands in place of the table. The text ends with one line feed.\nModule hscaffold.module.board.release.document.document, class ReleaseDocuments:\n- ARTEFACTS_FILE: ClassVar[str] = \"ARTEFACTS.md\"\n- def artefacts_path(self, version: str) -> str: \"docs/releases/v<version>/ARTEFACTS.md\"\n- def write(self, record: ReleaseRecord, reports: Path, definition: Optional[ReleaseDefinition] = None, tickets: Sequence[BoardRecord] = ()) -> List[str]:\n  - With definition None and record.artefacts empty, it writes the same files and bytes as today (D47).\n  - Otherwise the release notes are filled from src/hscaffold/conf/templates/board/release/definition-notes.md, which takes the placeholders of notes.md plus heading, tickets and artefacts. ARTEFACTS.md is written from ReleaseNote().artefact_list(record.version, record.artefacts) in the same TextFile().replace_all.\n  - The refusals, SEReleaseReportMissing and SEReleaseSuiteFailed, still come before any byte is written. The result is the sorted relative POSIX paths written.\n  - paths(version) and changelog_section(record) are unchanged.\nTypes: ReleaseDefinition of hscaffold.model.module.board.release.definition.definition, BoardRecord of hscaffold.model.module.board.record.record, ReleaseArtefactRecord of hscaffold.model.module.board.release.artefact.record.record, and ReleaseRecord of hscaffold.model.module.board.release.record.record, which gains definition: Optional[str] and artefacts: List[ReleaseArtefactRecord].",
    "done_when": "`uv run pytest tests/module/board/release/document -n 2` collects every test. The new ones fail only because the pinned code is missing, and test_document.py still passes. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.board.release.document.note.note, class ReleaseNote:\n- NO_ARTEFACT: ClassVar[str] = \"No artefact was built.\"\n- ATTACHED_ONLY: ClassVar[str] = \"attached to the host's release\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def heading(self, definition: Optional[ReleaseDefinition]) -> str: \"\" for None, else \"<definition.name>, reached when <definition.step joined by ', '> is done.\"\n- def tickets(self, tickets: Sequence[BoardRecord]) -> str: one \"- <roadmap_id> <title>\" line per ticket, in the order given, joined by line feeds; \"No ticket.\" for none.\n- def artefacts(self, records: Sequence[ReleaseArtefactRecord]) -> str: one \"- <name> (<kind value>): <file>, SHA-256 <sha256>, <address, else publish_to, else ATTACHED_ONLY>\" line per record, sorted by file, joined by line feeds; NO_ARTEFACT for none.\n- def artefact_list(self, version: str, records: Sequence[ReleaseArtefactRecord]) -> str: the text of ARTEFACTS.md. It is \"# Artefacts of v<version>\", a blank line, then the table \"| Name | Kind | File | SHA-256 | Published to |\" with its separator row \"| --- | --- | --- | --- | --- |\" and one row per record, sorted by file (the last cell is publish_to, else ATTACHED_ONLY). With no record, NO_ARTEFACT stands in place of the table. The text ends with one line feed.\nModule hscaffold.module.board.release.document.document, class ReleaseDocuments:\n- ARTEFACTS_FILE: ClassVar[str] = \"ARTEFACTS.md\"\n- def artefacts_path(self, version: str) -> str: \"docs/releases/v<version>/ARTEFACTS.md\"\n- def write(self, record: ReleaseRecord, reports: Path, definition: Optional[ReleaseDefinition] = None, tickets: Sequence[BoardRecord] = ()) -> List[str]:\n  - With definition None and record.artefacts empty, it writes the same files and bytes as today (D47).\n  - Otherwise the release notes are filled from src/hscaffold/conf/templates/board/release/definition-notes.md, which takes the placeholders of notes.md plus heading, tickets and artefacts. ARTEFACTS.md is written from ReleaseNote().artefact_list(record.version, record.artefacts) in the same TextFile().replace_all.\n  - The refusals, SEReleaseReportMissing and SEReleaseSuiteFailed, still come before any byte is written. The result is the sorted relative POSIX paths written.\n  - paths(version) and changelog_section(record) are unchanged.\nTypes: ReleaseDefinition of hscaffold.model.module.board.release.definition.definition, BoardRecord of hscaffold.model.module.board.record.record, ReleaseArtefactRecord of hscaffold.model.module.board.release.artefact.record.record, and ReleaseRecord of hscaffold.model.module.board.release.record.record, which gains definition: Optional[str] and artefacts: List[ReleaseArtefactRecord].",
    "wave": 1
  },
  {
    "id": "K14",
    "title": "Tests: the choice of the reached release and the statuses of the listing",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/release/definition/choice/test_choice.py",
      "tests/module/board/release/definition/listing/test_statuses.py"
    ],
    "brief": "Test which release `hscaffold release [<version>]` takes (UC-F6-11 trigger, alternative flows 1 and 2, error flow 1, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md; BR-F6-10 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md; UC-F6-06 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md; E-F6-05 docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md).\n- test_choice.py:\n  - the first reached release is taken with no version, and None comes back when none is reached;\n  - a version no definition has gives None (a release by hand);\n  - a pending one raises SEReleaseNotReached naming the tickets left;\n  - the second of two reached releases raises SEReleaseOutOfOrder naming the first (AC5);\n  - a released one is returned;\n  - artefact_names for all, none, a list and no definition.\n- test_statuses.py: ReleaseListing.statuses() over a sample roadmap, a releases page and a Git repository in a temporary folder:\n  - None without a page and with a refused page, with nothing printed;\n  - the statuses in page order, a release reached once the last ticket of P2 is merged (AC1);\n  - tickets(definition) gives the board records of the step in roadmap order.\nReuse tests/module/board/release/definition/listing/helpers.py by import.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.definition.choice.choice, class ReleaseChoice:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def choose(self, statuses: Sequence[ReleaseStatus], wanted: Optional[str]) -> Optional[ReleaseStatus]: statuses are in the order of the page.\n  - With wanted None it returns the first status whose state is REACHED, or None when none is.\n  - With wanted given, it returns None when no definition has that version (a release by hand, UC-F6-06), and the status when it is RELEASED.\n  - A PENDING one raises SEReleaseNotReached, whose message names status.left joined by ', '.\n  - A REACHED or FAILED one with a REACHED or FAILED status earlier in the page raises SEReleaseOutOfOrder naming that earlier version.\n  - Otherwise it returns its status.\n- def artefact_names(self, definition: Optional[ReleaseDefinition]) -> Optional[List[str]]: None when there is no definition, or when its artefacts is empty or holds only ReleaseDefinition.ALL; [] when it holds only ReleaseDefinition.NONE; else the names, in order.\nModule hscaffold.module.board.release.definition.listing.listing, class ReleaseListing. show() prints and returns as today, now built on statuses().\n- async def statuses(self) -> Optional[List[ReleaseStatus]]: None when the releases page does not exist, or when its check gives a finding (logged at WARNING, nothing printed); otherwise one status per definition, in page order, as show() lists them.\n- def tickets(self, definition: ReleaseDefinition) -> List[BoardRecord]: the board records of the tickets of the definition's step (ReleaseSteps.tickets(definition.step_kind, definition.step)), in roadmap order; [] when the roadmap cannot be read.\nTypes: ReleaseStatus of hscaffold.model.module.board.release.definition.status.status; ReleaseDefinitionState, which gains FAILED and RELEASING; SEReleaseNotReached and SEReleaseOutOfOrder of hscaffold.module.board.release.exception.",
    "done_when": "`uv run pytest tests/module/board/release/definition/choice tests/module/board/release/definition/listing -n 2` collects every test. The new ones fail only because the pinned code is missing, and the existing listing tests pass. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.board.release.definition.choice.choice, class ReleaseChoice:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def choose(self, statuses: Sequence[ReleaseStatus], wanted: Optional[str]) -> Optional[ReleaseStatus]: statuses are in the order of the page.\n  - With wanted None it returns the first status whose state is REACHED, or None when none is.\n  - With wanted given, it returns None when no definition has that version (a release by hand, UC-F6-06), and the status when it is RELEASED.\n  - A PENDING one raises SEReleaseNotReached, whose message names status.left joined by ', '.\n  - A REACHED or FAILED one with a REACHED or FAILED status earlier in the page raises SEReleaseOutOfOrder naming that earlier version.\n  - Otherwise it returns its status.\n- def artefact_names(self, definition: Optional[ReleaseDefinition]) -> Optional[List[str]]: None when there is no definition, or when its artefacts is empty or holds only ReleaseDefinition.ALL; [] when it holds only ReleaseDefinition.NONE; else the names, in order.\nModule hscaffold.module.board.release.definition.listing.listing, class ReleaseListing. show() prints and returns as today, now built on statuses().\n- async def statuses(self) -> Optional[List[ReleaseStatus]]: None when the releases page does not exist, or when its check gives a finding (logged at WARNING, nothing printed); otherwise one status per definition, in page order, as show() lists them.\n- def tickets(self, definition: ReleaseDefinition) -> List[BoardRecord]: the board records of the tickets of the definition's step (ReleaseSteps.tickets(definition.step_kind, definition.step)), in roadmap order; [] when the roadmap cannot be read.\nTypes: ReleaseStatus of hscaffold.model.module.board.release.definition.status.status; ReleaseDefinitionState, which gains FAILED and RELEASING; SEReleaseNotReached and SEReleaseOutOfOrder of hscaffold.module.board.release.exception.",
    "wave": 1
  },
  {
    "id": "K15",
    "title": "Tests: the summary of what will be released",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/release/summary/test_summary.py"
    ],
    "brief": "Test the lines the release prints before the confirmation, and with --dry-run (UC-F6-11 main flow step 4 and alternative flows 3 and 6, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md; BR-F6-10 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md).\n- The exact lines for a definition with its tickets, changes with and without a number, an artefact with a publish_to and one without, no artefact (NO_ARTEFACT), and no definition (no version line).\n- With commands, the version steps under a \"version\" line and each build-<name>/publish-<name> step under its artefact.\nBuild ReleaseArtefactConfig, CiStep, ReleaseChange, ReleaseDefinition and BoardRecord directly. One TestReleaseSummary class.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.summary.summary, class ReleaseSummary:\n- VERSION_LINE: ClassVar[str] = \"Release {version}: {name}, reached when {step} is done.\"\n- TICKET_LINE: ClassVar[str] = \"  {id} {title}\"\n- PULL_LINE: ClassVar[str] = \"  #{number} {title}\"\n- ARTEFACT_LINE: ClassVar[str] = \"  {name} ({kind}): {target}\"\n- ATTACHED_ONLY: ClassVar[str] = \"attached to the host's release\"\n- VERSION_STEPS: ClassVar[str] = \"  version\"\n- COMMAND_LINE: ClassVar[str] = \"    {step}: {command}\"\n- NO_ARTEFACT: ClassVar[str] = \"No artefact is built.\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def lines(self, version: str, definition: Optional[ReleaseDefinition], tickets: Sequence[BoardRecord], changes: Sequence[ReleaseChange], artefacts: Sequence[ReleaseArtefactConfig], commands: Sequence[CiStep] = ()) -> List[str]: the lines, in this order:\n  - VERSION_LINE, only with a definition (step is definition.step joined by ', ');\n  - one TICKET_LINE per ticket (roadmap_id, title);\n  - one PULL_LINE per change with a number;\n  - one ARTEFACT_LINE per artefact, in order (kind is its value, target its publish_to or ATTACHED_ONLY), or the single NO_ARTEFACT line when artefacts is empty;\n  - with commands (a dry run), VERSION_STEPS followed by one COMMAND_LINE per step whose name starts with neither \"build-\" nor \"publish-\". Each step named build-<name> or publish-<name> gives a COMMAND_LINE right after the ARTEFACT_LINE of <name> (step is the step's name, command shlex.join(step.arguments)).\nTypes: ReleaseArtefactConfig of hscaffold.model.core.config.release.artefact.config, CiStep of hscaffold.model.extension.pack.ci.step.step, ReleaseChange of hscaffold.model.module.board.release.change.change, ReleaseDefinition of hscaffold.model.module.board.release.definition.definition, and BoardRecord of hscaffold.model.module.board.record.record.",
    "done_when": "`uv run pytest tests/module/board/release/summary -n 2` collects every test, and they fail only because the pinned module is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.board.release.summary.summary, class ReleaseSummary:\n- VERSION_LINE: ClassVar[str] = \"Release {version}: {name}, reached when {step} is done.\"\n- TICKET_LINE: ClassVar[str] = \"  {id} {title}\"\n- PULL_LINE: ClassVar[str] = \"  #{number} {title}\"\n- ARTEFACT_LINE: ClassVar[str] = \"  {name} ({kind}): {target}\"\n- ATTACHED_ONLY: ClassVar[str] = \"attached to the host's release\"\n- VERSION_STEPS: ClassVar[str] = \"  version\"\n- COMMAND_LINE: ClassVar[str] = \"    {step}: {command}\"\n- NO_ARTEFACT: ClassVar[str] = \"No artefact is built.\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def lines(self, version: str, definition: Optional[ReleaseDefinition], tickets: Sequence[BoardRecord], changes: Sequence[ReleaseChange], artefacts: Sequence[ReleaseArtefactConfig], commands: Sequence[CiStep] = ()) -> List[str]: the lines, in this order:\n  - VERSION_LINE, only with a definition (step is definition.step joined by ', ');\n  - one TICKET_LINE per ticket (roadmap_id, title);\n  - one PULL_LINE per change with a number;\n  - one ARTEFACT_LINE per artefact, in order (kind is its value, target its publish_to or ATTACHED_ONLY), or the single NO_ARTEFACT line when artefacts is empty;\n  - with commands (a dry run), VERSION_STEPS followed by one COMMAND_LINE per step whose name starts with neither \"build-\" nor \"publish-\". Each step named build-<name> or publish-<name> gives a COMMAND_LINE right after the ARTEFACT_LINE of <name> (step is the step's name, command shlex.join(step.arguments)).\nTypes: ReleaseArtefactConfig of hscaffold.model.core.config.release.artefact.config, CiStep of hscaffold.model.extension.pack.ci.step.step, ReleaseChange of hscaffold.model.module.board.release.change.change, ReleaseDefinition of hscaffold.model.module.board.release.definition.definition, and BoardRecord of hscaffold.model.module.board.record.record.",
    "wave": 1
  },
  {
    "id": "K16",
    "title": "Tests: the host's release job after the tag",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/release/job/test_job.py",
      "tests/module/board/release/job/asset_host.py",
      "tests/module/board/release/job/stand_in_pack.py"
    ],
    "brief": "Test what a `--local` run in the host's release job does, gathering, attaching and publishing (UC-F6-11 steps 8 and 11, alternative flow 5, error flows 7 and 8, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md; FL-F6-03 docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md; BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md; I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations).\n- Write a GitHostAdapter stand-in (asset_host.py) that records create_release calls and the files attached, and answers release_assets.\n- Prepare an artefacts folder of built files in a temporary project, with a release section in the configuration.\n- Test: out_dir resolves release.artefacts-dir for the version; artefact() reads the variable; gather() returns the records without running a build step; attach() calls create_release once with every file and marks the records attached, a second attach uploads nothing new, and a degraded host marks the files failed and prints its warning; publish() publishes into a local index folder, skips on a second run, and propagates the refusal of another checksum.\nUse a stand-in pack whose publish command is a `python -c` copy, and asyncio.run.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.job.job, class ReleaseHostJob:\n- ARTEFACT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_RELEASE_ARTEFACT\"\n- VERSION_PLACEHOLDER: ClassVar[str] = \"<version>\"\n- ATTACHED_LINE: ClassVar[str] = \"Attached {file} to {tag}.\"\n- PUBLISHED_LINE: ClassVar[str] = \"Published {file} to {target}.\"\n- SKIPPED_LINE: ClassVar[str] = \"Already published: {file} to {target}.\"\n- def __init__(self, root: Path, config: HarnessConfig, adapter: GitHostAdapter, console: TerminalConsole, environment: Mapping[str, str], packs: Optional[PackSet] = None, index: Optional[ArtefactIndex] = None, logger: Optional[Logger] = None) -> None\n- def out_dir(self, version: str) -> Path: root / config.release.artefacts_dir, with VERSION_PLACEHOLDER replaced by the version. It uses ReleaseConfig's default artefacts_dir when config.release is None.\n- def artefact(self) -> Optional[str]: the stripped value of ARTEFACT_VARIABLE in environment, or None when it is unset or empty.\n- async def gather(self, version: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]: awaits ArtefactBuildFactory(root, config, version, self.out_dir(version), names, run_steps=False, packs=packs).create().execute() and returns the runnable's records; [] without artefacts.\n- async def attach(self, version: str, notes: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]: gathers the records, then calls adapter.create_release(\"v\" + version, notes, [out_dir / record.file for each record]) through asyncio.to_thread. Then it reads adapter.release_assets(\"v\" + version). The records whose file name is listed get state ATTACHED and print one ATTACHED_LINE each. The others, all of them when release_assets degrades, get state FAILED. Every Degradation is printed as a WARNING line \"<reason> <instead>\".\n- async def publish(self, version: str, name: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]: gathers the records, then awaits ArtefactPublishRunFactory(root, config, version, self.out_dir(version), records, name, index, environment, packs).create().execute(). It prints PUBLISHED_LINE, or SKIPPED_LINE when the decision is SKIP, per published record (target is its publish_to) and returns the run's published records. SEReleasePublicationRefused, SEReleasePublicationFailed and SEReleaseSecretMissing propagate.\nBuilt on: ArtefactBuildFactory(root, config, version, out_dir, names=None, run_steps=True, packs=None, logger=None) of hscaffold.module.board.release.build.factory.factory; ArtefactPublishRunFactory(root, config, version, out_dir, records, name, index=None, environment=None, packs=None, logger=None) of hscaffold.module.board.release.publish.run.factory.factory; ArtefactIndex of hscaffold.module.board.release.publish.index.index; and GitHostAdapter.create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation] and release_assets(self, tag: str) -> Union[List[str], Degradation].",
    "done_when": "`uv run pytest tests/module/board/release/job -n 2` collects every test, and they fail only because the pinned module is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.board.release.job.job, class ReleaseHostJob:\n- ARTEFACT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_RELEASE_ARTEFACT\"\n- VERSION_PLACEHOLDER: ClassVar[str] = \"<version>\"\n- ATTACHED_LINE: ClassVar[str] = \"Attached {file} to {tag}.\"\n- PUBLISHED_LINE: ClassVar[str] = \"Published {file} to {target}.\"\n- SKIPPED_LINE: ClassVar[str] = \"Already published: {file} to {target}.\"\n- def __init__(self, root: Path, config: HarnessConfig, adapter: GitHostAdapter, console: TerminalConsole, environment: Mapping[str, str], packs: Optional[PackSet] = None, index: Optional[ArtefactIndex] = None, logger: Optional[Logger] = None) -> None\n- def out_dir(self, version: str) -> Path: root / config.release.artefacts_dir, with VERSION_PLACEHOLDER replaced by the version. It uses ReleaseConfig's default artefacts_dir when config.release is None.\n- def artefact(self) -> Optional[str]: the stripped value of ARTEFACT_VARIABLE in environment, or None when it is unset or empty.\n- async def gather(self, version: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]: awaits ArtefactBuildFactory(root, config, version, self.out_dir(version), names, run_steps=False, packs=packs).create().execute() and returns the runnable's records; [] without artefacts.\n- async def attach(self, version: str, notes: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]: gathers the records, then calls adapter.create_release(\"v\" + version, notes, [out_dir / record.file for each record]) through asyncio.to_thread. Then it reads adapter.release_assets(\"v\" + version). The records whose file name is listed get state ATTACHED and print one ATTACHED_LINE each. The others, all of them when release_assets degrades, get state FAILED. Every Degradation is printed as a WARNING line \"<reason> <instead>\".\n- async def publish(self, version: str, name: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]: gathers the records, then awaits ArtefactPublishRunFactory(root, config, version, self.out_dir(version), records, name, index, environment, packs).create().execute(). It prints PUBLISHED_LINE, or SKIPPED_LINE when the decision is SKIP, per published record (target is its publish_to) and returns the run's published records. SEReleasePublicationRefused, SEReleasePublicationFailed and SEReleaseSecretMissing propagate.\nBuilt on: ArtefactBuildFactory(root, config, version, out_dir, names=None, run_steps=True, packs=None, logger=None) of hscaffold.module.board.release.build.factory.factory; ArtefactPublishRunFactory(root, config, version, out_dir, records, name, index=None, environment=None, packs=None, logger=None) of hscaffold.module.board.release.publish.run.factory.factory; ArtefactIndex of hscaffold.module.board.release.publish.index.index; and GitHostAdapter.create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation] and release_assets(self, tag: str) -> Union[List[str], Degradation].",
    "wave": 1
  },
  {
    "id": "K17",
    "title": "Tests: the rendered release workflow with and without artefacts",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/pipeline/release/test_artefact.py",
      "tests/extension/adapter/git/pipeline/release/test_unchanged.py",
      "tests/extension/adapter/git/pipeline/release/today/github.txt",
      "tests/extension/adapter/git/pipeline/release/today/gitlab.txt",
      "tests/extension/adapter/git/pipeline/release/today/bitbucket.txt"
    ],
    "brief": "Test the release workflow each Git host renders (REQ-T02-07 criteria 8 and 10, docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md; AC12 and AC14 of docs/tickets/T9.66/TICKET.md; BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md; D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- **First, before any code changes**, render today's pipeline with PipelineRender().render(config) for github, gitlab and bitbucket with languages [python] and no release section, and save each text, unchanged, as today/<host>.txt.\n- test_unchanged.py: the rendered text, with no release section and with a release section of no artefact, equals that file byte for byte.\n- test_artefact.py, with a release section declaring a Python package artefact with publish-to and credential-key (and an archive without publish-to), per host:\n  - in order: the version step's command (with ${VERSION}, never the sentinel), the build step, `hscaffold release \"$VERSION\" --local` before the tag, the tag, then the host's release step, then the publish step with HSCAFFOLD_RELEASE_ARTEFACT and its secret (${{ secrets.PYPI_TOKEN }} on GitHub, $PYPI_TOKEN on GitLab and Bitbucket), then the way back;\n  - the archive has no publish step;\n  - nothing adds the artefacts folder to a commit;\n  - HostSchema(host).problems(text) == [] (tests/extension/adapter/git/pipeline/host_schema.py);\n  - ReleaseJobRender.has_artefacts.\nModel the configuration on tests/extension/adapter/git/pipeline/test_release.py.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.setup.generation.pipeline.release.release, class ReleaseJobRender:\n- FOLDER: ClassVar[str] = \"release\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- STEP_PART: ClassVar[str] = \"step.yml\"\n- PUBLISH_PART: ClassVar[str] = \"publish.yml\"\n- SENTINEL_VERSION: ClassVar[str] = \"9999.9999.9999\"\n- VERSION_VARIABLE: ClassVar[str] = \"${VERSION}\"\n- def __init__(self, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def has_artefacts(self, config: HarnessConfig) -> bool: True when config.release names at least one artefact.\n- def job(self, config: HarnessConfig, parts: Path, values: Dict[str, str]) -> str: \"\" when parts / FOLDER / JOB_PART does not exist. Otherwise it fills that part with values (the placeholders PipelineRender gives release.yml) plus four more:\n  - \"version-steps\" and \"build-steps\": ArtefactSteps().version_steps and build_steps for SENTINEL_VERSION, each step filled from STEP_PART with name, folder, command and script, as PipelineRender fills step.yml, with SENTINEL_VERSION replaced by VERSION_VARIABLE;\n  - \"publish-steps\": one PUBLISH_PART per step of ArtefactPublication().publish_steps, filled with name, artefact (the artefact's name) and secret (ArtefactPublication().secret_name of its credential_key, empty without one);\n  - \"artefacts-dir\": release.artefacts-dir with <version> replaced by VERSION_VARIABLE.\nModule hscaffold.module.setup.generation.pipeline.render, class PipelineRender: render(config) and paths(config) keep their signatures. _release fills ReleaseJobRender().job(...) in place of release.yml when has_artefacts(config) is true and the host has a release/job.yml part. With no artefact declared, every rendered file is byte for byte today's.\nTemplates per host (github, gitlab, bitbucket), in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/release/:\n- job.yml: the release job with artefacts. A first step tells whether the tag v$VERSION exists, and every step before the tag is skipped when it does. Then come the version steps and the build steps, then hscaffold release \"$VERSION\" --local (suites, version check, checksums, documents), then the release pull request, which commits only tracked changes, CHANGELOG.md and docs/releases/v$VERSION and never the artefacts folder, then the wait for its merge and the tag. Then hscaffold release \"$VERSION\" --local again, which makes the host's release with the files, then one publish.yml per publication, then the way back.\n- step.yml: one neutral step of that job.\n- publish.yml: one step running hscaffold release \"$VERSION\" --local, with HSCAFFOLD_RELEASE_ARTEFACT=<artefact> and the variable <secret> read from the host's secret of that name: ${{ secrets.<secret> }} on GitHub, the masked CI/CD variable $<secret> on GitLab, and the secured repository variable $<secret> on Bitbucket.",
    "done_when": "The three today/*.txt files hold today's renders. `uv run pytest tests/extension/adapter/git/pipeline/release -n 2` collects every test: test_unchanged.py passes now, and test_artefact.py fails only because the pinned code is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.setup.generation.pipeline.release.release, class ReleaseJobRender:\n- FOLDER: ClassVar[str] = \"release\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- STEP_PART: ClassVar[str] = \"step.yml\"\n- PUBLISH_PART: ClassVar[str] = \"publish.yml\"\n- SENTINEL_VERSION: ClassVar[str] = \"9999.9999.9999\"\n- VERSION_VARIABLE: ClassVar[str] = \"${VERSION}\"\n- def __init__(self, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def has_artefacts(self, config: HarnessConfig) -> bool: True when config.release names at least one artefact.\n- def job(self, config: HarnessConfig, parts: Path, values: Dict[str, str]) -> str: \"\" when parts / FOLDER / JOB_PART does not exist. Otherwise it fills that part with values (the placeholders PipelineRender gives release.yml) plus four more:\n  - \"version-steps\" and \"build-steps\": ArtefactSteps().version_steps and build_steps for SENTINEL_VERSION, each step filled from STEP_PART with name, folder, command and script, as PipelineRender fills step.yml, with SENTINEL_VERSION replaced by VERSION_VARIABLE;\n  - \"publish-steps\": one PUBLISH_PART per step of ArtefactPublication().publish_steps, filled with name, artefact (the artefact's name) and secret (ArtefactPublication().secret_name of its credential_key, empty without one);\n  - \"artefacts-dir\": release.artefacts-dir with <version> replaced by VERSION_VARIABLE.\nModule hscaffold.module.setup.generation.pipeline.render, class PipelineRender: render(config) and paths(config) keep their signatures. _release fills ReleaseJobRender().job(...) in place of release.yml when has_artefacts(config) is true and the host has a release/job.yml part. With no artefact declared, every rendered file is byte for byte today's.\nTemplates per host (github, gitlab, bitbucket), in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/release/:\n- job.yml: the release job with artefacts. A first step tells whether the tag v$VERSION exists, and every step before the tag is skipped when it does. Then come the version steps and the build steps, then hscaffold release \"$VERSION\" --local (suites, version check, checksums, documents), then the release pull request, which commits only tracked changes, CHANGELOG.md and docs/releases/v$VERSION and never the artefacts folder, then the wait for its merge and the tag. Then hscaffold release \"$VERSION\" --local again, which makes the host's release with the files, then one publish.yml per publication, then the way back.\n- step.yml: one neutral step of that job.\n- publish.yml: one step running hscaffold release \"$VERSION\" --local, with HSCAFFOLD_RELEASE_ARTEFACT=<artefact> and the variable <secret> read from the host's secret of that name: ${{ secrets.<secret> }} on GitHub, the masked CI/CD variable $<secret> on GitLab, and the secured repository variable $<secret> on Bitbucket.",
    "wave": 1
  },
  {
    "id": "K18",
    "title": "Tests: the release flow with defined releases, its choice, summary, confirmation and secrets",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/release/release/stand_in_host.py",
      "tests/module/board/release/release/conftest.py",
      "tests/module/board/release/release/definition/test_definition.py",
      "tests/module/board/release/release/definition/test_summary.py"
    ],
    "brief": "Test ReleaseFlow.release() end to end on the stand-in host, for the acceptance criteria about definitions: AC1, AC3, AC4, AC5, AC6, AC7 and AC15 of docs/tickets/T9.66/TICKET.md (UC-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md, BR-F6-10 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md, UC-F6-06 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md, D62 docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md).\n- Extend the existing stand-in (stand_in_host.py; keep every test of tests/module/board/release/release/ passing) so that it records the attached files, answers secret_exists from a settable set of missing names (or a degradation), and answers release_assets. Add fixtures to conftest.py if needed. The folder holds 5 files, so the new tests go in definition/.\n- test_definition.py: --list shows 1.0.0 reached once P2's last ticket is merged and no workflow started (AC1); a decline starts nothing and returns 0, and an agent is refused (AC3); a pending release raises SEReleaseNotReached naming the tickets left, with nothing started (AC4); no version proposes the first reached one, and the second's version raises SEReleaseOutOfOrder (AC5); no releases page behaves as today, with the same lines and calls as the existing test_host.py (AC15).\n- test_summary.py: the step-4 lines before the confirmation; --dry-run prints the build and publish commands and starts nothing (AC6); a missing or unknown secret raises SEReleaseSecretMissing naming the credential-key before any confirmation or start (AC7).\nBuild the sample roadmap, releases page and Git repository in a temporary folder as tests/module/board/release/definition/listing/helpers.py does, and use a stand-in pack through the packs parameter. Use asyncio.run.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.release, class ReleaseFlow(BoardFlow). The constructor and async def release(self) -> int keep their signatures. New ClassVars:\n- DEFINITION_LINE: ClassVar[str] = \"{version}  {name}  {state}\": printed when the release of a definition ends, with state failed after a failing suite, build or run, and released once the followed run succeeded or a local release wrote its files.\n- PUBLISH_LINE: ClassVar[str] = \"Not done: publish {name}: {command}\": printed for each publication a local release leaves to the person.\nBehaviour of release(); the listing and the agent refusal are unchanged:\n1. It reads ReleaseListing(root, config, console).statuses(). None means no release defined (or a refused page), and the version is chosen as today. With no artefact declared either, the flow prints and writes exactly what it does today.\n2. ReleaseChoice().choose(statuses, self.version). SEReleaseNotReached and SEReleaseOutOfOrder propagate before anything is started, approved or written. The chosen definition's version is the release's version. With no version and none reached, it is UC-F6-06's next minor version.\n3. After the PLAN line of today, it prints ReleaseSummary().lines(version, definition, ReleaseListing.tickets(definition) or [], changes, the selected artefacts of release.artefacts), when there is a definition or a declared artefact. With dry_run it passes as commands ArtefactSteps().steps(...) plus ArtefactPublication().publish_steps(...) for the version, then returns 0 with nothing started.\n4. On a host with workflows and without --local, before the confirmation, it asks adapter.secret_exists(ArtefactPublication().secret_name(key)) for every key of ArtefactPublication().credential_keys(config). False or a Degradation raises SEReleaseSecretMissing naming the credential-key, and nothing is started. A decline prints DECLINED and returns 0. After the followed run it prints DEFINITION_LINE with released, or with failed before SEReleaseSuiteFailed propagates. When the definition's tag already exists (a release left incomplete after its tag), it asks the confirmation and starts the workflow again with the same input, so that only what is missing is attached or published.\n5. A local release (plain Git, or --local by a person): it runs the suites, then ArtefactBuild through ArtefactBuildFactory(run_steps=True) into ReleaseHostJob.out_dir(version), with ReleaseChoice().artefact_names(definition), then ReleaseDocuments.write(<record with definition and the artefacts' records>, reports, definition, tickets). A failing suite, SEReleaseBuildFailed, SEArtefactVersionMismatchError or SEArtefactFileMissingError leaves no document written, prints DEFINITION_LINE with failed, and propagates. Then come the NOT_DONE lines and COMMANDS of today, then one PUBLISH_LINE per step of ArtefactPublication().publish_steps.\n6. The host's release job (self.local with the host's CI_FLAG set): with the tag absent, ReleaseHostJob.gather and then the documents, with no build step run because the workflow ran them. With the tag present and HSCAFFOLD_RELEASE_ARTEFACT empty, ReleaseHostJob.attach. With it set, ReleaseHostJob.publish of that artefact.\nThe stand-in of tests/module/board/release/release/stand_in_host.py records the attached files, answers secret_exists(name) with False for the names of a settable set (or a Degradation when asked to), and answers release_assets(tag) with the names attached. Errors come from hscaffold.module.board.release.exception.",
    "done_when": "`uv run pytest tests/module/board/release/release -n 2` collects every test. The existing tests pass, and the new ones fail only because the pinned behaviour is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.board.release.release, class ReleaseFlow(BoardFlow). The constructor and async def release(self) -> int keep their signatures. New ClassVars:\n- DEFINITION_LINE: ClassVar[str] = \"{version}  {name}  {state}\": printed when the release of a definition ends, with state failed after a failing suite, build or run, and released once the followed run succeeded or a local release wrote its files.\n- PUBLISH_LINE: ClassVar[str] = \"Not done: publish {name}: {command}\": printed for each publication a local release leaves to the person.\nBehaviour of release(); the listing and the agent refusal are unchanged:\n1. It reads ReleaseListing(root, config, console).statuses(). None means no release defined (or a refused page), and the version is chosen as today. With no artefact declared either, the flow prints and writes exactly what it does today.\n2. ReleaseChoice().choose(statuses, self.version). SEReleaseNotReached and SEReleaseOutOfOrder propagate before anything is started, approved or written. The chosen definition's version is the release's version. With no version and none reached, it is UC-F6-06's next minor version.\n3. After the PLAN line of today, it prints ReleaseSummary().lines(version, definition, ReleaseListing.tickets(definition) or [], changes, the selected artefacts of release.artefacts), when there is a definition or a declared artefact. With dry_run it passes as commands ArtefactSteps().steps(...) plus ArtefactPublication().publish_steps(...) for the version, then returns 0 with nothing started.\n4. On a host with workflows and without --local, before the confirmation, it asks adapter.secret_exists(ArtefactPublication().secret_name(key)) for every key of ArtefactPublication().credential_keys(config). False or a Degradation raises SEReleaseSecretMissing naming the credential-key, and nothing is started. A decline prints DECLINED and returns 0. After the followed run it prints DEFINITION_LINE with released, or with failed before SEReleaseSuiteFailed propagates. When the definition's tag already exists (a release left incomplete after its tag), it asks the confirmation and starts the workflow again with the same input, so that only what is missing is attached or published.\n5. A local release (plain Git, or --local by a person): it runs the suites, then ArtefactBuild through ArtefactBuildFactory(run_steps=True) into ReleaseHostJob.out_dir(version), with ReleaseChoice().artefact_names(definition), then ReleaseDocuments.write(<record with definition and the artefacts' records>, reports, definition, tickets). A failing suite, SEReleaseBuildFailed, SEArtefactVersionMismatchError or SEArtefactFileMissingError leaves no document written, prints DEFINITION_LINE with failed, and propagates. Then come the NOT_DONE lines and COMMANDS of today, then one PUBLISH_LINE per step of ArtefactPublication().publish_steps.\n6. The host's release job (self.local with the host's CI_FLAG set): with the tag absent, ReleaseHostJob.gather and then the documents, with no build step run because the workflow ran them. With the tag present and HSCAFFOLD_RELEASE_ARTEFACT empty, ReleaseHostJob.attach. With it set, ReleaseHostJob.publish of that artefact.\nThe stand-in of tests/module/board/release/release/stand_in_host.py records the attached files, answers secret_exists(name) with False for the names of a settable set (or a Degradation when asked to), and answers release_assets(tag) with the names attached. Errors come from hscaffold.module.board.release.exception.",
    "wave": 1
  },
  {
    "id": "K19",
    "title": "Tests: the release flow building, attaching and publishing artefacts",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/release/release/artefact/test_host.py",
      "tests/module/board/release/release/artefact/test_local.py",
      "tests/module/board/release/release/artefact/test_publication.py",
      "tests/module/board/release/release/artefact/asset_host.py",
      "tests/module/board/release/release/artefact/stand_in_pack.py"
    ],
    "brief": "Test ReleaseFlow.release() with artefacts: AC2, AC8, AC9, AC10, AC11, AC13, AC14 and AC16 of docs/tickets/T9.66/TICKET.md (UC-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, FL-F6-03 docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md, E-F6-03 docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md, REQ-T02-07 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, platforms docs/specs/05-non-functional/platforms.md#measure).\n- asset_host.py: one stand-in GitHostAdapter class of your own. Subclass the current tests.module.board.release.release.stand_in_host class and override _attach_assets, release_assets and secret_exists; another task changes that file in parallel.\n- stand_in_pack.py: a stand-in Python-like pack that builds a real minimal wheel at the version and publishes it by copying into a local index folder.\n- test_host.py, the host job (local with the CI_FLAG set):\n  - with the tag absent, the files are gathered, ARTEFACTS.md and the note list each file with its SHA-256, and no build runs (AC2);\n  - with the tag present, the files are attached to v1.0.0 and an artefact with no publish-to is sent nowhere else (AC9);\n  - with HSCAFFOLD_RELEASE_ARTEFACT, that artefact is published.\n- test_publication.py: a publication that failed runs again and publishes only that artefact, with nothing attached twice (AC10); the same version with the same checksum counts as published, and with another one it is refused with nothing overwritten (AC11).\n- test_local.py, plain Git:\n  - the artefacts are built into release.artefacts-dir, the note is written, the merge, tag and every publication are listed as not done with their commands, and the definition is released (AC13);\n  - a failing build or a wheel of another version leaves no document, no tag and no branch, and prints the definition failed (AC8);\n  - no artefact declared, or a definition saying none, builds and publishes nothing and the note says No artefact was built. (AC14);\n  - two builds of one tree give the same list and names (AC16).\nThe real Python pack may be used where `uv` is on PATH (skip otherwise). Use asyncio.run.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.release, class ReleaseFlow(BoardFlow). The constructor and async def release(self) -> int keep their signatures. New ClassVars:\n- DEFINITION_LINE: ClassVar[str] = \"{version}  {name}  {state}\": printed when the release of a definition ends, with state failed after a failing suite, build or run, and released once the followed run succeeded or a local release wrote its files.\n- PUBLISH_LINE: ClassVar[str] = \"Not done: publish {name}: {command}\": printed for each publication a local release leaves to the person.\nBehaviour of release(); the listing and the agent refusal are unchanged:\n1. It reads ReleaseListing(root, config, console).statuses(). None means no release defined (or a refused page), and the version is chosen as today. With no artefact declared either, the flow prints and writes exactly what it does today.\n2. ReleaseChoice().choose(statuses, self.version). SEReleaseNotReached and SEReleaseOutOfOrder propagate before anything is started, approved or written. The chosen definition's version is the release's version. With no version and none reached, it is UC-F6-06's next minor version.\n3. After the PLAN line of today, it prints ReleaseSummary().lines(version, definition, ReleaseListing.tickets(definition) or [], changes, the selected artefacts of release.artefacts), when there is a definition or a declared artefact. With dry_run it passes as commands ArtefactSteps().steps(...) plus ArtefactPublication().publish_steps(...) for the version, then returns 0 with nothing started.\n4. On a host with workflows and without --local, before the confirmation, it asks adapter.secret_exists(ArtefactPublication().secret_name(key)) for every key of ArtefactPublication().credential_keys(config). False or a Degradation raises SEReleaseSecretMissing naming the credential-key, and nothing is started. A decline prints DECLINED and returns 0. After the followed run it prints DEFINITION_LINE with released, or with failed before SEReleaseSuiteFailed propagates. When the definition's tag already exists (a release left incomplete after its tag), it asks the confirmation and starts the workflow again with the same input, so that only what is missing is attached or published.\n5. A local release (plain Git, or --local by a person): it runs the suites, then ArtefactBuild through ArtefactBuildFactory(run_steps=True) into ReleaseHostJob.out_dir(version), with ReleaseChoice().artefact_names(definition), then ReleaseDocuments.write(<record with definition and the artefacts' records>, reports, definition, tickets). A failing suite, SEReleaseBuildFailed, SEArtefactVersionMismatchError or SEArtefactFileMissingError leaves no document written, prints DEFINITION_LINE with failed, and propagates. Then come the NOT_DONE lines and COMMANDS of today, then one PUBLISH_LINE per step of ArtefactPublication().publish_steps.\n6. The host's release job (self.local with the host's CI_FLAG set): with the tag absent, ReleaseHostJob.gather and then the documents, with no build step run because the workflow ran them. With the tag present and HSCAFFOLD_RELEASE_ARTEFACT empty, ReleaseHostJob.attach. With it set, ReleaseHostJob.publish of that artefact.\nThe stand-in of tests/module/board/release/release/stand_in_host.py records the attached files, answers secret_exists(name) with False for the names of a settable set (or a Degradation when asked to), and answers release_assets(tag) with the names attached. Errors come from hscaffold.module.board.release.exception.",
    "done_when": "`uv run pytest tests/module/board/release/release/artefact -n 2` collects every test, and they fail only because the pinned behaviour is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.board.release.release, class ReleaseFlow(BoardFlow). The constructor and async def release(self) -> int keep their signatures. New ClassVars:\n- DEFINITION_LINE: ClassVar[str] = \"{version}  {name}  {state}\": printed when the release of a definition ends, with state failed after a failing suite, build or run, and released once the followed run succeeded or a local release wrote its files.\n- PUBLISH_LINE: ClassVar[str] = \"Not done: publish {name}: {command}\": printed for each publication a local release leaves to the person.\nBehaviour of release(); the listing and the agent refusal are unchanged:\n1. It reads ReleaseListing(root, config, console).statuses(). None means no release defined (or a refused page), and the version is chosen as today. With no artefact declared either, the flow prints and writes exactly what it does today.\n2. ReleaseChoice().choose(statuses, self.version). SEReleaseNotReached and SEReleaseOutOfOrder propagate before anything is started, approved or written. The chosen definition's version is the release's version. With no version and none reached, it is UC-F6-06's next minor version.\n3. After the PLAN line of today, it prints ReleaseSummary().lines(version, definition, ReleaseListing.tickets(definition) or [], changes, the selected artefacts of release.artefacts), when there is a definition or a declared artefact. With dry_run it passes as commands ArtefactSteps().steps(...) plus ArtefactPublication().publish_steps(...) for the version, then returns 0 with nothing started.\n4. On a host with workflows and without --local, before the confirmation, it asks adapter.secret_exists(ArtefactPublication().secret_name(key)) for every key of ArtefactPublication().credential_keys(config). False or a Degradation raises SEReleaseSecretMissing naming the credential-key, and nothing is started. A decline prints DECLINED and returns 0. After the followed run it prints DEFINITION_LINE with released, or with failed before SEReleaseSuiteFailed propagates. When the definition's tag already exists (a release left incomplete after its tag), it asks the confirmation and starts the workflow again with the same input, so that only what is missing is attached or published.\n5. A local release (plain Git, or --local by a person): it runs the suites, then ArtefactBuild through ArtefactBuildFactory(run_steps=True) into ReleaseHostJob.out_dir(version), with ReleaseChoice().artefact_names(definition), then ReleaseDocuments.write(<record with definition and the artefacts' records>, reports, definition, tickets). A failing suite, SEReleaseBuildFailed, SEArtefactVersionMismatchError or SEArtefactFileMissingError leaves no document written, prints DEFINITION_LINE with failed, and propagates. Then come the NOT_DONE lines and COMMANDS of today, then one PUBLISH_LINE per step of ArtefactPublication().publish_steps.\n6. The host's release job (self.local with the host's CI_FLAG set): with the tag absent, ReleaseHostJob.gather and then the documents, with no build step run because the workflow ran them. With the tag present and HSCAFFOLD_RELEASE_ARTEFACT empty, ReleaseHostJob.attach. With it set, ReleaseHostJob.publish of that artefact.\nThe stand-in of tests/module/board/release/release/stand_in_host.py records the attached files, answers secret_exists(name) with False for the names of a settable set (or a Degradation when asked to), and answers release_assets(tag) with the names attached. Errors come from hscaffold.module.board.release.exception.",
    "wave": 1
  },
  {
    "id": "K20",
    "title": "The release artefact record model, its enums and exceptions",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/board/release/artefact/record/__init__.py",
      "src/hscaffold/model/module/board/release/artefact/record/record.py",
      "src/hscaffold/model/module/board/release/artefact/record/enums.py",
      "src/hscaffold/model/module/board/release/artefact/record/exception/__init__.py",
      "src/hscaffold/model/module/board/release/artefact/record/exception/release_artefact_record_exceptions.py"
    ],
    "brief": "Create the per-artefact record of a release that E-F6-03 lists (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md), exactly as the interface pins it. Follow AGENT.md: Pydantic models (D37), one validator per field raising its own exception, mode=\"before\", no @classmethod, no logging in model/, kebab-case enum values (D38), and the grouped exception file with its sorted re-export. Model it on src/hscaffold/model/module/board/release/record/record.py and artefact/file/file.py.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.board.release.artefact.record.enums (file src/hscaffold/model/module/board/release/artefact/record/enums.py):\n- @unique class ArtefactState(StrEnum): ATTACHED = \"attached\", BUILT = \"built\", FAILED = \"failed\", PUBLISHED = \"published\".\n- @unique class PublicationDecision(StrEnum): PUBLISH = \"publish\", REFUSE = \"refuse\", SKIP = \"skip\".\nModule hscaffold.model.module.board.release.artefact.record.record:\n- class ReleaseArtefactRecord(BaseModel): one built file of a release's artefact (E-F6-03). model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=False), as ReleaseRecord has.\n  - SHA256_PATTERN: ClassVar[str] = r\"[0-9a-f]{64}\"\n  - name: str (required; stripped; a non-string or an empty one raises SEReleaseArtefactRecordInvalidName)\n  - kind: ArtefactKind (required; hscaffold.model.core.config.release.enums.ArtefactKind or its exact value; else SEReleaseArtefactRecordInvalidKind)\n  - file: str (required; a relative POSIX path of a file, checked with RelativePath().is_relative(value, allow_root=False) of hscaffold.model.extension.pack.relative.path.path; stripped; else SEReleaseArtefactRecordInvalidFile)\n  - sha256: str (required; stripped and lower-cased, must fully match SHA256_PATTERN; else SEReleaseArtefactRecordInvalidSha256)\n  - publish_to: Optional[str] = None (alias publish-to; stripped; a non-string or an empty string raises SEReleaseArtefactRecordInvalidPublishTo)\n  - address: Optional[str] = None (where the file is attached or published; stripped; a non-string or an empty string raises SEReleaseArtefactRecordInvalidAddress)\n  - state: ArtefactState = ArtefactState.BUILT (None becomes BUILT; an ArtefactState or its exact value; else SEReleaseArtefactRecordInvalidState)\n  - A missing required field is refused by its own exception: a mode=\"before\" model validator sets it to None first, as ReleaseRecord.validate_required does.\nModule hscaffold.model.module.board.release.artefact.record.exception (__init__.py re-exports every exception in a sorted __all__), defined in release_artefact_record_exceptions.py: SEInvalidReleaseArtefactRecordException(SEInvalidModelException, imported as release_record_exceptions.py imports it) first, then SEReleaseArtefactRecordInvalidAddress, SEReleaseArtefactRecordInvalidFile, SEReleaseArtefactRecordInvalidKind, SEReleaseArtefactRecordInvalidName, SEReleaseArtefactRecordInvalidPublishTo, SEReleaseArtefactRecordInvalidSha256, SEReleaseArtefactRecordInvalidState, each a subclass of SEInvalidReleaseArtefactRecordException.",
    "done_when": "`uv run pytest tests/model/module/board/release/artefact/record -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src tests` and `uv run mypy src` report nothing on the new files.",
    "interface": "Module hscaffold.model.module.board.release.artefact.record.enums (file src/hscaffold/model/module/board/release/artefact/record/enums.py):\n- @unique class ArtefactState(StrEnum): ATTACHED = \"attached\", BUILT = \"built\", FAILED = \"failed\", PUBLISHED = \"published\".\n- @unique class PublicationDecision(StrEnum): PUBLISH = \"publish\", REFUSE = \"refuse\", SKIP = \"skip\".\nModule hscaffold.model.module.board.release.artefact.record.record:\n- class ReleaseArtefactRecord(BaseModel): one built file of a release's artefact (E-F6-03). model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=False), as ReleaseRecord has.\n  - SHA256_PATTERN: ClassVar[str] = r\"[0-9a-f]{64}\"\n  - name: str (required; stripped; a non-string or an empty one raises SEReleaseArtefactRecordInvalidName)\n  - kind: ArtefactKind (required; hscaffold.model.core.config.release.enums.ArtefactKind or its exact value; else SEReleaseArtefactRecordInvalidKind)\n  - file: str (required; a relative POSIX path of a file, checked with RelativePath().is_relative(value, allow_root=False) of hscaffold.model.extension.pack.relative.path.path; stripped; else SEReleaseArtefactRecordInvalidFile)\n  - sha256: str (required; stripped and lower-cased, must fully match SHA256_PATTERN; else SEReleaseArtefactRecordInvalidSha256)\n  - publish_to: Optional[str] = None (alias publish-to; stripped; a non-string or an empty string raises SEReleaseArtefactRecordInvalidPublishTo)\n  - address: Optional[str] = None (where the file is attached or published; stripped; a non-string or an empty string raises SEReleaseArtefactRecordInvalidAddress)\n  - state: ArtefactState = ArtefactState.BUILT (None becomes BUILT; an ArtefactState or its exact value; else SEReleaseArtefactRecordInvalidState)\n  - A missing required field is refused by its own exception: a mode=\"before\" model validator sets it to None first, as ReleaseRecord.validate_required does.\nModule hscaffold.model.module.board.release.artefact.record.exception (__init__.py re-exports every exception in a sorted __all__), defined in release_artefact_record_exceptions.py: SEInvalidReleaseArtefactRecordException(SEInvalidModelException, imported as release_record_exceptions.py imports it) first, then SEReleaseArtefactRecordInvalidAddress, SEReleaseArtefactRecordInvalidFile, SEReleaseArtefactRecordInvalidKind, SEReleaseArtefactRecordInvalidName, SEReleaseArtefactRecordInvalidPublishTo, SEReleaseArtefactRecordInvalidSha256, SEReleaseArtefactRecordInvalidState, each a subclass of SEInvalidReleaseArtefactRecordException.",
    "wave": 2
  },
  {
    "id": "K22",
    "title": "create_release with assets, release_assets and secret_exists on the Git host interface",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/host.py",
      "tests/contract/mcp/server/fake/host.py",
      "tests/module/board/publication/publication/stand_in_host.py"
    ],
    "brief": "Extend GitHostAdapter as the interface pins it: I-T03-01 create_release(tag, notes, assets) (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, docs/technical/interfaces/git-host.md#reserved-operations), plus the two optional reads. A host that does not override them degrades and never raises, so every existing adapter and stand-in keeps working, and OPERATIONS, the contract and the interface version do not change. Update the two test stand-ins that override the public create_release so that they take and pass on the assets parameter. Follow AGENT.md: the banners, async after sync, a WARNING log on each degradation, Google docstrings, and Sequence and Path from typing and pathlib.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC). OPERATIONS, RESERVED_OPERATIONS, CAPABILITY_OPERATIONS, INTERFACE_VERSION and CONTRACT are unchanged, and so is the abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation].\n- def create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]: calls self.check_caller(\"create_release\") first, so an agent gets SEGitHostReservedError and nothing else runs. Then it calls self._create_release(tag, notes). Then, when assets holds at least one path, it calls self._attach_assets(tag, list(assets)), whatever _create_release returned. It returns the Degradation of _create_release when there is one, else the one of _attach_assets, else None. With assets None or empty it does exactly what it does today.\n- def _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]: not abstract. By default it logs a WARNING and returns Degradation(operation=\"create_release\", reason=\"<DISPLAY_NAME, or ID when it is empty> attaches no file to a release.\", instead=\"Attach <the file names, comma-separated, in the order given> to the release <tag> by hand.\").\n- def release_assets(self, tag: str) -> Union[List[str], Degradation]: not abstract and not in OPERATIONS. It gives the names of the files attached to the host's release of the tag, sorted. By default it returns Degradation(operation=\"release_assets\", reason=\"<DISPLAY_NAME or ID> lists no file of a release.\", instead=\"Check the files of the release <tag> on the host.\").\n- def secret_exists(self, name: str) -> Union[bool, Degradation]: not abstract, not in OPERATIONS and not reserved (it reads a name, never a value). It says whether the host's CI holds a secret or variable of that exact name. By default it returns Degradation(operation=\"secret_exists\", reason=\"<DISPLAY_NAME or ID> cannot say whether the secret <name> exists.\", instead=\"Check that the secret <name> exists on the host.\").\nThe test stand-ins that override the public create_release take the new assets parameter and pass it to super().",
    "done_when": "`uv run pytest tests/extension/adapter/git/host/asset tests/contract tests/module/board/publication -n 2` passes, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC). OPERATIONS, RESERVED_OPERATIONS, CAPABILITY_OPERATIONS, INTERFACE_VERSION and CONTRACT are unchanged, and so is the abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation].\n- def create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]: calls self.check_caller(\"create_release\") first, so an agent gets SEGitHostReservedError and nothing else runs. Then it calls self._create_release(tag, notes). Then, when assets holds at least one path, it calls self._attach_assets(tag, list(assets)), whatever _create_release returned. It returns the Degradation of _create_release when there is one, else the one of _attach_assets, else None. With assets None or empty it does exactly what it does today.\n- def _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]: not abstract. By default it logs a WARNING and returns Degradation(operation=\"create_release\", reason=\"<DISPLAY_NAME, or ID when it is empty> attaches no file to a release.\", instead=\"Attach <the file names, comma-separated, in the order given> to the release <tag> by hand.\").\n- def release_assets(self, tag: str) -> Union[List[str], Degradation]: not abstract and not in OPERATIONS. It gives the names of the files attached to the host's release of the tag, sorted. By default it returns Degradation(operation=\"release_assets\", reason=\"<DISPLAY_NAME or ID> lists no file of a release.\", instead=\"Check the files of the release <tag> on the host.\").\n- def secret_exists(self, name: str) -> Union[bool, Degradation]: not abstract, not in OPERATIONS and not reserved (it reads a name, never a value). It says whether the host's CI holds a secret or variable of that exact name. By default it returns Degradation(operation=\"secret_exists\", reason=\"<DISPLAY_NAME or ID> cannot say whether the secret <name> exists.\", instead=\"Check that the secret <name> exists on the host.\").\nThe test stand-ins that override the public create_release take the new assets parameter and pass it to super().",
    "wave": 2
  },
  {
    "id": "K23",
    "title": "The byte upload of the Git host HTTP client",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/extension/adapter/http/git.py"
    ],
    "brief": "Add GitHostClient.upload and UPLOAD_HOSTS as pinned, built on HttpClient._send and the existing answer handling of git.py. The token must never be sent to a host outside the API's own host and UPLOAD_HOSTS (security docs/specs/05-non-functional/security.md#measure; I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations). Do not change src/hscaffold/extension/adapter/http/client.py or guard.py: T9.24 holds them. Log only the operation, the method, the host and the size.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- UPLOAD_HOSTS: ClassVar[Tuple[str, ...]] = (): the host names, besides the API address's own host, that may receive an upload with the token.\n- def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue: sends data with method (\"POST\" or \"PUT\") to the absolute url, with the client's headers and the token, and with Content-Type set to content_type.\n  - When the url's scheme is not the API address's scheme, or its host is neither the API address's host nor in UPLOAD_HOSTS, it raises SEGitHostRefusedError before anything is sent, so the token never goes to another host.\n  - An answer that is no success raises the same error that request() raises for that status.\n  - It returns the decoded JSON body, or None for an empty body.\n  - It logs only the operation, the method, the host and the size in bytes, never the bytes or the token.",
    "done_when": "`uv run pytest tests/extension/adapter/http/git/upload -n 2` passes. The existing tests of tests/extension/adapter/git pass. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- UPLOAD_HOSTS: ClassVar[Tuple[str, ...]] = (): the host names, besides the API address's own host, that may receive an upload with the token.\n- def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue: sends data with method (\"POST\" or \"PUT\") to the absolute url, with the client's headers and the token, and with Content-Type set to content_type.\n  - When the url's scheme is not the API address's scheme, or its host is neither the API address's host nor in UPLOAD_HOSTS, it raises SEGitHostRefusedError before anything is sent, so the token never goes to another host.\n  - An answer that is no success raises the same error that request() raises for that status.\n  - It returns the decoded JSON body, or None for an empty body.\n  - It logs only the operation, the method, the host and the size in bytes, never the bytes or the token.",
    "wave": 2
  },
  {
    "id": "K28",
    "title": "The new errors of the release flow",
    "agent": "implementer",
    "depends_on": [
      "K09"
    ],
    "files": [
      "src/hscaffold/module/board/release/exception/release_errors.py",
      "src/hscaffold/module/board/release/exception/__init__.py"
    ],
    "brief": "Add the six errors of the release flow to release_errors.py, in name order after the base, each with its EXIT_CODE and a docstring in AGENT.md's exception style ('Raised when ...'), and re-export them in the sorted __all__. Specs: UC-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, BR-F6-10 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.exception.release_errors, re-exported by hscaffold.module.board.release.exception in its sorted __all__. Each new error is a subclass of SEReleaseError, is built as SEError(message, action), and has EXIT_CODE: ClassVar[ExitCode]:\n- SEReleaseBuildFailed (ExitCode.FAILURE): a version or build step of an artefact failed.\n- SEReleaseNotReached (ExitCode.FAILURE): the step of the release asked for is not reached. Its message names the tickets left.\n- SEReleaseOutOfOrder (ExitCode.USAGE): an earlier reached release of the page is not released yet. Its message names that version.\n- SEReleasePublicationFailed (ExitCode.FAILURE): the publish command of an artefact failed.\n- SEReleasePublicationRefused (ExitCode.FAILURE): the same version is on the index or registry with another checksum, and nothing is overwritten.\n- SEReleaseSecretMissing (ExitCode.FAILURE): the secret of an artefact is missing. Its message names the credential-key.\nThe existing errors are unchanged, and the classes are in name order after SEReleaseError.",
    "done_when": "`uv run pytest tests/module/board/release/exception -n 2` passes, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.board.release.exception.release_errors, re-exported by hscaffold.module.board.release.exception in its sorted __all__. Each new error is a subclass of SEReleaseError, is built as SEError(message, action), and has EXIT_CODE: ClassVar[ExitCode]:\n- SEReleaseBuildFailed (ExitCode.FAILURE): a version or build step of an artefact failed.\n- SEReleaseNotReached (ExitCode.FAILURE): the step of the release asked for is not reached. Its message names the tickets left.\n- SEReleaseOutOfOrder (ExitCode.USAGE): an earlier reached release of the page is not released yet. Its message names that version.\n- SEReleasePublicationFailed (ExitCode.FAILURE): the publish command of an artefact failed.\n- SEReleasePublicationRefused (ExitCode.FAILURE): the same version is on the index or registry with another checksum, and nothing is overwritten.\n- SEReleaseSecretMissing (ExitCode.FAILURE): the secret of an artefact is missing. Its message names the credential-key.\nThe existing errors are unchanged, and the classes are in name order after SEReleaseError.",
    "wave": 2
  },
  {
    "id": "K21",
    "title": "The release record's definition and artefacts, and the definition states failed and releasing",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K20"
    ],
    "files": [
      "src/hscaffold/model/module/board/release/record/record.py",
      "src/hscaffold/model/module/board/release/record/exception/release_record_exceptions.py",
      "src/hscaffold/model/module/board/release/record/exception/__init__.py",
      "src/hscaffold/model/module/board/release/definition/enums.py"
    ],
    "brief": "Add the `definition` and `artefacts` fields of E-F6-03 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md) to ReleaseRecord, with their exceptions. Add the states `failed` and `releasing` of E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md) to ReleaseDefinitionState, sorted, listed under Attributes. Change nothing else of either model. Follow AGENT.md's Pydantic and exception rules.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.board.release.record.record, class ReleaseRecord(BaseModel): every field and validator kept. Two fields are added after pull_requests and before state:\n- definition: Optional[str] = None (alias definition; the version of the release definition the release makes, None for a release by hand; stripped; a non-string, an empty string, or a value that is not equal to version raises SEReleaseRecordInvalidDefinition)\n- artefacts: List[ReleaseArtefactRecord] = [] (ReleaseArtefactRecord of hscaffold.model.module.board.release.artefact.record.record; None becomes []; a non-list, an item that is neither a ReleaseArtefactRecord nor a dict, or two records with the same file raise SEReleaseRecordInvalidArtefacts)\nModule hscaffold.model.module.board.release.record.exception: release_record_exceptions.py gains SEReleaseRecordInvalidArtefacts(SEInvalidReleaseRecordException) and SEReleaseRecordInvalidDefinition(SEInvalidReleaseRecordException), in name order after the base, and __init__.py re-exports them in its sorted __all__.\nModule hscaffold.model.module.board.release.definition.enums, @unique class ReleaseDefinitionState(StrEnum) gains FAILED = \"failed\" (the last release run of the definition failed before its tag) and RELEASING = \"releasing\" (a release run of the definition is going on). Its members are FAILED, PENDING, REACHED, RELEASED, RELEASING, and their Attributes docstring lists each one.\nReleaseArtefactRecord (already pinned by its own task): fields name: str, kind: ArtefactKind, file: str, sha256: str, publish_to: Optional[str] = None, address: Optional[str] = None, state: ArtefactState = ArtefactState.BUILT.",
    "done_when": "`uv run pytest tests/model/module/board/release -n 2` and `uv run pytest tests/module/board/release/definition -n 2` pass, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.model.module.board.release.record.record, class ReleaseRecord(BaseModel): every field and validator kept. Two fields are added after pull_requests and before state:\n- definition: Optional[str] = None (alias definition; the version of the release definition the release makes, None for a release by hand; stripped; a non-string, an empty string, or a value that is not equal to version raises SEReleaseRecordInvalidDefinition)\n- artefacts: List[ReleaseArtefactRecord] = [] (ReleaseArtefactRecord of hscaffold.model.module.board.release.artefact.record.record; None becomes []; a non-list, an item that is neither a ReleaseArtefactRecord nor a dict, or two records with the same file raise SEReleaseRecordInvalidArtefacts)\nModule hscaffold.model.module.board.release.record.exception: release_record_exceptions.py gains SEReleaseRecordInvalidArtefacts(SEInvalidReleaseRecordException) and SEReleaseRecordInvalidDefinition(SEInvalidReleaseRecordException), in name order after the base, and __init__.py re-exports them in its sorted __all__.\nModule hscaffold.model.module.board.release.definition.enums, @unique class ReleaseDefinitionState(StrEnum) gains FAILED = \"failed\" (the last release run of the definition failed before its tag) and RELEASING = \"releasing\" (a release run of the definition is going on). Its members are FAILED, PENDING, REACHED, RELEASED, RELEASING, and their Attributes docstring lists each one.\nReleaseArtefactRecord (already pinned by its own task): fields name: str, kind: ArtefactKind, file: str, sha256: str, publish_to: Optional[str] = None, address: Optional[str] = None, state: ArtefactState = ArtefactState.BUILT.",
    "wave": 3
  },
  {
    "id": "K24",
    "title": "The GitHub release with its files attached",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K22",
      "K23"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/github/release/__init__.py",
      "src/hscaffold/extension/adapter/git/github/release/release.py",
      "src/hscaffold/extension/adapter/git/github/github.py",
      "src/hscaffold/extension/adapter/git/github/client/client.py",
      "tests/contract/git/host/github/recording/contract.json",
      "tests/extension/adapter/git/github/github/repository/test_tracking.py"
    ],
    "brief": "Create the GitHub release code, which creates the release once, attaches the files as release assets and never uploads one twice (BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, docs/technical/adapters/github.md#operations-reserved-to-a-person, REQ-T02-07 criterion 8 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md). Wire it into GitHubAdapter and set UPLOAD_HOSTS on GitHubClient. The adapter imports the engine's interfaces, never another adapter (pack-adapter-imports). Log every refusal at WARNING, and ERROR before each raise.\n\nInterface (the tests and the code meet on it): It is built on GitHostClient.upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue of hscaffold.extension.adapter.http.git.\nModule hscaffold.extension.adapter.git.github.release.release, class GitHubRelease:\n- UPLOAD_CONTENT_TYPE: ClassVar[str] = \"application/octet-stream\"\n- def __init__(self, client: GitHubClient, repository: str, logger: Optional[Logger] = None) -> None. client is the GitHubClient of hscaffold.extension.adapter.git.github.client.client, and repository is the \"repos/<owner>/<name>\" path that GitHubAdapter._repository gives.\n- def create(self, tag: str, notes: str) -> None: GET <repository>/releases/tags/<tag>. On SEGitHostNotFoundError it POSTs <repository>/releases with {\"tag_name\": tag, \"name\": tag, \"body\": notes}. An existing release is kept unchanged, never replaced (BR-F6-11).\n- def names(self, tag: str) -> List[str]: the names of the assets of the release of the tag, sorted, or [] when the release does not exist.\n- def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]: reads the release's upload_url, with its \"{?name,label}\" part removed. It uploads each file whose name is not attached yet, in the order given, with client.upload(\"create_release\", \"POST\", <upload_url>?name=<the URL-quoted file name>, UPLOAD_CONTENT_TYPE, <the file's bytes>). A file already attached is skipped, so nothing is uploaded twice. An upload refused with an SEGitHostError leaves the next files to be tried. Once every file was tried it returns Degradation(operation=\"create_release\", reason=\"GitHub refused the file <names> of the release <tag>.\", instead=\"Attach <names> to the release <tag> by hand.\"), or None when every file is attached.\n- def secret_exists(self, name: str) -> bool: GET <repository>/actions/secrets/<name>. It returns True when found and False on SEGitHostNotFoundError.\nModule hscaffold.extension.adapter.git.github.client.client, class GitHubClient: UPLOAD_HOSTS = (\"uploads.github.com\",) for public GitHub. An enterprise site uploads to its own host, which is the API's host.\nModule hscaffold.extension.adapter.git.github.github, class GitHubAdapter: _create_release(tag, notes) calls GitHubRelease.create. It overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], release_assets(self, tag: str) -> Union[List[str], Degradation] and secret_exists(self, name: str) -> Union[bool, Degradation], each through GitHubRelease. The base create_release(tag, notes, assets) of GitHostAdapter keeps its caller check, so an agent is refused.",
    "done_when": "`uv run pytest tests/extension/adapter/git/github -n 2` passes, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "It is built on GitHostClient.upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue of hscaffold.extension.adapter.http.git.\nModule hscaffold.extension.adapter.git.github.release.release, class GitHubRelease:\n- UPLOAD_CONTENT_TYPE: ClassVar[str] = \"application/octet-stream\"\n- def __init__(self, client: GitHubClient, repository: str, logger: Optional[Logger] = None) -> None. client is the GitHubClient of hscaffold.extension.adapter.git.github.client.client, and repository is the \"repos/<owner>/<name>\" path that GitHubAdapter._repository gives.\n- def create(self, tag: str, notes: str) -> None: GET <repository>/releases/tags/<tag>. On SEGitHostNotFoundError it POSTs <repository>/releases with {\"tag_name\": tag, \"name\": tag, \"body\": notes}. An existing release is kept unchanged, never replaced (BR-F6-11).\n- def names(self, tag: str) -> List[str]: the names of the assets of the release of the tag, sorted, or [] when the release does not exist.\n- def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]: reads the release's upload_url, with its \"{?name,label}\" part removed. It uploads each file whose name is not attached yet, in the order given, with client.upload(\"create_release\", \"POST\", <upload_url>?name=<the URL-quoted file name>, UPLOAD_CONTENT_TYPE, <the file's bytes>). A file already attached is skipped, so nothing is uploaded twice. An upload refused with an SEGitHostError leaves the next files to be tried. Once every file was tried it returns Degradation(operation=\"create_release\", reason=\"GitHub refused the file <names> of the release <tag>.\", instead=\"Attach <names> to the release <tag> by hand.\"), or None when every file is attached.\n- def secret_exists(self, name: str) -> bool: GET <repository>/actions/secrets/<name>. It returns True when found and False on SEGitHostNotFoundError.\nModule hscaffold.extension.adapter.git.github.client.client, class GitHubClient: UPLOAD_HOSTS = (\"uploads.github.com\",) for public GitHub. An enterprise site uploads to its own host, which is the API's host.\nModule hscaffold.extension.adapter.git.github.github, class GitHubAdapter: _create_release(tag, notes) calls GitHubRelease.create. It overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], release_assets(self, tag: str) -> Union[List[str], Degradation] and secret_exists(self, name: str) -> Union[bool, Degradation], each through GitHubRelease. The base create_release(tag, notes, assets) of GitHostAdapter keeps its caller check, so an agent is refused.",
    "wave": 3
  },
  {
    "id": "K25",
    "title": "The GitLab release with its files as release links",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K22",
      "K23"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/gitlab/release/__init__.py",
      "src/hscaffold/extension/adapter/git/gitlab/release/release.py",
      "src/hscaffold/extension/adapter/git/gitlab/gitlab.py",
      "tests/contract/git/host/gitlab/cassette/contract.yaml"
    ],
    "brief": "Create the GitLab release code: the release created once, each file uploaded to the project's generic package registry and linked to the release, never twice (I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, REQ-T02-07 criterion 8 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). Wire it into GitLabAdapter, whose self.api is the GitLabApi. Import no other adapter.\n\nInterface (the tests and the code meet on it): It is built on GitHostClient.upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue of hscaffold.extension.adapter.http.git.\nModule hscaffold.extension.adapter.git.gitlab.release.release, class GitLabRelease:\n- PACKAGE_NAME: ClassVar[str] = \"release\"\n- UPLOAD_CONTENT_TYPE: ClassVar[str] = \"application/octet-stream\"\n- def __init__(self, api: GitLabApi, logger: Optional[Logger] = None) -> None. api is the GitLabApi of hscaffold.extension.adapter.git.gitlab.client.client.\n- def create(self, tag: str, notes: str) -> None: GET the project's releases/<tag>. On SEGitHostNotFoundError it POSTs releases with {\"tag_name\": tag, \"description\": notes}. An existing release is kept unchanged.\n- def names(self, tag: str) -> List[str]: the names of the release's asset links, sorted, or [] when the release does not exist.\n- def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]: for each file whose name has no link yet, it PUTs the file's bytes, through api.upload with UPLOAD_CONTENT_TYPE, to the project's packages/generic/<PACKAGE_NAME>/<the tag without its leading v>/<file name>. Then it POSTs releases/<tag>/assets/links with {\"name\": <file name>, \"url\": <the address of that package file>, \"link_type\": \"package\"}. A file that is already linked is skipped. Once every file was tried, refusals give Degradation(operation=\"create_release\", reason=\"GitLab refused the file <names> of the release <tag>.\", instead=\"Attach <names> to the release <tag> by hand.\"). It returns None when every file is linked.\n- def secret_exists(self, name: str) -> bool: GET the project's variables/<name>. It returns True when found and False on SEGitHostNotFoundError.\nModule hscaffold.extension.adapter.git.gitlab.gitlab, class GitLabAdapter: _create_release(tag, notes) calls GitLabRelease.create. It overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], release_assets(self, tag: str) -> Union[List[str], Degradation] and secret_exists(self, name: str) -> Union[bool, Degradation], each through GitLabRelease.",
    "done_when": "`uv run pytest tests/extension/adapter/git/gitlab -n 2` passes, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "It is built on GitHostClient.upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue of hscaffold.extension.adapter.http.git.\nModule hscaffold.extension.adapter.git.gitlab.release.release, class GitLabRelease:\n- PACKAGE_NAME: ClassVar[str] = \"release\"\n- UPLOAD_CONTENT_TYPE: ClassVar[str] = \"application/octet-stream\"\n- def __init__(self, api: GitLabApi, logger: Optional[Logger] = None) -> None. api is the GitLabApi of hscaffold.extension.adapter.git.gitlab.client.client.\n- def create(self, tag: str, notes: str) -> None: GET the project's releases/<tag>. On SEGitHostNotFoundError it POSTs releases with {\"tag_name\": tag, \"description\": notes}. An existing release is kept unchanged.\n- def names(self, tag: str) -> List[str]: the names of the release's asset links, sorted, or [] when the release does not exist.\n- def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]: for each file whose name has no link yet, it PUTs the file's bytes, through api.upload with UPLOAD_CONTENT_TYPE, to the project's packages/generic/<PACKAGE_NAME>/<the tag without its leading v>/<file name>. Then it POSTs releases/<tag>/assets/links with {\"name\": <file name>, \"url\": <the address of that package file>, \"link_type\": \"package\"}. A file that is already linked is skipped. Once every file was tried, refusals give Degradation(operation=\"create_release\", reason=\"GitLab refused the file <names> of the release <tag>.\", instead=\"Attach <names> to the release <tag> by hand.\"). It returns None when every file is linked.\n- def secret_exists(self, name: str) -> bool: GET the project's variables/<name>. It returns True when found and False on SEGitHostNotFoundError.\nModule hscaffold.extension.adapter.git.gitlab.gitlab, class GitLabAdapter: _create_release(tag, notes) calls GitLabRelease.create. It overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], release_assets(self, tag: str) -> Union[List[str], Degradation] and secret_exists(self, name: str) -> Union[bool, Degradation], each through GitLabRelease.",
    "wave": 3
  },
  {
    "id": "K26",
    "title": "The Bitbucket Downloads of a release's files",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K22",
      "K23"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/bitbucket/release/__init__.py",
      "src/hscaffold/extension/adapter/git/bitbucket/release/release.py",
      "src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py"
    ],
    "brief": "Create the Bitbucket release code: the files uploaded to the repository's Downloads as multipart form data, never twice, and pipeline variables looked up by key (I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, REQ-T02-07 criterion 8 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md). Wire it into BitbucketAdapter, whose self.api is the BitbucketApi. Bitbucket's _create_release keeps its degradation. Import no other adapter.\n\nInterface (the tests and the code meet on it): It is built on GitHostClient.upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue of hscaffold.extension.adapter.http.git.\nModule hscaffold.extension.adapter.git.bitbucket.release.release, class BitbucketDownloads:\n- FIELD: ClassVar[str] = \"files\"\n- def __init__(self, api: BitbucketApi, logger: Optional[Logger] = None) -> None. api is the BitbucketApi of hscaffold.extension.adapter.git.bitbucket.client.client.\n- def names(self) -> List[str]: the names of the files in the repository's Downloads (GET the repository's downloads, every page), sorted.\n- def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]: POSTs each file whose name is not in Downloads to the repository's downloads, through api.upload. The body is multipart/form-data with one part named FIELD, whose filename is the file's name, and the content type is \"multipart/form-data; boundary=<a boundary absent from the bytes>\". A file already there is skipped. Once every file was tried, refusals give Degradation(operation=\"create_release\", reason=\"Bitbucket refused the file <names> of the release <tag>.\", instead=\"Upload <names> to the Downloads of the repository by hand.\"). It returns None when every file is there.\n- def secret_exists(self, name: str) -> bool: True when a repository pipeline variable (GET the repository's pipelines_config/variables, every page) has the key name, else False.\nModule hscaffold.extension.adapter.git.bitbucket.bitbucket, class BitbucketAdapter: _create_release still returns its degradation, since Bitbucket has no releases. It overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], which uploads to Downloads, release_assets(self, tag: str) -> Union[List[str], Degradation], which gives the names in Downloads, and secret_exists(self, name: str) -> Union[bool, Degradation], each through BitbucketDownloads.",
    "done_when": "`uv run pytest tests/extension/adapter/git/bitbucket -n 2` passes, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "It is built on GitHostClient.upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue of hscaffold.extension.adapter.http.git.\nModule hscaffold.extension.adapter.git.bitbucket.release.release, class BitbucketDownloads:\n- FIELD: ClassVar[str] = \"files\"\n- def __init__(self, api: BitbucketApi, logger: Optional[Logger] = None) -> None. api is the BitbucketApi of hscaffold.extension.adapter.git.bitbucket.client.client.\n- def names(self) -> List[str]: the names of the files in the repository's Downloads (GET the repository's downloads, every page), sorted.\n- def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]: POSTs each file whose name is not in Downloads to the repository's downloads, through api.upload. The body is multipart/form-data with one part named FIELD, whose filename is the file's name, and the content type is \"multipart/form-data; boundary=<a boundary absent from the bytes>\". A file already there is skipped. Once every file was tried, refusals give Degradation(operation=\"create_release\", reason=\"Bitbucket refused the file <names> of the release <tag>.\", instead=\"Upload <names> to the Downloads of the repository by hand.\"). It returns None when every file is there.\n- def secret_exists(self, name: str) -> bool: True when a repository pipeline variable (GET the repository's pipelines_config/variables, every page) has the key name, else False.\nModule hscaffold.extension.adapter.git.bitbucket.bitbucket, class BitbucketAdapter: _create_release still returns its degradation, since Bitbucket has no releases. It overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], which uploads to Downloads, release_assets(self, tag: str) -> Union[List[str], Degradation], which gives the names in Downloads, and secret_exists(self, name: str) -> Union[bool, Degradation], each through BitbucketDownloads.",
    "wave": 3
  },
  {
    "id": "K27",
    "title": "Plain Git: attach nothing, read no secret",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K22"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/plain/plain.py"
    ],
    "brief": "Override the three new methods in PlainGitAdapter so that plain Git gives its off degradations and attaches nothing (I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations; UC-F6-11 alternative flow 4 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). Use the existing self.off(...) helper.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.git.plain.plain, class PlainGitAdapter: overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], which returns self.off(\"create_release\"); release_assets(self, tag: str) -> Union[List[str], Degradation], which returns self.off(\"release_assets\"); and secret_exists(self, name: str) -> Union[bool, Degradation], which returns self.off(\"secret_exists\"). So create_release(tag, notes, assets) of GitHostAdapter on plain Git gives the off degradation of create_release and attaches nothing.",
    "done_when": "`uv run pytest tests/extension/adapter/git/plain -n 2` passes, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.extension.adapter.git.plain.plain, class PlainGitAdapter: overrides _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation], which returns self.off(\"create_release\"); release_assets(self, tag: str) -> Union[List[str], Degradation], which returns self.off(\"release_assets\"); and secret_exists(self, name: str) -> Union[bool, Degradation], which returns self.off(\"secret_exists\"). So create_release(tag, notes, assets) of GitHostAdapter on plain Git gives the off degradation of create_release and attaches nothing.",
    "wave": 3
  },
  {
    "id": "K29",
    "title": "The publication decision, the publish steps and the folder index",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K20",
      "K28"
    ],
    "files": [
      "src/hscaffold/module/board/release/publish/__init__.py",
      "src/hscaffold/module/board/release/publish/publish.py",
      "src/hscaffold/module/board/release/publish/index/__init__.py",
      "src/hscaffold/module/board/release/publish/index/index.py",
      "src/hscaffold/module/board/release/publish/index/folder/__init__.py",
      "src/hscaffold/module/board/release/publish/index/folder/folder.py"
    ],
    "brief": "Create ArtefactPublication, the abstract ArtefactIndex and FolderIndex as pinned (REQ-T02-07 criteria 5, 8 and 9 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, UC-F6-11 alternative flow 5 and error flow 8 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). Nothing here runs a process: the publish steps are data, as ArtefactSteps' are (src/hscaffold/module/board/release/artefact/step/step.py). Reuse that class's pack lookup rules rather than copying them; a small shared helper is fine if needed. Branch on ArtefactKind with match/case. Hash with ArtefactChecksums' chunked reading, and read files off the event loop.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.publish.publish, class ArtefactPublication:\n- IMAGE_PUSH: ClassVar[Tuple[str, ...]] = (\"docker\", \"push\")\n- PUBLISH_PREFIX: ClassVar[str] = \"publish-\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def decide(self, local_sha256: str, remote_sha256: Optional[str]) -> PublicationDecision: None gives PUBLISH, an equal checksum ignoring case gives SKIP, and a different one gives REFUSE. PublicationDecision is from hscaffold.model.module.board.release.artefact.record.enums.\n- def secret_name(self, credential_key: str) -> str: upper case, with every character outside A-Z, 0-9 and _ turned into _, so \"pypi-token\" gives \"PYPI_TOKEN\".\n- def credential_keys(self, config: HarnessConfig) -> List[str]: the credential_key of each artefact of release.artefacts that has a publish_to and a credential_key, once each, in order. It returns [] without a release section.\n- def publish_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]: one CiStep per artefact with a publish_to, in the order of release.artefacts, named PUBLISH_PREFIX + name.\n  - A package runs its pack's ReleaseArtefact.publish, in the working folder that ArtefactSteps gives its build step.\n  - An image runs IMAGE_PUSH + [\"<registry>/<image>:<version>\"], or \"<image>:<version>\" without a registry, in its folder.\n  - A binary or an archive has no step: it is only attached to the host's release.\n  - It returns [] without a release section. It raises SEReleaseVersionRefused for a version that is not x.y.z, and SEArtefactPackMissingError as ArtefactSteps does.\nModule hscaffold.module.board.release.publish.index.index, class ArtefactIndex(ABC):\n- @abstractmethod async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]: the SHA-256 of the file of the record's name on its publish_to at the version, or None when it is not there.\nModule hscaffold.module.board.release.publish.index.folder.folder, class FolderIndex(ArtefactIndex):\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def handles(self, publish_to: str) -> bool: True for a file:// address or a path (a relative one is read from root), and False for http, https and any other scheme.\n- async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]: the lower-case SHA-256 of <folder>/<the last part of record.file> when that file exists. It returns None when the file does not exist, or when publish_to is None or not handled.\nReleaseArtefactRecord, of hscaffold.model.module.board.release.artefact.record.record, has the fields name, kind, file, sha256, publish_to, address and state.",
    "done_when": "`uv run pytest tests/module/board/release/publish/test_publish.py tests/module/board/release/publish/index -n 2` passes, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.board.release.publish.publish, class ArtefactPublication:\n- IMAGE_PUSH: ClassVar[Tuple[str, ...]] = (\"docker\", \"push\")\n- PUBLISH_PREFIX: ClassVar[str] = \"publish-\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def decide(self, local_sha256: str, remote_sha256: Optional[str]) -> PublicationDecision: None gives PUBLISH, an equal checksum ignoring case gives SKIP, and a different one gives REFUSE. PublicationDecision is from hscaffold.model.module.board.release.artefact.record.enums.\n- def secret_name(self, credential_key: str) -> str: upper case, with every character outside A-Z, 0-9 and _ turned into _, so \"pypi-token\" gives \"PYPI_TOKEN\".\n- def credential_keys(self, config: HarnessConfig) -> List[str]: the credential_key of each artefact of release.artefacts that has a publish_to and a credential_key, once each, in order. It returns [] without a release section.\n- def publish_steps(self, config: HarnessConfig, version: str, packs: Sequence[LanguagePack]) -> List[CiStep]: one CiStep per artefact with a publish_to, in the order of release.artefacts, named PUBLISH_PREFIX + name.\n  - A package runs its pack's ReleaseArtefact.publish, in the working folder that ArtefactSteps gives its build step.\n  - An image runs IMAGE_PUSH + [\"<registry>/<image>:<version>\"], or \"<image>:<version>\" without a registry, in its folder.\n  - A binary or an archive has no step: it is only attached to the host's release.\n  - It returns [] without a release section. It raises SEReleaseVersionRefused for a version that is not x.y.z, and SEArtefactPackMissingError as ArtefactSteps does.\nModule hscaffold.module.board.release.publish.index.index, class ArtefactIndex(ABC):\n- @abstractmethod async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]: the SHA-256 of the file of the record's name on its publish_to at the version, or None when it is not there.\nModule hscaffold.module.board.release.publish.index.folder.folder, class FolderIndex(ArtefactIndex):\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def handles(self, publish_to: str) -> bool: True for a file:// address or a path (a relative one is read from root), and False for http, https and any other scheme.\n- async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]: the lower-case SHA-256 of <folder>/<the last part of record.file> when that file exists. It returns None when the file does not exist, or when publish_to is None or not handled.\nReleaseArtefactRecord, of hscaffold.model.module.board.release.artefact.record.record, has the fields name, kind, file, sha256, publish_to, address and state.",
    "wave": 3
  },
  {
    "id": "K30",
    "title": "The build of a release's artefacts, an AsyncRunnable with its factory",
    "agent": "implementer",
    "depends_on": [
      "K11",
      "K20",
      "K28"
    ],
    "files": [
      "src/hscaffold/module/board/release/build/__init__.py",
      "src/hscaffold/module/board/release/build/build.py",
      "src/hscaffold/module/board/release/build/factory/__init__.py",
      "src/hscaffold/module/board/release/build/factory/factory.py"
    ],
    "brief": "Create ArtefactBuild and ArtefactBuildFactory as pinned. They write the version, build the selected artefacts, gather their files into the artefacts folder, check their versions and record their SHA-256 (REQ-T02-07 criteria 5 to 7 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, UC-F6-11 error flows 5 and 6 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md, platforms docs/specs/05-non-functional/platforms.md#measure).\n- Reuse T9.65's ArtefactSteps, ArtefactOutputs, ArtefactArchive, ArtefactVersionCheck and ArtefactChecksums of src/hscaffold/module/board/release/artefact/, and run processes only through FixedCommandFactory, as ReleaseSuites (src/hscaffold/module/board/release/suite/suite.py) does.\n- Follow the lifecycle rules of AGENT.md: one runnable per run, built only by its factory; no step output logged or kept; names sorted POSIX paths, so they are the same on every system.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.build.build, class ArtefactBuild(AsyncRunnable):\n- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, names: Optional[Sequence[str]] = None, run_steps: bool = True, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None. names holds the artefacts the release builds: None for every one of release.artefacts, [] for none. With run_steps False it only gathers the files that the workflow's steps already built. packs is the PackSet of hscaffold.module.setup.generation.pack.set, a new set when None.\n- records: List[ReleaseArtefactRecord], set by run(): state BUILT, file relative to out_dir in POSIX form, publish_to from the artefact's configuration, sorted by file.\n- checksum_file: Optional[Path]: out_dir / ArtefactChecksums.FILE_NAME once written, None when no artefact is selected.\n- failed_step: Optional[str]: the name of the step that failed, else None.\n- async def initialize(self) -> None: creates out_dir when an artefact is selected.\n- async def run(self) -> None:\n  - With run_steps, it runs the steps of ArtefactSteps().steps(<the configuration of the selected artefacts only>, version, packs.packs(config)) in order, each through FixedCommandFactory(step.arguments, root / step.working_folder). At the first non-zero exit it sets failed_step and raises SEReleaseBuildFailed naming the step, and no later step runs.\n  - It then gathers the files into out_dir: a package's files, found with ArtefactChecksums().find under its folder from the patterns of its pack's ReleaseArtefact.files and copied; a binary's ArtefactOutputs().collect; an archive's ArtefactArchive().make; and an image saved with docker image save --output <out_dir>/<name>-<version>.tar <image>:<version>, run only with run_steps.\n  - ArtefactVersionCheck().check(<the package files>, version) raises SEArtefactVersionMismatchError for a file of another version.\n  - Then it calls ArtefactChecksums().record per artefact and ArtefactChecksums().write(<every record>, out_dir).\n  - With no artefact selected, nothing runs and records stays []. Two runs on one tree give the same names: sorted POSIX paths, with no time or system in a name.\n- async def close(self) -> None: safe after a failed or partial initialize.\nModule hscaffold.module.board.release.build.factory.factory, class ArtefactBuildFactory(RunnableFactory[ArtefactBuild]):\n- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, names: Optional[Sequence[str]] = None, run_steps: bool = True, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def create(self) -> ArtefactBuild: a new runnable, not yet initialised.\nErrors: SEReleaseBuildFailed of hscaffold.module.board.release.exception; SEArtefactVersionMismatchError and SEArtefactFileMissingError of hscaffold.module.board.release.artefact.exception.",
    "done_when": "`uv run pytest tests/module/board/release/build -n 2` passes, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.board.release.build.build, class ArtefactBuild(AsyncRunnable):\n- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, names: Optional[Sequence[str]] = None, run_steps: bool = True, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None. names holds the artefacts the release builds: None for every one of release.artefacts, [] for none. With run_steps False it only gathers the files that the workflow's steps already built. packs is the PackSet of hscaffold.module.setup.generation.pack.set, a new set when None.\n- records: List[ReleaseArtefactRecord], set by run(): state BUILT, file relative to out_dir in POSIX form, publish_to from the artefact's configuration, sorted by file.\n- checksum_file: Optional[Path]: out_dir / ArtefactChecksums.FILE_NAME once written, None when no artefact is selected.\n- failed_step: Optional[str]: the name of the step that failed, else None.\n- async def initialize(self) -> None: creates out_dir when an artefact is selected.\n- async def run(self) -> None:\n  - With run_steps, it runs the steps of ArtefactSteps().steps(<the configuration of the selected artefacts only>, version, packs.packs(config)) in order, each through FixedCommandFactory(step.arguments, root / step.working_folder). At the first non-zero exit it sets failed_step and raises SEReleaseBuildFailed naming the step, and no later step runs.\n  - It then gathers the files into out_dir: a package's files, found with ArtefactChecksums().find under its folder from the patterns of its pack's ReleaseArtefact.files and copied; a binary's ArtefactOutputs().collect; an archive's ArtefactArchive().make; and an image saved with docker image save --output <out_dir>/<name>-<version>.tar <image>:<version>, run only with run_steps.\n  - ArtefactVersionCheck().check(<the package files>, version) raises SEArtefactVersionMismatchError for a file of another version.\n  - Then it calls ArtefactChecksums().record per artefact and ArtefactChecksums().write(<every record>, out_dir).\n  - With no artefact selected, nothing runs and records stays []. Two runs on one tree give the same names: sorted POSIX paths, with no time or system in a name.\n- async def close(self) -> None: safe after a failed or partial initialize.\nModule hscaffold.module.board.release.build.factory.factory, class ArtefactBuildFactory(RunnableFactory[ArtefactBuild]):\n- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, names: Optional[Sequence[str]] = None, run_steps: bool = True, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def create(self) -> ArtefactBuild: a new runnable, not yet initialised.\nErrors: SEReleaseBuildFailed of hscaffold.module.board.release.exception; SEArtefactVersionMismatchError and SEArtefactFileMissingError of hscaffold.module.board.release.artefact.exception.",
    "wave": 3
  },
  {
    "id": "K31",
    "title": "The publication run of one artefact, an AsyncRunnable with its factory",
    "agent": "implementer",
    "depends_on": [
      "K12",
      "K29"
    ],
    "files": [
      "src/hscaffold/module/board/release/publish/run/__init__.py",
      "src/hscaffold/module/board/release/publish/run/run.py",
      "src/hscaffold/module/board/release/publish/run/factory/__init__.py",
      "src/hscaffold/module/board/release/publish/run/factory/factory.py"
    ],
    "brief": "Create ArtefactPublishRun and its factory as pinned. They publish one artefact after the tag, skip a file already on its index with the same checksum, and refuse one with another checksum, never overwriting it (REQ-T02-07 criterion 9 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md, UC-F6-11 error flows 2, 7 and 8 docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md). The secret is read from the environment variable named by ArtefactPublication.secret_name and passed only to the process; it is never logged, printed or written (security docs/specs/05-non-functional/security.md#measure). Processes run through FixedCommandFactory with its environment parameter.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.publish.run.run, class ArtefactPublishRun(AsyncRunnable):\n- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, records: Sequence[ReleaseArtefactRecord], name: str, index: Optional[ArtefactIndex] = None, environment: Optional[Mapping[str, str]] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None. name is the artefact to publish. index is FolderIndex(root) when None, and environment is os.environ when None.\n- decision: Optional[PublicationDecision], set by run().\n- published: List[ReleaseArtefactRecord]: the records of the artefact after run(). Their state is PUBLISHED, with address its publish_to, when the file was published now or skipped, and FAILED otherwise.\n- async def initialize(self) -> None\n- async def run(self) -> None:\n  - For each record of the artefact it awaits index.sha256(record, version) and calls ArtefactPublication().decide(record.sha256, <that remote checksum>).\n  - Any REFUSE: decision is REFUSE, nothing runs, and SEReleasePublicationRefused names the file.\n  - Every record SKIP: decision is SKIP and nothing runs.\n  - Otherwise decision is PUBLISH, and the artefact's step of ArtefactPublication().publish_steps(config, version, packs.packs(config)), named \"publish-<name>\", runs once through FixedCommandFactory(step.arguments, root / step.working_folder, environment).\n  - The variable ArtefactPublication().secret_name(<the artefact's credential_key>) must be set and not empty in environment, else SEReleaseSecretMissing names the credential-key and nothing runs.\n  - A non-zero exit raises SEReleasePublicationFailed.\n  - An artefact with no publish_to, or with no step, leaves decision None and published empty.\n  - The secret's value is never logged or printed.\n- async def close(self) -> None\nModule hscaffold.module.board.release.publish.run.factory.factory, class ArtefactPublishRunFactory(RunnableFactory[ArtefactPublishRun]):\n- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, records: Sequence[ReleaseArtefactRecord], name: str, index: Optional[ArtefactIndex] = None, environment: Optional[Mapping[str, str]] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def create(self) -> ArtefactPublishRun\nArtefactIndex(ABC), of hscaffold.module.board.release.publish.index.index, has @abstractmethod async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]. The errors come from hscaffold.module.board.release.exception.",
    "done_when": "`uv run pytest tests/module/board/release/publish/run -n 2` passes, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.board.release.publish.run.run, class ArtefactPublishRun(AsyncRunnable):\n- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, records: Sequence[ReleaseArtefactRecord], name: str, index: Optional[ArtefactIndex] = None, environment: Optional[Mapping[str, str]] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None. name is the artefact to publish. index is FolderIndex(root) when None, and environment is os.environ when None.\n- decision: Optional[PublicationDecision], set by run().\n- published: List[ReleaseArtefactRecord]: the records of the artefact after run(). Their state is PUBLISHED, with address its publish_to, when the file was published now or skipped, and FAILED otherwise.\n- async def initialize(self) -> None\n- async def run(self) -> None:\n  - For each record of the artefact it awaits index.sha256(record, version) and calls ArtefactPublication().decide(record.sha256, <that remote checksum>).\n  - Any REFUSE: decision is REFUSE, nothing runs, and SEReleasePublicationRefused names the file.\n  - Every record SKIP: decision is SKIP and nothing runs.\n  - Otherwise decision is PUBLISH, and the artefact's step of ArtefactPublication().publish_steps(config, version, packs.packs(config)), named \"publish-<name>\", runs once through FixedCommandFactory(step.arguments, root / step.working_folder, environment).\n  - The variable ArtefactPublication().secret_name(<the artefact's credential_key>) must be set and not empty in environment, else SEReleaseSecretMissing names the credential-key and nothing runs.\n  - A non-zero exit raises SEReleasePublicationFailed.\n  - An artefact with no publish_to, or with no step, leaves decision None and published empty.\n  - The secret's value is never logged or printed.\n- async def close(self) -> None\nModule hscaffold.module.board.release.publish.run.factory.factory, class ArtefactPublishRunFactory(RunnableFactory[ArtefactPublishRun]):\n- def __init__(self, root: Path, config: HarnessConfig, version: str, out_dir: Path, records: Sequence[ReleaseArtefactRecord], name: str, index: Optional[ArtefactIndex] = None, environment: Optional[Mapping[str, str]] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def create(self) -> ArtefactPublishRun\nArtefactIndex(ABC), of hscaffold.module.board.release.publish.index.index, has @abstractmethod async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]. The errors come from hscaffold.module.board.release.exception.",
    "wave": 4
  },
  {
    "id": "K32",
    "title": "The release note of a definition and ARTEFACTS.md",
    "agent": "implementer",
    "depends_on": [
      "K13",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/board/release/document/document.py",
      "src/hscaffold/module/board/release/document/note/__init__.py",
      "src/hscaffold/module/board/release/document/note/note.py",
      "src/hscaffold/conf/templates/board/release/definition-notes.md",
      "src/hscaffold/conf/templates/board/release/artefacts.md"
    ],
    "brief": "Create ReleaseNote and extend ReleaseDocuments.write as pinned. The note of a release made from a definition opens with its name and step, lists its tickets, changes, test summary and each artefact with its checksum and address. ARTEFACTS.md is written beside it, and a release with no artefact says so (UC-F6-11 step 9, alternative flow 3 and 'Files written', docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md; BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md; E-F6-03 docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md). A release with no definition and no artefact writes exactly today's files (D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), so notes.md and report.md stay unchanged and the new texts come from the two new templates (data placement: Markdown only in conf/templates/<owner>/). Everything is still checked and rendered before the first byte is written, in UTF-8 with LF. Do not edit src/hscaffold/conf/README.md: K40 documents the two new templates there.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.document.note.note, class ReleaseNote:\n- NO_ARTEFACT: ClassVar[str] = \"No artefact was built.\"\n- ATTACHED_ONLY: ClassVar[str] = \"attached to the host's release\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def heading(self, definition: Optional[ReleaseDefinition]) -> str: \"\" for None, else \"<definition.name>, reached when <definition.step joined by ', '> is done.\"\n- def tickets(self, tickets: Sequence[BoardRecord]) -> str: one \"- <roadmap_id> <title>\" line per ticket, in the order given, joined by line feeds; \"No ticket.\" for none.\n- def artefacts(self, records: Sequence[ReleaseArtefactRecord]) -> str: one \"- <name> (<kind value>): <file>, SHA-256 <sha256>, <address, else publish_to, else ATTACHED_ONLY>\" line per record, sorted by file, joined by line feeds; NO_ARTEFACT for none.\n- def artefact_list(self, version: str, records: Sequence[ReleaseArtefactRecord]) -> str: the text of ARTEFACTS.md. It is \"# Artefacts of v<version>\", a blank line, then the table \"| Name | Kind | File | SHA-256 | Published to |\" with its separator row \"| --- | --- | --- | --- | --- |\" and one row per record, sorted by file (the last cell is publish_to, else ATTACHED_ONLY). With no record, NO_ARTEFACT stands in place of the table. The text ends with one line feed.\nModule hscaffold.module.board.release.document.document, class ReleaseDocuments:\n- ARTEFACTS_FILE: ClassVar[str] = \"ARTEFACTS.md\"\n- def artefacts_path(self, version: str) -> str: \"docs/releases/v<version>/ARTEFACTS.md\"\n- def write(self, record: ReleaseRecord, reports: Path, definition: Optional[ReleaseDefinition] = None, tickets: Sequence[BoardRecord] = ()) -> List[str]:\n  - With definition None and record.artefacts empty, it writes the same files and bytes as today (D47).\n  - Otherwise the release notes are filled from src/hscaffold/conf/templates/board/release/definition-notes.md, which takes the placeholders of notes.md plus heading, tickets and artefacts. ARTEFACTS.md is written from ReleaseNote().artefact_list(record.version, record.artefacts) in the same TextFile().replace_all.\n  - The refusals, SEReleaseReportMissing and SEReleaseSuiteFailed, still come before any byte is written. The result is the sorted relative POSIX paths written.\n  - paths(version) and changelog_section(record) are unchanged.\nTypes: ReleaseDefinition of hscaffold.model.module.board.release.definition.definition, BoardRecord of hscaffold.model.module.board.record.record, ReleaseArtefactRecord of hscaffold.model.module.board.release.artefact.record.record, and ReleaseRecord of hscaffold.model.module.board.release.record.record, which gains definition: Optional[str] and artefacts: List[ReleaseArtefactRecord].",
    "done_when": "`uv run pytest tests/module/board/release/document -n 2` passes, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.board.release.document.note.note, class ReleaseNote:\n- NO_ARTEFACT: ClassVar[str] = \"No artefact was built.\"\n- ATTACHED_ONLY: ClassVar[str] = \"attached to the host's release\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def heading(self, definition: Optional[ReleaseDefinition]) -> str: \"\" for None, else \"<definition.name>, reached when <definition.step joined by ', '> is done.\"\n- def tickets(self, tickets: Sequence[BoardRecord]) -> str: one \"- <roadmap_id> <title>\" line per ticket, in the order given, joined by line feeds; \"No ticket.\" for none.\n- def artefacts(self, records: Sequence[ReleaseArtefactRecord]) -> str: one \"- <name> (<kind value>): <file>, SHA-256 <sha256>, <address, else publish_to, else ATTACHED_ONLY>\" line per record, sorted by file, joined by line feeds; NO_ARTEFACT for none.\n- def artefact_list(self, version: str, records: Sequence[ReleaseArtefactRecord]) -> str: the text of ARTEFACTS.md. It is \"# Artefacts of v<version>\", a blank line, then the table \"| Name | Kind | File | SHA-256 | Published to |\" with its separator row \"| --- | --- | --- | --- | --- |\" and one row per record, sorted by file (the last cell is publish_to, else ATTACHED_ONLY). With no record, NO_ARTEFACT stands in place of the table. The text ends with one line feed.\nModule hscaffold.module.board.release.document.document, class ReleaseDocuments:\n- ARTEFACTS_FILE: ClassVar[str] = \"ARTEFACTS.md\"\n- def artefacts_path(self, version: str) -> str: \"docs/releases/v<version>/ARTEFACTS.md\"\n- def write(self, record: ReleaseRecord, reports: Path, definition: Optional[ReleaseDefinition] = None, tickets: Sequence[BoardRecord] = ()) -> List[str]:\n  - With definition None and record.artefacts empty, it writes the same files and bytes as today (D47).\n  - Otherwise the release notes are filled from src/hscaffold/conf/templates/board/release/definition-notes.md, which takes the placeholders of notes.md plus heading, tickets and artefacts. ARTEFACTS.md is written from ReleaseNote().artefact_list(record.version, record.artefacts) in the same TextFile().replace_all.\n  - The refusals, SEReleaseReportMissing and SEReleaseSuiteFailed, still come before any byte is written. The result is the sorted relative POSIX paths written.\n  - paths(version) and changelog_section(record) are unchanged.\nTypes: ReleaseDefinition of hscaffold.model.module.board.release.definition.definition, BoardRecord of hscaffold.model.module.board.record.record, ReleaseArtefactRecord of hscaffold.model.module.board.release.artefact.record.record, and ReleaseRecord of hscaffold.model.module.board.release.record.record, which gains definition: Optional[str] and artefacts: List[ReleaseArtefactRecord].",
    "wave": 4
  },
  {
    "id": "K33",
    "title": "The choice of the reached release and the statuses of the listing",
    "agent": "implementer",
    "depends_on": [
      "K14",
      "K21",
      "K28"
    ],
    "files": [
      "src/hscaffold/module/board/release/definition/choice/__init__.py",
      "src/hscaffold/module/board/release/definition/choice/choice.py",
      "src/hscaffold/module/board/release/definition/listing/listing.py"
    ],
    "brief": "Create ReleaseChoice. Give ReleaseListing statuses() and tickets(), and make show() use statuses(), so that the listing and the release flow compute the states the same way, from local data, with nothing stored (UC-F6-11 trigger, alternative flows 1 and 2 and error flow 1, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md; BR-F6-10 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md; E-F6-05 docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md; FL-F6-03 'The definition is refused', docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md). show() must print and return exactly as today. Each raise is logged at ERROR, one sentence per line (the exception-and-log-messages skill).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.definition.choice.choice, class ReleaseChoice:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def choose(self, statuses: Sequence[ReleaseStatus], wanted: Optional[str]) -> Optional[ReleaseStatus]: statuses are in the order of the page.\n  - With wanted None it returns the first status whose state is REACHED, or None when none is.\n  - With wanted given, it returns None when no definition has that version (a release by hand, UC-F6-06), and the status when it is RELEASED.\n  - A PENDING one raises SEReleaseNotReached, whose message names status.left joined by ', '.\n  - A REACHED or FAILED one with a REACHED or FAILED status earlier in the page raises SEReleaseOutOfOrder naming that earlier version.\n  - Otherwise it returns its status.\n- def artefact_names(self, definition: Optional[ReleaseDefinition]) -> Optional[List[str]]: None when there is no definition, or when its artefacts is empty or holds only ReleaseDefinition.ALL; [] when it holds only ReleaseDefinition.NONE; else the names, in order.\nModule hscaffold.module.board.release.definition.listing.listing, class ReleaseListing. show() prints and returns as today, now built on statuses().\n- async def statuses(self) -> Optional[List[ReleaseStatus]]: None when the releases page does not exist, or when its check gives a finding (logged at WARNING, nothing printed); otherwise one status per definition, in page order, as show() lists them.\n- def tickets(self, definition: ReleaseDefinition) -> List[BoardRecord]: the board records of the tickets of the definition's step (ReleaseSteps.tickets(definition.step_kind, definition.step)), in roadmap order; [] when the roadmap cannot be read.\nTypes: ReleaseStatus of hscaffold.model.module.board.release.definition.status.status; ReleaseDefinitionState, which gains FAILED and RELEASING; SEReleaseNotReached and SEReleaseOutOfOrder of hscaffold.module.board.release.exception.",
    "done_when": "`uv run pytest tests/module/board/release/definition tests/module/board/release/release/listing -n 2` passes, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.board.release.definition.choice.choice, class ReleaseChoice:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def choose(self, statuses: Sequence[ReleaseStatus], wanted: Optional[str]) -> Optional[ReleaseStatus]: statuses are in the order of the page.\n  - With wanted None it returns the first status whose state is REACHED, or None when none is.\n  - With wanted given, it returns None when no definition has that version (a release by hand, UC-F6-06), and the status when it is RELEASED.\n  - A PENDING one raises SEReleaseNotReached, whose message names status.left joined by ', '.\n  - A REACHED or FAILED one with a REACHED or FAILED status earlier in the page raises SEReleaseOutOfOrder naming that earlier version.\n  - Otherwise it returns its status.\n- def artefact_names(self, definition: Optional[ReleaseDefinition]) -> Optional[List[str]]: None when there is no definition, or when its artefacts is empty or holds only ReleaseDefinition.ALL; [] when it holds only ReleaseDefinition.NONE; else the names, in order.\nModule hscaffold.module.board.release.definition.listing.listing, class ReleaseListing. show() prints and returns as today, now built on statuses().\n- async def statuses(self) -> Optional[List[ReleaseStatus]]: None when the releases page does not exist, or when its check gives a finding (logged at WARNING, nothing printed); otherwise one status per definition, in page order, as show() lists them.\n- def tickets(self, definition: ReleaseDefinition) -> List[BoardRecord]: the board records of the tickets of the definition's step (ReleaseSteps.tickets(definition.step_kind, definition.step)), in roadmap order; [] when the roadmap cannot be read.\nTypes: ReleaseStatus of hscaffold.model.module.board.release.definition.status.status; ReleaseDefinitionState, which gains FAILED and RELEASING; SEReleaseNotReached and SEReleaseOutOfOrder of hscaffold.module.board.release.exception.",
    "wave": 4
  },
  {
    "id": "K34",
    "title": "The summary of what will be released",
    "agent": "implementer",
    "depends_on": [
      "K15",
      "K29"
    ],
    "files": [
      "src/hscaffold/module/board/release/summary/__init__.py",
      "src/hscaffold/module/board/release/summary/summary.py"
    ],
    "brief": "Create ReleaseSummary as pinned. It gives the lines the release prints before the confirmation, and with --dry-run the build and publish commands of each artefact: the version, the step and its tickets, the pull requests since the last tag, and each artefact with where it is published (UC-F6-11 step 4 and alternative flows 3 and 6, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md; BR-F6-10 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md). It returns lines and prints nothing itself. No secret appears in a line, only credential-key names.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.summary.summary, class ReleaseSummary:\n- VERSION_LINE: ClassVar[str] = \"Release {version}: {name}, reached when {step} is done.\"\n- TICKET_LINE: ClassVar[str] = \"  {id} {title}\"\n- PULL_LINE: ClassVar[str] = \"  #{number} {title}\"\n- ARTEFACT_LINE: ClassVar[str] = \"  {name} ({kind}): {target}\"\n- ATTACHED_ONLY: ClassVar[str] = \"attached to the host's release\"\n- VERSION_STEPS: ClassVar[str] = \"  version\"\n- COMMAND_LINE: ClassVar[str] = \"    {step}: {command}\"\n- NO_ARTEFACT: ClassVar[str] = \"No artefact is built.\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def lines(self, version: str, definition: Optional[ReleaseDefinition], tickets: Sequence[BoardRecord], changes: Sequence[ReleaseChange], artefacts: Sequence[ReleaseArtefactConfig], commands: Sequence[CiStep] = ()) -> List[str]: the lines, in this order:\n  - VERSION_LINE, only with a definition (step is definition.step joined by ', ');\n  - one TICKET_LINE per ticket (roadmap_id, title);\n  - one PULL_LINE per change with a number;\n  - one ARTEFACT_LINE per artefact, in order (kind is its value, target its publish_to or ATTACHED_ONLY), or the single NO_ARTEFACT line when artefacts is empty;\n  - with commands (a dry run), VERSION_STEPS followed by one COMMAND_LINE per step whose name starts with neither \"build-\" nor \"publish-\". Each step named build-<name> or publish-<name> gives a COMMAND_LINE right after the ARTEFACT_LINE of <name> (step is the step's name, command shlex.join(step.arguments)).\nTypes: ReleaseArtefactConfig of hscaffold.model.core.config.release.artefact.config, CiStep of hscaffold.model.extension.pack.ci.step.step, ReleaseChange of hscaffold.model.module.board.release.change.change, ReleaseDefinition of hscaffold.model.module.board.release.definition.definition, and BoardRecord of hscaffold.model.module.board.record.record.",
    "done_when": "`uv run pytest tests/module/board/release/summary -n 2` passes, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.board.release.summary.summary, class ReleaseSummary:\n- VERSION_LINE: ClassVar[str] = \"Release {version}: {name}, reached when {step} is done.\"\n- TICKET_LINE: ClassVar[str] = \"  {id} {title}\"\n- PULL_LINE: ClassVar[str] = \"  #{number} {title}\"\n- ARTEFACT_LINE: ClassVar[str] = \"  {name} ({kind}): {target}\"\n- ATTACHED_ONLY: ClassVar[str] = \"attached to the host's release\"\n- VERSION_STEPS: ClassVar[str] = \"  version\"\n- COMMAND_LINE: ClassVar[str] = \"    {step}: {command}\"\n- NO_ARTEFACT: ClassVar[str] = \"No artefact is built.\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def lines(self, version: str, definition: Optional[ReleaseDefinition], tickets: Sequence[BoardRecord], changes: Sequence[ReleaseChange], artefacts: Sequence[ReleaseArtefactConfig], commands: Sequence[CiStep] = ()) -> List[str]: the lines, in this order:\n  - VERSION_LINE, only with a definition (step is definition.step joined by ', ');\n  - one TICKET_LINE per ticket (roadmap_id, title);\n  - one PULL_LINE per change with a number;\n  - one ARTEFACT_LINE per artefact, in order (kind is its value, target its publish_to or ATTACHED_ONLY), or the single NO_ARTEFACT line when artefacts is empty;\n  - with commands (a dry run), VERSION_STEPS followed by one COMMAND_LINE per step whose name starts with neither \"build-\" nor \"publish-\". Each step named build-<name> or publish-<name> gives a COMMAND_LINE right after the ARTEFACT_LINE of <name> (step is the step's name, command shlex.join(step.arguments)).\nTypes: ReleaseArtefactConfig of hscaffold.model.core.config.release.artefact.config, CiStep of hscaffold.model.extension.pack.ci.step.step, ReleaseChange of hscaffold.model.module.board.release.change.change, ReleaseDefinition of hscaffold.model.module.board.release.definition.definition, and BoardRecord of hscaffold.model.module.board.record.record.",
    "wave": 4
  },
  {
    "id": "K36",
    "title": "The rendered release workflow with the artefacts' steps",
    "agent": "implementer",
    "depends_on": [
      "K17",
      "K29"
    ],
    "files": [
      "src/hscaffold/module/setup/generation/pipeline/render.py",
      "src/hscaffold/module/setup/generation/pipeline/release/__init__.py",
      "src/hscaffold/module/setup/generation/pipeline/release/release.py",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/release/job.yml",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/release/step.yml",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/release/publish.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/release/job.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/release/step.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/release/publish.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/release/job.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/release/step.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/release/publish.yml"
    ],
    "brief": "Render the release workflow of each host with the artefacts' neutral steps in order: the version, the builds, the checksums, then after the tag the host's release with the files, then each publication with its secret read from the host by its credential-key (REQ-T02-07 criteria 8 and 10, docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md; REQ-T03-06 docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md; BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md; BR-F6-03 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md; UC-F6-11 'Files written', docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md).\n- Put the logic in the new ReleaseJobRender and call it from PipelineRender._release only when artefacts are declared. With none, nothing in the output may change by one byte (the today/*.txt goldens), so leave every existing release.yml untouched.\n- Hosts differ only by their templates: no branch on a host's name in code.\n- The artefact job commits the manifests, CHANGELOG.md and docs/releases/v$VERSION, never the artefacts folder. Before the tag, it skips every step when the tag v$VERSION already exists, so that a run again only attaches and publishes what is missing.\n- Each rendered workflow must pass HostSchema.\n- Do not edit src/hscaffold/conf/README.md or src/hscaffold/module/setup/README.md: K40 documents the parts in both.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.setup.generation.pipeline.release.release, class ReleaseJobRender:\n- FOLDER: ClassVar[str] = \"release\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- STEP_PART: ClassVar[str] = \"step.yml\"\n- PUBLISH_PART: ClassVar[str] = \"publish.yml\"\n- SENTINEL_VERSION: ClassVar[str] = \"9999.9999.9999\"\n- VERSION_VARIABLE: ClassVar[str] = \"${VERSION}\"\n- def __init__(self, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def has_artefacts(self, config: HarnessConfig) -> bool: True when config.release names at least one artefact.\n- def job(self, config: HarnessConfig, parts: Path, values: Dict[str, str]) -> str: \"\" when parts / FOLDER / JOB_PART does not exist. Otherwise it fills that part with values (the placeholders PipelineRender gives release.yml) plus four more:\n  - \"version-steps\" and \"build-steps\": ArtefactSteps().version_steps and build_steps for SENTINEL_VERSION, each step filled from STEP_PART with name, folder, command and script, as PipelineRender fills step.yml, with SENTINEL_VERSION replaced by VERSION_VARIABLE;\n  - \"publish-steps\": one PUBLISH_PART per step of ArtefactPublication().publish_steps, filled with name, artefact (the artefact's name) and secret (ArtefactPublication().secret_name of its credential_key, empty without one);\n  - \"artefacts-dir\": release.artefacts-dir with <version> replaced by VERSION_VARIABLE.\nModule hscaffold.module.setup.generation.pipeline.render, class PipelineRender: render(config) and paths(config) keep their signatures. _release fills ReleaseJobRender().job(...) in place of release.yml when has_artefacts(config) is true and the host has a release/job.yml part. With no artefact declared, every rendered file is byte for byte today's.\nTemplates per host (github, gitlab, bitbucket), in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/release/:\n- job.yml: the release job with artefacts. A first step tells whether the tag v$VERSION exists, and every step before the tag is skipped when it does. Then come the version steps and the build steps, then hscaffold release \"$VERSION\" --local (suites, version check, checksums, documents), then the release pull request, which commits only tracked changes, CHANGELOG.md and docs/releases/v$VERSION and never the artefacts folder, then the wait for its merge and the tag. Then hscaffold release \"$VERSION\" --local again, which makes the host's release with the files, then one publish.yml per publication, then the way back.\n- step.yml: one neutral step of that job.\n- publish.yml: one step running hscaffold release \"$VERSION\" --local, with HSCAFFOLD_RELEASE_ARTEFACT=<artefact> and the variable <secret> read from the host's secret of that name: ${{ secrets.<secret> }} on GitHub, the masked CI/CD variable $<secret> on GitLab, and the secured repository variable $<secret> on Bitbucket.",
    "done_when": "`uv run pytest tests/extension/adapter/git/pipeline tests/module/setup -n 2` passes, test_unchanged.py included, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.setup.generation.pipeline.release.release, class ReleaseJobRender:\n- FOLDER: ClassVar[str] = \"release\"\n- JOB_PART: ClassVar[str] = \"job.yml\"\n- STEP_PART: ClassVar[str] = \"step.yml\"\n- PUBLISH_PART: ClassVar[str] = \"publish.yml\"\n- SENTINEL_VERSION: ClassVar[str] = \"9999.9999.9999\"\n- VERSION_VARIABLE: ClassVar[str] = \"${VERSION}\"\n- def __init__(self, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- def has_artefacts(self, config: HarnessConfig) -> bool: True when config.release names at least one artefact.\n- def job(self, config: HarnessConfig, parts: Path, values: Dict[str, str]) -> str: \"\" when parts / FOLDER / JOB_PART does not exist. Otherwise it fills that part with values (the placeholders PipelineRender gives release.yml) plus four more:\n  - \"version-steps\" and \"build-steps\": ArtefactSteps().version_steps and build_steps for SENTINEL_VERSION, each step filled from STEP_PART with name, folder, command and script, as PipelineRender fills step.yml, with SENTINEL_VERSION replaced by VERSION_VARIABLE;\n  - \"publish-steps\": one PUBLISH_PART per step of ArtefactPublication().publish_steps, filled with name, artefact (the artefact's name) and secret (ArtefactPublication().secret_name of its credential_key, empty without one);\n  - \"artefacts-dir\": release.artefacts-dir with <version> replaced by VERSION_VARIABLE.\nModule hscaffold.module.setup.generation.pipeline.render, class PipelineRender: render(config) and paths(config) keep their signatures. _release fills ReleaseJobRender().job(...) in place of release.yml when has_artefacts(config) is true and the host has a release/job.yml part. With no artefact declared, every rendered file is byte for byte today's.\nTemplates per host (github, gitlab, bitbucket), in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/release/:\n- job.yml: the release job with artefacts. A first step tells whether the tag v$VERSION exists, and every step before the tag is skipped when it does. Then come the version steps and the build steps, then hscaffold release \"$VERSION\" --local (suites, version check, checksums, documents), then the release pull request, which commits only tracked changes, CHANGELOG.md and docs/releases/v$VERSION and never the artefacts folder, then the wait for its merge and the tag. Then hscaffold release \"$VERSION\" --local again, which makes the host's release with the files, then one publish.yml per publication, then the way back.\n- step.yml: one neutral step of that job.\n- publish.yml: one step running hscaffold release \"$VERSION\" --local, with HSCAFFOLD_RELEASE_ARTEFACT=<artefact> and the variable <secret> read from the host's secret of that name: ${{ secrets.<secret> }} on GitHub, the masked CI/CD variable $<secret> on GitLab, and the secured repository variable $<secret> on Bitbucket.",
    "wave": 4
  },
  {
    "id": "K39",
    "title": "READMEs of the Git host adapters and the Git host interface page",
    "agent": "doc-writer",
    "depends_on": [
      "K22",
      "K23",
      "K24",
      "K25",
      "K26",
      "K27"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/README.md",
      "src/hscaffold/extension/adapter/git/github/README.md",
      "src/hscaffold/extension/adapter/git/gitlab/README.md",
      "src/hscaffold/extension/adapter/git/bitbucket/README.md",
      "src/hscaffold/extension/adapter/git/plain/README.md",
      "docs/technical/interfaces/git-host.md",
      "docs/technical/adapters/github.md"
    ],
    "brief": "Document, in the shape of the readme skill (.claude/skills/readme/), with prose and Mermaid that match the code (TKT-29):\n- create_release(tag, notes, assets) and the optional release_assets and secret_exists in the Git host README and in docs/technical/interfaces/git-host.md (its reserved operations);\n- GitHostClient.upload and its allowed hosts;\n- each adapter's release/ code: GitHub release assets, GitLab generic package and release links, Bitbucket Downloads, and plain Git's off degradations;\n- the upload of the files by the engine, in docs/technical/adapters/github.md.\nLink I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md) and REQ-T02-07 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md). Draw no graph and touch no .graphify/ folder.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git`, and the same for src/hscaffold/extension/adapter/git/github, .../gitlab, .../bitbucket and .../plain, print nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K35",
    "title": "The host's release job: gather, attach and publish after the tag",
    "agent": "implementer",
    "depends_on": [
      "K16",
      "K22",
      "K30",
      "K31",
      "K32"
    ],
    "files": [
      "src/hscaffold/module/board/release/job/__init__.py",
      "src/hscaffold/module/board/release/job/job.py"
    ],
    "brief": "Create ReleaseHostJob as pinned. It is the part of a `--local` run in the host's release job that gathers the files the workflow built, creates the host's release with the files attached through create_release(tag, notes, assets), and publishes one artefact with its secret, all able to run again with nothing done twice (UC-F6-11 steps 8 and 11 and error flows 7 and 8, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md; FL-F6-03 docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md; BR-F6-11 docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md; I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations; D62 docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md). Build the runnables only through their factories. Call the adapter's synchronous methods through asyncio.to_thread, as ReleaseFlow does. Print through the TerminalConsole with LineKind, and never print or log a secret.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.job.job, class ReleaseHostJob:\n- ARTEFACT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_RELEASE_ARTEFACT\"\n- VERSION_PLACEHOLDER: ClassVar[str] = \"<version>\"\n- ATTACHED_LINE: ClassVar[str] = \"Attached {file} to {tag}.\"\n- PUBLISHED_LINE: ClassVar[str] = \"Published {file} to {target}.\"\n- SKIPPED_LINE: ClassVar[str] = \"Already published: {file} to {target}.\"\n- def __init__(self, root: Path, config: HarnessConfig, adapter: GitHostAdapter, console: TerminalConsole, environment: Mapping[str, str], packs: Optional[PackSet] = None, index: Optional[ArtefactIndex] = None, logger: Optional[Logger] = None) -> None\n- def out_dir(self, version: str) -> Path: root / config.release.artefacts_dir, with VERSION_PLACEHOLDER replaced by the version. It uses ReleaseConfig's default artefacts_dir when config.release is None.\n- def artefact(self) -> Optional[str]: the stripped value of ARTEFACT_VARIABLE in environment, or None when it is unset or empty.\n- async def gather(self, version: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]: awaits ArtefactBuildFactory(root, config, version, self.out_dir(version), names, run_steps=False, packs=packs).create().execute() and returns the runnable's records; [] without artefacts.\n- async def attach(self, version: str, notes: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]: gathers the records, then calls adapter.create_release(\"v\" + version, notes, [out_dir / record.file for each record]) through asyncio.to_thread. Then it reads adapter.release_assets(\"v\" + version). The records whose file name is listed get state ATTACHED and print one ATTACHED_LINE each. The others, all of them when release_assets degrades, get state FAILED. Every Degradation is printed as a WARNING line \"<reason> <instead>\".\n- async def publish(self, version: str, name: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]: gathers the records, then awaits ArtefactPublishRunFactory(root, config, version, self.out_dir(version), records, name, index, environment, packs).create().execute(). It prints PUBLISHED_LINE, or SKIPPED_LINE when the decision is SKIP, per published record (target is its publish_to) and returns the run's published records. SEReleasePublicationRefused, SEReleasePublicationFailed and SEReleaseSecretMissing propagate.\nBuilt on: ArtefactBuildFactory(root, config, version, out_dir, names=None, run_steps=True, packs=None, logger=None) of hscaffold.module.board.release.build.factory.factory; ArtefactPublishRunFactory(root, config, version, out_dir, records, name, index=None, environment=None, packs=None, logger=None) of hscaffold.module.board.release.publish.run.factory.factory; ArtefactIndex of hscaffold.module.board.release.publish.index.index; and GitHostAdapter.create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation] and release_assets(self, tag: str) -> Union[List[str], Degradation].",
    "done_when": "`uv run pytest tests/module/board/release/job -n 2` passes, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.board.release.job.job, class ReleaseHostJob:\n- ARTEFACT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_RELEASE_ARTEFACT\"\n- VERSION_PLACEHOLDER: ClassVar[str] = \"<version>\"\n- ATTACHED_LINE: ClassVar[str] = \"Attached {file} to {tag}.\"\n- PUBLISHED_LINE: ClassVar[str] = \"Published {file} to {target}.\"\n- SKIPPED_LINE: ClassVar[str] = \"Already published: {file} to {target}.\"\n- def __init__(self, root: Path, config: HarnessConfig, adapter: GitHostAdapter, console: TerminalConsole, environment: Mapping[str, str], packs: Optional[PackSet] = None, index: Optional[ArtefactIndex] = None, logger: Optional[Logger] = None) -> None\n- def out_dir(self, version: str) -> Path: root / config.release.artefacts_dir, with VERSION_PLACEHOLDER replaced by the version. It uses ReleaseConfig's default artefacts_dir when config.release is None.\n- def artefact(self) -> Optional[str]: the stripped value of ARTEFACT_VARIABLE in environment, or None when it is unset or empty.\n- async def gather(self, version: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]: awaits ArtefactBuildFactory(root, config, version, self.out_dir(version), names, run_steps=False, packs=packs).create().execute() and returns the runnable's records; [] without artefacts.\n- async def attach(self, version: str, notes: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]: gathers the records, then calls adapter.create_release(\"v\" + version, notes, [out_dir / record.file for each record]) through asyncio.to_thread. Then it reads adapter.release_assets(\"v\" + version). The records whose file name is listed get state ATTACHED and print one ATTACHED_LINE each. The others, all of them when release_assets degrades, get state FAILED. Every Degradation is printed as a WARNING line \"<reason> <instead>\".\n- async def publish(self, version: str, name: str, names: Optional[Sequence[str]]) -> List[ReleaseArtefactRecord]: gathers the records, then awaits ArtefactPublishRunFactory(root, config, version, self.out_dir(version), records, name, index, environment, packs).create().execute(). It prints PUBLISHED_LINE, or SKIPPED_LINE when the decision is SKIP, per published record (target is its publish_to) and returns the run's published records. SEReleasePublicationRefused, SEReleasePublicationFailed and SEReleaseSecretMissing propagate.\nBuilt on: ArtefactBuildFactory(root, config, version, out_dir, names=None, run_steps=True, packs=None, logger=None) of hscaffold.module.board.release.build.factory.factory; ArtefactPublishRunFactory(root, config, version, out_dir, records, name, index=None, environment=None, packs=None, logger=None) of hscaffold.module.board.release.publish.run.factory.factory; ArtefactIndex of hscaffold.module.board.release.publish.index.index; and GitHostAdapter.create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation] and release_assets(self, tag: str) -> Union[List[str], Degradation].",
    "wave": 5
  },
  {
    "id": "K40",
    "title": "READMEs of the setup module and of conf: the release job with artefacts and the new templates",
    "agent": "doc-writer",
    "depends_on": [
      "K32",
      "K36"
    ],
    "files": [
      "src/hscaffold/module/setup/README.md",
      "src/hscaffold/conf/README.md"
    ],
    "brief": "Update two READMEs, in the readme skill's shape (.claude/skills/readme/), each with a Mermaid diagram (TKT-29).\n- src/hscaffold/module/setup/README.md, where it describes PipelineRender and the release job. Explain:\n  - ReleaseJobRender;\n  - the per-host parts release/job.yml, step.yml and publish.yml, with their placeholders: version-steps, build-steps, publish-steps, artefacts-dir, and the secret of each publication;\n  - the order of the steps, and the skip of the steps before the tag on a run again;\n  - that the workflow is unchanged byte for byte when no artefact is declared.\n  Specs: REQ-T02-07 criteria 8 and 10 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md), REQ-T03-06 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- src/hscaffold/conf/README.md, where it lists the templates. Add:\n  - conf/templates/board/release/definition-notes.md, the release note of a release made from a definition, with the placeholders of notes.md plus heading, tickets and artefacts;\n  - conf/templates/board/release/artefacts.md;\n  - conf/templates/adapter/git/<host>/pipeline/release/job.yml, step.yml and publish.yml for github, gitlab and bitbucket, used only when artefacts are declared.\n  Specs: UC-F6-11 'Files written' (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md), BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md), REQ-T02-07.\n  Change nothing else in it: other tickets change other sections.\n- Draw no graph and touch no .graphify/ folder.\nT9.44 holds module/setup/README.md, and T9.24, T9.44 and T9.54 hold conf/README.md. The ticket starts only once those tickets are merged.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K37",
    "title": "The release flow from a reached step to a published release",
    "agent": "implementer",
    "depends_on": [
      "K18",
      "K19",
      "K24",
      "K25",
      "K26",
      "K27",
      "K28",
      "K32",
      "K33",
      "K34",
      "K35"
    ],
    "files": [
      "src/hscaffold/module/board/release/release.py"
    ],
    "brief": "Change ReleaseFlow, as the interface pins it, so that `hscaffold release [<version>]` follows UC-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md) and FL-F6-03 (docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md), with BR-F6-10 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md), BR-F6-11 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md), BR-F6-03 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md), E-F6-03 and E-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/data/), UC-F6-06 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md) and D62 (docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md).\n- Choose the reached release, say what will be released, check the artefacts' secrets before the confirmation, build locally on plain Git, write the note with the definition, tickets and artefacts, and in the host's job gather, attach or publish through ReleaseHostJob.\n- Keep everything ReleaseFlow does today:\n  - an agent never starts a release, and a listing starts nothing;\n  - the approval;\n  - the flow never commits, merges, tags or pushes;\n  - with no release defined and no artefact declared, the same lines and files as today (D47).\n- Delegate to the new classes, and keep release.py a thin sequence of calls, moving any new logic into private helpers. Compose rather than duplicate.\n- Do not touch src/hscaffold/command/: the host job's steps are selected by the tag and HSCAFFOLD_RELEASE_ARTEFACT, with no new option.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.release.release, class ReleaseFlow(BoardFlow). The constructor and async def release(self) -> int keep their signatures. New ClassVars:\n- DEFINITION_LINE: ClassVar[str] = \"{version}  {name}  {state}\": printed when the release of a definition ends, with state failed after a failing suite, build or run, and released once the followed run succeeded or a local release wrote its files.\n- PUBLISH_LINE: ClassVar[str] = \"Not done: publish {name}: {command}\": printed for each publication a local release leaves to the person.\nBehaviour of release(); the listing and the agent refusal are unchanged:\n1. It reads ReleaseListing(root, config, console).statuses(). None means no release defined (or a refused page), and the version is chosen as today. With no artefact declared either, the flow prints and writes exactly what it does today.\n2. ReleaseChoice().choose(statuses, self.version). SEReleaseNotReached and SEReleaseOutOfOrder propagate before anything is started, approved or written. The chosen definition's version is the release's version. With no version and none reached, it is UC-F6-06's next minor version.\n3. After the PLAN line of today, it prints ReleaseSummary().lines(version, definition, ReleaseListing.tickets(definition) or [], changes, the selected artefacts of release.artefacts), when there is a definition or a declared artefact. With dry_run it passes as commands ArtefactSteps().steps(...) plus ArtefactPublication().publish_steps(...) for the version, then returns 0 with nothing started.\n4. On a host with workflows and without --local, before the confirmation, it asks adapter.secret_exists(ArtefactPublication().secret_name(key)) for every key of ArtefactPublication().credential_keys(config). False or a Degradation raises SEReleaseSecretMissing naming the credential-key, and nothing is started. A decline prints DECLINED and returns 0. After the followed run it prints DEFINITION_LINE with released, or with failed before SEReleaseSuiteFailed propagates. When the definition's tag already exists (a release left incomplete after its tag), it asks the confirmation and starts the workflow again with the same input, so that only what is missing is attached or published.\n5. A local release (plain Git, or --local by a person): it runs the suites, then ArtefactBuild through ArtefactBuildFactory(run_steps=True) into ReleaseHostJob.out_dir(version), with ReleaseChoice().artefact_names(definition), then ReleaseDocuments.write(<record with definition and the artefacts' records>, reports, definition, tickets). A failing suite, SEReleaseBuildFailed, SEArtefactVersionMismatchError or SEArtefactFileMissingError leaves no document written, prints DEFINITION_LINE with failed, and propagates. Then come the NOT_DONE lines and COMMANDS of today, then one PUBLISH_LINE per step of ArtefactPublication().publish_steps.\n6. The host's release job (self.local with the host's CI_FLAG set): with the tag absent, ReleaseHostJob.gather and then the documents, with no build step run because the workflow ran them. With the tag present and HSCAFFOLD_RELEASE_ARTEFACT empty, ReleaseHostJob.attach. With it set, ReleaseHostJob.publish of that artefact.\nThe stand-in of tests/module/board/release/release/stand_in_host.py records the attached files, answers secret_exists(name) with False for the names of a settable set (or a Degradation when asked to), and answers release_assets(tag) with the names attached. Errors come from hscaffold.module.board.release.exception.",
    "done_when": "`uv run pytest tests/module/board/release -n 2` passes, the existing release tests included, and `uv run pytest tests/convention -n 2` and `uv run mypy src` pass.",
    "interface": "Module hscaffold.module.board.release.release, class ReleaseFlow(BoardFlow). The constructor and async def release(self) -> int keep their signatures. New ClassVars:\n- DEFINITION_LINE: ClassVar[str] = \"{version}  {name}  {state}\": printed when the release of a definition ends, with state failed after a failing suite, build or run, and released once the followed run succeeded or a local release wrote its files.\n- PUBLISH_LINE: ClassVar[str] = \"Not done: publish {name}: {command}\": printed for each publication a local release leaves to the person.\nBehaviour of release(); the listing and the agent refusal are unchanged:\n1. It reads ReleaseListing(root, config, console).statuses(). None means no release defined (or a refused page), and the version is chosen as today. With no artefact declared either, the flow prints and writes exactly what it does today.\n2. ReleaseChoice().choose(statuses, self.version). SEReleaseNotReached and SEReleaseOutOfOrder propagate before anything is started, approved or written. The chosen definition's version is the release's version. With no version and none reached, it is UC-F6-06's next minor version.\n3. After the PLAN line of today, it prints ReleaseSummary().lines(version, definition, ReleaseListing.tickets(definition) or [], changes, the selected artefacts of release.artefacts), when there is a definition or a declared artefact. With dry_run it passes as commands ArtefactSteps().steps(...) plus ArtefactPublication().publish_steps(...) for the version, then returns 0 with nothing started.\n4. On a host with workflows and without --local, before the confirmation, it asks adapter.secret_exists(ArtefactPublication().secret_name(key)) for every key of ArtefactPublication().credential_keys(config). False or a Degradation raises SEReleaseSecretMissing naming the credential-key, and nothing is started. A decline prints DECLINED and returns 0. After the followed run it prints DEFINITION_LINE with released, or with failed before SEReleaseSuiteFailed propagates. When the definition's tag already exists (a release left incomplete after its tag), it asks the confirmation and starts the workflow again with the same input, so that only what is missing is attached or published.\n5. A local release (plain Git, or --local by a person): it runs the suites, then ArtefactBuild through ArtefactBuildFactory(run_steps=True) into ReleaseHostJob.out_dir(version), with ReleaseChoice().artefact_names(definition), then ReleaseDocuments.write(<record with definition and the artefacts' records>, reports, definition, tickets). A failing suite, SEReleaseBuildFailed, SEArtefactVersionMismatchError or SEArtefactFileMissingError leaves no document written, prints DEFINITION_LINE with failed, and propagates. Then come the NOT_DONE lines and COMMANDS of today, then one PUBLISH_LINE per step of ArtefactPublication().publish_steps.\n6. The host's release job (self.local with the host's CI_FLAG set): with the tag absent, ReleaseHostJob.gather and then the documents, with no build step run because the workflow ran them. With the tag present and HSCAFFOLD_RELEASE_ARTEFACT empty, ReleaseHostJob.attach. With it set, ReleaseHostJob.publish of that artefact.\nThe stand-in of tests/module/board/release/release/stand_in_host.py records the attached files, answers secret_exists(name) with False for the names of a settable set (or a Degradation when asked to), and answers release_assets(tag) with the names attached. Errors come from hscaffold.module.board.release.exception.",
    "wave": 6
  },
  {
    "id": "K38",
    "title": "READMEs of the board module and of its models",
    "agent": "doc-writer",
    "depends_on": [
      "K21",
      "K28",
      "K29",
      "K30",
      "K31",
      "K32",
      "K33",
      "K34",
      "K35",
      "K37"
    ],
    "files": [
      "src/hscaffold/module/board/README.md",
      "src/hscaffold/model/module/board/README.md"
    ],
    "brief": "Update the README of src/hscaffold/module/board/ (the section on the release flow and its artefacts) and of src/hscaffold/model/module/board/, in the shape of the readme skill (.claude/skills/readme/), with prose and Mermaid diagrams that match the code (TKT-29).\n- Cover the reached release and its choice, the summary, the secrets check, the build into release.artefacts-dir, the note and ARTEFACTS.md, the host job's gather, attach and publish, the skip and refusal of a publication, and the definition's failed and released lines. Cover the new model ReleaseArtefactRecord, the record's definition and artefacts, and the new definition states.\n- Remove the sentence saying the publication and the rendered workflow belong to T9.66.\n- Link UC-F6-11, FL-F6-03, BR-F6-10, BR-F6-11, E-F6-03, E-F6-05, REQ-T02-07 and D62 by relative path (docs/specs/02-functional/f06-board-gitflow-and-release/..., docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md, docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md).\n- Draw no graph and touch no .graphify/ folder.\nT9.24 holds src/hscaffold/module/board/README.md: the ticket starts only once T9.24 is merged.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` print nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K41",
    "title": "Tests: the GitLab package registry read from app.yaml",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/adapter/git/gitlab/registry/test_registry.py",
      "tests/model/extension/adapter/git/gitlab/registry/exception/test_gitlab_package_registry_exceptions.py"
    ],
    "brief": "Test the model of GitLab's package registry, the data the GitLab release uploads its files to, now read from src/hscaffold/conf/app.yaml instead of a string in the code (AGENT.md, Data and enums: data goes in YAML catalogues; tests/extension/pack/test_language_name.py refuses a pack's name in engine code, and the registry's word is also a pack's name; I-T03-01 docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations, REQ-T02-07 criterion 8 docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md).\n- test_registry.py: one TestGitLabPackageRegistry class with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip), the fields having no default, and a test that the section of the shipped app.yaml (AppConfigFile().section(GitLabPackageRegistry.SECTION)) loads.\n- test_gitlab_package_registry_exceptions.py: one class, each exception subclasses its base, the base subclasses SEInvalidModelException, and each is re-exported.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.adapter.git.gitlab.registry.registry, class GitLabPackageRegistry(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True):\n- SECTION: ClassVar[str] = \"gitlab-package-registry\", the top-level section of src/hscaffold/conf/app.yaml that it loads.\n- kind: str, the kind of GitLab package registry the release files go to; app.yaml holds the GitLab API's word for its generic registry.\n- package: str, the package that holds the files; app.yaml holds \"release\".\n- Each field: required, stripped, refused when empty, not a string, a bool, or holding a \"/\", each with its own exception.\nModule hscaffold.model.extension.adapter.git.gitlab.registry.exception (re-exported by its __init__.py, sorted __all__), file gitlab_package_registry_exceptions.py: SEInvalidGitLabPackageRegistryException(SEInvalidModelException) first, then SEGitLabPackageRegistryInvalidKind and SEGitLabPackageRegistryInvalidPackage, both subclasses of it.",
    "done_when": "The two test files fail only because the model and its section do not exist yet, and load before the hand-off (TKT-4).",
    "interface": "Interface (the tests and the code meet on it): Module hscaffold.model.extension.adapter.git.gitlab.registry.registry, class GitLabPackageRegistry(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True):\n- SECTION: ClassVar[str] = \"gitlab-package-registry\", the top-level section of src/hscaffold/conf/app.yaml that it loads.\n- kind: str, the kind of GitLab package registry the release files go to; app.yaml holds the GitLab API's word for its generic registry.\n- package: str, the package that holds the files; app.yaml holds \"release\".\n- Each field: required, stripped, refused when empty, not a string, a bool, or holding a \"/\", each with its own exception.\nModule hscaffold.model.extension.adapter.git.gitlab.registry.exception (re-exported by its __init__.py, sorted __all__), file gitlab_package_registry_exceptions.py: SEInvalidGitLabPackageRegistryException(SEInvalidModelException) first, then SEGitLabPackageRegistryInvalidKind and SEGitLabPackageRegistryInvalidPackage, both subclasses of it.",
    "wave": 1
  },
  {
    "id": "K42",
    "title": "The GitLab package registry in app.yaml, and git-host.md in step with GitHost",
    "agent": "implementer",
    "depends_on": [
      "K41",
      "K22",
      "K25",
      "K39"
    ],
    "files": [
      "src/hscaffold/conf/app.yaml",
      "src/hscaffold/model/extension/adapter/git/gitlab/__init__.py",
      "src/hscaffold/model/extension/adapter/git/gitlab/registry/__init__.py",
      "src/hscaffold/model/extension/adapter/git/gitlab/registry/registry.py",
      "src/hscaffold/model/extension/adapter/git/gitlab/registry/exception/__init__.py",
      "src/hscaffold/extension/adapter/git/gitlab/release/release.py",
      "src/hscaffold/extension/adapter/git/host.py",
      "docs/technical/interfaces/git-host.md",
      "tests/extension/adapter/git/gitlab/release/test_release.py",
      "src/hscaffold/model/extension/adapter/git/gitlab/registry/exception/git_lab_package_registry_exceptions.py"
    ],
    "brief": "Fix the three checks the verifier found failing (TKT-19), by design and never by an exemption: tests/extension/pack/test_language_name.py, test_interface.py's test_the_signatures_match_the_class[git-host.md] and test_the_operations_are_those_of_the_class[git-host.md]. Change no test.\n- Add a top-level section gitlab-package-registry to src/hscaffold/conf/app.yaml, with kind (the GitLab API's word for its generic package registry) and package: release. Add it as a new top-level section only, and change no other section: app.yaml is merged section by section with other tickets.\n- Write GitLabPackageRegistry and its exceptions, as the interface says, in the model rules of AGENT.md (Field descriptions, validate_<field> validators in mode before, each raising its own exception, a message per Messages).\n- In GitLabRelease (src/hscaffold/extension/adapter/git/gitlab/release/release.py), remove PACKAGE_NAME and the registry's literal word: _upload_and_link builds /packages/<kind>/<package>/<version>/<file> from GitLabPackageRegistry.model_validate(AppConfigFile().section(GitLabPackageRegistry.SECTION)), read once and kept on the instance, as extension/registry/source/manifest/manifest.py reads its section. A missing or invalid section is logged at ERROR and raised as SEGitHostRefusedError from the error. Update the Attributes of its docstring.\n- Keep release_assets and secret_exists out of GitHostAdapter.OPERATIONS, as the plan's assumption, K22's interface and tests/extension/adapter/git/host/asset/test_asset.py say: the two optional reads add no operation, so OPERATIONS keeps its 29 names and the interface version does not change. Instead, in docs/technical/interfaces/git-host.md, remove the release_assets and secret_exists rows from the Operations table, so that test_the_operations_are_those_of_the_class[git-host.md] holds; keep their signatures and the prose that explains them. Change no test. Leave RESERVED_OPERATIONS and the capability lists unchanged.\n- In docs/technical/interfaces/git-host.md, remove `def _attach_assets(...)` from the signature block, which holds the public and abstract methods only; keep the prose that explains it.\n- In tests/extension/adapter/git/gitlab/release/test_release.py, replace only the assertion on GitLabRelease.PACKAGE_NAME (line 52) with one that the uploaded URL's package is the section's package; keep every other test, whose URLs stay /packages/<kind>/release/<version>/<file>.\n- Keep every URL GitLab is sent unchanged, so tests/contract/git/host/gitlab/cassette/contract.yaml still holds.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.adapter.git.gitlab.registry.registry, class GitLabPackageRegistry(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True):\n- SECTION: ClassVar[str] = \"gitlab-package-registry\", the top-level section of src/hscaffold/conf/app.yaml that it loads.\n- kind: str, the kind of GitLab package registry the release files go to; app.yaml holds the GitLab API's word for its generic registry.\n- package: str, the package that holds the files; app.yaml holds \"release\".\n- Each field: required, stripped, refused when empty, not a string, a bool, or holding a \"/\", each with its own exception.\nModule hscaffold.model.extension.adapter.git.gitlab.registry.exception (re-exported by its __init__.py, sorted __all__), file gitlab_package_registry_exceptions.py: SEInvalidGitLabPackageRegistryException(SEInvalidModelException) first, then SEGitLabPackageRegistryInvalidKind and SEGitLabPackageRegistryInvalidPackage, both subclasses of it.",
    "done_when": "tests/extension/pack/test_language_name.py, tests/layout/documentation/technical/test_interface.py, the tests of K41 and tests/extension/adapter/git/gitlab pass, with tests/convention.",
    "interface": "Interface (the tests and the code meet on it): Module hscaffold.model.extension.adapter.git.gitlab.registry.registry, class GitLabPackageRegistry(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True):\n- SECTION: ClassVar[str] = \"gitlab-package-registry\", the top-level section of src/hscaffold/conf/app.yaml that it loads.\n- kind: str, the kind of GitLab package registry the release files go to; app.yaml holds the GitLab API's word for its generic registry.\n- package: str, the package that holds the files; app.yaml holds \"release\".\n- Each field: required, stripped, refused when empty, not a string, a bool, or holding a \"/\", each with its own exception.\nModule hscaffold.model.extension.adapter.git.gitlab.registry.exception (re-exported by its __init__.py, sorted __all__), file gitlab_package_registry_exceptions.py: SEInvalidGitLabPackageRegistryException(SEInvalidModelException) first, then SEGitLabPackageRegistryInvalidKind and SEGitLabPackageRegistryInvalidPackage, both subclasses of it.",
    "wave": 5
  }
]
```

</details>
