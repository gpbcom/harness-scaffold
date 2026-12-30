# 🎫 T9.66: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The 16 acceptance criteria, in particular no start without the person and no publication overwritten ([TICKET.md](TICKET.md), [📏 BR-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md), [📏 BR-F6-11](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)).
- Artefacts without a checksum: 0, and no action reserved to a person for an agent ([🔒 Security](../../specs/05-non-functional/security.md#measure)).
- The same behaviour on Windows, macOS and Linux ([💻 Platforms](../../specs/05-non-functional/platforms.md#measure)).
- A project with no artefact renders the same bytes as before ([📜 D62](../../specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md), AC14).
- No state of its own is kept ([🗃️ E-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md)).
- A class that runs something is an `AsyncRunnable` built by a factory, one class per file, no more than five files per folder ([`AGENT.md`](../../../AGENT.md)).
- Files held by other open tickets were left alone where possible, so no command option was added ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | The Git host interface for files and secrets | `create_release(tag, notes, assets)` with optional `assets`, plus `release_assets` and `secret_exists` that degrade by default and stay out of `OPERATIONS` | Add them to the listed operations | Two reads the interface page lists separately |
| [📜 D2](#d2) | A run again after the tag | Check out `v$VERSION` and run the version and build steps again, with no guard on them | Download from the host's release | Rebuilt files may differ |
| [📜 D3](#d3) | Whether a secret exists on the host | Both a missing secret and 'cannot tell' stop the release before anything starts, naming the `credential-key` | Start when the host cannot say | A blocked release on such a host |
| [📜 D4](#d4) | The name of the host secret | The `credential-key` in upper case, every other character turned into an underscore | The key as written | Possible collisions |
| [📜 D5](#d5) | Uploading the bytes | One `GitHostClient.upload` in the HTTP client, limited to the scheme of the REST API and to its host or the adapter's `UPLOAD_HOSTS` | Each adapter uploads itself | A fixed list of upload hosts |
| [📜 D6](#d6) | Already published: where the engine looks | Only folder addresses (a path or `file://`) are read; for an http(s) index or registry the pack's publish command runs and its refusal is a failed publication | Query each index's digest | AC11 limited to folders |
| [📜 D7](#d7) | A publication with no built record | Refuse with `SEReleasePublicationRefused` and set the decision to `REFUSE` | A new exception | A narrow docstring |
| [📜 D8](#d8) | The image artefact's file | Save the image with `docker image save` inside the gather, whether or not the steps run here | A workflow step that saves | Repeated saves, a tar attached |
| [📜 D9](#d9) | Binaries and archives | Attached to the host's release only, even when they name a `publish-to` | Refuse the setting | `publish-to` ignored |
| [📜 D10](#d10) | Rendering the release job | A separate `release/` job part per host, used only when artefacts are declared | Parameterise release.yml | Two jobs per host |
| [📜 D11](#d11) | Version and build steps in the rendered job | Render them with a sentinel version, then replace it by `${VERSION}` | Variable-aware steps | A sentinel to keep unique |
| [📜 D12](#d12) | How the host job is told what to do | The tag and one environment variable, `HSCAFFOLD_RELEASE_ARTEFACT`; no new command option | A new option | Hidden switches |
| [📜 D13](#d13) | The states `releasing` and `failed` | Printed for the run the flow follows, not read back from the host; `release --list` shows pending, reached or released | Store the state | The listing lacks two states |
| [📜 D14](#d14) | When the GitLab registry settings are read | In `attach`, before the per-file `try`, only when a file is to be sent; the value is cached | Read in the upload | An extra call |
| [📜 D15](#d15) | Characters of the registry settings in the URL | URL-quote the kind and package with `safe=''` | Insert as written | Redundant quoting |
| [📜 D16](#d16) | GitLab's checkout on a run again | Keep `git checkout -B <development>` unconditional and detach on the tag after it | One or the other | An extra checkout |
| [📜 D17](#d17) | The optional operations in the Git host page | One sentence saying `release_assets` and `secret_exists` add no operation and do not change the interface version | Only remove the rows | More prose |
| [📜 D18](#d18) | How the rendered jobs are tested | Run the jobs' shell commands for a tagged version with stand-in `git`, `uv`, `hscaffold`, `curl` and `gh` programs | Text assertions | Needs bash |
| [📜 D19](#d19) | How the publication flow test builds its files | Build only through the pack's version and build steps, and drop the files before the run again, as a new runner would | Keep the prebuilt files | The test replays the job |

## <a id="d1"></a>📜 D1: The Git host interface for files and secrets

**Chosen:** `create_release(tag, notes, assets)` with optional `assets`, plus `release_assets` and `secret_exists` that degrade by default and stay out of `OPERATIONS` · **Where:** [`src/hscaffold/extension/adapter/git/host.py:747-795`](../../../src/hscaffold/extension/adapter/git/host.py#L747-L795) · **Source:** plan (K22)

| Option | For | Against |
| --- | --- | --- |
| ✅ `create_release(tag, notes, assets)` with optional `assets`, plus `release_assets` and `secret_exists` that degrade by default and stay out of `OPERATIONS` | The proposed assets of `create_release` are built as written in I-T03-01. A host that cannot answer degrades. The interface version and the contract suite do not change. | I-T03-01 names no operation for a secret or for the files of a release, so the two reads are additions the specification does not describe. |
| Add both reads to `OPERATIONS` | The contract suite would cover them on every host. | Changes the interface version for two optional reads. |
| Ask no read: publish and let the host fail | No new interface method. | UC-F6-11 error flow 2 wants a missing secret reported before anything starts. |

**Trade-off:** two methods outside the listed operations, so that no adapter contract is broken.

**Revisit when:** I-T03-01 gains a secret or asset operation.

## <a id="d2"></a>📜 D2: A run again after the tag

**Chosen:** Check out `v$VERSION` and run the version and build steps again, with no guard on them · **Where:** [`src/hscaffold/conf/templates/adapter/git/github/pipeline/release/job.yml:23-33`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/release/job.yml#L23-L33), [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/release/job.yml:18-25`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/release/job.yml#L18-L25), [`src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/release/job.yml:12-19`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/release/job.yml#L12-L19) · **Source:** fix of round 1 (K36, K35, K40, K17, K19)

| Option | For | Against |
| --- | --- | --- |
| ✅ Check out `v$VERSION` and run the version and build steps again, with no guard on them | Only template changes. A fresh runner has the files again. It builds from the release commit (BR-F6-11). | Relies on reproducible builds. A rebuilt image with another digest can replace one already pushed to a registry, where the engine reads no checksum. |
| Download the files from the host's release | Keeps the same bytes. | Needs a new adapter operation, and the publish commands read the pack's own build folders, not the artefacts folder. |
| Make `ReleaseHostJob.gather` build missing files | One place decides whether to build. | Would rely on reproducible builds just the same. |

**Trade-off:** identical bytes are not guaranteed, in exchange for a fix in the templates.

**Revisit when:** builds prove not reproducible, or before a registry publication is run again for real (see the follow-up in [EXPLAIN.md](EXPLAIN.md)).

## <a id="d3"></a>📜 D3: Whether a secret exists on the host

**Chosen:** Both a missing secret and 'cannot tell' stop the release before anything starts, naming the `credential-key` · **Where:** [`src/hscaffold/module/board/release/release.py:623-642`](../../../src/hscaffold/module/board/release/release.py#L623-L642) · **Source:** plan, assumption under TKT-8

| Option | For | Against |
| --- | --- | --- |
| ✅ Both a missing secret and 'cannot tell' stop the release before anything starts, naming the `credential-key` | The most conservative reading of UC-F6-11 error flow 2. Nothing is started with a publication that may fail after the tag. | A host that cannot read secrets blocks a publication that might have worked. |
| Start on 'cannot tell' | Works on hosts with no read. | A missing secret would fail after the tag. |

**Trade-off:** availability for safety.

**Revisit when:** a host is used that cannot list secrets but publishes correctly.

## <a id="d4"></a>📜 D4: The name of the host secret

**Chosen:** The `credential-key` in upper case, every other character turned into an underscore · **Where:** [`src/hscaffold/module/board/release/publish/publish.py:112-121`](../../../src/hscaffold/module/board/release/publish/publish.py#L112-L121) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The `credential-key` in upper case, every other character turned into an underscore | GitHub, GitLab and Bitbucket accept only such names, so one rule works on all three. | Two keys that differ only in punctuation or case give one name. |
| Name the secret after the key as written | No translation to learn. | The hosts refuse names such as `pypi-token`. |

**Trade-off:** a translation the person must apply when creating the secret.

**Revisit when:** two keys of one project collide.

## <a id="d5"></a>📜 D5: Uploading the bytes

**Chosen:** One `GitHostClient.upload` in the HTTP client, limited to the scheme of the REST API and to its host or the adapter's `UPLOAD_HOSTS` · **Where:** [`src/hscaffold/extension/adapter/http/git.py:139-174`](../../../src/hscaffold/extension/adapter/http/git.py#L139-L174), [`src/hscaffold/extension/adapter/git/github/client/client.py:111-137`](../../../src/hscaffold/extension/adapter/git/github/client/client.py#L111-L137) · **Source:** plan (K23, K24)

| Option | For | Against |
| --- | --- | --- |
| ✅ One `GitHostClient.upload` in the HTTP client, limited to the scheme of the REST API and to its host or the adapter's `UPLOAD_HOSTS` | The token cannot go to an address the host answers with that is not trusted, and one code path serves three hosts. GitHub's enterprise token never goes to the public upload host. | A host that serves uploads from another domain is refused until it is listed. |
| Let each adapter send the request itself | Each host's quirks stay local. | Three copies of the token and address checks, against AGENT.md on similar logic written once. |
| Change the shared HTTP client | One upload for every client. | Held by another open ticket (T9.24), so the plan left it unchanged. |

**Trade-off:** strictness that may refuse a legitimate host.

**Revisit when:** a supported host uploads from a domain not listed.

## <a id="d6"></a>📜 D6: Already published: where the engine looks

**Chosen:** Only folder addresses (a path or `file://`) are read; for an http(s) index or registry the pack's publish command runs and its refusal is a failed publication · **Where:** [`src/hscaffold/module/board/release/publish/index/folder/folder.py:69-107`](../../../src/hscaffold/module/board/release/publish/index/folder/folder.py#L69-L107), [`src/hscaffold/module/board/release/publish/run/run.py:152-178`](../../../src/hscaffold/module/board/release/publish/run/run.py#L152-L178) · **Source:** plan (K29)

| Option | For | Against |
| --- | --- | --- |
| ✅ Only folder addresses (a path or `file://`) are read; for an http(s) index or registry the pack's publish command runs and its refusal is a failed publication | No remote protocol per index to write, and nothing is overwritten by the engine where it can tell. | `SKIP` and `REFUSE` do not apply to PyPI or a container registry, so AC11 holds only for folders. |
| Read the remote checksum per index type | AC11 holds everywhere. | Each index and registry has its own protocol; none was in scope. |

**Trade-off:** a registry can be overwritten on a run again.

**Revisit when:** a real registry publication is used (see the follow-ups).

## <a id="d7"></a>📜 D7: A publication with no built record

**Chosen:** Refuse with `SEReleasePublicationRefused` and set the decision to `REFUSE` · **Where:** [`src/hscaffold/module/board/release/publish/run/run.py:229-236`](../../../src/hscaffold/module/board/release/publish/run/run.py#L229-L236) · **Source:** fix of round 1 (K30, K31, K11, K12)

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse with `SEReleasePublicationRefused` and set the decision to `REFUSE` | Keeps the security budget of no artefact without a checksum; the exception files were outside the task. | The exception's docstring speaks only of another checksum, so it is now slightly narrow. |
| A new exception | A precise message type. | The exception files were not in the task's list. |
| `SEReleasePublicationFailed` | Already exists. | Nothing failed to run: the publication is refused. |

**Trade-off:** a slightly narrow docstring.

**Revisit when:** the exception is next edited.

## <a id="d8"></a>📜 D8: The image artefact's file

**Chosen:** Save the image with `docker image save` inside the gather, whether or not the steps run here · **Where:** [`src/hscaffold/module/board/release/build/build.py:207-210`](../../../src/hscaffold/module/board/release/build/build.py#L207-L210) · **Source:** fix of round 1 (K30, K31, K11, K12)

| Option | For | Against |
| --- | --- | --- |
| ✅ Save the image with `docker image save` inside the gather, whether or not the steps run here | Every image has a file, a record and a SHA-256, with no change to templates or build steps, and the local and host paths are the same. | The image is saved again on each gather in the job, which costs time and disk for large images, and the tar is attached to the host's release. |
| A save step rendered into the workflow | Saved once. | The local path would need its own save, and it changes files outside the task. |

**Trade-off:** disk and time for one code path.

**Revisit when:** images are large enough for the repeated save to matter.

## <a id="d9"></a>📜 D9: Binaries and archives

**Chosen:** Attached to the host's release only, even when they name a `publish-to` · **Where:** [`src/hscaffold/module/board/release/publish/publish.py:85-86`](../../../src/hscaffold/module/board/release/publish/publish.py#L85-L86) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Attached to the host's release only, even when they name a `publish-to` | REQ-T02-07 gives them no publish command. | A `publish-to` on them is silently ignored by the publish steps. |
| Refuse a `publish-to` on them | The person learns at once. | A change to the configuration model that the ticket did not plan. |

**Trade-off:** a silent setting.

**Revisit when:** REQ-T02-07 gains a publish command for them.

## <a id="d10"></a>📜 D10: Rendering the release job

**Chosen:** A separate `release/` job part per host, used only when artefacts are declared · **Where:** [`src/hscaffold/module/setup/generation/pipeline/render.py:343-349`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L343-L349), [`src/hscaffold/module/setup/generation/pipeline/release/release.py:141-184`](../../../src/hscaffold/module/setup/generation/pipeline/release/release.py#L141-L184) · **Source:** plan (K36)

| Option | For | Against |
| --- | --- | --- |
| ✅ A separate `release/` job part per host, used only when artefacts are declared | A project with no artefact renders byte for byte what it rendered before (AC14, D47), checked by a recorded output. | The new jobs repeat much of the existing `release.yml` for each host. |
| Add placeholders to the existing `release.yml` | One job per host to maintain. | Any change risks the bytes of projects without artefacts. |

**Trade-off:** duplicated templates.

**Revisit when:** the two jobs drift and a fix has to be made twice.

## <a id="d11"></a>📜 D11: Version and build steps in the rendered job

**Chosen:** Render them with a sentinel version, then replace it by `${VERSION}` · **Where:** [`src/hscaffold/module/setup/generation/pipeline/release/release.py:86-112`](../../../src/hscaffold/module/setup/generation/pipeline/release/release.py#L86-L112) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Render them with a sentinel version, then replace it by `${VERSION}` | Reuses the engine's existing step generation, which takes a real version. | A value that contains the sentinel would be replaced too. |
| Teach the step generation to emit a variable | No replacement pass. | The version is validated as `x.y.z` in the steps, so they cannot take a variable. |

**Trade-off:** a text replacement.

**Revisit when:** a pack's command can contain the sentinel.

## <a id="d12"></a>📜 D12: How the host job is told what to do

**Chosen:** The tag and one environment variable, `HSCAFFOLD_RELEASE_ARTEFACT`; no new command option · **Where:** [`src/hscaffold/module/board/release/release.py:589-591`](../../../src/hscaffold/module/board/release/release.py#L589-L591), [`src/hscaffold/module/board/release/job/job.py:116-124`](../../../src/hscaffold/module/board/release/job/job.py#L116-L124) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The tag and one environment variable, `HSCAFFOLD_RELEASE_ARTEFACT`; no new command option | The command's README was held by T9.54, so an option would have made the ticket wait for it. | The behaviour of `--local` depends on state that the command line does not show. |
| A new option per job step | Explicit on the command line. | Would make the ticket wait for T9.54. |

**Trade-off:** implicit behaviour.

**Revisit when:** the command surface is next changed.

## <a id="d13"></a>📜 D13: The states `releasing` and `failed`

**Chosen:** Printed for the run the flow follows, not read back from the host; `release --list` shows pending, reached or released · **Where:** [`src/hscaffold/module/board/release/release.py:776-783`](../../../src/hscaffold/module/board/release/release.py#L776-L783) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Printed for the run the flow follows, not read back from the host; `release --list` shows pending, reached or released | No operation of I-T03-01 lists a host's runs, and no state is stored (E-F6-03). | A listing does not show that a release is running or failed. |
| Store the state | A listing could show it. | E-F6-03 says the tool keeps no state of its own. |
| Add a run-listing operation | Read from the host. | Not in the interface, a change for another ticket. |

**Trade-off:** a poorer listing.

**Revisit when:** the interface gains a list of runs.

## <a id="d14"></a>📜 D14: When the GitLab registry settings are read

**Chosen:** In `attach`, before the per-file `try`, only when a file is to be sent; the value is cached · **Where:** [`src/hscaffold/extension/adapter/git/gitlab/release/release.py:181-189`](../../../src/hscaffold/extension/adapter/git/gitlab/release/release.py#L181-L189), [`src/hscaffold/extension/adapter/git/gitlab/release/release.py:67-95`](../../../src/hscaffold/extension/adapter/git/gitlab/release/release.py#L67-L95) · **Source:** worker decision (K42)

| Option | For | Against |
| --- | --- | --- |
| ✅ In `attach`, before the per-file `try`, only when a file is to be sent; the value is cached | A broken section reaches the caller as an error, not as a file GitLab refused. Nothing is read when every file is linked. | One extra call site. |
| Read inside `_upload_and_link` | One call site. | A configuration fault would be reported as a refused file. |
| Read in the constructor | Simple. | Reads the section when no file is sent. |

**Trade-off:** a second call.

**Revisit when:** the section gains other readers.

## <a id="d15"></a>📜 D15: Characters of the registry settings in the URL

**Chosen:** URL-quote the kind and package with `safe=''` · **Where:** [`src/hscaffold/extension/adapter/git/gitlab/release/release.py:105-108`](../../../src/hscaffold/extension/adapter/git/gitlab/release/release.py#L105-L108), [`src/hscaffold/conf/app.yaml:8604-8607`](../../../src/hscaffold/conf/app.yaml#L8604-L8607) · **Source:** worker decision (K42)

| Option | For | Against |
| --- | --- | --- |
| ✅ URL-quote the kind and package with `safe=''` | The URL for the shipped values is unchanged, and no configured character can alter the path. | A second line of defence beside the model, which already refuses a slash. |
| Insert them as written | Shorter. | Relies only on the model refusing a slash. |

**Trade-off:** a little redundancy.

**Revisit when:** the registry model changes its rules.

## <a id="d16"></a>📜 D16: GitLab's checkout on a run again

**Chosen:** Keep `git checkout -B <development>` unconditional and detach on the tag after it · **Where:** [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/release/job.yml:17-23`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/release/job.yml#L17-L23) · **Source:** fix of round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep `git checkout -B <development>` unconditional and detach on the tag after it | The local development branch that the release flow reads still exists. | One extra checkout on a run again. |
| Run one checkout or the other | One checkout. | The development branch would be missing on a run again. |

**Trade-off:** one extra checkout.

**Revisit when:** the flow no longer reads the local branch.

## <a id="d17"></a>📜 D17: The optional operations in the Git host page

**Chosen:** One sentence saying `release_assets` and `secret_exists` add no operation and do not change the interface version · **Where:** [`docs/technical/interfaces/git-host.md:84-85`](../../../docs/technical/interfaces/git-host.md#L84-L85) · **Source:** worker decision (K42)

| Option | For | Against |
| --- | --- | --- |
| ✅ One sentence saying `release_assets` and `secret_exists` add no operation and do not change the interface version | A reader sees why two methods of the signature block are absent from the Operations table. | Slightly more prose. |
| Only remove the two table rows | Shorter page. | Leaves the gap between the signature block and the table unexplained. |

**Trade-off:** length.

**Revisit when:** the two methods join `OPERATIONS`.

## <a id="d18"></a>📜 D18: How the rendered jobs are tested

**Chosen:** Run the jobs' shell commands for a tagged version with stand-in `git`, `uv`, `hscaffold`, `curl` and `gh` programs · **Where:** [`tests/extension/adapter/git/pipeline/release/test_artefact.py:58`](../../../tests/extension/adapter/git/pipeline/release/test_artefact.py#L58), [`tests/extension/adapter/git/pipeline/release/test_artefact.py:72`](../../../tests/extension/adapter/git/pipeline/release/test_artefact.py#L72), [`tests/extension/adapter/git/pipeline/release/test_artefact.py:154`](../../../tests/extension/adapter/git/pipeline/release/test_artefact.py#L154) · **Source:** fix of round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Run the jobs' shell commands for a tagged version with stand-in `git`, `uv`, `hscaffold`, `curl` and `gh` programs | Checks the real order and guards on the three hosts. | The test needs bash and reads each host's pipeline layout. |
| Assert on the rendered text only | Portable and short. | Does not prove the order or the guards at run time. |

**Trade-off:** a dependency on bash.

**Revisit when:** CI runs on a system without bash.

## <a id="d19"></a>📜 D19: How the publication flow test builds its files

**Chosen:** Build only through the pack's version and build steps, and drop the files before the run again, as a new runner would · **Where:** [`tests/module/board/release/release/artefact/test_publication.py:38`](../../../tests/module/board/release/release/artefact/test_publication.py#L38) · **Source:** fix of round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Build only through the pack's version and build steps, and drop the files before the run again, as a new runner would | It would have caught the missing files on a fresh runner. | The test replays the job's steps itself, since the engine does not build after the tag. |
| Keep the files that `pack.prebuild` left | Simpler test. | Hides the failure that round 1 found. |

**Trade-off:** a test that mirrors the job.

**Revisit when:** the engine builds after the tag itself.

## 🧐 Assumptions behind the choices

- A run again after the tag rebuilds the artefacts on the checked-out tag instead of downloading them; a rebuilt file with other bytes is refused at a folder index, and the registry case is a follow-up: supports [D2](#d2) and [D6](#d6).
- The workflow's build step built `<image>:<version>` on the same runner that saves it, which holds on all three hosts: supports [D8](#d8).
