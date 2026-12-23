# 🎫 T6.16: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- With the key false or absent, the rendered files and a re-written configuration stay as before ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), NFR-MAINT-10 in [maintainability](../../specs/05-non-functional/maintainability.md)).
- One run per merge, not one per pull request ([D42](../../specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), [REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)).
- Nothing is forced, and the long-lived branches change only through pull requests ([BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)).
- The job passes its host's schema and holds no secret (acceptance criterion 4 of [TICKET.md](TICKET.md)).
- An adapter's templates live below the `conf` folder ([D56](../../specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)).
- A host differs only by its templates: the renderer has no branch on a host's name ([`src/hscaffold/module/setup/generation/pipeline/render.py:46`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L46)).
- At most five Python files per folder, one class per file, no `unittest.mock` ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the job lives | In the host's existing CI file | A separate workflow file | The CI file grows |
| [📜 D2](#d2) | How a branch is rebased | The host's own rebase | `git rebase` and push in the job | Bound to each host's API |
| [📜 D3](#d3) | Where the templates live | Below `conf/templates/` | The roadmap row's folders | Differs from the roadmap row |
| [📜 D4](#d4) | A host that cannot rebase | Warning and `rebase_lack()` | Show it in init, upgrade and doctor | Only a log line for the person today |
| [📜 D5](#d5) | Credential | Host secret `REBASE_TOKEN`, least permissions | The default token only | GitLab needs a variable set by the person |
| [📜 D6](#d6) | Values the key accepts | Boolean or nothing | Lenient conversion | `"yes"` is refused |
| [📜 D7](#d7) | A false key in a dump | Left out | Always written | A second job for one serializer |
| [📜 D8](#d8) | An error on one pull request | Warn and go on | Stop the job | A green run can hide a failure |
| [📜 D9](#d9) | GitHub state `UNKNOWN` | Rebased like mergeable | Skip it | A conflict is found by the refusal |
| [📜 D10](#d10) | GitLab script language | Python standard library | `curl` and `jq` | A Python image for the job |
| [📜 D11](#d11) | Place of the new field | Last in the model | Beside `automerge_label` | Away from the other merge setting |
| [📜 D12](#d12) | How the job is appended | After the release job is computed | A template placeholder | The statement order matters |
| [📜 D13](#d13) | How the lack reads the host name | Ask the lookup again | Change `_files` | Adapter built twice on a lack |
| [📜 D14](#d14) | Name of a host with no display name | `DISPLAY_NAME or ID` | Set a display name on plain Git | Plain Git shows as `plain` |
| [📜 D15](#d15) | Interview and configuration page | Not changed | Add the key to both | The key is found in the READMEs only |
| [📜 D16](#d16) | GitHub loop input | File descriptor 3 | A pipe | Less common shell |
| [📜 D17](#d17) | Comment code | A shell function | Two copies | A function inside a `run` block |
| [📜 D18](#d18) | GitHub list size | `--limit 1000` | Paginate | Pull requests past 1000 are not handled |
| [📜 D19](#d19) | GitLab paging | List all, then rebase | Rebase page by page | Ids held in memory |
| [📜 D20](#d20) | Dictionaries in the template | `dict(...)` calls | Literals | Less idiomatic |
| [📜 D21](#d21) | Retry of the GitLab template task | Restore the first patch | Rewrite | None found |
| [📜 D22](#d22) | Tests of the key | Extend two tests, add named ones | Six model tests only | A longer file |
| [📜 D23](#d23) | Parsed jobs in tests | One helper per host shape | Repeat the lookup | One more helper |
| [📜 D24](#d24) | Typing parsed YAML in tests | `TypeAdapter` in `job_of` | `typing.cast` | A few more lines |
| [📜 D25](#d25) | Proof of exactly one job | Count header lines too | Parse only | Depends on indentation |
| [📜 D26](#d26) | Drift test edit | Comment on a rebase line | Append at the end | Relies on the line after the header |
| [📜 D27](#d27) | Scope of the secret check | Prefixes everywhere, `oauth2:` in the job | All in the job | `oauth2:` elsewhere not caught |
| [📜 D28](#d28) | Stand-in `gh` | Source in a `ClassVar` | A separate script | Script not linted |
| [📜 D29](#d29) | Stand-in pull requests | Dictionaries | A model | Looser typing |
| [📜 D30](#d30) | GitHub test environment | From the rendered job | Hand-written | A new expression fails the test |
| [📜 D31](#d31) | GitLab test environment | Minimal | Inherit the machine's | Fixed tool folders |
| [📜 D32](#d32) | Stand-in merge requests | Dictionaries, paged | A data class | A misspelt key takes its default |
| [📜 D33](#d33) | Stand-in diverged count | Only when asked | Always | Stricter stand-in |
| [📜 D34](#d34) | Typing the GitLab job in its run test | `isinstance` and `str` | `typing.cast` | `str` accepts a non-string |
| [📜 D35](#d35) | README row order | Beside related rows | Append | None |
| [📜 D36](#d36) | README class diagram | The new field only | All fields | Other fields undrawn |
| [📜 D37](#d37) | README requirement | A link | ID alone | A long relative path |
| [📜 D38](#d38) | Setup and conf READMEs | New subsections | Method table only | Some repetition |
| [📜 D39](#d39) | Setup README diagram | A small new flowchart | Extend one | One more diagram |
| [📜 D40](#d40) | Technical adapter pages | A paragraph in the CI section | A new section | Less findable |
| [📜 D41](#d41) | Link style on those pages | Each page's own | One style | Two styles |
| [📜 D42](#d42) | Adapter READMEs | A section for GitHub and GitLab | Reword the gap lists | One more section each |

## <a id="d1"></a>📜 D1: Where the rebase job lives

**Chosen:** one `rebase` job in the host's existing CI file · **Where:** [`src/hscaffold/module/setup/generation/pipeline/render.py:407`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L407) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A job in the CI file | GitLab runs one root pipeline file; both hosts work alike, so no branch on a host; the manifest and drift check already cover the file | The CI file grows |
| A separate workflow file | A GitHub workflow of its own would be easy to read apart | GitLab would differ, and the renderer would need to know which host it is |

**Trade-off:** "no such workflow exists" is read as "no rebase job is rendered".

**Revisit when:** a host needs a trigger that the CI file cannot express.

## <a id="d2"></a>📜 D2: How a branch is rebased

**Chosen:** the host's own server-side rebase · **Where:** [`src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml:32`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml#L32) and [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml:55`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml#L55) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Host rebase (`gh pr update-branch --rebase`, GitLab `PUT .../rebase`) | No checkout and no push; nothing can be forced by the job | Depends on each host's command or API |
| `git rebase` then push in the job | Same code on any host | Needs a forced push, against the ticket's "nothing is forced" |

**Trade-off:** a conflict cannot be resolved by the job, a person does it.

**Revisit when:** a host offers no server-side rebase but must be supported.

## <a id="d3"></a>📜 D3: Where the templates live

**Chosen:** a rebase part beside the release part of each host, below `conf/templates/` · **Where:** [`src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml:1`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml#L1) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Below `conf/templates/` | D56 and the repository layout | Differs from the folder the roadmap row names |
| `templates/rebases/` below each adapter's code | Named by the roadmap row | The data placement rule refuses it, and the folder name is plural |

**Trade-off:** the roadmap row and the code disagree on the path.

**Revisit when:** D56 changes.

## <a id="d4"></a>📜 D4: A host that cannot rebase

**Chosen:** the lack is decided by the absence of the rebase part, logged as a warning and returned by `rebase_lack()` · **Where:** [`src/hscaffold/module/setup/generation/pipeline/render.py:435`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L435) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Warning and `rebase_lack()` | No branch on a host's name; no change to outputs the specifications do not describe | Nothing calls `rebase_lack()` yet |
| Show it in init, upgrade or doctor | The person would see it | The specifications do not say where the lack is shown |

**Trade-off:** criterion 6 is met thinly; the reviewer filed it as a follow-up.

**Revisit when:** a ticket decides where setup shows degradations of the pipeline.

## <a id="d5"></a>📜 D5: Which credential the job uses

**Chosen:** `REBASE_TOKEN`, falling back to `GITHUB_TOKEN` on GitHub, with `contents: write` and `pull-requests: write` at job level · **Where:** [`src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml:8-12`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml#L8-L12) and [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml:20`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml#L20) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Named secret with fallback | Works with no setup on GitHub; a project that needs checks to re-run sets `REBASE_TOKEN` | A branch updated with `GITHUB_TOKEN` starts no new checks |
| `GITHUB_TOKEN` or the job token only | Nothing to set | The GitLab job token cannot rebase |

**Trade-off:** GitLab needs a CI/CD variable set by the person.

**Revisit when:** a host's default token can rebase and start checks.

## <a id="d6"></a>📜 D6: Which values the key accepts

**Chosen:** a boolean, or nothing for false · **Where:** [`src/hscaffold/model/core/config/git/config.py:253-260`](../../../src/hscaffold/model/core/config/git/config.py#L253-L260) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Strict boolean | Explicit validator and exception, as [`AGENT.md`](../../../AGENT.md) asks of a model | `"yes"` and `1` are refused |
| Pydantic's lenient conversion | Accepts more spellings | A string could switch on a job that writes to branches |

**Trade-off:** the person writes `true` or `false`.

**Revisit when:** the configuration accepts other spellings for booleans as a whole.

## <a id="d7"></a>📜 D7: A false key in a dump

**Chosen:** the existing wrap serializer also removes both spellings of the key when false, and keeps its name · **Where:** [`src/hscaffold/model/core/config/git/config.py:295-297`](../../../src/hscaffold/model/core/config/git/config.py#L295-L297) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Extend the serializer | An existing configuration is written back unchanged; Pydantic allows only one wrap model serializer | The method name mentions only the pipeline |
| A second serializer | Separate names | Not possible |
| `exclude_defaults` at each call | No model change | Every caller must remember it |

**Trade-off:** a misleading method name, filed as a follow-up.

**Revisit when:** the interface of the model may change.

## <a id="d8"></a>📜 D8: An error on one pull request

**Chosen:** log a warning and handle the next one; only a failed list call fails the job · **Where:** [`src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml:28-29`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml#L28-L29) and [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml:73-77`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml#L73-L77) · **Source:** K07, K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Warn and go on | One failure does not leave the others unhandled | The run stays green, so it shows only in the job log |
| Stop on the first error | A red run is noticed | Later pull requests are not rebased |
| Comment on the pull request | Visible to its author | Would claim a conflict nobody saw |

**Trade-off:** visibility for completeness.

**Revisit when:** people miss failures in the log.

## <a id="d9"></a>📜 D9: GitHub's `UNKNOWN` mergeable state

**Chosen:** treated like `MERGEABLE` · **Where:** [`src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml:26`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml#L26) · **Source:** reviewer, assumption of K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Try the rebase | A real conflict fails the update and is commented on; nothing is forced | One call that may be refused |
| Skip it | No refused call | The pull request would stay behind until the next merge |

**Trade-off:** a conflict is found late, by the refusal.

**Revisit when:** refusals for `UNKNOWN` cause wrong comments.

## <a id="d10"></a>📜 D10: Language of the GitLab job

**Chosen:** a Python standard library script on `python:3.13-slim` · **Where:** [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml:3`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml#L3) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Python | Needs no `jq` or `curl`; the tests run it against a local server | A script of some length inside YAML, not linted |
| `curl` and `jq` in shell | Closer to the GitHub job | Both tools must be installed |

**Trade-off:** readability of an embedded script.

**Revisit when:** the script grows enough to need its own file.

## <a id="d11"></a>📜 D11: Place of the new field

**Chosen:** last, after `pipeline` · **Where:** [`src/hscaffold/model/core/config/git/config.py:73`](../../../src/hscaffold/model/core/config/git/config.py#L73) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Last | Existing fields keep their order, so existing dumps are unaffected | Sits away from `automerge_label` |
| Beside `automerge_label` | Groups the merge settings | Moves the order of existing fields |

**Trade-off:** grouping for stability.

**Revisit when:** the section is reorganised for another reason.

## <a id="d12"></a>📜 D12: How the job is appended

**Chosen:** compute the release job, then append a non-empty rebase job to the jobs list · **Where:** [`src/hscaffold/module/setup/generation/pipeline/render.py:406-409`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L406-L409) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Append after the release | The release never waits; no template changes | Swapping the two statements makes the release wait, and then be skipped on a manual start |
| Join it to the jobs string | No list change | Extra string handling |
| Its own placeholder | Order independent | Every pipeline template changes |

**Trade-off:** order matters; a test checks that the release does not need `rebase`.

**Revisit when:** more jobs must stay out of the release's `needs`.

## <a id="d13"></a>📜 D13: How the lack reads the host's name

**Chosen:** ask the lookup for the adapter again, only when there is a lack · **Where:** [`src/hscaffold/module/setup/generation/pipeline/render.py:438`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L438) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Ask again | `_files` and its callers are unchanged | The adapter is built twice on that path |
| `_files` returns the adapter, or a fourth item | One lookup | Changes every caller |

**Trade-off:** a second construction on a rare path.

**Revisit when:** building an adapter becomes costly.

## <a id="d14"></a>📜 D14: Name of a host with no display name

**Chosen:** `DISPLAY_NAME or ID` · **Where:** [`src/hscaffold/module/setup/generation/pipeline/render.py:439`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L439) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Fall back to the id | A complete sentence with no branch on a host | Plain Git reads as `plain` |
| `DISPLAY_NAME` only | Simpler | Empty for plain Git |
| Set a display name on plain Git | A readable name | A file outside the task |

**Trade-off:** wording for scope.

**Revisit when:** plain Git gets a display name.

## <a id="d15"></a>📜 D15: Setup interview and configuration page

**Chosen:** the key is added to neither the interview of [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) nor [`docs/technical/configuration.md`](../../../docs/technical/configuration.md) · **Where:** [`src/hscaffold/model/core/config/README.md:203`](../../../src/hscaffold/model/core/config/README.md#L203) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave both | The ticket does not ask; both files were held by T5.15 | The key is documented in folder READMEs and adapter pages only |
| Add it to both | Easier to find | Touches another ticket's files |

**Trade-off:** discoverability.

**Revisit when:** a ticket asks the setup to offer the key.

## <a id="d16"></a>📜 D16: Input of the GitHub loop

**Chosen:** capture the list, then read it on file descriptor 3 · **Where:** [`src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml:24-35`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml#L24-L35) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Descriptor 3 | A `gh` call in the loop cannot consume the lines; a failing list exits non-zero under `-e` | Less common |
| Read from standard input | Familiar | A call in the loop could consume lines |
| Pipe into the loop | Short | Hides a failing list call |

**Trade-off:** an unusual idiom for safety.

**Revisit when:** the job is rewritten in another language.

## <a id="d17"></a>📜 D17: Where the comment is written

**Chosen:** one shell function, `report` · **Where:** [`src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml:20-23`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml#L20-L23) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ A function | One place for the text | A function inside a `run` block |
| Two calls | Flat script | The text twice |

**Trade-off:** none of weight.

**Revisit when:** conflict and refusal need different texts.

## <a id="d18"></a>📜 D18: Size of the GitHub list

**Chosen:** `--limit 1000`, one call · **Where:** [`src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml:19`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml#L19) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ A fixed high limit | One command | Pull requests past the limit are left out, with no warning |
| Paginate, as the GitLab job does | No limit | More shell |

**Trade-off:** open point: no reason for the value 1000 was recorded.

**Revisit when:** a project can have more open pull requests than that.

## <a id="d19"></a>📜 D19: GitLab paging

**Chosen:** collect every id, then rebase · **Where:** [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml:63-71`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml#L63-L71) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ List first | Pages cannot shift under the loop; only a list failure fails the job | Ids held in memory |
| Rebase page by page | Less memory | The listing can move while it is read |

**Trade-off:** memory for a small list of numbers.

**Revisit when:** not expected.

## <a id="d20"></a>📜 D20: Dictionaries in the GitLab template

**Chosen:** `dict(...)` calls · **Where:** [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml:25`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml#L25) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `dict(...)` | No doubled brace that the template renderer would read as a placeholder | Less idiomatic |
| Literals with single braces | Usual Python | A nested literal could produce a doubled brace |

**Trade-off:** style for a safe render.

**Revisit when:** the renderer changes its placeholder syntax.

## <a id="d21"></a>📜 D21: Retry of the GitLab template task

**Chosen:** restore the first attempt's pending patch, check it and hand it off again · **Where:** [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml:1`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml#L1) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Restore | The work already met the brief; the assertion reported as failing now passes with no change | The cause of the first failure is not recorded |
| Rewrite from the brief | A fresh reading | Repeats work |

**Trade-off:** open point: why the assertion failed the first time.

**Revisit when:** the failure appears again.

## <a id="d22"></a>📜 D22: Tests of the key

**Chosen:** extend `test_defaults` and `test_none_becomes_the_default`, add sentence-named tests · **Where:** [`tests/model/core/config/git/test_config.py:256`](../../../tests/model/core/config/git/test_config.py#L256) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate tests | Each failure names one behaviour; other keys' tests unchanged | A longer file |
| Fold all into the six model tests | Shorter | Failures less precise |

**Trade-off:** length.

**Revisit when:** the file needs splitting.

## <a id="d23"></a>📜 D23: Finding jobs in the tests

**Chosen:** a second helper, `jobs_of` · **Where:** [`tests/extension/adapter/git/rebase/helpers.py:33`](../../../tests/extension/adapter/git/rebase/helpers.py#L33) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper | The GitHub and GitLab shape is written once | One function more than the brief names |
| Repeat in three test files | No helper | The same branch three times |

**Trade-off:** none of weight.

**Revisit when:** a host with another shape is added.

## <a id="d24"></a>📜 D24: Typing parsed YAML in the shared helper

**Chosen:** Pydantic `TypeAdapter`, through `job_of` · **Where:** [`tests/extension/adapter/git/rebase/helpers.py:39-41`](../../../tests/extension/adapter/git/rebase/helpers.py#L39-L41) · **Source:** K02, the last of two attempts (an earlier `mapping_of` helper is not in the diff)

| Option | For | Against |
| --- | --- | --- |
| ✅ `TypeAdapter` | A wrong shape fails with a clear error; `jobs_of` is unchanged for other callers | A few more lines |
| `typing.cast` or `type: ignore` | Short | Checks nothing at run time |
| `isinstance` asserts or models | Explicit | Repetitive; model files have no room in a folder at its five-file limit |

**Trade-off:** length for checked types.

**Revisit when:** the jobs need a model.

## <a id="d25"></a>📜 D25: Proving there is exactly one job

**Chosen:** count the header lines in the text, besides parsing · **Where:** [`tests/extension/adapter/git/rebase/test_render.py:41`](../../../tests/extension/adapter/git/rebase/test_render.py#L41) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Count and parse | `yaml.safe_load` silently merges duplicate keys | Depends on the job's indentation |
| Parse only | Layout independent | A job rendered twice would pass |

**Trade-off:** brittleness for a real check.

**Revisit when:** the templates change indentation.

## <a id="d26"></a>📜 D26: The hand edit of the drift test

**Chosen:** add a comment to the line after the rebase header · **Where:** [`tests/extension/adapter/git/rebase/test_manifest.py:48`](../../../tests/extension/adapter/git/rebase/test_manifest.py#L48) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Comment in the job | Edits the job itself without depending on its values | Relies on a line after the header |
| Append at the end of the file, as the pipeline manifest test does | Matches the existing test | May not touch the job |
| Change a value | Realistic | Depends on what the template writes |

**Trade-off:** none of weight.

**Revisit when:** not expected.

## <a id="d27"></a>📜 D27: Scope of the secret check

**Chosen:** token prefixes in the whole pipeline, `oauth2:` in the rebase job only · **Where:** [`tests/extension/adapter/git/rebase/test_syntax.py:34-37`](../../../tests/extension/adapter/git/rebase/test_syntax.py#L34-L37) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Split scope | Keeps a whole-file guard; the release job's variable reference is not a secret | A literal `oauth2:` credential elsewhere is not caught here |
| All four in the job only | Simple | Weaker guard |
| Allow `oauth2:` only before a variable | Whole-file guard | A more complex pattern |

**Trade-off:** a narrow gap outside this ticket's job.

**Revisit when:** a pipeline secret check covers all jobs.

## <a id="d28"></a>📜 D28: The stand-in `gh`

**Chosen:** its Python source as a `ClassVar` string, written with a `sys.executable` shebang · **Where:** [`tests/extension/adapter/git/rebase/run/stand_in_gh.py:19`](../../../tests/extension/adapter/git/rebase/run/stand_in_gh.py#L19) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ String in the class | One class per file, the pattern the existing headless run test follows | The script is not linted |
| A separate script copied into the folder | Linted | One more file in a small folder |
| A bash stand-in | Short | Harder to hold state and record calls |

**Trade-off:** no linting of test-only code.

**Revisit when:** a second test needs the stand-in.

## <a id="d29"></a>📜 D29: Stand-in pull requests

**Chosen:** dictionaries built by `_pull` · **Where:** [`tests/extension/adapter/git/rebase/run/test_github.py:40`](../../../tests/extension/adapter/git/rebase/run/test_github.py#L40) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Dictionaries | No third file for a test value | Less precise typing |
| A `NamedTuple` or model | Typed | Its own file |

**Trade-off:** typing for fewer files.

**Revisit when:** the fields grow.

## <a id="d30"></a>📜 D30: Environment of the GitHub run

**Chosen:** the rendered job's `env`, replacing only values that hold a GitHub expression · **Where:** [`tests/extension/adapter/git/rebase/run/test_github.py:58`](../../../tests/extension/adapter/git/rebase/run/test_github.py#L58) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ From the job | A missing or renamed key in the template shows up in the run | An unexpected new expression raises `KeyError` |
| Hand-written | Simple | Would not notice a template change |

**Trade-off:** the test must follow new expressions.

**Revisit when:** the job gains another secret.

## <a id="d31"></a>📜 D31: Environment of the GitLab run

**Chosen:** only the job's variables, the CI variables and a fixed `PATH` · **Where:** [`tests/extension/adapter/git/rebase/run/test_gitlab.py:61-67`](../../../tests/extension/adapter/git/rebase/run/test_gitlab.py#L61-L67) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Minimal environment | Proxy or token variables of the machine cannot affect the run | A tool outside `/usr/bin` and `/bin` is not found |
| Inherit and prepend | Works on unusual machines | Results depend on the machine |

**Trade-off:** portability for isolation.

**Revisit when:** the tests run where tools live elsewhere.

## <a id="d32"></a>📜 D32: Stand-in merge requests and pages

**Chosen:** dictionaries with defaults, paged by `per_page` and `page` · **Where:** [`tests/extension/adapter/git/rebase/run/stand_in_gitlab.py:35-39`](../../../tests/extension/adapter/git/rebase/run/stand_in_gitlab.py#L35-L39) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Paged dictionaries | Short tests; the script's paging meets a real answer shape | A misspelt key silently takes its default |
| A data class per merge request | Typed | One more file |
| The whole list whatever the page | Simpler | A paging mistake would pass |

**Trade-off:** typing for brevity.

**Revisit when:** the stand-in gets more fields.

## <a id="d33"></a>📜 D33: When the stand-in gives the diverged count

**Chosen:** only when the query asks for it · **Where:** [`tests/extension/adapter/git/rebase/run/stand_in_gitlab.py:50`](../../../tests/extension/adapter/git/rebase/run/stand_in_gitlab.py#L50) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Only when asked | A script that forgets the parameter fails, as against GitLab | A stricter stand-in |
| Always | Simpler | Hides a missing parameter |

**Trade-off:** none of weight.

**Revisit when:** not expected.

## <a id="d34"></a>📜 D34: Typing the job in the GitLab run test

**Chosen:** `isinstance` asserts, then `str` on script lines and variable values · **Where:** [`tests/extension/adapter/git/rebase/run/test_gitlab.py:50-62`](../../../tests/extension/adapter/git/rebase/run/test_gitlab.py#L50-L62) · **Source:** K04 (an earlier `TypeAdapter` attempt is not in the diff)

| Option | For | Against |
| --- | --- | --- |
| ✅ Asserts and `str` | Checks the shape at run time | `str` accepts a non-string line or value |
| `typing.cast` | Short | Checks nothing |
| `TypeAdapter`, as [`tests/extension/adapter/git/rebase/helpers.py:41`](../../../tests/extension/adapter/git/rebase/helpers.py#L41) does | Refuses non-strings | The reason it was dropped here is not recorded (open point) |
| A model or `TypedDict` | Precise | More code |

**Trade-off:** a slightly loose check, and two styles in one test folder.

**Revisit when:** the tests of the folder are tidied.

## <a id="d35"></a>📜 D35: Rows in the configuration README

**Chosen:** the key after `automerge-label`, the exception between its neighbours by name · **Where:** [`src/hscaffold/model/core/config/README.md:203`](../../../src/hscaffold/model/core/config/README.md#L203) and [`src/hscaffold/model/core/config/README.md:610`](../../../src/hscaffold/model/core/config/README.md#L610) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Beside related rows | Follows the order of the lists | None of weight |
| Append, or re-sort the table | Mechanical | Breaks the order, or moves unrelated rows |

**Trade-off:** none.

**Revisit when:** not expected.

## <a id="d36"></a>📜 D36: The class diagram of the configuration README

**Chosen:** a `GitConfig` body with the new field only · **Where:** [`src/hscaffold/model/core/config/README.md:406-408`](../../../src/hscaffold/model/core/config/README.md#L406-L408) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ One field | Keeps the diagram small, as the brief asks | Other fields stay undrawn |
| Every field | Complete | A larger diagram |
| Prose only | No change | The diagram says nothing of the key |

**Trade-off:** completeness.

**Revisit when:** the diagram is redrawn.

## <a id="d37"></a>📜 D37: Citing the requirement in that README

**Chosen:** a relative link with the ID as its text · **Where:** [`src/hscaffold/model/core/config/README.md:203`](../../../src/hscaffold/model/core/config/README.md#L203) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Link | Can be checked, and the ID is still written | A long path |
| ID only | Short | Not clickable |

**Trade-off:** none of weight.

**Revisit when:** not expected.

## <a id="d38"></a>📜 D38: Documenting the job in the setup and conf READMEs

**Chosen:** a subsection in each · **Where:** [`src/hscaffold/module/setup/README.md:677`](../../../src/hscaffold/module/setup/README.md#L677) and [`src/hscaffold/conf/README.md:311`](../../../src/hscaffold/conf/README.md#L311) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Subsections | A reader of either folder finds the mechanism | Repeats some of the release job prose |
| Method table only | Short | No explanation |
| A page under `docs/technical` | One place | Away from the folders |

**Trade-off:** repetition.

**Revisit when:** more pipeline parts make one page worthwhile.

## <a id="d39"></a>📜 D39: Diagrams of the setup README

**Chosen:** add `rebase_lack` to the class diagram and draw a small flowchart · **Where:** [`src/hscaffold/module/setup/README.md:470`](../../../src/hscaffold/module/setup/README.md#L470) and [`src/hscaffold/module/setup/README.md:696-703`](../../../src/hscaffold/module/setup/README.md#L696-L703) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ New flowchart | Shows the three outcomes clearly | One more diagram in a long README |
| Extend the release flowchart | No new diagram | Mixes two mechanisms |
| No diagram | The brief asks only for the method table | The outcomes are prose only |

**Trade-off:** length.

**Revisit when:** the README is split.

## <a id="d40"></a>📜 D40: The technical adapter pages

**Chosen:** a paragraph inside the CI section, and the rebase removed from the missing list · **Where:** [`docs/technical/adapters/github.md:62-72`](../../../docs/technical/adapters/github.md#L62-L72) and [`docs/technical/adapters/gitlab.md:77-86`](../../../docs/technical/adapters/gitlab.md#L77-L86) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Paragraph | Keeps the page's structure | Less findable than a heading |
| A new section | Findable | A heading the adapter index does not list |
| Keep the list and only add | Less editing | The list would be wrong |

**Trade-off:** findability.

**Revisit when:** the CI section grows too long.

## <a id="d41"></a>📜 D41: Link style on the technical pages

**Chosen:** absolute GitHub URLs on the GitHub page, relative paths on the GitLab page, as each already does · **Where:** [`docs/technical/adapters/github.md:69-71`](../../../docs/technical/adapters/github.md#L69-L71) and [`docs/technical/adapters/gitlab.md:83-85`](../../../docs/technical/adapters/gitlab.md#L83-L85) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Each page's style | Matches the existing convention | Two styles across two pages |
| Relative on both | One style | Inconsistent within the GitHub page |
| IDs without links | Short | Not clickable |

**Trade-off:** consistency across pages.

**Revisit when:** the two pages adopt one style.

## <a id="d42"></a>📜 D42: The adapter READMEs

**Chosen:** a level 2 section on GitHub and GitLab, a bullet for the gap on Bitbucket · **Where:** [`src/hscaffold/extension/adapter/git/github/README.md:278`](../../../src/hscaffold/extension/adapter/git/github/README.md#L278), [`src/hscaffold/extension/adapter/git/gitlab/README.md:176`](../../../src/hscaffold/extension/adapter/git/gitlab/README.md#L176) and [`src/hscaffold/extension/adapter/git/bitbucket/README.md:233`](../../../src/hscaffold/extension/adapter/git/bitbucket/README.md#L233) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Own section | The new job is findable; Bitbucket has none, so a bullet is enough | One more section in two READMEs |
| Reword the gap lists only | Less change | Hides a delivered feature |
| A bullet in the pipeline section | Compact | Easy to miss |

**Trade-off:** shape of the READMEs.

**Revisit when:** Bitbucket gets a rebase job.

## 🧐 Assumptions behind the choices

- Bitbucket is treated as a host that cannot rebase, and plain Git has no pipeline: supports [D4](#d4).
- The specifications fix neither the way to rebase nor the credential: supports [D2](#d2) and [D5](#d5).
- A failed compare, comment or note, or an error on one merge request, is a warning and the run moves on: supports [D8](#d8).
- An `UNKNOWN` mergeable state is rebased: supports [D9](#d9).
- The display name of the adapter, or its id, names the host: supports [D14](#d14).
- `oauth2:` is checked only inside the rebase job: supports [D27](#d27).
- The stand-ins are stricter than the real hosts: supports [D28](#d28) and [D33](#d33).
