# 🎫 T5.16: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Each adapter's catalogue returns the model T5.02 maps today, and the existing contract suite passes unchanged: acceptance criteria 1 and 6 of [TICKET.md](TICKET.md) and [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- A catalogue is data, one per provider, with a figure it does not know written `not known` ([REQ-T05-10](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), [D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)).
- What a tool lacks is reported, never silently dropped ([REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
- The convention tests of [`AGENT.md`](../../../AGENT.md): no module-level code, no `@classmethod` in `src/`, one class per file, models never log, data keys in kebab-case.
- The specifications give no reasoning values or command options, so none is invented beyond the most conservative choice (TKT-8).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the catalogue logic lives | In the base class `AiToolAdapter` | Each adapter reads its own file | The base class grows by about 150 lines |
| [📜 D2](#d2) | How the catalogue is cached | A public `catalog_cache` attribute | `functools.cache`, a module cache, a private attribute | A public attribute |
| [📜 D3](#d3) | How `_tier_models()` finds the tiers | The catalogue when there is one, else `TIER_MODELS` | `model_for_tier` reads the catalogue directly | A second source kept for Antigravity |
| [📜 D4](#d4) | What a missing setting does | A lack derived by the base class | A row in each adapter's `LACKS` | Wording lives in the base class |
| [📜 D5](#d5) | Sharing the lack text | A `_derived_lack` helper | Build the `Lack` inline twice | One more method |
| [📜 D6](#d6) | Passing the new options | Templates `REASONING_ARGUMENTS` and `TURN_ARGUMENTS` | Each adapter builds its own arguments | Two class constants per adapter |
| [📜 D7](#d7) | Splicing them in Codex and Claude Code | `extend` in Claude Code, unpacking in Codex | `extend` in both | Two styles |
| [📜 D8](#d8) | Validating `reasoning` | Match the string against `ReasoningLevel` values | Let Pydantic coerce the enum | A hand-written check |
| [📜 D9](#d9) | `None` for the new request fields | Passes through and stays `None` | Reject `None` | None, it keeps today's behaviour |
| [📜 D10](#d10) | Gemini CLI and Cursor reasoning | Report the lack, keep the budget in the catalogue | Invent a CLI option to pass it | The budget is unused today |
| [📜 D11](#d11) | Antigravity CLI | Keeps its own `TIER_MODELS` | Give it a catalogue too | A second model table remains |
| [📜 D12](#d12) | Unknown figures and package name | `not-known` and `catalog` | Guess a value, or write `catalogue` | Figures stay empty |
| [📜 D13](#d13) | Where the documentation of the adapters goes | One "Models and reasoning" section per README | Spread over existing sections | A little repeated text |

## <a id="d1"></a>📜 D1: Where the catalogue logic lives

**Chosen:** the base class reads the catalogue, gives the setting and derives the lacks · **Where:** [`src/hscaffold/adapter/ai/tool.py:564-646`](../../../src/hscaffold/adapter/ai/tool.py#L564-L646) · **Source:** read from the diff, and K11

| Option | For | Against |
| --- | --- | --- |
| ✅ In `AiToolAdapter` | An adapter only names its provider ([`code.py:77`](../../../src/hscaffold/adapter/ai/claude/code.py#L77)); AGENT.md asks for similar logic to be written once in a base class | The base class is long |
| Each adapter reads its file | Each adapter shows its own data | Four copies of the same logic, against AGENT.md |

**Trade-off:** a larger base class for four adapters that are one line each.

**Revisit when:** a provider needs a catalogue behaviour the base class cannot express.

## <a id="d2"></a>📜 D2: How the catalogue is cached

**Chosen:** the instance attribute `catalog_cache`, `None` until first read · **Where:** [`tool.py:145`](../../../src/hscaffold/adapter/ai/tool.py#L145) and [`tool.py:564-581`](../../../src/hscaffold/adapter/ai/tool.py#L564-L581) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Public instance attribute | Explicit, per instance, listed under `Attributes:` | Public |
| `functools.cache` | Short | Per the worker, forbidden by the convention tests or shares state between instances |
| A module-level cache | Simple | Module-level code is refused by `module-level-code` |
| A `_`-prefixed attribute | Private | Reported as not fitting the rules; no reason beyond that is recorded |

**Trade-off:** one public attribute that a caller could overwrite.

**Revisit when:** T5.19 fetches newer catalogues and the cache must be refreshed.

## <a id="d3"></a>📜 D3: How `_tier_models()` finds the tiers

**Chosen:** the catalogue's tiers when `CATALOG_PROVIDER` is set, otherwise `TIER_MODELS` · **Where:** [`tool.py:310-326`](../../../src/hscaffold/adapter/ai/tool.py#L310-L326) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `_tier_models()` decides | Contract fakes that override `_tier_models` and Antigravity's own table keep working; `model_for_tier` is unchanged | Two sources exist |
| `model_for_tier` reads the catalogue | One path | Breaks the fakes and Antigravity |

**Trade-off:** the old table stays as a fallback.

**Revisit when:** Antigravity gets a catalogue (see [D11](#d11)).

## <a id="d4"></a>📜 D4: What a missing reasoning setting or turn limit does

**Chosen:** the base class derives the lack from the capability the adapter does not have · **Where:** [`tool.py:604-646`](../../../src/hscaffold/adapter/ai/tool.py#L604-L646) · **Source:** K11, K14 (README)

| Option | For | Against |
| --- | --- | --- |
| ✅ Derived from `CAPABILITIES` | Antigravity reports six lacks with no source change; one wording, `REASONING_LACK` and `TURN_LACK` ([`tool.py:108-115`](../../../src/hscaffold/adapter/ai/tool.py#L108-L115)) | The reader follows the base class to see the text |
| A row in every adapter's `LACKS` | The lack sits beside the adapter | Duplicated rows; a new adapter that forgets them drops the lack silently, against REQ-T05-07 |

**Trade-off:** the review found that `lacks()` warns on every call (see the follow-ups of [EXPLAIN.md](EXPLAIN.md)).

**Revisit when:** the log level is corrected, or an adapter needs its own wording.

## <a id="d5"></a>📜 D5: Sharing the lack text between `lacks()` and `lacks_for()`

**Chosen:** a private helper `_derived_lack` · **Where:** [`tool.py:359-369`](../../../src/hscaffold/adapter/ai/tool.py#L359-L369) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper | The two methods give identical texts | One more method |
| Inline in both | No helper | Two places to keep in step |

**Trade-off:** one extra method for one source of wording.

**Revisit when:** a third caller needs another lack shape.

## <a id="d6"></a>📜 D6: Passing the reasoning level and the turn limit

**Chosen:** class constants of argument templates, filled by the base class · **Where:** [`tool.py:328-357`](../../../src/hscaffold/adapter/ai/tool.py#L328-L357), [`code.py:77-79`](../../../src/hscaffold/adapter/ai/claude/code.py#L77-L79), [`codex.py:70-72`](../../../src/hscaffold/adapter/ai/codex/codex.py#L70-L72) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Templates (`--effort {value}`) | Data in the adapter's declaration, the logic once; an adapter without the capability passes nothing | The option names are an unconfirmed assumption |
| Code in each `_headless_command` | Flexible | Repeats the "only when the request sets it" check; no alternative was named by a worker, so this is the plain one |

**Trade-off:** the options (`--effort`, `--max-turns`, `-c model_reasoning_effort=`) appear only when a request sets a level or a limit, so today's commands do not change.

**Revisit when:** the owner confirms or corrects the options.

## <a id="d7"></a>📜 D7: Splicing the arguments in Claude Code and Codex

**Chosen:** `extend` in Claude Code, unpacking in Codex's list literal · **Where:** [`code.py:292-293`](../../../src/hscaffold/adapter/ai/claude/code.py#L292-L293), [`codex.py:254-255`](../../../src/hscaffold/adapter/ai/codex/codex.py#L254-L255) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Each in its own style | Codex keeps its single list literal and its option constants; its `TURN_ARGUMENTS` is empty so it adds nothing | Two styles |
| `extend` in both | Uniform | Splits Codex's literal |

**Trade-off:** a little non-uniformity for a smaller diff.

**Revisit when:** Codex gains a turn option.

## <a id="d8"></a>📜 D8: Validating `reasoning`

**Chosen:** compare the string with the `ReasoningLevel` values and raise the model's own exception · **Where:** [`request.py:201-220`](../../../src/hscaffold/model/run/agent/request/request.py#L201-L220) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Match, as `validate_tier` does | Raises `SEAgentRequestInvalidReasoning`, as the other fields do | A hand-written check |
| Let Pydantic coerce | Less code | Pydantic's own error is not an SE exception |

**Trade-off:** a few lines for a consistent error.

**Revisit when:** the validators of the model are generated.

## <a id="d9"></a>📜 D9: `None` for `reasoning` and `max_turns`

**Chosen:** `None` passes both validators and stays `None` · **Where:** [`request.py:54-57`](../../../src/hscaffold/model/run/agent/request/request.py#L54-L57), [`request.py:222-242`](../../../src/hscaffold/model/run/agent/request/request.py#L222-L242) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Accept `None` | Defaults are unchanged (D47); `None` means the tool's default | A bad `max_turns` of `0` is still refused (`TURNS_MIN` is 1) |
| Reject `None` | Stricter | Breaks every existing request |

**Trade-off:** none worth naming.

**Revisit when:** a run must always state a limit.

## <a id="d10"></a>📜 D10: Gemini CLI and Cursor reasoning

**Chosen:** report the lack, and keep Gemini's thinking budget in its catalogue · **Where:** [`gemini.py:65-70`](../../../src/hscaffold/adapter/ai/gemini/gemini.py#L65-L70), [`cursor.py:59`](../../../src/hscaffold/adapter/ai/cursor/cursor.py#L59), [`google.yaml`](../../../src/hscaffold/catalog/data/google.yaml) · **Source:** K13, K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Lack reported, budget stored | No option is invented for the CLI; REQ-T05-07 is met | The budget (1024, 8192, 24576) is unused today |
| Invent a CLI option | The level would take effect | Nobody gave one; against TKT-8 |
| Leave the docstrings silent | Shorter | The lack would be unexplained |

**Trade-off:** the docstrings of both adapters say the setting is in the catalogue but cannot be passed.

**Revisit when:** either CLI documents an option for reasoning or turns.

## <a id="d11"></a>📜 D11: Antigravity CLI keeps its own `TIER_MODELS`

**Chosen:** no catalogue for Antigravity · **Where:** [`antigravity.py:102`](../../../src/hscaffold/adapter/ai/antigravity/antigravity.py#L102) · **Source:** the plan, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep it | TICKET.md names the four adapters of T5.02 only | A model table outside the catalogues |
| Add a fifth catalogue | One source for all | Out of the ticket's scope |

**Trade-off:** Antigravity reports six lacks through the base class with no source change, and its table is moved by a later ticket.

**Revisit when:** a ticket extends the catalogues to the sixth adapter.

## <a id="d12"></a>📜 D12: Unknown figures and the package name

**Chosen:** every turn limit, context and price is `not-known`, and the packages are `catalog` · **Where:** [`anthropic.yaml`](../../../src/hscaffold/catalog/data/anthropic.yaml), [`src/hscaffold/catalog/`](../../../src/hscaffold/catalog/README.md) · **Source:** the plan, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ `not-known`, `catalog` | None invented (TKT-8); AGENT.md wants `catalog` in identifiers | TICKET.md writes `catalogue`; the figures are empty |
| Fill figures, `catalogue` | Complete data, the ticket's spelling | Nobody measured or gave them |

**Trade-off:** the specification pages still write `catalogue` (see the follow-ups).

**Revisit when:** the owner supplies figures, or aligns the spelling.

## <a id="d13"></a>📜 D13: How the adapter READMEs are changed

**Chosen:** one "Models and reasoning" section per README, the catalogue as its own diagram node · **Where:** [`claude/README.md`](../../../src/hscaffold/adapter/ai/claude/README.md), [`gemini/README.md`](../../../src/hscaffold/adapter/ai/gemini/README.md) · **Source:** K14, K15

| Option | For | Against |
| --- | --- | --- |
| ✅ One section, diagram edited | Reasoning and lacks read together; the diagram shape is kept | The lacks table is repeated a little |
| Spread over existing sections | No new heading | Scattered |
| A page per adapter for models | Room | Not asked for |

**Trade-off:** a little repetition. K15 also lists the lack methods by name, which ties the READMEs to them.

**Revisit when:** the method names change.

## 🧐 Assumptions behind the choices

- Reasoning values (effort, reasoning effort, thinking budget 1024/8192/24576) are the owner's to confirm: supports [D6](#d6) and [D10](#d10).
- Command options `--effort`, `--max-turns` and `-c model_reasoning_effort=`, owner to confirm: supports [D6](#d6) and [D7](#d7).
- Gemini CLI cannot pass its budget, so it reports the lack: supports [D10](#d10).
- Every turn limit, context and price is `not-known`, the packages are named `catalog`: supports [D12](#d12).
- Antigravity CLI keeps `TIER_MODELS`: supports [D3](#d3) and [D11](#d11).
- `AgentRun` does not add the request's lacks to its result yet: supports [D4](#d4).
