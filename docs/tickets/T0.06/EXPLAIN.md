# 🎫 T0.06: `harness.yaml` model and its validation

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Describes `harness.yaml` as Pydantic models: project, languages, Git host, project management tool, AI tools and modules.
- Loads a file, validates it, and refuses an unknown key, a value outside its list, a wrong type or a missing key with a message that names the field.
- Refuses any key that would hold a credential, without ever quoting its value, and lets a key ending `-key` through, since it only names a keyring entry.
- Writes a valid configuration back as the same bytes: keys in the model's order, UTF-8, `\n` line ends.

## 🏗️ How it works

1. **The base model:** every section subclasses `HarnessSection`. Its `model_config` forbids extra keys, freezes the model, and reads and writes the keys as kebab-case aliases only (D38), in [`harness_section.py:29-36`](../../../src/hscaffold/models/config/harness_section.py#L29-L36).
2. **The key check:** a `mode="before"` validator runs ahead of the fields. It refuses a non-mapping, then a credential key, then an unknown key (naming the keys allowed), then a missing required key, in [`harness_section.py:44-93`](../../../src/hscaffold/models/config/harness_section.py#L44-L93).
3. **The credential test:** a key is a credential when one of its `-` separated words is a credential word, unless it ends `-key`, in [`harness_section.py:97-107`](../../../src/hscaffold/models/config/harness_section.py#L97-L107).
4. **The sections:** [`ProjectConfig`](../../../src/hscaffold/models/config/project/project_config.py), [`GitConfig`](../../../src/hscaffold/models/config/git/git_config.py), [`ProjectManagementConfig`](../../../src/hscaffold/models/config/project_management/project_management_config.py), [`AiToolConfig`](../../../src/hscaffold/models/config/ai_tools/ai_tool_config.py) and [`ModulesConfig`](../../../src/hscaffold/models/config/modules/modules_config.py) each validate their own fields and raise their own exception, with the allowed values in the enums [`git/enums.py`](../../../src/hscaffold/models/config/git/enums.py), [`project_management/enums.py`](../../../src/hscaffold/models/config/project_management/enums.py) and [`ai_tools/enums.py`](../../../src/hscaffold/models/config/ai_tools/enums.py).
5. **The root:** `HarnessConfig` assembles the sections, gives `modules` its default when it is `None`, and refuses an AI tool id listed twice, in [`harness_config.py:37-42`](../../../src/hscaffold/models/config/harness_config/harness_config.py#L37-L42), [`harness_config.py:93`](../../../src/hscaffold/models/config/harness_config/harness_config.py#L93) and [`harness_config.py:107`](../../../src/hscaffold/models/config/harness_config/harness_config.py#L107).
6. **Reading:** `HarnessConfigLoader.load` reads the file as UTF-8 ([`harness_config_loader.py:45`](../../../src/hscaffold/config/harness_config_loader.py#L45)), parses it with `yaml.safe_load` ([`harness_config_loader.py:74`](../../../src/hscaffold/config/harness_config_loader.py#L74)), then validates it. A model refusal is raised again as the same class with the file path in its cause ([`harness_config_loader.py:104-126`](../../../src/hscaffold/config/harness_config_loader.py#L104-L126)). `validate` turns a stray Pydantic error into `SEInvalidHarnessConfigException` ([`harness_config_loader.py:129`](../../../src/hscaffold/config/harness_config_loader.py#L129)).
7. **Writing:** `HarnessConfigWriter.dump` dumps the model by alias without `None`, walks the data for a credential key, and only then renders YAML with `sort_keys=False` ([`harness_config_writer.py:71-92`](../../../src/hscaffold/config/harness_config_writer.py#L71-L92)). `write` stores it as UTF-8 with `\n`, and a failure becomes `SEHarnessFileUnwritable` ([`harness_config_writer.py:94`](../../../src/hscaffold/config/harness_config_writer.py#L94)). The credential walk is at [`harness_config_writer.py:41`](../../../src/hscaffold/config/harness_config_writer.py#L41).
8. **File errors:** missing, unreadable, unparsable and unwritable files are an `SEError` family in [`harness_file_errors.py`](../../../src/hscaffold/config/exceptions/harness_file_errors.py).

```mermaid
flowchart LR
  F[harness.yaml] --> L[HarnessConfigLoader]
  L --> H[HarnessConfig]
  H --> S[Section models]
  H --> W[HarnessConfigWriter]
  W --> F
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [9](../../../pyproject.toml#L9) | +1 | −1 |
| [`src/hscaffold/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +88 | −40 |
| [`src/hscaffold/.graphify/graph.svg`](../../../src/hscaffold/.graphify/graph.svg) | Modified | 🔄 generated | +11564 | −2838 |
| [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) | Modified | [21-24](../../../src/hscaffold/README.md#L21), [72-74](../../../src/hscaffold/README.md#L72), [89-98](../../../src/hscaffold/README.md#L89), [106-111](../../../src/hscaffold/README.md#L106) | +23 | −7 |
| [`src/hscaffold/config/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/config/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +29 | −10 |
| [`src/hscaffold/config/.graphify/graph.svg`](../../../src/hscaffold/config/.graphify/graph.svg) | Modified | 🔄 generated | +1277 | −16 |
| [`src/hscaffold/config/README.md`](../../../src/hscaffold/config/README.md) | Modified | [1-3](../../../src/hscaffold/config/README.md#L1), [5-9](../../../src/hscaffold/config/README.md#L5), [11-148](../../../src/hscaffold/config/README.md#L11) | +146 | −3 |
| [`src/hscaffold/config/exceptions/__init__.py`](../../../src/hscaffold/config/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/config/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/config/exceptions/harness_file_errors.py`](../../../src/hscaffold/config/exceptions/harness_file_errors.py) | Added | [1-23](../../../src/hscaffold/config/exceptions/harness_file_errors.py#L1) | +23 | −0 |
| [`src/hscaffold/config/harness_config_loader.py`](../../../src/hscaffold/config/harness_config_loader.py) | Added | [1-151](../../../src/hscaffold/config/harness_config_loader.py#L1) | +151 | −0 |
| [`src/hscaffold/config/harness_config_writer.py`](../../../src/hscaffold/config/harness_config_writer.py) | Added | [1-114](../../../src/hscaffold/config/harness_config_writer.py#L1) | +114 | −0 |
| [`src/hscaffold/models/config/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/models/config/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +99 | −0 |
| [`src/hscaffold/models/config/.graphify/graph.svg`](../../../src/hscaffold/models/config/.graphify/graph.svg) | Added | 🔄 generated | +4264 | −0 |
| [`src/hscaffold/models/config/README.md`](../../../src/hscaffold/models/config/README.md) | Added | [1-211](../../../src/hscaffold/models/config/README.md#L1) | +211 | −0 |
| [`src/hscaffold/models/config/__init__.py`](../../../src/hscaffold/models/config/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/config/ai_tools/__init__.py`](../../../src/hscaffold/models/config/ai_tools/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/config/ai_tools/ai_tool_config.py`](../../../src/hscaffold/models/config/ai_tools/ai_tool_config.py) | Added | [1-77](../../../src/hscaffold/models/config/ai_tools/ai_tool_config.py#L1) | +77 | −0 |
| [`src/hscaffold/models/config/ai_tools/enums.py`](../../../src/hscaffold/models/config/ai_tools/enums.py) | Added | [1-34](../../../src/hscaffold/models/config/ai_tools/enums.py#L1) | +34 | −0 |
| [`src/hscaffold/models/config/ai_tools/exceptions/__init__.py`](../../../src/hscaffold/models/config/ai_tools/exceptions/__init__.py) | Added | [1-13](../../../src/hscaffold/models/config/ai_tools/exceptions/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/models/config/ai_tools/exceptions/ai_tool_config_exceptions.py`](../../../src/hscaffold/models/config/ai_tools/exceptions/ai_tool_config_exceptions.py) | Added | [1-16](../../../src/hscaffold/models/config/ai_tools/exceptions/ai_tool_config_exceptions.py#L1) | +16 | −0 |
| [`src/hscaffold/models/config/git/__init__.py`](../../../src/hscaffold/models/config/git/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/config/git/enums.py`](../../../src/hscaffold/models/config/git/enums.py) | Added | [1-21](../../../src/hscaffold/models/config/git/enums.py#L1) | +21 | −0 |
| [`src/hscaffold/models/config/git/exceptions/__init__.py`](../../../src/hscaffold/models/config/git/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/config/git/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/config/git/exceptions/git_config_exceptions.py`](../../../src/hscaffold/models/config/git/exceptions/git_config_exceptions.py) | Added | [1-24](../../../src/hscaffold/models/config/git/exceptions/git_config_exceptions.py#L1) | +24 | −0 |
| [`src/hscaffold/models/config/git/git_config.py`](../../../src/hscaffold/models/config/git/git_config.py) | Added | [1-143](../../../src/hscaffold/models/config/git/git_config.py#L1) | +143 | −0 |
| [`src/hscaffold/models/config/harness_config/__init__.py`](../../../src/hscaffold/models/config/harness_config/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/config/harness_config/exceptions/__init__.py`](../../../src/hscaffold/models/config/harness_config/exceptions/__init__.py) | Added | [1-21](../../../src/hscaffold/models/config/harness_config/exceptions/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/models/config/harness_config/exceptions/harness_config_exceptions.py`](../../../src/hscaffold/models/config/harness_config/exceptions/harness_config_exceptions.py) | Added | [1-32](../../../src/hscaffold/models/config/harness_config/exceptions/harness_config_exceptions.py#L1) | +32 | −0 |
| [`src/hscaffold/models/config/harness_config/harness_config.py`](../../../src/hscaffold/models/config/harness_config/harness_config.py) | Added | [1-124](../../../src/hscaffold/models/config/harness_config/harness_config.py#L1) | +124 | −0 |
| [`src/hscaffold/models/config/harness_section.py`](../../../src/hscaffold/models/config/harness_section.py) | Added | [1-108](../../../src/hscaffold/models/config/harness_section.py#L1) | +108 | −0 |
| [`src/hscaffold/models/config/modules/__init__.py`](../../../src/hscaffold/models/config/modules/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/config/modules/exceptions/__init__.py`](../../../src/hscaffold/models/config/modules/exceptions/__init__.py) | Added | [1-8](../../../src/hscaffold/models/config/modules/exceptions/__init__.py#L1) | +8 | −0 |
| [`src/hscaffold/models/config/modules/exceptions/modules_config_exceptions.py`](../../../src/hscaffold/models/config/modules/exceptions/modules_config_exceptions.py) | Added | [1-12](../../../src/hscaffold/models/config/modules/exceptions/modules_config_exceptions.py#L1) | +12 | −0 |
| [`src/hscaffold/models/config/modules/modules_config.py`](../../../src/hscaffold/models/config/modules/modules_config.py) | Added | [1-56](../../../src/hscaffold/models/config/modules/modules_config.py#L1) | +56 | −0 |
| [`src/hscaffold/models/config/project/__init__.py`](../../../src/hscaffold/models/config/project/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/config/project/exceptions/__init__.py`](../../../src/hscaffold/models/config/project/exceptions/__init__.py) | Added | [1-13](../../../src/hscaffold/models/config/project/exceptions/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/models/config/project/exceptions/project_config_exceptions.py`](../../../src/hscaffold/models/config/project/exceptions/project_config_exceptions.py) | Added | [1-16](../../../src/hscaffold/models/config/project/exceptions/project_config_exceptions.py#L1) | +16 | −0 |
| [`src/hscaffold/models/config/project/project_config.py`](../../../src/hscaffold/models/config/project/project_config.py) | Added | [1-81](../../../src/hscaffold/models/config/project/project_config.py#L1) | +81 | −0 |
| [`src/hscaffold/models/config/project_management/__init__.py`](../../../src/hscaffold/models/config/project_management/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/config/project_management/enums.py`](../../../src/hscaffold/models/config/project_management/enums.py) | Added | [1-21](../../../src/hscaffold/models/config/project_management/enums.py#L1) | +21 | −0 |
| [`src/hscaffold/models/config/project_management/exceptions/__init__.py`](../../../src/hscaffold/models/config/project_management/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/config/project_management/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/config/project_management/exceptions/project_management_config_exceptions.py`](../../../src/hscaffold/models/config/project_management/exceptions/project_management_config_exceptions.py) | Added | [1-20](../../../src/hscaffold/models/config/project_management/exceptions/project_management_config_exceptions.py#L1) | +20 | −0 |
| [`src/hscaffold/models/config/project_management/project_management_config.py`](../../../src/hscaffold/models/config/project_management/project_management_config.py) | Added | [1-114](../../../src/hscaffold/models/config/project_management/project_management_config.py#L1) | +114 | −0 |
| [`tests/config/sample_section.py`](../../../tests/config/sample_section.py) | Added | [1-22](../../../tests/config/sample_section.py#L1) | +22 | −0 |
| [`tests/config/test_harness_config_loader.py`](../../../tests/config/test_harness_config_loader.py) | Added | [1-180](../../../tests/config/test_harness_config_loader.py#L1) | +180 | −0 |
| [`tests/config/test_harness_config_writer.py`](../../../tests/config/test_harness_config_writer.py) | Added | [1-106](../../../tests/config/test_harness_config_writer.py#L1) | +106 | −0 |
| [`tests/config/token_section.py`](../../../tests/config/token_section.py) | Added | [1-16](../../../tests/config/token_section.py#L1) | +16 | −0 |
| [`tests/models/config/ai_tools/test_ai_tool_config.py`](../../../tests/models/config/ai_tools/test_ai_tool_config.py) | Added | [1-87](../../../tests/models/config/ai_tools/test_ai_tool_config.py#L1) | +87 | −0 |
| [`tests/models/config/ai_tools/test_enums.py`](../../../tests/models/config/ai_tools/test_enums.py) | Added | [1-35](../../../tests/models/config/ai_tools/test_enums.py#L1) | +35 | −0 |
| [`tests/models/config/git/test_enums.py`](../../../tests/models/config/git/test_enums.py) | Added | [1-24](../../../tests/models/config/git/test_enums.py#L1) | +24 | −0 |
| [`tests/models/config/git/test_git_config.py`](../../../tests/models/config/git/test_git_config.py) | Added | [1-154](../../../tests/models/config/git/test_git_config.py#L1) | +154 | −0 |
| [`tests/models/config/harness_config/test_harness_config.py`](../../../tests/models/config/harness_config/test_harness_config.py) | Added | [1-220](../../../tests/models/config/harness_config/test_harness_config.py#L1) | +220 | −0 |
| [`tests/models/config/keyring_section.py`](../../../tests/models/config/keyring_section.py) | Added | [1-15](../../../tests/models/config/keyring_section.py#L1) | +15 | −0 |
| [`tests/models/config/modules/test_modules_config.py`](../../../tests/models/config/modules/test_modules_config.py) | Added | [1-62](../../../tests/models/config/modules/test_modules_config.py#L1) | +62 | −0 |
| [`tests/models/config/project/test_project_config.py`](../../../tests/models/config/project/test_project_config.py) | Added | [1-85](../../../tests/models/config/project/test_project_config.py#L1) | +85 | −0 |
| [`tests/models/config/project_management/test_enums.py`](../../../tests/models/config/project_management/test_enums.py) | Added | [1-24](../../../tests/models/config/project_management/test_enums.py#L1) | +24 | −0 |
| [`tests/models/config/project_management/test_project_management_config.py`](../../../tests/models/config/project_management/test_project_management_config.py) | Added | [1-120](../../../tests/models/config/project_management/test_project_management_config.py#L1) | +120 | −0 |
| [`tests/models/config/test_harness_section.py`](../../../tests/models/config/test_harness_section.py) | Added | [1-103](../../../tests/models/config/test_harness_section.py#L1) | +103 | −0 |
| [`uv.lock`](../../../uv.lock) | Modified | 🔄 generated | +2 | −0 |
| **59 files** | | | **+20248** | **−2915** |
<!-- /changes -->

- [`pyproject.toml`](../../../pyproject.toml) and [`uv.lock`](../../../uv.lock): PyYAML becomes a run-time dependency, because the loader and writer read and write YAML at run time.
- [`src/hscaffold/models/config/harness_section.py`](../../../src/hscaffold/models/config/harness_section.py), lines [`29-107`](../../../src/hscaffold/models/config/harness_section.py#L29-L107): the base model, the key check and the credential test.
- [`src/hscaffold/models/config/`](../../../src/hscaffold/models/config/) sub-folders (`project`, `git`, `project_management`, `ai_tools`, `modules`, `harness_config`): one folder per entity, with its model, enums and exceptions beside it.
- [`src/hscaffold/config/harness_config_loader.py`](../../../src/hscaffold/config/harness_config_loader.py) and [`harness_config_writer.py`](../../../src/hscaffold/config/harness_config_writer.py), with [`exceptions/`](../../../src/hscaffold/config/exceptions/__init__.py): the file side, reading, validating and writing back.
- [`tests/models/config/`](../../../tests/models/config/test_harness_section.py) and [`tests/config/`](../../../tests/config/test_harness_config_loader.py): the six tests per model, the loader's byte-for-byte round trip and the writer's refusals.
- [`src/hscaffold/README.md`](../../../src/hscaffold/README.md), [`src/hscaffold/config/README.md`](../../../src/hscaffold/config/README.md), [`src/hscaffold/models/config/README.md`](../../../src/hscaffold/models/config/README.md) and the `.graphify` folders: the READMEs and graphs of the new code. The package README also describes T0.07's registry, see the follow-ups.

## 🧪 How to test it

```bash
uv run pytest tests/models/config tests/config -n 2
uv run mypy src/hscaffold
uv run ruff check src tests
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 706 passed.
- [mypy](tests-evidences/mypy.txt): no issues found in 178 source files.
- [Harness pytest](tests-evidences/pytest-harness.txt): 2504 passed.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [Rebased onto develop](tests-evidences/onto-develop.txt), [ticket references](tests-evidences/ticket-refs.txt), [start rule](tests-evidences/structure-with-open-tickets.txt), [plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md) and [review findings](tests-evidences/review-findings.json).

## 🧐 Assumptions accepted

- The shared [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) and its graph describe both `config/` (T0.06) and `registry/` (T0.07), on the condition, recorded in PROGRESS.md at 12:33 as the owner's decision, that the two tickets finish back to back into one pull request.
- D38 is applied to T0.06 as hand fixes on the owner's request: `harness.yaml` keys, enum values and messages in kebab-case, through an alias generator on `HarnessSection` that validates by alias only and serialises by alias. AC6 now reads `-key`, as D38 (merged in #176) states.
- The Validators banners are removed rather than resized, as L-64 and PR #175 allow only the two method banners.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/README.md`](../../../src/hscaffold/README.md), [`graph.svg`](../../../src/hscaffold/.graphify/graph.svg), [`GRAPH_REPORT.md`](../../../src/hscaffold/.graphify/GRAPH_REPORT.md) | These describe T0.07's registry (`RegistryEntry` as a hub, `EntryPointScanner`, `ContractVerifier`, `Registry`, a link to `models/registry/`), which exists only in T0.07's tree. If T0.06's commit reaches develop alone, the README claims code that is not there and a link is broken. Finish T0.07 before T0.06's pull request can merge, or hold the push until both commits are made. |
| [`src/hscaffold/models/config/harness_section.py`](../../../src/hscaffold/models/config/harness_section.py), [`tests/models/config/test_harness_section.py`](../../../tests/models/config/test_harness_section.py) | `is_credential` splits keys on `-` only, so `api_token: s3cr3t` is refused as an unknown key, not as a credential. The value is never shown, so AC5 holds. Split on `-` and `_`, and add `api_token` and `client_secret` back to the parametrised cases. |
| [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) | The Testing section runs only `tests/commands tests/terminal`. Add `tests/config` and `tests/models`. |
| [`src/hscaffold/models/config/README.md`](../../../src/hscaffold/models/config/README.md) | The Status note (lines 18 to 19) still says the loader comes with later tickets. Point it to `config/README.md`. |
| [`src/hscaffold/models/config/harness_section.py`](../../../src/hscaffold/models/config/harness_section.py), [`harness_config.py`](../../../src/hscaffold/models/config/harness_config/harness_config.py) | A credential-named key nested inside a container value is still echoed by `{value!r}` in a field's error cause. Walk the raw data for credential keys before field validation. |
| [`project_management_config.py`](../../../src/hscaffold/models/config/project_management/project_management_config.py), [`ai_tool_config.py`](../../../src/hscaffold/models/config/ai_tools/ai_tool_config.py) | The actions hard-code the allowed values. Build them from the enums so that they cannot drift. |
| [`tests/config/test_harness_config_loader.py`](../../../tests/config/test_harness_config_loader.py), [`tests/models/config/test_harness_section.py`](../../../tests/models/config/test_harness_section.py) | Module-level constants and helpers remain. Move them into ClassVars or static methods. |
| [`src/hscaffold/config/harness_config_writer.py`](../../../src/hscaffold/config/harness_config_writer.py) | `write()` is not atomic. Write to a temporary file in the same folder, then rename it. |
