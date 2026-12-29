# 🎫 T9.36: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- One bundle both desktop apps install from, with no hooks and no command skills ([REQ-T10-09](../../specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md), [D60](../../specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md)).
- One confirmation before the install, and a wheel whose checksum differs is not installed ([REQ-T13-11](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md), [NFR-SEC-09](../../specs/05-non-functional/security.md#measure)).
- Nothing is written without the person's approval ([D49](../../specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)).
- The same behaviour on Windows, macOS and Linux ([NFR-PLAT-01](../../specs/05-non-functional/platforms.md#measure)), and other install channels unchanged ([D17](../../specs/06-decisions/distribution/d17-install-channels.md), [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [NFR-MAINT-10](../../specs/05-non-functional/maintainability.md#measure)).
- Models are Pydantic, without logging or class methods ([D37](../../specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md), [`AGENT.md`](../../../AGENT.md)).
- No publishing and no workflow change in this ticket ([TICKET.md](TICKET.md), [PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the bundle is split between the two tools | One plugin with a manifest per tool | One plugin per tool | Duplicate manifest and MCP files |
| [📜 D2](#d2) | Who verifies the wheel and installs it | Shipped [`wheel.py`](../../../packaging/marketplaces/wheel.py) | `uv tool install` from the index | A program in the bundle |
| [📜 D3](#d3) | Where the checksum and the wheel come from | Checksum file as input | A workflow change in this ticket | No pipeline call yet |
| [📜 D4](#d4) | How the setup writes the approved answers | Outside file, copied after the yes | Write `harness.yaml` first | Two names for one path |
| [📜 D5](#d5) | Where the missing-engine message lives | Paragraph in each template | No message | Fourteen copies |
| [📜 D6](#d6) | How the root manifest is modelled | Subclass | A field on `PluginManifest` | Model choice in the check |
| [📜 D7](#d7) | How the MCP file is modelled | Models | A plain dictionary | Extra model files |
| [📜 D8](#d8) | Whether the check takes its names from the builder | Own constants | Read the builder's constants | Names written twice |
| [📜 D9](#d9) | How an earlier build is replaced | Read, remove, write | Write over | Not atomic |
| [📜 D10](#d10) | Which download addresses the script accepts | Both schemes | `https://` only | HTTP allowed |
| [📜 D11](#d11) | How to fix the mypy typing of the check tests | Wider annotations | `typing.cast` | Less precise signature |
| [📜 D12](#d12) | How the wheel tests narrow a recorded call's arguments | Inline assert | A `_argv` helper | Repeated lines |
| [📜 D13](#d13) | How to document the variables and exit codes | One table | One section per script | Repeated script names |
| [📜 D14](#d14) | Which page the D49 link points to | Link under `product/` | Link under `vision/` | None of substance |

## <a id="d1"></a>📜 D1: How the bundle is split between the two tools

**Chosen:** one bundle, one catalogue, one plugin with a manifest per tool · **Where:** [`packaging/marketplaces/plugin.py:357-411`](../../../packaging/marketplaces/plugin.py#L357-L411) · **Source:** plan and specification

| Option | For | Against |
| --- | --- | --- |
| ✅ One plugin, two manifests and two MCP files | [REQ-T10-09](../../specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md) asks for one bundle both apps install from; skills are written once. | Some files are near duplicates (two manifests, two MCP files), driven by the layouts. |
| One plugin per tool, as T9.13 built | Each tool's folder holds only its own files. | [REQ-T10-09](../../specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md) and [D60](../../specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md) now ask for one bundle, and every fix would be made twice. |

**Trade-off:** two files of each kind in one folder, in exchange for one tree to build, check and publish.

**Revisit when:** a tool needs a layout the shared folder cannot hold.

## <a id="d2"></a>📜 D2: Who verifies the wheel and installs it

**Chosen:** a standard-library script shipped in the install skill · **Where:** [`packaging/marketplaces/wheel.py:195-240`](../../../packaging/marketplaces/wheel.py#L195-L240) · **Source:** plan, K11

| Option | For | Against |
| --- | --- | --- |
| ✅ [`wheel.py`](../../../packaging/marketplaces/wheel.py) with `wheel.json` | The order settings, installer, download, digest, install is code with tests ([`tests/packaging/marketplace/wheel/test_wheel.py:107`](../../../tests/packaging/marketplace/wheel/test_wheel.py#L107)); it runs before the engine exists and with no shell ([NFR-PLAT-01](../../specs/05-non-functional/platforms.md#measure)). | A second program ships in the bundle, and the person needs Python through `uv` or `python3`. |
| Instructions for the agent to run `uv tool install` from the package index, as the earlier template did | No script to ship or test. | Nothing compares a checksum, which [NFR-SEC-09](../../specs/05-non-functional/security.md#measure) and [REQ-T13-11](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md) require. |

**Trade-off:** a shipped script and its own tests, so the checksum gate is deterministic.

**Revisit when:** the tools themselves can pin a wheel's SHA-256 in one command line on all platforms.

## <a id="d3"></a>📜 D3: Where the checksum and the wheel come from

**Chosen:** the builder takes the release's `SHA256SUMS` as an input, and the address is the release of the version · **Where:** [`packaging/marketplaces/plugin.py:254-278`](../../../packaging/marketplaces/plugin.py#L254-L278) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Read `SHA256SUMS`, download from the GitHub release | Matches the address form of [`packaging/homebrew/formula.py:45`](../../../packaging/homebrew/formula.py#L45); the builder computes nothing and no workflow changes. | The build fails without a checksum file, and nothing calls the builder in a workflow yet (left to T9.70). |
| Change the release workflow to call the builder now | [REQ-T10-09](../../specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md) says the release pipeline writes the checksum. | The ticket's area holds no workflow file, and publishing is T9.70. |

**Trade-off:** the pipeline call is deferred.

**Revisit when:** T9.70 publishes the bundle.

## <a id="d4"></a>📜 D4: How the setup writes the approved answers

**Chosen:** a file outside the project, copied to the project's `harness.yaml` only after the yes · **Where:** [`packaging/marketplaces/setup.md.template:58-82`](../../../packaging/marketplaces/setup.md.template#L58-L82) · **Source:** plan and read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Temporary file, then copy after approval | Nothing is in the project before the yes ([D49](../../specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)); `init --config` replays only the folder's own file. | Two paths share the name `<answers>`, and the preview is written by the agent (see the follow-ups). |
| Write `harness.yaml` in the project before asking | One path only. | It writes in the project before approval, against [D49](../../specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md). |

**Trade-off:** a slightly confusing two-step instruction.

**Revisit when:** the engine gains a read-only preview of a replay.

## <a id="d5"></a>📜 D5: Where the missing-engine message lives

**Chosen:** the same paragraph in each of the 14 command skill templates, with no template version bump · **Where:** [`src/hscaffold/conf/templates/adapter/ai/command/tickets-run.md:6`](../../../src/hscaffold/conf/templates/adapter/ai/command/tickets-run.md#L6) · **Source:** plan, K13

| Option | For | Against |
| --- | --- | --- |
| ✅ A paragraph in every template | Each skill is self-contained and reads right when opened alone ([`tests/contract/ai/skill/run/test_missing.py:23-32`](../../../tests/contract/ai/skill/run/test_missing.py#L23-L32)). | The same text exists 14 times, and projects see a template change at their next upgrade. |
| No message: let the command fail | Changes no template, the reading [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) favours. | A teammate sees only a command-not-found error, against criterion 14 of the ticket. |

**Trade-off:** repeated text across templates.

**Revisit when:** the templates gain a shared include, or the wording has to change often.

## <a id="d6"></a>📜 D6: How the root manifest is modelled

**Chosen:** `AgentPluginManifest` subclasses `PluginManifest` and adds `extensions` · **Where:** [`src/hscaffold/model/core/packaging/marketplace/agent/agent.py:14-36`](../../../src/hscaffold/model/core/packaging/marketplace/agent/agent.py#L14-L36) · **Source:** plan, K09

| Option | For | Against |
| --- | --- | --- |
| ✅ A subclass | The six shared keys and validators are written once ([`AGENT.md`](../../../AGENT.md), similar logic once); Claude's manifest still refuses `extensions`. | [`check.py`](../../../packaging/marketplaces/check.py) must pick the model by whether the layout names an onboarding skill. |
| An optional `extensions` field on `PluginManifest` | One class. | Claude's manifest would accept a key that its format does not document. |

**Trade-off:** one more class and folder.

**Revisit when:** a third manifest format appears.

## <a id="d7"></a>📜 D7: How the MCP file is modelled

**Chosen:** `McpServer` and `McpDocument`, frozen and refusing unknown keys, with the alias `mcpServers` · **Where:** [`src/hscaffold/model/core/packaging/marketplace/mcp/mcp.py:15-27`](../../../src/hscaffold/model/core/packaging/marketplace/mcp/mcp.py#L15-L27) · **Source:** plan, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Two Pydantic models | `extra="forbid"` refuses an `env` key ([`src/hscaffold/model/core/packaging/marketplace/server/server.py:25-28`](../../../src/hscaffold/model/core/packaging/marketplace/server/server.py#L25-L28)), so no credential reaches the file; follows [D37](../../specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md). | Two folders and their exceptions, and one key that is not kebab-case ([D38](../../specs/06-decisions/technical/d38-kebab-case-data-names.md) covers the engine's own keys). |
| Write a plain dictionary | Less code. | Nothing checks the file, and [`AGENT.md`](../../../AGENT.md) forbids public methods returning dictionaries. |

**Trade-off:** more files for a small document.

**Revisit when:** the tools document further server settings.

## <a id="d8"></a>📜 D8: Whether the check takes its names from the builder

**Chosen:** [`check.py`](../../../packaging/marketplaces/check.py) declares its own skill, server and settings constants · **Where:** [`packaging/marketplaces/check.py:62-72`](../../../packaging/marketplaces/check.py#L62-L72) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate constants | The check states what a correct bundle is, independently of the builder. | The names are written twice ([`packaging/marketplaces/plugin.py:84-88`](../../../packaging/marketplaces/plugin.py#L84-L88)); a rename must change both. |
| Read them from the builder class that `main()` already loads | Written once. | A wrong constant in the builder would also pass the check. |

**Trade-off:** duplication; no worker or the plan gives the reason, so it is an open point.

**Revisit when:** the names change, or the two drift apart.

## <a id="d9"></a>📜 D9: How an earlier build is replaced

**Chosen:** read every input first, then remove only `.claude-plugin/` and the plugin folder · **Where:** [`packaging/marketplaces/plugin.py:375-409`](../../../packaging/marketplaces/plugin.py#L375-L409) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Read, remove two folders, write | A refused input leaves the earlier build whole; no stale file survives and other content of the folder stays. | A failure while writing leaves a partial bundle. |
| Write over the existing files | Nothing is deleted. | A skill removed from the bundle, such as an old command skill, would stay in it. |

**Trade-off:** no atomic replacement.

**Revisit when:** the folder is published from while it is being built.

## <a id="d10"></a>📜 D10: Which download addresses the script accepts

**Chosen:** `https://` and `http://` · **Where:** [`packaging/marketplaces/wheel.py:40`](../../../packaging/marketplaces/wheel.py#L40) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Both schemes | The plan pins it, and the tests serve the wheel from a local HTTP server ([`tests/packaging/marketplace/wheel/stand_in_server.py:36-38`](../../../tests/packaging/marketplace/wheel/stand_in_server.py#L36-L38)); the SHA-256 still guards the content. | A settings file with a plain HTTP address is followed. |
| `https://` only | Closes a downgrade. | The reviewer left it to a later ticket, since it needs a plan change. |

**Trade-off:** plain HTTP stays possible; the builder only writes https addresses.

**Revisit when:** the follow-up is planned.

## <a id="d11"></a>📜 D11: How to fix the mypy typing of the check tests

**Chosen:** type `entries` as `List[JsonValue]` and the stand-in server as `Dict[str, JsonValue]` · **Where:** [`tests/packaging/marketplace/test_check.py:89-90`](../../../tests/packaging/marketplace/test_check.py#L89-L90) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Wider annotations | Matches `JsonValue`'s invariant containers with no cast or ignore; the server annotation is at [`tests/packaging/marketplace/test_check.py:416`](../../../tests/packaging/marketplace/test_check.py#L416). | The helper no longer says that each entry is a dictionary. |
| `typing.cast` at the two entries | Keeps the precise signature. | A cast checks nothing. |
| `Sequence` or a `TypeVar` for the entries | Accepts narrower lists. | More typing machinery for a test helper. |
| A `type: ignore` comment | One line. | Hides later errors on the same line. |

**Trade-off:** a less precise helper signature in a test.

**Revisit when:** the helper needs to read into an entry.

## <a id="d12"></a>📜 D12: How the wheel tests narrow a recorded call's arguments

**Chosen:** `assert isinstance(argv, list)` inline, before slicing or indexing · **Where:** [`tests/packaging/marketplace/wheel/test_wheel.py:87-89`](../../../tests/packaging/marketplace/wheel/test_wheel.py#L87-L89) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline assert | Checks the type at run time and needs no new file. | Two extra lines in each of two tests ([`tests/packaging/marketplace/wheel/test_wheel.py:278-280`](../../../tests/packaging/marketplace/wheel/test_wheel.py#L278-L280)). |
| A private helper `_argv` returning `List[str]` | One place for the check. | One more method. K03 also reported this as its choice, but no such helper is in the delivered file. |
| A `TypedDict` or model class as the record type | Types every key. | Adds a class and a file ([`AGENT.md`](../../../AGENT.md), one class per file). |
| `typing.cast` at each use | No extra statement of checks. | A cast checks nothing at run time. |

**Trade-off:** a repeated assert in two tests.

**Revisit when:** more tests read the record.

## <a id="d13"></a>📜 D13: How to document the variables and exit codes

**Chosen:** one table of exit codes per script, after one table of variables · **Where:** [`packaging/marketplaces/README.md:176-194`](../../../packaging/marketplaces/README.md#L176-L194) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ One table across the scripts | Scripts compare at a glance, [`wheel.py`](../../../packaging/marketplaces/wheel.py)'s codes 0 to 3 included. | The script name repeats on each row. |
| Keep the single paragraph for [`plugin.py`](../../../packaging/marketplaces/plugin.py) and [`check.py`](../../../packaging/marketplaces/check.py) only | Shorter. | [`wheel.py`](../../../packaging/marketplaces/wheel.py)'s four codes would be undocumented. |
| One section per script | No repeated name. | Longer, and harder to compare. |

**Trade-off:** a repeated column.

**Revisit when:** a script gains many codes.

## <a id="d14"></a>📜 D14: Which page the D49 link points to

**Chosen:** the page under `product/` · **Where:** [`packaging/marketplaces/README.md:54`](../../../packaging/marketplaces/README.md#L54) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ `product/`, the real file | The link resolves. | The folder follows the page, not the topic. |
| `vision/`, as first drafted | None in this repository. | No page is there, so the link would be broken. |

**Trade-off:** none beyond following the page's folder.

**Revisit when:** the decision page moves.

## 🧐 Assumptions behind the choices

- The desktop apps read the same plugin; this is not tested in each app (T9.70): supports [D1](#d1).
- `extensions.com.openai.onboardingSkill` is read as the namespace `com.openai`: supports [D6](#d6).
- The wheel URL is the v<version> GitHub release, and no workflow changes: supports [D3](#d3).
- (Proposed) items, the teammate's message among them, are taken as written: supports [D5](#d5).
- `hscaffold mcp serve` is only declared (T9.35): supports [D7](#d7).
