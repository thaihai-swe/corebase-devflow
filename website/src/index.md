---
layout: home
title: Repository-Native Specification-Driven Engineering Harness
description: Turn requirements into testable behavior with CoreBase DevFlow. Keep specifications, code and verification evidence together in your repository.
---

<script setup>
import { computed, ref } from 'vue'
import { withBase } from 'vitepress'

import advisor from './docs/advisor.json'

const intent = ref('feature')
const scope = ref('')
const risk = ref('')
const advice = computed(() => advisor.routes[`${intent.value}:${scope.value}:${risk.value}`])
const prompt = computed(() => ({ codex: '$', claude: '/', opencode: '' }[host.value] + advice.value.starting_prompt))
const hosts = { codex: 'Codex', claude: 'Claude Code', opencode: 'OpenCode' }
const host = ref('codex')
const installSnippet = computed(() => `curl -fsSL https://raw.githubusercontent.com/thaihai-swe/corebase-devflow/main/bootstrap.sh | bash -s -- --target . --host ${host.value}`)
const copyStatus = ref('')
const promptStatus = ref('')
async function copyText(isPrompt = false) {
  const source = isPrompt ? prompt : installSnippet
  const status = isPrompt ? promptStatus : copyStatus
  const command = source.value
  try {
    await navigator.clipboard.writeText(command)
    if (command === source.value) status.value = 'Copied'
  } catch {
    status.value = 'Select the text to copy it manually.'
  }
}

const pillars = [
  ['Living knowledge', 'Keep project rules current as requirements change.', 'living-knowledge'],
  ['Adaptive workflow', 'Choose the checks a change needs, from a small fix to a migration.', 'adaptive-work'],
  ['Context engineering', 'Give the agent relevant code, constraints and decisions.', 'context-and-memory'],
  ['Reliable execution', 'Resume from saved tasks and evidence after an interruption.', 'workflows'],
  ['Engineering assurance', 'Review the spec and the delivered behavior separately.', 'live-pilot-evaluation']
]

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

<section class="cb-section cb-intro">
  <div>
    <span class="cb-eyebrow">Repository-Native Specification-Driven Engineering Harness</span>
    <h1>Keep the code<br />in sync with <em>the spec.</em></h1>
    <p class="cb-section-lead">CoreBase DevFlow helps your coding agent turn requests into testable requirements, implement approved changes and check the result. The decisions and evidence stay in your repository.</p>
    <div class="cb-cta-actions">
      <a class="cb-btn-primary" :href="withBase('/docs/quickstart')">Get started →</a>
      <a class="cb-btn-secondary" href="#install">Install DevFlow</a>
      <a class="cb-btn-secondary" href="#advisor">Start a change</a>
    </div>
  </div>
  <article class="cb-example">
    <header>Example · Order cancellation</header>
    <ol>
      <li><strong>Request</strong>“Let customers cancel paid orders.”</li>
      <li><strong>Clarify</strong>What if the customer retries?</li>
      <li><strong>Acceptance criterion · AC-001</strong>For a three-item reservation, two cancellation requests restore three items and issue one refund request in total.</li>
      <li><strong>Verify</strong>Replay the request. Check stock and count refund records.</li>
    </ol>
  </article>
</section>

<section class="cb-section cb-pillars">
  <h2 class="cb-section-title">From the first requirement to the next change</h2>
  <div>
    <a v-for="([title, detail, slug], i) in pillars" :key="slug" :href="withBase('/docs/guides/' + slug)">
      <span>0{{ i + 1 }} ↗</span><strong>{{ title }}</strong>{{ detail }}
    </a>
  </div>
  <a class="cb-guide-link" :href="withBase('/docs/guides/what-makes-devflow-different')">What makes DevFlow different? →</a>
</section>

<section id="install" class="cb-section">
  <div class="cb-section-header">
    <span class="cb-eyebrow">Quick install</span>
    <h2 class="cb-section-title">Choose your coding host</h2>
    <p class="cb-section-lead">Run from your project root with Bash and Python 3.9+. The local runtime uses only the Python standard library. Invoke one of 16 skills at a time.</p>
  </div>
  <div class="cb-install-box">
    <div class="cb-hosts" role="group" aria-label="Coding host">
      <button v-for="(name, key) in hosts" :key="key" type="button" class="cb-pill" :class="{ active: host === key }" :aria-pressed="host === key" @click="host = key; copyStatus = promptStatus = ''">{{ name }}</button>
      <button type="button" class="cb-replay-btn" @click="copyText()">Copy command</button>
      <span role="status">{{ copyStatus }}</span>
    </div>
    <pre tabindex="0"><code>{{ installSnippet }}</code></pre>
    <p>This runs the installer from the main branch. <a class="cb-guide-link" href="https://github.com/thaihai-swe/corebase-devflow/blob/main/bootstrap.sh">Review the script</a> or <a class="cb-guide-link" :href="withBase('/docs/guides/installation-and-setup')">install from a local checkout</a>.</p>
  </div>
