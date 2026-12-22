<script setup>
import { computed, ref } from 'vue'
import { withBase } from 'vitepress'
import advisor from '../../../docs/advisor.json'

const intent = ref('feature')
const scope = ref('')
const risk = ref('')
const advice = computed(() => advisor.routes[`${intent.value}:${scope.value}:${risk.value}`])
const prompt = computed(() => ({ codex: '$', claude: '/', opencode: '' }[host.value] + advice.value.starting_prompt))
const hosts = { codex: 'Codex', claude: 'Claude Code', opencode: 'OpenCode' }
const host = ref('codex')
const docs = ref('guided')
const topics = ['project', 'product', 'requirements', 'architecture', 'design', 'engineering', 'delivery', 'operations', 'knowledge']
const selected = ref(['design'])
const flags = computed(() => docs.value === 'applicable' ? selected.value.map(t => ` --topic ${t}`).join('') : '')
const installSnippet = computed(() => `curl -fsSL https://thaihai-swe.github.io/corebase-devflow/downloads/bootstrap.sh | bash -s -- --target .${docs.value === 'guided' ? '' : ` --host ${host.value} --docs ${docs.value}${flags.value}`}`)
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
</script>

<template>
<section id="install" class="cb-section">
  <div class="cb-section-header">
    <span class="cb-eyebrow">Quick install</span>
    <h2 class="cb-section-title">Choose your coding host</h2>
    <p class="cb-section-lead">Run from your project root with Bash and Python 3.9+. The local runtime uses only the Python standard library. Choose one of {{ advisor.skills.length }} skills at a time. No hosted service or database is required by DevFlow.</p>
  </div>
  <div class="cb-install-box">
    <div class="cb-hosts" role="group" aria-label="Coding host">
      <button v-for="(name, key) in hosts" :key="key" type="button" class="cb-pill" :class="{ active: host === key }" :aria-pressed="host === key" @click="host = key; copyStatus = promptStatus = ''">{{ name }}</button>
      <button type="button" class="cb-replay-btn" :disabled="docs === 'applicable' && !selected.length" @click="copyText()">Copy command</button>
      <span role="status">{{ copyStatus }}</span>
    </div>
    <label>Project documents
      <select v-model="docs" @change="copyStatus = ''">
        <option value="guided">Guided · choose in terminal</option>
        <option value="full">Full · all 26 documents</option>
        <option value="foundation">Foundation · 15 documents (initial default)</option>
        <option value="applicable">Applicable · foundation plus topics</option>
      </select>
    </label>
    <p v-if="docs === 'guided'">Choose the operation, host and documents in your terminal. The host buttons above also set the example prompt below.</p>
    <fieldset v-if="docs === 'applicable'" @change="copyStatus = ''">
      <legend>Additional topics</legend>
      <label v-for="topic in topics" :key="topic" style="display:inline-block;margin-right:1em">
        <input type="checkbox" v-model="selected" :value="topic"> {{ topic }}
      </label>
    </fieldset>
    <p v-if="docs === 'applicable' && !selected.length">Select at least one topic.</p>
    <pre v-else tabindex="0"><code>{{ installSnippet }}</code></pre>
    <p>A new project can use the general <code>AGENTS.md</code> starter. Existing project instructions are preserved.</p>
    <p>Includes project starters. Existing documents are preserved. <a class="cb-guide-link" href="https://github.com/thaihai-swe/corebase-devflow/blob/main/bootstrap.sh">Review the script</a> or <a class="cb-guide-link" :href="withBase('/docs/guides/installation-and-setup')">install from a local checkout</a>.</p>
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
</template>
