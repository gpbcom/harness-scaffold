# 🎫 T3.31: The common layer for any AI coding tool: `AGENTS.md` and Agent Skills

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A project may now write `agents-md` in `ai-tools` of `harness.yaml`. For that entry, `hscaffold upgrade` writes `AGENTS.md` and six Agent Skills in `.agents/skills/`, and lists them in the manifest, for any AI coding tool that has no adapter.
- `AGENTS.md` carries the same rules block as the full adapters and stays within 12,000 bytes. A rule that does not fit is left out, the last first, and the block names the rules left out.
- Each skill calls `hscaffold`, never a copied script.
- The layer cannot give hooks, permissions, headless runs and seven other capabilities. Each is a lack with what replaces it, and `hscaffold doctor` warns about each one.
- When a full adapter of the project writes the same file, that file stays the full adapter's, byte for byte. A project that sets none of the new keys behaves as before.

## 🏗️ How it works

1. **The id is accepted:** `AiToolId` gains `AGENTS_MD = "agents-md"` in [`enums.py:25`](../../../src/hscaffold/model/core/config/ai/tool/enums.py#L25), and the refusal of an unknown id now tells the person to use it, in [`config.py:51`](../../../src/hscaffold/model/core/config/ai/tool/config.py#L51).
2. **The lookup builds the layer without the registry:** `AdapterLookup` returns an `AgentsMdAdapter` for that id before it asks the registry, in [`lookup.py:69`](../../../src/hscaffold/extension/adapter/lookup/lookup.py#L69). The layer is not registered, so the wizard of `init` is unchanged.
3. **The lookup leaves shared paths to the full adapters:** when the adapters found include the layer, [`lookup.py:146`](../../../src/hscaffold/extension/adapter/lookup/lookup.py#L146) calls `_leave_to_full` ([`lookup.py:82`](../../../src/hscaffold/extension/adapter/lookup/lookup.py#L82)). It gathers the paths that every other adapter of the scope writes, only if its entry has that scope and the adapter declares it, then gives them to the layer.
4. **The layer remembers them:** [`leave`](../../../src/hscaffold/extension/adapter/ai/common/md.py#L236) stores the paths, and [`_files`](../../../src/hscaffold/extension/adapter/ai/common/md.py#L197) drops them from the files the base class lists. The file set is `AGENTS.md` plus one `SKILL.md` per name of [`SKILL_NAMES`](../../../src/hscaffold/extension/adapter/ai/common/md.py#L63), built by [`_entries`](../../../src/hscaffold/extension/adapter/ai/common/md.py#L171) and placed by [`_target_path`](../../../src/hscaffold/extension/adapter/ai/common/md.py#L147).
5. **The rules block has a budget:** [`rule_layout`](../../../src/hscaffold/extension/adapter/ai/common/md.py#L245) gives an `AgentsMdRuleLayout`, whose [`BYTES_MAX`](../../../src/hscaffold/extension/adapter/ai/common/rule/layout.py#L21) is 12,000. The existing renderer, [`render.py:185-196`](../../../src/hscaffold/module/rule/render/render.py#L185-L196), cuts rules from the end until the text fits and logs which it left out. When `AGENTS.md` is left to a full adapter, `rule_layout` returns `None`.
6. **The files come from templates:** [`templates`](../../../src/hscaffold/extension/adapter/ai/common/md.py#L256) lists one template per file, found in [`AGENTS.md`](../../../src/hscaffold/conf/templates/adapter/ai/common/AGENTS.md) and the six skills of [`skills/`](../../../src/hscaffold/conf/templates/adapter/ai/common/skills/ticket-run/SKILL.md), for example `ticket-run`.
7. **The lacks are declared:** [`LACKS`](../../../src/hscaffold/extension/adapter/ai/common/md.py#L74) holds ten rows, one per capability the layer does not give, each with its replacement in the message.
8. **No run is ever started:** [`_headless_command`](../../../src/hscaffold/extension/adapter/ai/common/md.py#L211) raises `SEAdapterHeadlessUnavailable`, and [`_parse`](../../../src/hscaffold/extension/adapter/ai/common/output/output.py#L36) raises as well, since there is nothing to read.
9. **The doctor reports it:** in [`doctor.py:383`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L383) the layer is shown as present with its count of managed files and `check_available` is not called. Its lacks are warned like every adapter's, in [`doctor.py:403`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L403).

```mermaid
flowchart LR
    Y[harness.yaml ai-tools: agents-md] --> L[AdapterLookup]
    L -->|id agents-md| A[AgentsMdAdapter]
    L -->|other ids| R[Registry]
    L -->|paths of full adapters| A
    A --> F[AGENTS.md and six SKILL.md]
    A --> D[Doctor: lacks as warnings]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md`](../../../docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md) | Modified | [155](../../../docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#L155) | +1 | −1 |
| [`src/hscaffold/.graphify/graph.svg`](../../../src/hscaffold/.graphify/graph.svg) | Modified | 🔄 generated | +239288 | −238088 |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [123](../../../src/hscaffold/conf/README.md#L123), [151](../../../src/hscaffold/conf/README.md#L151) | +2 | −1 |
| [`src/hscaffold/conf/templates/adapter/ai/common/AGENTS.md`](../../../src/hscaffold/conf/templates/adapter/ai/common/AGENTS.md) | Added | [1-9](../../../src/hscaffold/conf/templates/adapter/ai/common/AGENTS.md#L1) | +9 | −0 |
| [`src/hscaffold/conf/templates/adapter/ai/common/skills/board/SKILL.md`](../../../src/hscaffold/conf/templates/adapter/ai/common/skills/board/SKILL.md) | Added | [1-11](../../../src/hscaffold/conf/templates/adapter/ai/common/skills/board/SKILL.md#L1) | +11 | −0 |
| [`src/hscaffold/conf/templates/adapter/ai/common/skills/hscaffold/SKILL.md`](../../../src/hscaffold/conf/templates/adapter/ai/common/skills/hscaffold/SKILL.md) | Added | [1-9](../../../src/hscaffold/conf/templates/adapter/ai/common/skills/hscaffold/SKILL.md#L1) | +9 | −0 |
| [`src/hscaffold/conf/templates/adapter/ai/common/skills/interview/SKILL.md`](../../../src/hscaffold/conf/templates/adapter/ai/common/skills/interview/SKILL.md) | Added | [1-30](../../../src/hscaffold/conf/templates/adapter/ai/common/skills/interview/SKILL.md#L1) | +30 | −0 |
| [`src/hscaffold/conf/templates/adapter/ai/common/skills/release/SKILL.md`](../../../src/hscaffold/conf/templates/adapter/ai/common/skills/release/SKILL.md) | Added | [1-11](../../../src/hscaffold/conf/templates/adapter/ai/common/skills/release/SKILL.md#L1) | +11 | −0 |
| [`src/hscaffold/conf/templates/adapter/ai/common/skills/ticket-plan/SKILL.md`](../../../src/hscaffold/conf/templates/adapter/ai/common/skills/ticket-plan/SKILL.md) | Added | [1-9](../../../src/hscaffold/conf/templates/adapter/ai/common/skills/ticket-plan/SKILL.md#L1) | +9 | −0 |
| [`src/hscaffold/conf/templates/adapter/ai/common/skills/ticket-run/SKILL.md`](../../../src/hscaffold/conf/templates/adapter/ai/common/skills/ticket-run/SKILL.md) | Added | [1-9](../../../src/hscaffold/conf/templates/adapter/ai/common/skills/ticket-run/SKILL.md#L1) | +9 | −0 |
| [`src/hscaffold/extension/.graphify/graph.svg`](../../../src/hscaffold/extension/.graphify/graph.svg) | Modified | 🔄 generated | +47226 | −45962 |
| [`src/hscaffold/extension/adapter/.graphify/graph.svg`](../../../src/hscaffold/extension/adapter/.graphify/graph.svg) | Modified | 🔄 generated | +39069 | −37805 |
| [`src/hscaffold/extension/adapter/README.md`](../../../src/hscaffold/extension/adapter/README.md) | Modified | [120-122](../../../src/hscaffold/extension/adapter/README.md#L120), [128](../../../src/hscaffold/extension/adapter/README.md#L128), [176-182](../../../src/hscaffold/extension/adapter/README.md#L176) | +11 | −7 |
| [`src/hscaffold/extension/adapter/ai/.graphify/graph.svg`](../../../src/hscaffold/extension/adapter/ai/.graphify/graph.svg) | Modified | 🔄 generated | +6680 | −5546 |
| [`src/hscaffold/extension/adapter/ai/README.md`](../../../src/hscaffold/extension/adapter/ai/README.md) | Modified | [188](../../../src/hscaffold/extension/adapter/ai/README.md#L188), [247](../../../src/hscaffold/extension/adapter/ai/README.md#L247), [260-263](../../../src/hscaffold/extension/adapter/ai/README.md#L260), [310](../../../src/hscaffold/extension/adapter/ai/README.md#L310), [324](../../../src/hscaffold/extension/adapter/ai/README.md#L324) | +8 | −2 |
| [`src/hscaffold/extension/adapter/ai/common/.graphify/graph.svg`](../../../src/hscaffold/extension/adapter/ai/common/.graphify/graph.svg) | Added | 🔄 generated | +1473 | −0 |
| [`src/hscaffold/extension/adapter/ai/common/README.md`](../../../src/hscaffold/extension/adapter/ai/common/README.md) | Added | [1-183](../../../src/hscaffold/extension/adapter/ai/common/README.md#L1) | +183 | −0 |
| [`src/hscaffold/extension/adapter/ai/common/__init__.py`](../../../src/hscaffold/extension/adapter/ai/common/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/adapter/ai/common/md.py`](../../../src/hscaffold/extension/adapter/ai/common/md.py) | Added | [1-268](../../../src/hscaffold/extension/adapter/ai/common/md.py#L1) | +268 | −0 |
| [`src/hscaffold/extension/adapter/ai/common/output/__init__.py`](../../../src/hscaffold/extension/adapter/ai/common/output/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/adapter/ai/common/output/output.py`](../../../src/hscaffold/extension/adapter/ai/common/output/output.py) | Added | [1-60](../../../src/hscaffold/extension/adapter/ai/common/output/output.py#L1) | +60 | −0 |
| [`src/hscaffold/extension/adapter/ai/common/rule/__init__.py`](../../../src/hscaffold/extension/adapter/ai/common/rule/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/adapter/ai/common/rule/layout.py`](../../../src/hscaffold/extension/adapter/ai/common/rule/layout.py) | Added | [1-36](../../../src/hscaffold/extension/adapter/ai/common/rule/layout.py#L1) | +36 | −0 |
| [`src/hscaffold/extension/adapter/lookup/lookup.py`](../../../src/hscaffold/extension/adapter/lookup/lookup.py) | Modified | [7](../../../src/hscaffold/extension/adapter/lookup/lookup.py#L7), [11](../../../src/hscaffold/extension/adapter/lookup/lookup.py#L11), [18-19](../../../src/hscaffold/extension/adapter/lookup/lookup.py#L18), [34-36](../../../src/hscaffold/extension/adapter/lookup/lookup.py#L34), [69-71](../../../src/hscaffold/extension/adapter/lookup/lookup.py#L69), [82-109](../../../src/hscaffold/extension/adapter/lookup/lookup.py#L82), [146-147](../../../src/hscaffold/extension/adapter/lookup/lookup.py#L146) | +40 | −3 |
| [`src/hscaffold/model/.graphify/graph.svg`](../../../src/hscaffold/model/.graphify/graph.svg) | Modified | 🔄 generated | +1 | −1 |
| [`src/hscaffold/model/core/config/.graphify/graph.svg`](../../../src/hscaffold/model/core/config/.graphify/graph.svg) | Modified | 🔄 generated | +1 | −1 |
| [`src/hscaffold/model/core/config/README.md`](../../../src/hscaffold/model/core/config/README.md) | Modified | [85](../../../src/hscaffold/model/core/config/README.md#L85), [145](../../../src/hscaffold/model/core/config/README.md#L145) | +2 | −2 |
| [`src/hscaffold/model/core/config/ai/tool/config.py`](../../../src/hscaffold/model/core/config/ai/tool/config.py) | Modified | [51](../../../src/hscaffold/model/core/config/ai/tool/config.py#L51) | +1 | −1 |
| [`src/hscaffold/model/core/config/ai/tool/enums.py`](../../../src/hscaffold/model/core/config/ai/tool/enums.py) | Modified | [17](../../../src/hscaffold/model/core/config/ai/tool/enums.py#L17), [25](../../../src/hscaffold/model/core/config/ai/tool/enums.py#L25) | +2 | −0 |
| [`src/hscaffold/module/.graphify/graph.svg`](../../../src/hscaffold/module/.graphify/graph.svg) | Modified | 🔄 generated | +55836 | −55815 |
| [`src/hscaffold/module/lifecycle/.graphify/graph.svg`](../../../src/hscaffold/module/lifecycle/.graphify/graph.svg) | Modified | 🔄 generated | +4322 | −4301 |
| [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md) | Modified | [142-143](../../../src/hscaffold/module/lifecycle/README.md#L142), [202-206](../../../src/hscaffold/module/lifecycle/README.md#L202) | +7 | −0 |
| [`src/hscaffold/module/lifecycle/doctor/doctor.py`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py) | Modified | [18](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L18), [360-363](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L360), [383-391](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L383), [removed after 381](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L381) | +14 | −2 |
| [`tests/contract/.graphify/graph.svg`](../../../tests/contract/.graphify/graph.svg) | Modified | 🔄 generated | +48053 | −43061 |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | Modified | [593-613](../../../tests/contract/README.md#L593), [737-743](../../../tests/contract/README.md#L737) | +28 | −0 |
| [`tests/contract/ai/common/output/test_output.py`](../../../tests/contract/ai/common/output/test_output.py) | Added | [1-23](../../../tests/contract/ai/common/output/test_output.py#L1) | +23 | −0 |
| [`tests/contract/ai/common/rule/test_layout.py`](../../../tests/contract/ai/common/rule/test_layout.py) | Added | [1-55](../../../tests/contract/ai/common/rule/test_layout.py#L1) | +55 | −0 |
| [`tests/contract/ai/common/test_lack.py`](../../../tests/contract/ai/common/test_lack.py) | Added | [1-26](../../../tests/contract/ai/common/test_lack.py#L1) | +26 | −0 |
| [`tests/contract/ai/common/test_md.py`](../../../tests/contract/ai/common/test_md.py) | Added | [1-148](../../../tests/contract/ai/common/test_md.py#L1) | +148 | −0 |
| [`tests/contract/ai/common/test_skill.py`](../../../tests/contract/ai/common/test_skill.py) | Added | [1-98](../../../tests/contract/ai/common/test_skill.py#L1) | +98 | −0 |
| [`tests/contract/ai/common/test_upgrade.py`](../../../tests/contract/ai/common/test_upgrade.py) | Added | [1-147](../../../tests/contract/ai/common/test_upgrade.py#L1) | +147 | −0 |
| [`tests/extension/adapter/lookup/test_common_layer.py`](../../../tests/extension/adapter/lookup/test_common_layer.py) | Added | [1-86](../../../tests/extension/adapter/lookup/test_common_layer.py#L1) | +86 | −0 |
| [`tests/model/core/config/ai/tool/test_config.py`](../../../tests/model/core/config/ai/tool/test_config.py) | Modified | [39-52](../../../tests/model/core/config/ai/tool/test_config.py#L39) | +14 | −0 |
| [`tests/model/core/config/ai/tool/test_enums.py`](../../../tests/model/core/config/ai/tool/test_enums.py) | Modified | [22](../../../tests/model/core/config/ai/tool/test_enums.py#L22), [55-66](../../../tests/model/core/config/ai/tool/test_enums.py#L55) | +13 | −0 |
| [`tests/module/lifecycle/doctor/layer/test_layer.py`](../../../tests/module/lifecycle/doctor/layer/test_layer.py) | Added | [1-106](../../../tests/module/lifecycle/doctor/layer/test_layer.py#L1) | +106 | −0 |
| **45 files** | | | **+443416** | **−430599** |
<!-- /changes -->

- [`src/hscaffold/model/core/config/ai/tool/enums.py`](../../../src/hscaffold/model/core/config/ai/tool/enums.py), [`config.py`](../../../src/hscaffold/model/core/config/ai/tool/config.py): the new id and the sentence of the refusal that names it.
- [`src/hscaffold/extension/adapter/ai/common/`](../../../src/hscaffold/extension/adapter/ai/common/md.py): the new layer, in [`md.py`](../../../src/hscaffold/extension/adapter/ai/common/md.py) (adapter, lacks, leave), [`rule/layout.py`](../../../src/hscaffold/extension/adapter/ai/common/rule/layout.py) (byte budget) and [`output/output.py`](../../../src/hscaffold/extension/adapter/ai/common/output/output.py) (a reader that always refuses). Its README is [`README.md`](../../../src/hscaffold/extension/adapter/ai/common/README.md).
- [`src/hscaffold/conf/templates/adapter/ai/common/`](../../../src/hscaffold/conf/templates/adapter/ai/common/AGENTS.md): the seven templates. The skills are [`hscaffold`](../../../src/hscaffold/conf/templates/adapter/ai/common/skills/hscaffold/SKILL.md), [`board`](../../../src/hscaffold/conf/templates/adapter/ai/common/skills/board/SKILL.md), [`interview`](../../../src/hscaffold/conf/templates/adapter/ai/common/skills/interview/SKILL.md), [`release`](../../../src/hscaffold/conf/templates/adapter/ai/common/skills/release/SKILL.md), [`ticket-plan`](../../../src/hscaffold/conf/templates/adapter/ai/common/skills/ticket-plan/SKILL.md) and [`ticket-run`](../../../src/hscaffold/conf/templates/adapter/ai/common/skills/ticket-run/SKILL.md).
- [`src/hscaffold/extension/adapter/lookup/lookup.py`](../../../src/hscaffold/extension/adapter/lookup/lookup.py), lines [`69-72`](../../../src/hscaffold/extension/adapter/lookup/lookup.py#L69-L72), [`82-108`](../../../src/hscaffold/extension/adapter/lookup/lookup.py#L82-L108) and [`146-147`](../../../src/hscaffold/extension/adapter/lookup/lookup.py#L146-L147): the one named exception to "the lookup names no adapter", so that the layer exists without a registry entry and yields to full adapters.
- [`src/hscaffold/module/lifecycle/doctor/doctor.py`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py), lines [`360-364`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L360-L364) and [`382-391`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L382-L391): the layer has no program to find, so it is reported as present.
- Tests: [`tests/contract/ai/common/`](../../../tests/contract/ai/common/test_md.py) ([`test_md.py`](../../../tests/contract/ai/common/test_md.py), [`test_lack.py`](../../../tests/contract/ai/common/test_lack.py), [`test_skill.py`](../../../tests/contract/ai/common/test_skill.py), [`test_upgrade.py`](../../../tests/contract/ai/common/test_upgrade.py), [`rule/test_layout.py`](../../../tests/contract/ai/common/rule/test_layout.py), [`output/test_output.py`](../../../tests/contract/ai/common/output/test_output.py)), [`test_common_layer.py`](../../../tests/extension/adapter/lookup/test_common_layer.py) for the lookup, [`test_layer.py`](../../../tests/module/lifecycle/doctor/layer/test_layer.py) for the doctor, and one line each in [`test_enums.py`](../../../tests/model/core/config/ai/tool/test_enums.py) and [`test_config.py`](../../../tests/model/core/config/ai/tool/test_config.py).
- Documents: the READMEs of [`adapter/`](../../../src/hscaffold/extension/adapter/README.md), [`adapter/ai/`](../../../src/hscaffold/extension/adapter/ai/README.md), [`conf/`](../../../src/hscaffold/conf/README.md), [`config/`](../../../src/hscaffold/model/core/config/README.md), [`lifecycle/`](../../../src/hscaffold/module/lifecycle/README.md) and [`tests/contract/`](../../../tests/contract/README.md), the graphify graphs beside them, and the T3.31 row of [the roadmap page](../../../docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md), which now names `ai/common/` instead of `ai/agent/md/`.

## 🧪 How to test it

```bash
uv run pytest tests/contract/ai/common tests/extension/adapter/lookup tests/module/lifecycle/doctor/layer tests/model/core/config/ai/tool -n 2
uv run pytest tests/extension/registry/test_name_list.py
uv run pytest tests -n 2 --ignore=tests/harness --ignore=tests/ci
```

The first line runs the tests of the layer, the lookup, the doctor and the id. The second is the guard test that forced the folder name to `common`. The third is the whole suite.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 17987 passed, 21 skipped.
- [mypy](tests-evidences/mypy.txt): no issues in 2666 source files.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): all checks passed, 20 files formatted.
- [Checks on develop](tests-evidences/onto-develop.txt): the code checks ran on a commit that holds `origin/develop`.
- [Ticket references](tests-evidences/ticket-refs.txt): no output, so the references resolve.
- [Plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md), [open tickets](tests-evidences/structure-with-open-tickets.txt) and [verdict](tests-evidences/verdict.json).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/extension/adapter/ai/common/README.md`](../../../src/hscaffold/extension/adapter/ai/common/README.md) | The footer link climbs seven levels from `ai/common/` and lands above the repository root: it should have six. The link rewrite missed this HTML `href`. Also, the section "Why there is a path to a full adapter" says only that the full adapters must declare the scope: add that their `ai-tools` entry must have that scope too. |
| [`src/hscaffold/module/lifecycle/doctor/doctor.py`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py), [`src/hscaffold/extension/adapter/lookup/lookup.py`](../../../src/hscaffold/extension/adapter/lookup/lookup.py) | Both branch on `isinstance(adapter, AgentsMdAdapter)`, so each names one concrete adapter. A flag on `AiToolAdapter` (`has_program`, or `yields_to_full_adapters`) would keep both free of adapter names. It is documented in `Notes:` and tested, so it is a later improvement. |
| [`src/hscaffold/extension/adapter/ai/README.md`](../../../src/hscaffold/extension/adapter/ai/README.md) | The readers table gives the format of `AgentsMdOutputReader` as "Stripped text". `_parse` raises before it reads anything, so it should say "None: never read". |
| [`src/hscaffold/extension/adapter/ai/README.md`](../../../src/hscaffold/extension/adapter/ai/README.md#L261) | Line 261 runs past 120 characters while the rest of its paragraph is wrapped there. Re-wrap it. |
| [`docs/tickets/T3.31/tests-evidences/onto-develop.txt`](tests-evidences/onto-develop.txt) | The checks ran "on the main checkout", at the shared branch's commit. Check that `checks.py` labels a ticket worktree correctly and does not call it the main checkout. |
