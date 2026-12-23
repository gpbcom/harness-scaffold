# 🎫 T4.07: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Each pipeline passes its host's syntax check or schema, and none is written for plain Git (acceptance criteria 1 and 2 of [TICKET.md](TICKET.md)).
- The pipeline is a managed file with a manifest hash, and a hand edit is flagged as drift (criteria 3 and 4, [REQ-T07-04](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md), [D15](../../specs/06-decisions/product/d15-managed-files-plus-overrides.md)).
- Each pipeline runs the checks of the language packs (criterion 5, [REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)).
- The tests pass on the three systems (criterion 6, [Platforms](../../specs/05-non-functional/platforms.md#measure)), so they cannot need the network.
- Existing behaviour is kept and doubt is asked about ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- The rules of [`AGENT.md`](../../../AGENT.md): one class per file, no module-level code, a docstring and logging on every method.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the templates live | `conf/templates/adapter/git/<host>/pipeline/` | `templates/` beside each adapter, as the ticket text says | The ticket's text and the folder differ |
| [📜 D2](#d2) | How a host differs | Templates only, one renderer with no host branch | A renderer per host | Templates are split into small parts |
| [📜 D3](#d3) | How the schema check runs | Copies of each host's schema in the tests, `jsonschema` as a dev dependency | Fetching the schema at test time | A copy can go stale |
| [📜 D4](#d4) | A tool the host has no template for | A warning, and the runner's image is relied on | A refusal | The pipeline may fail on the host |
| [📜 D5](#d5) | A project whose packs give no CI step | No pipeline file | An empty pipeline | The CI step is skipped for such a project |
| [📜 D6](#d6) | Upgrade of a project with no pipeline | Never adds one, refreshes one the manifest lists | Always render it | An older project must ask for its pipeline |

## <a id="d1"></a>📜 D1: Where the templates live

**Chosen:** `src/hscaffold/conf/templates/adapter/git/<host>/pipeline/` · **Where:** [`src/hscaffold/conf/templates/adapter/git/github/pipeline/ci.yml`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/ci.yml) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ `conf/templates/adapter/git/` | D56 decides it, and [`AGENT.md`](../../../AGENT.md) allows Markdown and templates only in `conf/templates/<owner>/`; a convention test refuses the older place | The roadmap row names `templates/` beside each adapter |
| `templates/` beside each adapter | Named by the roadmap row | D56 is later, and a convention test refuses it |

**Trade-off:** the ticket's text and the final path differ, and the plan records it.

**Revisit when:** D56 changes.

## <a id="d2"></a>📜 D2: How a host differs

**Chosen:** one `PipelineRender`, the host only a set of template parts · **Where:** [`src/hscaffold/module/setup/generation/pipeline/render.py:24`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L24) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ One renderer, templates per host | A new host adds templates and an adapter, no code branch; the code has no `if host` | Jobs, steps, tools and images are separate parts to keep consistent |
| A renderer per host | Each host's syntax in code | Similar logic written three times, against the rule of one generic base in [`AGENT.md`](../../../AGENT.md) |

**Trade-off:** the host's YAML is in small template files, not in one readable file.

**Revisit when:** a host's pipeline needs logic that a template cannot express.

## <a id="d3"></a>📜 D3: How the schema check runs

**Chosen:** a copy of each host's schema in `tests/extension/adapter/git/pipeline/schema/`, checked with `jsonschema` · **Where:** [`tests/extension/adapter/git/pipeline/host_schema.py`](../../../tests/extension/adapter/git/pipeline/host_schema.py) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Schemas copied into the tests | Runs offline on the three systems, as the Platforms measure needs | Can age against the host's schema |
| Fetch at test time | Always current | Needs the network |

**Trade-off:** the tests prove syntax against the schema, not that a real host runs the pipeline (the plan says so).

**Revisit when:** a host publishes a schema change the templates need.

## <a id="d4"></a>📜 D4: A tool the host has no template for

**Chosen:** log a warning and rely on the runner's image · **Where:** [`src/hscaffold/module/setup/generation/pipeline/render.py:186`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L186) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Warn and go on | A third-party pack needs no engine change; generation does not fail | The pipeline may lack a tool |
| Fail | No broken pipeline | Every new tool then needs an engine change |

**Trade-off:** a possibly incomplete pipeline, flagged in the log.

**Revisit when:** a pack's tool is met with no template in practice.

## <a id="d5"></a>📜 D5: A project whose packs give no CI step

**Chosen:** no file, and the CI step skipped with "no pipeline for this Git host" · **Where:** [`src/hscaffold/module/setup/generation/pipeline/render.py:281`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L281), [`src/hscaffold/module/setup/generation/step/performer/performer.py:55`](../../../src/hscaffold/module/setup/generation/step/performer/performer.py#L55) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ No file | An empty pipeline would be refused by the host | The reason text covers two cases |
| An empty pipeline | A file always exists | The host refuses it |

**Trade-off:** the skip reason is not specific. The specifications do not give its wording (an assumption in the plan).

**Revisit when:** the specifications word the reason.

## <a id="d6"></a>📜 D6: Upgrade of a project with no pipeline

**Chosen:** refresh only when the manifest lists one · **Where:** [`src/hscaffold/module/lifecycle/upgrade/render/render.py:120`](../../../src/hscaffold/module/lifecycle/upgrade/render/render.py#L120) · **Source:** PLAN.md, [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Refresh only a listed pipeline | Keeps the behaviour of older projects (D47); without it an upgrade would remove the generated file | A project generated earlier must regenerate to get one |
| Always render | One path | Adds a file to projects that did not ask |

**Trade-off:** older projects get no pipeline on upgrade.

**Revisit when:** the person asks that an upgrade add new files.

## 🧐 Assumptions behind the choices

- No assumption was accepted by the reviewer. The plan's own assumptions (templates in D56's place, Python 3.11, uv 0.12, Poetry 2, Linux runners, jobs per pack) are recorded in [PLAN.md](PLAN.md): they support [D1](#d1), [D4](#d4) and [D5](#d5).
