<script setup>
const props = defineProps({
  // Update portfolioUrl to your live portfolio / resume URL whenever ready
  portfolioUrl: {
    type: String,
    default: 'https://github.com/thaihai-swe'
  }
})

const badges = [
  'AI Engineering Harness',
  'Zero-Dep Python 3.9+',
  'JSON Task Ledger v2',
  'Bounded Context Retrieval',
  '16 Explicit Skills',
  'Offline Boundary Evals'
]
</script>

<template>
  <div class="cb-author-card">
    <div class="cb-author-avatar" aria-hidden="true">TH</div>
    <div class="cb-author-content">
      <span class="cb-eyebrow">Featured Portfolio Use Case</span>
      <h3 class="cb-author-name">Designed &amp; Engineered by Thai Hai</h3>
      <div class="cb-author-role">Software Engineer &amp; AI Systems Architect · @thaihai-swe</div>
      <p class="cb-author-quote">
        “I designed CoreBase DevFlow to bridge the gap between probabilistic code models and deterministic software engineering standards—giving teams a repository-native harness where work is specified, bounded, checked, and auditable before human acceptance.”
      </p>
      <div class="cb-author-badges">
        <span v-for="b in badges" :key="b" class="cb-badge">{{ b }}</span>
      </div>
      <div class="cb-cta-actions">
        <a
          href="https://github.com/thaihai-swe/corebase-devflow"
          target="_blank"
          rel="noopener noreferrer"
          class="cb-btn-primary"
        >
          GitHub Repository ↗
        </a>
        <a
          :href="props.portfolioUrl"
          target="_blank"
          rel="noopener noreferrer"
          class="cb-btn-secondary"
        >
          Portfolio / Profile ↗
        </a>
        <a href="mailto:nguyenthaihai00@gmail.com" class="cb-btn-secondary">
          Contact Thai Hai
        </a>
      </div>
    </div>
  </div>
</template>
