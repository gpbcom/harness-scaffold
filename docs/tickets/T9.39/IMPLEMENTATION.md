# 🎫 T9.39: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The harness's keys are merged and the team's keys, order and TOML comments kept ([TICKET.md](TICKET.md), criteria 1 to 8).
- Every MCP server is shown, checked and approved before it is written; no literal credential is written ([TICKET.md](TICKET.md), criteria 9 to 15).
- A project that sets none of the new keys behaves as before ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- A second run changes no file ([reliability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)); the same bytes on Windows, macOS and Linux ([platforms](../../specs/05-non-functional/platforms.md#measure)); no secret in output or logs ([security](../../specs/05-non-functional/security.md#measure)).
- New dependencies must be on the licence allow-list ([licences](../../specs/05-non-functional/licences-of-dependencies.md)).
- Data belongs in the catalogues, shared logic in a base class, and each folder holds five Python files at most ([AGENT.md](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the manifest says a file is key-managed | `keys` is `None` for a file managed whole, a list (even empty) otherwise | Decide from the key-managed catalogue alone | A key-managed entry may carry `"keys": []` |
| [📜 D2](#d2) | What the manifest records for a key-managed file | One `ManagedKey` with a value hash per leaf and per list item, plus the digest of the part | One digest of the harness's part | A longer manifest |
| [📜 D3](#d3) | Where the merge and the MCP review are wired | Inside `Generation.generate` | Wire them into each flow, adoption and install included | Generation now does more and depends on two more collaborators |
| [📜 D4](#d4) | Which handlers merge the two formats | `TomlSettingsFile` subclasses `SettingsFile`, `KeyManagedFile` picks by suffix | Two independent handlers | The TOML class depends on the JSON class's protected hooks |
| [📜 D5](#d5) | How TOML is written with the team's comments kept | `tomlkit`, checked by reading back with `tomllib` | A writer from plain data, such as `tomli-w` | A new runtime dependency |
| [📜 D6](#d6) | Where the list of key-managed files lives | A `key-managed-files` section of `app.yaml`, beside each adapter's `KEY_MANAGED_PATHS` | Derive it from the adapters only | The paths are written twice |
| [📜 D7](#d7) | Where answers to MCP findings are recorded | `.hscaffold/mcp-answers.json` per scope, keyed by server digest, kind and subject | Ask every time | One more file, which uninstall leaves behind |
| [📜 D8](#d8) | What happens to a finding nobody can answer, and to a credential | A literal credential refuses the whole batch; without a terminal, a file with an unanswered finding is left out | Write it and warn | A non-interactive run writes fewer files |
| [📜 D9](#d9) | How per-server tool lists are reported | A `tool-list` key in the catalogue (Codex only) and a lack sentence in `McpToolList` | A new adapter capability | The lack is known to the MCP check, not to the adapters |
| [📜 D10](#d10) | How uninstall treats a file that holds only the harness's part | Delete it when the digest of its parsed content equals the entry's hash | `SettingsFile.remove_keys` deletes a file left with only empty mappings | One more parse per key-managed file; TOML comments do not count as team content |
| [📜 D11](#d11) | How the upgrade previews a key-managed file | Merge a copy in a temporary folder and compare with it | An in-memory merge method on the handlers | A temporary file per key-managed file |
| [📜 D12](#d12) | How an `extend` override of TOML is merged | Its own `tomlkit` walk in `OverrideFolder`, checked against the plain deep merge | Reuse `TomlSettingsFile`'s merge | A second TOML walk |
| [📜 D13](#d13) | How the K33 uninstall cases are tested | One parametrised pair built from an entry with `keys` `[]` | Two separate tests, or a new empty part in the file's `HARNESS` constant | Compact over explicit |
| [📜 D14](#d14) | How the README words the manifest keys | An empty list marks key-managed, `None` marks whole, and `exclude_none` leaves `None` out | Keep saying that an empty list is left out | One more sentence |
| [📜 D15](#d15) | Where TOML appears in the override section | In the format list, the replace-mode parse check and the suffix rule | Mention TOML only in the MCP bullet | More places to update |
| [📜 D16](#d16) | How the lifecycle README describes what diagnosis writes | Name the one write and say the team's MCP files are only read | Keep "writes nothing", or move the recording to its own bullet | A longer bullet |

## <a id="d1"></a>📜 D1: How the manifest says a file is key-managed

**Chosen:** `keys` is `None` for a file managed whole, a list (even empty) otherwise · **Where:** [`model/engine/managed/manifest/entry/entry.py:45`](../../../src/hscaffold/model/engine/managed/manifest/entry/entry.py#L45) · **Source:** K33, [PLAN.md](PLAN.md) assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ `keys` `None` or a list, tested with `keys is not None` | Existing manifests and files managed whole stay byte for byte (D47); a file whose harness part is `{"mcpServers": {}}` is still key-managed | Two meanings rest on the difference between absent and empty |
| The catalogue alone | No new state in the manifest | Cannot tell a file managed whole before T9.39 from a key-managed one, so the switch could not be announced or handled |
| Do not write a file whose harness part is empty | No empty case to handle | Changes today's behaviour (D47), as the shipped MCP templates are written now |

**Trade-off:** An empty `keys` list in some manifests, to keep every earlier manifest readable unchanged.

**Revisit when:** A later manifest version states the management mode in its own field.

## <a id="d2"></a>📜 D2: What the manifest records for a key-managed file

**Chosen:** One `ManagedKey` with a value hash per leaf and per list item, plus the digest of the part · **Where:** [`engine/managed/file/settings/settings.py:512`](../../../src/hscaffold/engine/managed/file/settings/settings.py#L512) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ One key per leaf | Drift names the changed key (acceptance criterion 4); uninstall removes only values that are unchanged | The manifest grows with the harness's keys; a list item's name carries its JSON |
| One digest of the part | Small manifest | Cannot name the changed key, which criterion 4 requires |

**Trade-off:** Manifest size for precision.

**Revisit when:** A harness part grows large enough to matter against the [performance measure](../../specs/05-non-functional/performance.md#measure).

## <a id="d3"></a>📜 D3: Where the merge and the MCP review are wired

**Chosen:** Inside `Generation.generate` · **Where:** [`engine/managed/generation/generation.py:309`](../../../src/hscaffold/engine/managed/generation/generation.py#L309) · **Source:** K23, [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ `Generation.generate` | Install, adoption, upgrade and setup share it, so no caller changes and no writer can skip the review | The review also runs for flows that bring no server, and `generate` can now raise the review's errors |
| Each flow calls them | Each flow controls its own questions | Several places to keep in step; a new writer could skip the check |

**Trade-off:** A heavier `Generation` for one place that enforces the rules.

**Revisit when:** A writer needs to merge without review.

## <a id="d4"></a>📜 D4: Which handlers merge the two formats

**Chosen:** `TomlSettingsFile` subclasses `SettingsFile`, `KeyManagedFile` picks by suffix · **Where:** [`engine/managed/file/toml/toml.py:21`](../../../src/hscaffold/engine/managed/file/toml/toml.py#L21) · **Source:** [PLAN.md](PLAN.md), K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Subclass and override hooks | Key naming, hashing, drift and removal are written once, as AGENT.md asks for shared logic; a TOML value and a JSON value hash the same | `_load` and `_merge_dicts` behave differently in the subclass, and the merge is edited in place on a copy |
| Independent handlers | Each reads on its own | Duplicates the key and drift logic |

**Trade-off:** Coupling to the base class for one implementation of the key rules.

**Revisit when:** A third format with a very different model.

## <a id="d5"></a>📜 D5: How TOML is written with the team's comments kept

**Chosen:** `tomlkit`, checked by reading back with `tomllib` · **Where:** [`pyproject.toml:30`](../../../pyproject.toml#L30) · **Source:** [PLAN.md](PLAN.md), K18

| Option | For | Against |
| --- | --- | --- |
| ✅ `tomlkit` (MIT) | Keeps order, comments and formatting; MIT is on the [allow-list](../../specs/05-non-functional/licences-of-dependencies.md) | One more package to ship and track; a merge it cannot write back is refused |
| Writing from plain data | Smaller | Comments and layout are lost, which criterion 3 forbids |

**Trade-off:** A dependency for criterion 3. The specifications name no library.

**Revisit when:** The standard library can write TOML and keep comments.

## <a id="d6"></a>📜 D6: Where the list of key-managed files lives

**Chosen:** A `key-managed-files` section of `app.yaml`, beside each adapter's `KEY_MANAGED_PATHS` · **Where:** [`conf/app.yaml:7206-7215`](../../../src/hscaffold/conf/app.yaml#L7206-L7215) · **Source:** [PLAN.md](PLAN.md), K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Catalogue in `app.yaml` with a test against the adapters | Data belongs in the catalogues (AGENT.md, D38); it also holds the servers key and tool list key | Duplication, held together by a test |
| Adapters only | One declaration | The format and servers keys would be Python data, and the engine would have to reach the adapters |

**Trade-off:** Duplication guarded by a test.

**Revisit when:** The adapter interface grows a way to declare format and servers key.

## <a id="d7"></a>📜 D7: Where answers to MCP findings are recorded

**Chosen:** `.hscaffold/mcp-answers.json` per scope, keyed by server digest, kind and subject · **Where:** [`engine/managed/generation/scan/mcp/answer/answer.py:138`](../../../src/hscaffold/engine/managed/generation/scan/mcp/answer/answer.py#L138) · **Source:** [PLAN.md](PLAN.md) assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate answers file | An unchanged entry is not asked again and a changed one is (criterion 15) | Not covered by the manifest or by uninstall (see follow-ups) |
| Record nothing | Nothing to clean up | Fails criterion 15 |

**Trade-off:** A file to maintain, the most conservative place the planner found as no specification names one.

**Revisit when:** A specification gives a place for recorded answers.

## <a id="d8"></a>📜 D8: What happens to a finding nobody can answer, and to a credential

**Chosen:** A literal credential refuses the whole batch; without a terminal, a file with an unanswered finding is left out · **Where:** [`engine/managed/generation/scan/mcp/mcp.py:585-626`](../../../src/hscaffold/engine/managed/generation/scan/mcp/mcp.py#L585-L626) · **Source:** [PLAN.md](PLAN.md), K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse or leave out | No unanswered finding and no literal credential is ever written (REQ-T13-14, REQ-T08-03) | CI needs a recorded answer before such a server is written |
| Write with a warning | The run completes fully | Writes what nobody approved (BR-F3-08) |

**Trade-off:** Fewer files written in CI in exchange for no unapproved write.

**Revisit when:** Packs bring servers (T9.47) and CI needs a way to pre-approve them.

## <a id="d9"></a>📜 D9: How per-server tool lists are reported

**Chosen:** A `tool-list` key in the catalogue (Codex only) and a lack sentence in `McpToolList` · **Where:** [`engine/managed/generation/scan/mcp/mcp.py:544`](../../../src/hscaffold/engine/managed/generation/scan/mcp/mcp.py#L544) · **Source:** [PLAN.md](PLAN.md) assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Catalogue key | No change to the Claude, Gemini and OpenCode adapters; REQ-T13-14 names only Codex's `enabled_tools` | A tool gaining a list needs a catalogue edit; nothing writes a pack's list yet |
| New `AdapterCapability` | Lacks reported like other capabilities | Touches every adapter |

**Trade-off:** A narrower mechanism for one tool.

**Revisit when:** T9.47 writes pack servers into files.

## <a id="d10"></a>📜 D10: How uninstall treats a file that holds only the harness's part

**Chosen:** Delete it when the digest of its parsed content equals the entry's hash · **Where:** [`module/lifecycle/uninstall/uninstall.py:171`](../../../src/hscaffold/module/lifecycle/uninstall/uninstall.py#L171) · **Source:** K33

| Option | For | Against |
| --- | --- | --- |
| ✅ Digest check in uninstall | The rule stays in the flow and the handlers are unchanged; handles a part with no key | An extra parse; a file with only the harness's part and team comments is deleted with its comments |
| Teach `remove_keys` | One place removes | Changes the handlers' behaviour for every caller |
| Leave an empty-part file | No code | Leaves a file the harness created, against [BR-F3-06](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md) as the plan reads it |

**Trade-off:** Comments alone do not keep a file.

**Revisit when:** A team reports losing comments, or comments are to count as content.

## <a id="d11"></a>📜 D11: How the upgrade previews a key-managed file

**Chosen:** Merge a copy in a temporary folder and compare with it · **Where:** [`module/lifecycle/upgrade/upgrade.py:330`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L330) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Temporary copy | The preview runs the same code as the write, with no new handler method | Disk writes during a preview, and merge errors are logged and fall back to the bare render |
| In-memory merge | No temporary files | A second entry point to keep equal to `upgrade` |

**Trade-off:** Some disk work for one merge path. Why the copy was preferred is not recorded.

**Revisit when:** The preview misses the [5 second budget](../../specs/05-non-functional/performance.md#measure).

## <a id="d12"></a>📜 D12: How an `extend` override of TOML is merged

**Chosen:** Its own `tomlkit` walk in `OverrideFolder`, checked against the plain deep merge · **Where:** [`engine/managed/override/override.py:357`](../../../src/hscaffold/engine/managed/override/override.py#L357) · **Source:** read from the diff, [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Own walk in `override.py` | Appends every override item, as the JSON and YAML extend does; a result that differs from the plain merge is refused | Two TOML merges to maintain |
| Reuse the settings merge | One walk | It appends only missing items, which differs from how `extend` appends; why reuse was not chosen is not recorded |

**Trade-off:** Duplication for the override's own append rule. Open point: the reason was not recorded.

**Revisit when:** The two merges drift apart or a shared base is worth extracting.

## <a id="d13"></a>📜 D13: How the K33 uninstall cases are tested

**Chosen:** One parametrised pair built from an entry with `keys` `[]` · **Where:** [`tests/module/lifecycle/uninstall/key/test_key.py`](../../../tests/module/lifecycle/uninstall/key/test_key.py) · **Source:** K33

| Option | For | Against |
| --- | --- | --- |
| ✅ One parametrised pair | Compact; existing parametrised cases are untouched | The two cases share one test name |
| Separate tests | Each case is named | More repeated setup |
| Extend the `HARNESS` constant | Reuses the fixtures | Changes the existing cases |

**Trade-off:** Readability of names for less code.

**Revisit when:** The two cases start to need different assertions.

## <a id="d14"></a>📜 D14: How the README words the manifest keys

**Chosen:** An empty list marks key-managed, `None` marks whole, and `exclude_none` leaves `None` out · **Where:** [`engine/managed/README.md`](../../../src/hscaffold/engine/managed/README.md) · **Source:** K28

| Option | For | Against |
| --- | --- | --- |
| ✅ Describe both markers | Matches the entry model and its test | A longer section |
| Keep the old prose | No edit | False since K33 |

**Trade-off:** Length for accuracy.

**Revisit when:** The marker changes.

## <a id="d15"></a>📜 D15: Where TOML appears in the override section

**Chosen:** In the format list, the replace-mode parse check and the suffix rule · **Where:** [`engine/managed/README.md:439-450`](../../../src/hscaffold/engine/managed/README.md#L439-L450) · **Source:** K28

| Option | For | Against |
| --- | --- | --- |
| ✅ All three places | The section is complete for every format the code merges | One sentence still says JSON or YAML only (see follow-ups) |
| MCP bullet only | A smaller edit | The override section would contradict the code |

**Trade-off:** A few more lines to keep in step.

**Revisit when:** A further override format is added.

## <a id="d16"></a>📜 D16: How the lifecycle README describes what diagnosis writes

**Chosen:** Name the one write and say the team's MCP files are only read · **Where:** [`module/lifecycle/README.md:122-124`](../../../src/hscaffold/module/lifecycle/README.md#L122-L124) · **Source:** K31

| Option | For | Against |
| --- | --- | --- |
| ✅ Name the write in the bullet | Accurate where the old claim was false | Longer; does not name the other writes of `doctor()` (see follow-ups) |
| Keep the old bullet | Short | The check flags it as false |
| A separate bullet | Shorter bullets | Splits one claim in two |

**Trade-off:** Brevity for accuracy.

**Revisit when:** `doctor()` gains further writes.

## 🧐 Assumptions behind the choices

None.
