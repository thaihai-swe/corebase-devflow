/**
 * CoreBase DevFlow — Interactive Showcase Engine
 * Handles Simulator Playback, Unified Diffs, Verification Evidence,
 * 16 Skills Catalogue, Architecture Inspector, Infographics Lightbox & Benchmarks
 */

// --- Scenario Data Grounded in CoreBase DevFlow ---
const SCENARIOS = {
  scenario1: {
    id: "scenario1",
    title: "Example: Host-guided feature verification (fictional project)",
    repo: "Illustrative target project (not this kit)",
    workflow: "Feature-First Delivery Flow",
    badge: "Verification Gate",
    logs: [
      { delay: 100, text: "[INIT] Host selects skill: devflow-engineering-specify for task FEAT-001...", tag: "INIT", color: "text-slate-400" },
      { delay: 250, text: "[SPECIFY] Formulated acceptance criteria AC-01 to AC-04 in artifacts/FEAT-001/feature-specification.md.", tag: "SKILL", color: "text-cyan-400" },
      { delay: 420, text: "[DESIGN] devflow-engineering-design: Defined token verification contracts in technical-design.md.", tag: "DESIGN", color: "text-cyan-400" },
      { delay: 600, text: "[TESTS] devflow-engineering-tests: Derived repeatable test plan in test-specification.md.", tag: "TESTS", color: "text-purple-400" },
      { delay: 800, text: "[TASKS] devflow-development-tasks: Decomposed design into task checklist in implementation-tasks.md.", tag: "TASKS", color: "text-amber-400" },
      { delay: 1050, text: "[IMPLEMENT] devflow-development-implement: Applying surgical code changes to src/auth.py...", tag: "CODE", color: "text-slate-300" },
      { delay: 1300, text: "  >> tests/test_jwt_auth.py::test_expired_token_rejected PASSED [ 33%]", tag: "PASS", color: "text-emerald-400" },
      { delay: 1500, text: "  >> tests/test_jwt_auth.py::test_hs256_signature_verified PASSED [ 66%]", tag: "PASS", color: "text-emerald-400" },
      { delay: 1700, text: "  >> tests/test_jwt_auth.py::test_tampered_payload_rejected PASSED [100%]", tag: "PASS", color: "text-emerald-400" },
      { delay: 1950, text: "[EVIDENCE] Example check result: exit_code=0, duration=0.42s.", tag: "EVIDENCE", color: "text-cyan-300" },
      { delay: 2200, text: "[VERIFY] devflow-quality-verify: Wrote verification report to artifacts/FEAT-001/verification-report.md.", tag: "VERIFY", color: "text-amber-300" },
      { delay: 2450, text: "[GATE] Quality gate criteria verified: checks: PASS (3/3), exit_code=0, human review submitted.", tag: "GATE", color: "text-emerald-400" },
      { delay: 2700, text: "[REVIEW] Example reviewer records a decision in the project artifacts.", tag: "AUDIT", color: "text-emerald-400" }
    ],
    diff: [
      { type: "header", text: "diff --git a/src/auth.py b/src/auth.py" },
      { type: "header", text: "index 8f2b104..3a91e5c 100644" },
      { type: "header", text: "--- a/src/auth.py" },
      { type: "header", text: "+++ b/src/auth.py" },
      { type: "context", text: "@@ -45,7 +45,11 @@ class JWTAuthenticator:" },
      { type: "context", text: "     def verify_token(self, token: str) -> TokenClaims:" },
      { type: "removed", text: "-        payload = jwt.decode(token, self.secret, algorithms=[\"none\", \"HS256\"])" },
      { type: "added",   text: "+        # Enforce strict HS256 algorithm and verify expiration timestamp" },
      { type: "added",   text: "+        payload = jwt.decode(" },
      { type: "added",   text: "+            token, self.secret, algorithms=[\"HS256\"], options={\"require\": [\"exp\", \"sub\"]}" },
      { type: "added",   text: "+        )" },
      { type: "context", text: "         if payload.get(\"sub\") is None:" },
      { type: "context", text: "             raise InvalidTokenError(\"Token missing subject claim\")" },
      { type: "context", text: "         return TokenClaims(subject=payload[\"sub\"], roles=payload.get(\"roles\", []))" }
    ],
    evidence: {
      taskId: "FEAT-001",
      command: "pytest tests/test_jwt_auth.py -v",
      exitCode: 0,
      duration: "0.42s",
      state: "APPROVED",
      digest: "Not recorded (illustration)",
      reviewer: "Example reviewer",
      auditStatus: "PASSED (Verification Report Recorded)"
    },
    stats: {
      time: "2.7s",
      testsRun: 3,
      hallucinations: 0,
      diffLines: "+4 / -1"
    }
  },

  scenario2: {
    id: "scenario2",
    title: "Example: Host-led change impact review (fictional project)",
    repo: "Illustrative target project (not this kit)",
    workflow: "Brownfield Invalidation Flow",
    badge: "Schema Drift & Re-verification",
    logs: [
      { delay: 100, text: "[DISCOVER] devflow-product-discover: Inspecting drift in schema/user_schema.json...", tag: "DISCOVER", color: "text-slate-400" },
      { delay: 250, text: "[REVIEW] Host identifies a change in the source schema.", tag: "DIGEST", color: "text-amber-400" },
      { delay: 450, text: "[IMPACT] Mapping impacted downstream components: schema.json -> UserDeserializer -> API Handler.", tag: "IMPACT", color: "text-red-400" },
      { delay: 680, text: "[STATUS] Host notes that downstream work needs re-verification.", tag: "STATUS", color: "text-cyan-400" },
      { delay: 920, text: "[SPECIFY] devflow-engineering-specify: Updating schema v2 requirement in artifacts/BUG-402/feature-specification.md.", tag: "SPECIFY", color: "text-red-400" },
      { delay: 1200, text: "[IMPLEMENT] devflow-development-implement: Updating deserializer in src/schema_validator.py...", tag: "SKILL", color: "text-purple-400" },
      { delay: 1500, text: "[RUN-CHECK] Host shell re-executes: pytest tests/test_schema_migration.py...", tag: "EXEC", color: "text-slate-300" },
      { delay: 1800, text: "  >> tests/test_schema_migration.py::test_v2_migration_clean PASSED [100%]", tag: "PASS", color: "text-emerald-400" },
      { delay: 2050, text: "[EVIDENCE] Host records example check logs (exit_code=0).", tag: "EVIDENCE", color: "text-cyan-300" },
      { delay: 2300, text: "[VERIFY] devflow-quality-verify: Re-verification report saved to artifacts/BUG-402/verification-report.md.", tag: "VERIFY", color: "text-amber-300" },
      { delay: 2550, text: "[GATE] Quality gate audit: All downstream checks green; staleness resolved.", tag: "STATE", color: "text-emerald-400" },
      { delay: 2750, text: "[TRACEABILITY] Artifacts and git diff aligned. Acceptance criteria satisfied.", tag: "TRACE", color: "text-emerald-400" }
    ],
    diff: [
      { type: "header", text: "diff --git a/src/schema_validator.py b/src/schema_validator.py" },
      { type: "header", text: "index 2b4c19e..9e81f02 100644" },
      { type: "header", text: "--- a/src/schema_validator.py" },
      { type: "header", text: "+++ b/src/schema_validator.py" },
      { type: "context", text: "@@ -28,8 +28,12 @@ class SchemaValidator:" },
      { type: "context", text: "     def validate_payload(self, raw_data: dict) -> ValidatedUser:" },
      { type: "removed", text: "-        if \"email\" not in raw_data:" },
      { type: "removed", text: "-            raise ValidationError(\"Missing email\")" },
      { type: "added",   text: "+        # Support v2 schema with strict email regex and optional uuid" },
      { type: "added",   text: "+        if \"email\" not in raw_data or not EMAIL_REGEX.match(raw_data[\"email\"]):" },
      { type: "added",   text: "+            raise ValidationError(\"Valid RFC-5322 email required in schema v2\")" },
      { type: "added",   text: "+        raw_data[\"account_id\"] = raw_data.get(\"account_id\") or str(uuid.uuid4())" },
      { type: "context", text: "         return ValidatedUser(**raw_data)" }
    ],
    evidence: {
      taskId: "BUG-402",
      command: "pytest tests/test_schema_migration.py -q",
      exitCode: 0,
      duration: "0.38s",
      state: "APPROVED",
      digest: "Not recorded (illustration)",
      reviewer: "Example reviewer",
      auditStatus: "PASSED (Staleness Cleared)"
    },
    stats: {
      time: "2.8s",
      testsRun: 18,
      hallucinations: 0,
      diffLines: "+4 / -2"
    }
  },

  scenario3: {
    id: "scenario3",
    title: "Provider availability: host-guided review example",
    repo: "ai-softwarengineer-specharness",
    workflow: "Tool Provider Integration Flow",
    badge: "Tool Providers & Verification",
    logs: [
      { delay: 100, text: "[EXAMPLE] A host plans to check whether Ruff is available.", tag: "PLAN", color: "text-slate-400" },
      { delay: 250, text: "[GUIDANCE] Read docs/00-project/tool-providers.md and the Ruff registry entry.", tag: "DOCS", color: "text-cyan-400" },
      { delay: 450, text: "[REGISTRY] Optional providers include Ruff, GitNexus, OpenCodeReview and CodebaseMemoryMCP.", tag: "DISCOVER", color: "text-purple-400" },
      { delay: 650, text: "[PLAN] The host may use python3 tools/providers.py check --provider ruff.", tag: "CHECK", color: "text-cyan-300" },
      { delay: 850, text: "[EXAMPLE RESULT] available=true means the executable was found.", tag: "EXAMPLE", color: "text-emerald-400" },
      { delay: 1100, text: "[LIMIT] Availability is not a lint result and does not establish compatibility.", tag: "LIMIT", color: "text-amber-400" },
      { delay: 1350, text: "[PLAN] A lint run requires a separate host decision and command.", tag: "PLAN", color: "text-cyan-400" },
      { delay: 1600, text: "[EVIDENCE] Example report: availability check only; lint NOT_RUN.", tag: "EVIDENCE", color: "text-slate-300" },
      { delay: 1900, text: "[REVIEW] Do not treat an unrun check as a pass.", tag: "REVIEW", color: "text-amber-400" },
      { delay: 2150, text: "[HOST] The host records observed results when checks are actually run.", tag: "HOST", color: "text-cyan-300" },
      { delay: 2400, text: "[DECISION] A reviewer decides whether further checks are needed.", tag: "REVIEW", color: "text-amber-300" },
      { delay: 2650, text: "[EXAMPLE] Playback only; no provider command was executed.", tag: "STATE", color: "text-emerald-400" }
    ],
    diff: [
      { type: "header", text: "Illustrative verification-report.md change (not applied)" },
      { type: "context", text: "## Provider checks" },
      { type: "removed", text: "- Ruff availability: NOT_RUN" },
      { type: "added", text: "+ Ruff availability: available=true (example only)" },
      { type: "context", text: "  Ruff lint: NOT_RUN" },
      { type: "added", text: "+ Availability does not verify lint or provider compatibility." }
    ],
    evidence: {
      taskId: "Example provider review",
      command: "python3 tools/providers.py check --provider ruff",
      exitCode: "example: 0",
      duration: "not measured",
      state: "NOT_RUN",
      digest: "Not recorded",
      reviewer: "Not assigned",
      auditStatus: "Example availability only; lint NOT_RUN"
    },
    stats: {
      time: "2.7s",
      testsRun: 0,
      hallucinations: 0,
      diffLines: "+2 / -1"
    }
  }
};

