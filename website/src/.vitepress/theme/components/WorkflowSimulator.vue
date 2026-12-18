<script setup>
import { ref, computed, onBeforeUnmount } from 'vue'

const scenarios = {
  feat: {
    id: 'feat', label: 'Plan a feature', badge: 'Task ledger',
    workflow: 'Cancel a paid order',
    summary: 'A refund touches stock and payments. Agree on the retry rule before planning dependent changes.',
    logs: [
      { tag: 'REQUEST', cls: 't-purple', text: 'Let customers cancel paid orders before shipment.' },
      { tag: 'SPECIFY', cls: 't-cyan', text: 'For three reserved items, two cancellation attempts must restore three items and request one refund in total.' },
      { tag: 'PLAN', cls: 't-amber', text: 'After requirements approval, plan the state transition and its dependent refund work in implementation-tasks.json.' },
      { tag: 'STOP', cls: 't-amber', text: 'Plan review is not permission to execute. Check authorization for the selected task before editing.' }
    ],
    diff: [
      { kind: 'r', text: '- Restore stock on cancellation.' },
      { kind: 'a', text: '+ First cancellation: restore three items and request one refund.' },
      { kind: 'a', text: '+ Retry: stock and refund count remain unchanged.' }
    ],
    question: 'Has the owner approved the retry behavior? Which task, if any, is authorized for the current plan?'
  },
  bug: {
    id: 'bug', label: 'Fix a local defect', badge: 'Lightweight work',
    workflow: 'Reject zero quantity',
    summary: 'An existing rule requires positive quantities. A local correction may not need a task ledger, but it still needs evidence.',
    logs: [
      { tag: 'REPRODUCE', cls: 't-purple', text: 'An order with zero items reaches checkout. The validator rejects only negative quantities.' },
      { tag: 'SCOPE', cls: 't-cyan', text: 'Confirm the existing rule and record sourced reasons for any planning omissions. Do not bypass an existing ledger.' },
      { tag: 'CHECK', cls: 't-green', text: 'After an authorized fix, test −1, 0 and 1. Confirm rejected orders leave inventory untouched.' },
      { tag: 'EVIDENCE', cls: 't-amber', text: 'Independently verify the behavior and bind the report to the reviewed files and evidence with a lightweight baseline.' }
    ],
    diff: [
      { kind: 'r', text: '- if quantity < 0:' },
      { kind: 'a', text: '+ if quantity <= 0:' },
      { kind: 'c', text: '      raise ValueError("Quantity must be positive")' }
    ],
    question: 'Does the regression check fail before the fix? A baseline records what was reviewed; it does not run tests.'
  },
  resume: {
    id: 'resume', label: 'Resume work', badge: 'Freshness',
    workflow: 'Recheck an interrupted change',
    summary: 'A previous check passed, but the refund implementation has changed. Reconstruct the current state before continuing.',
    logs: [
      { tag: 'INSPECT', cls: 't-cyan', text: 'corebase-devflow workflow resume --work-id FEAT-001 --format slim' },
      { tag: 'COMPARE', cls: 't-amber', text: 'Compare the current files with the evidence. Keep the old result as history, not proof for the edited code.' },
      { tag: 'HANDOFF', cls: 't-cyan', text: 'corebase-devflow workflow resume --work-id FEAT-001 --prompt' },
      { tag: 'REVIEW', cls: 't-purple', text: 'Review the prompt, reload relevant sources and resolve any rework authorization before editing.' }
    ],
    diff: [
      { kind: 'c', text: 'Earlier check: refund requested once.' },
      { kind: 'c', text: 'Current change: retry handler edited after the check.' },
      { kind: 'c', text: 'Still needed: fresh evidence for the edited handler.' }
    ],
    question: 'Which prerequisites changed? A continuation prompt does not restore model memory or grant approval.'
  }
}

const activeKey = ref('feat')
const activeTab = ref('terminal')
const visibleCount = ref(scenarios.feat.logs.length)
const isPlaying = ref(false)
let timer = null

const current = computed(() => scenarios[activeKey.value])

function stopPlayback() {
  if (timer) {
    clearInterval(timer)
    timer = null
  }
  isPlaying.value = false
}

function selectScenario(key) {
  stopPlayback()
  activeKey.value = key
  visibleCount.value = scenarios[key].logs.length
}

function replay() {
  stopPlayback()
  activeTab.value = 'terminal'
  visibleCount.value = 0
  isPlaying.value = true
  const total = current.value.logs.length
  timer = setInterval(() => {
    visibleCount.value += 1
    if (visibleCount.value >= total) {
      stopPlayback()
    }
  }, 240)
}

onBeforeUnmount(stopPlayback)
</script>

<template>
  <div class="cb-sim">
    <div class="cb-sim-top">
      <div class="cb-sim-scenarios" role="group" aria-label="Workflow scenarios">
        <button
          v-for="s in Object.values(scenarios)"
          :key="s.id"
          type="button"
          class="cb-pill"
          :class="{ active: activeKey === s.id }"
          :aria-pressed="activeKey === s.id"
          @click="selectScenario(s.id)"
        >
          {{ s.label }}
        </button>
      </div>
      <button type="button" class="cb-replay-btn" @click="replay">
        {{ isPlaying ? 'Playing…' : '▶ Replay Trace' }}
      </button>
    </div>

    <div class="cb-sim-meta">
      <div>
        <span class="cb-sim-badge">{{ current.badge }}</span>
        <span class="cb-sim-workflow">{{ current.workflow }}</span>
      </div>
      <p class="cb-sim-summary">{{ current.summary }}</p>
    </div>

    <div class="cb-sim-tabs">
      <button
        type="button"
        class="cb-tab"
        :class="{ active: activeTab === 'terminal' }"
        :aria-pressed="activeTab === 'terminal'"
        @click="activeTab = 'terminal'"
      >
        Walkthrough
      </button>
      <button
        type="button"
        class="cb-tab"
        :class="{ active: activeTab === 'diff' }"
        :aria-pressed="activeTab === 'diff'"
        @click="activeTab = 'diff'"
      >
        What changed
      </button>
      <button
        type="button"
        class="cb-tab"
        :class="{ active: activeTab === 'question' }"
        :aria-pressed="activeTab === 'question'"
        @click="activeTab = 'question'"
      >
        Review question
      </button>
    </div>

    <div v-if="activeTab === 'terminal'" class="cb-terminal">
      <div
        v-for="(line, idx) in current.logs.slice(0, visibleCount)"
        :key="idx"
        class="cb-term-line"
      >
        <span class="cb-term-tag" :class="line.cls">[{{ line.tag }}]</span>
        <span class="cb-term-text">{{ line.text }}</span>
      </div>
    </div>

    <div v-else-if="activeTab === 'diff'" class="cb-terminal">
      <div
        v-for="(line, idx) in current.diff"
        :key="idx"
        class="cb-diff-line"
        :class="`diff-${line.kind}`"
      >{{ line.text }}</div>
    </div>

    <p v-else class="cb-terminal">{{ current.question }}</p>
  </div>
</template>
