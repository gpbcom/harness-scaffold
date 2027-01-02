# 🎫 T9.76: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- With no `git.test-shards`, or 1, a rendered pipeline is byte for byte today's (acceptance criterion 1 of [TICKET.md](TICKET.md), [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- Every test runs in exactly one shard, a check names the others, and the automerge gate waits for every shard and the check ([REQ-T03-10](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md)).
- A pack that cannot split stays one job and the engine says so (the same requirement, and [REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
- A host differs only by its templates: the renderer has no branch on a host's name ([`src/hscaffold/module/setup/generation/pipeline/render.py:52`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L52)).
- One class per file, five Python files per folder, no `Any` in annotations ([AGENT.md](../../../AGENT.md)).
- Only one Pydantic model serialiser takes effect on a model, and the interface of the plan names the existing one ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How a pack is known to split | Runner parts in the host's templates | A declaration on the pack | Only the first matching argument names the runner |
| [📜 D2](#d2) | How the suite is shared out | Sorted ids, every N-th | Not recorded | No balancing by duration |
| [📜 D3](#d3) | Where the programs live | Inline standard-library Python in each host's parts | Rely on the engine in the project's CI | The same text three times |
| [📜 D4](#d4) | A collection that fails | A test id that cannot run | Check the exit status in the programs | Less of pytest's output on GitLab and Bitbucket |
| [📜 D5](#d5) | The automerge gate | Each host's own mechanism | One mechanism for all | Only GitHub has a gate part |
| [📜 D6](#d6) | How a lack is reported | `shard_lacks` and a WARNING | Show it in the init summary or doctor | The method has no caller yet |
| [📜 D7](#d7) | Where the wiring lives | `_split_jobs` returns the texts and `_jobs` the check ids | Inline branch, or state on the renderer | A helper with many parameters |
| [📜 D8](#d8) | Sharing the job lines | One `_lines` helper | Copy the set-up loop | A missing tool may be warned about twice |
| [📜 D9](#d9) | Naming the host | A `_host_name` helper | Repeat the expression | One more helper that must log |
| [📜 D10](#d10) | Shared placeholders | One `_values` helper | Two full mappings | Each method adds its own keys |
| [📜 D11](#d11) | Runner name check | Compiled `RUNNER_PATTERN` | Inline `re.fullmatch` | One more constant |
| [📜 D12](#d12) | Step names | From the `LanguageCommand` enum | Literals | One more model import |
| [📜 D13](#d13) | Leaving the key out of a dump | Extend the existing serialiser | Rename it or add a second | The name says less than it does |
| [📜 D14](#d14) | GitHub report names | A job-level variable | Step-level variables or the job id | Set-up steps see it too |
| [📜 D15](#d15) | Re-running a GitHub shard | `overwrite: true` | The default of the upload action | An earlier report is replaced |
| [📜 D16](#d16) | GitLab report name | The job's own variables | A glob or a new placeholder | Relies on variable expansion in paths |
| [📜 D17](#d17) | GitLab `needs` | A plain list of ids | Entries with `artifacts: true` | The download is implicit |
| [📜 D18](#d18) | Bitbucket indentation | Dash at column 9 | Re-indent in the code | Unusual layout |
| [📜 D19](#d19) | Bitbucket variables | `export` of quoted values | A heredoc form | `$` and backticks would expand |
| [📜 D20](#d20) | Bitbucket export placement | With the program | A separate item | Set-up steps do not see them |
| [📜 D21](#d21) | Bitbucket artefact | `test-shard-*-<index>.txt` | A broader glob or a new placeholder | The prefix is hard-coded |
| [📜 D22](#d22) | Documenting the key | A bullet in the git section | A table or a subsection | Not in table form |
| [📜 D23](#d23) | Config README | Add row, diagram entry and exception | Leave the old fields only | A longer table |
| [📜 D24](#d24) | Documenting the parts | Rows of the existing table | A separate table | A wider table |
| [📜 D25](#d25) | Documenting the renderer | Bullets and one flowchart | A sequence diagram | Call order not shown |
| [📜 D26](#d26) | Documenting the gate | GitHub only | Every host | Matches today's templates only |
| [📜 D27](#d27) | Testing bad values | A new parametrised method | A shared table | One more method |
| [📜 D28](#d28) | Renderer test parts | Synthetic parts, exact text | The shipped templates | Shipped templates not covered there |
| [📜 D29](#d29) | Skipped arguments | Give them runner parts | No parts | A few more fixtures |
| [📜 D30](#d30) | Test constants | Inside the test class | Module level or a helpers module | A longer class |
| [📜 D31](#d31) | Reading three hosts' jobs | One map of id to body | One test per host | A name-to-id helper |
| [📜 D32](#d32) | Reading shard variables | Lenient: mapping or assignment | Require mappings | The helper knows shell forms |
| [📜 D33](#d33) | Proving today's output | Whole-file fixtures | Hashes or parsed YAML | Nine files to regenerate |
| [📜 D34](#d34) | TypeScript unchanged test | Compare the whole text | Compare one job | Stricter than needed |
| [📜 D35](#d35) | Asserting warnings | Any WARNING from the engine's loggers | Exact text | Less precise |
| [📜 D36](#d36) | Extra lack cases | Custom command and no test step | The brief's cases only | More tests |
| [📜 D37](#d37) | Gate tests | Render through `PipelineRender` | Call the renderers directly | A failure points less directly |
| [📜 D38](#d38) | Gate parametrisation | One and two checks | One only | One more case |
| [📜 D39](#d39) | Program test helpers | Private methods in each class | A shared helpers module | About ten lines repeated |
| [📜 D40](#d40) | Check test input | Hand-written reports | Run the shard program first | The two are linked only by the format |
| [📜 D41](#d41) | Shard test folder | A sub-folder | `.` and an inline list | One more file |
| [📜 D42](#d42) | Narrowing parsed YAML | Helpers that assert the type | `cast`, ignores or models | A few wrapper calls |
| [📜 D43](#d43) | Collection failure tests | Real pytest suites | A stand-in command | More processes |

## <a id="d1"></a>📜 D1: How a pack is known to split

**Chosen:** a pack splits on a host when an argument of its test step has a collect part and a run part there · **Where:** [`src/hscaffold/module/setup/generation/pipeline/shard/shard.py:194-215`](../../../src/hscaffold/module/setup/generation/pipeline/shard/shard.py#L194-L215) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Runner parts in the templates | Packs, the CI step model and the catalogue stay untouched, which kept the overlap with the open ticket T9.71 small. Another runner is added by template files alone | The first argument with parts is taken as the runner |
| A way to split declared by each pack | Explicit | Needs the pack files and the CI step model, which T9.71 held |

**Trade-off:** inference instead of declaration. Only pytest has parts, because it takes test ids on its command line, so the TypeScript and generic packs keep one job.

**Revisit when:** a runner needs more than a collect and a run command.

## <a id="d2"></a>📜 D2: How the suite is shared out

**Chosen:** sort the unique collected ids and keep every N-th one from the shard's index · **Where:** [`src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/job.yml:28-29`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/job.yml#L28-L29) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Every N-th of the sorted ids | Deterministic, needs no stored data, and each shard computes its slice alone | Shards are equal in count, not in duration |

Open point: no other way of sharing out the suite is recorded as considered.

**Trade-off:** no balancing by duration.

**Revisit when:** one shard is much slower than the others.

## <a id="d3"></a>📜 D3: Where the shard and check programs live

**Chosen:** inline standard-library Python in each host's parts · **Where:** [`src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/check.yml:22-48`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/check.yml#L22-L48) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline in the templates | The generated project's CI does not need the engine, which the specifications do not ask for | The same program is held three times, kept equal by tests |
| Run the engine in the project's CI | Written once | Assumes an installed engine that no specification states |

**Trade-off:** duplication for an independent pipeline.

**Revisit when:** the specifications say the engine runs in the project's CI.

## <a id="d4"></a>📜 D4: A suite that cannot be collected

**Chosen:** the collect part prints the id `collection-failed::see-the-log`, which fails the shard that gets it. GitHub uses `ids=$(...)`, GitLab and Bitbucket use `(... || echo ...) | grep "::"` · **Where:** [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/runner/pytest-collect.txt:1`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/runner/pytest-collect.txt#L1), [`src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/runner/pytest-collect.txt:1`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/runner/pytest-collect.txt#L1), [`src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/runner/pytest-collect.txt:1`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/runner/pytest-collect.txt#L1) · **Source:** K08, K09, fix after review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Unrunnable sentinel id, `$`-free on GitLab and Bitbucket | Fails closed; the programs stay identical across hosts; GitLab does not expand it and Bitbucket does not run it | Error output is filtered to lines holding `::` on those two hosts, and the forms differ between hosts |
| A plain `--collect-only -q \| grep "::"` (the first GitLab form) | Shortest | Hid a collection failure, so tests were lost while every shard passed (the blocking finding) |
| GitHub's `ids=$(...)` form everywhere | Shows pytest's output | GitLab expands `$` in variables and Bitbucket's export would run it |
| `set -o pipefail` | Keeps the exit status | Not in every system shell |
| Check the exit status in the programs | No sentinel | Changes the programs the plan pinned |

**Trade-off:** a thinner log on two hosts, and a suite with no test now fails a shard, in exchange for never merging a suite that did not collect.

**Revisit when:** the follow-up unifies the three collect lines.

## <a id="d5"></a>📜 D5: How automerge waits

**Chosen:** the shards and the check are in `needs`; GitHub also requires each check's result to be `success`; Bitbucket relies on the order of its steps · **Where:** [`src/hscaffold/module/setup/generation/pipeline/shard/shard.py:339-355`](../../../src/hscaffold/module/setup/generation/pipeline/shard/shard.py#L339-L355) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Each host's own mechanism | A skipped or cancelled check does not let GitHub merge; the gate is empty with one shard, so today's file is unchanged | One host has a gate part and two do not |
| Rely on `!failure()` alone on GitHub | No new placeholder | A check that did not run is not a failure |

**Trade-off:** host differences held in templates.

**Revisit when:** a new host is added with its own skip rules.

## <a id="d6"></a>📜 D6: How a pack that cannot split is reported

**Chosen:** `shard_lacks` returns a degradation per pack and the render logs a WARNING, as `rebase_lack` does · **Where:** [`src/hscaffold/module/setup/generation/pipeline/render.py:584-611`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L584-L611) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Method and WARNING | Follows the existing pattern | Only the log reaches the person today |
| Init summary or doctor | The person sees it | Needed more files that T9.71 held |

**Trade-off:** a weaker "says so" now, listed as a follow-up.

**Revisit when:** the follow-up wires the method into the summary or doctor.

## <a id="d7"></a>📜 D7: Where the split is wired

**Chosen:** `_split_jobs` returns the texts and `_jobs` returns the jobs and the check ids · **Where:** [`src/hscaffold/module/setup/generation/pipeline/render.py:280-347`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L280-L347) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Helper and tuple return | The renderer keeps no state between renders | A helper with many parameters |
| Whole branch inline in `_jobs` | No helper | A longer method |
| Check ids as an attribute | Simple signature | State carried between renders |

**Trade-off:** longer signatures for no state.

**Revisit when:** more job kinds are added to a split pack.

## <a id="d8"></a>📜 D8: Building the lines of the shard jobs

**Chosen:** one `_lines` helper for the pack job and the shard and check jobs · **Where:** [`src/hscaffold/module/setup/generation/pipeline/render.py:227-255`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L227-L255) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Shared helper | Today's job is filled exactly as before | A tool with no template may be warned about twice |
| Copy the loop | Independent | Duplicated logic, against [AGENT.md](../../../AGENT.md) |
| Have `_job` return lines to filter | One call | Filtering filled text |

**Trade-off:** a possible double warning.

**Revisit when:** warnings are counted or shown to the person.

## <a id="d9"></a>📜 D9: Naming the host in a degradation

**Chosen:** a `_host_name` helper used by `rebase_lack` and `shard_lacks` · **Where:** [`src/hscaffold/module/setup/generation/pipeline/render.py:106-117`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L106-L117) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Helper | No duplication | It must log at DEBUG |
| Repeat the expression | Two lines | Written twice |

**Trade-off:** one more method.

**Revisit when:** the adapter offers the name itself.

## <a id="d10"></a>📜 D10: The placeholders the job and the check share

**Chosen:** one private `_values` · **Where:** [`src/hscaffold/module/setup/generation/pipeline/shard/shard.py:95-131`](../../../src/hscaffold/module/setup/generation/pipeline/shard/shard.py#L95-L131) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Shared helper | Quoting is written once | Each method adds its own keys |
| Full mapping in `jobs` and `check` | Each is read alone | Quoting written twice |

**Trade-off:** the mapping is split across methods; a part using a placeholder it is not given fails in the fill.

**Revisit when:** the two jobs share little.

## <a id="d11"></a>📜 D11: Checking a runner name

**Chosen:** a compiled `RUNNER_PATTERN` used with `fullmatch` before any path is built · **Where:** [`src/hscaffold/module/setup/generation/pipeline/shard/shard.py:56`](../../../src/hscaffold/module/setup/generation/pipeline/shard/shard.py#L56) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Class constant | An argument with a slash never reaches the file system | One constant beyond the interface |
| Literal pattern inline | No constant | Data inside a method |

**Trade-off:** none of weight.

**Revisit when:** runner names need other characters.

## <a id="d12"></a>📜 D12: The names of the split and repeated steps

**Chosen:** taken from the `LanguageCommand` enum · **Where:** [`src/hscaffold/module/setup/generation/pipeline/shard/shard.py:52-53`](../../../src/hscaffold/module/setup/generation/pipeline/shard/shard.py#L52-L53) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ The enum | The names cannot drift | One more model import |
| Literals `test` and `install` | Shorter | Can drift |

**Trade-off:** one import.

**Revisit when:** a pack names its steps differently.

## <a id="d13"></a>📜 D13: Leaving the key out of a written configuration

**Chosen:** the existing serialiser also drops `test-shards` while it is 1 · **Where:** [`src/hscaffold/model/core/config/git/config.py:310-332`](../../../src/hscaffold/model/core/config/git/config.py#L310-L332) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Extend it | Matches the pinned interface | Its name says less than it does |
| Rename it | Accurate name | Leaves the pinned interface |
| A second model serialiser | Separate | Pydantic lets only one take effect |

**Trade-off:** an imprecise name.

**Revisit when:** another key is omitted and the method is renamed.

## <a id="d14"></a>📜 D14: Naming GitHub's report artefacts

**Chosen:** `HSCAFFOLD_SHARD_REPORT` at job level, reused in artefact names and patterns · **Where:** [`src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/job.yml:4-5`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/job.yml#L4-L5) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Job-level variable | The quoted placeholder is filled once and takes a suffix | Set-up steps see it |
| Step-level variables | Narrower | Repeated on upload and download |
| Name after the job id | No variable | Departs from the report name |

**Trade-off:** a wider scope.

**Revisit when:** a set-up step clashes with the name.

## <a id="d15"></a>📜 D15: Re-running a failed GitHub shard

**Chosen:** upload with `overwrite: true` · **Where:** [`src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/job.yml:43`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/job.yml#L43) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Overwrite | A re-run replaces its report | The earlier report is lost |
| The action's default | Keeps the first | Refuses an existing name, so the re-run fails |

**Trade-off:** no history of reports.

**Revisit when:** reports must be kept per attempt.

## <a id="d16"></a>📜 D16: Naming GitLab's report artefact

**Chosen:** `${HSCAFFOLD_SHARD_REPORT}-${HSCAFFOLD_SHARD_INDEX}.txt` · **Where:** [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/job.yml:37`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/job.yml#L37) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ The job's variables | Names exactly one file within the pinned placeholders | Relies on GitLab expanding variables in artefact paths |
| A glob | No expansion | Names more than one file |
| A new placeholder | Exact | Changes the pinned interface, since the report placeholder is already quoted |

**Trade-off:** reliance on the host's expansion.

**Revisit when:** a GitLab run does not keep the report.

## <a id="d17"></a>📜 D17: GitLab's `needs`

**Chosen:** the plain list of job ids · **Where:** [`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/check.yml:4`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/check.yml#L4) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain list | Uses the pinned value as it is; artefacts download by default | The download is implicit |
| Entries with `artifacts: true` | Explicit | A different value to build |

**Trade-off:** implicit behaviour.

**Revisit when:** a need must not download artefacts.

## <a id="d18"></a>📜 D18: Indenting Bitbucket's shard step

**Chosen:** the dash at column 9, and the group's `steps:` too, so that script items stay at column 12 · **Where:** [`src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/group.yml:2`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/group.yml#L2) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Unusual indentation | Existing step and tool parts fill it unchanged, with no Bitbucket branch | Looks odd |
| Deeper step, re-indent in the code | Conventional | A host branch in the renderer |

**Trade-off:** looks for a host-free renderer.

**Revisit when:** the renderer indents parts itself.

## <a id="d19"></a>📜 D19: Setting Bitbucket's variables

**Chosen:** `export` of the quoted values · **Where:** [`src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/job.yml:8-13`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/job.yml#L8-L13) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain assignments | Short, and the escapes of quotes and backslashes mean the same in bash | `$` and backticks would be expanded |
| The heredoc form of the automerge job | No expansion | Keeps the quotes in the value |
| A heredoc decoded by Python | Exact | More code |

**Trade-off:** a test command holding `$` would be expanded on Bitbucket.

**Revisit when:** a command needs a literal `$`.

## <a id="d20"></a>📜 D20: Where Bitbucket exports

**Chosen:** in the script item of the program · **Where:** [`src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/job.yml:7-14`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/job.yml#L7-L14) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ With the program | Variables sit beside their reader | Set-up steps do not see them, and need not |
| A separate earlier item | Visible to set-up | No use for it |

**Trade-off:** none needed today.

**Revisit when:** a set-up step reads them.

## <a id="d21"></a>📜 D21: Bitbucket's report artefact

**Chosen:** the glob `test-shard-*-<index>.txt` · **Where:** [`src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/job.yml:35`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/job.yml#L35) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Glob by index | Stays within the pinned placeholders | Hard-codes the report prefix |
| The glob `test-shard-*.txt` | Simpler | Broader than one shard |
| A new unquoted placeholder | Exact | Changes the pinned interface |

**Trade-off:** the prefix is held in two places.

**Revisit when:** the report prefix changes.

## <a id="d22"></a>📜 D22: The form of the key's documentation

**Chosen:** a bullet in the git section · **Where:** [`docs/technical/configuration.md:82-89`](../../../docs/technical/configuration.md#L82-L89) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Bullet | The section is a bullet list | Not tabular |
| A table row or subsection | Scannable | Breaks the section's style |

**Trade-off:** none of weight.

**Revisit when:** the section becomes a table.

## <a id="d23"></a>📜 D23: Updating the configuration README

**Chosen:** a key row, a class diagram entry and an exception row · **Where:** [`src/hscaffold/model/core/config/README.md:244`](../../../src/hscaffold/model/core/config/README.md#L244) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ All three | The README stays complete, as TKT-29 asks | A longer table |
| Leave it | No edit | Incomplete |

**Trade-off:** length.

**Revisit when:** the README is generated.

## <a id="d24"></a>📜 D24: Documenting the shard parts

**Chosen:** rows of the existing pipeline-parts table and a short paragraph · **Where:** [`src/hscaffold/conf/README.md:491-503`](../../../src/hscaffold/conf/README.md#L491-L503) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ One table | Parts compare side by side | Wide, long rows |
| A separate table | Narrower | Split reference |
| Runner parts only | Less text | Leaves the other parts to the code |

**Trade-off:** width.

**Revisit when:** the table becomes hard to read.

## <a id="d25"></a>📜 D25: Describing the renderer

**Chosen:** a bulleted flow and one flowchart · **Where:** [`src/hscaffold/module/setup/README.md:800-831`](../../../src/hscaffold/module/setup/README.md#L800-L831) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Flowchart | Reads as the decision path | No call order between the renderers |
| Sequence diagram | Shows calls | Less clear about the decisions |
| Inside the business logic chapter | One place for rules | Away from how it works |

**Trade-off:** the bullets carry the call order.

**Revisit when:** more classes join the split.

## <a id="d26"></a>📜 D26: Documenting the gate placeholder

**Chosen:** documented as GitHub's only · **Where:** [`src/hscaffold/conf/README.md:501-503`](../../../src/hscaffold/conf/README.md#L501-L503) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ GitHub only | Accurate to the templates | Must change if another host gains a gate |
| Every host | Uniform | False today |

**Trade-off:** none.

**Revisit when:** another host gets a gate part.

## <a id="d27"></a>📜 D27: Testing bad values of the key

**Chosen:** a separate parametrised method · **Where:** [`tests/model/core/config/git/test_config.py:301`](../../../tests/model/core/config/git/test_config.py#L301) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ New method | Host cases stay unchanged; follows the branch tests | One more method |
| Turn the host test into a table | One method | Rewrites existing cases |

**Trade-off:** one method.

**Revisit when:** many fields need the same cases.

## <a id="d28"></a>📜 D28: The parts the renderer tests use

**Chosen:** small synthetic parts and exact expected texts · **Where:** [`tests/module/setup/generation/pipeline/shard/test_shard.py:20-43`](../../../tests/module/setup/generation/pipeline/shard/test_shard.py#L20-L43) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Synthetic, exact | Pins quoting and line feeds independently of the templates | Does not check the shipped templates |
| Shipped templates | Real | Depends on the template tasks |
| Substring assertions | Robust | Weak |

**Trade-off:** shipped templates are covered by the extension tests instead.

**Revisit when:** the placeholders change often.

## <a id="d29"></a>📜 D29: Testing skipped arguments

**Chosen:** create runner parts named after the slash and upper-case arguments, placed before `pytest` · **Where:** [`tests/module/setup/generation/pipeline/shard/test_shard.py:155`](../../../tests/module/setup/generation/pipeline/shard/test_shard.py#L155) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Parts exist | Shows the pattern is applied | More set-up |
| No parts, expect `None` | Shorter | Passes with no pattern at all |

**Trade-off:** set-up for a meaningful test.

**Revisit when:** the pattern goes.

## <a id="d30"></a>📜 D30: Where the renderer test keeps its constants

**Chosen:** inside the test class · **Where:** [`tests/module/setup/generation/pipeline/shard/test_shard.py:19`](../../../tests/module/setup/generation/pipeline/shard/test_shard.py#L19) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ In the class | Follows the file shape of [AGENT.md](../../../AGENT.md) | A longer class |
| Module level | As the syntax tests do | Against the file shape |
| A helpers module | Shared | One user only |

**Trade-off:** length.

**Revisit when:** a second class needs them.

## <a id="d31"></a>📜 D31: Reading the jobs of three hosts

**Chosen:** one map of job id to body, Bitbucket steps keyed by their pinned names · **Where:** [`tests/extension/adapter/git/pipeline/shard/test_jobs.py:74`](../../../tests/extension/adapter/git/pipeline/shard/test_jobs.py#L74) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ One map | One set of assertions for all hosts | A name-to-id helper for Bitbucket |
| A test per host | Direct paths | Repetition |
| Match the raw text | Simple | Ignores structure |

**Trade-off:** one helper.

**Revisit when:** hosts diverge further.

## <a id="d32"></a>📜 D32: Reading the shard variables

**Chosen:** from a mapping key or a shell assignment · **Where:** [`tests/extension/adapter/git/pipeline/shard/test_jobs.py:101`](../../../tests/extension/adapter/git/pipeline/shard/test_jobs.py#L101) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Lenient | Templates set variables the host's way | The helper knows shell forms |
| Require mappings | Strict | Rules out Bitbucket's form |
| Run each script | Real | Costly |

**Trade-off:** a looser test.

**Revisit when:** a host adds a third form.

## <a id="d33"></a>📜 D33: Proving today's output

**Chosen:** whole-file fixtures, line endings normalised on the fixture side only · **Where:** [`tests/extension/adapter/git/pipeline/shard/test_unchanged.py:39`](../../../tests/extension/adapter/git/pipeline/shard/test_unchanged.py#L39) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Fixtures | Byte for byte, with a readable diff | A wanted template change regenerates nine files |
| Hashes | Small | No diff |
| Parsed YAML | Tolerant | Not byte for byte |

**Trade-off:** maintenance.

**Revisit when:** the templates change often.

## <a id="d34"></a>📜 D34: Testing that a TypeScript pipeline is unchanged

**Chosen:** compare the whole text with the render with no key · **Where:** [`tests/extension/adapter/git/pipeline/shard/test_lack.py:67`](../../../tests/extension/adapter/git/pipeline/shard/test_lack.py#L67) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Whole text | Stricter, same on all hosts | Also fails on unrelated changes caused by shards |
| Only the TypeScript job | Focused | Per-host paths |

**Trade-off:** strictness the specification allows.

**Revisit when:** shards may change other jobs of such a pipeline.

## <a id="d35"></a>📜 D35: Asserting the warnings

**Chosen:** any WARNING from an engine logger, for the lack method and the render · **Where:** [`tests/extension/adapter/git/pipeline/shard/test_lack.py:59`](../../../tests/extension/adapter/git/pipeline/shard/test_lack.py#L59) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Any warning | Does not bind the wording, which the plan did not pin | Less precise |
| Exact logger or text | Precise | Brittle |

**Trade-off:** precision.

**Revisit when:** the message reaches the person.

## <a id="d36"></a>📜 D36: Extra cases of the lack

**Chosen:** add a custom test command and a pack with no test step · **Where:** [`tests/extension/adapter/git/pipeline/shard/test_lack.py:108-115`](../../../tests/extension/adapter/git/pipeline/shard/test_lack.py#L108-L115) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Add them | Covers the pinned rule for any pack with a test step and no runner | More tests |
| TypeScript only | The brief | Rule half covered |

**Trade-off:** run time.

**Revisit when:** not expected.

## <a id="d37"></a>📜 D37: Testing the gate

**Chosen:** render through `PipelineRender` with the real Python pack and read the YAML · **Where:** [`tests/extension/adapter/git/pipeline/shard/test_gate.py:25`](../../../tests/extension/adapter/git/pipeline/shard/test_gate.py#L25) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Whole render | Tests what a project receives | A failure points less directly |
| Call the renderers | Precise | Skips the wiring |

**Trade-off:** diagnosis for realism.

**Revisit when:** not expected.

## <a id="d38"></a>📜 D38: Parametrising the gate by checks

**Chosen:** one and two check ids · **Where:** [`tests/module/setup/generation/pipeline/automerge/test_automerge.py:136`](../../../tests/module/setup/generation/pipeline/automerge/test_automerge.py#L136) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ One and two | Two shows "once per check" with no separator | One more case |
| One, as the brief said | Shorter | Does not show it |

**Trade-off:** none.

**Revisit when:** not expected.

## <a id="d39"></a>📜 D39: Helpers of the program tests

**Chosen:** short private methods in each test class · **Where:** [`tests/extension/adapter/git/pipeline/shard/check/test_check.py:24-31`](../../../tests/extension/adapter/git/pipeline/shard/check/test_check.py#L24-L31), [`tests/extension/adapter/git/pipeline/shard/check/test_program.py:27-34`](../../../tests/extension/adapter/git/pipeline/shard/check/test_program.py#L27-L34) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ In each class | Only the two files of the task change | About ten lines repeated |
| A shared helpers module | Written once | A file outside the task's list |
| One test class importing the other | No new file | Tests coupled |

**Trade-off:** small duplication.

**Revisit when:** a third test needs them.

## <a id="d40"></a>📜 D40: Input of the check tests

**Chosen:** reports written by hand · **Where:** [`tests/extension/adapter/git/pipeline/shard/check/test_check.py:34`](../../../tests/extension/adapter/git/pipeline/shard/check/test_check.py#L34) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ By hand | A fault in the shard program cannot hide one in the check | Linked only by the report format |
| Produce them with the shard program | End to end | Faults can mask each other |

**Trade-off:** no end-to-end run between the two.

**Revisit when:** the report format changes.

## <a id="d41"></a>📜 D41: The folder of the shard tests

**Chosen:** a sub-folder, with a collect command that reads a file in it · **Where:** [`tests/extension/adapter/git/pipeline/shard/check/test_program.py:37`](../../../tests/extension/adapter/git/pipeline/shard/check/test_program.py#L37) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Sub-folder | Proves commands run in the folder and the report is written where the job started | One more file |
| `.` and an inline list | Shorter | Proves neither |

**Trade-off:** set-up.

**Revisit when:** not expected.

## <a id="d42"></a>📜 D42: Narrowing parsed YAML in tests

**Chosen:** small helpers that assert a mapping or a list · **Where:** [`tests/extension/adapter/git/pipeline/shard/test_jobs.py:41-48`](../../../tests/extension/adapter/git/pipeline/shard/test_jobs.py#L41-L48), [`tests/extension/adapter/git/pipeline/shard/test_gate.py:41-50`](../../../tests/extension/adapter/git/pipeline/shard/test_gate.py#L41-L50) · **Source:** K03, K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Asserting helpers | A wrong shape fails clearly and no type check is silenced | More verbose |
| `typing.cast` or `type: ignore` | Short | Hides a wrong shape |
| Return `Any` | Shortest | Forbidden by [AGENT.md](../../../AGENT.md) |
| Typed models of each document | Precise | Many classes, in a folder already at its five files |

**Trade-off:** verbosity.

**Revisit when:** the engine models pipeline documents.

## <a id="d43"></a>📜 D43: Testing a collection that fails

**Chosen:** real pytest suites with each host's real collect part: a broken module, a broken conftest, no test and a healthy control · **Where:** [`tests/extension/adapter/git/pipeline/shard/check/test_program.py:67`](../../../tests/extension/adapter/git/pipeline/shard/check/test_program.py#L67) · **Source:** fix after review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Real pytest | Proves that pytest rejects the sentinel id | More processes |
| A stand-in collect command and fake runner | Fast | Proves less of the path |

**Trade-off:** run time.

**Revisit when:** the suite's duration matters more than this proof.

## 🧐 Assumptions behind the choices

- A project whose suite collects no test at all (pytest exit 5) fails a shard on GitLab and Bitbucket, as on GitHub: supports [D4](#d4).
