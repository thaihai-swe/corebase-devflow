<script setup>
import { ref, computed } from 'vue'
import { skills } from '../../../docs/advisor.json'

const categories = ['All', ...new Set(skills.map(skill => skill.category))]
const selected = ref('All')

const filtered = computed(() =>
  selected.value === 'All' ? skills : skills.filter((s) => s.category === selected.value)
)
</script>

<template>
  <div>
    <div class="cb-filter-row" role="group" aria-label="Filter skills by category">
      <button
        v-for="cat in categories"
        :key="cat"
        type="button"
        class="cb-pill"
        :class="{ active: selected === cat }"
        :aria-pressed="selected === cat"
        @click="selected = cat"
      >
        {{ cat }}
      </button>
    </div>

    <div class="cb-skill-grid">
      <a
        v-for="skill in filtered"
        :key="skill.name"
        :href="`https://github.com/thaihai-swe/corebase-devflow/blob/main/skills/${skill.name}/references/contract.json`"
        class="cb-skill-card cb-skill-item"
      >
        <div class="cb-skill-cat">{{ skill.category }}</div>
        <div class="cb-skill-name"><code>{{ skill.name }}</code></div>
        <p class="cb-skill-desc">{{ skill.desc }}</p>
      </a>
    </div>
  </div>
</template>
