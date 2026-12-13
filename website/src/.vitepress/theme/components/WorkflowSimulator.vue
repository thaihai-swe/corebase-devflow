<script setup>
import { ref, computed, onBeforeUnmount } from 'vue'

const scenarios = {
  feat: {
    id: 'feat',
    label: 'FEAT-001 · Feature Gate',
    workflow: 'Artifact-First Feature Workflow',
    badge: 'Schema v2 Ledger',
    summary: 'Bounded specification, CAS-locked task authorization, TDD implementation, and evidence-backed verification.',
    logs: [
      { tag: 'SKILL', cls: 't-purple', text: '$devflow-engineering-specify -> allocated FEAT-001 under artifacts/work/FEAT-001-jwt-expiry/' },
      { tag: 'CONTEXT', cls: 't-cyan', text: 'corebase-devflow context bundle --skill devflow-development-implement --format slim (1,925 B, 1 call)' },
      { tag: 'LEDGER', cls: 't-amber', text: 'task approve --actor thaihai-swe --note "AC-01..AC-03 reviewed" -> implementation-tasks.json (CAS ok)' },
      { tag: 'LEDGER', cls: 't-amber', text: 'task authorize T-002 -> status: AUTHORIZED (deps satisfied: T-001)' },
      { tag: 'CHECK', cls: 't-slate', text: 'task check --run T-002 -> pytest tests/test_jwt_auth.py -v' },
      { tag: 'PASS', cls: 't-green', text: '  tests/test_jwt_auth.py::test_expired_token_rejected PASSED' },
      { tag: 'PASS', cls: 't-green', text: '  tests/test_jwt_auth.py::test_hs256_signature_verified PASSED' },
      { tag: 'PASS', cls: 't-green', text: '  tests/test_jwt_auth.py::test_missing_sub_rejected PASSED' },
      { tag: 'VERIFY', cls: 't-green', text: 'task verify --from-report artifacts/work/FEAT-001-jwt-expiry/check-report.json -> exit_code=0' },
      { tag: 'GATE', cls: 't-cyan', text: 'Structural checks PASS; awaiting explicit human sign-off for release readiness.' }
    ],
    diff: [
      { kind: 'h', text: '--- a/src/auth/jwt_verifier.py' },
      { kind: 'h', text: '+++ b/src/auth/jwt_verifier.py' },
      { kind: 'c', text: '@@ -42,6 +42,10 @@ class JWTVerifier:' },
      { kind: 'c', text: '     def verify(self, token: str) -> Claims:' },
      { kind: 'r', text: '-        payload = jwt.decode(token, self.secret, algorithms=["none", "HS256"])' },
      { kind: 'a', text: '+        payload = jwt.decode(' },
      { kind: 'a', text: '+            token, self.secret, algorithms=["HS256"],' },
      { kind: 'a', text: '+            options={"require": ["exp", "sub"]},' },
      { kind: 'a', text: '+        )' },
      { kind: 'c', text: '         return Claims(sub=payload["sub"], exp=payload["exp"])' }
    ],
    receipt: {
      work_id: 'FEAT-001',
      ledger: 'artifacts/work/FEAT-001-jwt-expiry/implementation-tasks.json',
      schema_version: 2,
      task_id: 'T-002',
      check_command: 'pytest tests/test_jwt_auth.py -v',
      exit_code: 0,
      approved_by: 'thaihai-swe',
      structural_status: 'PASS (human semantic review required)'
    }
  },
  bug: {
    id: 'bug',
    label: 'BUG-001 · Impact & Refresh',
    workflow: 'Investigation & Change Impact',
    badge: 'Impact Analysis',
    summary: 'Hypothesis-driven root-cause isolation in investigation.md followed by impact analysis and task refresh.',
    logs: [
      { tag: 'SKILL', cls: 't-purple', text: '$devflow-engineering-investigate -> reproduced failure in artifacts/work/BUG-001-schema-drift/investigation.md' },
      { tag: 'IMPACT', cls: 't-amber', text: 'corebase-devflow impact analyze --work BUG-001 --changed shared/schemas/task-ledger.json' },
      { tag: 'IMPACT', cls: 't-amber', text: 'Flagged 2 downstream tasks needing refresh: T-004 (parser), T-005 (validator)' },
      { tag: 'LEDGER', cls: 't-cyan', text: 'task refresh --work BUG-001 -> preserved prior evidence, marked T-004/T-005 for re-verification' },
      { tag: 'CHECK', cls: 't-slate', text: 'task check --run T-004 -> python3 -m unittest tests/test_tasks.py' },
      { tag: 'PASS', cls: 't-green', text: '  Ran 14 tests in 0.31s — OK (exit_code=0)' },
      { tag: 'VERIFY', cls: 't-green', text: 'task verify --from-report check-report.json -> staleness cleared for T-004, T-005' }
    ],
    diff: [
      { kind: 'h', text: '--- a/runtime/devflow_runtime/tasks.py' },
      { kind: 'h', text: '+++ b/runtime/devflow_runtime/tasks.py' },
      { kind: 'c', text: '@@ -118,5 +118,8 @@ def validate_task_record(record: dict) -> None:' },
      { kind: 'r', text: '-    if "status" not in record:' },
      { kind: 'r', text: '-        raise ValueError("missing status")' },
      { kind: 'a', text: '+    required = ("id", "status", "schema_version")' },
      { kind: 'a', text: '+    missing = [k for k in required if k not in record]' },
      { kind: 'a', text: '+    if missing:' },
      { kind: 'a', text: '+        raise ValueError(f"missing task fields: {missing}")' }
    ],
    receipt: {
      work_id: 'BUG-001',
      ledger: 'artifacts/work/BUG-001-schema-drift/implementation-tasks.json',
      schema_version: 2,
      task_id: 'T-004',
      check_command: 'python3 -m unittest tests/test_tasks.py',
      exit_code: 0,
      approved_by: 'thaihai-swe',
      structural_status: 'PASS (staleness cleared)'
    }
  },
  context: {
    id: 'context',
    label: 'Context · Slim Transport',
    workflow: 'Bounded Context Pipeline',
    badge: '-77.9% Payload',
    summary: 'Real offline benchmark numbers from tools/assess_quality.py comparing individual calls vs. slim batch transport.',
    logs: [
      { tag: 'BENCH', cls: 't-cyan', text: 'python3 tools/assess_quality.py --benchmark-transport (8-source fixture, 5 repeats)' },
      { tag: 'BASE', cls: 't-slate', text: 'individual_default:  8,726 bytes | 8 calls | median 380.62 ms' },
      { tag: 'BATCH', cls: 't-amber', text: 'batch_default:       6,949 bytes | 1 call  | median  56.07 ms' },
      { tag: 'SLIM', cls: 't-green', text: 'batch_slim (--format slim): 1,925 bytes | 1 call | median 52.86 ms (-77.9% bytes)' },
      { tag: 'BENCH', cls: 't-cyan', text: 'python3 tools/assess_quality.py --benchmark-feature' },
      { tag: 'SLIM', cls: 't-green', text: 'Selected 113 bytes of relevant source text from 3,754 full source bytes (~57.35 ms)' },
      { tag: 'SCOPE', cls: 't-purple', text: 'Offline deterministic benchmark (model_executed: false, actual_model_tokens: NOT_MEASURED)' }
    ],
    diff: [
      { kind: 'h', text: 'Context Transport Comparison (8-Source Synthetic Fixture)' },
      { kind: 'r', text: '- individual_default : 8,726 bytes | 8 subprocess calls | 380.62 ms' },
      { kind: 'c', text: '  batch_default      : 6,949 bytes | 1 subprocess call  |  56.07 ms' },
      { kind: 'a', text: '+ batch_slim         : 1,925 bytes | 1 subprocess call  |  52.86 ms' },
      { kind: 'c', text: '' },
      { kind: 'h', text: 'Skill Boundary Evals (tools/run_skill_evals.py --mode dry-run)' },
      { kind: 'a', text: '+ 16 skills / 52 scenarios -> 52/52 PASS (Python 3.9+ stdlib only)' }
    ],
    receipt: {
      benchmark: 'tools/assess_quality.py --benchmark-transport',
      fixture: '8-source synthetic fixture (5 repeats)',
      individual_default_bytes: 8726,
      batch_slim_bytes: 1925,
      payload_reduction_pct: 77.9,
      feature_selected_bytes: '113 / 3,754',
      model_executed: false,
      actual_model_tokens: 'NOT_MEASURED'
    }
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
      <div class="cb-sim-scenarios" role="tablist" aria-label="Workflow scenarios">
        <button
          v-for="s in Object.values(scenarios)"
          :key="s.id"
          type="button"
          class="cb-pill"
          :class="{ active: activeKey === s.id }"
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
        @click="activeTab = 'terminal'"
      >
        Terminal Trace
      </button>
      <button
        type="button"
        class="cb-tab"
        :class="{ active: activeTab === 'diff' }"
        @click="activeTab = 'diff'"
      >
        Diff / Metrics
      </button>
      <button
        type="button"
        class="cb-tab"
        :class="{ active: activeTab === 'receipt' }"
        @click="activeTab = 'receipt'"
      >
        JSON Ledger Receipt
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

    <pre v-else class="cb-terminal cb-json"><code>{{ JSON.stringify(current.receipt, null, 2) }}</code></pre>
  </div>
</template>
