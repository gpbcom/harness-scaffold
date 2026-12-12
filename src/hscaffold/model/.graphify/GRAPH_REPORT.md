# Graph Report - model

## Corpus Check
- 576 files · ~80,697 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4426 nodes · 5967 edges · 565 communities (136 shown, 429 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 43 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SafetyScanFinding
- RunJournal
- InterviewQuestion
- SetupSummary
- Diagnostic
- AgentResult
- ChangePreview
- RegistryEntry
- SEInvalidInterviewAnswerException
- LanguageChoice
- InterviewAnswer
- CoverageRow
- DriftFinding
- SEInvalidBoardItemException
- BoardItem
- SEInvalidInterviewQuestionException
- InterviewTopic
- AgentRequest
- CredentialToken
- Handoff
- CreditGrant
- SEInvalidInterviewRecordException
- SEInvalidRunSnapshotException
- HarnessConfig
- PullRequest
- TopicQuestion
- Topic
- PlanTask
- RuleEntry
- SEInvalidPullRequestException
- InterviewRecord
- SEInvalidInterviewTopicException
- IntegrationResult
- SEInvalidPlanTaskException
- SEInvalidJournalTaskException
- SetupStep
- RunSnapshot
- SpecTemplate
- GitConfig
- SEInvalidTopicException
- SEInvalidHandoffException
- SEProjectToolError
- SEInvalidSetupStepException
- CreditBudget
- CreditWait
- Catalog
- SEInvalidManagedFileException
- ManagedFile
- ProgressAgentLine
- RuleReport
- FixedCommandResult
- SEGitHostError
- SEInvalidChangePreviewException
- Override
- SEInvalidIntegrationResultException
- SEInvalidProgressAgentLineException
- SEInvalidAgentResultException
- SetupState
- enum
- BranchProtection
- CheckResult
- PackOwnership
- TicketState
- RuleFinding
- RulePage
- adapter_errors.py
- SEInvalidHarnessConfigException
- LanguageConfig
- CreditHold
- SEInvalidBranchProtectionException
- SEInvalidTopicQuestionException
- SEInvalidManifestException
- OverrideReport
- Worktree
- SEInvalidColumnMappingException
- ColumnMapping
- MachineReading
- SEInvalidRegistryEntryException
- SEInvalidRuleReportException
- SEInvalidAgentRequestException
- SEInvalidRunJournalException
- SEInvalidSetupStateException
- SEInvalidSetupSummaryException
- SEInvalidSpecTemplateException
- FileSpec
- PackDescription
- Manifest
- GitRefusal
- ProgressReport
- EnforcementRegistry
- ToolAvailability
- SEInvalidFileSpecException
- ScopeSpec
- RulesConfig
- SEInvalidCreditGrantException
- SEInvalidCreditWaitException
- CheckRun
- SEInvalidCatalogException
- SEInvalidCoverageRowException
- SEInvalidProjectFactsException
- ProjectFacts
- SEInvalidQuestionOptionException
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
- AdapterDescription
- HeadlessCommand
- SEInvalidRulesConfigException
- GitAccess
- Degradation
- git/enums.py
- WorkflowRun
- hscaffold_exception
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
- OrchestratorConfig
- Approval
- SEInvalidDegradationException
- SEInvalidCheckRunException
- SEInvalidWorkflowRunException
- SEInvalidFragmentTopicException
- TopicOption
- SEInvalidCiStepException
- SEInvalidCodeItemException
- language_pack_errors.py
- SEInvalidPackSettingException
- SEInvalidToolchainCommandException
- ScopeRoots
- SEInvalidOverrideReportException
- SEInvalidSafetyScanPatternException
- Template
- AccessCheck
- Degradation
- SEInvalidDegradationException
- SEInvalidFiledIssueException
- FiledIssue
- SEInvalidMachineReadingException
- SEInvalidProgressReportException
- SEInvalidGapChangeException
- SEInvalidCheckResultException
- SEInvalidSummaryFileGroupException
- SEInvalidGitConfigException
- SEInvalidOrchestratorConfigException
- GitAccount
- GitHostDescription
- PipelineFile
- ScanFinding
- ScanMarker
- TopicCondition
- PackRule
- SkeletonFile
- Enforcer
- EnforcerKind
- SEInvalidLackException
- ProjectManagementConfig
- SEInvalidCredentialTokenException
- SEInvalidCreditHoldException
- SEInvalidFixedCommandResultException
- SEInvalidGitAccessException
- SEInvalidGitAccountException
- SEInvalidGitHostDescriptionException
- SEInvalidPipelineFileException
- SEInvalidCoverageException
- SEInvalidScanFindingException
- SEInvalidScanMarkerException
- SEInvalidTopicOptionException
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
- ToolAccount
- SEInvalidToolAccountException
- SEInvalidRegistryContractException
- SEInvalidEnforcerException
- SEInvalidAgentOutputException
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
- summary/enums.py
- ProjectConfig
- SEInvalidCreditBudgetException
- SEInvalidCreditPolicyException
- SEInvalidCreditShareException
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
- hscaffold_model_config_harness_config_exception
- ModulesConfig
- SEInvalidProjectConfigException
- InterviewPart
- CostClass
- CreditWaitReason
- AnswerState
- RecordStatus
- RelativePath
- ManagedFileKind
- AgentLineState
- SpecTemplateKind

## God Nodes (most connected - your core abstractions)
1. `SetupStep` - 25 edges
2. `InterviewAnswer` - 21 edges
3. `InterviewRecord` - 21 edges
4. `SEInvalidInterviewAnswerException` - 19 edges
5. `SEInvalidHarnessConfigException` - 17 edges
6. `Topic` - 17 edges
7. `InterviewQuestion` - 16 edges
8. `InterviewTopic` - 16 edges
9. `SEInvalidBoardItemException` - 16 edges
10. `BoardItem` - 16 edges

## Surprising Connections (you probably didn't know these)
- `AgentResult` --uses--> `Lack`  [INFERRED]
  run/agent/result/result.py → ai/lack/lack.py
- `WizardAnswers` --uses--> `AiToolConfig`  [INFERRED]
  setup/wizard/answer/answers.py → config/ai/tool/config.py
- `CreditBudget` --inherits--> `HarnessSection`  [EXTRACTED]
  credit/budget/budget.py → config/harness_section.py
- `AdapterDescription` --uses--> `AdapterCapability`  [INFERRED]
  ai/description/description.py → ai/enums.py
- `Lack` --uses--> `AdapterCapability`  [INFERRED]
  ai/lack/lack.py → ai/enums.py

## Import Cycles
- None detected.

## Communities (565 total, 429 thin omitted)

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

### Community 5 - "AgentResult"
Cohesion: 0.07
Nodes (3): Lack, AgentOutput, AgentResult

### Community 6 - "ChangePreview"
Cohesion: 0.07
Nodes (3): FileChange, ChangeKind, ChangePreview

### Community 9 - "RegistryEntry"
Cohesion: 0.08
Nodes (3): RegistryContract, RegistryEntry, RegistryKind

### Community 10 - "SEInvalidInterviewAnswerException"
Cohesion: 0.08
Nodes (17): SEInterviewAnswerInvalidAnswer, SEInterviewAnswerInvalidGivenBy, SEInterviewAnswerInvalidHarnessKey, SEInterviewAnswerInvalidHistory, SEInterviewAnswerInvalidId, SEInterviewAnswerInvalidOn, SEInterviewAnswerInvalidOption, SEInterviewAnswerInvalidProposedBy (+9 more)

### Community 12 - "LanguageChoice"
Cohesion: 0.08
Nodes (3): AiToolConfig, LanguageChoice, WizardAnswers

### Community 15 - "DriftFinding"
Cohesion: 0.09
Nodes (3): DriftState, DriftFinding, DriftReport

### Community 16 - "SEInvalidBoardItemException"
Cohesion: 0.10
Nodes (14): SEBoardItemInvalidAssignee, SEBoardItemInvalidBlockedBy, SEBoardItemInvalidClosed, SEBoardItemInvalidColumn, SEBoardItemInvalidKind, SEBoardItemInvalidLabels, SEBoardItemInvalidMilestone, SEBoardItemInvalidParent (+6 more)

### Community 18 - "SEInvalidInterviewQuestionException"
Cohesion: 0.10
Nodes (13): SEInterviewQuestionDuplicateOption, SEInterviewQuestionInvalidHarnessKey, SEInterviewQuestionInvalidId, SEInterviewQuestionInvalidOptions, SEInterviewQuestionInvalidPart, SEInterviewQuestionInvalidPosition, SEInterviewQuestionInvalidText, SEInterviewQuestionInvalidTopicId (+5 more)

### Community 20 - "AgentRequest"
Cohesion: 0.12
Nodes (5): AgentKind, AgentStatus, AgentTier, AgentTool, AgentRequest

### Community 21 - "CredentialToken"
Cohesion: 0.09
Nodes (3): CredentialName, CredentialSource, CredentialToken

### Community 25 - "SEInvalidInterviewRecordException"
Cohesion: 0.12
Nodes (11): SEInterviewRecordDuplicateTopic, SEInterviewRecordInvalidAiTool, SEInterviewRecordInvalidCatalogueVersion, SEInterviewRecordInvalidConfirmation, SEInterviewRecordInvalidConfirmedBy, SEInterviewRecordInvalidConfirmedOn, SEInterviewRecordInvalidProjectName, SEInterviewRecordInvalidStarted (+3 more)

### Community 26 - "SEInvalidRunSnapshotException"
Cohesion: 0.12
Nodes (11): SEInvalidRunSnapshotException, SERunSnapshotIntegratedAboveTasks, SERunSnapshotInvalidAgents, SERunSnapshotInvalidElapsed, SERunSnapshotInvalidIntegrated, SERunSnapshotInvalidTasks, SERunSnapshotInvalidTicketId, SERunSnapshotInvalidTitle (+3 more)

### Community 33 - "SEInvalidPullRequestException"
Cohesion: 0.13
Nodes (10): SEInvalidPullRequestException, SEPullRequestInvalidAddress, SEPullRequestInvalidApprovals, SEPullRequestInvalidBase, SEPullRequestInvalidChecks, SEPullRequestInvalidDraft, SEPullRequestInvalidHead, SEPullRequestInvalidLabels (+2 more)

### Community 35 - "SEInvalidInterviewTopicException"
Cohesion: 0.13
Nodes (10): SEInterviewTopicDuplicateAnswer, SEInterviewTopicForeignAnswer, SEInterviewTopicInvalidAnswers, SEInterviewTopicInvalidId, SEInterviewTopicInvalidPart, SEInterviewTopicInvalidReason, SEInterviewTopicInvalidState, SEInterviewTopicInvalidTitle (+2 more)

### Community 37 - "SEInvalidPlanTaskException"
Cohesion: 0.13
Nodes (10): SEInvalidPlanTaskException, SEPlanTaskInvalidAgent, SEPlanTaskInvalidBrief, SEPlanTaskInvalidCovers, SEPlanTaskInvalidDependsOn, SEPlanTaskInvalidDoneWhen, SEPlanTaskInvalidFiles, SEPlanTaskInvalidId (+2 more)

### Community 38 - "SEInvalidJournalTaskException"
Cohesion: 0.13
Nodes (10): SEInvalidJournalTaskException, SEJournalTaskEndedBeforeStarted, SEJournalTaskInvalidDigest, SEJournalTaskInvalidEnded, SEJournalTaskInvalidHandoff, SEJournalTaskInvalidId, SEJournalTaskInvalidStarted, SEJournalTaskInvalidState (+2 more)

### Community 46 - "SEInvalidTopicException"
Cohesion: 0.14
Nodes (9): SEInvalidTopicException, SETopicInvalidBecomes, SETopicInvalidCondition, SETopicInvalidGroup, SETopicInvalidId, SETopicInvalidPart, SETopicInvalidQuestions, SETopicInvalidSets (+1 more)

### Community 47 - "SEInvalidHandoffException"
Cohesion: 0.14
Nodes (9): SEHandoffBlockedWithoutBlockers, SEHandoffInvalidAssumptions, SEHandoffInvalidBaseTree, SEHandoffInvalidBlockedBy, SEHandoffInvalidFiles, SEHandoffInvalidPatch, SEHandoffInvalidStatus, SEHandoffInvalidTask (+1 more)

### Community 48 - "SEProjectToolError"
Cohesion: 0.14
Nodes (8): SEProjectToolClaimedError, SEProjectToolColumnError, SEProjectToolError, SEProjectToolRateLimitedError, SEProjectToolRefusedError, SEProjectToolTransitionError, SEProjectToolUnauthorizedError, SEProjectToolUnreachableError

### Community 49 - "SEInvalidSetupStepException"
Cohesion: 0.14
Nodes (9): SEInvalidSetupStepException, SESetupStepInvalidEndedAt, SESetupStepInvalidFiles, SESetupStepInvalidId, SESetupStepInvalidOrder, SESetupStepInvalidReason, SESetupStepInvalidStartedAt, SESetupStepInvalidState (+1 more)

### Community 54 - "SEInvalidManagedFileException"
Cohesion: 0.14
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 59 - "SEGitHostError"
Cohesion: 0.15
Nodes (7): SEGitHostError, SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError, SEGitHostUnreachableError

### Community 60 - "SEInvalidChangePreviewException"
Cohesion: 0.16
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 61 - "Override"
Cohesion: 0.15
Nodes (3): OverrideFormat, OverrideMode, Override

### Community 62 - "SEInvalidIntegrationResultException"
Cohesion: 0.16
Nodes (8): SEIntegrationResultConflictWithoutTask, SEIntegrationResultInvalidAppended, SEIntegrationResultInvalidConflictOwners, SEIntegrationResultInvalidConflictTask, SEIntegrationResultInvalidIntegrated, SEIntegrationResultInvalidPending, SEIntegrationResultInvalidRefused, SEInvalidIntegrationResultException

### Community 63 - "SEInvalidProgressAgentLineException"
Cohesion: 0.16
Nodes (8): SEInvalidProgressAgentLineException, SEProgressAgentLineInvalidAgent, SEProgressAgentLineInvalidDoing, SEProgressAgentLineInvalidResult, SEProgressAgentLineInvalidState, SEProgressAgentLineInvalidTaskId, SEProgressAgentLineInvalidTier, SEProgressAgentLineInvalidTokens

### Community 64 - "SEInvalidAgentResultException"
Cohesion: 0.16
Nodes (8): SEAgentResultEndedBeforeStarted, SEAgentResultInvalidEnded, SEAgentResultInvalidLacks, SEAgentResultInvalidOutput, SEAgentResultInvalidStarted, SEAgentResultInvalidStatus, SEAgentResultInvalidTaskId, SEInvalidAgentResultException

### Community 67 - "enum"
Cohesion: 0.12
Nodes (3): ProjectManagementTool, AgentRole, CheckStatus

### Community 71 - "TicketState"
Cohesion: 0.18
Nodes (5): BoardItemKind, FiledIssueKind, LinkKind, PmCapability, TicketState

### Community 74 - "adapter_errors.py"
Cohesion: 0.17
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 75 - "SEInvalidHarnessConfigException"
Cohesion: 0.17
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 78 - "SEInvalidBranchProtectionException"
Cohesion: 0.17
Nodes (7): SEBranchProtectionInvalidBranch, SEBranchProtectionInvalidForcePushAllowed, SEBranchProtectionInvalidNotes, SEBranchProtectionInvalidRequiredApprovals, SEBranchProtectionInvalidRequiredChecks, SEBranchProtectionInvalidSignedCommits, SEInvalidBranchProtectionException

### Community 80 - "SEInvalidTopicQuestionException"
Cohesion: 0.17
Nodes (7): SEInvalidTopicQuestionException, SETopicQuestionInvalidAddedBy, SETopicQuestionInvalidCondition, SETopicQuestionInvalidId, SETopicQuestionInvalidOptions, SETopicQuestionInvalidOwnAnswer, SETopicQuestionInvalidText

### Community 81 - "SEInvalidManifestException"
Cohesion: 0.17
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 84 - "SEInvalidColumnMappingException"
Cohesion: 0.17
Nodes (7): SEColumnMappingInvalidBacklog, SEColumnMappingInvalidDone, SEColumnMappingInvalidInReview, SEColumnMappingInvalidPlanned, SEColumnMappingInvalidReady, SEColumnMappingInvalidRunning, SEInvalidColumnMappingException

### Community 87 - "SEInvalidRegistryEntryException"
Cohesion: 0.17
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 88 - "SEInvalidRuleReportException"
Cohesion: 0.17
Nodes (7): SEInvalidRuleReportException, SERuleReportInvalidEntries, SERuleReportInvalidFindings, SERuleReportInvalidPageCount, SERuleReportInvalidRegistry, SERuleReportInvalidRegistryPath, SERuleReportInvalidStatementLinesMax

### Community 89 - "SEInvalidAgentRequestException"
Cohesion: 0.17
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 90 - "SEInvalidRunJournalException"
Cohesion: 0.17
Nodes (7): SEInvalidRunJournalException, SERunJournalDuplicateTask, SERunJournalInvalidOwnFiles, SERunJournalInvalidPlanDigest, SERunJournalInvalidTasks, SERunJournalInvalidTicket, SERunJournalUnknownTask

### Community 91 - "SEInvalidSetupStateException"
Cohesion: 0.17
Nodes (7): SEInvalidSetupStateException, SESetupStateDuplicateId, SESetupStateDuplicateOrder, SESetupStateInvalidConfigHash, SESetupStateInvalidEngineVersion, SESetupStateInvalidSteps, SESetupStateUnknownStep

### Community 92 - "SEInvalidSetupSummaryException"
Cohesion: 0.17
Nodes (7): SEInvalidSetupSummaryException, SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings

### Community 93 - "SEInvalidSpecTemplateException"
Cohesion: 0.17
Nodes (7): SEInvalidSpecTemplateException, SESpecTemplateInvalidFile, SESpecTemplateInvalidId, SESpecTemplateInvalidKind, SESpecTemplateInvalidRequiredSections, SESpecTemplateInvalidTarget, SESpecTemplateInvalidVersion

### Community 102 - "SEInvalidFileSpecException"
Cohesion: 0.20
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 105 - "SEInvalidCreditGrantException"
Cohesion: 0.20
Nodes (6): SECreditGrantInvalidProvider, SECreditGrantInvalidShare, SECreditGrantInvalidShareId, SECreditGrantInvalidTakenAt, SECreditGrantInvalidTask, SEInvalidCreditGrantException

### Community 106 - "SEInvalidCreditWaitException"
Cohesion: 0.20
Nodes (6): SECreditWaitInvalidProvider, SECreditWaitInvalidReason, SECreditWaitInvalidTask, SECreditWaitInvalidUntil, SECreditWaitRateLimitedWithoutUntil, SEInvalidCreditWaitException

### Community 108 - "SEInvalidCatalogException"
Cohesion: 0.20
Nodes (6): SECatalogDuplicateId, SECatalogDuplicateTitle, SECatalogInvalidTopics, SECatalogInvalidVersion, SECatalogLateAnswer, SEInvalidCatalogException

### Community 109 - "SEInvalidCoverageRowException"
Cohesion: 0.20
Nodes (6): SECoverageRowInvalidCoveredBy, SECoverageRowInvalidGap, SECoverageRowInvalidGroup, SECoverageRowInvalidSource, SECoverageRowInvalidTopic, SEInvalidCoverageRowException

### Community 110 - "SEInvalidProjectFactsException"
Cohesion: 0.20
Nodes (6): SEInvalidProjectFactsException, SEProjectFactsInvalidExisting, SEProjectFactsInvalidGui, SEProjectFactsInvalidLanguages, SEProjectFactsInvalidModules, SEProjectFactsInvalidOpeningAnswers

### Community 112 - "SEInvalidQuestionOptionException"
Cohesion: 0.20
Nodes (6): SEInvalidQuestionOptionException, SEQuestionOptionInvalidDescription, SEQuestionOptionInvalidId, SEQuestionOptionInvalidLabel, SEQuestionOptionInvalidProposedFrom, SEQuestionOptionInvalidRecommended

### Community 113 - "SEInvalidPackDescriptionException"
Cohesion: 0.20
Nodes (6): SEInvalidPackDescriptionException, SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName, SEPackDescriptionInvalidToolchains

### Community 114 - "SEInvalidDoctorCheckException"
Cohesion: 0.20
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 115 - "SEInvalidDiagnosticException"
Cohesion: 0.20
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 116 - "SEInvalidSafetyScanFindingException"
Cohesion: 0.20
Nodes (6): SEInvalidSafetyScanFindingException, SESafetyScanFindingInvalidCheck, SESafetyScanFindingInvalidKind, SESafetyScanFindingInvalidLine, SESafetyScanFindingInvalidPath, SESafetyScanFindingInvalidWhat

### Community 117 - "SEInvalidWorktreeException"
Cohesion: 0.20
Nodes (6): SEInvalidWorktreeException, SEWorktreeInvalidBaseTree, SEWorktreeInvalidPath, SEWorktreeInvalidStartCommit, SEWorktreeInvalidTask, SEWorktreeInvalidTicket

### Community 118 - "SEInvalidItemLinkException"
Cohesion: 0.20
Nodes (6): SEInvalidItemLinkException, SEItemLinkInvalidExact, SEItemLinkInvalidFromId, SEItemLinkInvalidKind, SEItemLinkInvalidToId, SEItemLinkInvalidToolLink

### Community 121 - "SEInvalidRuleEntryException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleEntryException, SERuleEntryInvalidId, SERuleEntryInvalidLine, SERuleEntryInvalidRetired, SERuleEntryInvalidStatement, SERuleEntryInvalidTitle

### Community 122 - "SEInvalidRuleFindingException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleFindingException, SERuleFindingInvalidFile, SERuleFindingInvalidKind, SERuleFindingInvalidLine, SERuleFindingInvalidRuleId, SERuleFindingInvalidSubject

### Community 123 - "SEInvalidRulePageException"
Cohesion: 0.20
Nodes (6): SEInvalidRulePageException, SERulePageInvalidCheck, SERulePageInvalidId, SERulePageInvalidRule, SERulePageInvalidTitle, SERulePageInvalidWhy

### Community 126 - "SEInvalidRulesConfigException"
Cohesion: 0.22
Nodes (6): SEInvalidRulesConfigException, SERulesConfigInvalidIdPrefix, SERulesConfigInvalidIndexPath, SERulesConfigInvalidPagesDir, SERulesConfigInvalidRegistryPath, SERulesConfigInvalidStatementLinesMax

### Community 129 - "git/enums.py"
Cohesion: 0.26
Nodes (5): CheckState, GitAccountKind, GitCaller, GitHostCapability, PullRequestState

### Community 131 - "hscaffold_exception"
Cohesion: 0.18
Nodes (4): SEDriftReportInvalidFindings, SEInvalidDriftReportException, SEEnforcementRegistryInvalidRules, SEInvalidEnforcementRegistryException

### Community 141 - "SEInvalidToolAvailabilityException"
Cohesion: 0.23
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 142 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.23
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 143 - "SEInvalidHeadlessCommandException"
Cohesion: 0.23
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 144 - "SEInvalidScopeSpecException"
Cohesion: 0.23
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 147 - "SEInvalidDegradationException"
Cohesion: 0.23
Nodes (5): SEDegradationInvalidInstead, SEDegradationInvalidOff, SEDegradationInvalidOperation, SEDegradationInvalidReason, SEInvalidDegradationException

### Community 148 - "SEInvalidCheckRunException"
Cohesion: 0.23
Nodes (5): SECheckRunInvalidAddress, SECheckRunInvalidName, SECheckRunInvalidRunAt, SECheckRunInvalidState, SEInvalidCheckRunException

### Community 149 - "SEInvalidWorkflowRunException"
Cohesion: 0.23
Nodes (5): SEInvalidWorkflowRunException, SEWorkflowRunInvalidAddress, SEWorkflowRunInvalidId, SEWorkflowRunInvalidState, SEWorkflowRunInvalidWorkflow

### Community 150 - "SEInvalidFragmentTopicException"
Cohesion: 0.23
Nodes (5): SEFragmentTopicEmpty, SEFragmentTopicInvalidOptions, SEFragmentTopicInvalidQuestions, SEFragmentTopicInvalidTopic, SEInvalidFragmentTopicException

### Community 152 - "SEInvalidCiStepException"
Cohesion: 0.23
Nodes (5): SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions, SECiStepInvalidWorkingFolder, SEInvalidCiStepException

### Community 153 - "SEInvalidCodeItemException"
Cohesion: 0.23
Nodes (5): SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine, SECodeItemInvalidName, SEInvalidCodeItemException

### Community 154 - "language_pack_errors.py"
Cohesion: 0.21
Nodes (4): SELanguagePackError, SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, SELanguagePackToolchainUnknownError

### Community 155 - "SEInvalidPackSettingException"
Cohesion: 0.23
Nodes (5): SEInvalidPackSettingException, SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine, SEPackSettingInvalidStatement

### Community 156 - "SEInvalidToolchainCommandException"
Cohesion: 0.23
Nodes (5): SEInvalidToolchainCommandException, SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName, SEToolchainCommandInvalidWorkingFolder

### Community 158 - "SEInvalidOverrideReportException"
Cohesion: 0.23
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 159 - "SEInvalidSafetyScanPatternException"
Cohesion: 0.23
Nodes (5): SEInvalidSafetyScanPatternException, SESafetyScanPatternInvalidKind, SESafetyScanPatternInvalidName, SESafetyScanPatternInvalidPattern, SESafetyScanPatternInvalidWhat

### Community 163 - "SEInvalidDegradationException"
Cohesion: 0.23
Nodes (5): SEDegradationInvalidAdapter, SEDegradationInvalidInstead, SEDegradationInvalidOperation, SEDegradationInvalidReason, SEInvalidDegradationException

### Community 164 - "SEInvalidFiledIssueException"
Cohesion: 0.23
Nodes (5): SEFiledIssueInvalidFingerprint, SEFiledIssueInvalidKind, SEFiledIssueInvalidToolId, SEFiledIssueInvalidUrl, SEInvalidFiledIssueException

### Community 166 - "SEInvalidMachineReadingException"
Cohesion: 0.23
Nodes (5): SEInvalidMachineReadingException, SEMachineReadingInvalidCpuPercent, SEMachineReadingInvalidMemoryTotalBytes, SEMachineReadingInvalidMemoryUsedBytes, SEMachineReadingMemoryUsedAboveTotal

### Community 167 - "SEInvalidProgressReportException"
Cohesion: 0.23
Nodes (5): SEInvalidProgressReportException, SEProgressReportInvalidLimits, SEProgressReportInvalidMachine, SEProgressReportInvalidNumber, SEProgressReportInvalidSnapshot

### Community 168 - "SEInvalidGapChangeException"
Cohesion: 0.23
Nodes (5): SEGapChangeInvalidFixPaths, SEGapChangeInvalidRuleIds, SEGapChangeInvalidTestPaths, SEGapChangeInvalidTestsPassingWithoutFix, SEInvalidGapChangeException

### Community 169 - "SEInvalidCheckResultException"
Cohesion: 0.23
Nodes (5): SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired, SECheckResultInvalidStatus, SEInvalidCheckResultException

### Community 170 - "SEInvalidSummaryFileGroupException"
Cohesion: 0.23
Nodes (5): SEInvalidSummaryFileGroupException, SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep

### Community 171 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 173 - "SEInvalidOrchestratorConfigException"
Cohesion: 0.25
Nodes (5): SEInvalidOrchestratorConfigException, SEOrchestratorConfigInvalidMaxAgents, SEOrchestratorConfigInvalidMaxCpuPercent, SEOrchestratorConfigInvalidMaxMemoryPercent, SEOrchestratorConfigInvalidReportInterval

### Community 184 - "SEInvalidLackException"
Cohesion: 0.27
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 186 - "SEInvalidCredentialTokenException"
Cohesion: 0.27
Nodes (4): SECredentialTokenInvalidName, SECredentialTokenInvalidSource, SECredentialTokenInvalidValue, SEInvalidCredentialTokenException

### Community 187 - "SEInvalidCreditHoldException"
Cohesion: 0.27
Nodes (4): SECreditHoldInvalidBackoffStep, SECreditHoldInvalidReportedAt, SECreditHoldInvalidUntil, SEInvalidCreditHoldException

### Community 188 - "SEInvalidFixedCommandResultException"
Cohesion: 0.27
Nodes (4): SEFixedCommandResultInvalidArgv, SEFixedCommandResultInvalidExitCode, SEFixedCommandResultInvalidOutput, SEInvalidFixedCommandResultException

### Community 189 - "SEInvalidGitAccessException"
Cohesion: 0.27
Nodes (4): SEGitAccessInvalidAccount, SEGitAccessInvalidNeededScopes, SEGitAccessInvalidScopes, SEInvalidGitAccessException

### Community 190 - "SEInvalidGitAccountException"
Cohesion: 0.27
Nodes (4): SEGitAccountInvalidDisplayName, SEGitAccountInvalidKind, SEGitAccountInvalidLogin, SEInvalidGitAccountException

### Community 191 - "SEInvalidGitHostDescriptionException"
Cohesion: 0.27
Nodes (4): SEGitHostDescriptionInvalidCapabilities, SEGitHostDescriptionInvalidId, SEGitHostDescriptionInvalidInterfaceVersion, SEInvalidGitHostDescriptionException

### Community 192 - "SEInvalidPipelineFileException"
Cohesion: 0.27
Nodes (4): SEInvalidPipelineFileException, SEPipelineFileInvalidKind, SEPipelineFileInvalidPath, SEPipelineFileInvalidTemplate

### Community 194 - "SEInvalidCoverageException"
Cohesion: 0.27
Nodes (4): SECoverageDuplicateRow, SECoverageInvalidCheckedAgainst, SECoverageInvalidRows, SEInvalidCoverageException

### Community 195 - "SEInvalidScanFindingException"
Cohesion: 0.27
Nodes (4): SEInvalidScanFindingException, SEScanFindingInvalidHarnessKey, SEScanFindingInvalidSource, SEScanFindingInvalidValue

### Community 196 - "SEInvalidScanMarkerException"
Cohesion: 0.27
Nodes (4): SEInvalidScanMarkerException, SEScanMarkerInvalidFile, SEScanMarkerInvalidHarnessKey, SEScanMarkerInvalidValue

### Community 197 - "SEInvalidTopicOptionException"
Cohesion: 0.27
Nodes (4): SEInvalidTopicOptionException, SETopicOptionInvalidAddedBy, SETopicOptionInvalidLabel, SETopicOptionInvalidRecommended

### Community 198 - "SEInvalidPackRuleException"
Cohesion: 0.27
Nodes (4): SEInvalidPackRuleException, SEPackRuleInvalidEnforcers, SEPackRuleInvalidName, SEPackRuleInvalidStatement

### Community 199 - "SEInvalidSkeletonFileException"
Cohesion: 0.27
Nodes (4): SEInvalidSkeletonFileException, SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath, SESkeletonFileInvalidTemplate

### Community 200 - "SEInvalidFileChangeException"
Cohesion: 0.27
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 201 - "SEInvalidDriftFindingException"
Cohesion: 0.27
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 203 - "SEInvalidOverrideException"
Cohesion: 0.27
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 204 - "SEInvalidRenderedFileException"
Cohesion: 0.27
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 205 - "SEInvalidTemplateException"
Cohesion: 0.27
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 206 - "SEInvalidGitRefusalException"
Cohesion: 0.27
Nodes (4): SEGitRefusalInvalidAction, SEGitRefusalInvalidAt, SEGitRefusalInvalidTask, SEInvalidGitRefusalException

### Community 207 - "SEInvalidAccessCheckException"
Cohesion: 0.27
Nodes (4): SEAccessCheckInvalidAccount, SEAccessCheckInvalidGranted, SEAccessCheckInvalidNeeded, SEInvalidAccessCheckException

### Community 209 - "SEInvalidToolDescriptionException"
Cohesion: 0.27
Nodes (4): SEInvalidToolDescriptionException, SEToolDescriptionInvalidCapabilities, SEToolDescriptionInvalidInterfaceVersion, SEToolDescriptionInvalidToolId

### Community 210 - "SEInvalidProjectBoardException"
Cohesion: 0.27
Nodes (4): SEInvalidProjectBoardException, SEProjectBoardInvalidName, SEProjectBoardInvalidToolId, SEProjectBoardInvalidUrl

### Community 212 - "SEInvalidToolAccountException"
Cohesion: 0.27
Nodes (4): SEInvalidToolAccountException, SEToolAccountInvalidDisplayName, SEToolAccountInvalidHandle, SEToolAccountInvalidId

### Community 213 - "SEInvalidRegistryContractException"
Cohesion: 0.27
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 214 - "SEInvalidEnforcerException"
Cohesion: 0.27
Nodes (4): SEEnforcerInvalidKind, SEEnforcerInvalidPath, SEEnforcerInvalidWhat, SEInvalidEnforcerException

### Community 215 - "SEInvalidAgentOutputException"
Cohesion: 0.27
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 216 - "SEInvalidLanguageChoiceException"
Cohesion: 0.27
Nodes (4): SEInvalidLanguageChoiceException, SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId, SELanguageChoiceInvalidToolchain

### Community 217 - "SEInvalidSummaryClashException"
Cohesion: 0.27
Nodes (4): SEInvalidSummaryClashException, SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps

### Community 218 - "SEInvalidWizardAnswersException"
Cohesion: 0.27
Nodes (4): SEInvalidWizardAnswersException, SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview, SEWizardAnswersInvalidLanguages

### Community 220 - "SEInvalidLanguageConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageConfigException, SELanguageConfigInvalidId, SELanguageConfigInvalidToolchain, SELanguageConfigUnknownToolchain

### Community 221 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 224 - "PageKind"
Cohesion: 0.33
Nodes (3): PageKind, TopicGroup, TopicPart

### Community 227 - "summary/enums.py"
Cohesion: 0.33
Nodes (3): SummaryChoice, SummaryGroupKind, SummaryStep

### Community 229 - "SEInvalidCreditBudgetException"
Cohesion: 0.32
Nodes (3): SECreditBudgetInvalidRequestsPerMinute, SECreditBudgetInvalidTokensPerMinute, SEInvalidCreditBudgetException

### Community 230 - "SEInvalidCreditPolicyException"
Cohesion: 0.32
Nodes (3): SECreditPolicyInvalidBackoffStep, SECreditPolicyInvalidBudgets, SEInvalidCreditPolicyException

### Community 231 - "SEInvalidCreditShareException"
Cohesion: 0.32
Nodes (3): SECreditShareInvalidRequestsPerMinute, SECreditShareInvalidTokensPerMinute, SEInvalidCreditShareException

### Community 232 - "SEInvalidApprovalException"
Cohesion: 0.32
Nodes (3): SEApprovalInvalidAccount, SEApprovalInvalidApprovedAt, SEInvalidApprovalException

### Community 233 - "SEInvalidGitBranchException"
Cohesion: 0.32
Nodes (3): SEGitBranchInvalidCommit, SEGitBranchInvalidName, SEInvalidGitBranchException

### Community 234 - "SEInvalidGitIssueException"
Cohesion: 0.32
Nodes (3): SEGitIssueInvalidAddress, SEGitIssueInvalidNumber, SEInvalidGitIssueException

### Community 237 - "SEInvalidFragmentException"
Cohesion: 0.32
Nodes (3): SEFragmentDuplicateTopic, SEFragmentInvalidTopics, SEInvalidFragmentException

### Community 238 - "SEInvalidPackRecognitionException"
Cohesion: 0.32
Nodes (3): SEInvalidPackRecognitionException, SEPackRecognitionInvalidFolders, SEPackRecognitionInvalidPackageManager

### Community 239 - "SEInvalidScopeRootsException"
Cohesion: 0.32
Nodes (3): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject

### Community 240 - "SEInvalidPackOwnershipException"
Cohesion: 0.32
Nodes (3): SEInvalidPackOwnershipException, SEPackOwnershipInvalidFolders, SEPackOwnershipInvalidPack

### Community 241 - "SEInvalidSafetyScanQuestionException"
Cohesion: 0.32
Nodes (3): SEInvalidSafetyScanQuestionException, SESafetyScanQuestionInvalidFinding, SESafetyScanQuestionInvalidOptions

### Community 245 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 248 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

## Knowledge Gaps
- **429 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProgressAgentLine` connect `ProgressAgentLine` to `RunSnapshot`, `progress/report/report.py`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Should `SafetyScanFinding` be split into smaller, more focused modules?**
  _Cohesion score 0.0563265306122449 - nodes in this community are weakly interconnected._
- **Why does `DoctorCheck` connect `Diagnostic` to `diagnostic.py`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Should `RunJournal` be split into smaller, more focused modules?**
  _Cohesion score 0.05551020408163265 - nodes in this community are weakly interconnected._
- **Why does `DriftFinding` connect `DriftFinding` to `diagnostic.py`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Should `InterviewQuestion` be split into smaller, more focused modules?**
  _Cohesion score 0.0666049953746531 - nodes in this community are weakly interconnected._
- **Should `SetupSummary` be split into smaller, more focused modules?**
  _Cohesion score 0.06105457909343201 - nodes in this community are weakly interconnected._