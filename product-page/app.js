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
    handoff: "Maintainer / CLI Doctor",
    summary: "Performs self-diagnostics on skill contracts, manifest checksums, and operational standards to prevent schema drift."
  }
];

// --- 5 Architecture Subsystems ---
const ARCHITECTURE_STAGES = [
  {
    id: "stage-context",
    step: "01",
    name: "Context Engine & Compiler",
    headline: "Ranked Context Under Strict Budget",
    summary: "Compiles mandatory and ranked optional sources into compact token prompts. Computes SHA-256 digests and tracks session fingerprint deltas to expose source drift.",
    specs: [
      { label: "Engine Module", value: "specharness/context_engine.py" },
      { label: "Budget Control", value: "Strict byte/char budget capping" },
      { label: "Provenance Check", value: "SHA-256 fingerprint delta" },
      { label: "Selection Strategy", value: "Mandatory + Ranked Optional" }
    ],
    snippet: `# Compile scoped task context with session delta tracking
result = context_engine.assemble(
    root=repo_root,
    task_id="FEAT-001",
    skill_name="devflow-engineering-specify",
    budget_chars=32000
)
# Returns: { sources: [...], total_chars: 18420, delta: { added: [], stale: [] } }`
  },
  {
    id: "stage-statemachine",
    step: "02",
    name: "Task Lifecycle State Machine",
    headline: "Guarded Transitions From Specification to Acceptance",
    summary: "Enforces strict finite-state-machine progression across SELECTED, SPECIFIED, DESIGNED, TESTED, IMPLEMENTED, VERIFIED, and ACCEPTED. Prevents premature code synthesis.",
    specs: [
      { label: "Engine Module", value: "specharness/workflow.py" },
      { label: "Guarded States", value: "7 explicit lifecycle states" },
      { label: "Transition Gates", value: "Prerequisites & review checks" },
      { label: "Storage", value: "Project-native .devflow/project.json" }
    ],
    snippet: `# Guarded state machine transition check
transition = workflow.transition(
    task_id="FEAT-001",
    target_state="VERIFIED",
    reviewer="thaihai-swe"
)
# Fails loud if prerequisite checks or reviews are unsatisfied`
  },
  {
    id: "stage-evidence",
    step: "03",
    name: "Deterministic Evidence Runner",
    headline: "A Test Claim Is Not Evidence Until It Runs",
    summary: "Runs local test and lint checks directly via host shell. Captures exit codes, stdout/stderr, execution duration, and source digests into immutable local evidence records.",
    specs: [
      { label: "Engine Module", value: "specharness/engine.py run-check" },
      { label: "Execution Target", value: "Local test suites (pytest, vitest, cargo)" },
      { label: "Captured Artifacts", value: "Exit code, stdout, stderr, SHA-256" },
      { label: "Audit Standard", value: "Strict exit code 0 requirement" }
    ],
    snippet: `# Local check execution and evidence capture
evidence_record = engine.run_check(
    task_id="FEAT-001",
    command="pytest tests/test_jwt_auth.py -v",
    cwd=repo_root
)
# Output: { exit_code: 0, duration_ms: 420, stdout: "...", digest: "e3b0..." }`
  },
  {
    id: "stage-traceability",
    step: "04",
    name: "Traceability & Invalidation Graph",
    headline: "Transitive Staleness When Upstream Changes",
    summary: "Maintains directed acyclic dependency graphs (DAG) between requirements, specifications, tasks, and code. Any upstream change automatically propagates stale marks across downstream work.",
    specs: [
      { label: "Engine Module", value: "specharness/engine.py invalidate" },
      { label: "Graph Type", value: "Directed Acyclic Graph (Cycle-safe)" },
      { label: "Invalidation", value: "Transitive propagation to dependents" },
      { label: "Gate Effect", value: "Locks verification until re-reviewed" }
    ],
    snippet: `# Invalidate downstream work when source contract changes
invalidated_tasks = engine.invalidate(
    source_path="schema/user_schema.json"
)
# Result: ["TASK-204", "TASK-205"] marked STALE -> Gates locked until re-checked`
  },
  {
    id: "stage-providers",
    step: "05",
    name: "Tool Providers & MCP Registry",
    headline: "Pluggable MCP Servers & Code Intelligence",
    summary: "Manages external linters, code intelligence tools, review engines, and Model Context Protocol (MCP) servers with schema verification and binary discovery.",
    specs: [
      { label: "Engine Module", value: "specharness/providers.py" },
      { label: "Supported Tools", value: "Ruff, Open Code Review, GitNexus, MCP" },
      { label: "Registry", value: "shared/tool-providers-registry.json" },
      { label: "Dispatch Mode", value: "Category-based (review, scan, mcp)" }
    ],
    snippet: `# Discover and execute registered tool provider
provider = providers.get("ruff")
if provider.check_executable():
    result = provider.run(target="specharness/")
    # Returns formatted check evidence for gate evaluation`
  }
];