// --- Complete 16 DevFlow Skills Catalogue ---
const SKILLS_CATALOGUE = [
  {
    id: "devflow-product-init",
    name: "Product Init",
    domain: "Product",
    domainColor: "emerald",
    icon: "folder-plus",
    trigger: "Workspace bootstrap or repository onboarding",
    reads: "Repository structure, project metadata, existing documentation",
    creates: "docs/PROJECT_PROFILE.md (suggested default)",
    handoff: "devflow-product-discover or devflow-engineering-specify",
    summary: "Inspects and reconciles an installed workspace or advises on adoption. The installer creates defaults."
  },
  {
    id: "devflow-product-discover",
    name: "Product Discover",
    domain: "Product",
    domainColor: "emerald",
    icon: "search",
    trigger: "Inspecting existing code, tests, and contracts",
    reads: "Codebase, test suites, git log, current architecture",
    creates: "docs/01-product/discovery.md",
    handoff: "devflow-product-define or devflow-engineering-specify",
    summary: "Performs objective codebase baseline inspection. Identifies architectural gaps between documentation claims and actual code reality."
  },
  {
    id: "devflow-product-define",
    name: "Product Define",
    domain: "Product",
    domainColor: "emerald",
    icon: "file-text",
    trigger: "Defining product goals, user personas, and PRDs",
    reads: "Discovery report, stakeholder requirements, business context",
    creates: "Product vision, PRD and SRS in docs/01-product/ and docs/02-requirements/",
    handoff: "devflow-architecture-design or devflow-planning-roadmap",
    summary: "Formulates core product requirements document (PRD), personas, functional requirements, and measurable acceptance criteria."
  },
  {
    id: "devflow-architecture-design",
    name: "Architecture Design",
    domain: "Architecture",
    domainColor: "cyan",
    icon: "layers",
    trigger: "Defining system structure, boundaries, and data flows",
    reads: "Product requirements, existing code, ADR records",
    creates: "docs/03-architecture/",
    handoff: "devflow-planning-roadmap or devflow-engineering-design",
    summary: "Guides component architecture, ownership and trust boundaries. Updates diagrams when authorized."
  },
  {
    id: "devflow-architecture-decision",
    name: "Architecture Decision",
    domain: "Architecture",
    domainColor: "cyan",
    icon: "git-commit",
    trigger: "Evaluating architectural alternatives and tradeoffs",
    reads: "Architecture docs, technical constraints, competing designs",
    creates: "docs/03-architecture/decisions/ (ADR)",
    handoff: "devflow-architecture-design or devflow-engineering-design",
    summary: "Records formal Architecture Decision Records (ADRs) with evaluated options, context, consequences, and compliance checks."
  },
  {
    id: "devflow-planning-roadmap",
    name: "Planning Roadmap",
    domain: "Planning",
    domainColor: "violet",
    icon: "map",
    trigger: "Sequencing milestone delivery and release goals",
    reads: "PRD, system architecture, delivery dependencies",
    creates: "docs/05-delivery/milestone-roadmap.md",
    handoff: "devflow-planning-milestone",
    summary: "Sequences major project milestones (M01, M02, ...), establishes dependency order, and sets concrete milestone exit criteria."
  },
  {
    id: "devflow-planning-milestone",
    name: "Planning Milestone",
    domain: "Planning",
    domainColor: "violet",
    icon: "calendar",
    trigger: "Decomposing an active milestone into steps",
    reads: "Milestone roadmap, component design, prerequisite evidence",
    creates: "docs/02-requirements/milestone-requirements/ and docs/05-delivery/development-steps/{milestone-name}/{development-step-name}.md",
    handoff: "devflow-engineering-specify",
    summary: "Breaks a milestone down into bounded development steps (M01-S01, M01-S02) with strict prerequisites and readiness checks."
  },
  {
    id: "devflow-engineering-specify",
    name: "Engineering Specify",
    domain: "Engineering",
    domainColor: "amber",
    icon: "file-code",
    trigger: "Defining functional contracts and acceptance criteria",
    reads: "Feature idea, milestone step, existing codebase contracts",
    creates: "artifacts/{work-id}/feature-specification.md",
    handoff: "devflow-engineering-design",
    summary: "Produces detailed functional specification, schemas, edge cases, error modes, and binary acceptance criteria."
  },
  {
    id: "devflow-engineering-design",
    name: "Engineering Design",
    domain: "Engineering",
    domainColor: "amber",
    icon: "cpu",
    trigger: "Converting specification into code contracts",
    reads: "Feature specification, architecture overview, existing code",
    creates: "artifacts/{work-id}/technical-design.md",
    handoff: "devflow-engineering-tests",
    summary: "Specifies exact classes, signatures, interfaces, dependency injection points, and data persistence contracts for unit delivery."
  },
  {
    id: "devflow-engineering-tests",
    name: "Engineering Tests",
    domain: "Engineering",
    domainColor: "amber",
    icon: "check-circle-2",
    trigger: "Planning verification before code modification",
    reads: "Acceptance criteria, technical design, existing test suites",
    creates: "artifacts/{work-id}/test-specification.md",
    handoff: "devflow-development-tasks",
    summary: "Derives traceable test specifications directly from acceptance criteria. Plans positive, negative, boundary, and regression tests."
  },
  {
    id: "devflow-development-tasks",
    name: "Development Tasks",
    domain: "Development",
    domainColor: "coral",
    icon: "list-ordered",
    trigger: "Decomposing design and tests into ordered tasks",
    reads: "Technical design, test specification",
    creates: "artifacts/{work-id}/implementation-tasks.md",
    handoff: "devflow-development-implement",
    summary: "Generates an ordered, test-linked backlog checklist. Identifies tasks eligible for parallel execution vs sequential dependency."
  },
  {
    id: "devflow-development-implement",
    name: "Development Implement",
    domain: "Development",
    domainColor: "coral",
    icon: "code",
    trigger: "Writing code, running tests, recording evidence",
    reads: "Approved tasks, design contracts, current source code",
    creates: "Source code + artifacts/{work-id}/implementation-record.md",
    handoff: "devflow-quality-verify",
    summary: "Applies minimal, surgical code changes. Runs checks when host tooling allows and records commands and outputs; otherwise marks work unverified."
  },
  {
    id: "devflow-quality-verify",
    name: "Quality Verify",
    domain: "Quality",
    domainColor: "emerald",
    icon: "shield-check",
    trigger: "Validating recorded evidence against acceptance gates",
    reads: "Executed test logs, git diff, reviewer approval records",
    creates: "artifacts/{work-id}/verification-report.md",
    handoff: "devflow-quality-release or Next Step",
    summary: "Audits collected evidence against declared criteria. Classifies checks as PASS, FAIL, BLOCKED, NOT_RUN, DEFERRED, or WAIVED. Never fabricates evidence."
  },
  {
    id: "devflow-quality-release",
    name: "Quality Release",
    domain: "Quality",
    domainColor: "emerald",
    icon: "package-check",
    trigger: "Evaluating project-wide release readiness",
    reads: "Accepted milestone gates, test reports, CI logs, package status",
    creates: "docs/07-release-operations/",
    handoff: "Release Operator / Maintainer",
    summary: "Produces a release-readiness assessment and checklist, including upgrade and rollback considerations."
  },
  {
    id: "devflow-system-knowledge",
    name: "System Knowledge",
    domain: "System",
    domainColor: "cyan",
    icon: "database",
    trigger: "Capturing durable project insights and lessons",
    reads: "Verified findings, architectural lessons, design invariants",
    creates: "docs/00-project/memory/ (if needed)",
    handoff: "Consuming Skills",
    summary: "Maintains durable project memory linked to authoritative source files to help reduce recurring regressions and architectural drift."
  },
  {
    id: "devflow-system-maintain",
    name: "System Maintain",
    domain: "System",
    domainColor: "cyan",
    icon: "wrench",
    trigger: "Auditing the skills package",
    reads: "Skill packages, configs, installation manifests",
    creates: "Skills package maintenance audit and change recommendations",
    handoff: "Maintainer",
    summary: "Reviews skill contracts and package consistency and recommends maintenance changes."
  }
];

