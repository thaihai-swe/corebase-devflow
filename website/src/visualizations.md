---
title: Architecture & Workflow Diagrams (33)
description: Curated visual gallery of all 33 CoreBase DevFlow diagrams across product, architecture, skills, workflows, context engineering, artifacts, and governance.
layout: page
---

<script setup>
const sections = [
  {
    id: '01-product',
    title: '01 · Product Overview & Scope',
    items: [
      ['01 Product Overview', 'Repository-native specification-driven engineering: humans choose the work and the host runs each skill.', '/visualizations/01-product/01-product-overview.webp'],
      ['02 Product Positioning', 'Living knowledge, adaptive workflow, context engineering, reliable execution and engineering assurance.', '/visualizations/01-product/02-product-positioning.webp'],
      ['03 Full SDLC Harness', 'From intent through verification to separate pre-release decisions and post-release observations.', '/visualizations/01-product/03-full-sdlc-harness.webp']
    ]
  },
  {
    id: '02-architecture',
    title: '02 · Architecture & Trust Boundaries',
    items: [
      ['04 Harness Architecture', 'The host controls model access; local checks examine repository records without granting approval.', '/visualizations/02-architecture/04-harness-architecture.webp'],
      ['05 Host Trust Boundaries', 'Host-controlled model, tool access, and permissions.', '/visualizations/02-architecture/05-host-trust-boundaries.webp'],
      ['06 Installation and Ownership', 'Installer modes and managed vs. adopter-owned assets.', '/visualizations/02-architecture/06-installation-and-ownership.webp'],
      ['07 Project Structure', 'Installed adopter workspace structure.', '/visualizations/02-architecture/07-project-structure.webp'],
      ['08 Kit Source Structure', 'Source kit repository layout.', '/visualizations/02-architecture/08-kit-source-structure.webp']
    ]
  },
  {
    id: '03-skills',
    title: '03 · 16 Skills & Contracts',
    items: [
      ['09 Skill Catalog', 'Canonical 16 devflow-* skills.', '/visualizations/03-skills/09-skill-catalog.webp'],
      ['10 Skill Artifact Mapping', 'Skill-to-artifact ownership mapping.', '/visualizations/03-skills/10-skill-artifact-mapping.webp'],
      ['11 Internal Runtime Capability Map', 'Inventory and route a change, check its specification, review task overlap and inspect release evidence.', '/visualizations/03-skills/11-internal-runtime-capability-map.webp'],
      ['12 Skill Input-Output Contracts', 'Contract-defined inputs and owned outputs per skill.', '/visualizations/03-skills/12-skill-input-output-contracts.webp'],
      ['13 Manual Invocation and Handoff', 'Explicit manual invocation and portable handoffs.', '/visualizations/03-skills/13-manual-invocation-and-handoff.webp'],
      ['14 Harness Execution Sequence', 'Execution flow within a single skill invocation.', '/visualizations/03-skills/14-harness-execution-sequence.webp']
    ]
  },
  {
    id: '04-workflows',
    title: '04 · Engineering Workflows',
    items: [
      ['15 SDLC Reference', 'Optional stages and risk-based entry paths.', '/visualizations/04-workflows/15-sdlc-reference.webp'],
      ['16 Risk-Based Engineering Workflow', 'Choose depth from scope and risk. Unknown causes call for investigation first.', '/visualizations/04-workflows/16-risk-based-engineering-workflow.webp'],
      ['17 Bug Investigation & Root-Cause Analysis', 'Hypothesis-driven reproduction and root-cause workflow.', '/visualizations/04-workflows/17-bug-investigation-and-root-cause-analysis.webp'],
      ['18 Skill Selection Decision Tree', 'The advisor suggests a first skill from declared intent. It does not inspect the repository.', '/visualizations/04-workflows/18-skill-selection-decision-tree.webp'],
      ['19 Optional Milestone Workflow', 'Independent work paths with optional milestone coordination.', '/visualizations/04-workflows/19-optional-milestone-workflow.webp'],
      ['20 End-to-End Engineering Example', 'Example feature lifecycle (not mandatory orchestration).', '/visualizations/04-workflows/20-end-to-end-engineering-example.webp']
    ]
  },
  {
    id: '05-context',
    title: '05 · Context Engineering & Memory',
    items: [
      ['21 Context Engineering Pipeline', 'Eight-phase bounded context retrieval pipeline.', '/visualizations/05-context-and-knowledge/21-context-engineering-pipeline.webp'],
      ['22 Progressive Context Disclosure', 'Level 1–3 bounded retrieval and slim transport.', '/visualizations/05-context-and-knowledge/22-progressive-context-disclosure.webp'],
      ['23 Context Source Selection', 'Priority selection for required and conditional inputs.', '/visualizations/05-context-and-knowledge/23-context-source-selection.webp'],
      ['24 Source of Truth and Authority', 'Instruction trust vs. engineering truth axes.', '/visualizations/05-context-and-knowledge/24-source-of-truth-and-authority.webp'],
      ['25 Knowledge Memory Lifecycle', 'Connect a correction to its source, review prevention with the owner and check for recurrence.', '/visualizations/05-context-and-knowledge/25-knowledge-memory-lifecycle.webp']
    ]
  },
  {
    id: '06-artifacts',
    title: '06 · Artifacts & Traceability',
    items: [
      ['26 Artifact Ownership', 'Separation of project ownership, task plan, execution, and verification fields.', '/visualizations/06-artifacts-and-traceability/26-artifact-ownership.webp'],
      ['27 Task Dependencies & Authorization', 'Check dependencies and shared write targets. Eligibility does not reserve a file or authorize work.', '/visualizations/06-artifacts-and-traceability/27-task-dependencies-and-execution-authorization.webp'],
      ['28 Requirements Verification Traceability', 'Trace source to criterion, quality target or contract, planned test, task and evidence.', '/visualizations/06-artifacts-and-traceability/28-requirements-verification-traceability.webp'],
      ['29 Change Impact Analysis', 'impact analyze, task refresh, and authorized changes.', '/visualizations/06-artifacts-and-traceability/29-change-impact-analysis.webp']
    ]
  },
  {
    id: '07-quality',
    title: '07 · Quality & Governance',
    items: [
      ['30 Evidence and Quality Gates', 'Assess specification quality independently of implementation results.', '/visualizations/07-quality-and-governance/30-evidence-and-quality-gates.webp'],
      ['31 Kit Testing and Evaluation', 'Separate offline fixture results from matched live studies and independent review.', '/visualizations/07-quality-and-governance/31-kit-testing-and-evaluation.webp'],
      ['32 Lifecycle and Approval States', 'Separate document, task, check, verification, and approval state machines.', '/visualizations/07-quality-and-governance/32-lifecycle-and-approval-states.webp'],
      ['33 Release Readiness', 'Review rollback and monitoring before deployment, then inspect actual observations afterward.', '/visualizations/07-quality-and-governance/33-release-readiness.webp']
    ]
  }
]
</script>

<div class="cb-section">
  <div class="cb-section-header">
    <span class="cb-eyebrow">Visual Reference</span>
    <h1 class="cb-section-title" style="font-size: clamp(1.8rem, 3vw, 2.4rem);">33 Architecture &amp; Workflow Diagrams</h1>
    <p class="cb-section-lead">
      Every diagram is automatically optimized from <code>docs/visualizations/</code> into WebP for fast browsing. Click any diagram to open full resolution.
    </p>
  </div>

  <DiagramGallery :sections="sections" />
</div>