</section>

<section class="cb-section">
  <div class="cb-section-header">
    <span class="cb-eyebrow">Offline benchmarks</span>
    <h2 class="cb-section-title">What the offline checks measure</h2>
    <p class="cb-section-lead">
      These checks cover skill boundaries and data sent by the local runtime. They do not measure live model cost or prove one method produces better code.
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
    <a class="cb-guide-link" :href="withBase('/docs/guides/specification-driven-development')">Specify a change</a> and <a class="cb-guide-link" :href="withBase('/docs/guides/reliable-execution#engineering-status')">inspect engineering status</a> to find missing tests, unmapped criteria and stale verification.
  </div>

  <div class="cb-callout">
    <strong>How do we measure specification quality?</strong> Review the first spec before coding, then test the implementation independently. The <a class="cb-guide-link" :href="withBase('/docs/guides/live-pilot-evaluation#paired-specification-study')">paired study guide</a> explains how to compare DevFlow with GitHub Spec Kit. Live comparative results are not yet available.
  </div>
</section>

<section id="advisor" class="cb-section">
  <h2 class="cb-section-title">What do you want to change?</h2>
  <p class="cb-section-lead">If you know the symptom but not the cause, start with investigation. Preview a prompt for {{ hosts[host] }}. Change the host under <a href="#install" class="cb-guide-link">Quick install</a>. Nothing runs here.</p>
  <div class="cb-install-box" @change="promptStatus = ''">
    <div class="cb-hosts">
      <label>Goal <select v-model="intent"><option v-for="(label, key) in advisor.intents" :key="key" :value="key">{{ label }}</option></select></label>
      <label>Scope <select v-model="scope"><option v-for="s in advisor.scopes" :key="s" :value="s">{{ s || 'uncertain' }}</option></select></label>
      <label>Additional risk <select v-model="risk"><option v-for="r in advisor.risks" :key="r" :value="r">{{ r || 'none declared' }}</option></select></label>
    </div>
    <div aria-live="polite">
      <p>First manual skill: <strong>{{ advice.first_skill }}</strong>. Replace the placeholder and list any other constraints before sending.</p>
      <p v-for="(check, key) in advice.safeguards" :key="key">{{ check }}</p>
      <pre>{{ prompt }}</pre>
    </div>
    <button class="cb-replay-btn" type="button" @click="copyText(true)">Copy starting prompt</button>
    <span role="status">{{ promptStatus }}</span>
  </div>
</section>

<section id="simulator" class="cb-section">
  <div class="cb-section-header">
    <span class="cb-eyebrow">Interactive Walkthrough</span>
    <h2 class="cb-section-title">Walk through a change</h2>
    <p class="cb-section-lead">
      Explore simulated terminal sessions for a feature, a bug investigation and a context benchmark. These examples do not run commands in your project.
    </p>
  </div>

  <WorkflowSimulator />
</section>

<section id="skills" class="cb-section">
  <div class="cb-section-header">
    <span class="cb-eyebrow">16-Skill Catalog</span>
    <h2 class="cb-section-title">Pick one skill for the job</h2>
    <p class="cb-section-lead">
      Use <code>$devflow-*</code> in Codex, <code>/devflow-*</code> in Claude Code or the OpenCode skill interface. Select a skill to inspect its contract.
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
      <h2 class="cb-section-title" style="margin-bottom: 0.4rem;">Explore the engineering decisions</h2>
      <p class="cb-section-lead">
        See how DevFlow separates host permissions, repository state and independent verification.
      </p>
    </div>
    <div class="cb-cta-actions">
      <a :href="withBase('/case-study')" class="cb-btn-primary">Read Case Study</a>
      <a :href="withBase('/docs/quickstart')" class="cb-btn-secondary">Start in 5 Minutes</a>
      <a :href="withBase('/visualizations')" class="cb-btn-secondary">Browse 33 Diagrams</a>
    </div>
  </div>
</section>