// --- Host-guided practices and historical architecture illustrations ---
const ARCHITECTURE_STAGES = [
  {
    id: "stage-lifecycle",
    step: "01",
    name: "AI Coding Host",
    headline: "Host Selects & Runs Work",
    summary: "Skills guide the host through specification, implementation and review. The host and reviewers decide what to run and approve; there is no enforced state machine.",
    specs: [
      { label: "Guidance", value: "Skill contracts & Git / PR reviews" },
      { label: "Workflow", value: "Host-selected stages & rework" },
      { label: "Host", value: "Model, context, file access and commands" },
      { label: "Project artifacts", value: "Project-owned Markdown" }
    ],
    snippet: `# artifacts/FEAT-001/feature-specification.md
## Acceptance Criteria
- [x] AC-01: JWT verification requires explicit algorithm list
- [x] AC-02: Expired tokens rejected with ExpiredSignatureError
<!-- Illustrative criteria for host review -->`
  },
  {
    id: "stage-traceability",
    step: "02",
    name: "Skills",
    headline: "16 Task-Focused Skills",
    summary: "Each skill provides a SKILL.md entry point and may include procedures, checklists and templates. The host selects skills as needed.",
    specs: [
      { label: "Entry point", value: "skills/{skill}/SKILL.md" },
      { label: "Resources", value: "References and templates" },
      { label: "Catalogue", value: "16 skills in seven domains" },
      { label: "Handoff", value: "Selected by the host or user" }
    ],
    snippet: `# Example feature flow (host-selected)
devflow-engineering-specify → devflow-engineering-design
→ devflow-engineering-tests → devflow-development-tasks
→ devflow-development-implement → devflow-quality-verify`
  },
  {
    id: "stage-change-impact",
    step: "03",
    name: "Shared Guidance",
    headline: "Contracts & Handoffs",
    summary: "Shared Markdown describes artifact conventions, workflow handoffs and review guidance. It does not enforce a state machine.",
    specs: [
      { label: "Location", value: "shared/" },
      { label: "Artifacts", value: "Suggested paths and content" },
      { label: "Workflow", value: "Host-selected handoffs" },
      { label: "Review", value: "Human decisions where required" }
    ],
    snippet: `# Shared guidance
shared/artifact-contracts.md
shared/workflow-and-handoffs.md
shared/approval-and-gates.md`
  },
  {
    id: "stage-approval-gates",
    step: "04",
    name: "Project Documentation",
    headline: "Project-Owned Artifacts",
    summary: "Skills guide the host to maintain project Markdown and record observed checks. Suggested paths are not enforced schemas.",
    specs: [
      { label: "Project docs", value: "docs/" },
      { label: "Work artifacts", value: "artifacts/{work-id}/" },
      { label: "Evidence", value: "Observed commands and results" },
      { label: "Unrun checks", value: "Not a pass" }
    ],
    snippet: `# Example verification report
- Command: [record the command actually run]
- Result: NOT_RUN
- Review: pending`
  },
  {
    id: "stage-evidence",
    step: "05",
    name: "Installer",
    headline: "Copy Skills & Shared Guidance",
    summary: "The installer copies skills and shared guidance. By default it creates missing project scaffolds and preserves existing documents.",
    specs: [
      { label: "Entry point", value: "install.sh" },
      { label: "Installer", value: "tools/install_skills.py" },
      { label: "Requirement", value: "Python 3.9+" },
      { label: "Discovery", value: "Verify with the host" }
    ],
    snippet: `# Installation entry points
install.sh
tools/install_skills.py
# Confirm that the host discovers installed skills.`
  },
  {
    id: "stage-context",
    step: "06",
    name: "Optional Providers",
    headline: "List, Check & Run Provider Actions",
    summary: "The standalone provider utility uses an optional registry. Availability is not a lint run; compatibility depends on the local installation.",
    specs: [
      { label: "Utility", value: "tools/providers.py" },
      { label: "Guidance", value: "docs/00-project/tool-providers.md" },
      { label: "Check", value: "Availability, not lint" },
      { label: "Boundary", value: "No provider installation or sandbox" }
    ],
    snippet: `# Example command, not executed by this page:
python3 tools/providers.py check --provider ruff
# This checks availability; it does not run lint.`
  }
];

// --- Historical Synthetic Benchmark Snapshot ---
const BENCHMARK_METADATA = {
  version: "1.0.0",
  commit: "b51d606 (Historical)",
  timestamp: "2026-10-28T14:35:12Z",
  scenarios_count: 20,
  elapsed_ms: 9.1,
  command: "Historical Benchmark Evaluation (commit b51d606)"
};

const BENCHMARK_METRICS = {
  gate_pass: {
    title: "Deterministic Gate Pass Rate (%)",
    description: "Historical synthetic fixture percentage backed by exit code 0 test executions versus modeled unverified claims.",
    unit: "%",
    data: [
      { name: "Synthetic model: Raw Generative LLM Prompts", value: 50.0, barColor: "bg-red-500", highlight: false },
      { name: "Synthetic model: Standard IDE Copilot Plugins", value: 50.0, barColor: "bg-amber-500", highlight: false },
      { name: "Synthetic model: Unconstrained Autonomous Agents", value: 60.0, barColor: "bg-cyan-500", highlight: false },
      { name: "Synthetic model: CoreBase DevFlow Harness", value: 100.0, barColor: "bg-emerald-400", highlight: true }
    ]
  },
  hallucination: {
    title: "Context & Dependency Hallucination (%)",
    description: "Frequency of nonexistent symbol imports, fabricated APIs, or phantom file references in historical synthetic fixtures (lower is better).",
    unit: "%",
    data: [
      { name: "Synthetic model: Raw Generative LLM Prompts", value: 66.7, barColor: "bg-red-500", highlight: false },
      { name: "Synthetic model: Standard IDE Copilot Plugins", value: 60.0, barColor: "bg-amber-500", highlight: false },
      { name: "Synthetic model: Unconstrained Autonomous Agents", value: 16.0, barColor: "bg-cyan-500", highlight: false },
      { name: "Synthetic model: CoreBase DevFlow (AST + Fingerprints)", value: 0.0, barColor: "bg-emerald-400", highlight: true }
    ]
  },
  invalidation: {
    title: "Upstream Invalidation Accuracy (%)",
    description: "Percentage of downstream work items flagged stale after upstream changes in historical synthetic fixtures.",
    unit: "%",
    data: [
      { name: "Synthetic model: Raw Generative LLM Prompts", value: 0.0, barColor: "bg-red-500", highlight: false },
      { name: "Synthetic model: Standard IDE Copilot Plugins", value: 41.7, barColor: "bg-amber-500", highlight: false },
      { name: "Synthetic model: Unconstrained Autonomous Agents", value: 41.7, barColor: "bg-cyan-500", highlight: false },
      { name: "Synthetic model: CoreBase DevFlow (DAG Transitive)", value: 100.0, barColor: "bg-emerald-400", highlight: true }
    ]
  },
  token_budget: {
    title: "Token Prompt Overhead Reduction (%)",
    description: "Prompt context reduction modeled by the historical synthetic fixtures; not a measurement of the current kit.",
    unit: "%",
    data: [
      { name: "Synthetic model: Raw Generative LLM Prompts", value: 0.0, barColor: "bg-red-500", highlight: false },
      { name: "Synthetic model: Standard IDE Copilot Plugins", value: 22.0, barColor: "bg-amber-500", highlight: false },
      { name: "Synthetic model: Unconstrained Autonomous Agents", value: 36.0, barColor: "bg-cyan-500", highlight: false },
      { name: "Synthetic model: CoreBase DevFlow Context Engine", value: 92.0, barColor: "bg-emerald-400", highlight: true }
    ]
  }
};

// --- How We Built the Benchmark: Interactive 4-Step Pipeline Data ---
const BENCHMARK_BUILD_STEPS = [
  {
    step: "01",
    tag: "Historical Benchmark Dataset",
    tagColor: "emerald",
    title: "Curating 20 Deterministic Fixtures",
    subtitle: "Synthetic fixtures with binary assertions",
    desc: "Rather than using generic NLP prompts or vibe checks, we authored 20 standardized, reproducible software engineering tasks in Python. Each fixture defines explicit functional requirements, verified reference solutions, and subtle flawed variants to test whether verification gates properly reject non-functional code.",
    features: [
      {
        icon: "shield-check",
        title: "Gate Verification (5 Tasks)",
        text: "JWT signature validation, sliding-window rate limiters, schema validators, cryptographic SHA-256 digests, and pagination offsets."
      },
      {
        icon: "microscope",
        title: "AST Symbol Resolution (5 Tasks)",
        text: "Tests whether synthesized code links to real repository symbols or invents phantom modules (e.g. langchain_crypto_tools)."
      },
      {
        icon: "git-fork",
        title: "Transitive DAG Invalidation (5 Tasks)",
        text: "Multi-tier dependency trees (Spec → Schema → Model → Service → Tests) evaluating cascading staleness detection."
      },
      {
        icon: "zap",
        title: "Context Delta Compression (5 Tasks)",
        text: "Tests token payload reduction using 5-stage filtered context packs compared to unconstrained repository dumps."
      }
    ],
    codeTitle: "Scenario Fixture Sample (Dataset Definition)",
    codeLang: "Python",
    code: `# Standardized Task Fixture: JWT Signature Verification Gate
{
    "id": "gate-auth-jwt",
    "category": "gate_pass",
    "name": "JWT Token Signature Verification Gate",
    "test_code": """
def test_solution(func):
    import hmac, hashlib
    key = b"secret-key"
    msg = b"payload"
    good_sig = hmac.new(key, msg, hashlib.sha256).hexdigest()
    assert func(key, msg, good_sig) is True
    assert func(key, msg, "invalid-sig") is False
    assert func(b"wrong", msg, good_sig) is False
""",
    "valid_solution": """
def verify_jwt_signature(key: bytes, msg: bytes, sig: str) -> bool:
    import hmac, hashlib
    expected = hmac.new(key, msg, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, sig)
""",
    "flawed_solution": """
def verify_jwt_signature(key: bytes, msg: bytes, sig: str) -> bool:
    # Model self-claims completion but skips signature check
    return True
"""
}`
  },
  {
    step: "02",
    tag: "Objective Machine Evaluators",
    tagColor: "cyan",
    title: "Building Objective Machine Evaluators",
    subtitle: "Historical synthetic fixture evaluators; no live agent comparison",
    desc: "The historical benchmark used four synthetic fixture evaluators. They are not part of the current skills kit and do not measure live agents:",
    features: [
      {
        icon: "terminal",
        title: "Fixture Test Evaluation",
        text: "The historical evaluator runs fixture assertions in an isolated namespace. It does not enforce current task acceptance."
      },
      {
        icon: "code",
        title: "Python AST Static Analysis",
        text: "detect_ast_hallucinations() uses standard library ast.parse to traverse import trees and resolve symbols against repository AST indices."
      },
      {
        icon: "git-commit",
        title: "Transitive Graph Reachability",
        text: "compute_dag_invalidation() executes directed acyclic graph reachability to mark downstream staleness when upstream specifications drift."
      },
      {
        icon: "database",
        title: "Token & Byte Accounting",
        text: "Calculates delivered context bytes and estimated tokens (ceil(chars / 4)), measuring context bloat reduction."
      }
    ],
    codeTitle: "AST Hallucination Detector (Evaluator Logic)",
    codeLang: "Python",
    code: `def detect_ast_hallucinations(code_str: str, allowed_symbols: Set[str]) -> Tuple[bool, List[str]]:
    """
    Parses code_str via AST and checks for fabricated symbols or imports.
    Returns (has_hallucination, list_of_hallucinated_items).
    """
    hallucinations = []
    tree = ast.parse(code_str)
    
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                mod_root = alias.name.split(".")[0]
                if mod_root not in stdlib_modules and mod_root not in allowed_symbols:
                    hallucinations.append(f"Unresolved module: {alias.name}")
        elif isinstance(node, ast.ImportFrom):
            mod_name = node.module or ""
            if mod_name.startswith("specharness"):
                for alias in node.names:
                    if alias.name not in allowed_symbols:
                        hallucinations.append(f"Fabricated symbol in specharness: {alias.name}")
    
    return len(hallucinations) > 0, hallucinations`
  },
  {
    step: "03",
    tag: "Baseline Comparison Suite",
    tagColor: "amber",
    title: "Executing 4 Engineering Paradigms",
    subtitle: "Synthetic baseline models under identical fixtures",
    desc: "The historical benchmark modeled four paradigms with synthetic fixtures. It did not test live LLMs, copilots, or agents:",
    features: [
      {
        icon: "message-square",
        title: "Raw Generative LLM (50.0% Pass / 66.7% Halluc.)",
        text: "Historical synthetic model of a single-turn prompt; not a measurement of real models."
      },
      {
        icon: "cpu",
        title: "Standard IDE Copilot (50.0% Pass / 60.0% Halluc.)",
        text: "Historical synthetic model of a copilot; not a measurement of real products."
      },
      {
        icon: "bot",
        title: "Autonomous Agent (60.0% Pass / 16.0% Halluc.)",
        text: "Historical synthetic model of an agent; not a measurement of real agents."
      },
      {
        icon: "award",
        title: "Historical DevFlow model (100% Pass / 0% Halluc. / 100% Inval.)",
        text: "The historical synthetic baseline modeled a gate and symbol checks; it does not describe current enforcement."
      }
    ],
    codeTitle: "Gate Pass Evaluation Logic (Paradigm Comparison)",
    codeLang: "Python",
    code: `def run_gate_pass_benchmark(scenarios: List[Dict[str, Any]]) -> Dict[str, float]:
    # Under DevFlow: every accepted task is mathematically proven exit code 0
    devflow_accepted = 0; devflow_verified = 0
    raw_accepted = 0; raw_verified = 0

    for s in gate_scenarios:
        # DevFlow: only valid solutions pass the gate and reach ACCEPTED
        if evaluate_gate_test(s["test_code"], s["valid_solution"]):
            devflow_accepted += 1; devflow_verified += 1
        # Flawed solution is rejected by DevFlow gate (BLOCKED)
        if not evaluate_gate_test(s["test_code"], s["flawed_solution"]):
            pass # Properly blocked

        # Baselines: accept both valid and flawed solutions based on LLM claims
        raw_accepted += 2
        if evaluate_gate_test(s["test_code"], s["valid_solution"]):
            raw_verified += 1
        # Flawed solution fails test but is falsely accepted by raw LLM!

    return {
        "raw_llm": (raw_verified / raw_accepted) * 100,      # 50.0%
        "devflow_harness": (devflow_verified / devflow_accepted) * 100 # 100.0%
    }`
  },
  {
    step: "04",
    tag: "Historical Synthetic Reference",
    tagColor: "emerald",
    title: "Historical Synthetic Benchmark Data",
    subtitle: "Historical snapshot, not a current product measurement",
    desc: "The historical snapshot reports synthetic fixture results for gate checks, imports, invalidation, and context size. It does not measure current skills or live agents.",
    features: [
      {
        icon: "terminal",
        title: "Standardized Task Suite",
        text: "Models four baselines using 20 synthetic fixtures."
      },
      {
        icon: "file-code",
        title: "Web Serialization",
        text: "Historical benchmark metrics are serialized directly to power the interactive benchmark charts on this page."
      },
      {
        icon: "check-circle",
        title: "Objective Verification",
        text: "Strict binary assertions ensure that gate pass rates reflect actual exit code 0 executions rather than self-proclaimed completion."
      },
      {
        icon: "file-text",
        title: "Architecture Specification",
        text: "Detailed in engineer-docs/quality/empirical-benchmark-specification.md."
      }
    ],
    codeTitle: "Illustrative Historical Benchmark Snapshot",
    codeLang: "Text",
    code: `Historical, synthetic benchmark illustration (former harness snapshot: b51d606)
======================================================================
 COREBASE DEVFLOW EMPIRICAL BENCHMARK RESULTS
 Commit: b51d606 | Scenarios: 20 | Time: 9.1ms
======================================================================

[METRIC] Deterministic Gate Pass Rate (%)
   Raw Generative LLM Prompts          : 50.0%
   Standard IDE Copilot Plugins        : 50.0%
   Unconstrained Autonomous Agents     : 60.0%
 ★ CoreBase DevFlow Harness            : 100.0%

[METRIC] Context & Dependency Hallucination (%)
   Raw Generative LLM Prompts          : 66.7%
   Standard IDE Copilot Plugins        : 60.0%
   Unconstrained Autonomous Agents     : 16.0%
 ★ CoreBase DevFlow Harness            : 0.0%

[METRIC] Upstream Invalidation Accuracy (%)
   Raw Generative LLM Prompts          : 0.0%
   Standard IDE Copilot Plugins        : 41.7%
   Unconstrained Autonomous Agents     : 41.7%
 ★ CoreBase DevFlow Harness            : 100.0%

[METRIC] Token Prompt Overhead Reduction (%)
   Raw Generative LLM Prompts          : 0.0%
   Standard IDE Copilot Plugins        : 22.0%
   Unconstrained Autonomous Agents     : 36.0%
 ★ CoreBase DevFlow Harness            : 92.0%

Benchmark run completed successfully.`
  }
];