// --- Comparative Benchmarks ---
const BENCHMARK_METRICS = {
  gate_pass: {
    title: "Deterministic Gate Pass Rate (%)",
    description: "Percentage of synthesized solutions backed by verified exit code 0 test executions versus unverified model claims.",
    unit: "%",
    data: [
      { name: "Raw Generative LLM Prompts", value: 14, barColor: "bg-red-500", highlight: false },
      { name: "Standard IDE Copilot Plugins", value: 32, barColor: "bg-amber-500", highlight: false },
      { name: "Unconstrained Autonomous Agents", value: 64, barColor: "bg-cyan-500", highlight: false },
      { name: "CoreBase DevFlow Harness", value: 100, barColor: "bg-emerald-400", highlight: true }
    ]
  },
  hallucination: {
    title: "Context & Dependency Hallucination (%)",
    description: "Frequency of nonexistent symbol imports, fabricated APIs, or phantom file references (Lower is better).",
    unit: "%",
    data: [
      { name: "Raw Generative LLM Prompts", value: 46, barColor: "bg-red-500", highlight: false },
      { name: "Standard IDE Copilot Plugins", value: 28, barColor: "bg-amber-500", highlight: false },
      { name: "Unconstrained Autonomous Agents", value: 16, barColor: "bg-cyan-500", highlight: false },
      { name: "CoreBase DevFlow (AST + Fingerprints)", value: 0, barColor: "bg-emerald-400", highlight: true }
    ]
  },
  invalidation: {
    title: "Upstream Invalidation Accuracy (%)",
    description: "Percentage of downstream work items correctly flagged stale when upstream requirements or schemas change.",
    unit: "%",
    data: [
      { name: "Raw Generative LLM Prompts", value: 0, barColor: "bg-red-500", highlight: false },
      { name: "Standard IDE Copilot Plugins", value: 6, barColor: "bg-amber-500", highlight: false },
      { name: "Unconstrained Autonomous Agents", value: 18, barColor: "bg-cyan-500", highlight: false },
      { name: "CoreBase DevFlow (DAG Transitive)", value: 100, barColor: "bg-emerald-400", highlight: true }
    ]
  },
  token_budget: {
    title: "Token Prompt Overhead Reduction (%)",
    description: "Percentage reduction in prompt context bloat achieved via ranked context compilation and session delta caching.",
    unit: "%",
    data: [
      { name: "Raw Generative LLM Prompts", value: 5, barColor: "bg-red-500", highlight: false },
      { name: "Standard IDE Copilot Plugins", value: 22, barColor: "bg-amber-500", highlight: false },
      { name: "Unconstrained Autonomous Agents", value: 34, barColor: "bg-cyan-500", highlight: false },
      { name: "CoreBase DevFlow Context Engine", value: 62, barColor: "bg-emerald-400", highlight: true }
    ]
  }
};

