# 🎫 T5.26: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The adapter implements the operations of the adapter interface and passes the contract suite ([I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), [TICKET.md](TICKET.md) criterion 1).
- A project that sets none of the new keys behaves as today ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- A lack is degraded and reported, never dropped ([REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
- No credential is written or logged ([REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- An adapter never imports another adapter, and data lives in `conf/` ([`AGENT.md`](../../../AGENT.md)).
- No fact is invented where the specifications are silent ([TKT-8](../../harness/rules/tkt-8.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How a provider is named | A constructor argument only, with a lack of tiers when absent | A new `harness.yaml` key | No installed project can choose a provider yet |
| [📜 D2](#d2) | What runs when no provider is named | A catalogue that maps every tier to `default`, no `--model` | Pass a model name | Tiers do nothing, and the run says so |
| [📜 D3](#d3) | Which lacks a run reports | `_run_lacks` also reads `lacks_for(request)` | Report the tiers lack only from the adapter | An engine file outside the adapter folder changes |
| [📜 D4](#d4) | How much OpenCode is auto-approved | `--auto` only for requests that edit, write or run a shell | Always pass `--auto` | A read-only run that needs a permission may be refused |
| [📜 D5](#d5) | How the answer is read | `--format json` events, last `text` event, tokens summed | Plain text output | The event shape is assumed, not confirmed by a real run |
| [📜 D6](#d6) | What is claimed as a capability | Six capabilities; skills, hooks, tool limits, structured output are lacks | Implement hooks through an OpenCode plugin | OpenCode gets no hooks or skills |
| [📜 D7](#d7) | Which files the adapter owns | `opencode.json` key-managed, no tool folder claimed | Claim `.opencode/` as a tool folder | The engine does not clean the folder as a whole |
| [📜 D8](#d8) | How the README describes the provider | As a constructor argument, with no configuration key | Document the planned key | The README is rewritten when the key lands |

## <a id="d1"></a>📜 D1: How a provider is named

**Chosen:** A constructor argument only, with a lack of tiers when absent · **Where:** [`src/hscaffold/extension/adapter/ai/opencode/opencode.py:148`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L148) · **Source:** plan (assumptions), K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional `provider` argument of the constructor | The config model and the lookup stay unchanged ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)); the contract tests build the command for each tier of `anthropic`, `openai` and `google`. | Acceptance criterion 2 is shown by tests only, not by an installed run. |
| Add a provider or `catalogues` key to `harness.yaml` | A project could choose its provider. | [REQ-T05-10](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md) still marks it Proposed, and T5.16 shipped no such pin. |
| Name a default provider | Tiers would take effect at once. | No specification names one, and TKT-8 forbids inventing it. |

**Trade-off:** Fidelity to the specifications is kept at the cost of a choice the person cannot yet make.

**Revisit when:** The `catalogues` key of REQ-T05-10 is accepted and built.

## <a id="d2"></a>📜 D2: What runs when no provider is named

**Chosen:** A catalogue that maps every tier to `default`, no `--model` · **Where:** [`src/hscaffold/conf/app.yaml:185-197`](../../../src/hscaffold/conf/app.yaml#L185-L197) · **Source:** plan (assumptions), K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `model-catalog.opencode` with `default` for each tier and every figure `not-known` | Invents no model or price; follows the `cursor` catalogue; OpenCode runs the model its own configuration sets. | Cost and context figures are unknown for these runs. |
| Map the tiers to real model names | Tiers would choose a model. | No specification names one (TKT-8). |
| No catalogue at all | Less data. | The base reads a catalogue to resolve each tier's model. |

**Trade-off:** Unknown figures are preferred to invented ones.

**Revisit when:** A specification names OpenCode's default models.

## <a id="d3"></a>📜 D3: Which lacks a run reports

**Chosen:** `_run_lacks` also reads `lacks_for(request)` · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/agent.py:98-108`](../../../src/hscaffold/engine/orchestrator/run/agent/agent.py#L98-L108) · **Source:** person's plan change, K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Join `lacks()` and `lacks_for(request)`, filtered by the run capabilities | The tiers lack reaches the run, as [REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) asks. Per the plan, the other adapters' request lacks (reasoning levels, turn limit) are filtered out, so their runs do not change. | No unit test of `AgentRun` covers a request lack (follow-up). |
| Leave `AgentRun` as it was | No change outside the adapter. | The run would drop the tiers lack silently. |
| Put tiers among `lacks()` | No engine change. | `lacks()` is per tool, and the lack exists only when no provider is named; TIERS is also one of its capabilities. |

**Trade-off:** A two-line change to the engine for a lack that is never silent.

**Revisit when:** Another adapter adds a request lack of a run capability: then its runs change too.

## <a id="d4"></a>📜 D4: How much OpenCode is auto-approved

**Chosen:** `--auto` only for requests that edit, write or run a shell · **Where:** [`src/hscaffold/extension/adapter/ai/opencode/opencode.py:210-212`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L210-L212) · **Source:** plan (assumptions)

| Option | For | Against |
| --- | --- | --- |
| ✅ Approve only editing requests, and deny the git actions in `opencode.json` | Conservative (TKT-8); Q17 documents that `--auto` approves only what is not denied. | The denial rests on the `git commit*` style patterns of the template; no test runs a real OpenCode. |
| Always pass `--auto` | No run waits on a permission. | A read-only run would be approved to do more than it asks. |
| Never pass `--auto` | Strictest. | A headless editing run has no person to approve it. |

**Trade-off:** Some caution over convenience.

**Revisit when:** A real OpenCode run shows that read-only requests are blocked.

## <a id="d5"></a>📜 D5: How the answer is read

**Chosen:** `--format json` events, last `text` event, tokens summed · **Where:** [`src/hscaffold/extension/adapter/ai/opencode/output/output.py:57`](../../../src/hscaffold/extension/adapter/ai/opencode/output/output.py#L57) · **Source:** plan (assumptions), K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Parse the JSON Lines and take the last text | Gives the tokens and refuses an `error` event. | If OpenCode's real events differ, every run fails as unreadable. Open point: the shape `{type, part}` was taken as an assumption, and only the stand-in executable exercises it. |
| Read plain text, as for Cursor | Nothing to assume about events. | No token count and no failure event. |

**Trade-off:** Token counts are worth an assumption that a real run must confirm.

**Revisit when:** The adapter is first run against a real OpenCode.

## <a id="d6"></a>📜 D6: What is claimed as a capability

**Chosen:** Six capabilities; skills, hooks, tool limits, structured output are lacks · **Where:** [`src/hscaffold/extension/adapter/ai/opencode/opencode.py:121-142`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L121-L142) · **Source:** plan (assumptions), Q17

| Option | For | Against |
| --- | --- | --- |
| ✅ Claim only what Q17's reading of OpenCode's documentation shows | No guessed API; each lack names its replacement. | The harness's hooks are not wired into OpenCode. |
| Write an OpenCode plugin for hooks | Hooks would run inside the tool. | No specification describes the plugin API. |
| Map `max_turns` onto the agent's `steps` | A turn limit would hold. | It is no per-run command-line limit (follow-up). |

**Trade-off:** A smaller adapter that says what it lacks.

**Revisit when:** A later ticket takes up `steps` or plugin hooks.

## <a id="d7"></a>📜 D7: Which files the adapter owns

**Chosen:** `opencode.json` key-managed, no tool folder claimed · **Where:** [`src/hscaffold/extension/adapter/ai/opencode/opencode.py:101-103`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L101-L103) · **Source:** plan (assumptions)

| Option | For | Against |
| --- | --- | --- |
| ✅ Merge `opencode.json` key by key and own no folder | A team's own keys and plugins are left alone. | A removed harness file is not dropped by owning the folder. |
| Claim `.opencode/` | The whole folder is managed. | A person's own plugins there would be touched. |
| Replace `opencode.json` | Simpler. | A configured provider or model would be lost. |

**Trade-off:** Safety of the person's files over tidiness.

**Revisit when:** OpenCode documents a folder reserved for a harness.

## <a id="d8"></a>📜 D8: How the README describes the provider

**Chosen:** a constructor argument only, with no configuration key, and every installed tier reported as a lack · **Where:** [`src/hscaffold/extension/adapter/ai/opencode/README.md:47-50`](../../../src/hscaffold/extension/adapter/ai/opencode/README.md#L47-L50), [`src/hscaffold/extension/adapter/ai/opencode/README.md:99-101`](../../../src/hscaffold/extension/adapter/ai/opencode/README.md#L99-L101), [`src/hscaffold/extension/adapter/ai/opencode/README.md:147-150`](../../../src/hscaffold/extension/adapter/ai/opencode/README.md#L147-L150) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Describe what the code does today | The README matches the code, which the round 1 review required. | It must be rewritten when REQ-T05-10 lands the `catalogues` key. |
| Document a planned `harness.yaml` catalogues key as if it were read today | No later rewrite. | It would be false, and the review blocked on it. |
| Keep the provider wording and add a note that it is unresolved | Smaller edit. | Leaves a wrong statement beside its correction. |

**Trade-off:** a later edit in exchange for a truthful page now.

**Revisit when:** REQ-T05-10's `catalogues` key is built.

## 🧐 Assumptions behind the choices

None.