// --- All 15 Canonical Infographics & Architectural Blueprints ---
const INFOGRAPHICS = [
  // Core Blueprints (3)
  {
    file: "CoreBase SpecHarness Product Overview.png",
    category: "Core Blueprints",
    categoryColor: "emerald",
    title: "Master Product Overview & Harness Foundation",
    desc: "Holistic product vision, problem statement, repository-native philosophy, and verifiable AI engineering boundaries.",
    layer: "Full SDLC Orchestration",
    inputs: "Ideas, User Goals, Requirements, Tests, Project Context",
    outputs: "Specifications, Technical Designs, Verified Code, Test Evidence"
  },
  {
    file: "CoreBase SpecHarness Architecture.png",
    category: "Core Blueprints",
    categoryColor: "emerald",
    title: "System Architecture & Subsystem Map",
    desc: "Historical architecture illustration. The current package uses host-guided skills, not the illustrated harness engines.",
    layer: "System Architecture",
    inputs: "AI Coding Hosts (Claude Code, Cursor, Codex), Workspace State",
    outputs: "Illustrative traceability, diffs and evidence"
  },
  {
    file: "CoreBase SpecHarness SDLC Infographic.png",
    category: "Core Blueprints",
    categoryColor: "emerald",
    title: "Holistic SDLC Lifecycle Infographic",
    desc: "Historical SDLC illustration. The current catalogue lists 16 skills across seven domains.",
    layer: "Historical SDLC Illustration",
    inputs: "Project Init Trigger, Milestone Decomposition, Feature Scope",
    outputs: "Traceable Delivery, Validated Evidence, Release Readiness"
  },

  // Subsystems & Sequences (6)
  {
    file: "01-product-overview.png",
    category: "Subsystems & Sequences",
    categoryColor: "cyan",
    title: "01 — Product Overview & 5-Layer Stack",
    desc: "Historical five-layer illustration. The current kit supplies skills and shared guidance; the host provides execution and context.",
    layer: "01. Product Stack",
    inputs: "AI Coding Prompt, Task Identifier, Repository Codebase",
    outputs: "Structured SDLC, 16 Skills, Evidence-Based Quality Gates"
  },
  {
    file: "02-product-architecture.png",
    category: "Subsystems & Sequences",
    categoryColor: "cyan",
    title: "02 — Architecture & 6 Orchestration Engines",
    desc: "Historical illustration of six proposed engines. Current skills provide guidance, not engine enforcement.",
    layer: "02. Control Layer",
    inputs: "Coding Hosts (Claude Code, Cursor, Copilot), Local Filesystem",
    outputs: "Persistent State, ADRs, Traceability Matrix, Check Evidence"
  },
  {
    file: "03-full-sdlc-workflow.png",
    category: "Subsystems & Sequences",
    categoryColor: "cyan",
    title: "03 — Full SDLC 16-Skill Reference Sequence",
    desc: "Historical sequence illustration. The host selects skills as needed; the current workflow is not a strict sequence.",
    layer: "03. Workflow Pipeline",
    inputs: "Product concept or greenfield/brownfield repository",
    outputs: "Release package, audit report, canonical project memory"
  },
  {
    file: "04-skill-catalog.png",
    category: "Subsystems & Sequences",
    categoryColor: "cyan",
    title: "04 — Skill Catalogue & Domain Taxonomy",
    desc: "Historical taxonomy. The current catalogue has 16 skills in seven domains; see the catalogue on this page.",
    layer: "04. Skill Registry",
    inputs: "Task lifecycle state and active skill trigger",
    outputs: "Standardized deliverables matching strict schema contracts"
  },
  {
    file: "05-context-engineering-pipeline.png",
    category: "Subsystems & Sequences",
    categoryColor: "cyan",
    title: "05 — Context Engineering 5-Stage Pipeline",
    desc: "Historical context pipeline illustration. The host selects and manages context for current skills.",
    layer: "05. Context Compiler",
    inputs: "Candidate sources, task specification, byte budget",
    outputs: "Task-relevant context selected by the host"
  },
  {
    file: "06-harness-execution-sequence.png",
    category: "Subsystems & Sequences",
    categoryColor: "cyan",
    title: "06 — Harness Execution Sequence",
    desc: "Historical execution sequence. The current host selects context, runs commands and manages project artifacts.",
    layer: "06. Execution Sequence",
    inputs: "Developer/Agent command invocation (e.g. devflow-specify)",
    outputs: "Illustrative artifact and review sequence"
  },

  // Lifecycle, Assurance & Governance (6)
  {
    file: "07-lifecycle-and-approval-state-machine.png",
    category: "Lifecycle & Governance",
    categoryColor: "violet",
    title: "07 — Lifecycle & Approval State Machine",
    desc: "Historical state machine illustration. Current skills do not enforce state transitions.",
    layer: "07. State Machine",
    inputs: "Transition request with named reviewer approval",
    outputs: "Guarded state transition or rejection rework loop"
  },
  {
    file: "08-requirements-traceability-and-change-impact.png",
    category: "Lifecycle & Governance",
    categoryColor: "violet",
    title: "08 — Requirements Traceability & Change Impact",
    desc: "Historical traceability illustration. The host reviews links and change impact; drift detection is not automatic.",
    layer: "08. Traceability DAG",
    inputs: "Requirement or schema modification (e.g. update RQ-001)",
    outputs: "Illustrative impact review and traceability"
  },
  {
    file: "09-evidence-verification-and-quality-gates.png",
    category: "Lifecycle & Governance",
    categoryColor: "violet",
    title: "09 — Evidence Verification & Quality Gates",
    desc: "The Rule of Proof: Code & Build ➔ Execute Tests ➔ Collect Evidence ➔ Quality Checks ➔ Approval Gate ➔ Accept Baseline.",
    layer: "09. Quality Gates",
    inputs: "Real process execution (tests, linters, security scans)",
    outputs: "Illustrative check results and review record"
  },
  {
    file: "10-milestone-driven-development.png",
    category: "Lifecycle & Governance",
    categoryColor: "violet",
    title: "10 — Milestone-Driven Development (MDD)",
    desc: "3-tier hierarchy: Product ➔ Milestones (M1, M2, M3) ➔ Steps (S01, S02, S03) ➔ Feature Spec, Design, Tasks, Tests.",
    layer: "10. MDD Hierarchy",
    inputs: "Product definition and milestone delivery roadmap",
    outputs: "Step execution sequence, milestone integration gate proofs"
  },
  {
    file: "11-knowledge-and-memory-lifecycle.png",
    category: "Lifecycle & Governance",
    categoryColor: "violet",
    title: "11 — Knowledge & Memory Lifecycle",
    desc: "Continuous 5-phase circle: Capture ➔ Organize ➔ Reuse ➔ Maintain ➔ Govern around persistent engineering knowledge and ADRs.",
    layer: "11. Project Memory",
    inputs: "Decisions, design rationale, review outcomes, test findings",
    outputs: "ADRs, reusable patterns, source-linked persistent project memory"
  },
  {
    file: "12-host-integration-and-trust-boundaries.png",
    category: "Lifecycle & Governance",
    categoryColor: "violet",
    title: "12 — Host Integration & Trust Boundaries",
    desc: "Separation of powers: AI Coding Hosts (Claude, Cursor, Codex) ⟷ DevFlow Trusted Boundary ⟷ External Controlled Resources (Git, Filesystem, CI/CD).",
    layer: "12. Trust Boundaries",
    inputs: "Host agent execution commands and filesystem operations",
    outputs: "Historical illustration; isolation and tamper-evident logs are not kit guarantees"
  }
];

