# 🎫 T3.02: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Each adapter owns the layout of its instruction file, and no module holds code for one tool: [REQ-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md) and acceptance criterion 3 of [TICKET.md](TICKET.md). The review found a breach in round 1, which this ticket fixed.
- Nothing is rendered for a tool that is not chosen (criterion 2), and a shortened render names what was cut (criterion 6), both from [BR-F7-04](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md).
- A language's rules appear only when its pack is chosen, and the engine is not changed to add a language: [BR-F7-05](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md) and [REQ-T02-01](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md).
- A pack or an adapter never imports another pack or adapter, and no data is hard-coded in Python (`layer-imports`, `pack-adapter-imports` and "Data and enums" in [AGENT.md](../../../AGENT.md)).
- Under "Internal Helpers Methods" every method starts with an underscore, so a public method needs the second banner ([AGENT.md](../../../AGENT.md), "File shape").
- Rendering twice gives the same file, so the block is placed between markers ([`layout.py:58`](../../../src/hscaffold/module/rule/render/layout/layout.py#L58)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where a tool's layout lives | In its adapter, through `rule_layout()` | A registry of layouts in `module/` | The adapter base imports `RuleLayout` from `module/` |
| [📜 D2](#d2) | How the renderer gets the layouts | An `offered` parameter on `layout()` and `renderings()`, injection kept for tests | An `adopt(adapters)` method on `RuleRender` | One more optional parameter on two methods |
| [📜 D3](#d3) | The base `rule_layout()` | Returns `None` | Abstract method | A tool with no layout is skipped with a warning, not refused |
| [📜 D4](#d4) | The layout's tool ID and path | String literals | Import the adapter's constants | Values written twice, guarded by a test |
| [📜 D5](#d5) | Banner of `rule_layout()` in Cursor and Gemini | A new Publicly Exposed Methods banner | Put it under Internal Helpers | A few more lines |
| [📜 D6](#d6) | Where the pack rules are written | A YAML catalogue per pack | Rules written in Python | Two small catalogue classes |

## <a id="d1"></a>📜 D1: Where a tool's layout lives

**Chosen:** each adapter returns its own layout · **Where:** [`tool.py:474`](../../../src/hscaffold/adapter/ai/tool.py#L474), [`code.py:302`](../../../src/hscaffold/adapter/ai/claude/code.py#L302), [`codex.py:259`](../../../src/hscaffold/adapter/ai/codex/codex.py#L259), [`cursor.py:241`](../../../src/hscaffold/adapter/ai/cursor/cursor.py#L241), [`gemini.py:206`](../../../src/hscaffold/adapter/ai/gemini/gemini.py#L206) · **Source:** FIX-K14+K22+K02+K03+K23, after the blocking finding of round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ `rule_layout()` on the adapter | Each tool's code stays in its adapter (REQ-T05-01). `RuleRender` imports no adapter ([`render.py:1-13`](../../../src/hscaffold/module/rule/render/render.py#L1-L13)). A third-party adapter can bring its own layout | The base adapter now imports `RuleLayout` from `module/` ([`tool.py:32`](../../../src/hscaffold/adapter/ai/tool.py#L32)). The review checked that `layer-imports` and `pack-adapter-imports` still pass |
| A registry of layouts in `module/` | One place to read all layouts | It puts code for each tool in a module, which criterion 3 forbids, and a new tool would change the engine |

**Trade-off:** one new dependency from the adapter base to an engine interface, which the layouts already used.

**Revisit when:** a second hook of the same kind appears, and the adapter base would be better served by one shared "what a tool brings" object.

## <a id="d2"></a>📜 D2: How the renderer gets the layouts

**Chosen:** `layout()` and `renderings()` take an `offered` sequence, and `RuleRender.layouts` stays `None` unless layouts are injected · **Where:** [`render.py:36-51`](../../../src/hscaffold/module/rule/render/render.py#L36-L51), [`render.py:84-98`](../../../src/hscaffold/module/rule/render/render.py#L84-L98), [`render.py:128-170`](../../../src/hscaffold/module/rule/render/render.py#L128-L170) · **Source:** FIX-K14+K22+K02+K03+K23

| Option | For | Against |
| --- | --- | --- |
| ✅ `offered` parameter, built by the callers ([`render.py:208`](../../../src/hscaffold/module/setup/generation/step/render/render.py#L208), [`scope_render.py:127`](../../../src/hscaffold/module/lifecycle/upgrade/scope_render.py#L127)) | No state to mutate. No adapter imported by `RuleRender`. Injected layouts still let tests use stand-ins ([`stand_in_layout.py`](../../../tests/module/rule/render/stand_in_layout.py), [`limited_layout.py`](../../../tests/module/rule/render/limited_layout.py)) | One extra optional parameter on two methods |
| An `adopt(adapters)` method on `RuleRender`, fed by the steps (one worker's first design) | A single call from each step | A mutable layout list in a renderer a step shares between calls |
| Pass the adapters to `RuleRender` and let it call `rule_layout()` | The renderer finds layouts itself | It would know about adapters and the toolset; a worker's other alternative was to have it load them through the `Toolset` |
| Collect the layouts in the caller and pass them to the constructor | Simple | The adapters are loaded per scope at render time, after the renderer is built |

**Trade-off:** a bare `RuleRender()` call with neither injected nor offered layouts renders nothing and logs a `WARNING` ([`render.py:97`](../../../src/hscaffold/module/rule/render/render.py#L97)), which the reviewer accepted because no `src/` caller does it.

**Revisit when:** the follow-up that computes the offered layouts once per render is done: the parameter could then move to the constructor.

## <a id="d3"></a>📜 D3: The base `rule_layout()` returns `None`

**Chosen:** a concrete method returning `None` · **Where:** [`tool.py:474`](../../../src/hscaffold/adapter/ai/tool.py#L474) · **Source:** FIX-K14+K22+K02+K03+K23

| Option | For | Against |
| --- | --- | --- |
| ✅ Returns `None` | Non-breaking for every adapter and stand-in. A tool with no rules file is skipped with a warning ([`render.py:97`](../../../src/hscaffold/module/rule/render/render.py#L97)), as [REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) asks for what a tool lacks | A new adapter that forgets it is not caught at class creation |
| Abstract method | Every adapter must decide | Breaks every adapter and stand-in at once, including those with no rules file |

**Trade-off:** forgetting the override shows up only as a warning.

**Revisit when:** every first-party and stand-in adapter has a layout, or the contract suite can require it.

## <a id="d4"></a>📜 D4: The layout's tool ID and path are string literals

**Chosen:** `"claude-code"`, `"codex"` and `"AGENTS.md"`, `"cursor"`, `"gemini"` and `"GEMINI.md"` written in the layouts · **Where:** [`claude/rule/layout.py:19`](../../../src/hscaffold/adapter/ai/claude/rule/layout.py#L19), [`codex/rule/layout.py:19`](../../../src/hscaffold/adapter/ai/codex/rule/layout.py#L19), [`cursor/rule/layout.py:26`](../../../src/hscaffold/adapter/ai/cursor/rule/layout.py#L26), [`gemini/rule/layout.py:19`](../../../src/hscaffold/adapter/ai/gemini/rule/layout.py#L19) · **Source:** K10, K11, K12, K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Literals | The adapter imports its layout, so the layout importing the adapter would be a circular import | The values are written twice. Only [`test_layout.py:40`](../../../tests/contract/ai/rule/test_layout.py#L40) checks the ID against the adapter |
| Import the adapter's `ClassVar`s | One source of truth | Circular import |
| A lazy import inside a function | One source of truth | `import-placement` forbids an import inside a function ([AGENT.md](../../../AGENT.md)) |
| A shared constants module | One source of truth, no cycle | Not chosen by a worker, and the reason is not recorded. Open point |

**Trade-off:** drift is caught by a test, not by the structure. The review asked for the Claude Code, Cursor and Gemini docstrings to say why, as the Codex one does ([`codex/rule/layout.py:14`](../../../src/hscaffold/adapter/ai/codex/rule/layout.py#L14)).

**Revisit when:** a fifth adapter is added, or a shared constants module is wanted for the IDs and file names.

## <a id="d5"></a>📜 D5: Cursor and Gemini get a second banner

**Chosen:** a Publicly Exposed Methods banner at the end of the class · **Where:** [`cursor.py:238`](../../../src/hscaffold/adapter/ai/cursor/cursor.py#L238), [`gemini.py:203`](../../../src/hscaffold/adapter/ai/gemini/gemini.py#L203) · **Source:** FIX-K14+K22+K02+K03+K23

| Option | For | Against |
| --- | --- | --- |
| ✅ New banner | `rule_layout()` is public, and `internal-helper-names` requires an underscore under the Internal banner | A few extra lines in two files |
| Put it under Internal Helpers | No new banner | Breaks the underscore rule |

**Trade-off:** none beyond the lines.

**Revisit when:** never expected: it follows [AGENT.md](../../../AGENT.md).

## <a id="d6"></a>📜 D6: The pack rules are in a YAML catalogue

**Chosen:** `rules.yaml` per pack, read by a catalogue class · **Where:** [`catalog.py:65-82`](../../../src/hscaffold/pack/python/rule/catalog.py#L65-L82), [`rules.yaml`](../../../src/hscaffold/pack/python/rule/rules.yaml), [`typescript/rule/rules.yaml`](../../../src/hscaffold/pack/typescript/rule/rules.yaml) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ YAML catalogue | [AGENT.md](../../../AGENT.md) keeps data in YAML catalogues. A pack adds rules without code. Each enforcer path is built from the family and name ([line 79](../../../src/hscaffold/pack/python/rule/catalog.py#L79)) | A catalogue class per pack, and the file must match the scanner templates |
| Rules written in Python | None recorded | Hard-codes data, which AGENT.md forbids |

**Trade-off:** a rule's name must match its template file, which [`test_catalog.py`](../../../tests/pack/python/rule/test_catalog.py) is there to check.

**Revisit when:** T3.23 and T3.26 (rules in any language, rule packs) set a shared catalogue format.

**Open point:** why the convention suite is shipped as `.tpl` templates copied into the project, rather than as an installed package, is not recorded in the plan or by a worker.

## 🧐 Assumptions behind the choices

- `Toolset.adapters(config, scope, scope)` loads every configured tool, and `RuleRender` filters by the chosen tools and by file: supports [D2](#d2).
- A tool with no layout gets a `WARNING` and nothing rendered, and both callers in `src/` always pass the layouts: supports [D2](#d2) and [D3](#d3).
