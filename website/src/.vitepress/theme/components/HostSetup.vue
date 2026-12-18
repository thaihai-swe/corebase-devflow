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
      <button type="button" class="cb-replay-btn" @click="copyText()">Copy command</button>
      <span role="status">{{ copyStatus }}</span>
    </div>
    <pre tabindex="0"><code>{{ installSnippet }}</code></pre>
    <p>A new project can use the general <code>AGENTS.md</code> starter. Existing project instructions are preserved.</p>
    <p>This runs the installer from the main branch. <a class="cb-guide-link" href="https://github.com/thaihai-swe/corebase-devflow/blob/main/bootstrap.sh">Review the script</a> or <a class="cb-guide-link" :href="withBase('/docs/guides/installation-and-setup')">install from a local checkout</a>.</p>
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
