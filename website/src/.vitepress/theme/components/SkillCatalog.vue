<script setup>
import { ref, computed } from 'vue'
import { withBase } from 'vitepress'

const categories = ['All', 'Product & Planning', 'Architecture', 'Engineering', 'Development', 'Quality', 'System']
const selected = ref('All')

const skills = [
  { name: 'devflow-product-discover', category: 'Product & Planning', desc: 'Inspect workspace and reconcile docs/project/project-profile.md.' },
  { name: 'devflow-product-define', category: 'Product & Planning', desc: 'Brainstorm and specify product vision, scope, and constraints.' },
  { name: 'devflow-planning-roadmap', category: 'Product & Planning', desc: 'Maintain product roadmap horizons and sequencing.' },
  { name: 'devflow-planning-milestone', category: 'Product & Planning', desc: 'Coordinate optional multi-work milestones without forcing them.' },
  { name: 'devflow-architecture-design', category: 'Architecture', desc: 'Document system architecture, module boundaries, and data flows.' },
  { name: 'devflow-architecture-decision', category: 'Architecture', desc: 'Record ADRs with explicit context, options, and trade-offs.' },
  { name: 'devflow-engineering-investigate', category: 'Engineering', desc: 'Reproduce bugs/incidents and isolate root cause into investigation.md.' },
  { name: 'devflow-engineering-specify', category: 'Engineering', desc: 'Allocate FEAT/BUG/EN work ID and write measurable acceptance criteria.' },
  { name: 'devflow-engineering-design', category: 'Engineering', desc: 'Design interfaces, schemas, contracts, and brownfield compatibility.' },
  { name: 'devflow-engineering-tests', category: 'Engineering', desc: 'Define verification matrix, edge cases, and failure-mode tests.' },
  { name: 'devflow-development-tasks', category: 'Development', desc: 'Build deterministic JSON task DAG in implementation-tasks.json (v2).' },
  { name: 'devflow-development-implement', category: 'Development', desc: 'Execute authorized tasks with TDD discipline and bounded scope.' },
  { name: 'devflow-quality-verify', category: 'Quality', desc: 'Run evidence-backed review and verification gates against ACs.' },
  { name: 'devflow-quality-release', category: 'Quality', desc: 'Assess system-level release readiness and human sign-off checklist.' },
  { name: 'devflow-system-knowledge', category: 'System', desc: 'Curate source-backed project memory with provenance and freshness.' },
  { name: 'devflow-system-maintain', category: 'System', desc: 'Run diagnostics, freshness checks, and kit hygiene audits.' }
]

const filtered = computed(() =>
  selected.value === 'All' ? skills : skills.filter((s) => s.category === selected.value)
)
</script>

<template>
  <div>
    <div class="cb-filter-row" role="tablist" aria-label="Filter skills by category">
      <button
        v-for="cat in categories"
        :key="cat"
        type="button"
        class="cb-pill"
        :class="{ active: selected === cat }"
        @click="selected = cat"
      >
        {{ cat }}
      </button>
    </div>

    <div class="cb-skill-grid">
      <a
        v-for="skill in filtered"
        :key="skill.name"
        :href="withBase('/docs/reference/skills')"
        class="cb-skill-card cb-skill-item"
      >
        <div class="cb-skill-cat">{{ skill.category }}</div>
        <div class="cb-skill-name"><code>{{ skill.name }}</code></div>
        <p class="cb-skill-desc">{{ skill.desc }}</p>
      </a>
    </div>
  </div>
</template>
