<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { withBase } from 'vitepress'

const props = defineProps({
  sections: {
    type: Array,
    required: true
  }
})

const flatItems = props.sections.flatMap((s) =>
  s.items.map(([title, desc, img]) => ({ section: s.title, title, desc, img }))
)

const activeIndex = ref(-1)

function openByImg(img) {
  activeIndex.value = flatItems.findIndex((i) => i.img === img)
}

function close() {
  activeIndex.value = -1
}

function prev() {
  if (activeIndex.value < 0) return
  activeIndex.value = (activeIndex.value - 1 + flatItems.length) % flatItems.length
}

function next() {
  if (activeIndex.value < 0) return
  activeIndex.value = (activeIndex.value + 1) % flatItems.length
}

function onKeydown(e) {
  if (activeIndex.value < 0) return
  if (e.key === 'Escape') close()
  else if (e.key === 'ArrowLeft') prev()
  else if (e.key === 'ArrowRight') next()
}

onMounted(() => window.addEventListener('keydown', onKeydown))
onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown))
</script>

<template>
  <div>
    <div v-for="section in sections" :key="section.id" style="margin-top: 2.5rem;">
      <h2 :id="section.id" class="cb-section-title" style="font-size: 1.35rem;">{{ section.title }}</h2>
      <div class="cb-diagram-grid">
        <button
          v-for="[title, desc, img] in section.items"
          :key="title"
          type="button"
          class="cb-diagram-card cb-diagram-btn"
          @click="openByImg(img)"
        >
          <img :src="withBase(img)" :alt="title" loading="lazy" />
          <div class="cb-diagram-body">
            <div class="cb-diagram-title">{{ title }}</div>
            <p class="cb-diagram-desc">{{ desc }}</p>
          </div>
        </button>
      </div>
    </div>

    <div
      v-if="activeIndex >= 0"
      class="cb-lightbox"
      role="dialog"
      aria-modal="true"
      :aria-label="flatItems[activeIndex].title"
      @click.self="close"
    >
      <div class="cb-lightbox-panel">
        <div class="cb-lightbox-header">
          <div>
            <div class="cb-lightbox-section">{{ flatItems[activeIndex].section }}</div>
            <div class="cb-lightbox-title">{{ flatItems[activeIndex].title }}</div>
          </div>
          <div class="cb-lightbox-controls">
            <button type="button" class="cb-pill" @click="prev" aria-label="Previous diagram">← Prev</button>
            <button type="button" class="cb-pill" @click="next" aria-label="Next diagram">Next →</button>
            <a
              :href="withBase(flatItems[activeIndex].img)"
              target="_blank"
              rel="noopener"
              class="cb-pill"
            >
              Open Full ↗
            </a>
            <button type="button" class="cb-pill" @click="close" aria-label="Close lightbox">✕</button>
          </div>
        </div>
        <div class="cb-lightbox-body">
          <img :src="withBase(flatItems[activeIndex].img)" :alt="flatItems[activeIndex].title" />
        </div>
        <div class="cb-lightbox-caption">
          {{ flatItems[activeIndex].desc }}
          <span class="cb-lightbox-counter">({{ activeIndex + 1 }} / {{ flatItems.length }})</span>
        </div>
      </div>
    </div>
  </div>
</template>
