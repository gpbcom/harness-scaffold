# 🎫 T4.17: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- With no `git.pipeline` section, or an empty one, every pipeline is byte for byte today's (REQ-T03-08 criterion 8, D47), checked by [`test_bare.py`](../../../tests/extension/adapter/git/pipeline/project/test_bare.py).
- The tests run on Linux, macOS and Windows, so they read the text and run no Docker or shell ([`test_tag.py`](../../../tests/extension/adapter/git/pipeline/project/image/test_tag.py)).
- YAML and templates live only in `src/hscaffold/conf/` (AGENT.md, T5.28), so the host parts are in [`conf/templates/adapter/git/<host>/pipeline/project/`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/project/image.yml).
- The adapters' Python is held by T7.01, so the new jobs come from [`render.py`](../../../src/hscaffold/module/setup/generation/pipeline/render.py) and the templates only (PLAN.md).
- Code has no branch on a host's name: a host differs by its templates ([`project.py`](../../../src/hscaffold/module/setup/generation/pipeline/project/project.py)).
- The Proposed values of REQ-T03-08 (tag, three signing attempts, `PYTHONHASHSEED`) are used as written until the owner confirms them.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How a project turns the safeguards on | An optional `git.pipeline` section, filled by the project | Detect them from the project's files | The project writes its commands |
| [📜 D2](#d2) | Where the job scripts are written | In Python, in `ProjectJobRender` | In the host templates | A host cannot change them without a code change |
| [📜 D3](#d3) | Where the project jobs are added | After the pack jobs, in `PipelineRender.render` | Change the adapters' `pipeline_files` | The jobs are lost when no pack gives a CI step |
| [📜 D4](#d4) | How GitHub gates Playwright | A `changes` job and `needs` | A workflow `paths` filter | A fixed job id, and a silent skip on a failed diff |
| [📜 D5](#d5) | Bitbucket id in image, scan and playwright | A comment line | No id line, or the id in the step name | One extra comment line |
| [📜 D6](#d6) | GitLab `document.yml` | A copy of `job.yml` | A comment line before the job key | Two files kept in step |
| [📜 D7](#d7) | The test types for `JsonValue` chains | A typed helper and annotations | `cast`, `type: ignore`, `Any` | A few more lines of test |
| [📜 D8](#d8) | How the READMEs were updated | New sub-sections | Rewrite from the template | The older prose is kept |
| [📜 D9](#d9) | The false README sentence | Rewrite it to the real behaviour | Change the code, or drop the sentence | A host must carry all four parts |

## <a id="d1"></a>📜 D1: How a project turns the safeguards on

**Chosen:** an optional `git.pipeline` section · **Where:** [`config.py:65-67`](../../../src/hscaffold/model/core/config/git/config.py#L65-L67) · **Source:** PLAN.md assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional section in harness.yaml | No specification names the "new keys" of criterion 8, so an explicit section is the most conservative reading (TKT-8). Absent means today's pipeline (D47) | The project states each command and path itself |
| Detect from the project's files | Less to write | The engine assumes no signing, scan, export or Playwright tool, and would have to guess |

**Trade-off:** the engine invents no tool, at the price of more configuration.

**Revisit when:** the owner states the new keys of REQ-T03-08.

## <a id="d2"></a>📜 D2: Where the job scripts are written

**Chosen:** in Python · **Where:** [`project.py:112-202`](../../../src/hscaffold/module/setup/generation/pipeline/project/project.py#L112-L202) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ In `ProjectJobRender` | The scripts are host-neutral, written once and quoted with `shlex`; the host parts hold only syntax | The `docker` lines, the sign loop and `cp/cmp/rm` need a code change to move |
| In the host templates | A host could change them without code | Three copies of each script to keep in step |

**Trade-off:** one place for the logic. The review lists the alternative as a follow-up.

**Revisit when:** a host needs a different script, or a catalogue of steps exists. The open reason for choosing Python over templates was not recorded by a worker.

## <a id="d3"></a>📜 D3: Where the project jobs are added

**Chosen:** after the pack jobs in `PipelineRender.render` · **Where:** [`render.py:306`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L306) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ In `PipelineRender` | T7.01 holds the adapters' Python, so none changes. Public signatures are unchanged and the pack jobs stay first | The early return of [`render.py:303-305`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L303-L305) means no pack job, no pipeline |
| Change `pipeline_files` of each adapter | Each host decides | Files held by T7.01 |

**Trade-off:** a project with no pack CI step gets no pipeline even with images. A follow-up asks to document or fix it.

**Revisit when:** T7.01 is merged, or such projects exist.

## <a id="d4"></a>📜 D4: How GitHub gates Playwright

**Chosen:** a `changes` job compared with `git diff`, and `needs` · **Where:** [`playwright.yml:1-31`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/project/playwright.yml#L1-L31) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ `changes` job, as D42's scope job | A workflow's `paths` filter cannot apply to one job. Spends CI minutes where they find faults (D42) | A diff that fails leaves `run` false, so Playwright is skipped without a message. The id `changes` may collide with a pack job |
| Workflow `paths` filter | Native | Applies to the whole workflow, not one job |

**Trade-off:** correct gating at the cost of a silent skip, a follow-up.

**Revisit when:** the follow-up defaults `run` to true on an unknown base.

## <a id="d5"></a>📜 D5: The id of a Bitbucket step

**Chosen:** start the image, scan and playwright templates of Bitbucket with an id comment · **Where:** [`image.yml:1`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/image.yml#L1) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ A comment line holding the job id | A Bitbucket step has no id key, so the comment is the only place for it. Four tests need it | One extra comment line per step |
| Follow the brief with no id line | Matches the brief | Fails 4 tests |
| Put the id in the step name | Visible in the UI | Changes the `name` placeholder |

**Trade-off:** one line of comment against passing tests and a stable name.

**Revisit when:** Bitbucket gets a step id.

## <a id="d6"></a>📜 D6: GitLab's `document.yml`

**Chosen:** a copy of `gitlab/pipeline/job.yml` · **Where:** [`document.yml:1`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/document.yml#L1) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy of `job.yml` | The job key already carries the id, so no comment is needed | The two files must stay in step |
| Add a comment before the job key | Same shape as Bitbucket | Not needed |

**Trade-off:** duplication of a small file. **Revisit when:** a part can be shared between files.

## <a id="d7"></a>📜 D7: Typing of the tests

**Chosen:** an `include_paths` helper that narrows with `isinstance` ([`test_playwright.py:62`](../../../tests/extension/adapter/git/pipeline/project/test_playwright.py#L62)) and a typed list in [`test_bare.py:73-78`](../../../tests/extension/adapter/git/pipeline/project/test_bare.py#L73-L78) · **Source:** K04, K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Typed helper and annotations | AGENT.md forbids `Any`; the test also asserts the shape of the Bitbucket condition | A few more lines |
| `cast`, `type: ignore`, annotating as `Any` | Shorter | `Any` is forbidden by AGENT.md; mypy failures were the round 1 finding |

**Trade-off:** longer tests for clean `mypy`. **Revisit when:** a shared typed YAML reader exists.

## <a id="d8"></a>📜 D8: How the READMEs were updated

**Chosen:** new sub-sections in [`conf/README.md`](../../../src/hscaffold/conf/README.md#L195), [`module/setup/README.md`](../../../src/hscaffold/module/setup/README.md#L619) and [`model/core/config/README.md`](../../../src/hscaffold/model/core/config/README.md#L477) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Add sections before Structure or Exceptions | Keeps the prose that is still true, changes the minimum | The pages grow |
| Rewrite from the template | A uniform page | Larger diff, risk to true text |
| Put it only in Structure or Usage | Short | Hides the mechanism (TKT-29) |

Two sub-choices of K12: the tag is given as each host's own expression, and the Playwright filter per host, because the hosts differ by their templates. Both make the page longer and accurate.

**Trade-off:** longer READMEs. **Revisit when:** the pages get a rewrite.

## <a id="d9"></a>📜 D9: The false README sentence

**Chosen:** state the real behaviour · **Where:** [`README.md:216-218`](../../../src/hscaffold/conf/README.md#L216-L218) · **Source:** K12, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Rewrite: every host with a pipeline carries all four parts, a missing one stops the render with `SETextFileUnreadable` | The README matches the engine with no code or test change | A host cannot omit a part |
| Change the code so a host missing a part gets no job | Matches the old sentence | New behaviour, not in the plan |
| Drop the sentence | Short | Loses the rule |

**Trade-off:** the two missing `document.yml` files were added instead. **Revisit when:** a host really has no way to run a safeguard.

## 🧐 Assumptions behind the choices

None accepted by the reviewer. The plan's own assumptions (the optional section, the Proposed values) support [D1](#d1).
