# Graph Report - interview

## Corpus Check
- 41 files · ~6,378 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 345 nodes · 485 edges · 37 communities (10 shown, 27 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 17 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Topic
- TopicCondition
- InterviewModel
- TopicQuestion
- SEInvalidTopicException
- CoverageRow
- hscaffold_exceptions
- SEInvalidTopicQuestionException
- SEInvalidCatalogException
- SEInvalidCoverageRowException
- SEInvalidProjectFactsException
- ProjectFacts
- SEInvalidFragmentTopicException
- TopicOption
- Coverage
- SEInvalidCoverageException

## God Nodes (most connected - your core abstractions)
1. `Topic` - 21 edges
2. `TopicQuestion` - 17 edges
3. `TopicCondition` - 13 edges
4. `Catalog` - 12 edges
5. `CoverageRow` - 12 edges
6. `InterviewModel` - 12 edges
7. `FragmentTopic` - 11 edges
8. `SEInvalidTopicException` - 11 edges
9. `TopicOption` - 10 edges
10. `ProjectFacts` - 9 edges

## Surprising Connections (you probably didn't know these)
- `Catalog` --uses--> `TopicPart`  [INFERRED]
  catalogs/catalog.py → topics/enums.py
- `CoverageRow` --uses--> `TopicCondition`  [INFERRED]
  coverages/rows/row.py → topics/conditions/condition.py
- `FragmentTopic` --uses--> `TopicCondition`  [INFERRED]
  fragments/topics/topic.py → topics/conditions/condition.py
- `FragmentTopic` --uses--> `TopicOption`  [INFERRED]
  fragments/topics/topic.py → topics/options/option.py
- `FragmentTopic` --uses--> `TopicQuestion`  [INFERRED]
  fragments/topics/topic.py → topics/questions/question.py

## Import Cycles
- None detected.

## Communities (37 total, 27 thin omitted)

### Community 0 - "Topic"
Cohesion: 0.10
Nodes (4): PageKind, TopicGroup, TopicPart, Topic

### Community 3 - "InterviewModel"
Cohesion: 0.10
Nodes (3): Fragment, FragmentTopic, InterviewModel

### Community 5 - "SEInvalidTopicException"
Cohesion: 0.14
Nodes (9): SEInvalidTopicException, SETopicInvalidBecomes, SETopicInvalidCondition, SETopicInvalidGroup, SETopicInvalidId, SETopicInvalidPart, SETopicInvalidQuestions, SETopicInvalidSets (+1 more)

### Community 7 - "hscaffold_exceptions"
Cohesion: 0.13
Nodes (7): SEFragmentDuplicateTopic, SEFragmentInvalidTopics, SEInvalidFragmentException, SEInvalidTopicOptionException, SETopicOptionInvalidAddedBy, SETopicOptionInvalidLabel, SETopicOptionInvalidRecommended

### Community 8 - "SEInvalidTopicQuestionException"
Cohesion: 0.17
Nodes (7): SEInvalidTopicQuestionException, SETopicQuestionInvalidAddedBy, SETopicQuestionInvalidCondition, SETopicQuestionInvalidId, SETopicQuestionInvalidOptions, SETopicQuestionInvalidOwnAnswer, SETopicQuestionInvalidText

### Community 9 - "SEInvalidCatalogException"
Cohesion: 0.20
Nodes (6): SECatalogDuplicateId, SECatalogDuplicateTitle, SECatalogInvalidTopics, SECatalogInvalidVersion, SECatalogLateAnswer, SEInvalidCatalogException

### Community 10 - "SEInvalidCoverageRowException"
Cohesion: 0.20
Nodes (6): SECoverageRowInvalidCoveredBy, SECoverageRowInvalidGap, SECoverageRowInvalidGroup, SECoverageRowInvalidSource, SECoverageRowInvalidTopic, SEInvalidCoverageRowException

### Community 11 - "SEInvalidProjectFactsException"
Cohesion: 0.20
Nodes (6): SEInvalidProjectFactsException, SEProjectFactsInvalidExisting, SEProjectFactsInvalidGui, SEProjectFactsInvalidLanguages, SEProjectFactsInvalidModules, SEProjectFactsInvalidOpeningAnswers

### Community 13 - "SEInvalidFragmentTopicException"
Cohesion: 0.23
Nodes (5): SEFragmentTopicEmpty, SEFragmentTopicInvalidOptions, SEFragmentTopicInvalidQuestions, SEFragmentTopicInvalidTopic, SEInvalidFragmentTopicException

### Community 16 - "SEInvalidCoverageException"
Cohesion: 0.27
Nodes (4): SECoverageDuplicateRow, SECoverageInvalidCheckedAgainst, SECoverageInvalidRows, SEInvalidCoverageException

## Knowledge Gaps
- **27 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Topic` connect `Topic` to `pydantic`, `TopicCondition`, `InterviewModel`, `TopicQuestion`?**
  _High betweenness centrality (0.100) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Topic` (e.g. with `TopicCondition` and `PageKind`) actually correct?**
  _`Topic` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `Topic` be split into smaller, more focused modules?**
  _Cohesion score 0.10416666666666667 - nodes in this community are weakly interconnected._
- **Why does `InterviewModel` connect `InterviewModel` to `Topic`, `pydantic`, `TopicCondition`, `TopicQuestion`, `CoverageRow`, `ProjectFacts`, `TopicOption`, `Coverage`?**
  _High betweenness centrality (0.097) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `TopicQuestion` (e.g. with `FragmentTopic` and `TopicCondition`) actually correct?**
  _`TopicQuestion` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `pydantic` be split into smaller, more focused modules?**
  _Cohesion score 0.12043010752688173 - nodes in this community are weakly interconnected._
- **Why does `TopicCondition` connect `TopicCondition` to `Topic`, `pydantic`, `InterviewModel`, `TopicQuestion`, `CoverageRow`, `ProjectFacts`, `TopicOption`?**
  _High betweenness centrality (0.077) - this node is a cross-community bridge._