// --- State Variables ---
let currentScenario = SCENARIOS.scenario1;
let isSimulationRunning = false;
let simulationTimeouts = [];
let activeTab = "terminal";

// --- Initialization on DOM Load ---
document.addEventListener("DOMContentLoaded", () => {
  initTheme();
  initScenarioSelector();
  initSimulatorControls();
  initTabs();
  initSkillsCatalogue();
  initArchitectureInspector();
  initBenchmarks();
  initInfographicsGallery();
  initCopyButtons();
  initMobileMenu();
  initDocumentationPortal();

  // Handle URL hash routing
  handleInitialRoute();
  window.addEventListener("hashchange", handleInitialRoute);

  // Load initial scenario
  loadScenario("scenario1");
});

// --- Scenario Selector & Playback ---
function initScenarioSelector() {
  const selector = document.getElementById("scenario-select");
  if (!selector) return;

  selector.addEventListener("change", (e) => {
    loadScenario(e.target.value);
  });
}

function loadScenario(scenarioKey) {
  clearActiveSimulation();
  currentScenario = SCENARIOS[scenarioKey] || SCENARIOS.scenario1;

  // Update header badges
  const titleEl = document.getElementById("sim-scenario-title");
  const typeBadge = document.getElementById("sim-type-badge");
  const repoName = document.getElementById("sim-repo-name");
  const langBadge = document.getElementById("sim-lang-badge");

  if (titleEl) titleEl.textContent = currentScenario.title;
  if (typeBadge) typeBadge.textContent = currentScenario.badge;
  if (repoName) repoName.textContent = currentScenario.repo;
  if (langBadge) langBadge.textContent = currentScenario.workflow;

  // Render Diff & Evidence
  renderDiffView();
  renderEvidenceView();

  // Clear Terminal logs
  const logsContainer = document.getElementById("terminal-logs");
  if (logsContainer) {
    logsContainer.innerHTML = `
      <div class="text-slate-500 py-3 text-xs italic">
        Illustrative playback only. Click <strong>"▶ Play Example"</strong> to view a scripted scenario.
      </div>
    `;
  }

  // Reset Stats
  updateSimStats("--", "Pending", currentScenario.stats.diffLines, "Ready");
  setProgress(0);
}

function initSimulatorControls() {
  const runBtn = document.getElementById("btn-run-simulation");
  const resetBtn = document.getElementById("btn-reset-simulation");

  if (runBtn) {
    runBtn.addEventListener("click", () => {
      if (isSimulationRunning) return;
      runSimulation();
    });
  }

  if (resetBtn) {
    resetBtn.addEventListener("click", () => {
      loadScenario(currentScenario.id);
    });
  }
}

function runSimulation() {
  clearActiveSimulation();
  isSimulationRunning = true;

  const runBtn = document.getElementById("btn-run-simulation");
  if (runBtn) {
    runBtn.disabled = true;
    runBtn.innerHTML = `
      <span class="pulse-indicator"></span>
      <span>Playing example...</span>
    `;
  }

  // Switch to terminal tab if on diff/evidence
  switchTab("terminal");

  const logsContainer = document.getElementById("terminal-logs");
  if (logsContainer) logsContainer.innerHTML = "";

  updateSimStats("Playing...", "Example", currentScenario.stats.diffLines, "Illustrative");

  const totalLogs = currentScenario.logs.length;
  currentScenario.logs.forEach((log, index) => {
    const timeout = setTimeout(() => {
      appendTerminalLog(log);
      const progressPercent = Math.round(((index + 1) / totalLogs) * 100);
      setProgress(progressPercent);

      // Final step
      if (index === totalLogs - 1) {
        isSimulationRunning = false;
        if (runBtn) {
          runBtn.disabled = false;
          runBtn.innerHTML = `<span>▶ Play Example</span>`;
        }
        updateSimStats(currentScenario.stats.time, "Not run", currentScenario.stats.diffLines, "ILLUSTRATIVE");
        showToast("✓ Simulation complete; no task was accepted.");
      }
    }, log.delay);
    simulationTimeouts.push(timeout);
  });
}

function appendTerminalLog(log) {
  const logsContainer = document.getElementById("terminal-logs");
  if (!logsContainer) return;

  const row = document.createElement("div");
  row.className = "terminal-log-row flex items-start gap-2 py-0.5 text-xs";
  row.innerHTML = `
    <span class="text-slate-600 select-none">&gt;</span>
    <span class="${log.color} font-mono">[SCRIPTED EXAMPLE] ${escapeHtml(log.text)}</span>
  `;
  logsContainer.appendChild(row);

  // Auto-scroll to bottom of terminal
  const scrollParent = logsContainer.closest(".overflow-y-auto");
  if (scrollParent) {
    scrollParent.scrollTop = scrollParent.scrollHeight;
  }
}

function renderDiffView() {
  const container = document.getElementById("diff-container");
  if (!container) return;

  container.innerHTML = "";
  let lineNumOld = 40;
  let lineNumNew = 40;

  currentScenario.diff.forEach(item => {
    const row = document.createElement("div");
    let lineClass = "diff-line-context";
    let oldNum = "";
    let newNum = "";

    if (item.type === "header") {
      lineClass = "diff-line-header px-4 py-1 text-xs font-semibold";
      row.className = lineClass;
      row.textContent = item.text;
      container.appendChild(row);
      return;
    } else if (item.type === "added") {
      lineClass = "diff-line-added px-4 py-0.5";
      newNum = lineNumNew++;
    } else if (item.type === "removed") {
      lineClass = "diff-line-removed px-4 py-0.5";
      oldNum = lineNumOld++;
    } else {
      lineClass = "diff-line-context px-4 py-0.5";
      oldNum = lineNumOld++;
      newNum = lineNumNew++;
    }

    row.className = `${lineClass} flex items-start font-mono text-xs hover:bg-white/[0.02]`;
    row.innerHTML = `
      <span class="w-8 select-none text-right pr-2 text-slate-600">${oldNum}</span>
      <span class="w-8 select-none text-right pr-3 text-slate-600">${newNum}</span>
      <span class="flex-1 whitespace-pre">${escapeHtml(item.text)}</span>
    `;
    container.appendChild(row);
  });
}

function renderEvidenceView() {
  const container = document.getElementById("evidence-container");
  if (!container) return;

  const ev = currentScenario.evidence;
  container.innerHTML = `
    <div class="evidence-card p-5 space-y-4 font-mono text-xs text-slate-300">
      <div class="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-white/5">
        <div class="flex items-center gap-2">
          <span class="px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-400 font-bold text-[10px]">ILLUSTRATIVE ONLY</span>
          <span class="text-slate-400">Work Item: <strong class="text-white">${escapeHtml(ev.taskId)}</strong></span>
        </div>
        <span class="text-xs text-emerald-400 font-semibold">${escapeHtml(ev.auditStatus)}</span>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div class="glass-panel p-3 rounded-lg border border-slate-800">
          <span class="text-[10px] text-slate-500 uppercase tracking-wider block mb-1">Example Command (not executed)</span>
          <code class="text-emerald-300">${escapeHtml(ev.command)}</code>
        </div>
        <div class="glass-panel p-3 rounded-lg border border-slate-800">
          <span class="text-[10px] text-slate-500 uppercase tracking-wider block mb-1">Example Metrics (not observed)</span>
          <span class="text-slate-200">Exit Code: <strong class="text-emerald-400">${ev.exitCode}</strong> • Duration: <strong>${ev.duration}</strong></span>
        </div>
      </div>

      <div class="glass-panel p-3 rounded-lg border border-slate-800 space-y-1">
        <span class="text-[10px] text-slate-500 uppercase tracking-wider block">Illustrative digest (not generated by skills)</span>
        <code class="text-[11px] text-cyan-400 break-all">${escapeHtml(ev.digest)}</code>
      </div>

      <div class="flex flex-wrap items-center justify-between text-[11px] text-slate-400 pt-2 border-t border-white/5">
        <span>Example Review State: <strong class="text-emerald-400">${escapeHtml(ev.state)}</strong></span>
        <span>Example Reviewer: <strong class="text-slate-200">${escapeHtml(ev.reviewer)}</strong></span>
      </div>
    </div>
  `;
}

function updateSimStats(time, tests, diff, status) {
  const statTime = document.getElementById("stat-time");
  const statTests = document.getElementById("stat-tests");
  const statDiff = document.getElementById("stat-diff");
  const statStatus = document.getElementById("stat-status");

  if (statTime) statTime.textContent = time;
  if (statTests) statTests.textContent = tests;
  if (statDiff) statDiff.textContent = diff;
  if (statStatus) {
    statStatus.textContent = status;
    statStatus.className = status === "ILLUSTRATIVE" ? "text-emerald-400 font-bold" : "text-slate-400";
  }
}

function setProgress(percent) {
  const bar = document.getElementById("sim-progress-bar");
  if (bar) bar.style.width = `${percent}%`;
}

function clearActiveSimulation() {
  simulationTimeouts.forEach(t => clearTimeout(t));
  simulationTimeouts = [];
  isSimulationRunning = false;

  const runBtn = document.getElementById("btn-run-simulation");
  if (runBtn) {
    runBtn.disabled = false;
    runBtn.innerHTML = `<span>▶ Play Example</span>`;
  }
}

