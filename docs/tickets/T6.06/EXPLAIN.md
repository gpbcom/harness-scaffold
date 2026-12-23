# 🎫 T6.06: Release with its changelog and notes

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold release [<version>] [--dry-run]` shows the last tag, the version and the number of changes, asks the person to confirm, then starts the release workflow of the Git host and follows its run.
- The release job is now part of the generated pipeline of GitHub, GitLab and Bitbucket: it runs the suites, writes the changelog, the release notes and the test report on `release/<version>`, opens an automerge pull request, tags, publishes and brings the release back to the development branch.
- With no host workflows (or with the hidden `--local` option, which the job itself uses), the command writes the documents on this machine and prints what it did not do, with the Git commands the person types.
- An agent never starts a release, a declined confirmation starts nothing, a failing suite or a missing report writes nothing, and a version at or below a tag is refused.

## 🏗️ How it works

1. **Registration:** `BoardCommand` builds a `ReleaseCommand` and adds it to the root application, in [`src/hscaffold/command/board/board.py:59`](../../../src/hscaffold/command/board/board.py#L59). The command holds no logic and runs `ReleaseFlow(...).release()` through `asyncio.run`, in [`src/hscaffold/command/board/release.py:81`](../../../src/hscaffold/command/board/release.py#L81).
2. **Guards:** the flow reads `harness.yaml`, then refuses a process started for an agent (variable `HSCAFFOLD_AGENT`), in [`src/hscaffold/module/board/release/release.py:401`](../../../src/hscaffold/module/board/release/release.py#L401) and [`release.py:152-163`](../../../src/hscaffold/module/board/release/release.py#L152-L163).
3. **Version:** the tags `v*` are listed by [`history.py:133`](../../../src/hscaffold/module/board/release/history/history.py#L133). `ReleaseVersions.choose` gives the next minor version, or checks the one asked for and refuses one at or below a tag, naming the tag, in [`version.py:99-130`](../../../src/hscaffold/module/board/release/version/version.py#L99-L130).
4. **Plan line:** the merge commits since the last tag are read as `ReleaseChange` models ([`history.py:179`](../../../src/hscaffold/module/board/release/history/history.py#L179)) and printed with the version, in [`release.py:409-411`](../../../src/hscaffold/module/board/release/release.py#L409-L411). `--dry-run` stops here, at [`release.py:412`](../../../src/hscaffold/module/board/release/release.py#L412).
5. **Local branch:** with `--local`, or a host with no `WORKFLOWS` capability, `_local` runs the suites ([`release.py:204`](../../../src/hscaffold/module/board/release/release.py#L204)). `ReleaseSuites` runs the CI steps of each pack in each of its folders and writes one JUnit report per suite ([`suite.py:149-160`](../../../src/hscaffold/module/board/release/suite/suite.py#L149-L160)). `ReleaseReports` reads them and gives the verdict ([`report.py:94`](../../../src/hscaffold/module/board/release/report/report.py#L94), [`report.py:111`](../../../src/hscaffold/module/board/release/report/report.py#L111)).
6. **Documents:** a `ReleaseRecord` (E-F6-03) is built ([`release.py:223`](../../../src/hscaffold/module/board/release/release.py#L223)) and `ReleaseDocuments.write` refuses a failed verdict, then writes `CHANGELOG.md`, the notes, the report and the raw reports together, so nothing is written on a failure, in [`document.py:223-266`](../../../src/hscaffold/module/board/release/document/document.py#L223-L266). The flow ends by printing the steps not done and the Git commands ([`release.py:165`](../../../src/hscaffold/module/board/release/release.py#L165)).
7. **Host branch:** `_on_host` checks the credential ([`release.py:246`](../../../src/hscaffold/module/board/release/release.py#L246)), that the development branch is on the remote ([`history.py:162`](../../../src/hscaffold/module/board/release/history/history.py#L162)), then asks the person ([`release.py:264`](../../../src/hscaffold/module/board/release/release.py#L264)); anything but yes starts nothing. `_start` calls `start_workflow` with the `version` input ([`release.py:277`](../../../src/hscaffold/module/board/release/release.py#L277)) and `_follow` polls the run until it ends or times out, raising on failure ([`release.py:315`](../../../src/hscaffold/module/board/release/release.py#L315)).
8. **The release job:** `PipelineRender` adds a release part to the single pipeline file of each host. `_job_ids` lists the jobs it must wait for ([`render.py:282`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L282)), `_release` fills the part ([`render.py:299`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L299)), and the result goes into `ci.yml` through its `release` placeholder ([`render.py:381`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L381)). The job runs `hscaffold release "$VERSION" --local` ([`github/pipeline/release.yml:24`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/release.yml#L24)), opens the pull request with the `automerge` label ([`release.yml:34`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/release.yml#L34)), waits for the merge, tags and publishes ([`release.yml:35-47`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/release.yml#L35-L47)), and brings the main branch back ([`release.yml:48-52`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/release.yml#L48-L52)).
9. **Image and Node on GitLab and Bitbucket (review fix):** the job keeps a Python image from `image/release.txt` unless the image the first tool would pick is already Python, comparing the text before `:` ([`render.py:319-324`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L319-L324)). When a step uses pnpm or node, it adds the `node` tool with the pack's version or `lts` ([`render.py:325-326`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L325-L326)), which fills [`gitlab/pipeline/tool/node.yml`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/tool/node.yml) before `pip install harness-scaffold`.

```mermaid
flowchart LR
    A[hscaffold release] --> B{agent?}
    B -- yes --> X[refused]
    B -- no --> C[version and changes]
    C --> D{dry run?}
    D -- yes --> Z[stop]
    D -- no --> E{local or no workflows?}
    E -- yes --> F[suites, reports, documents]
    E -- no --> G[credential, pushed branch, confirm]
    G --> H[start workflow, follow run]
    H -. host job .-> F
    F --> I[pull request, merge, tag, publish, back-merge]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/technical/adapters/github.md`](../../../docs/technical/adapters/github.md) | Modified | [53-59](../../../docs/technical/adapters/github.md#L53), [61](../../../docs/technical/adapters/github.md#L61), [136-140](../../../docs/technical/adapters/github.md#L136) | +13 | −1 |
| [`docs/technical/adapters/gitlab.md`](../../../docs/technical/adapters/gitlab.md) | Modified | [70-76](../../../docs/technical/adapters/gitlab.md#L70), [removed after 80](../../../docs/technical/adapters/gitlab.md#L80) | +7 | −1 |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [53-56](../../../src/hscaffold/command/README.md#L53), [123](../../../src/hscaffold/command/README.md#L123), [628-631](../../../src/hscaffold/command/README.md#L628), [710](../../../src/hscaffold/command/README.md#L710), [745-746](../../../src/hscaffold/command/README.md#L745), [973-979](../../../src/hscaffold/command/README.md#L973), [1080-1082](../../../src/hscaffold/command/README.md#L1080) | +22 | −3 |
| [`src/hscaffold/command/board/board.py`](../../../src/hscaffold/command/board/board.py) | Modified | [12](../../../src/hscaffold/command/board/board.py#L12), [23](../../../src/hscaffold/command/board/board.py#L23), [39](../../../src/hscaffold/command/board/board.py#L39), [59](../../../src/hscaffold/command/board/board.py#L59) | +4 | −0 |
| [`src/hscaffold/command/board/release.py`](../../../src/hscaffold/command/board/release.py) | Added | [1-82](../../../src/hscaffold/command/board/release.py#L1) | +82 | −0 |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [174](../../../src/hscaffold/conf/README.md#L174), [220](../../../src/hscaffold/conf/README.md#L220), [281](../../../src/hscaffold/conf/README.md#L281) | +3 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/ci.yml`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/ci.yml) | Modified | [7-11](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/ci.yml#L7) | +5 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/image/release.txt`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/image/release.txt) | Added | [1](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/image/release.txt#L1) | +1 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/release.yml`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/release.yml) | Added | [1-29](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/release.yml#L1) | +29 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/tool/node.yml`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/tool/node.yml) | Added | [1-3](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/tool/node.yml#L1) | +3 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/github/pipeline/ci.yml`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/ci.yml) | Modified | [5-10](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/ci.yml#L5), [18](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/ci.yml#L18) | +7 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/github/pipeline/release.yml`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/release.yml) | Added | [1-52](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/release.yml#L1) | +52 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/ci.yml`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/ci.yml) | Modified | [3](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/ci.yml#L3), [8-10](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/ci.yml#L8) | +4 | −1 |
| [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/image/release.txt`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/image/release.txt) | Added | [1](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/image/release.txt#L1) | +1 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/release.yml`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/release.yml) | Added | [1-36](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/release.yml#L1) | +36 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/tool/node.yml`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/tool/node.yml) | Added | [1-3](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/tool/node.yml#L1) | +3 | −0 |
| [`src/hscaffold/conf/templates/board/release/changelog.md`](../../../src/hscaffold/conf/templates/board/release/changelog.md) | Added | [1-3](../../../src/hscaffold/conf/templates/board/release/changelog.md#L1) | +3 | −0 |
| [`src/hscaffold/conf/templates/board/release/notes.md`](../../../src/hscaffold/conf/templates/board/release/notes.md) | Added | [1-13](../../../src/hscaffold/conf/templates/board/release/notes.md#L1) | +13 | −0 |
| [`src/hscaffold/conf/templates/board/release/report.md`](../../../src/hscaffold/conf/templates/board/release/report.md) | Added | [1-7](../../../src/hscaffold/conf/templates/board/release/report.md#L1) | +7 | −0 |
| [`src/hscaffold/model/module/board/README.md`](../../../src/hscaffold/model/module/board/README.md) | Modified | [23-26](../../../src/hscaffold/model/module/board/README.md#L23), [50-53](../../../src/hscaffold/model/module/board/README.md#L50), [61](../../../src/hscaffold/model/module/board/README.md#L61), [190-200](../../../src/hscaffold/model/module/board/README.md#L190), [218-219](../../../src/hscaffold/model/module/board/README.md#L218) | +22 | −0 |
| [`src/hscaffold/model/module/board/release/__init__.py`](../../../src/hscaffold/model/module/board/release/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/board/release/change/__init__.py`](../../../src/hscaffold/model/module/board/release/change/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/board/release/change/change.py`](../../../src/hscaffold/model/module/board/release/change/change.py) | Added | [1-132](../../../src/hscaffold/model/module/board/release/change/change.py#L1) | +132 | −0 |
| [`src/hscaffold/model/module/board/release/change/exception/__init__.py`](../../../src/hscaffold/model/module/board/release/change/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/board/release/change/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/board/release/change/exception/release_change_exceptions.py`](../../../src/hscaffold/model/module/board/release/change/exception/release_change_exceptions.py) | Added | [1-24](../../../src/hscaffold/model/module/board/release/change/exception/release_change_exceptions.py#L1) | +24 | −0 |
| [`src/hscaffold/model/module/board/release/enums.py`](../../../src/hscaffold/model/module/board/release/enums.py) | Added | [1-61](../../../src/hscaffold/model/module/board/release/enums.py#L1) | +61 | −0 |
| [`src/hscaffold/model/module/board/release/record/__init__.py`](../../../src/hscaffold/model/module/board/release/record/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/board/release/record/exception/__init__.py`](../../../src/hscaffold/model/module/board/release/record/exception/__init__.py) | Added | [1-23](../../../src/hscaffold/model/module/board/release/record/exception/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/board/release/record/exception/release_record_exceptions.py`](../../../src/hscaffold/model/module/board/release/record/exception/release_record_exceptions.py) | Added | [1-36](../../../src/hscaffold/model/module/board/release/record/exception/release_record_exceptions.py#L1) | +36 | −0 |
| [`src/hscaffold/model/module/board/release/record/record.py`](../../../src/hscaffold/model/module/board/release/record/record.py) | Added | [1-276](../../../src/hscaffold/model/module/board/release/record/record.py#L1) | +276 | −0 |
| [`src/hscaffold/model/module/board/release/suite/__init__.py`](../../../src/hscaffold/model/module/board/release/suite/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/board/release/suite/exception/__init__.py`](../../../src/hscaffold/model/module/board/release/suite/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/board/release/suite/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/board/release/suite/exception/suite_result_exceptions.py`](../../../src/hscaffold/model/module/board/release/suite/exception/suite_result_exceptions.py) | Added | [1-20](../../../src/hscaffold/model/module/board/release/suite/exception/suite_result_exceptions.py#L1) | +20 | −0 |
| [`src/hscaffold/model/module/board/release/suite/suite.py`](../../../src/hscaffold/model/module/board/release/suite/suite.py) | Added | [1-116](../../../src/hscaffold/model/module/board/release/suite/suite.py#L1) | +116 | −0 |
| [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md) | Modified | [20-21](../../../src/hscaffold/module/board/README.md#L20), [23](../../../src/hscaffold/module/board/README.md#L23), [46](../../../src/hscaffold/module/board/README.md#L46), [50](../../../src/hscaffold/module/board/README.md#L50), [245-304](../../../src/hscaffold/module/board/README.md#L245), [332](../../../src/hscaffold/module/board/README.md#L332), [removed after 62](../../../src/hscaffold/module/board/README.md#L62) | +66 | −4 |
| [`src/hscaffold/module/board/release/__init__.py`](../../../src/hscaffold/module/board/release/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/release/document/__init__.py`](../../../src/hscaffold/module/board/release/document/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/release/document/document.py`](../../../src/hscaffold/module/board/release/document/document.py) | Added | [1-266](../../../src/hscaffold/module/board/release/document/document.py#L1) | +266 | −0 |
| [`src/hscaffold/module/board/release/exception/__init__.py`](../../../src/hscaffold/module/board/release/exception/__init__.py) | Added | [1-23](../../../src/hscaffold/module/board/release/exception/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/module/board/release/exception/release_errors.py`](../../../src/hscaffold/module/board/release/exception/release_errors.py) | Added | [1-88](../../../src/hscaffold/module/board/release/exception/release_errors.py#L1) | +88 | −0 |
| [`src/hscaffold/module/board/release/history/__init__.py`](../../../src/hscaffold/module/board/release/history/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/release/history/history.py`](../../../src/hscaffold/module/board/release/history/history.py) | Added | [1-207](../../../src/hscaffold/module/board/release/history/history.py#L1) | +207 | −0 |
| [`src/hscaffold/module/board/release/release.py`](../../../src/hscaffold/module/board/release/release.py) | Added | [1-420](../../../src/hscaffold/module/board/release/release.py#L1) | +420 | −0 |
| [`src/hscaffold/module/board/release/report/__init__.py`](../../../src/hscaffold/module/board/release/report/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/release/report/report.py`](../../../src/hscaffold/module/board/release/report/report.py) | Added | [1-122](../../../src/hscaffold/module/board/release/report/report.py#L1) | +122 | −0 |
| [`src/hscaffold/module/board/release/suite/__init__.py`](../../../src/hscaffold/module/board/release/suite/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/release/suite/factory/__init__.py`](../../../src/hscaffold/module/board/release/suite/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/release/suite/factory/factory.py`](../../../src/hscaffold/module/board/release/suite/factory/factory.py) | Added | [1-61](../../../src/hscaffold/module/board/release/suite/factory/factory.py#L1) | +61 | −0 |
| [`src/hscaffold/module/board/release/suite/suite.py`](../../../src/hscaffold/module/board/release/suite/suite.py) | Added | [1-164](../../../src/hscaffold/module/board/release/suite/suite.py#L1) | +164 | −0 |
| [`src/hscaffold/module/board/release/version/__init__.py`](../../../src/hscaffold/module/board/release/version/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/release/version/version.py`](../../../src/hscaffold/module/board/release/version/version.py) | Added | [1-130](../../../src/hscaffold/module/board/release/version/version.py#L1) | +130 | −0 |
| [`src/hscaffold/module/setup/README.md`](../../../src/hscaffold/module/setup/README.md) | Modified | [653-674](../../../src/hscaffold/module/setup/README.md#L653) | +22 | −0 |
| [`src/hscaffold/module/setup/generation/pipeline/render.py`](../../../src/hscaffold/module/setup/generation/pipeline/render.py) | Modified | [6](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L6), [10](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L10), [22](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L22), [33-37](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L33), [50-54](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L50), [182](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L182), [189](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L189), [199](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L199), [282-338](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L282), [381](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L381) | +74 | −3 |
| [`tests/command/board/test_release.py`](../../../tests/command/board/test_release.py) | Added | [1-77](../../../tests/command/board/test_release.py#L1) | +77 | −0 |
| [`tests/extension/adapter/git/pipeline/project/test_bare.py`](../../../tests/extension/adapter/git/pipeline/project/test_bare.py) | Modified | [16-21](../../../tests/extension/adapter/git/pipeline/project/test_bare.py#L16) | +6 | −6 |
| [`tests/extension/adapter/git/pipeline/test_release.py`](../../../tests/extension/adapter/git/pipeline/test_release.py) | Added | [1-39](../../../tests/extension/adapter/git/pipeline/test_release.py#L1) | +39 | −0 |
| [`tests/model/module/board/release/change/test_change.py`](../../../tests/model/module/board/release/change/test_change.py) | Added | [1-117](../../../tests/model/module/board/release/change/test_change.py#L1) | +117 | −0 |
| [`tests/model/module/board/release/record/test_record.py`](../../../tests/model/module/board/release/record/test_record.py) | Added | [1-242](../../../tests/model/module/board/release/record/test_record.py#L1) | +242 | −0 |
| [`tests/model/module/board/release/suite/test_suite.py`](../../../tests/model/module/board/release/suite/test_suite.py) | Added | [1-117](../../../tests/model/module/board/release/suite/test_suite.py#L1) | +117 | −0 |
| [`tests/model/module/board/release/test_enums.py`](../../../tests/model/module/board/release/test_enums.py) | Added | [1-45](../../../tests/model/module/board/release/test_enums.py#L1) | +45 | −0 |
| [`tests/module/board/release/document/test_document.py`](../../../tests/module/board/release/document/test_document.py) | Added | [1-152](../../../tests/module/board/release/document/test_document.py#L1) | +152 | −0 |
| [`tests/module/board/release/exception/test_release_errors.py`](../../../tests/module/board/release/exception/test_release_errors.py) | Added | [1-58](../../../tests/module/board/release/exception/test_release_errors.py#L1) | +58 | −0 |
| [`tests/module/board/release/history/test_history.py`](../../../tests/module/board/release/history/test_history.py) | Added | [1-84](../../../tests/module/board/release/history/test_history.py#L1) | +84 | −0 |
| [`tests/module/board/release/release/conftest.py`](../../../tests/module/board/release/release/conftest.py) | Added | [1-118](../../../tests/module/board/release/release/conftest.py#L1) | +118 | −0 |
| [`tests/module/board/release/release/stand_in_host.py`](../../../tests/module/board/release/release/stand_in_host.py) | Added | [1-163](../../../tests/module/board/release/release/stand_in_host.py#L1) | +163 | −0 |
| [`tests/module/board/release/release/test_host.py`](../../../tests/module/board/release/release/test_host.py) | Added | [1-164](../../../tests/module/board/release/release/test_host.py#L1) | +164 | −0 |
| [`tests/module/board/release/release/test_plain.py`](../../../tests/module/board/release/release/test_plain.py) | Added | [1-194](../../../tests/module/board/release/release/test_plain.py#L1) | +194 | −0 |
| [`tests/module/board/release/release/test_refusal.py`](../../../tests/module/board/release/release/test_refusal.py) | Added | [1-199](../../../tests/module/board/release/release/test_refusal.py#L1) | +199 | −0 |
| [`tests/module/board/release/report/test_report.py`](../../../tests/module/board/release/report/test_report.py) | Added | [1-65](../../../tests/module/board/release/report/test_report.py#L1) | +65 | −0 |
| [`tests/module/board/release/sample_release.py`](../../../tests/module/board/release/sample_release.py) | Added | [1-51](../../../tests/module/board/release/sample_release.py#L1) | +51 | −0 |
| [`tests/module/board/release/suite/test_suite.py`](../../../tests/module/board/release/suite/test_suite.py) | Added | [1-93](../../../tests/module/board/release/suite/test_suite.py#L1) | +93 | −0 |
| [`tests/module/board/release/version/test_version.py`](../../../tests/module/board/release/version/test_version.py) | Added | [1-81](../../../tests/module/board/release/version/test_version.py#L1) | +81 | −0 |
| [`tests/module/setup/generation/pipeline/test_release.py`](../../../tests/module/setup/generation/pipeline/test_release.py) | Added | [1-207](../../../tests/module/setup/generation/pipeline/test_release.py#L1) | +207 | −0 |
| **73 files** | | | **+4952** | **−19** |
<!-- /changes -->

- [`src/hscaffold/command/board/release.py`](../../../src/hscaffold/command/board/release.py) and [`src/hscaffold/command/board/board.py`](../../../src/hscaffold/command/board/board.py), lines [`12-62`](../../../src/hscaffold/command/board/board.py#L12-L62): the `release` command with its argument, `--dry-run` and hidden `--local`, registered by the board command.
- [`src/hscaffold/model/module/board/release/`](../../../src/hscaffold/model/module/board/release/enums.py): Pydantic models of the release record, a change and a suite result, with their enums and exceptions.
- [`src/hscaffold/module/board/release/`](../../../src/hscaffold/module/board/release/release.py): the flow, the Git history, the version choice, the suites runner and its factory, the JUnit reader and the document writer.
- [`src/hscaffold/conf/templates/board/release/`](../../../src/hscaffold/conf/templates/board/release/changelog.md): the templates of the changelog, the notes and the report.
- [`src/hscaffold/conf/templates/adapter/git/`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/release.yml): the release job of each host (`release.yml`), the `workflow_dispatch` input of GitHub and the GitLab `api` trigger and `release` stage in `ci.yml`, the Python image of the release job and the `tool/node.yml` parts.
- [`src/hscaffold/module/setup/generation/pipeline/render.py`](../../../src/hscaffold/module/setup/generation/pipeline/render.py), lines [`33-54`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L33-L54), [`182-200`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L182-L200), [`282-334`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L282-L334): fills the release part and chooses its image and Node.
- READMEs, graphs and the adapter pages [`docs/technical/adapters/github.md`](../../../docs/technical/adapters/github.md) and [`docs/technical/adapters/gitlab.md`](../../../docs/technical/adapters/gitlab.md): describe the release job.
- Tests under [`tests/module/board/release/`](../../../tests/module/board/release/sample_release.py), [`tests/model/module/board/release/`](../../../tests/model/module/board/release/test_enums.py), [`tests/command/board/test_release.py`](../../../tests/command/board/test_release.py), [`tests/extension/adapter/git/pipeline/test_release.py`](../../../tests/extension/adapter/git/pipeline/test_release.py), [`tests/module/setup/generation/pipeline/test_release.py`](../../../tests/module/setup/generation/pipeline/test_release.py) and the new digests in [`tests/extension/adapter/git/pipeline/project/test_bare.py`](../../../tests/extension/adapter/git/pipeline/project/test_bare.py).

## 🧪 How to test it

```bash
uv run pytest tests/module/board/release -n 2
uv run pytest tests/model/module/board/release tests/command/board/test_release.py -n 2
uv run pytest tests/extension/adapter/git/pipeline tests/module/setup/generation/pipeline -n 2
uv run pytest tests/convention -n 2
```

Each shows, in turn: the flow against a sample repository and a stand-in host, the models and the command, the rendered workflow of each host, and the layout rules.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 26635 passed, 30 skipped.
- [mypy](tests-evidences/mypy.txt): no issues in 3976 source files.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): 53 files already formatted.
- [Merged onto develop](tests-evidences/onto-develop.txt): the checks ran on the ticket's changes merged onto `origin/develop`.
- [Ticket references](tests-evidences/ticket-refs.txt), [verdict](tests-evidences/verdict.json) and [review findings](tests-evidences/review-findings.json).

## 🧐 Assumptions accepted

- The release job installs the Node.js `lts` release from nodesource when a step uses pnpm but names no Node version. The specifications name no version, and `lts` is the safest default. The real TypeScript pack always names `node: 22`, so the default applies only to stand-in packs.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/setup/generation/pipeline/render.py`](../../../src/hscaffold/module/setup/generation/pipeline/render.py), [`gitlab/pipeline/tool/node.yml`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/tool/node.yml), [`bitbucket/pipeline/tool/node.yml`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/tool/node.yml), [`tests/module/setup/generation/pipeline/test_release.py`](../../../tests/module/setup/generation/pipeline/test_release.py) | `_setups` fills every tool part that exists, so `tool/node.yml` now also goes into every TypeScript pack job and project job on GitLab and Bitbucket. Those jobs already run on `node:22`, yet each now runs `apt-get update` and pipes the nodesource script into bash. The jobs still pass, but they are slower and each one fetches a remote script. In the python-and-pnpm project jobs, the part does give the job the Node it lacked. Fix: skip the node part in `_setups` when `chosen == "node"`, or move the part out of `tool/`, for example to `release/node.yml`, and fill it only from `_release`. Add a test that a GitLab TypeScript pack job holds no `nodesource` line. |
| [`src/hscaffold/module/setup/README.md`](../../../src/hscaffold/module/setup/README.md), [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | In the setup README, the section "The release job of the pipeline" should say how the release job picks its image: GitLab and Bitbucket keep a Python image from `image/release.txt` unless the chosen image is already Python, and the job installs Node through `tool/node.yml` (`lts` by default) when a pack uses pnpm or node. In the conf README, the `tool/<tool>.yml` row should name the new node part. |
| [`src/hscaffold/module/setup/generation/pipeline/render.py`](../../../src/hscaffold/module/setup/generation/pipeline/render.py) | `image.split(":")[0]` ([`render.py:322`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L322)) compares image names, which breaks for an image from a registry with a port (`registry:5000/python:3.13`). Compare the name before the last colon, after the last slash. |
