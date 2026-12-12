# Graph Report - models

## Corpus Check
- 488 files · ~72,930 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3971 nodes · 5427 edges · 481 communities (119 shown, 362 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 57 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SafetyScanFinding
- RunJournal
- InterviewQuestion
- SetupSummary
- Diagnostic
- ChangePreview
- InterviewAnswer
- RegistryEntry
- SEInvalidInterviewAnswerException
- CoverageRow
- DriftFinding
- BoardItem
- SEInvalidBoardItemException
- adapter_errors.py
- SEInvalidInterviewQuestionException
- Handoff
- SEInvalidInterviewRecordException
- HarnessConfig
- PullRequest
- TopicQuestion
- Topic
- PlanTask
- RuleEntry
- SEInvalidPullRequestException
- SEInvalidInterviewTopicException
- IntegrationResult
- SEInvalidPlanTaskException
- SEInvalidJournalTaskException
- SetupStep
- SpecTemplate
- SEInvalidTopicException
- SEInvalidHandoffException
- SEProjectToolError
- SEInvalidSetupStepException
- WizardAnswers
- Catalog
- SEInvalidManagedFileException
- ManagedFile
- RuleReport
- SEInvalidAgentResultException
- AgentResult
- FixedCommandResult
- SEGitHostError
- SEInvalidChangePreviewException
- SEInvalidIntegrationResultException
- SetupState
- AgentRequest
- BranchProtection
- CheckResult
- PackOwnership
- TicketState
- RuleFinding
- RulePage
- SEInvalidAgentRequestException
- SEInvalidHarnessConfigException
- LanguageConfig
- enum
- SEInvalidBranchProtectionException
- SEInvalidTopicQuestionException
- SEInvalidManifestException
- OverrideReport
- Worktree
- ColumnMapping
- SEInvalidColumnMappingException
- SEInvalidRegistryEntryException
- SEInvalidRuleReportException
- SEInvalidRunJournalException
- SEInvalidSetupStateException
- SEInvalidSetupSummaryException
- SEInvalidSpecTemplateException
- FileSpec
- GitConfig
- PackDescription
- Manifest
- EnforcementRegistry
- ToolAvailability
- SEInvalidFileSpecException
- ScopeSpec
- RulesConfig
- CheckRun
- SEInvalidCatalogException
- SEInvalidCoverageRowException
- SEInvalidProjectFactsException
- ProjectFacts
- SEInvalidQuestionOptionException
- InterviewRecord
- InterviewTopic
- SEInvalidPackDescriptionException
- SEInvalidDoctorCheckException
- SEInvalidDiagnosticException
- SEInvalidSafetyScanFindingException
- SEInvalidWorktreeException
- SEInvalidItemLinkException
- ItemLink
- PmModel
- SEInvalidRuleEntryException
- SEInvalidRuleFindingException
- SEInvalidRulePageException
- LanguageChoice
- AdapterDescription
- HeadlessCommand
- SEInvalidRulesConfigException
- GitAccess
- Degradation
- git_adapters/enums.py
- WorkflowRun
- hscaffold_exceptions
- RenderedFile
- InterviewModel
- FragmentTopic
- CiStep
- CodeItem
- PackSetting
- ToolchainCommand
- GapChange
- SEInvalidToolAvailabilityException
- SEInvalidAdapterDescriptionException
- SEInvalidHeadlessCommandException
- SEInvalidScopeSpecException
- Approval
- SEInvalidCheckRunException
- SEInvalidDegradationException
- SEInvalidWorkflowRunException
- SEInvalidFragmentTopicException
- TopicOption
- SEInvalidCiStepException
- SEInvalidCodeItemException
- SEInvalidPackSettingException
- SEInvalidToolchainCommandException
- ScopeRoots
- SEInvalidOverrideReportException
- SEInvalidSafetyScanPatternException
- Template
- GitRefusal
- AccessCheck
- Degradation
- SEInvalidDegradationException
- SEInvalidFiledIssueException
- FiledIssue
- SEInvalidGapChangeException
- SEInvalidCheckResultException
- SEInvalidSummaryFileGroupException
- AgentStatus
- AgentOutput
- Lack
- SEInvalidGitConfigException
- GitAccount
- GitHostDescription
- PipelineFile
- TopicCondition
- ScanFinding
- ScanMarker
- PackRule
- SkeletonFile
- Override
- Enforcer
- EnforcerKind
- SEInvalidAgentOutputException
- SEInvalidLackException
- ProjectManagementConfig
- SEInvalidFixedCommandResultException
- SEInvalidGitAccessException
- SEInvalidGitAccountException
- SEInvalidGitHostDescriptionException
- SEInvalidPipelineFileException
- SEInvalidCoverageException
- SEInvalidTopicOptionException
- SEInvalidScanFindingException
- SEInvalidScanMarkerException
- SEInvalidPackRuleException
- SEInvalidSkeletonFileException
- SEInvalidFileChangeException
- SEInvalidDriftFindingException
- ManifestEntry
- SEInvalidOverrideException
- SEInvalidRenderedFileException
- SEInvalidTemplateException
- SEInvalidGitRefusalException
- SEInvalidAccessCheckException
- ToolDescription
- SEInvalidToolDescriptionException
- SEInvalidProjectBoardException
- SEInvalidToolAccountException
- ToolAccount
- SEInvalidRegistryContractException
- SEInvalidEnforcerException
- SEInvalidLanguageChoiceException
- SEInvalidSummaryClashException
- SEInvalidWizardAnswersException
- HarnessSection
- SEInvalidLanguageConfigException
- SEInvalidProjectManagementConfigException
- GitBranch
- GitIssue
- PageKind
- PackRecognition
- SetupStepState
- summaries/enums.py
- ProjectConfig
- SEInvalidApprovalException
- SEInvalidGitBranchException
- SEInvalidGitIssueException
- SEInvalidFragmentException
- SEInvalidPackRecognitionException
- SEInvalidScopeRootsException
- SEInvalidPackOwnershipException
- SEInvalidSafetyScanQuestionException
- AdapterCapability
- AiToolScope
- SEInvalidAiToolConfigException
- hscaffold_models_config_harness_config_exceptions
- ModulesConfig
- SEInvalidProjectConfigException
- InterviewPart
- CostClass
- OverrideMode
- GitHost
- ProjectManagementTool
- RecordStatus
- RelativePath
- ManagedFileKind
- CheckStatus

## God Nodes (most connected - your core abstractions)
1. `SetupStep` - 26 edges
2. `InterviewAnswer` - 21 edges
3. `InterviewRecord` - 21 edges
4. `HarnessConfig` - 19 edges
5. `Topic` - 19 edges
6. `SEInvalidInterviewAnswerException` - 19 edges
7. `TopicQuestion` - 17 edges
8. `BoardItem` - 17 edges
9. `SEInvalidHarnessConfigException` - 16 edges
10. `InterviewQuestion` - 16 edges

## Surprising Connections (you probably didn't know these)
- `AgentResult` --uses--> `Lack`  [INFERRED]
  agent_runs/results/result.py → ai_adapters/lacks/lack.py
- `WizardAnswers` --uses--> `GitConfig`  [INFERRED]
  setup/wizard_answers/wizard_answers.py → config/git/git_config.py
- `WizardAnswers` --uses--> `ModulesConfig`  [INFERRED]
  setup/wizard_answers/wizard_answers.py → config/modules/modules_config.py
- `WizardAnswers` --uses--> `ProjectConfig`  [INFERRED]
  setup/wizard_answers/wizard_answers.py → config/project/project_config.py
- `WizardAnswers` --uses--> `ProjectManagementConfig`  [INFERRED]
  setup/wizard_answers/wizard_answers.py → config/project_management/project_management_config.py

## Import Cycles
- None detected.

## Communities (481 total, 362 thin omitted)

### Community 0 - "SafetyScanFinding"
Cohesion: 0.06
Nodes (5): SafetyScanAnswer, SafetyScanKind, SafetyScanFinding, SafetyScanPattern, SafetyScanQuestion

### Community 1 - "RunJournal"
Cohesion: 0.06
Nodes (3): JournalTaskState, RunJournal, JournalTask

### Community 3 - "SetupSummary"
Cohesion: 0.06
Nodes (3): SummaryClash, SummaryFileGroup, SetupSummary

### Community 4 - "Diagnostic"
Cohesion: 0.06
Nodes (4): DoctorCheck, CheckSection, CheckStatus, Diagnostic

### Community 5 - "ChangePreview"
Cohesion: 0.07
Nodes (3): FileChange, ChangeKind, ChangePreview

### Community 7 - "RegistryEntry"
Cohesion: 0.08
Nodes (3): RegistryContract, RegistryEntry, RegistryKind

### Community 8 - "SEInvalidInterviewAnswerException"
Cohesion: 0.08
Nodes (17): SEInterviewAnswerInvalidAnswer, SEInterviewAnswerInvalidGivenBy, SEInterviewAnswerInvalidHarnessKey, SEInterviewAnswerInvalidHistory, SEInterviewAnswerInvalidId, SEInterviewAnswerInvalidOn, SEInterviewAnswerInvalidOption, SEInterviewAnswerInvalidProposedBy (+9 more)

### Community 12 - "DriftFinding"
Cohesion: 0.09
Nodes (3): DriftFinding, DriftState, DriftReport

### Community 14 - "SEInvalidBoardItemException"
Cohesion: 0.10
Nodes (14): SEBoardItemInvalidAssignee, SEBoardItemInvalidBlockedBy, SEBoardItemInvalidClosed, SEBoardItemInvalidColumn, SEBoardItemInvalidKind, SEBoardItemInvalidLabels, SEBoardItemInvalidMilestone, SEBoardItemInvalidParent (+6 more)

### Community 15 - "adapter_errors.py"
Cohesion: 0.09
Nodes (10): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown, SELanguagePackError, SELanguagePackSettingsUnreadableError (+2 more)

### Community 17 - "SEInvalidInterviewQuestionException"
Cohesion: 0.10
Nodes (13): SEInterviewQuestionDuplicateOption, SEInterviewQuestionInvalidHarnessKey, SEInterviewQuestionInvalidId, SEInterviewQuestionInvalidOptions, SEInterviewQuestionInvalidPart, SEInterviewQuestionInvalidPosition, SEInterviewQuestionInvalidText, SEInterviewQuestionInvalidTopicId (+5 more)

### Community 21 - "SEInvalidInterviewRecordException"
Cohesion: 0.12
Nodes (11): SEInterviewRecordDuplicateTopic, SEInterviewRecordInvalidAiTool, SEInterviewRecordInvalidCatalogueVersion, SEInterviewRecordInvalidConfirmation, SEInterviewRecordInvalidConfirmedBy, SEInterviewRecordInvalidConfirmedOn, SEInterviewRecordInvalidProjectName, SEInterviewRecordInvalidStarted (+3 more)

### Community 28 - "SEInvalidPullRequestException"
Cohesion: 0.13
Nodes (10): SEInvalidPullRequestException, SEPullRequestInvalidAddress, SEPullRequestInvalidApprovals, SEPullRequestInvalidBase, SEPullRequestInvalidChecks, SEPullRequestInvalidDraft, SEPullRequestInvalidHead, SEPullRequestInvalidLabels (+2 more)

### Community 29 - "SEInvalidInterviewTopicException"
Cohesion: 0.13
Nodes (10): SEInterviewTopicDuplicateAnswer, SEInterviewTopicForeignAnswer, SEInterviewTopicInvalidAnswers, SEInterviewTopicInvalidId, SEInterviewTopicInvalidPart, SEInterviewTopicInvalidReason, SEInterviewTopicInvalidState, SEInterviewTopicInvalidTitle (+2 more)

### Community 31 - "SEInvalidPlanTaskException"
Cohesion: 0.13
Nodes (10): SEInvalidPlanTaskException, SEPlanTaskInvalidAgent, SEPlanTaskInvalidBrief, SEPlanTaskInvalidCovers, SEPlanTaskInvalidDependsOn, SEPlanTaskInvalidDoneWhen, SEPlanTaskInvalidFiles, SEPlanTaskInvalidId (+2 more)

### Community 32 - "SEInvalidJournalTaskException"
Cohesion: 0.13
Nodes (10): SEInvalidJournalTaskException, SEJournalTaskEndedBeforeStarted, SEJournalTaskInvalidDigest, SEJournalTaskInvalidEnded, SEJournalTaskInvalidHandoff, SEJournalTaskInvalidId, SEJournalTaskInvalidStarted, SEJournalTaskInvalidState (+2 more)

### Community 36 - "SEInvalidTopicException"
Cohesion: 0.14
Nodes (9): SEInvalidTopicException, SETopicInvalidBecomes, SETopicInvalidCondition, SETopicInvalidGroup, SETopicInvalidId, SETopicInvalidPart, SETopicInvalidQuestions, SETopicInvalidSets (+1 more)

### Community 37 - "SEInvalidHandoffException"
Cohesion: 0.14
Nodes (9): SEHandoffBlockedWithoutBlockers, SEHandoffInvalidAssumptions, SEHandoffInvalidBaseTree, SEHandoffInvalidBlockedBy, SEHandoffInvalidFiles, SEHandoffInvalidPatch, SEHandoffInvalidStatus, SEHandoffInvalidTask (+1 more)

### Community 38 - "SEProjectToolError"
Cohesion: 0.14
Nodes (8): SEProjectToolClaimedError, SEProjectToolColumnError, SEProjectToolError, SEProjectToolRateLimitedError, SEProjectToolRefusedError, SEProjectToolTransitionError, SEProjectToolUnauthorizedError, SEProjectToolUnreachableError

### Community 39 - "SEInvalidSetupStepException"
Cohesion: 0.14
Nodes (9): SEInvalidSetupStepException, SESetupStepInvalidEndedAt, SESetupStepInvalidFiles, SESetupStepInvalidId, SESetupStepInvalidOrder, SESetupStepInvalidReason, SESetupStepInvalidStartedAt, SESetupStepInvalidState (+1 more)

### Community 44 - "SEInvalidManagedFileException"
Cohesion: 0.14
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 47 - "SEInvalidAgentResultException"
Cohesion: 0.16
Nodes (8): SEAgentResultEndedBeforeStarted, SEAgentResultInvalidEnded, SEAgentResultInvalidLacks, SEAgentResultInvalidOutput, SEAgentResultInvalidStarted, SEAgentResultInvalidStatus, SEAgentResultInvalidTaskId, SEInvalidAgentResultException

### Community 50 - "SEGitHostError"
Cohesion: 0.15
Nodes (7): SEGitHostError, SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError, SEGitHostUnreachableError

### Community 51 - "SEInvalidChangePreviewException"
Cohesion: 0.16
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 52 - "SEInvalidIntegrationResultException"
Cohesion: 0.16
Nodes (8): SEIntegrationResultConflictWithoutTask, SEIntegrationResultInvalidAppended, SEIntegrationResultInvalidConflictOwners, SEIntegrationResultInvalidConflictTask, SEIntegrationResultInvalidIntegrated, SEIntegrationResultInvalidPending, SEIntegrationResultInvalidRefused, SEInvalidIntegrationResultException

### Community 59 - "TicketState"
Cohesion: 0.18
Nodes (5): BoardItemKind, FiledIssueKind, LinkKind, PmCapability, TicketState

### Community 62 - "SEInvalidAgentRequestException"
Cohesion: 0.17
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 64 - "SEInvalidHarnessConfigException"
Cohesion: 0.17
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 66 - "enum"
Cohesion: 0.12
Nodes (3): GitAction, AgentRole, SpecTemplateKind

### Community 67 - "SEInvalidBranchProtectionException"
Cohesion: 0.17
Nodes (7): SEBranchProtectionInvalidBranch, SEBranchProtectionInvalidForcePushAllowed, SEBranchProtectionInvalidNotes, SEBranchProtectionInvalidRequiredApprovals, SEBranchProtectionInvalidRequiredChecks, SEBranchProtectionInvalidSignedCommits, SEInvalidBranchProtectionException

### Community 69 - "SEInvalidTopicQuestionException"
Cohesion: 0.17
Nodes (7): SEInvalidTopicQuestionException, SETopicQuestionInvalidAddedBy, SETopicQuestionInvalidCondition, SETopicQuestionInvalidId, SETopicQuestionInvalidOptions, SETopicQuestionInvalidOwnAnswer, SETopicQuestionInvalidText

### Community 70 - "SEInvalidManifestException"
Cohesion: 0.17
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 74 - "SEInvalidColumnMappingException"
Cohesion: 0.17
Nodes (7): SEColumnMappingInvalidBacklog, SEColumnMappingInvalidDone, SEColumnMappingInvalidInReview, SEColumnMappingInvalidPlanned, SEColumnMappingInvalidReady, SEColumnMappingInvalidRunning, SEInvalidColumnMappingException

### Community 75 - "SEInvalidRegistryEntryException"
Cohesion: 0.17
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 76 - "SEInvalidRuleReportException"
Cohesion: 0.17
Nodes (7): SEInvalidRuleReportException, SERuleReportInvalidEntries, SERuleReportInvalidFindings, SERuleReportInvalidPageCount, SERuleReportInvalidRegistry, SERuleReportInvalidRegistryPath, SERuleReportInvalidStatementLinesMax

### Community 77 - "SEInvalidRunJournalException"
Cohesion: 0.17
Nodes (7): SEInvalidRunJournalException, SERunJournalDuplicateTask, SERunJournalInvalidOwnFiles, SERunJournalInvalidPlanDigest, SERunJournalInvalidTasks, SERunJournalInvalidTicket, SERunJournalUnknownTask

### Community 78 - "SEInvalidSetupStateException"
Cohesion: 0.17
Nodes (7): SEInvalidSetupStateException, SESetupStateDuplicateId, SESetupStateDuplicateOrder, SESetupStateInvalidConfigHash, SESetupStateInvalidEngineVersion, SESetupStateInvalidSteps, SESetupStateUnknownStep

### Community 79 - "SEInvalidSetupSummaryException"
Cohesion: 0.17
Nodes (7): SEInvalidSetupSummaryException, SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings

### Community 80 - "SEInvalidSpecTemplateException"
Cohesion: 0.17
Nodes (7): SEInvalidSpecTemplateException, SESpecTemplateInvalidFile, SESpecTemplateInvalidId, SESpecTemplateInvalidKind, SESpecTemplateInvalidRequiredSections, SESpecTemplateInvalidTarget, SESpecTemplateInvalidVersion

### Community 88 - "SEInvalidFileSpecException"
Cohesion: 0.20
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 92 - "SEInvalidCatalogException"
Cohesion: 0.20
Nodes (6): SECatalogDuplicateId, SECatalogDuplicateTitle, SECatalogInvalidTopics, SECatalogInvalidVersion, SECatalogLateAnswer, SEInvalidCatalogException

### Community 93 - "SEInvalidCoverageRowException"
Cohesion: 0.20
Nodes (6): SECoverageRowInvalidCoveredBy, SECoverageRowInvalidGap, SECoverageRowInvalidGroup, SECoverageRowInvalidSource, SECoverageRowInvalidTopic, SEInvalidCoverageRowException

### Community 94 - "SEInvalidProjectFactsException"
Cohesion: 0.20
Nodes (6): SEInvalidProjectFactsException, SEProjectFactsInvalidExisting, SEProjectFactsInvalidGui, SEProjectFactsInvalidLanguages, SEProjectFactsInvalidModules, SEProjectFactsInvalidOpeningAnswers

### Community 96 - "SEInvalidQuestionOptionException"
Cohesion: 0.20
Nodes (6): SEInvalidQuestionOptionException, SEQuestionOptionInvalidDescription, SEQuestionOptionInvalidId, SEQuestionOptionInvalidLabel, SEQuestionOptionInvalidProposedFrom, SEQuestionOptionInvalidRecommended

### Community 100 - "SEInvalidPackDescriptionException"
Cohesion: 0.20
Nodes (6): SEInvalidPackDescriptionException, SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName, SEPackDescriptionInvalidToolchains

### Community 101 - "SEInvalidDoctorCheckException"
Cohesion: 0.20
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 102 - "SEInvalidDiagnosticException"
Cohesion: 0.20
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 103 - "SEInvalidSafetyScanFindingException"
Cohesion: 0.20
Nodes (6): SEInvalidSafetyScanFindingException, SESafetyScanFindingInvalidCheck, SESafetyScanFindingInvalidKind, SESafetyScanFindingInvalidLine, SESafetyScanFindingInvalidPath, SESafetyScanFindingInvalidWhat

### Community 104 - "SEInvalidWorktreeException"
Cohesion: 0.20
Nodes (6): SEInvalidWorktreeException, SEWorktreeInvalidBaseTree, SEWorktreeInvalidPath, SEWorktreeInvalidStartCommit, SEWorktreeInvalidTask, SEWorktreeInvalidTicket

### Community 105 - "SEInvalidItemLinkException"
Cohesion: 0.20
Nodes (6): SEInvalidItemLinkException, SEItemLinkInvalidExact, SEItemLinkInvalidFromId, SEItemLinkInvalidKind, SEItemLinkInvalidToId, SEItemLinkInvalidToolLink

### Community 108 - "SEInvalidRuleEntryException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleEntryException, SERuleEntryInvalidId, SERuleEntryInvalidLine, SERuleEntryInvalidRetired, SERuleEntryInvalidStatement, SERuleEntryInvalidTitle

### Community 109 - "SEInvalidRuleFindingException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleFindingException, SERuleFindingInvalidFile, SERuleFindingInvalidKind, SERuleFindingInvalidLine, SERuleFindingInvalidRuleId, SERuleFindingInvalidSubject

### Community 110 - "SEInvalidRulePageException"
Cohesion: 0.20
Nodes (6): SEInvalidRulePageException, SERulePageInvalidCheck, SERulePageInvalidId, SERulePageInvalidRule, SERulePageInvalidTitle, SERulePageInvalidWhy

### Community 114 - "SEInvalidRulesConfigException"
Cohesion: 0.22
Nodes (6): SEInvalidRulesConfigException, SERulesConfigInvalidIdPrefix, SERulesConfigInvalidIndexPath, SERulesConfigInvalidPagesDir, SERulesConfigInvalidRegistryPath, SERulesConfigInvalidStatementLinesMax

### Community 117 - "git_adapters/enums.py"
Cohesion: 0.26
Nodes (5): CheckState, GitAccountKind, GitCaller, GitHostCapability, PullRequestState

### Community 119 - "hscaffold_exceptions"
Cohesion: 0.18
Nodes (4): SEDriftReportInvalidFindings, SEInvalidDriftReportException, SEEnforcementRegistryInvalidRules, SEInvalidEnforcementRegistryException

### Community 128 - "SEInvalidToolAvailabilityException"
Cohesion: 0.23
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 129 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.23
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 130 - "SEInvalidHeadlessCommandException"
Cohesion: 0.23
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 131 - "SEInvalidScopeSpecException"
Cohesion: 0.23
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 133 - "SEInvalidCheckRunException"
Cohesion: 0.23
Nodes (5): SECheckRunInvalidAddress, SECheckRunInvalidName, SECheckRunInvalidRunAt, SECheckRunInvalidState, SEInvalidCheckRunException

### Community 134 - "SEInvalidDegradationException"
Cohesion: 0.23
Nodes (5): SEDegradationInvalidInstead, SEDegradationInvalidOff, SEDegradationInvalidOperation, SEDegradationInvalidReason, SEInvalidDegradationException

### Community 135 - "SEInvalidWorkflowRunException"
Cohesion: 0.23
Nodes (5): SEInvalidWorkflowRunException, SEWorkflowRunInvalidAddress, SEWorkflowRunInvalidId, SEWorkflowRunInvalidState, SEWorkflowRunInvalidWorkflow

### Community 136 - "SEInvalidFragmentTopicException"
Cohesion: 0.23
Nodes (5): SEFragmentTopicEmpty, SEFragmentTopicInvalidOptions, SEFragmentTopicInvalidQuestions, SEFragmentTopicInvalidTopic, SEInvalidFragmentTopicException

### Community 138 - "SEInvalidCiStepException"
Cohesion: 0.23
Nodes (5): SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions, SECiStepInvalidWorkingFolder, SEInvalidCiStepException

### Community 139 - "SEInvalidCodeItemException"
Cohesion: 0.23
Nodes (5): SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine, SECodeItemInvalidName, SEInvalidCodeItemException

### Community 140 - "SEInvalidPackSettingException"
Cohesion: 0.23
Nodes (5): SEInvalidPackSettingException, SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine, SEPackSettingInvalidStatement

### Community 141 - "SEInvalidToolchainCommandException"
Cohesion: 0.23
Nodes (5): SEInvalidToolchainCommandException, SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName, SEToolchainCommandInvalidWorkingFolder

### Community 143 - "SEInvalidOverrideReportException"
Cohesion: 0.23
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 144 - "SEInvalidSafetyScanPatternException"
Cohesion: 0.23
Nodes (5): SEInvalidSafetyScanPatternException, SESafetyScanPatternInvalidKind, SESafetyScanPatternInvalidName, SESafetyScanPatternInvalidPattern, SESafetyScanPatternInvalidWhat

### Community 149 - "SEInvalidDegradationException"
Cohesion: 0.23
Nodes (5): SEDegradationInvalidAdapter, SEDegradationInvalidInstead, SEDegradationInvalidOperation, SEDegradationInvalidReason, SEInvalidDegradationException

### Community 150 - "SEInvalidFiledIssueException"
Cohesion: 0.23
Nodes (5): SEFiledIssueInvalidFingerprint, SEFiledIssueInvalidKind, SEFiledIssueInvalidToolId, SEFiledIssueInvalidUrl, SEInvalidFiledIssueException

### Community 152 - "SEInvalidGapChangeException"
Cohesion: 0.23
Nodes (5): SEGapChangeInvalidFixPaths, SEGapChangeInvalidRuleIds, SEGapChangeInvalidTestPaths, SEGapChangeInvalidTestsPassingWithoutFix, SEInvalidGapChangeException

### Community 153 - "SEInvalidCheckResultException"
Cohesion: 0.23
Nodes (5): SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired, SECheckResultInvalidStatus, SEInvalidCheckResultException

### Community 154 - "SEInvalidSummaryFileGroupException"
Cohesion: 0.23
Nodes (5): SEInvalidSummaryFileGroupException, SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep

### Community 155 - "AgentStatus"
Cohesion: 0.29
Nodes (4): AgentKind, AgentStatus, AgentTier, AgentTool

### Community 158 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 171 - "SEInvalidAgentOutputException"
Cohesion: 0.27
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 172 - "SEInvalidLackException"
Cohesion: 0.27
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 174 - "SEInvalidFixedCommandResultException"
Cohesion: 0.27
Nodes (4): SEFixedCommandResultInvalidArgv, SEFixedCommandResultInvalidExitCode, SEFixedCommandResultInvalidOutput, SEInvalidFixedCommandResultException

### Community 175 - "SEInvalidGitAccessException"
Cohesion: 0.27
Nodes (4): SEGitAccessInvalidAccount, SEGitAccessInvalidNeededScopes, SEGitAccessInvalidScopes, SEInvalidGitAccessException

### Community 176 - "SEInvalidGitAccountException"
Cohesion: 0.27
Nodes (4): SEGitAccountInvalidDisplayName, SEGitAccountInvalidKind, SEGitAccountInvalidLogin, SEInvalidGitAccountException

### Community 177 - "SEInvalidGitHostDescriptionException"
Cohesion: 0.27
Nodes (4): SEGitHostDescriptionInvalidCapabilities, SEGitHostDescriptionInvalidId, SEGitHostDescriptionInvalidInterfaceVersion, SEInvalidGitHostDescriptionException

### Community 178 - "SEInvalidPipelineFileException"
Cohesion: 0.27
Nodes (4): SEInvalidPipelineFileException, SEPipelineFileInvalidKind, SEPipelineFileInvalidPath, SEPipelineFileInvalidTemplate

### Community 180 - "SEInvalidCoverageException"
Cohesion: 0.27
Nodes (4): SECoverageDuplicateRow, SECoverageInvalidCheckedAgainst, SECoverageInvalidRows, SEInvalidCoverageException

### Community 181 - "SEInvalidTopicOptionException"
Cohesion: 0.27
Nodes (4): SEInvalidTopicOptionException, SETopicOptionInvalidAddedBy, SETopicOptionInvalidLabel, SETopicOptionInvalidRecommended

### Community 182 - "SEInvalidScanFindingException"
Cohesion: 0.27
Nodes (4): SEInvalidScanFindingException, SEScanFindingInvalidHarnessKey, SEScanFindingInvalidSource, SEScanFindingInvalidValue

### Community 183 - "SEInvalidScanMarkerException"
Cohesion: 0.27
Nodes (4): SEInvalidScanMarkerException, SEScanMarkerInvalidFile, SEScanMarkerInvalidHarnessKey, SEScanMarkerInvalidValue

### Community 184 - "SEInvalidPackRuleException"
Cohesion: 0.27
Nodes (4): SEInvalidPackRuleException, SEPackRuleInvalidEnforcers, SEPackRuleInvalidName, SEPackRuleInvalidStatement

### Community 185 - "SEInvalidSkeletonFileException"
Cohesion: 0.27
Nodes (4): SEInvalidSkeletonFileException, SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath, SESkeletonFileInvalidTemplate

### Community 186 - "SEInvalidFileChangeException"
Cohesion: 0.27
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 187 - "SEInvalidDriftFindingException"
Cohesion: 0.27
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 189 - "SEInvalidOverrideException"
Cohesion: 0.27
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 190 - "SEInvalidRenderedFileException"
Cohesion: 0.27
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 191 - "SEInvalidTemplateException"
Cohesion: 0.27
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 192 - "SEInvalidGitRefusalException"
Cohesion: 0.27
Nodes (4): SEGitRefusalInvalidAction, SEGitRefusalInvalidAt, SEGitRefusalInvalidTask, SEInvalidGitRefusalException

### Community 193 - "SEInvalidAccessCheckException"
Cohesion: 0.27
Nodes (4): SEAccessCheckInvalidAccount, SEAccessCheckInvalidGranted, SEAccessCheckInvalidNeeded, SEInvalidAccessCheckException

### Community 195 - "SEInvalidToolDescriptionException"
Cohesion: 0.27
Nodes (4): SEInvalidToolDescriptionException, SEToolDescriptionInvalidCapabilities, SEToolDescriptionInvalidInterfaceVersion, SEToolDescriptionInvalidToolId

### Community 196 - "SEInvalidProjectBoardException"
Cohesion: 0.27
Nodes (4): SEInvalidProjectBoardException, SEProjectBoardInvalidName, SEProjectBoardInvalidToolId, SEProjectBoardInvalidUrl

### Community 197 - "SEInvalidToolAccountException"
Cohesion: 0.27
Nodes (4): SEInvalidToolAccountException, SEToolAccountInvalidDisplayName, SEToolAccountInvalidHandle, SEToolAccountInvalidId

### Community 199 - "SEInvalidRegistryContractException"
Cohesion: 0.27
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 200 - "SEInvalidEnforcerException"
Cohesion: 0.27
Nodes (4): SEEnforcerInvalidKind, SEEnforcerInvalidPath, SEEnforcerInvalidWhat, SEInvalidEnforcerException

### Community 201 - "SEInvalidLanguageChoiceException"
Cohesion: 0.27
Nodes (4): SEInvalidLanguageChoiceException, SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId, SELanguageChoiceInvalidToolchain

### Community 202 - "SEInvalidSummaryClashException"
Cohesion: 0.27
Nodes (4): SEInvalidSummaryClashException, SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps

### Community 203 - "SEInvalidWizardAnswersException"
Cohesion: 0.27
Nodes (4): SEInvalidWizardAnswersException, SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview, SEWizardAnswersInvalidLanguages

### Community 205 - "SEInvalidLanguageConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageConfigException, SELanguageConfigInvalidId, SELanguageConfigInvalidToolchain, SELanguageConfigUnknownToolchain

### Community 206 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 209 - "PageKind"
Cohesion: 0.33
Nodes (3): PageKind, TopicGroup, TopicPart

### Community 212 - "summaries/enums.py"
Cohesion: 0.33
Nodes (3): SummaryChoice, SummaryGroupKind, SummaryStep

### Community 214 - "SEInvalidApprovalException"
Cohesion: 0.32
Nodes (3): SEApprovalInvalidAccount, SEApprovalInvalidApprovedAt, SEInvalidApprovalException

### Community 215 - "SEInvalidGitBranchException"
Cohesion: 0.32
Nodes (3): SEGitBranchInvalidCommit, SEGitBranchInvalidName, SEInvalidGitBranchException

### Community 216 - "SEInvalidGitIssueException"
Cohesion: 0.32
Nodes (3): SEGitIssueInvalidAddress, SEGitIssueInvalidNumber, SEInvalidGitIssueException

### Community 217 - "SEInvalidFragmentException"
Cohesion: 0.32
Nodes (3): SEFragmentDuplicateTopic, SEFragmentInvalidTopics, SEInvalidFragmentException

### Community 218 - "SEInvalidPackRecognitionException"
Cohesion: 0.32
Nodes (3): SEInvalidPackRecognitionException, SEPackRecognitionInvalidFolders, SEPackRecognitionInvalidPackageManager

### Community 219 - "SEInvalidScopeRootsException"
Cohesion: 0.32
Nodes (3): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject

### Community 220 - "SEInvalidPackOwnershipException"
Cohesion: 0.32
Nodes (3): SEInvalidPackOwnershipException, SEPackOwnershipInvalidFolders, SEPackOwnershipInvalidPack

### Community 221 - "SEInvalidSafetyScanQuestionException"
Cohesion: 0.32
Nodes (3): SEInvalidSafetyScanQuestionException, SESafetyScanQuestionInvalidFinding, SESafetyScanQuestionInvalidOptions

### Community 226 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 229 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

## Knowledge Gaps
- **362 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AgentResult` connect `AgentResult` to `AgentStatus`, `AgentOutput`, `Lack`, `agent_runs/results/result.py`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Should `SafetyScanFinding` be split into smaller, more focused modules?**
  _Cohesion score 0.05714285714285714 - nodes in this community are weakly interconnected._
- **Why does `RuleEntry` connect `RuleEntry` to `pydantic`, `RuleReport`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Should `RunJournal` be split into smaller, more focused modules?**
  _Cohesion score 0.05551020408163265 - nodes in this community are weakly interconnected._
- **Why does `PullRequest` connect `PullRequest` to `typing`, `CheckRun`, `Approval`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Should `InterviewQuestion` be split into smaller, more focused modules?**
  _Cohesion score 0.0666049953746531 - nodes in this community are weakly interconnected._
- **Should `SetupSummary` be split into smaller, more focused modules?**
  _Cohesion score 0.06105457909343201 - nodes in this community are weakly interconnected._