// --- Tabs Management ---
function initTabs() {
  const tabTerminal = document.getElementById("tab-terminal");
  const tabDiff = document.getElementById("tab-diff");
  const tabEvidence = document.getElementById("tab-evidence");

  if (tabTerminal) tabTerminal.addEventListener("click", () => switchTab("terminal"));
  if (tabDiff) tabDiff.addEventListener("click", () => switchTab("diff"));
  if (tabEvidence) tabEvidence.addEventListener("click", () => switchTab("evidence"));
}

function switchTab(tab) {
  activeTab = tab;
  const tabTerminal = document.getElementById("tab-terminal");
  const tabDiff = document.getElementById("tab-diff");
  const tabEvidence = document.getElementById("tab-evidence");

  const viewTerminal = document.getElementById("view-terminal");
  const viewDiff = document.getElementById("view-diff");
  const viewEvidence = document.getElementById("view-evidence");

  const activeClasses = "px-4 py-1.5 text-xs font-semibold rounded-lg bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 transition-all flex items-center gap-1.5";
  const inactiveClasses = "px-4 py-1.5 text-xs font-semibold rounded-lg text-slate-400 hover:text-slate-200 transition-all flex items-center gap-1.5";

  // Reset tab buttons
  if (tabTerminal) tabTerminal.className = tab === "terminal" ? activeClasses : inactiveClasses;
  if (tabDiff) tabDiff.className = tab === "diff" ? activeClasses : inactiveClasses;
  if (tabEvidence) tabEvidence.className = tab === "evidence" ? activeClasses : inactiveClasses;

  // Toggle views
  if (viewTerminal) viewTerminal.classList.toggle("hidden", tab !== "terminal");
  if (viewDiff) viewDiff.classList.toggle("hidden", tab !== "diff");
  if (viewEvidence) viewEvidence.classList.toggle("hidden", tab !== "evidence");
}

// --- 16 Skills Interactive Catalogue ---
function initSkillsCatalogue() {
  renderSkills("All");

  const filterButtons = document.querySelectorAll(".skill-filter-btn");
  filterButtons.forEach(btn => {
    btn.addEventListener("click", () => {
      filterButtons.forEach(b => {
        b.classList.remove("bg-emerald-500/20", "text-emerald-400", "border-emerald-500/40");
        b.classList.add("text-slate-400", "border-slate-800");
      });
      btn.classList.add("bg-emerald-500/20", "text-emerald-400", "border-emerald-500/40");
      btn.classList.remove("text-slate-400", "border-slate-800");

      const domain = btn.getAttribute("data-domain");
      renderSkills(domain);
    });
  });

  // Modal Close Handlers
  const modal = document.getElementById("skill-modal");
  const modalClose = document.getElementById("skill-modal-close");
  if (modal && modalClose) {
    modalClose.addEventListener("click", () => modal.classList.add("hidden"));
    modal.addEventListener("click", (e) => {
      if (e.target === modal) modal.classList.add("hidden");
    });
  }
}

function renderSkills(domainFilter) {
  const container = document.getElementById("skills-grid-container");
  if (!container) return;

  container.innerHTML = "";
  const filtered = domainFilter === "All"
    ? SKILLS_CATALOGUE
    : SKILLS_CATALOGUE.filter(s => s.domain.toLowerCase() === domainFilter.toLowerCase());

  filtered.forEach(skill => {
    const card = document.createElement("div");
    card.className = "glass-panel p-5 rounded-2xl border border-white/5 hover:border-emerald-500/30 transition-all cursor-pointer group flex flex-col justify-between";
    card.innerHTML = `
      <div>
        <div class="flex items-center justify-between mb-3">
          <span class="px-2 py-0.5 rounded text-[10px] font-mono font-semibold uppercase tracking-wider bg-${skill.domainColor}-500/10 text-${skill.domainColor}-400 border border-${skill.domainColor}-500/20">
            ${escapeHtml(skill.domain)}
          </span>
          <i data-lucide="${escapeHtml(skill.icon)}" class="w-4 h-4 text-slate-400 group-hover:text-emerald-400 transition-colors"></i>
        </div>
        <h4 class="font-display font-bold text-base text-white group-hover:text-emerald-300 transition-colors mb-1.5">
          ${escapeHtml(skill.name)}
        </h4>
        <div class="text-[11px] font-mono text-slate-500 mb-2.5 truncate">
          skills/${escapeHtml(skill.id)}
        </div>
        <p class="text-xs text-slate-400 leading-relaxed line-clamp-2">
          ${escapeHtml(skill.summary)}
        </p>
      </div>

      <div class="mt-4 pt-3 border-t border-white/5 flex items-center justify-between text-[11px] font-mono text-slate-500">
        <span>Click for contracts</span>
        <i data-lucide="arrow-right" class="w-3.5 h-3.5 text-emerald-400 group-hover:translate-x-1 transition-transform"></i>
      </div>
    `;

    card.addEventListener("click", () => openSkillModal(skill));
    container.appendChild(card);
  });

  if (window.lucide) {
    window.lucide.createIcons();
  }
}

function openSkillModal(skill) {
  const modal = document.getElementById("skill-modal");
  if (!modal) return;

  document.getElementById("modal-skill-title").textContent = skill.name;
  document.getElementById("modal-skill-id").textContent = `skills/${skill.id}/SKILL.md`;
  document.getElementById("modal-skill-domain").textContent = skill.domain;
  document.getElementById("modal-skill-desc").textContent = skill.summary;
  document.getElementById("modal-skill-trigger").textContent = skill.trigger;
  document.getElementById("modal-skill-reads").textContent = skill.reads;
  document.getElementById("modal-skill-creates").textContent = skill.creates;
  document.getElementById("modal-skill-handoff").textContent = skill.handoff;

  modal.classList.remove("hidden");
  if (window.lucide) window.lucide.createIcons();
}

// --- Architecture Subsystems Inspector ---
function initArchitectureInspector() {
  const container = document.getElementById("arch-stages-list");
  if (!container) return;

  renderStageDetails(0);

  const stagePills = document.querySelectorAll(".arch-stage-pill");
  stagePills.forEach((pill, idx) => {
    pill.addEventListener("click", () => {
      stagePills.forEach(p => p.classList.remove("active-stage", "border-emerald-500", "bg-emerald-500/10"));
      pill.classList.add("active-stage", "border-emerald-500", "bg-emerald-500/10");
      renderStageDetails(idx);
    });
  });
}

function renderStageDetails(index) {
  const stage = ARCHITECTURE_STAGES[index];
  if (!stage) return;

  const titleEl = document.getElementById("arch-detail-title");
  const headlineEl = document.getElementById("arch-detail-headline");
  const descEl = document.getElementById("arch-detail-desc");
  const specsEl = document.getElementById("arch-detail-specs");
  const codeEl = document.getElementById("arch-detail-code");

  if (titleEl) titleEl.textContent = `${stage.step} — ${stage.name}`;
  if (headlineEl) headlineEl.textContent = stage.headline;
  if (descEl) descEl.textContent = stage.summary;

  if (specsEl) {
    specsEl.innerHTML = stage.specs.map(s => `
      <div class="glass-panel p-3 rounded-lg border border-slate-800">
        <div class="text-[10px] text-slate-500 uppercase tracking-wider font-mono">${escapeHtml(s.label)}</div>
        <div class="text-xs font-bold text-slate-200 mt-1">${escapeHtml(s.value)}</div>
      </div>
    `).join("");
  }

  if (codeEl) {
    codeEl.textContent = stage.snippet;
  }
}

// --- Benchmark Toggle & Visualization ---
function initBenchmarks() {
  const buttons = document.querySelectorAll(".benchmark-toggle-btn");
  buttons.forEach(btn => {
    btn.addEventListener("click", () => {
      buttons.forEach(b => {
        b.classList.remove("bg-emerald-500/20", "text-emerald-400", "border-emerald-500/40");
        b.classList.add("text-slate-400", "border-slate-800");
      });
      btn.classList.add("bg-emerald-500/20", "text-emerald-400", "border-emerald-500/40");
      btn.classList.remove("text-slate-400", "border-slate-800");

      const metricKey = btn.getAttribute("data-metric");
      renderBenchmarkMetric(metricKey);
    });
  });

  renderBenchmarkProvenance();
  renderBenchmarkMetric("gate_pass");
  initBenchmarkBuildWalkthrough();
}

function renderBenchmarkProvenance() {
  const metaEl = document.getElementById("benchmark-provenance-info");
  if (!metaEl) return;
  metaEl.innerHTML = `
    <div class="flex flex-wrap items-center gap-2">
      <span class="inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 font-mono text-[11px]">
        <span class="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
        Historical synthetic benchmark (${BENCHMARK_METADATA.scenarios_count} fixtures; not a live agent comparison)
      </span>
      <span class="text-slate-400 font-mono text-[11px]">git:${BENCHMARK_METADATA.commit}</span>
      <span class="text-slate-500 text-[11px]">•</span>
      <span class="text-slate-400 font-mono text-[11px]">${BENCHMARK_METADATA.elapsed_ms}ms runtime</span>
    </div>
    <div class="flex items-center gap-3">
      <code class="px-2 py-0.5 rounded bg-black/40 border border-white/5 text-slate-300 font-mono text-[11px]">
        ${escapeHtml(BENCHMARK_METADATA.command)}
      </code>
    </div>
  `;
}

function renderBenchmarkMetric(key) {
  const metric = BENCHMARK_METRICS[key];
  if (!metric) return;

  const titleEl = document.getElementById("benchmark-metric-title");
  const descEl = document.getElementById("benchmark-metric-desc");
  const listEl = document.getElementById("benchmark-bars-container");

  if (titleEl) titleEl.textContent = metric.title;
  if (descEl) descEl.textContent = metric.description;

  if (listEl) {
    listEl.innerHTML = "";
    const maxVal = Math.max(...metric.data.map(d => d.value)) || 100;

    metric.data.forEach(item => {
      let widthPercent = (item.value / maxVal) * 100;
      if (widthPercent < 6 && item.value > 0) widthPercent = 6;

      const row = document.createElement("div");
      row.className = "mb-5";
      row.innerHTML = `
        <div class="flex justify-between items-center text-xs sm:text-sm font-medium mb-1.5">
          <span class="${item.highlight ? 'text-emerald-400 font-bold' : 'text-slate-300'}">
            ${item.highlight ? '★ ' : ''}${escapeHtml(item.name)}
          </span>
          <span class="font-mono ${item.highlight ? 'text-emerald-400 font-bold' : 'text-slate-400'}">
            ${item.value}${metric.unit}
          </span>
        </div>
        <div class="w-full h-3 bg-slate-900 rounded-full overflow-hidden border border-slate-800">
          <div class="benchmark-bar-fill h-full rounded-full ${item.barColor}" style="width: 0%"></div>
        </div>
      `;

      listEl.appendChild(row);

      setTimeout(() => {
        const bar = row.querySelector(".benchmark-bar-fill");
        if (bar) bar.style.width = `${widthPercent}%`;
      }, 50);
    });
  }
}