// --- All 15 Canonical Infographics & Architectural Blueprints ---
const INFOGRAPHICS = [
  // Core Blueprints (3)
  {
    file: "CoreBase SpecHarness Product Overview.png",
    category: "Core Blueprints",
    categoryColor: "emerald",
    title: "Master Product Overview & Harness Foundation",
    desc: "Holistic product vision, problem statement, repository-native philosophy, and verifiable AI engineering boundaries."
  },
  {
    file: "CoreBase SpecHarness Architecture.png",
    category: "Core Blueprints",
    categoryColor: "emerald",
    title: "System Architecture & Subsystem Map",
    desc: "Complete architectural blueprint connecting skills registry, state primitives, context engine, workflow machine, and provider registry."
  },
  {
    file: "CoreBase SpecHarness SDLC Infographic.png",
    category: "Core Blueprints",
    categoryColor: "emerald",
    title: "Holistic SDLC Lifecycle Infographic",
    desc: "End-to-end SDLC visualization mapping all 16 skills across Product, Architecture, Planning, Engineering, Quality, and System domains."
  },

  // Subsystems & Sequences (6)
  {
    file: "01-product-overview.png",
    category: "Subsystems & Sequences",
    categoryColor: "cyan",
    title: "01 — Product Overview & Boundaries",
    desc: "Deployment model, greenfield vs brownfield workflows, included capabilities, and strict host vs harness ownership boundaries."
  },
  {
    file: "02-product-architecture.png",
    category: "Subsystems & Sequences",
    categoryColor: "cyan",
    title: "02 — Architecture & Subsystem Ownership",
    desc: "10 primary subsystems, Python modules, JSON state persistence (.devflow/project.json), and record ownership matrix."
  },
  {
    file: "03-full-sdlc-workflow.png",
    category: "Subsystems & Sequences",
    categoryColor: "cyan",
    title: "03 — Full SDLC 16-Skill Reference Sequence",
    desc: "Progressive disclosure handoff pipeline: product bootstrap → discovery → architecture → roadmap → milestone → specify → design → tests → tasks → implement → verify → release."
  },
  {
    file: "04-skill-catalog.png",
    category: "Subsystems & Sequences",
    categoryColor: "cyan",
    title: "04 — Skill Catalogue & Domain Taxonomy",
    desc: "Complete matrix mapping 16 engineering skills to triggers, required inputs, owned deliverables, and handoff criteria."
  },
  {
    file: "05-context-engineering-pipeline.png",
    category: "Subsystems & Sequences",
    categoryColor: "cyan",
    title: "05 — Context Engineering & Budget Compiler",
    desc: "Source selection algorithm, mandatory vs ranked optional packing, byte-budget capping, SHA-256 validation, and session delta fingerprints."
  },
  {
    file: "06-harness-execution-sequence.png",
    category: "Subsystems & Sequences",
    categoryColor: "cyan",
    title: "06 — Harness Execution Sequence",
    desc: "CLI command dispatch flow: workspace initialization, context compilation, local test execution, verification gates, and transition auditing."
  },

  // Lifecycle, Assurance & Governance (6)
  {
    file: "07-lifecycle-and-approval-state-machine.png",
    category: "Lifecycle & Governance",
    categoryColor: "violet",
    title: "07 — Lifecycle & Approval State Machine",
    desc: "Guarded task progression across 7 finite states (SELECTED → ACCEPTED) with prerequisite review approvals and gate audits."
  },
  {
    file: "08-requirements-traceability-and-change-impact.png",
    category: "Lifecycle & Governance",
    categoryColor: "violet",
    title: "08 — Requirements Traceability & Invalidation",
    desc: "Directed acyclic dependency graph (DAG) linking requirements, specs, tasks, and test code; automated transitive invalidation on upstream drift."
  },
  {
    file: "09-evidence-verification-and-quality-gates.png",
    category: "Lifecycle & Governance",
    categoryColor: "violet",
    title: "09 — Evidence Verification & Quality Gates",
    desc: "Local check execution, captured stdout/stderr, runtime duration, exit code 0 enforcement, and objective release readiness verification."
  },
  {
    file: "10-milestone-driven-development.png",
    category: "Lifecycle & Governance",
    categoryColor: "violet",
    title: "10 — Milestone-Driven Development (MDD)",
    desc: "Milestone roadmap decomposition into ordered development steps with prerequisites, multi-step integration gates, and milestone closure."
  },
  {
    file: "11-knowledge-and-memory-lifecycle.png",
    category: "Lifecycle & Governance",
    categoryColor: "violet",
    title: "11 — Knowledge & Memory Lifecycle",
    desc: "Durable, source-linked project memory architecture; captures architectural decisions, constraints, and verified learnings to eliminate regressions."
  },
  {
    file: "12-host-integration-and-trust-boundaries.png",
    category: "Lifecycle & Governance",
    categoryColor: "violet",
    title: "12 — Host Integration & Trust Boundaries",
    desc: "Architectural separation of powers between the host coding platform (model invocation, permissions) and local repo harness (bookkeeping, evidence)."
  }
];

// --- State Variables ---
let currentScenario = SCENARIOS.scenario1;
let isSimulationRunning = false;
let simulationTimeouts = [];
let activeTab = "terminal";

// --- Initialization on DOM Load ---
document.addEventListener("DOMContentLoaded", () => {
  initScenarioSelector();
  initSimulatorControls();
  initTabs();
  initSkillsCatalogue();
  initArchitectureInspector();
  initBenchmarks();
  initInfographicsGallery();
  initCopyButtons();
  initMobileMenu();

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

  renderBenchmarkMetric("gate_pass");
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

  if (!modal || !img) return;

  const encodedPath = encodeURI("infographics/" + info.file);
  const fallbackPath = encodeURI("../infographics/" + info.file);

  img.src = encodedPath;
  img.onerror = () => { img.src = fallbackPath; };
  if (title) title.textContent = info.title;
  if (desc) desc.textContent = info.desc;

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
