---
layout: home
title: CoreBase DevFlow — Repository-Native AI Engineering Harness
description: Plan, implement, and verify software changes with 16 explicit skills, bounded context retrieval, and deterministic JSON task ledgers.

hero:
  name: CoreBase DevFlow
  text: Repository-Native AI Engineering Harness
  tagline: Ground AI coding agents in your repository's code, contracts, and executed evidence — with zero runtime dependencies and explicit human gates.
  image:
    src: /visualizations/01-product/01-product-overview.webp
    alt: CoreBase DevFlow Product Overview
  actions:
    - theme: brand
      text: Get Started (5 min)
      link: /docs/quickstart
    - theme: alt
      text: Engineering Case Study
      link: /case-study
    - theme: alt
      text: Explore Docs
      link: /docs/

features:
  - title: 16 Explicit, Manually Invoked Skills
    details: Invoke one bounded devflow-* skill at a time in Codex or Claude Code. Skills never auto-chain behind your back, keeping every phase auditable.
  - title: Zero-Dependency Python 3.9+ Runtime
    details: Runs entirely on the Python standard library. No cloud backend, no telemetry, no external daemon, and no adopter lock-in.
  - title: Canonical JSON Task Ledger (v2)
    details: Track task DAGs, CAS-locked updates, explicit approvals, and executed verification reports in implementation-tasks.json instead of drifting Markdown checklists.
  - title: Bounded Context Retrieval
    details: Assemble only the slices a skill contract requires using progressive disclosure and slim batch transport — cutting synthetic transport payloads by 77.9%.
---

<script setup>
import { ref } from 'vue'
import { withBase } from 'vitepress'

const installSnippet = `curl -fsSL https://raw.githubusercontent.com/thaihai-swe/corebase-devflow/main/bootstrap.sh | bash -s -- --target . --host codex`

const copied = ref(false)
async function copyInstall() {
  try {
    await navigator.clipboard.writeText(installSnippet)
    copied.value = true
    setTimeout(() => { copied.value = false }, 1800)
  } catch {
    copied.value = false
  }
}

const metrics = [
  {
    value: '16 Skills',
    label: 'Explicit SDLC Coverage',
    detail: 'Discover, define, investigate, specify, design, test, implement, verify, release, and maintain — manually invoked one at a time.'
  },
  {
    value: '52 / 52 PASS',
    label: 'Offline Skill Boundary Evals',
    detail: 'Deterministic contract and rubric boundary scenarios across all 16 skills using Python 3.9+ stdlib only.'
  },
  {
    value: '-77.9% Payload',
    label: 'Slim Batch Context Transport',
    detail: '8,726 B / 8 calls / 380.62 ms reduced to 1,925 B / 1 call / 52.86 ms on the 8-source synthetic benchmark fixture.'
  },
  {
    value: '113 / 3,754 B',
    label: 'Targeted Feature Context',
    detail: 'Selects 113 bytes of relevant source text from 3,754 full source bytes (~57.35 ms fresh assembly).'
  }
]

const featuredDiagrams = [
  {
    title: '03 · Full SDLC Harness',
    desc: 'End-to-end harness scope and human-gated stages across the software lifecycle.',
    img: '/visualizations/01-product/03-full-sdlc-harness.webp',
    href: '/visualizations'
  },
  {
    title: '04 · Harness Architecture',
    desc: 'Clear separation between host model/permissions and the deterministic local runtime.',
    img: '/visualizations/02-architecture/04-harness-architecture.webp',
    href: '/visualizations'
  },
  {
    title: '21 · Context Engineering Pipeline',
    desc: 'Eight-phase bounded context retrieval with progressive disclosure and slim transport.',
    img: '/visualizations/05-context-and-knowledge/21-context-engineering-pipeline.webp',
    href: '/visualizations'
  }
]
</script>

<section class="cb-section">
  <div class="cb-section-header">
    <span class="cb-eyebrow">Quick Install</span>
    <h2 class="cb-section-title">Install into any existing repository in one command</h2>
    <p class="cb-section-lead">
      Installs the 16 <code>devflow-*</code> skills and local Python runtime for Codex or Claude Code while preserving all existing project files. Kit documentation is never copied into adopter repositories.
    </p>
  </div>

  <div class="cb-install-box">
    <div style="display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.75rem; font-size: 0.85rem; font-weight: 600; color: var(--vp-c-text-2);">
      <span>
        Run inside your target project · Requires Python 3.9+ · Supports <code>--host codex</code> or <code>--host claude</code>
      </span>
      <div style="display: flex; align-items: center; gap: 0.5rem;">
        <a href="https://github.com/thaihai-swe/corebase-devflow" target="_blank" rel="noopener noreferrer" class="cb-pill">
          View Repo on GitHub ↗
        </a>
        <button type="button" class="cb-replay-btn" @click="copyInstall">
          {{ copied ? 'Copied ✓' : 'Copy Command' }}
        </button>
      </div>
    </div>
    <pre><code>{{ installSnippet }}</code></pre>
  </div>
