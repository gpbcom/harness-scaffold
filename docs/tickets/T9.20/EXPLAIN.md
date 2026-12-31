# 🎫 T9.20: The AI tool adapters tell a rate-limit answer

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- The reader of a headless run can now mark a run that ended on a rate-limit answer of its tool, so the credit check holds new agents of that provider.
- No real tool has a recorded rate-limit answer yet, so no real adapter marks one today. Each says so as a lack, with what replaces it: a rate-limited run ends as a failed run and no hold is reported from the tool.
- `hscaffold doctor` prints that lack for each installed adapter.
- The AI adapter contract suite fails an adapter that neither tells a rate-limit answer nor lists the lack.
- The next developer who records a real answer adds its patterns to that tool's reader and declares the capability.

## 🏗️ How it works

1. **The capability:** `AdapterCapability` gains `RATE_LIMIT_ANSWER`, value `rate-limit-answer`, in [`src/hscaffold/model/extension/adapter/ai/enums.py:51`](../../../src/hscaffold/model/extension/adapter/ai/enums.py#L51).
2. **The patterns:** the base reader holds `RATE_LIMIT_PATTERNS`, empty by default, in [`src/hscaffold/extension/adapter/ai/output.py:48`](../../../src/hscaffold/extension/adapter/ai/output.py#L48). No real reader sets it.
3. **The check comes first:** `read` calls the hook before it looks at the exit code or parses anything, in [`src/hscaffold/extension/adapter/ai/output.py:230-232`](../../../src/hscaffold/extension/adapter/ai/output.py#L230-L232). On a match it logs a warning that quotes no output and returns an output holding only `rate_limited=True`.
4. **The search:** `_rate_limited` searches standard output and error output for each pattern, in [`src/hscaffold/extension/adapter/ai/output.py:190-201`](../../../src/hscaffold/extension/adapter/ai/output.py#L190-L201). With no pattern it finds nothing, and `read` behaves as before from [`src/hscaffold/extension/adapter/ai/output.py:233`](../../../src/hscaffold/extension/adapter/ai/output.py#L233).
5. **The hold:** the one-shot agent call already reads the mark, reports it to the credit check with no delay and ends the call as not done, in [`src/hscaffold/engine/orchestrator/run/agent/call/call.py:420-423`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L420-L423). This ticket does not change it. With no delay, the back-off of the policy applies, from 30 s up to 600 s, in [`src/hscaffold/model/engine/orchestrator/limit/credit/policy/policy.py:31-32`](../../../src/hscaffold/model/engine/orchestrator/limit/credit/policy/policy.py#L31-L32).
6. **The lack:** an adapter that cannot tell the answer has a `LACKS` row for it. `lacks()` turns each row into a `Lack`, in [`src/hscaffold/extension/adapter/ai/tool.py:1173`](../../../src/hscaffold/extension/adapter/ai/tool.py#L1173).
7. **The report:** `hscaffold doctor` prints each lack's message as a warning, in [`src/hscaffold/module/lifecycle/doctor/doctor.py:657-660`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L657-L660). The message ends with the replacement.
8. **The guard:** `check_rate_limit` compares what the adapter declares, what its reader can tell (`tells_rate_limit`, [`src/hscaffold/extension/adapter/ai/output.py:207-213`](../../../src/hscaffold/extension/adapter/ai/output.py#L207-L213)) and what it lists, in [`tests/contract/ai/contract.py:143-159`](../../../tests/contract/ai/contract.py#L143-L159).

```mermaid
flowchart TD
    run[Headless run ends] --> match{A rate-limit pattern matches?}
    match -- yes --> marked[Output with only rate_limited set]
    match -- no --> normal[Exit code check, then parse]
    marked --> call[One-shot call reports it to the credit check]
    call --> hold[CreditPolicy back-off]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/technical/guides/adapter.md`](../../../docs/technical/guides/adapter.md) | Modified | [281-286](../../../docs/technical/guides/adapter.md#L281), [366-367](../../../docs/technical/guides/adapter.md#L366) | +8 | −2 |
| [`docs/technical/interfaces/ai-tool.md`](../../../docs/technical/interfaces/ai-tool.md) | Modified | [44](../../../docs/technical/interfaces/ai-tool.md#L44), [160-184](../../../docs/technical/interfaces/ai-tool.md#L160) | +26 | −1 |
| [`src/hscaffold/extension/adapter/ai/README.md`](../../../src/hscaffold/extension/adapter/ai/README.md) | Modified | [194-215](../../../src/hscaffold/extension/adapter/ai/README.md#L194), [removed after 300](../../../src/hscaffold/extension/adapter/ai/README.md#L300) | +22 | −6 |
| [`src/hscaffold/extension/adapter/ai/antigravity/README.md`](../../../src/hscaffold/extension/adapter/ai/antigravity/README.md) | Modified | [111](../../../src/hscaffold/extension/adapter/ai/antigravity/README.md#L111), [120](../../../src/hscaffold/extension/adapter/ai/antigravity/README.md#L120), [175](../../../src/hscaffold/extension/adapter/ai/antigravity/README.md#L175) | +3 | −2 |
| [`src/hscaffold/extension/adapter/ai/antigravity/antigravity.py`](../../../src/hscaffold/extension/adapter/ai/antigravity/antigravity.py) | Modified | [53](../../../src/hscaffold/extension/adapter/ai/antigravity/antigravity.py#L53), [153-158](../../../src/hscaffold/extension/adapter/ai/antigravity/antigravity.py#L153) | +7 | −1 |
| [`src/hscaffold/extension/adapter/ai/claude/README.md`](../../../src/hscaffold/extension/adapter/ai/claude/README.md) | Modified | [323](../../../src/hscaffold/extension/adapter/ai/claude/README.md#L323), [355-357](../../../src/hscaffold/extension/adapter/ai/claude/README.md#L355) | +4 | −3 |
| [`src/hscaffold/extension/adapter/ai/claude/claude.py`](../../../src/hscaffold/extension/adapter/ai/claude/claude.py) | Modified | [39-40](../../../src/hscaffold/extension/adapter/ai/claude/claude.py#L39), [77](../../../src/hscaffold/extension/adapter/ai/claude/claude.py#L77), [85-86](../../../src/hscaffold/extension/adapter/ai/claude/claude.py#L85), [101](../../../src/hscaffold/extension/adapter/ai/claude/claude.py#L101), [205-212](../../../src/hscaffold/extension/adapter/ai/claude/claude.py#L205) | +14 | −3 |
| [`src/hscaffold/extension/adapter/ai/codex/README.md`](../../../src/hscaffold/extension/adapter/ai/codex/README.md) | Modified | [185](../../../src/hscaffold/extension/adapter/ai/codex/README.md#L185), [274](../../../src/hscaffold/extension/adapter/ai/codex/README.md#L274) | +2 | −1 |
| [`src/hscaffold/extension/adapter/ai/codex/codex.py`](../../../src/hscaffold/extension/adapter/ai/codex/codex.py) | Modified | [70-71](../../../src/hscaffold/extension/adapter/ai/codex/codex.py#L70), [173-178](../../../src/hscaffold/extension/adapter/ai/codex/codex.py#L173) | +8 | −2 |
| [`src/hscaffold/extension/adapter/ai/common/README.md`](../../../src/hscaffold/extension/adapter/ai/common/README.md) | Modified | [52](../../../src/hscaffold/extension/adapter/ai/common/README.md#L52), [147](../../../src/hscaffold/extension/adapter/ai/common/README.md#L147) | +2 | −1 |
| [`src/hscaffold/extension/adapter/ai/common/md.py`](../../../src/hscaffold/extension/adapter/ai/common/md.py) | Modified | [136-140](../../../src/hscaffold/extension/adapter/ai/common/md.py#L136) | +5 | −0 |
| [`src/hscaffold/extension/adapter/ai/cursor/README.md`](../../../src/hscaffold/extension/adapter/ai/cursor/README.md) | Modified | [289](../../../src/hscaffold/extension/adapter/ai/cursor/README.md#L289), [293-294](../../../src/hscaffold/extension/adapter/ai/cursor/README.md#L293) | +3 | −2 |
| [`src/hscaffold/extension/adapter/ai/cursor/cursor.py`](../../../src/hscaffold/extension/adapter/ai/cursor/cursor.py) | Modified | [56](../../../src/hscaffold/extension/adapter/ai/cursor/cursor.py#L56), [161-166](../../../src/hscaffold/extension/adapter/ai/cursor/cursor.py#L161) | +7 | −1 |
| [`src/hscaffold/extension/adapter/ai/gemini/README.md`](../../../src/hscaffold/extension/adapter/ai/gemini/README.md) | Modified | [241](../../../src/hscaffold/extension/adapter/ai/gemini/README.md#L241), [276](../../../src/hscaffold/extension/adapter/ai/gemini/README.md#L276) | +2 | −1 |
| [`src/hscaffold/extension/adapter/ai/gemini/gemini.py`](../../../src/hscaffold/extension/adapter/ai/gemini/gemini.py) | Modified | [36-37](../../../src/hscaffold/extension/adapter/ai/gemini/gemini.py#L36), [62-63](../../../src/hscaffold/extension/adapter/ai/gemini/gemini.py#L62), [85](../../../src/hscaffold/extension/adapter/ai/gemini/gemini.py#L85), [149-154](../../../src/hscaffold/extension/adapter/ai/gemini/gemini.py#L149) | +11 | −2 |
| [`src/hscaffold/extension/adapter/ai/opencode/README.md`](../../../src/hscaffold/extension/adapter/ai/opencode/README.md) | Modified | [138](../../../src/hscaffold/extension/adapter/ai/opencode/README.md#L138) | +1 | −0 |
| [`src/hscaffold/extension/adapter/ai/opencode/opencode.py`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py) | Modified | [59-60](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L59), [156-161](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L156) | +8 | −2 |
| [`src/hscaffold/extension/adapter/ai/output.py`](../../../src/hscaffold/extension/adapter/ai/output.py) | Modified | [5](../../../src/hscaffold/extension/adapter/ai/output.py#L5), [8](../../../src/hscaffold/extension/adapter/ai/output.py#L8), [29-30](../../../src/hscaffold/extension/adapter/ai/output.py#L29), [34-39](../../../src/hscaffold/extension/adapter/ai/output.py#L34), [48](../../../src/hscaffold/extension/adapter/ai/output.py#L48), [190-202](../../../src/hscaffold/extension/adapter/ai/output.py#L190), [207-214](../../../src/hscaffold/extension/adapter/ai/output.py#L207), [220](../../../src/hscaffold/extension/adapter/ai/output.py#L220), [224-225](../../../src/hscaffold/extension/adapter/ai/output.py#L224), [230-232](../../../src/hscaffold/extension/adapter/ai/output.py#L230) | +38 | −6 |
| [`src/hscaffold/model/extension/adapter/ai/enums.py`](../../../src/hscaffold/model/extension/adapter/ai/enums.py) | Modified | [30](../../../src/hscaffold/model/extension/adapter/ai/enums.py#L30), [51](../../../src/hscaffold/model/extension/adapter/ai/enums.py#L51) | +2 | −0 |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | Modified | [129-134](../../../tests/contract/README.md#L129) | +6 | −0 |
| [`tests/contract/ai/catalog/conftest.py`](../../../tests/contract/ai/catalog/conftest.py) | Modified | [35](../../../tests/contract/ai/catalog/conftest.py#L35), [49](../../../tests/contract/ai/catalog/conftest.py#L49), [63](../../../tests/contract/ai/catalog/conftest.py#L63), [77-78](../../../tests/contract/ai/catalog/conftest.py#L77) | +5 | −4 |
| [`tests/contract/ai/common/test_lack.py`](../../../tests/contract/ai/common/test_lack.py) | Modified | [21](../../../tests/contract/ai/common/test_lack.py#L21) | +1 | −0 |
| [`tests/contract/ai/contract.py`](../../../tests/contract/ai/contract.py) | Modified | [143-159](../../../tests/contract/ai/contract.py#L143) | +17 | −0 |
| [`tests/contract/ai/fake/blind_ai_tool.py`](../../../tests/contract/ai/fake/blind_ai_tool.py) | Added | [1-22](../../../tests/contract/ai/fake/blind_ai_tool.py#L1) | +22 | −0 |
| [`tests/contract/ai/fake/claim_ai_tool.py`](../../../tests/contract/ai/fake/claim_ai_tool.py) | Added | [1-25](../../../tests/contract/ai/fake/claim_ai_tool.py#L1) | +25 | −0 |
| [`tests/contract/ai/fake/tool.py`](../../../tests/contract/ai/fake/tool.py) | Modified | [5](../../../tests/contract/ai/fake/tool.py#L5), [7](../../../tests/contract/ai/fake/tool.py#L7), [10](../../../tests/contract/ai/fake/tool.py#L10), [34-40](../../../tests/contract/ai/fake/tool.py#L34), [47-66](../../../tests/contract/ai/fake/tool.py#L47), [69-72](../../../tests/contract/ai/fake/tool.py#L69), [114](../../../tests/contract/ai/fake/tool.py#L114) | +35 | −10 |
| [`tests/contract/ai/opencode/test_lacks.py`](../../../tests/contract/ai/opencode/test_lacks.py) | Modified | [38](../../../tests/contract/ai/opencode/test_lacks.py#L38), [47](../../../tests/contract/ai/opencode/test_lacks.py#L47), [80-89](../../../tests/contract/ai/opencode/test_lacks.py#L80) | +12 | −1 |
| [`tests/contract/ai/test_contract.py`](../../../tests/contract/ai/test_contract.py) | Modified | [41-43](../../../tests/contract/ai/test_contract.py#L41) | +3 | −0 |
| [`tests/contract/ai/test_failures.py`](../../../tests/contract/ai/test_failures.py) | Modified | [15-16](../../../tests/contract/ai/test_failures.py#L15), [53-56](../../../tests/contract/ai/test_failures.py#L53), [60-89](../../../tests/contract/ai/test_failures.py#L60) | +36 | −1 |
| [`tests/extension/adapter/ai/antigravity/test_lacks.py`](../../../tests/extension/adapter/ai/antigravity/test_lacks.py) | Modified | [57-64](../../../tests/extension/adapter/ai/antigravity/test_lacks.py#L57), [119-134](../../../tests/extension/adapter/ai/antigravity/test_lacks.py#L119) | +24 | −0 |
| [`tests/extension/adapter/ai/claude/claude/desktop/test_desktop.py`](../../../tests/extension/adapter/ai/claude/claude/desktop/test_desktop.py) | Modified | [50-55](../../../tests/extension/adapter/ai/claude/claude/desktop/test_desktop.py#L50) | +6 | −2 |
| [`tests/extension/adapter/ai/claude/claude/test_tool.py`](../../../tests/extension/adapter/ai/claude/claude/test_tool.py) | Modified | [18](../../../tests/extension/adapter/ai/claude/claude/test_tool.py#L18), [47](../../../tests/extension/adapter/ai/claude/claude/test_tool.py#L47), [50](../../../tests/extension/adapter/ai/claude/claude/test_tool.py#L50), [53-62](../../../tests/extension/adapter/ai/claude/claude/test_tool.py#L53) | +13 | −3 |
| [`tests/extension/adapter/ai/codex/test_lacks.py`](../../../tests/extension/adapter/ai/codex/test_lacks.py) | Modified | [15](../../../tests/extension/adapter/ai/codex/test_lacks.py#L15), [28](../../../tests/extension/adapter/ai/codex/test_lacks.py#L28), [42-57](../../../tests/extension/adapter/ai/codex/test_lacks.py#L42) | +18 | −0 |
| [`tests/extension/adapter/ai/cursor/test_headless.py`](../../../tests/extension/adapter/ai/cursor/test_headless.py) | Modified | [136-138](../../../tests/extension/adapter/ai/cursor/test_headless.py#L136), [145](../../../tests/extension/adapter/ai/cursor/test_headless.py#L145) | +4 | −1 |
| [`tests/extension/adapter/ai/cursor/test_lacks.py`](../../../tests/extension/adapter/ai/cursor/test_lacks.py) | Modified | [50](../../../tests/extension/adapter/ai/cursor/test_lacks.py#L50), [58-73](../../../tests/extension/adapter/ai/cursor/test_lacks.py#L58) | +17 | −0 |
| [`tests/extension/adapter/ai/gemini/test_lacks.py`](../../../tests/extension/adapter/ai/gemini/test_lacks.py) | Modified | [19](../../../tests/extension/adapter/ai/gemini/test_lacks.py#L19), [26](../../../tests/extension/adapter/ai/gemini/test_lacks.py#L26), [35](../../../tests/extension/adapter/ai/gemini/test_lacks.py#L35), [42-57](../../../tests/extension/adapter/ai/gemini/test_lacks.py#L42), [104](../../../tests/extension/adapter/ai/gemini/test_lacks.py#L104), [110](../../../tests/extension/adapter/ai/gemini/test_lacks.py#L110) | +21 | −3 |
| [`tests/extension/adapter/ai/gemini/test_scopes.py`](../../../tests/extension/adapter/ai/gemini/test_scopes.py) | Modified | [52](../../../tests/extension/adapter/ai/gemini/test_scopes.py#L52) | +1 | −0 |
| [`tests/extension/adapter/ai/output/limited_reader.py`](../../../tests/extension/adapter/ai/output/limited_reader.py) | Added | [1-32](../../../tests/extension/adapter/ai/output/limited_reader.py#L1) | +32 | −0 |
| [`tests/extension/adapter/ai/output/test_limit.py`](../../../tests/extension/adapter/ai/output/test_limit.py) | Added | [1-75](../../../tests/extension/adapter/ai/output/test_limit.py#L1) | +75 | −0 |
| [`tests/model/extension/adapter/ai/test_enums.py`](../../../tests/model/extension/adapter/ai/test_enums.py) | Modified | [32](../../../tests/model/extension/adapter/ai/test_enums.py#L32), [62-64](../../../tests/model/extension/adapter/ai/test_enums.py#L62) | +4 | −0 |
| [`tests/module/lifecycle/doctor/layer/test_layer.py`](../../../tests/module/lifecycle/doctor/layer/test_layer.py) | Modified | [76](../../../tests/module/lifecycle/doctor/layer/test_layer.py#L76) | +1 | −1 |
| [`tests/module/lifecycle/doctor/rate/test_lack.py`](../../../tests/module/lifecycle/doctor/rate/test_lack.py) | Added | [1-41](../../../tests/module/lifecycle/doctor/rate/test_lack.py#L1) | +41 | −0 |
| **42 files** | | | **+592** | **−62** |
<!-- /changes -->

- [`src/hscaffold/model/extension/adapter/ai/enums.py`](../../../src/hscaffold/model/extension/adapter/ai/enums.py): the new member at line [`51`](../../../src/hscaffold/model/extension/adapter/ai/enums.py#L51) and its docstring line at [`30`](../../../src/hscaffold/model/extension/adapter/ai/enums.py#L30).
- [`src/hscaffold/extension/adapter/ai/output.py`](../../../src/hscaffold/extension/adapter/ai/output.py): the patterns, the `_rate_limited` hook, `tells_rate_limit` and the early return in `read`, lines [`190-232`](../../../src/hscaffold/extension/adapter/ai/output.py#L190-L232). The class docstring records that the patterns come only from recorded answers and that outputs are never logged.
- The six headless adapters each gain the row as the last of `LACKS`: [`src/hscaffold/extension/adapter/ai/claude/claude.py:205-212`](../../../src/hscaffold/extension/adapter/ai/claude/claude.py#L205-L212), [`src/hscaffold/extension/adapter/ai/codex/codex.py:173-178`](../../../src/hscaffold/extension/adapter/ai/codex/codex.py#L173-L178), [`src/hscaffold/extension/adapter/ai/gemini/gemini.py:149-154`](../../../src/hscaffold/extension/adapter/ai/gemini/gemini.py#L149-L154), [`src/hscaffold/extension/adapter/ai/cursor/cursor.py:161-166`](../../../src/hscaffold/extension/adapter/ai/cursor/cursor.py#L161-L166), [`src/hscaffold/extension/adapter/ai/antigravity/antigravity.py:153-158`](../../../src/hscaffold/extension/adapter/ai/antigravity/antigravity.py#L153-L158), [`src/hscaffold/extension/adapter/ai/opencode/opencode.py:156-161`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L156-L161). [`src/hscaffold/extension/adapter/ai/claude/claude.py`](../../../src/hscaffold/extension/adapter/ai/claude/claude.py) had no `LACKS` before, and takes the capability out of its all-but set at [`100-104`](../../../src/hscaffold/extension/adapter/ai/claude/claude.py#L100-L104). [`src/hscaffold/extension/adapter/ai/gemini/gemini.py`](../../../src/hscaffold/extension/adapter/ai/gemini/gemini.py) takes it out of its `CAPABILITIES` at [`85`](../../../src/hscaffold/extension/adapter/ai/gemini/gemini.py#L85).
- [`src/hscaffold/extension/adapter/ai/common/md.py`](../../../src/hscaffold/extension/adapter/ai/common/md.py): the common layer gets its own wording at [`src/hscaffold/extension/adapter/ai/common/md.py:136-140`](../../../src/hscaffold/extension/adapter/ai/common/md.py#L136-L140), since it starts no run.
- [`docs/technical/interfaces/ai-tool.md`](../../../docs/technical/interfaces/ai-tool.md): the new "Rate-limit answers" section, lines [`160-183`](../../../docs/technical/interfaces/ai-tool.md#L160-L183). [`docs/technical/guides/adapter.md`](../../../docs/technical/guides/adapter.md): the sample adapter lists the lack, lines [`281-286`](../../../docs/technical/guides/adapter.md#L281-L286), and its counts become nine and fourteen.
- [`src/hscaffold/extension/adapter/ai/README.md`](../../../src/hscaffold/extension/adapter/ai/README.md) and the READMEs of the seven adapter folders ([`src/hscaffold/extension/adapter/ai/claude/README.md`](../../../src/hscaffold/extension/adapter/ai/claude/README.md), [`src/hscaffold/extension/adapter/ai/codex/README.md`](../../../src/hscaffold/extension/adapter/ai/codex/README.md), [`src/hscaffold/extension/adapter/ai/gemini/README.md`](../../../src/hscaffold/extension/adapter/ai/gemini/README.md), [`src/hscaffold/extension/adapter/ai/cursor/README.md`](../../../src/hscaffold/extension/adapter/ai/cursor/README.md), [`src/hscaffold/extension/adapter/ai/antigravity/README.md`](../../../src/hscaffold/extension/adapter/ai/antigravity/README.md), [`src/hscaffold/extension/adapter/ai/opencode/README.md`](../../../src/hscaffold/extension/adapter/ai/opencode/README.md), [`src/hscaffold/extension/adapter/ai/common/README.md`](../../../src/hscaffold/extension/adapter/ai/common/README.md)): the lack and its replacement. The first also gains a diagram of the read, lines [`204-215`](../../../src/hscaffold/extension/adapter/ai/README.md#L204-L215), and loses a duplicated heading. [`tests/contract/README.md`](../../../tests/contract/README.md) names the new check at [`129`](../../../tests/contract/README.md#L129).
- [`tests/extension/adapter/ai/output/test_limit.py`](../../../tests/extension/adapter/ai/output/test_limit.py) with [`tests/extension/adapter/ai/output/limited_reader.py`](../../../tests/extension/adapter/ai/output/limited_reader.py): a stand-in reader with patterns, the only place a mark is produced, lines [`16`](../../../tests/extension/adapter/ai/output/test_limit.py#L16) onwards.
- [`tests/contract/ai/contract.py`](../../../tests/contract/ai/contract.py), [`tests/contract/ai/test_contract.py`](../../../tests/contract/ai/test_contract.py) (lines [`41-42`](../../../tests/contract/ai/test_contract.py#L41-L42)), [`tests/contract/ai/test_failures.py`](../../../tests/contract/ai/test_failures.py) (lines [`68-88`](../../../tests/contract/ai/test_failures.py#L68-L88)) and the fakes [`tests/contract/ai/fake/tool.py`](../../../tests/contract/ai/fake/tool.py), [`tests/contract/ai/fake/blind_ai_tool.py`](../../../tests/contract/ai/fake/blind_ai_tool.py) and [`tests/contract/ai/fake/claim_ai_tool.py`](../../../tests/contract/ai/fake/claim_ai_tool.py): the contract check and two broken adapters it must refuse.
- [`tests/module/lifecycle/doctor/rate/test_lack.py`](../../../tests/module/lifecycle/doctor/rate/test_lack.py): the doctor prints the lack and its replacement. The remaining test files only update the expected lack and capability lists for the new row.

## 🧪 How to test it

The reader's mark, the contract suite and the doctor report:

```bash
uv run pytest tests/extension/adapter/ai/output/test_limit.py tests/contract/ai tests/module/lifecycle/doctor/rate -n 2
```

The guide's sample adapter against the contract:

```bash
uv run pytest tests/contract/guide -n 2
```

## 🧾 Evidence

- [Verdict](tests-evidences/verdict.json): every check that ran passed.
- [Onto develop](tests-evidences/onto-develop.txt): the checks ran on the ticket's changes merged onto `origin/develop` `db9ba4a8f028`.
- [pytest](tests-evidences/pytest.txt): 55178 passed, 67 skipped, 44 xfailed (harness and CI tests left out).
- [mypy](tests-evidences/mypy.txt): no issues in 8562 source files.
- [ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [ruff format](tests-evidences/ruff-format.txt): passed.
- [Ticket references](tests-evidences/ticket-refs.txt): passed.
- [Plan view](tests-evidences/plan-view.txt): passed.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit with T9.21 and T9.22. The verdict records this check as skipped, with no other ticket open.

## 🧐 Assumptions accepted

- [TICKET.md](TICKET.md) line 56: the agent output has a rate-limit field and no delay field, so the credit check's own back-off applies to a marked answer. This agrees with [`src/hscaffold/engine/orchestrator/run/agent/call/call.py:420-423`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L420-L423) and with the corrected pages.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/extension/adapter/ai/cursor/README.md`](../../../src/hscaffold/extension/adapter/ai/cursor/README.md) [`src/hscaffold/extension/adapter/ai/antigravity/README.md`](../../../src/hscaffold/extension/adapter/ai/antigravity/README.md) [`src/hscaffold/extension/adapter/ai/claude/README.md`](../../../src/hscaffold/extension/adapter/ai/claude/README.md) | The edited lack counts are still incomplete, an error carried over from before this ticket. Cursor's README says `lacks()` "returns all six", and Antigravity's says it "lists seven lacks", but both also return the skill-invocation lack and the five default desktop lacks (see [`tests/extension/adapter/ai/cursor/test_lacks.py`](../../../tests/extension/adapter/ai/cursor/test_lacks.py)). Claude's README says it "has every capability ... but the rate-limit answer", but it also lacks scheduled-run and conversation. Count all the lacks, or drop the counts. |
| [`tests/contract/ai/fake/tool.py`](../../../tests/contract/ai/fake/tool.py) [`tests/contract/ai/fake/blind_ai_tool.py`](../../../tests/contract/ai/fake/blind_ai_tool.py) [`tests/contract/ai/fake/claim_ai_tool.py`](../../../tests/contract/ai/fake/claim_ai_tool.py) | The fakes pick the new capability by its string value (`"rate-limit-answer"`) through comprehensions, because the tests were written before the enum member existed. Now that `AdapterCapability.RATE_LIMIT_ANSWER` exists, use it directly and drop the "picked out by value" note. |
| [`tests/module/lifecycle/doctor/rate/test_lack.py`](../../../tests/module/lifecycle/doctor/rate/test_lack.py) | The module-level `_rate_limit_lack` function and the `REPLACEMENT` constant could be a helper of [`tests/module/lifecycle/doctor/helpers.py`](../../../tests/module/lifecycle/doctor/helpers.py), or a fixture. This is optional, since only one file uses them. |
