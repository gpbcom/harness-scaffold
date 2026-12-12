# Graph Report - specs

## Corpus Check
- 10 files · ~3,142 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 129 nodes · 154 edges · 12 communities (2 shown, 10 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SpecFolder
- spec_errors.py
- SpecTemplateSet
- TemplateSectionCheck
- templates

## God Nodes (most connected - your core abstractions)
1. `SpecFolder` - 15 edges
2. `SESpecError` - 9 edges
3. `SpecTemplateSet` - 9 edges
4. `TemplateSectionCheck` - 7 edges
5. `templates` - 7 edges
6. `SESpecFolderForeignFile` - 3 edges
7. `SESpecFolderInvalid` - 3 edges
8. `SESpecModuleOff` - 3 edges
9. `SESpecTemplateNoSection` - 3 edges
10. `SESpecTemplateSectionRemoved` - 3 edges

## Surprising Connections (you probably didn't know these)
- `SpecFolder` --uses--> `TemplateSectionCheck`  [INFERRED]
  folders/folder.py → templates/sections/template_section_check.py
- `SpecFolder` --uses--> `SpecTemplateSet`  [INFERRED]
  folders/folder.py → templates/template_set.py

## Import Cycles
- None detected.

## Communities (12 total, 10 thin omitted)

### Community 2 - "spec_errors.py"
Cohesion: 0.14
Nodes (7): SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecModuleOff, SESpecTemplateNoSection, SESpecTemplateSectionRemoved, SESpecTemplateSetUnreadable

### Community 6 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

## Knowledge Gaps
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SpecFolder` connect `SpecFolder` to `folder.py`, `SpecTemplateSet`, `TemplateSectionCheck`?**
  _High betweenness centrality (0.439) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `SpecFolder` (e.g. with `TemplateSectionCheck` and `SpecTemplateSet`) actually correct?**
  _`SpecFolder` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `SpecFolder` be split into smaller, more focused modules?**
  _Cohesion score 0.09113300492610837 - nodes in this community are weakly interconnected._
- **Why does `SpecTemplateSet` connect `SpecTemplateSet` to `SpecFolder`, `TemplateSectionCheck`, `template_set.py`?**
  _High betweenness centrality (0.228) - this node is a cross-community bridge._
- **Should `folder.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07692307692307693 - nodes in this community are weakly interconnected._
- **Why does `TemplateSectionCheck` connect `TemplateSectionCheck` to `SpecFolder`, `template_set.py`?**
  _High betweenness centrality (0.128) - this node is a cross-community bridge._
- **Should `spec_errors.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14035087719298245 - nodes in this community are weakly interconnected._