# 🎫 T6.06: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A release is started by a person after a confirmation, never by an agent (REQ-T08-04, criterion 6 of [TICKET.md](TICKET.md)).
- A failing suite or a missing report writes nothing, and a version at or below a tag is refused (criteria 3, 4 and 7 of [TICKET.md](TICKET.md)).
- With no host workflows the command writes the files locally and says what it did not do (criterion 5 of [TICKET.md](TICKET.md)).
- The files written are identical on Windows, macOS and Linux but for line endings (criterion 8, [`Platforms`](../../specs/05-non-functional/platforms.md#measure)).
- The pipeline file of each host is already generated, managed and installed by `init` and `upgrade` (plan summary in [PLAN.md](PLAN.md)).
- `command/hscaffold.py` is held by T7.01 (plan summary in [PLAN.md](PLAN.md)).
- A command class holds no logic, and every engine class that runs something is an `AsyncRunnable` built by its factory ([AGENT.md](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the release job of a host lives | A `release.yml` part filled into the host's single pipeline file | A separate workflow file per host | The job is rendered by `PipelineRender`, which gained the release methods |
| [📜 D2](#d2) | What the host job runs | `hscaffold release "$VERSION" --local` on the runner | Shell steps in the YAML that repeat the work | The runner must install the engine with `pip` |
| [📜 D3](#d3) | How the release job picks its image | Compare the image names of the tool's image and the release image | Always use the release image, or add a catalogue field | Relies on the `name:tag` format |
| [📜 D4](#d4) | Node.js version when none is named | `lts` from nodesource | A pinned version | A moving version, only for stand-in packs |
| [📜 D5](#d5) | How the documents are written | Check the verdict first, then write all files in one call | Write file after file | Every file is held in memory first |
| [📜 D6](#d6) | Where the command is registered | `BoardCommand.register` | The root `command/hscaffold.py` | The command sits in the board command folder |

## <a id="d1"></a>📜 D1: Where the release job of a host lives

**Chosen:** a `release.yml` part that `PipelineRender` fills into the single pipeline file · **Where:** [`src/hscaffold/module/setup/generation/pipeline/render.py:299`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L299) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Part in the single pipeline file | The file is already managed, installed by `init` and `upgrade`, and checked by the existing pipeline tests; the job can wait for every job through `needs` ([`render.py:282`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L282)) | The renderer gets a release path of its own; the GitHub workflow takes a `workflow_dispatch` input ([`ci.yml`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/ci.yml#L5-L10)) |
| A separate workflow file per host (the ticket names `templates/releases/` beside each adapter) | Release job apart from the check jobs | A second managed file to install, upgrade and check |

**Trade-off:** `PipelineRender` carries the release logic, in exchange for no new managed file.

**Revisit when:** a host needs a release that its single pipeline file cannot hold.

## <a id="d2"></a>📜 D2: What the host job runs

**Chosen:** the job installs the engine and runs `hscaffold release "$VERSION" --local`, then does the host steps in shell · **Where:** [`src/hscaffold/conf/templates/adapter/git/github/pipeline/release.yml:21-24`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/release.yml#L21-L24) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse the command with `--local` | The suites, the record and the documents are written by one code path, [`ReleaseFlow._local`](../../../src/hscaffold/module/board/release/release.py#L204), tested on a sample repository | The runner needs `pip install harness-scaffold` ([`release.yml:22`](../../../src/hscaffold/conf/templates/adapter/git/github/pipeline/release.yml#L22)) |
| Write the changelog and notes in shell in the YAML | No engine install | The same logic in three hosts' YAML, untestable like the Python |

**Trade-off:** the job depends on the engine being installable from the package index.

**Revisit when:** the engine is not installable on a runner, for example before it is published.

## <a id="d3"></a>📜 D3: How the release job picks its image

**Chosen:** compare the text before `:` of the tools' image and of `image/release.txt`, and keep the release image when they differ · **Where:** [`src/hscaffold/module/setup/generation/pipeline/render.py:319-324`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L319-L324) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare image names | Language-free, and output-identical for a project that already has a Python image | Relies on the `name:tag` format; breaks for a registry with a port (a follow-up) |
| Always use the release image | Simple | Changes the pinned digests of the bare-project tests, and drops the pack's own Python tag such as `python:3.11` |
| A catalogue field naming the tool to keep | Explicit | A new field in the catalogue for one case |

**Trade-off:** a string comparison instead of a declared field.

**Revisit when:** images come from a registry with a port, or a third image family needs this rule.

## <a id="d4"></a>📜 D4: Node.js version when no step names one

**Chosen:** `lts` · **Where:** [`src/hscaffold/module/setup/generation/pipeline/render.py:53`](../../../src/hscaffold/module/setup/generation/pipeline/render.py#L53) · **Source:** reviewer's accepted assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ `lts` | No specification names a version; the real TypeScript pack always names `22`, so it applies only to stand-in packs | A moving target |
| A pinned version | Repeatable | Would be an invented fact (TKT-8) |

**Trade-off:** the release job may install a newer Node over time.

**Revisit when:** a specification names the Node version.

## <a id="d5"></a>📜 D5: How the documents are written

**Chosen:** check the verdict and read every report first, then write all files with one `replace_all` · **Where:** [`src/hscaffold/module/board/release/document/document.py:223-266`](../../../src/hscaffold/module/board/release/document/document.py#L223-L266) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Verdict first, then one call | A failed suite or a missing report writes nothing (criteria 3 and 4); a second run gives the same bytes | All texts are held in memory |
| Write each file as it is built | Less memory | A failure part way leaves a half-written release |

**Trade-off:** memory for a release of a few small files, for no partial write.

**Revisit when:** the reports become large enough to matter. No measure was taken.

## <a id="d6"></a>📜 D6: Where the command is registered

**Chosen:** `BoardCommand.register` adds `release` to the root application · **Where:** [`src/hscaffold/command/board/board.py:59`](../../../src/hscaffold/command/board/board.py#L59) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Register in the board command | T7.01 holds `command/hscaffold.py`, so it stays untouched; `release` is still top level | The command file is in `command/board/`, not `command/release.py` as the ticket wrote |
| Edit `command/hscaffold.py` | Matches the ticket's path | Would collide with T7.01 |

**Trade-off:** a file path that differs from the ticket's wording.

**Revisit when:** T7.01 is merged and the roots can be edited.

## 🧐 Assumptions behind the choices

- Node `lts` when no step names a Node version: supports [D4](#d4).
