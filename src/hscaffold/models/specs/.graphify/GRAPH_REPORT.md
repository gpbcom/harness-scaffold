# Graph Report - specs

## Corpus Check
- 6 files · ~1,042 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 54 nodes · 74 edges · 16 communities (0 shown, 16 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SpecTemplateKind
- SpecTemplate
- spec_template_exceptions.py
- SEInvalidSpecTemplateException
- SESpecTemplateInvalidFile
- SESpecTemplateInvalidId
- SESpecTemplateInvalidKind
- SESpecTemplateInvalidTarget
- SESpecTemplateInvalidVersion

## God Nodes (most connected - your core abstractions)
1. `SpecTemplate` - 12 edges
2. `SEInvalidSpecTemplateException` - 9 edges
3. `SpecTemplateKind` - 6 edges
4. `SESpecTemplateInvalidFile` - 3 edges
5. `SESpecTemplateInvalidId` - 3 edges
6. `SESpecTemplateInvalidKind` - 3 edges
7. `SESpecTemplateInvalidRequiredSections` - 3 edges
8. `SESpecTemplateInvalidTarget` - 3 edges
9. `SESpecTemplateInvalidVersion` - 3 edges
10. `Kind of specification template the tool ships. Attributes: PAGE: A page of the…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `SpecTemplate` --uses--> `SpecTemplateKind`  [INFERRED]
  spec_templates/spec_template.py → spec_templates/enums.py

## Import Cycles
- None detected.

## Communities (16 total, 16 thin omitted)

## Knowledge Gaps
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SpecTemplate` connect `SpecTemplate` to `SpecTemplateKind`, `JsonValue`, `spec_template.py`, `._stripped`, `field_validator`?**
  _High betweenness centrality (0.231) - this node is a cross-community bridge._
- **Why does `SpecTemplateKind` connect `SpecTemplateKind` to `SpecTemplate`?**
  _High betweenness centrality (0.104) - this node is a cross-community bridge._
- **Why does `SEInvalidSpecTemplateException` connect `SEInvalidSpecTemplateException` to `spec_template_exceptions.py`, `SESpecTemplateInvalidFile`, `SESpecTemplateInvalidId`, `SESpecTemplateInvalidKind`, `SESpecTemplateInvalidTarget`, `SESpecTemplateInvalidVersion`?**
  _High betweenness centrality (0.043) - this node is a cross-community bridge._