</section>

<section class="cb-section">
  <div class="cb-section-header">
    <span class="cb-eyebrow">Verified Metrics</span>
    <h2 class="cb-section-title">Deterministic benchmarks with transparent scope</h2>
    <p class="cb-section-lead">
      Every number below comes directly from offline scripts shipped in the repository (<code>tools/run_skill_evals.py</code> and <code>tools/assess_quality.py</code>).
    </p>
  </div>

  <div class="cb-metrics">
    <div v-for="m in metrics" :key="m.label" class="cb-metric-card">
      <div class="cb-metric-value">{{ m.value }}</div>
      <div class="cb-metric-label">{{ m.label }}</div>
      <div class="cb-metric-detail">{{ m.detail }}</div>
    </div>
  </div>

  <div class="cb-callout">
    <strong>Scope Note:</strong> Dry-run evals and offline benchmarks measure deterministic file-boundary invariants and payload sizes (<code>model_executed: false</code>, <code>actual_model_tokens: NOT_MEASURED</code>, <code>semantic_review: NOT_EVALUATED</code>). Live model token/cost and semantic quality require external pilot runs via <code>tools/evaluate_pilot.py</code>.
  </div>
</section>

<section id="simulator" class="cb-section">
  <div class="cb-section-header">
    <span class="cb-eyebrow">Interactive Walkthrough</span>
    <h2 class="cb-section-title">Inspect a v2 harness run end to end</h2>
    <p class="cb-section-lead">
      Switch between feature delivery, root-cause impact refresh, and slim batch context benchmarks to inspect terminal traces, diffs, and canonical JSON ledger receipts.
    </p>
  </div>

  <WorkflowSimulator />
</section>

<section id="skills" class="cb-section">
  <div class="cb-section-header">
    <span class="cb-eyebrow">16-Skill Catalog</span>
    <h2 class="cb-section-title">One bounded skill per developer intent</h2>
    <p class="cb-section-lead">
      End-users only invoke <code>devflow-*</code> skills (<code>$devflow-*</code> in Codex, <code>/devflow-*</code> in Claude Code). Filter by domain or click any skill to view its full contract.
    </p>
  </div>

  <SkillCatalog />
</section>

<section class="cb-section">
  <div class="cb-section-header">
    <span class="cb-eyebrow">Architecture Visuals</span>
    <h2 class="cb-section-title">33 curated architecture, workflow, and governance diagrams</h2>
    <p class="cb-section-lead">
      Explore how trust boundaries, progressive context disclosure, and task authorization fit together.
    </p>
  </div>

  <div class="cb-diagram-grid">
    <a v-for="d in featuredDiagrams" :key="d.title" :href="withBase(d.href)" class="cb-diagram-card">
      <img :src="withBase(d.img)" :alt="d.title" loading="lazy" />
      <div class="cb-diagram-body">
        <div class="cb-diagram-title">{{ d.title }}</div>
        <p class="cb-diagram-desc">{{ d.desc }}</p>
      </div>
    </a>
  </div>

  <div class="cb-callout">
    <strong>Explicit System Boundaries:</strong> CoreBase DevFlow does not enforce host permissions, auto-invoke skills, manage host context windows, or grant human approval. A structural <code>PASS</code> (<code>exit 0</code>) is never a production or semantic certification.
  </div>
</section>

<section id="author" class="cb-section">
  <AuthorCard />
</section>

<section class="cb-section">
  <div class="cb-cta-banner">
    <div style="max-width: 620px;">
      <h2 class="cb-section-title" style="margin-bottom: 0.4rem;">Visiting from a portfolio or resume?</h2>
      <p class="cb-section-lead">
        Read the focused engineering case study covering problem framing, zero-dependency trade-offs, context transport benchmarks, and verification architecture.
      </p>
    </div>
    <div class="cb-cta-actions">
      <a :href="withBase('/case-study')" class="cb-btn-primary">Read Case Study</a>
      <a :href="withBase('/docs/quickstart')" class="cb-btn-secondary">Start in 5 Minutes</a>
      <a :href="withBase('/visualizations')" class="cb-btn-secondary">Browse 33 Diagrams</a>
    </div>
  </div>
</section>
