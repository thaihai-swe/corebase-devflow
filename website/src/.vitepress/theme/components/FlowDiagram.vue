<script setup>
import { ref } from 'vue'
import { withBase } from 'vitepress'

const props = defineProps({ id: String, encoded: String })
const source = decodeURIComponent(props.encoded)
const image = withBase(`/generated-flows/${props.id}.svg`)
const dialog = ref(null)
const failed = ref(false)
</script>

<template>
  <figure class="flow-diagram">
    <button v-if="!failed" type="button" @click="dialog.showModal()">
      <img loading="lazy" :src="image" alt="Architecture diagram" @error="failed = true" />
      Enlarge diagram
    </button>
    <dialog ref="dialog" aria-label="Enlarged diagram">
      <button type="button" @click="dialog.close()">Close</button>
      <img loading="lazy" :src="image" alt="Architecture diagram" />
    </dialog>
    <details :open="failed">
      <summary>{{ failed ? 'Diagram unavailable — view source' : 'Mermaid source' }}</summary>
      <pre><code>{{ source }}</code></pre>
    </details>
  </figure>
</template>

<style scoped>
.flow-diagram { margin: 1.5rem 0; min-height: 5rem; }
img { background: white; width: 100%; padding: 1rem; border-radius: 8px; }
button, summary { cursor: pointer; color: var(--vp-c-brand-1); }
button { width: 100%; }
dialog { width: 96vw; max-height: 95vh; margin: auto; padding: 1rem; background: var(--vp-c-bg); }
dialog::backdrop { background: #0009; }
dialog img { min-width: 1000px; }
dialog button { position: sticky; top: 0; left: 0; background: var(--vp-c-bg); }
pre { overflow-x: auto; }
</style>