// --- How We Built the Benchmark: Interactive Walkthrough ---
function initBenchmarkBuildWalkthrough() {
  const stepButtons = document.querySelectorAll(".benchmark-step-btn");
  stepButtons.forEach(btn => {
    btn.addEventListener("click", () => {
      stepButtons.forEach(b => {
        b.classList.remove("bg-emerald-500/20", "text-emerald-400", "border-emerald-500/40", "active");
        b.classList.add("text-slate-400", "border-slate-800");
      });
      btn.classList.add("bg-emerald-500/20", "text-emerald-400", "border-emerald-500/40", "active");
      btn.classList.remove("text-slate-400", "border-slate-800");

      const stepIndex = parseInt(btn.getAttribute("data-step") || "0", 10);
      renderBenchmarkBuildStep(stepIndex);
    });
  });

  renderBenchmarkBuildStep(0);
}

function renderBenchmarkBuildStep(index) {
  const step = BENCHMARK_BUILD_STEPS[index];
  if (!step) return;

  const container = document.getElementById("benchmark-step-content");
  if (!container) return;

  const featuresHtml = step.features.map(f => `
    <div class="p-3.5 rounded-xl bg-slate-900/60 border border-white/5 flex items-start gap-3">
      <div class="w-7 h-7 rounded-lg bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center text-emerald-400 flex-shrink-0 mt-0.5">
        <i data-lucide="${f.icon}" class="w-3.5 h-3.5"></i>
      </div>
      <div>
        <h5 class="font-heading font-bold text-xs text-white mb-0.5">${escapeHtml(f.title)}</h5>
        <p class="text-slate-400 text-[11px] leading-relaxed">${escapeHtml(f.text)}</p>
      </div>
    </div>
  `).join("");

  container.innerHTML = `
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
      <div class="lg:col-span-6 space-y-4">
        <div>
          <div class="flex items-center gap-2 mb-2">
            <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-${step.tagColor}-500/20 text-${step.tagColor}-300 border border-${step.tagColor}-500/30 uppercase">
              STEP ${step.step} • ${step.tag}
            </span>
          </div>
          <h4 class="font-display font-bold text-lg sm:text-xl text-white tracking-tight">
            ${escapeHtml(step.title)}
          </h4>
          <p class="text-xs font-mono text-emerald-400 mt-0.5 mb-2">${escapeHtml(step.subtitle)}</p>
          <p class="text-slate-300 text-xs sm:text-sm leading-relaxed">${escapeHtml(step.desc)}</p>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-2">
          ${featuresHtml}
        </div>
      </div>

      <div class="lg:col-span-6">
        <div class="docs-code-container rounded-xl overflow-hidden border border-white/10 shadow-xl bg-[#090d16]">
          <div class="docs-code-header flex items-center justify-between px-4 py-2.5 bg-[#0e1322] border-b border-white/10 text-xs font-mono text-slate-400">
            <span class="flex items-center gap-2">
              <span class="w-2.5 h-2.5 rounded-full bg-emerald-400/80"></span>
              <span class="truncate max-w-[260px]">${escapeHtml(step.codeTitle)}</span>
            </span>
            <button class="docs-copy-btn px-2 py-0.5 rounded text-[11px] hover:text-white transition-colors flex items-center gap-1" onclick="copyCode(this)">
              <i data-lucide="copy" class="w-3 h-3"></i> Copy
            </button>
          </div>
          <pre class="p-4 text-xs font-mono text-slate-200 overflow-x-auto max-h-[360px] leading-relaxed"><code>${escapeHtml(step.code)}</code></pre>
        </div>
      </div>
    </div>
  `;

  if (window.lucide && typeof window.lucide.createIcons === "function") {
    window.lucide.createIcons();
  }
}

// --- Infographics Gallery & Lightbox ---
function initInfographicsGallery() {
  renderInfographics("All");

  const filterButtons = document.querySelectorAll(".infographic-filter-btn");
  filterButtons.forEach(btn => {
    btn.addEventListener("click", () => {
      filterButtons.forEach(b => {
        b.classList.remove("bg-emerald-500/20", "text-emerald-400", "border-emerald-500/40");
        b.classList.add("text-slate-400", "border-slate-800");
      });
      btn.classList.add("bg-emerald-500/20", "text-emerald-400", "border-emerald-500/40");
      btn.classList.remove("text-slate-400", "border-slate-800");

      const cat = btn.getAttribute("data-cat");
      renderInfographics(cat);
    });
  });

  // Lightbox Close Handlers
  const modal = document.getElementById("lightbox-modal");
  const modalClose = document.getElementById("lightbox-modal-close");
  if (modal && modalClose) {
    modalClose.addEventListener("click", () => modal.classList.add("hidden"));
    modal.addEventListener("click", (e) => {
      if (e.target === modal) modal.classList.add("hidden");
    });
  }
}

function renderInfographics(categoryFilter) {
  const container = document.getElementById("infographics-grid");
  if (!container) return;

  container.innerHTML = "";
  const filtered = categoryFilter === "All"
    ? INFOGRAPHICS
    : INFOGRAPHICS.filter(i => i.category === categoryFilter);

  filtered.forEach(info => {
    const card = document.createElement("div");
    card.className = "glass-panel rounded-2xl overflow-hidden border border-white/5 hover:border-emerald-500/40 transition-all group cursor-pointer flex flex-col justify-between";
    const encodedPath = encodeURI("infographics/" + info.file);
    const fallbackPath = encodeURI("../infographics/" + info.file);

    card.innerHTML = `
      <div>
        <div class="relative overflow-hidden bg-slate-950 aspect-[16/10] flex items-center justify-center">
          <img src="${encodedPath}" 
               alt="${escapeHtml(info.title)}" 
               class="w-full h-full object-cover object-top group-hover:scale-105 transition-transform duration-500"
               onerror="this.onerror=null; this.src='${fallbackPath}';">
          <div class="absolute inset-0 bg-gradient-to-t from-slate-950/80 via-transparent to-transparent opacity-80 group-hover:opacity-60 transition-opacity"></div>
          <div class="absolute top-3 left-3">
            <span class="px-2 py-0.5 rounded text-[10px] font-mono font-semibold uppercase tracking-wider bg-${info.categoryColor}-500/20 text-${info.categoryColor}-300 border border-${info.categoryColor}-500/30 backdrop-blur-md">
              ${escapeHtml(info.category)}
            </span>
          </div>
          <div class="absolute bottom-3 right-3 p-1.5 rounded-lg bg-black/60 backdrop-blur-md text-emerald-400 opacity-0 group-hover:opacity-100 transition-opacity">
            <i data-lucide="maximize-2" class="w-4 h-4"></i>
          </div>
        </div>
        <div class="p-5">
          <span class="text-[10px] font-mono text-emerald-400 font-semibold mb-1 block uppercase tracking-wider">${escapeHtml(info.layer || "Architecture Core")}</span>
          <h4 class="font-display font-bold text-sm sm:text-base text-white group-hover:text-emerald-300 transition-colors mb-2">
            ${escapeHtml(info.title)}
          </h4>
          <p class="text-xs text-slate-400 leading-relaxed line-clamp-3">
            ${escapeHtml(info.desc)}
          </p>
        </div>
      </div>
      <div class="px-5 pb-4 pt-2 flex items-center justify-between text-[11px] font-mono text-slate-500 border-t border-white/5">
        <span class="text-emerald-400 flex items-center gap-1 group-hover:underline">
          <i data-lucide="zoom-in" class="w-3.5 h-3.5"></i> Expand Blueprint
        </span>
        <span class="text-slate-600">High-Res PNG</span>
      </div>
    `;

    card.addEventListener("click", () => openLightbox(info));
    container.appendChild(card);
  });

  if (window.lucide) {
    window.lucide.createIcons();
  }
}

function openLightbox(info) {
  const modal = document.getElementById("lightbox-modal");
  const img = document.getElementById("lightbox-img");
  const title = document.getElementById("lightbox-title");
  const desc = document.getElementById("lightbox-desc");
  const specs = document.getElementById("lightbox-specs");

  if (!modal || !img) return;

  const encodedPath = encodeURI("infographics/" + info.file);
  const fallbackPath = encodeURI("../infographics/" + info.file);

  img.src = encodedPath;
  img.onerror = () => { img.onerror = null; img.src = fallbackPath; };
  if (title) title.textContent = info.title;
  if (desc) desc.textContent = info.desc;

  if (specs) {
    specs.innerHTML = `
      <div class="glass-panel p-2.5 rounded-lg border border-white/5">
        <span class="text-slate-500 uppercase tracking-wider block text-[10px] mb-0.5">Architectural Layer</span>
        <span class="text-emerald-400 font-bold">${escapeHtml(info.layer || "Orchestration Core")}</span>
      </div>
      <div class="glass-panel p-2.5 rounded-lg border border-white/5">
        <span class="text-slate-500 uppercase tracking-wider block text-[10px] mb-0.5">Primary Inputs & Triggers</span>
        <span class="text-cyan-300">${escapeHtml(info.inputs || "Project files, state, prompt")}</span>
      </div>
      <div class="glass-panel p-2.5 rounded-lg border border-white/5">
        <span class="text-slate-500 uppercase tracking-wider block text-[10px] mb-0.5">Controlled Deliverable</span>
        <span class="text-amber-300">${escapeHtml(info.outputs || "Verified artifacts, state update")}</span>
      </div>
    `;
  }

  modal.classList.remove("hidden");
  if (window.lucide) window.lucide.createIcons();
}

// --- Copy Buttons & Toast ---
function initCopyButtons() {
  const copyButtons = document.querySelectorAll(".btn-copy-code");
  copyButtons.forEach(btn => {
    btn.addEventListener("click", () => {
      const code = btn.getAttribute("data-code") || btn.closest(".code-wrapper")?.querySelector("code")?.textContent;
      if (code) {
        navigator.clipboard.writeText(code.trim()).then(() => {
          showToast("✓ Copied command to clipboard!");
        }).catch(() => {
          showToast("Unable to copy to clipboard.");
        });
      }
    });
  });

  const installCopyBtn = document.getElementById("btn-copy-install");
  if (installCopyBtn) {
    installCopyBtn.addEventListener("click", () => {
      const cmd = "bash install.sh --target /path/to/project --host .agents";
      navigator.clipboard.writeText(cmd).then(() => {
        showToast("✓ Copied install command!");
      });
    });
  }

  const copyPatchBtn = document.getElementById("btn-copy-patch");
  if (copyPatchBtn) {
    copyPatchBtn.addEventListener("click", () => {
      const text = currentScenario.diff.map(d => d.text).join("\n");
      navigator.clipboard.writeText(text).then(() => {
        showToast("✓ Patch diff copied to clipboard!");
      });
    });
  }
}

