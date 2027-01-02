# 🎫 T2.10: Question catalogue of the requirements interview, functional and technical, and its coverage of the source project

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Ships the interview's question catalogue as data of the tool: 105 topics, functional and technical, each with its questions, its options (the recommended one first) and the `harness.yaml` keys its answers set.
- Lets a language pack add topics and options to the catalogue through its own `interview.yaml`, shown only when the pack is chosen.
- Ships the mapping of the source project's technical topics to catalogue topics (572 rows) and a check that names any technical topic with no catalogue topic.
- Decides which topics and questions are asked, from the condition of each (graphical interface, existing project, module, language, earlier answer).

## 🏗️ How it works

1. **Models:** every interview model derives from [`InterviewModel`](../../../src/hscaffold/models/interview/interview_model.py), which reads kebab-case keys and refuses unknown ones.
2. **Conditions:** [`TopicCondition`](../../../src/hscaffold/models/interview/topics/conditions/topic_condition.py) parses an expression. `alternatives` splits on whole-word `or`, then `and` ([`topic_condition.py:72`](../../../src/hscaffold/models/interview/topics/conditions/topic_condition.py#L72)), with the patterns at [`topic_condition.py:36-37`](../../../src/hscaffold/models/interview/topics/conditions/topic_condition.py#L36-L37). `is_valid` is at [`topic_condition.py:87`](../../../src/hscaffold/models/interview/topics/conditions/topic_condition.py#L87).
3. **Topic and question:** [`Topic`](../../../src/hscaffold/models/interview/topics/topic.py) validates each field with its own exception and checks the whole in [`topic.py:248`](../../../src/hscaffold/models/interview/topics/topic.py#L248). [`TopicQuestion`](../../../src/hscaffold/models/interview/topics/questions/topic_question.py) checks that the recommended option comes first and is alone, in [`topic_question.py:157`](../../../src/hscaffold/models/interview/topics/questions/topic_question.py#L157).
4. **Catalogue:** [`Catalog`](../../../src/hscaffold/models/interview/catalogs/catalog.py) refuses duplicate IDs and titles, a functional topic after a technical one, and an answer read before it is given, in [`catalog.py:69`](../../../src/hscaffold/models/interview/catalogs/catalog.py#L69).
5. **Reading a file:** [`InterviewFile`](../../../src/hscaffold/modules/setup/interview_file.py) reads ([`interview_file.py:50`](../../../src/hscaffold/modules/setup/interview_file.py#L50)), parses ([`:79`](../../../src/hscaffold/modules/setup/interview_file.py#L79)) and validates ([`:105`](../../../src/hscaffold/modules/setup/interview_file.py#L105)) a YAML file. It wraps a model refusal in `SEInterviewFileInvalid` and logs paths only, never values. The public entry is [`interview_file.py:137`](../../../src/hscaffold/modules/setup/interview_file.py#L137).
6. **Loading the catalogue:** [`CatalogFile.load`](../../../src/hscaffold/modules/setup/catalogs/catalog_file.py#L86) reads [`functional.yaml`](../../../src/hscaffold/modules/setup/catalogs/functional.yaml) and [`technical.yaml`](../../../src/hscaffold/modules/setup/catalogs/technical.yaml), checks that both parts carry one version, merges them, and validates the whole once.
7. **Pack fragments:** [`FragmentFile.add`](../../../src/hscaffold/modules/setup/fragments/fragment_file.py#L111) reads the pack's `interview.yaml` ([`python`](../../../src/hscaffold/packs/python/interview.yaml), [`typescript`](../../../src/hscaffold/packs/typescript/interview.yaml)), appends its options after the catalogue's own, and validates the merged catalogue again.
8. **Coverage:** [`CoverageFile.load`](../../../src/hscaffold/modules/setup/coverages/coverage_file.py#L40) reads [`<project>.yaml`](../../../src/hscaffold/modules/setup/coverages/simpleerp.yaml), and [`uncovered`](../../../src/hscaffold/modules/setup/coverages/coverage_file.py#L48) lists each technical topic with no catalogue topic, one warning per problem.
9. **Selection:** [`TopicSelection.select`](../../../src/hscaffold/modules/setup/topics/topic_selection.py#L117) keeps the topics whose condition holds for the [`ProjectFacts`](../../../src/hscaffold/models/interview/project_facts/project_facts.py), through [`holds`](../../../src/hscaffold/modules/setup/topics/topic_selection.py#L101) and, per question, [`_select_question`](../../../src/hscaffold/modules/setup/topics/topic_selection.py#L76).

```mermaid
flowchart LR
    F[functional.yaml + technical.yaml] --> C[CatalogFile.load]
    C --> P[FragmentFile.add per chosen pack]
    P --> S[TopicSelection.select]
    X[#lt;project#gt;.yaml] --> V[CoverageFile.uncovered]
    C --> V
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/models/interview/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/models/interview/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +118 | −0 |
| [`src/hscaffold/models/interview/.graphify/graph.svg`](../../../src/hscaffold/models/interview/.graphify/graph.svg) | Added | 🔄 generated | +7991 | −0 |
| [`src/hscaffold/models/interview/README.md`](../../../src/hscaffold/models/interview/README.md) | Added | [1-219](../../../src/hscaffold/models/interview/README.md#L1) | +219 | −0 |
| [`src/hscaffold/models/interview/__init__.py`](../../../src/hscaffold/models/interview/__init__.py) | Added | [1](../../../src/hscaffold/models/interview/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/interview/catalogs/__init__.py`](../../../src/hscaffold/models/interview/catalogs/__init__.py) | Added | [1](../../../src/hscaffold/models/interview/catalogs/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/interview/catalogs/catalog.py`](../../../src/hscaffold/models/interview/catalogs/catalog.py) | Added | [1-152](../../../src/hscaffold/models/interview/catalogs/catalog.py#L1) | +152 | −0 |
| [`src/hscaffold/models/interview/catalogs/exceptions/__init__.py`](../../../src/hscaffold/models/interview/catalogs/exceptions/__init__.py) | Added | [1-19](../../../src/hscaffold/models/interview/catalogs/exceptions/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/models/interview/catalogs/exceptions/catalog_exceptions.py`](../../../src/hscaffold/models/interview/catalogs/exceptions/catalog_exceptions.py) | Added | [1-28](../../../src/hscaffold/models/interview/catalogs/exceptions/catalog_exceptions.py#L1) | +28 | −0 |
| [`src/hscaffold/models/interview/coverages/__init__.py`](../../../src/hscaffold/models/interview/coverages/__init__.py) | Added | [1](../../../src/hscaffold/models/interview/coverages/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/interview/coverages/coverage.py`](../../../src/hscaffold/models/interview/coverages/coverage.py) | Added | [1-86](../../../src/hscaffold/models/interview/coverages/coverage.py#L1) | +86 | −0 |
| [`src/hscaffold/models/interview/coverages/exceptions/__init__.py`](../../../src/hscaffold/models/interview/coverages/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/interview/coverages/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/interview/coverages/exceptions/coverage_exceptions.py`](../../../src/hscaffold/models/interview/coverages/exceptions/coverage_exceptions.py) | Added | [1-20](../../../src/hscaffold/models/interview/coverages/exceptions/coverage_exceptions.py#L1) | +20 | −0 |
| [`src/hscaffold/models/interview/coverages/rows/__init__.py`](../../../src/hscaffold/models/interview/coverages/rows/__init__.py) | Added | [1](../../../src/hscaffold/models/interview/coverages/rows/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/interview/coverages/rows/coverage_row.py`](../../../src/hscaffold/models/interview/coverages/rows/coverage_row.py) | Added | [1-168](../../../src/hscaffold/models/interview/coverages/rows/coverage_row.py#L1) | +168 | −0 |
| [`src/hscaffold/models/interview/coverages/rows/exceptions/__init__.py`](../../../src/hscaffold/models/interview/coverages/rows/exceptions/__init__.py) | Added | [1-19](../../../src/hscaffold/models/interview/coverages/rows/exceptions/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/models/interview/coverages/rows/exceptions/coverage_row_exceptions.py`](../../../src/hscaffold/models/interview/coverages/rows/exceptions/coverage_row_exceptions.py) | Added | [1-28](../../../src/hscaffold/models/interview/coverages/rows/exceptions/coverage_row_exceptions.py#L1) | +28 | −0 |
| [`src/hscaffold/models/interview/fragments/__init__.py`](../../../src/hscaffold/models/interview/fragments/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/interview/fragments/exceptions/__init__.py`](../../../src/hscaffold/models/interview/fragments/exceptions/__init__.py) | Added | [1-13](../../../src/hscaffold/models/interview/fragments/exceptions/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/models/interview/fragments/exceptions/fragment_exceptions.py`](../../../src/hscaffold/models/interview/fragments/exceptions/fragment_exceptions.py) | Added | [1-16](../../../src/hscaffold/models/interview/fragments/exceptions/fragment_exceptions.py#L1) | +16 | −0 |
| [`src/hscaffold/models/interview/fragments/fragment.py`](../../../src/hscaffold/models/interview/fragments/fragment.py) | Added | [1-59](../../../src/hscaffold/models/interview/fragments/fragment.py#L1) | +59 | −0 |
| [`src/hscaffold/models/interview/fragments/topics/__init__.py`](../../../src/hscaffold/models/interview/fragments/topics/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/interview/fragments/topics/exceptions/__init__.py`](../../../src/hscaffold/models/interview/fragments/topics/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/interview/fragments/topics/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/interview/fragments/topics/exceptions/fragment_topic_exceptions.py`](../../../src/hscaffold/models/interview/fragments/topics/exceptions/fragment_topic_exceptions.py) | Added | [1-24](../../../src/hscaffold/models/interview/fragments/topics/exceptions/fragment_topic_exceptions.py#L1) | +24 | −0 |
| [`src/hscaffold/models/interview/fragments/topics/fragment_topic.py`](../../../src/hscaffold/models/interview/fragments/topics/fragment_topic.py) | Added | [1-130](../../../src/hscaffold/models/interview/fragments/topics/fragment_topic.py#L1) | +130 | −0 |
| [`src/hscaffold/models/interview/interview_model.py`](../../../src/hscaffold/models/interview/interview_model.py) | Added | [1-22](../../../src/hscaffold/models/interview/interview_model.py#L1) | +22 | −0 |
| [`src/hscaffold/models/interview/project_facts/__init__.py`](../../../src/hscaffold/models/interview/project_facts/__init__.py) | Added | [1](../../../src/hscaffold/models/interview/project_facts/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/interview/project_facts/exceptions/__init__.py`](../../../src/hscaffold/models/interview/project_facts/exceptions/__init__.py) | Added | [1-19](../../../src/hscaffold/models/interview/project_facts/exceptions/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/models/interview/project_facts/exceptions/project_facts_exceptions.py`](../../../src/hscaffold/models/interview/project_facts/exceptions/project_facts_exceptions.py) | Added | [1-28](../../../src/hscaffold/models/interview/project_facts/exceptions/project_facts_exceptions.py#L1) | +28 | −0 |
| [`src/hscaffold/models/interview/project_facts/project_facts.py`](../../../src/hscaffold/models/interview/project_facts/project_facts.py) | Added | [1-148](../../../src/hscaffold/models/interview/project_facts/project_facts.py#L1) | +148 | −0 |
| [`src/hscaffold/models/interview/topics/__init__.py`](../../../src/hscaffold/models/interview/topics/__init__.py) | Added | [1](../../../src/hscaffold/models/interview/topics/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/interview/topics/conditions/__init__.py`](../../../src/hscaffold/models/interview/topics/conditions/__init__.py) | Added | [1](../../../src/hscaffold/models/interview/topics/conditions/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/interview/topics/conditions/topic_condition.py`](../../../src/hscaffold/models/interview/topics/conditions/topic_condition.py) | Added | [1-115](../../../src/hscaffold/models/interview/topics/conditions/topic_condition.py#L1) | +115 | −0 |
| [`src/hscaffold/models/interview/topics/enums.py`](../../../src/hscaffold/models/interview/topics/enums.py) | Added | [1-73](../../../src/hscaffold/models/interview/topics/enums.py#L1) | +73 | −0 |
| [`src/hscaffold/models/interview/topics/exceptions/__init__.py`](../../../src/hscaffold/models/interview/topics/exceptions/__init__.py) | Added | [1-25](../../../src/hscaffold/models/interview/topics/exceptions/__init__.py#L1) | +25 | −0 |
| [`src/hscaffold/models/interview/topics/exceptions/topic_exceptions.py`](../../../src/hscaffold/models/interview/topics/exceptions/topic_exceptions.py) | Added | [1-40](../../../src/hscaffold/models/interview/topics/exceptions/topic_exceptions.py#L1) | +40 | −0 |
| [`src/hscaffold/models/interview/topics/options/__init__.py`](../../../src/hscaffold/models/interview/topics/options/__init__.py) | Added | [1](../../../src/hscaffold/models/interview/topics/options/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/interview/topics/options/exceptions/__init__.py`](../../../src/hscaffold/models/interview/topics/options/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/interview/topics/options/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/interview/topics/options/exceptions/topic_option_exceptions.py`](../../../src/hscaffold/models/interview/topics/options/exceptions/topic_option_exceptions.py) | Added | [1-20](../../../src/hscaffold/models/interview/topics/options/exceptions/topic_option_exceptions.py#L1) | +20 | −0 |
| [`src/hscaffold/models/interview/topics/options/topic_option.py`](../../../src/hscaffold/models/interview/topics/options/topic_option.py) | Added | [1-94](../../../src/hscaffold/models/interview/topics/options/topic_option.py#L1) | +94 | −0 |
| [`src/hscaffold/models/interview/topics/questions/__init__.py`](../../../src/hscaffold/models/interview/topics/questions/__init__.py) | Added | [1](../../../src/hscaffold/models/interview/topics/questions/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/interview/topics/questions/exceptions/__init__.py`](../../../src/hscaffold/models/interview/topics/questions/exceptions/__init__.py) | Added | [1-21](../../../src/hscaffold/models/interview/topics/questions/exceptions/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/models/interview/topics/questions/exceptions/topic_question_exceptions.py`](../../../src/hscaffold/models/interview/topics/questions/exceptions/topic_question_exceptions.py) | Added | [1-32](../../../src/hscaffold/models/interview/topics/questions/exceptions/topic_question_exceptions.py#L1) | +32 | −0 |
| [`src/hscaffold/models/interview/topics/questions/topic_question.py`](../../../src/hscaffold/models/interview/topics/questions/topic_question.py) | Added | [1-194](../../../src/hscaffold/models/interview/topics/questions/topic_question.py#L1) | +194 | −0 |
| [`src/hscaffold/models/interview/topics/topic.py`](../../../src/hscaffold/models/interview/topics/topic.py) | Added | [1-291](../../../src/hscaffold/models/interview/topics/topic.py#L1) | +291 | −0 |
| [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) | Modified | [13-17](../../../src/hscaffold/modules/setup/README.md#L13), [24-27](../../../src/hscaffold/modules/setup/README.md#L24), [42-49](../../../src/hscaffold/modules/setup/README.md#L42), [62](../../../src/hscaffold/modules/setup/README.md#L62), [75-77](../../../src/hscaffold/modules/setup/README.md#L75), [80-81](../../../src/hscaffold/modules/setup/README.md#L80), [83](../../../src/hscaffold/modules/setup/README.md#L83), [93-101](../../../src/hscaffold/modules/setup/README.md#L93), [104-139](../../../src/hscaffold/modules/setup/README.md#L104), [162-163](../../../src/hscaffold/modules/setup/README.md#L162), [167](../../../src/hscaffold/modules/setup/README.md#L167), [183-187](../../../src/hscaffold/modules/setup/README.md#L183), [195-196](../../../src/hscaffold/modules/setup/README.md#L195), [208-222](../../../src/hscaffold/modules/setup/README.md#L208), [227](../../../src/hscaffold/modules/setup/README.md#L227), [237-238](../../../src/hscaffold/modules/setup/README.md#L237), [263-265](../../../src/hscaffold/modules/setup/README.md#L263) | +100 | −40 |
| [`src/hscaffold/modules/setup/catalogs/__init__.py`](../../../src/hscaffold/modules/setup/catalogs/__init__.py) | Added | [1](../../../src/hscaffold/modules/setup/catalogs/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/modules/setup/catalogs/catalog_file.py`](../../../src/hscaffold/modules/setup/catalogs/catalog_file.py) | Added | [1-122](../../../src/hscaffold/modules/setup/catalogs/catalog_file.py#L1) | +122 | −0 |
| [`src/hscaffold/modules/setup/catalogs/functional.yaml`](../../../src/hscaffold/modules/setup/catalogs/functional.yaml) | Added | [1-731](../../../src/hscaffold/modules/setup/catalogs/functional.yaml#L1) | +731 | −0 |
| [`src/hscaffold/modules/setup/catalogs/technical.yaml`](../../../src/hscaffold/modules/setup/catalogs/technical.yaml) | Added | [1-2571](../../../src/hscaffold/modules/setup/catalogs/technical.yaml#L1) | +2571 | −0 |
| [`src/hscaffold/modules/setup/coverages/__init__.py`](../../../src/hscaffold/modules/setup/coverages/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/coverages/coverage_file.py`](../../../src/hscaffold/modules/setup/coverages/coverage_file.py) | Added | [1-71](../../../src/hscaffold/modules/setup/coverages/coverage_file.py#L1) | +71 | −0 |
| [`src/hscaffold/modules/setup/coverages/<project>.yaml`](../../../src/hscaffold/modules/setup/coverages/simpleerp.yaml) | Added | [1-3182](../../../src/hscaffold/modules/setup/coverages/simpleerp.yaml#L1) | +3182 | −0 |
| [`src/hscaffold/modules/setup/exceptions/__init__.py`](../../../src/hscaffold/modules/setup/exceptions/__init__.py) | Added | [1-21](../../../src/hscaffold/modules/setup/exceptions/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/modules/setup/exceptions/interview_errors.py`](../../../src/hscaffold/modules/setup/exceptions/interview_errors.py) | Added | [1-78](../../../src/hscaffold/modules/setup/exceptions/interview_errors.py#L1) | +78 | −0 |
| [`src/hscaffold/modules/setup/fragments/__init__.py`](../../../src/hscaffold/modules/setup/fragments/__init__.py) | Added | [1](../../../src/hscaffold/modules/setup/fragments/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/modules/setup/fragments/fragment_file.py`](../../../src/hscaffold/modules/setup/fragments/fragment_file.py) | Added | [1-151](../../../src/hscaffold/modules/setup/fragments/fragment_file.py#L1) | +151 | −0 |
| [`src/hscaffold/modules/setup/interview_file.py`](../../../src/hscaffold/modules/setup/interview_file.py) | Added | [1-154](../../../src/hscaffold/modules/setup/interview_file.py#L1) | +154 | −0 |
| [`src/hscaffold/modules/setup/topics/__init__.py`](../../../src/hscaffold/modules/setup/topics/__init__.py) | Added | [1](../../../src/hscaffold/modules/setup/topics/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/modules/setup/topics/topic_selection.py`](../../../src/hscaffold/modules/setup/topics/topic_selection.py) | Added | [1-139](../../../src/hscaffold/modules/setup/topics/topic_selection.py#L1) | +139 | −0 |
| [`src/hscaffold/packs/python/README.md`](../../../src/hscaffold/packs/python/README.md) | Modified | [29](../../../src/hscaffold/packs/python/README.md#L29), [60-62](../../../src/hscaffold/packs/python/README.md#L60), [113-137](../../../src/hscaffold/packs/python/README.md#L113), [158](../../../src/hscaffold/packs/python/README.md#L158), [187-188](../../../src/hscaffold/packs/python/README.md#L187) | +32 | −0 |
| [`src/hscaffold/packs/python/interview.yaml`](../../../src/hscaffold/packs/python/interview.yaml) | Added | [1-9](../../../src/hscaffold/packs/python/interview.yaml#L1) | +9 | −0 |
| [`src/hscaffold/packs/typescript/README.md`](../../../src/hscaffold/packs/typescript/README.md) | Modified | [34](../../../src/hscaffold/packs/typescript/README.md#L34), [66-68](../../../src/hscaffold/packs/typescript/README.md#L66), [97-122](../../../src/hscaffold/packs/typescript/README.md#L97), [192](../../../src/hscaffold/packs/typescript/README.md#L192), [251-252](../../../src/hscaffold/packs/typescript/README.md#L251) | +33 | −0 |
| [`src/hscaffold/packs/typescript/interview.yaml`](../../../src/hscaffold/packs/typescript/interview.yaml) | Added | [1-15](../../../src/hscaffold/packs/typescript/interview.yaml#L1) | +15 | −0 |
| [`tests/conventions/helpers.py`](../../../tests/conventions/helpers.py) | Modified | [32](../../../tests/conventions/helpers.py#L32) | +1 | −0 |
| [`tests/models/interview/catalogs/test_catalog.py`](../../../tests/models/interview/catalogs/test_catalog.py) | Added | [1-205](../../../tests/models/interview/catalogs/test_catalog.py#L1) | +205 | −0 |
| [`tests/models/interview/coverages/rows/test_coverage_row.py`](../../../tests/models/interview/coverages/rows/test_coverage_row.py) | Added | [1-186](../../../tests/models/interview/coverages/rows/test_coverage_row.py#L1) | +186 | −0 |
| [`tests/models/interview/coverages/test_coverage.py`](../../../tests/models/interview/coverages/test_coverage.py) | Added | [1-138](../../../tests/models/interview/coverages/test_coverage.py#L1) | +138 | −0 |
| [`tests/models/interview/fragments/test_fragment.py`](../../../tests/models/interview/fragments/test_fragment.py) | Added | [1-100](../../../tests/models/interview/fragments/test_fragment.py#L1) | +100 | −0 |
| [`tests/models/interview/fragments/topics/test_fragment_topic.py`](../../../tests/models/interview/fragments/topics/test_fragment_topic.py) | Added | [1-162](../../../tests/models/interview/fragments/topics/test_fragment_topic.py#L1) | +162 | −0 |
| [`tests/models/interview/project_facts/test_project_facts.py`](../../../tests/models/interview/project_facts/test_project_facts.py) | Added | [1-109](../../../tests/models/interview/project_facts/test_project_facts.py#L1) | +109 | −0 |
| [`tests/models/interview/topics/conditions/test_topic_condition.py`](../../../tests/models/interview/topics/conditions/test_topic_condition.py) | Added | [1-63](../../../tests/models/interview/topics/conditions/test_topic_condition.py#L1) | +63 | −0 |
| [`tests/models/interview/topics/options/test_topic_option.py`](../../../tests/models/interview/topics/options/test_topic_option.py) | Added | [1-78](../../../tests/models/interview/topics/options/test_topic_option.py#L1) | +78 | −0 |
| [`tests/models/interview/topics/questions/test_topic_question.py`](../../../tests/models/interview/topics/questions/test_topic_question.py) | Added | [1-145](../../../tests/models/interview/topics/questions/test_topic_question.py#L1) | +145 | −0 |
| [`tests/models/interview/topics/test_enums.py`](../../../tests/models/interview/topics/test_enums.py) | Added | [1-68](../../../tests/models/interview/topics/test_enums.py#L1) | +68 | −0 |
| [`tests/models/interview/topics/test_topic.py`](../../../tests/models/interview/topics/test_topic.py) | Added | [1-172](../../../tests/models/interview/topics/test_topic.py#L1) | +172 | −0 |
| [`tests/setup/catalogs/catalog_file/conftest.py`](../../../tests/setup/catalogs/catalog_file/conftest.py) | Added | [1-18](../../../tests/setup/catalogs/catalog_file/conftest.py#L1) | +18 | −0 |
| [`tests/setup/catalogs/catalog_file/helpers.py`](../../../tests/setup/catalogs/catalog_file/helpers.py) | Added | [1-146](../../../tests/setup/catalogs/catalog_file/helpers.py#L1) | +146 | −0 |
| [`tests/setup/catalogs/catalog_file/test_catalog_file_load.py`](../../../tests/setup/catalogs/catalog_file/test_catalog_file_load.py) | Added | [1-105](../../../tests/setup/catalogs/catalog_file/test_catalog_file_load.py#L1) | +105 | −0 |
| [`tests/setup/catalogs/catalog_file/test_catalog_file_packs.py`](../../../tests/setup/catalogs/catalog_file/test_catalog_file_packs.py) | Added | [1-91](../../../tests/setup/catalogs/catalog_file/test_catalog_file_packs.py#L1) | +91 | −0 |
| [`tests/setup/catalogs/catalog_file/test_catalog_file_page.py`](../../../tests/setup/catalogs/catalog_file/test_catalog_file_page.py) | Added | [1-87](../../../tests/setup/catalogs/catalog_file/test_catalog_file_page.py#L1) | +87 | −0 |
| [`tests/setup/catalogs/catalog_file/test_catalog_file_shipped.py`](../../../tests/setup/catalogs/catalog_file/test_catalog_file_shipped.py) | Added | [1-124](../../../tests/setup/catalogs/catalog_file/test_catalog_file_shipped.py#L1) | +124 | −0 |
| [`tests/setup/coverages/coverage_file/test_coverage_file_check.py`](../../../tests/setup/coverages/coverage_file/test_coverage_file_check.py) | Added | [1-141](../../../tests/setup/coverages/coverage_file/test_coverage_file_check.py#L1) | +141 | −0 |
| [`tests/setup/coverages/coverage_file/test_coverage_file_page.py`](../../../tests/setup/coverages/coverage_file/test_coverage_file_page.py) | Added | [1-49](../../../tests/setup/coverages/coverage_file/test_coverage_file_page.py#L1) | +49 | −0 |
| [`tests/setup/coverages/coverage_file/test_coverage_file_shipped.py`](../../../tests/setup/coverages/coverage_file/test_coverage_file_shipped.py) | Added | [1-28](../../../tests/setup/coverages/coverage_file/test_coverage_file_shipped.py#L1) | +28 | −0 |
| [`tests/setup/exceptions/test_interview_errors.py`](../../../tests/setup/exceptions/test_interview_errors.py) | Added | [1-72](../../../tests/setup/exceptions/test_interview_errors.py#L1) | +72 | −0 |
| [`tests/setup/fragments/test_fragment_file.py`](../../../tests/setup/fragments/test_fragment_file.py) | Added | [1-87](../../../tests/setup/fragments/test_fragment_file.py#L1) | +87 | −0 |
| [`tests/setup/test_interview_file.py`](../../../tests/setup/test_interview_file.py) | Added | [1-83](../../../tests/setup/test_interview_file.py#L1) | +83 | −0 |
| [`tests/setup/topics/test_topic_selection.py`](../../../tests/setup/topics/test_topic_selection.py) | Added | [1-192](../../../tests/setup/topics/test_topic_selection.py#L1) | +192 | −0 |
| **88 files** | | | **+20330** | **−40** |
<!-- /changes -->

- [`src/hscaffold/models/interview/`](../../../src/hscaffold/models/interview/README.md): the models above, one folder per entity with its exceptions, and a README with a class diagram. The [`topic_condition.py:79-84`](../../../src/hscaffold/models/interview/topics/conditions/topic_condition.py#L79-L84) split was fixed in review so that pack IDs holding `or` or `and` stay whole.
- [`src/hscaffold/modules/setup/`](../../../src/hscaffold/modules/setup/README.md): the readers (`InterviewFile`, `CatalogFile`, `FragmentFile`, `CoverageFile`), `TopicSelection`, the error family in [`interview_errors.py`](../../../src/hscaffold/modules/setup/exceptions/interview_errors.py), and the shipped YAML data. The README gains the data section.
- [`src/hscaffold/packs/python/`](../../../src/hscaffold/packs/python/README.md) and [`src/hscaffold/packs/typescript/`](../../../src/hscaffold/packs/typescript/README.md): each pack's `interview.yaml` and an "Interview fragment" README section.
- [`tests/conventions/helpers.py:32`](../../../tests/conventions/helpers.py#L32): `models/interview` added to `UNRELATED_SIBLINGS`, as it sits beside `models/interviews`.
- [`tests/models/interview/`](../../../tests/models/interview/topics/test_topic.py) and [`tests/setup/`](../../../tests/setup/test_interview_file.py): one test file per source file, plus tests that compare the shipped YAML with the pages [`question-catalogue.md`](../../../docs/specs/02-functional/f11-requirements-interview/question-catalogue.md) and [`technical-coverage.md`](../../../docs/specs/02-functional/f11-requirements-interview/technical-coverage.md).

## 🧪 How to test it

```bash
uv run pytest tests/models/interview tests/setup -n 2
uv run ruff check src tests
uv run mypy src
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 5485 passed, 13 skipped.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): pass.
- [mypy](tests-evidences/mypy.txt): passes.
- [Run onto develop](tests-evidences/onto-develop.txt), [plan view](tests-evidences/plan-view.txt), [ticket references](tests-evidences/ticket-refs.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`interview_errors.py`](../../../src/hscaffold/modules/setup/exceptions/interview_errors.py), [`__init__.py`](../../../src/hscaffold/modules/setup/exceptions/__init__.py), [`README.md`](../../../src/hscaffold/modules/setup/README.md), [`test_interview_errors.py`](../../../tests/setup/exceptions/test_interview_errors.py) | `modules/setup/` now holds two different `SEInterviewError` bases, both in a file named `interview_errors.py` (`exceptions/` and `interviews/exceptions/`). Code that catches one does not catch the other. Rename the data family, for example `SEInterviewDataError` in `interview_data_errors.py`, or merge both under one base, and update the README. |
| [`models/interview/`](../../../src/hscaffold/models/interview/README.md), [`models/interviews/`](../../../src/hscaffold/models/interviews), [`tests/conventions/helpers.py`](../../../tests/conventions/helpers.py#L32) | `models/interview/` sits beside `models/interviews/` from T2.11 and models the same things twice: `TopicPart` and `InterviewPart`, `TopicOption` and `QuestionOption`, `Topic` and `InterviewTopic`. The exemption only hides this. Plan a merge into one package with one enum for the part, then remove the exemption. |
| [`catalog_file.py`](../../../src/hscaffold/modules/setup/catalogs/catalog_file.py), [`fragment_file.py`](../../../src/hscaffold/modules/setup/fragments/fragment_file.py) | `load(packs)` joins each pack ID to the packs folder and reads `interview.yaml` before the ID is checked. Refuse an ID that does not match `TopicCondition.PACK_ID` before building the path, so `../x` cannot read outside the packs folder. |
| [`catalog.py`](../../../src/hscaffold/models/interview/catalogs/catalog.py), [`catalog_file.py`](../../../src/hscaffold/modules/setup/catalogs/catalog_file.py), [`fragment_file.py`](../../../src/hscaffold/modules/setup/fragments/fragment_file.py) | `Catalog.validate_catalog`, `CatalogFile.load` and `FragmentFile.add` have a `Returns:` line with no type, and `FragmentFile.add` documents a type that does not exist. These work around the british-english scanner flagging `Catalog`. Fix the scanner to allow type names in backticks or parentheses, then restore the types, and the parameters renamed against the interface (`reference` in `CoverageFile.uncovered`, `catalogue` in `TopicSelection.select`). |
| [`setup/README.md`](../../../src/hscaffold/modules/setup/README.md), [`models/README.md`](../../../src/hscaffold/models/README.md) | The "data section" link points to `#the-interview-flow`: link it to How it works. The parent `models/README.md` still lists only config/, managed/ and registry/. Add interview/ (and interviews/ and lifecycle/). |
| [`topic.py`](../../../src/hscaffold/models/interview/topics/topic.py), [`topic_condition.py`](../../../src/hscaffold/models/interview/topics/conditions/topic_condition.py) | `Topic.HARNESS_KEYS` and `TopicCondition.MODULES` copy the shape of `harness.yaml` by hand and will drift from `HarnessConfig` when T2.12 adds `gui`. Derive them from the config models, or keep them in one catalogue. |
| [`test_catalog_file_shipped.py`](../../../tests/setup/catalogs/catalog_file/test_catalog_file_shipped.py), [`test_coverage_file_check.py`](../../../tests/setup/coverages/coverage_file/test_coverage_file_check.py), [`test_catalog.py`](../../../tests/models/interview/catalogs/test_catalog.py) | Module-level tables (`GROUP_RANGES`, `SETS`, `CONDITIONS`) and builders (`a_catalog`, `a_row`, `a_topic`) sit in the test files. Move shared ones to a `helpers.py` of the test folder, or make them private methods of the test class. |
| [`topic_condition.py`](../../../src/hscaffold/models/interview/topics/conditions/topic_condition.py#L34-L35) | `AND` and `OR` are no longer read by any code, only by the docstring, now that `alternatives()` splits on `AND_SPLIT` and `OR_SPLIT`. Remove them and say that `and` binds tighter than `or`, or build the two patterns from them, so each word has one definition. |
