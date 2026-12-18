<script setup>
import { onMounted, onUnmounted, ref } from 'vue'

const props = defineProps({ encoded: { type: String, required: true } })
const source = decodeURIComponent(props.encoded)
const container = ref(null)
const dialog = ref(null)
const image = ref('')
const failed = ref(false)
let observer

async function render() {
  try {
    const { default: mermaid } = await import('mermaid')
    mermaid.initialize({ startOnLoad: false, securityLevel: 'strict', htmlLabels: false, theme: 'neutral', suppressErrorRendering: true })
    const { svg } = await mermaid.render(`flow-${crypto.randomUUID()}`, source)
    image.value = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`
  } catch (error) {
    failed.value = true
    console.error('Diagram rendering failed', error)
  }
}
onMounted(() => {
  observer = new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting) return
    observer.disconnect()
    render()
  }, { rootMargin: '400px' })
  observer.observe(container.value)
})
onUnmounted(() => observer?.disconnect())
</script>

<template>
  <figure ref="container" class="flow-diagram">
    <button v-if="image && !failed" type="button" @click="dialog.showModal()">
      <img :src="image" alt="Architecture diagram" @error="failed = true" />
      Enlarge diagram
    </button>
    <dialog ref="dialog" aria-label="Enlarged diagram">
      <button type="button" @click="dialog.close()">Close</button>
      <img v-if="image" :src="image" alt="Architecture diagram" />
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