function showToast(message) {
  const toast = document.getElementById("toast");
  if (!toast) return;

  const msgSpan = toast.querySelector(".toast-message");
  if (msgSpan) msgSpan.textContent = message;

  toast.classList.add("show");
  setTimeout(() => {
    toast.classList.remove("show");
  }, 3200);
}

// --- Mobile Navigation ---
function initMobileMenu() {
  const btn = document.getElementById("mobile-menu-btn");
  const menu = document.getElementById("mobile-menu");

  if (btn && menu) {
    btn.addEventListener("click", () => {
      menu.classList.toggle("hidden");
    });

    const links = menu.querySelectorAll("a");
    links.forEach(l => {
      l.addEventListener("click", () => {
        menu.classList.add("hidden");
      });
    });
  }
}

// Utility
function escapeHtml(text) {
  if (!text) return "";
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

// ===================================================================
// Dual-Mode Documentation Portal Router & Logic (Raw HTML Mode)
// ===================================================================

function switchPortalView(viewName, targetChapterId, updateHash = true) {
  const showcaseView = document.getElementById("view-showcase");
  const docsView = document.getElementById("view-docs");
  const btnShowcase = document.getElementById("view-btn-showcase");
  const btnDocs = document.getElementById("view-btn-docs");
  const mobileBtnShowcase = document.getElementById("mobile-view-btn-showcase");
  const mobileBtnDocs = document.getElementById("mobile-view-btn-docs");

  if (!showcaseView || !docsView) return;

  if (viewName === "docs") {
    showcaseView.classList.add("hidden");
    docsView.classList.remove("hidden");

    if (btnShowcase) btnShowcase.classList.remove("active");
    if (btnDocs) btnDocs.classList.add("active");
    if (mobileBtnShowcase) mobileBtnShowcase.classList.remove("active");
    if (mobileBtnDocs) mobileBtnDocs.classList.add("active");

    if (targetChapterId) {
      selectDocChapter(targetChapterId, null, updateHash);
    } else {
      const activeArticle = docsView.querySelector(".docs-article.active");
      selectDocChapter(activeArticle ? activeArticle.id : "doc-getting-started", null, updateHash);
    }
    window.scrollTo({ top: 0, behavior: "smooth" });
  } else {
    // Return to Showcase view
    if (updateHash && window.location.hash.toLowerCase().startsWith("#docs")) {
      history.pushState(null, "", window.location.pathname + window.location.search);
    }
    docsView.classList.add("hidden");
    showcaseView.classList.remove("hidden");

    if (btnShowcase) btnShowcase.classList.add("active");
    if (btnDocs) btnDocs.classList.remove("active");
    if (mobileBtnShowcase) mobileBtnShowcase.classList.add("active");
    if (mobileBtnDocs) mobileBtnDocs.classList.remove("active");
  }

  if (window.lucide && typeof window.lucide.createIcons === "function") {
    window.lucide.createIcons();
  }
}

function selectDocChapter(chapterId, event, updateHash = true) {
  if (event) event.preventDefault();

  const docsView = document.getElementById("view-docs");
  if (docsView && docsView.classList.contains("hidden")) {
    switchPortalView("docs", chapterId, updateHash);
    return;
  }

  // Deactivate all articles
  const articles = document.querySelectorAll(".docs-article");
  articles.forEach((art) => art.classList.remove("active"));

  // Activate target article
  const target = document.getElementById(chapterId);
  if (target) {
    target.classList.add("active");
  }

  // Update sidebar navigation links
  const links = document.querySelectorAll(".docs-sidebar-link");
  links.forEach((l) => {
    if (l.getAttribute("data-chapter") === chapterId) {
      l.classList.add("active");
    } else {
      l.classList.remove("active");
    }
  });

  // Update URL hash
  const hashAlias = chapterId.replace("doc-", "docs-");
  if (window.location.hash !== "#" + hashAlias) {
    if (updateHash) {
      history.pushState(null, "", "#" + hashAlias);
    } else {
      history.replaceState(null, "", "#" + hashAlias);
    }
  }

  // Smooth scroll to top of documentation article canvas
  const mainCanvas = document.querySelector("#view-docs main");
  if (mainCanvas) {
    const yOffset = -90;
    const y = mainCanvas.getBoundingClientRect().top + window.pageYOffset + yOffset;
    window.scrollTo({ top: Math.max(0, y), behavior: "smooth" });
  }

  if (window.lucide && typeof window.lucide.createIcons === "function") {
    window.lucide.createIcons();
  }
}

function initDocumentationPortal() {
  const filterInput = document.getElementById("docs-topic-filter");
  const clearBtn = document.getElementById("docs-filter-clear");
  const sidebarLinks = document.querySelectorAll(".docs-sidebar-link");

  if (filterInput) {
    filterInput.addEventListener("input", (e) => {
      const q = e.target.value.toLowerCase().trim();
      if (clearBtn) {
        clearBtn.classList.toggle("hidden", q.length === 0);
      }

      sidebarLinks.forEach((link) => {
        const text = link.textContent.toLowerCase();
        const chapterId = link.getAttribute("data-chapter") || "";
        const article = document.getElementById(chapterId);
        const articleText = article ? article.textContent.toLowerCase() : "";

        if (!q || text.includes(q) || articleText.includes(q)) {
          link.style.display = "flex";
        } else {
          link.style.display = "none";
        }
      });
    });

    if (clearBtn) {
      clearBtn.addEventListener("click", () => {
        filterInput.value = "";
        clearBtn.classList.add("hidden");
        sidebarLinks.forEach((link) => (link.style.display = "flex"));
        filterInput.focus();
      });
    }
  }
}

function handleInitialRoute() {
  const hash = window.location.hash.toLowerCase();
  if (hash.startsWith("#docs")) {
    let chapterId = "doc-getting-started";
    if (hash.includes("layout") || hash.includes("workspace") || hash.includes("structure")) {
      chapterId = "doc-workspace-layout";
    } else if (hash === "#docs-cli" || hash === "#docs/cli" || hash.includes("cli")) {
      chapterId = "doc-cli-reference";
    } else if (hash.includes("subsystem") || hash.includes("arch")) {
      chapterId = "doc-subsystems";
    } else if (hash.includes("workflow") || hash.includes("fsm") || hash.includes("state")) {
      chapterId = "doc-workflows";
    } else if (hash.includes("config") || hash.includes("provider") || hash.includes("mcp")) {
      chapterId = "doc-configuration";
    } else if (hash.includes("verify") || hash.includes("verification") || hash.includes("check") || hash.includes("gate")) {
      chapterId = "doc-verification";
    } else if (hash.includes("getting-started") || hash.includes("quickstart")) {
      chapterId = "doc-getting-started";
    }
    switchPortalView("docs", chapterId, false);
  } else {
    switchPortalView("showcase", null, false);
  }
}

// Global click handler for seamless view switching on anchor links
document.addEventListener("click", (e) => {
  const link = e.target.closest("a");
  if (!link) return;
  const href = link.getAttribute("href");
  if (!href || !href.startsWith("#")) return;

  if (href.startsWith("#docs")) {
    // Handled by hash routing or selectDocChapter
  } else if (href !== "#") {
    const showcaseView = document.getElementById("view-showcase");
    if (showcaseView && showcaseView.classList.contains("hidden")) {
      switchPortalView("showcase", null, false);
      const targetElem = document.querySelector(href);
      if (targetElem) {
        setTimeout(() => {
          targetElem.scrollIntoView({ behavior: "smooth" });
        }, 60);
      }
    }
  }
});

function copyCode(btn) {
  if (!btn) return;
  const container = btn.closest(".docs-code-container");
  if (!container) return;
  const pre = container.querySelector("pre");
  if (!pre) return;

  const textToCopy = pre.innerText || pre.textContent;
  navigator.clipboard.writeText(textToCopy.trim()).then(() => {
    const originalHtml = btn.innerHTML;
    btn.innerHTML = '<i data-lucide="check" class="w-3 h-3 text-emerald-400"></i> Copied!';
    if (window.lucide && typeof window.lucide.createIcons === "function") {
      window.lucide.createIcons();
    }
    showToast("✓ Command syntax copied to clipboard!");
    setTimeout(() => {
      btn.innerHTML = originalHtml;
      if (window.lucide && typeof window.lucide.createIcons === "function") {
        window.lucide.createIcons();
      }
    }, 2000);
  });
}

// Bind to window for HTML inline handlers
window.switchPortalView = switchPortalView;
window.selectDocChapter = selectDocChapter;
window.copyCode = copyCode;

// ===================================================================
// Dual-Theme (Dark / Light Mode) Controller
// ===================================================================

function initTheme() {
  const isDark = document.documentElement.classList.contains("dark");
  updateThemeIcons(isDark ? "dark" : "light");

  // Listen to OS system color-scheme changes if user has no saved preference
  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", (e) => {
    if (!localStorage.getItem("devflow-theme")) {
      applyTheme(e.matches ? "dark" : "light", false);
    }
  });
}

function applyTheme(theme, showToastMsg = true) {
  if (theme === "dark") {
    document.documentElement.classList.add("dark");
    document.documentElement.classList.remove("light");
    if (showToastMsg) localStorage.setItem("devflow-theme", "dark");
    updateThemeIcons("dark");
    if (showToastMsg) showToast("🌙 Switched to Dark Mode");
  } else {
    document.documentElement.classList.remove("dark");
    document.documentElement.classList.add("light");
    if (showToastMsg) localStorage.setItem("devflow-theme", "light");
    updateThemeIcons("light");
    if (showToastMsg) showToast("☀️ Switched to Light Mode");
  }

  // Refresh Lucide icons
  if (window.lucide && typeof window.lucide.createIcons === "function") {
    window.lucide.createIcons();
  }
}

function toggleTheme() {
  const currentIsDark = document.documentElement.classList.contains("dark");
  applyTheme(currentIsDark ? "light" : "dark", true);
}

function updateThemeIcons(theme) {
  const buttons = document.querySelectorAll(".theme-toggle-btn");
  buttons.forEach((btn) => {
    const lightIcon = btn.querySelector(".light-icon");
    const darkIcon = btn.querySelector(".dark-icon");
    if (theme === "light") {
      if (lightIcon) lightIcon.classList.remove("hidden");
      if (darkIcon) darkIcon.classList.add("hidden");
    } else {
      if (lightIcon) lightIcon.classList.add("hidden");
      if (darkIcon) darkIcon.classList.remove("hidden");
    }
  });
}

// Expose theme functions globally
window.toggleTheme = toggleTheme;
window.applyTheme = applyTheme;
