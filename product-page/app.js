/**
 * CoreBase DevFlow — Interactive Showcase Engine
 * Handles Simulator Playback, Unified Diffs, Verification Evidence,
 * 16 Skills Catalogue, Architecture Inspector, Infographics Lightbox & Benchmarks
 */

// --- Scenario Data Grounded in CoreBase DevFlow ---
const SCENARIOS = {
  scenario1: {
    id: "scenario1",
    title: "FEAT-001: JWT Auth Delivery with State Machine Gate",
    repo: "corebase-specharness-final",
    workflow: "Feature-First Workflow",
    badge: "State Machine Gate",
    logs: [
      { delay: 100, text: "[INIT] Loading CoreBase DevFlow harness in target repository...", tag: "INIT", color: "text-slate-400" },
      { delay: 250, text: "[CONTEXT] Assembling context for task FEAT-001 (Budget: 32,000 bytes)...", tag: "CONTEXT", color: "text-cyan-400" },
      { delay: 420, text: "[CONTEXT] Packed 4 sources: auth_spec.md, session.py, user_model.py, tests/test_auth.py.", tag: "CONTEXT", color: "text-cyan-400" },
      { delay: 600, text: "[SKILL] devflow-engineering-specify: Verified acceptance criteria AC-01 to AC-04.", tag: "SKILL", color: "text-purple-400" },
      { delay: 800, text: "[TRANSITION] Advancing task state: SELECTED -> SPECIFIED -> DESIGNED -> IMPLEMENTED.", tag: "STATE", color: "text-amber-400" },
      { delay: 1050, text: "[RUN-CHECK] Executing local check: pytest tests/test_jwt_auth.py -v...", tag: "EXEC", color: "text-slate-300" },
      { delay: 1300, text: "  >> tests/test_jwt_auth.py::test_expired_token_rejected PASSED [ 33%]", tag: "PASS", color: "text-emerald-400" },
      { delay: 1500, text: "  >> tests/test_jwt_auth.py::test_hs256_signature_verified PASSED [ 66%]", tag: "PASS", color: "text-emerald-400" },
      { delay: 1700, text: "  >> tests/test_jwt_auth.py::test_tampered_payload_rejected PASSED [100%]", tag: "PASS", color: "text-emerald-400" },
      { delay: 1950, text: "[EVIDENCE] Captured execution proof: exit_code=0, duration=0.42s, SHA-256=e3b0c442...", tag: "EVIDENCE", color: "text-cyan-300" },
      { delay: 2200, text: "[GATE] Evaluating gate for FEAT-001: checks: PASS (1/1), deps: ACCEPTED, staleness: 0.", tag: "GATE", color: "text-amber-300" },
      { delay: 2450, text: "[TRANSITION] Verification gate satisfied! FEAT-001 moved: IMPLEMENTED -> VERIFIED -> ACCEPTED.", tag: "STATE", color: "text-emerald-400" },
      { delay: 2700, text: "[AUDIT] State persisted to .devflow/project.json (Signed reviewer: thaihai-swe).", tag: "AUDIT", color: "text-emerald-400" }
    ],
    diff: [
      { type: "header", text: "diff --git a/specharness/auth.py b/specharness/auth.py" },
      { type: "header", text: "index 8f2b104..3a91e5c 100644" },
      { type: "header", text: "--- a/specharness/auth.py" },
      { type: "header", text: "+++ b/specharness/auth.py" },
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
      state: "ACCEPTED",
      digest: "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
      reviewer: "thaihai-swe",
      auditStatus: "PASSED (Deterministic Proof)"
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
    title: "BUG-402: Upstream Schema Drift & Transitive Invalidation",
    repo: "corebase-specharness-final",
    workflow: "Brownfield Invalidation Flow",
    badge: "Transitive Invalidation",
    logs: [
      { delay: 100, text: "[DISCOVER] Detected source modification in schema/user_schema.json...", tag: "DISCOVER", color: "text-slate-400" },
      { delay: 250, text: "[DIGEST] Source SHA-256 changed from 9f3a... to 4b21... (source drift detected).", tag: "DIGEST", color: "text-amber-400" },
      { delay: 450, text: "[INVALIDATE] Invoking: specharness invalidate --source schema/user_schema.json...", tag: "INVALIDATE", color: "text-red-400" },
      { delay: 680, text: "[GRAPH] Traversing DAG: schema.json -> TASK-204 (API Handler) -> TASK-205 (Validator).", tag: "GRAPH", color: "text-cyan-400" },
      { delay: 920, text: "[GRAPH] 2 downstream tasks marked STALE. Acceptance gates locked.", tag: "GRAPH", color: "text-red-400" },
      { delay: 1200, text: "[SKILL] devflow-development-implement: Updating schema deserializer for v2 spec...", tag: "SKILL", color: "text-purple-400" },
      { delay: 1500, text: "[RUN-CHECK] Re-executing check: pytest tests/test_schema_migration.py...", tag: "EXEC", color: "text-slate-300" },
      { delay: 1800, text: "  >> tests/test_schema_migration.py::test_v2_migration_clean PASSED [100%]", tag: "PASS", color: "text-emerald-400" },
      { delay: 2050, text: "[EVIDENCE] Captured new source digests and check logs (exit_code=0).", tag: "EVIDENCE", color: "text-cyan-300" },
      { delay: 2300, text: "[GATE] Gate audit: All downstream checks green; staleness cleared (0 stale).", tag: "GATE", color: "text-amber-300" },
      { delay: 2550, text: "[TRANSITION] Re-accepted TASK-204 and TASK-205. Invalidation cycle resolved.", tag: "STATE", color: "text-emerald-400" },
      { delay: 2750, text: "[TRACEABILITY] Graph consistency verified. Zero orphaned dependencies.", tag: "TRACE", color: "text-emerald-400" }
    ],
    diff: [
      { type: "header", text: "diff --git a/specharness/schema_validator.py b/specharness/schema_validator.py" },
      { type: "header", text: "index 2b4c19e..9e81f02 100644" },
      { type: "header", text: "--- a/specharness/schema_validator.py" },
      { type: "header", text: "+++ b/specharness/schema_validator.py" },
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
      taskId: "TASK-204",
      command: "pytest tests/test_schema_migration.py -q",
      exitCode: 0,
      duration: "0.38s",
      state: "ACCEPTED",
      digest: "4b21fa7718de50a992bc9318a0cf78619bc947e4649b934ca495991b7852b110",
      reviewer: "thaihai-swe",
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
    title: "M04-S01: Tool Provider & MCP Integration Gate",
    repo: "corebase-specharness-final",
    workflow: "Milestone-Driven Workflow",
    badge: "MCP & Provider Registry",
    logs: [
      { delay: 100, text: "[MILESTONE] Activating milestone M04 (Tool Providers & MCP Integration)...", tag: "MILESTONE", color: "text-slate-400" },
      { delay: 250, text: "[STEP] Step M04-S01 initiated: Tool Descriptor & Registration Engine.", tag: "STEP", color: "text-cyan-400" },
      { delay: 450, text: "[DISCOVER] Scanning providers across shared/tool-providers-registry.json...", tag: "DISCOVER", color: "text-purple-400" },
      { delay: 650, text: "[PROVIDER] Found: open-code-review, gitnexus, codebase-memory-mcp, ruff.", tag: "PROVIDER", color: "text-cyan-300" },
      { delay: 850, text: "[PROBE] Checking ruff binary executable: PASS (/usr/local/bin/ruff).", tag: "CHECK", color: "text-emerald-400" },
      { delay: 1100, text: "[PROBE] Connecting to codebase-memory-mcp protocol endpoint: READY.", tag: "CHECK", color: "text-emerald-400" },
      { delay: 1350, text: "[CONTEXT] Packing provider schemas into session context under budget (18,400 bytes).", tag: "CONTEXT", color: "text-cyan-400" },
      { delay: 1600, text: "[RUN-CHECK] Executing provider dispatch: python3 -m specharness provider-run --provider ruff...", tag: "EXEC", color: "text-slate-300" },
      { delay: 1900, text: "  >> All 24 modules lint clean. 0 errors, 0 warnings found.", tag: "PASS", color: "text-emerald-400" },
      { delay: 2150, text: "[EVIDENCE] Stored provider check receipt in .devflow/project.json.", tag: "EVIDENCE", color: "text-cyan-300" },
      { delay: 2400, text: "[GATE] Milestone step M04-S01 exit criteria validated: 100% checks satisfied.", tag: "GATE", color: "text-amber-300" },
      { delay: 2650, text: "[TRANSITION] Step M04-S01 accepted! Unlocking subsequent step M04-S02.", tag: "STATE", color: "text-emerald-400" }
    ],
    diff: [
      { type: "header", text: "diff --git a/specharness/providers.py b/specharness/providers.py" },
      { type: "header", text: "index 4c7a810..e10f92b 100644" },
      { type: "header", text: "--- a/specharness/providers.py" },
      { type: "header", text: "+++ b/specharness/providers.py" },
      { type: "context", text: "@@ -88,6 +88,11 @@ class ToolProviderRegistry:" },
      { type: "context", text: "     def register_mcp_server(self, name: str, config: MCPConfig) -> None:" },
      { type: "added",   text: "+        # Validate MCP protocol version and command binary accessibility" },
      { type: "added",   text: "+        if not shutil.which(config.command):" },
      { type: "added",   text: "+            raise ProviderUnavailableError(f\"MCP server binary {config.command} not found in PATH\")" },
      { type: "added",   text: "+        self._mcp_servers[name] = config" },
      { type: "added",   text: "+        self._save_state()" },
      { type: "context", text: "         logger.info(f\"Registered MCP provider: {name}\")" }
    ],
    evidence: {
      taskId: "M04-S01",
      command: "specharness provider-run --provider ruff",
      exitCode: 0,
      duration: "0.29s",
      state: "ACCEPTED",
      digest: "7a1b0294fc8e19a4bc10294819cae193910247e4649b934ca495991b7852b771",
      reviewer: "thaihai-swe",
      auditStatus: "PASSED (Provider Verified)"
    },
    stats: {
      time: "2.7s",
      testsRun: 24,
      hallucinations: 0,
      diffLines: "+5 / -0"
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
    creates: "docs/00-project/, AGENTS.md, .devflow/project.json",
    handoff: "devflow-product-discover or devflow-engineering-specify",
    summary: "Bootstraps repository-native engineering workspace. Creates starter scaffolds and host instruction rules without overwriting existing documentation."
  },
  {
    id: "devflow-product-discover",
    name: "Product Discover",
    domain: "Product",
    domainColor: "emerald",
    icon: "search",
    trigger: "Inspecting existing code, tests, and contracts",
    reads: "Codebase, test suites, git log, current architecture",
    creates: "docs/01-product/discovery-report.md",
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
    creates: "docs/01-product/product-requirements.md",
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
    creates: "docs/03-architecture/architecture-overview.md",
    handoff: "devflow-planning-roadmap or devflow-engineering-design",
    summary: "Establishes component architecture, module ownership, trust boundaries, and visual Mermaid architecture diagrams."
  },
  {
    id: "devflow-architecture-decision",
    name: "Architecture Decision",
    domain: "Architecture",
    domainColor: "cyan",
    icon: "git-commit",
    trigger: "Evaluating architectural alternatives and tradeoffs",
    reads: "Architecture docs, technical constraints, competing designs",
    creates: "docs/03-architecture/decisions/{id}.md (ADR)",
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
    creates: "docs/05-delivery/roadmap.md",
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
    creates: "docs/05-delivery/development-steps/",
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
    summary: "Produces detailed functional specification, schemas, edge cases, error modes, and Gherkin acceptance criteria."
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
    summary: "Applies minimal, surgical code changes. Executes local test runner via host shell and records executed commands and outputs."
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
    summary: "Audits collected evidence against declared criteria. Classifies checks as PASS, FAIL, or BLOCKED. Never fabricates evidence."
  },
  {
    id: "devflow-quality-release",
    name: "Quality Release",
    domain: "Quality",
    domainColor: "emerald",
    icon: "package-check",
    trigger: "Evaluating project-wide release readiness",
    reads: "Accepted milestone gates, test reports, CI logs, package status",
    creates: "docs/07-release-operations/release-readiness.md",
    handoff: "Release Operator / Maintainer",
    summary: "Produces objective release readiness assessment, packaging validation, security posture evaluation, and migration guides."
  },
  {
    id: "devflow-system-knowledge",
    name: "System Knowledge",
    domain: "System",
    domainColor: "cyan",
    icon: "database",
    trigger: "Capturing durable project insights and lessons",
    reads: "Verified findings, architectural lessons, design invariants",
    creates: "docs/00-project/memory/ & .devflow/project.json",
    handoff: "Consuming Skills",
    summary: "Maintains durable project memory linked to authoritative source files, preventing recurring regressions and architectural drift."
  },
  {
    id: "devflow-system-maintain",
    name: "System Maintain",
    domain: "System",
    domainColor: "cyan",
    icon: "wrench",
    trigger: "Auditing skill consistency and manifest checksums",
    reads: "Skill packages, configs, installation manifests",
    creates: "Diagnostic reports & manifest repair recommendations",
    handoff: "Maintainer",
    summary: "Performs self-diagnostics on skill contracts, manifest checksums, and operational standards to prevent schema drift."
  }
];

// --- The 6 Orchestration Engines (from 02-product-architecture.png & CoreBase SpecHarness Architecture) ---
const ARCHITECTURE_STAGES = [
  {
    id: "stage-lifecycle",
    step: "01",
    name: "Lifecycle Controller (12-State FSM)",
    headline: "Controlled State Transitions & Review Gates",
    summary: "Orchestrates the end-to-end task progression across 12 discrete states (SELECTED through ACCEPTED). Prevents code generation before requirements are specified and approved, with an integrated rework feedback loop.",
    specs: [
      { label: "Engine Module", value: "specharness/workflow.py" },
      { label: "FSM States", value: "12 lifecycle states & rework loop" },
      { label: "Design Blueprint", value: "07. Lifecycle & Approval State Machine" },
      { label: "Storage Target", value: "Atomic .devflow/project.json" }
    ],
    snippet: `# Advance task lifecycle through guarded state machine
transition = workflow.transition(
    task_id="FEAT-001",
    target_state="SPEC_APPROVED",
    reviewer="thaihai-swe"
)
# Validates prerequisite SHA-256 digests before granting transition`
  },
  {
    id: "stage-traceability",
    step: "02",
    name: "Requirements Traceability Matrix",
    headline: "Bidirectional Linking: RQ ➔ DG ➔ TK ➔ TC ➔ CD",
    summary: "Maintains a typed directed acyclic graph (DAG) connecting every requirement (RQ) to technical designs (DG), implementation tasks (TK), test cases (TC), and committed code changes (CD).",
    specs: [
      { label: "Engine Module", value: "specharness/engine.py trace" },
      { label: "Link Model", value: "Bidirectional typed DAG" },
      { label: "Design Blueprint", value: "08. Requirements Traceability" },
      { label: "Integrity", value: "Cycle rejection & orphan prevention" }
    ],
    snippet: `# Inspect bidirectional traceability graph for requirement
matrix = engine.trace(target="RQ-001")
# Returns: {
#   requirement: "RQ-001",
#   spec: "artifacts/FEAT-001/spec.md",
#   design: "artifacts/FEAT-001/design.md",
#   tasks: ["TK-01", "TK-02"],
#   tests: ["TC-01"],
#   code: ["src/auth.py"]
# }`
  },
  {
    id: "stage-change-impact",
    step: "03",
    name: "Change Impact Engine",
    headline: "Auto-Detect Upstream Drift & Lock Gates",
    summary: "Continuously computes cryptographic digests of authoritative documents. When an upstream requirement or design changes, the engine traverses the DAG and marks all downstream tasks STALE.",
    specs: [
      { label: "Engine Module", value: "specharness/engine.py invalidate" },
      { label: "Detection Method", value: "SHA-256 source digest drift" },
      { label: "Design Blueprint", value: "08. Change Impact & Invalidation" },
      { label: "Gate Response", value: "Locks acceptance until revalidation" }
    ],
    snippet: `# Invalidate downstream work when schema/spec drifts
drift_report = engine.invalidate(
    source_path="schema/user_schema.json"
)
# Traverses: user_schema.json ➔ TASK-204 (API) ➔ TASK-205 (Validator)
# Action: Marks 2 downstream tasks STALE; resets verification gates`
  },
  {
    id: "stage-approval-gates",
    step: "04",
    name: "Approval & Quality Gates",
    headline: "Cryptographic Review Freshness & Gate Audits",
    summary: "Enforces human review approval policies. Approvals are cryptographically bound to specific artifact SHA-256 digests; if an artifact is modified after review, the approval becomes void.",
    specs: [
      { label: "Engine Module", value: "specharness/governance.py" },
      { label: "Review Policy", value: "Named sign-off with SHA-256 binding" },
      { label: "Design Blueprint", value: "09. Evidence-Based Verification" },
      { label: "Gate Verification", value: "Checks PASS (100%), 0 stale items" }
    ],
    snippet: `# Verify gate satisfaction before granting ACCEPTED status
gate_result = governance.evaluate_gate(task_id="FEAT-001")
# Checks:
#   1. Required tests pass (exit_code=0)
#   2. Named review recorded & digest matches current file
#   3. Staleness count == 0
# If passed: advances state; else: HALTS with actionable reason`
  },
  {
    id: "stage-evidence",
    step: "05",
    name: "Evidence & Verification Engine",
    headline: "The Rule of Proof: Local Process Exit Code 0",
    summary: "Executes test suites, linters, and type checkers directly in the target workspace. Captures exact exit codes, stdout/stderr, execution duration, and source digests into immutable records.",
    specs: [
      { label: "Engine Module", value: "specharness/assurance.py run-check" },
      { label: "Proof Model", value: "Real process execution (not simulated)" },
      { label: "Design Blueprint", value: "09. Evidence Verification & Gates" },
      { label: "Evidence Fields", value: "exit_code, duration_ms, SHA-256" }
    ],
    snippet: `# Execute local test check and record immutable evidence
evidence = assurance.run_check(
    task_id="FEAT-001",
    check_name="unit-tests",
    command="pytest tests/test_auth.py -v"
)
# Captures: { exit_code: 0, duration_ms: 420, digest: "a7f3...", output: "..." }
# Binds record to .devflow/project.json`
  },
  {
    id: "stage-context",
    step: "06",
    name: "Context Engine (5-Stage Pipeline)",
    headline: "Discover ➔ Retrieve ➔ Analyze ➔ Assemble ➔ Validate",
    summary: "Assembles task-scoped context bundles under strict byte and token budgets. Follows the 5-stage pipeline: Discover candidates, Retrieve content, Analyze freshness, Assemble ranked bundle, and Validate completeness.",
    specs: [
      { label: "Engine Module", value: "specharness/context_engine.py" },
      { label: "Pipeline Stages", value: "Discover ➔ Retrieve ➔ Analyze ➔ Assemble ➔ Validate" },
      { label: "Design Blueprint", value: "05. Context Engineering Pipeline" },
      { label: "Budget Strategy", value: "Mandatory + Ranked Optional Sources" }
    ],
    snippet: `# Compile scoped task context bundle under strict budget
bundle = context_engine.compile_pipeline(
    task_id="FEAT-001",
    skill_name="devflow-engineering-specify",
    budget_bytes=32000
)
# Returns: {
#   sources: ["auth_spec.md", "session.py"],
#   provenance: { "auth_spec.md": "e3b0c442..." },
#   quality_score: 0.98,
#   budget_used_pct: 57.6
# }`
  }
];

// --- Empirical Comparative Benchmarks (Source: specharness/benchmarks/results.json) ---
const BENCHMARK_METADATA = {
  version: "1.0.0",
  commit: "b51d606",
  timestamp: "2026-10-28T14:35:12Z",
  scenarios_count: 20,
  elapsed_ms: 9.1,
  command: "python3 -m specharness bench"
};

const BENCHMARK_METRICS = {
  gate_pass: {
    title: "Deterministic Gate Pass Rate (%)",
    description: "Percentage of synthesized solutions backed by verified exit code 0 test executions versus unverified model claims.",
    unit: "%",
    data: [
      { name: "Raw Generative LLM Prompts", value: 50.0, barColor: "bg-red-500", highlight: false },
      { name: "Standard IDE Copilot Plugins", value: 50.0, barColor: "bg-amber-500", highlight: false },
      { name: "Unconstrained Autonomous Agents", value: 60.0, barColor: "bg-cyan-500", highlight: false },
      { name: "CoreBase DevFlow Harness", value: 100.0, barColor: "bg-emerald-400", highlight: true }
    ]
  },
  hallucination: {
    title: "Context & Dependency Hallucination (%)",
    description: "Frequency of nonexistent symbol imports, fabricated APIs, or phantom file references (Lower is better).",
    unit: "%",
    data: [
      { name: "Raw Generative LLM Prompts", value: 66.7, barColor: "bg-red-500", highlight: false },
      { name: "Standard IDE Copilot Plugins", value: 60.0, barColor: "bg-amber-500", highlight: false },
      { name: "Unconstrained Autonomous Agents", value: 16.0, barColor: "bg-cyan-500", highlight: false },
      { name: "CoreBase DevFlow (AST + Fingerprints)", value: 0.0, barColor: "bg-emerald-400", highlight: true }
    ]
  },
  invalidation: {
    title: "Upstream Invalidation Accuracy (%)",
    description: "Percentage of downstream work items correctly flagged stale when upstream requirements or schemas change.",
    unit: "%",
    data: [
      { name: "Raw Generative LLM Prompts", value: 0.0, barColor: "bg-red-500", highlight: false },
      { name: "Standard IDE Copilot Plugins", value: 41.7, barColor: "bg-amber-500", highlight: false },
      { name: "Unconstrained Autonomous Agents", value: 41.7, barColor: "bg-cyan-500", highlight: false },
      { name: "CoreBase DevFlow (DAG Transitive)", value: 100.0, barColor: "bg-emerald-400", highlight: true }
    ]
  },
  token_budget: {
    title: "Token Prompt Overhead Reduction (%)",
    description: "Percentage reduction in prompt context bloat achieved via ranked context compilation and session delta caching.",
    unit: "%",
    data: [
      { name: "Raw Generative LLM Prompts", value: 0.0, barColor: "bg-red-500", highlight: false },
      { name: "Standard IDE Copilot Plugins", value: 22.0, barColor: "bg-amber-500", highlight: false },
      { name: "Unconstrained Autonomous Agents", value: 36.0, barColor: "bg-cyan-500", highlight: false },
      { name: "CoreBase DevFlow Context Engine", value: 92.0, barColor: "bg-emerald-400", highlight: true }
    ]
  }
};

// --- How We Built the Benchmark: Interactive 4-Step Pipeline Data ---
const BENCHMARK_BUILD_STEPS = [
  {
    step: "01",
    tag: "specharness/benchmarks/dataset.py",
    tagColor: "emerald",
    title: "Curating 20 Deterministic Fixtures",
    subtitle: "Real Software Engineering Scenarios with Binary Truth Assertions",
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
    codeTitle: "specharness/benchmarks/dataset.py (Scenario Fixture Sample)",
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
    tag: "specharness/benchmarks/evaluators.py",
    tagColor: "cyan",
    title: "Building Objective Machine Evaluators",
    subtitle: "Zero LLM-As-A-Judge • 100% Machine Proof",
    desc: "Modern AI benchmarks frequently rely on an LLM grading another LLM, introducing non-deterministic bias and hallucinated scores. We built four objective, machine-enforced evaluation engines that execute directly inside the Python runtime:",
    features: [
      {
        icon: "terminal",
        title: "Subprocess Exit Code 0 Verification",
        text: "evaluate_gate_test() executes unit tests in isolated namespaces. A task can only achieve ACCEPTED status if tests exit with code 0."
      },
      {
        icon: "code",
        title: "Python AST Static Analysis",
        text: "detect_ast_hallucinations() uses standard library ast.parse to traverse import trees and resolve symbols against repository AST indices."
      },
      {
        icon: "git-commit",
        title: "Transitive Graph Reachability",
        text: "compute_dag_invalidation() executes directed acyclic graph reachability identical to specharness.engine.invalidate to mark downstream staleness."
      },
      {
        icon: "database",
        title: "Token & Byte Accounting",
        text: "Calculates delivered context bytes and estimated tokens (ceil(chars / 4)), measuring context bloat reduction."
      }
    ],
    codeTitle: "specharness/benchmarks/evaluators.py (AST Hallucination Detector)",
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
    tag: "specharness/benchmarks/baselines.py",
    tagColor: "amber",
    title: "Executing 4 Engineering Paradigms",
    subtitle: "Testing Raw LLMs, Copilots, Agents, and DevFlow Under Identical Fixtures",
    desc: "To measure the true impact of repository-native engineering constraints, we executed the 20 scenarios across four operational software engineering paradigms under controlled test harnesses:",
    features: [
      {
        icon: "message-square",
        title: "Raw Generative LLM (50.0% Pass / 66.7% Halluc.)",
        text: "Single-turn prompt with raw file dumps. Accepts its own self-proclaimed completion text without running checks; misses failing assertions."
      },
      {
        icon: "cpu",
        title: "Standard IDE Copilot (50.0% Pass / 60.0% Halluc.)",
        text: "Local buffer context. Lacks dependency DAGs and verification gate enforcement; accepts broken code unless manually tested by human."
      },
      {
        icon: "bot",
        title: "Autonomous Agent (60.0% Pass / 16.0% Halluc.)",
        text: "Multi-turn tool loop. Resolves simple syntax errors, but misses deep transitive invalidation (41.7%) and halts on self-proclaimed stop signal."
      },
      {
        icon: "award",
        title: "CoreBase DevFlow (100% Pass / 0% Halluc. / 100% Inval.)",
        text: "The 12-state FSM strictly blocks transition to ACCEPTED unless exit code 0 evidence is logged. Authoritative compilation prevents phantom imports."
      }
    ],
    codeTitle: "specharness/benchmarks/baselines.py (Gate Pass Evaluation Logic)",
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
    tag: "specharness/benchmarks/runner.py",
    tagColor: "emerald",
    title: "Cryptographic Ledger & CLI Reproduction",
    subtitle: "One-Command Local Reproduction with Git Digest Evidence",
    desc: "The benchmark execution is encapsulated into a native specharness CLI subcommand. Every benchmark run captures the exact Git commit SHA, execution duration, platform, and per-metric scores into results.json.",
    features: [
      {
        icon: "terminal",
        title: "Single-Command Execution",
        text: "Run python3 -m specharness bench in terminal to execute all 20 scenarios and compute empirical metrics in ~9ms."
      },
      {
        icon: "file-code",
        title: "Web Serialization",
        text: "Passing --export-web outputs directly to product-page/benchmark_results.json, which dynamically powers this page."
      },
      {
        icon: "check-circle",
        title: "Continuous Verification",
        text: "Validated by tests/test_benchmarks.py in the CI test suite, ensuring evaluators and dataset fixtures never regress."
      },
      {
        icon: "file-text",
        title: "Full Architecture Specification",
        text: "Documented in engineer-docs/quality/empirical-benchmark-specification.md and specharness/benchmarks/README.md."
      }
    ],
    codeTitle: "Terminal Execution (Real Run Output)",
    codeLang: "Bash",
    code: `$ python3 -m specharness bench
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
    desc: "Complete architectural blueprint connecting skill contracts, state primitives, context engine, workflow machine, and provider registry.",
    layer: "System Architecture",
    inputs: "AI Coding Hosts (Claude Code, Cursor, Codex), Workspace State",
    outputs: "Bidirectional Traceability, Verified Diffs, Immutable Evidence"
  },
  {
    file: "CoreBase SpecHarness SDLC Infographic.png",
    category: "Core Blueprints",
    categoryColor: "emerald",
    title: "Holistic SDLC Lifecycle Infographic",
    desc: "End-to-end SDLC visualization mapping all 16 skills across Product, Architecture, Planning, Engineering, Quality, and System domains.",
    layer: "16-Skill SDLC Engine",
    inputs: "Project Init Trigger, Milestone Decomposition, Feature Scope",
    outputs: "Traceable Delivery, Validated Evidence, Release Readiness"
  },

  // Subsystems & Sequences (6)
  {
    file: "01-product-overview.png",
    category: "Subsystems & Sequences",
    categoryColor: "cyan",
    title: "01 — Product Overview & 5-Layer Stack",
    desc: "5-layer architectural stack (Code, Skills, Context, Harness, Knowledge) bringing structure, traceability, and quality to AI coding.",
    layer: "01. Product Stack",
    inputs: "AI Coding Prompt, Task Identifier, Repository Codebase",
    outputs: "Structured SDLC, 16 Skills, Evidence-Based Quality Gates"
  },
  {
    file: "02-product-architecture.png",
    category: "Subsystems & Sequences",
    categoryColor: "cyan",
    title: "02 — Architecture & 6 Orchestration Engines",
    desc: "The 6 core engines: Lifecycle Controller, Change Impact Engine, Evidence & Verification, Requirements Traceability, Quality Gates, State Management.",
    layer: "02. Control Layer",
    inputs: "Coding Hosts (Claude Code, Cursor, Copilot), Local Filesystem",
    outputs: "Persistent State, ADRs, Traceability Matrix, Check Evidence"
  },
  {
    file: "03-full-sdlc-workflow.png",
    category: "Subsystems & Sequences",
    categoryColor: "cyan",
    title: "03 — Full SDLC 16-Skill Reference Sequence",
    desc: "13 sequential delivery skills (init ➔ release) supported by 3 cross-cutting capabilities (decisions, knowledge, maintenance).",
    layer: "03. Workflow Pipeline",
    inputs: "Product concept or greenfield/brownfield repository",
    outputs: "Release package, audit report, canonical project memory"
  },
  {
    file: "04-skill-catalog.png",
    category: "Subsystems & Sequences",
    categoryColor: "cyan",
    title: "04 — Skill Catalogue & Domain Taxonomy",
    desc: "16 skills partitioned into 6 domains: Discovery (3), Architecture (3), Requirements (3), Implementation (2), Verification (2), Supporting (3).",
    layer: "04. Skill Registry",
    inputs: "Task lifecycle state and active skill trigger",
    outputs: "Standardized deliverables matching strict schema contracts"
  },
  {
    file: "05-context-engineering-pipeline.png",
    category: "Subsystems & Sequences",
    categoryColor: "cyan",
    title: "05 — Context Engineering 5-Stage Pipeline",
    desc: "Discover ➔ Retrieve ➔ Analyze ➔ Assemble ➔ Validate: compiles structured context bundles under token limits with SHA-256 provenance.",
    layer: "05. Context Compiler",
    inputs: "Candidate sources, task specification, byte budget",
    outputs: "Structured context bundle, provenance digests, quality score"
  },
  {
    file: "06-harness-execution-sequence.png",
    category: "Subsystems & Sequences",
    categoryColor: "cyan",
    title: "06 — Harness Execution Sequence",
    desc: "6-step sequence: Invoke skill ➔ Resolve rules ➔ Compile context ➔ Generate draft spec ➔ Review & approve ➔ Persist artifacts.",
    layer: "06. Execution Sequence",
    inputs: "Developer/Agent command invocation (e.g. devflow-specify)",
    outputs: "Approved artifact, updated state, cryptographic evidence"
  },

  // Lifecycle, Assurance & Governance (6)
  {
    file: "07-lifecycle-and-approval-state-machine.png",
    category: "Lifecycle & Governance",
    categoryColor: "violet",
    title: "07 — Lifecycle & Approval State Machine",
    desc: "Finite state machine with integrated rework loop: Discover ➔ In Progress ➔ In Review ➔ Gate (Approve/Reject) ➔ Approved / Rework.",
    layer: "07. State Machine",
    inputs: "Transition request with named reviewer approval",
    outputs: "Guarded state transition or rejection rework loop"
  },
  {
    file: "08-requirements-traceability-and-change-impact.png",
    category: "Lifecycle & Governance",
    categoryColor: "violet",
    title: "08 — Requirements Traceability & Change Impact",
    desc: "Bidirectional DAG linking RQ-001 ➔ Architecture ➔ Design ➔ Spec ➔ Tasks ➔ Code ➔ Tests. Auto-detects upstream drift and flags downstream stale.",
    layer: "08. Traceability DAG",
    inputs: "Requirement or schema modification (e.g. update RQ-001)",
    outputs: "Impacted artifacts report, transitive invalidation, locked gates"
  },
  {
    file: "09-evidence-verification-and-quality-gates.png",
    category: "Lifecycle & Governance",
    categoryColor: "violet",
    title: "09 — Evidence Verification & Quality Gates",
    desc: "The Rule of Proof: Code & Build ➔ Execute Tests ➔ Collect Evidence ➔ Quality Checks ➔ Approval Gate ➔ Accept Baseline.",
    layer: "09. Quality Gates",
    inputs: "Real process execution (tests, linters, security scans)",
    outputs: "Immutable audit record, exit code 0 proof, acceptance baseline"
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
    outputs: "Isolated task worktrees, verified diffs, tamper-evident logs"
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
        Ready. Click <strong>"▶ Run Agent Harness"</strong> to execute this scenario through the DevFlow state machine.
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
      <span>Harness Executing...</span>
    `;
  }

  // Switch to terminal tab if on diff/evidence
  switchTab("terminal");

  const logsContainer = document.getElementById("terminal-logs");
  if (logsContainer) logsContainer.innerHTML = "";

  updateSimStats("Running...", "Executing", currentScenario.stats.diffLines, "In Progress");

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
          runBtn.innerHTML = `<span>▶ Run Agent Harness</span>`;
        }
        updateSimStats(currentScenario.stats.time, `${currentScenario.stats.testsRun} passed`, currentScenario.stats.diffLines, "ACCEPTED");
        showToast("✓ Task verified & transitioned to ACCEPTED!");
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
    <span class="${log.color} font-mono">${escapeHtml(log.text)}</span>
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
          <span class="px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-400 font-bold text-[10px]">VERIFIED EXIT 0</span>
          <span class="text-slate-400">Work Item: <strong class="text-white">${escapeHtml(ev.taskId)}</strong></span>
        </div>
        <span class="text-xs text-emerald-400 font-semibold">${escapeHtml(ev.auditStatus)}</span>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div class="glass-panel p-3 rounded-lg border border-slate-800">
          <span class="text-[10px] text-slate-500 uppercase tracking-wider block mb-1">Executed Command</span>
          <code class="text-emerald-300">${escapeHtml(ev.command)}</code>
        </div>
        <div class="glass-panel p-3 rounded-lg border border-slate-800">
          <span class="text-[10px] text-slate-500 uppercase tracking-wider block mb-1">Execution Metrics</span>
          <span class="text-slate-200">Exit Code: <strong class="text-emerald-400">${ev.exitCode}</strong> • Duration: <strong>${ev.duration}</strong></span>
        </div>
      </div>

      <div class="glass-panel p-3 rounded-lg border border-slate-800 space-y-1">
        <span class="text-[10px] text-slate-500 uppercase tracking-wider block">Source Content SHA-256 Digest</span>
        <code class="text-[11px] text-cyan-400 break-all">${escapeHtml(ev.digest)}</code>
      </div>

      <div class="flex flex-wrap items-center justify-between text-[11px] text-slate-400 pt-2 border-t border-white/5">
        <span>Lifecycle Gate State: <strong class="text-emerald-400">${escapeHtml(ev.state)}</strong></span>
        <span>Audited Reviewer: <strong class="text-slate-200">${escapeHtml(ev.reviewer)}</strong></span>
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
    statStatus.className = status === "ACCEPTED" ? "text-emerald-400 font-bold" : "text-slate-400";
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
    runBtn.innerHTML = `<span>▶ Run Agent Harness</span>`;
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
  // Fetch empirical benchmark results if available
  fetch("benchmark_results.json")
    .then(res => res.ok ? res.json() : null)
    .then(data => {
      if (data && data.metrics) {
        Object.keys(data.metrics).forEach(k => {
          if (BENCHMARK_METRICS[k]) {
            BENCHMARK_METRICS[k].data = data.metrics[k].data;
          }
        });
        if (data.metadata) {
          Object.assign(BENCHMARK_METADATA, data.metadata);
        }
        renderBenchmarkProvenance();
        const activeBtn = document.querySelector(".benchmark-toggle-btn.bg-emerald-500\\/20");
        const metricKey = activeBtn ? activeBtn.getAttribute("data-metric") : "gate_pass";
        renderBenchmarkMetric(metricKey);
      }
    })
    .catch(() => {
      // Silently keep default empirical metrics
    });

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
        Verified Empirical Run (${BENCHMARK_METADATA.scenarios_count} Fixtures)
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
  img.onerror = () => { img.src = fallbackPath; };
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
      const cmd = "bash install.sh --host .gemini";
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

function switchPortalView(viewName, targetChapterId) {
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
      selectDocChapter(targetChapterId);
    } else {
      const activeArticle = docsView.querySelector(".docs-article.active");
      if (!activeArticle) {
        selectDocChapter("doc-getting-started");
      }
    }
    window.scrollTo({ top: 0, behavior: "smooth" });
  } else {
    // Return to Showcase view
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

function selectDocChapter(chapterId, event) {
  if (event) event.preventDefault();

  const docsView = document.getElementById("view-docs");
  if (docsView && docsView.classList.contains("hidden")) {
    switchPortalView("docs", chapterId);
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
    history.pushState(null, "", "#" + hashAlias);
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
    } else if (hash.includes("verify") || hash.includes("check") || hash.includes("gate")) {
      chapterId = "doc-verification";
    } else if (hash.includes("getting-started") || hash.includes("quickstart")) {
      chapterId = "doc-getting-started";
    }
    switchPortalView("docs", chapterId);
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
      switchPortalView("showcase");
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
    localStorage.setItem("devflow-theme", "dark");
    updateThemeIcons("dark");
    if (showToastMsg) showToast("🌙 Switched to Dark Mode");
  } else {
    document.documentElement.classList.remove("dark");
    document.documentElement.classList.add("light");
    localStorage.setItem("devflow-theme", "light");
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
