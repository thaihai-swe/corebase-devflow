/**
 * CoreBase DevFlow — Official Product Page & Documentation Engine
 */

document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  initPageMode();
  renderFeaturedBlueprint();
  renderSkillsMatrix('all');
  initSkillFilters();
  renderAllInfographics();
  initWorkflowSimulator();
  initLightbox();
  initCodeCopyButtons();
  initDocsScrollSpy();
});

/* ==============================================================================
   1. THEME SWITCHER
   ============================================================================== */
const THEME_KEY = 'devflow_theme';

function initTheme() {
  const btn = document.getElementById('theme-toggle-btn');
  const root = document.documentElement;
  const stored = localStorage.getItem(THEME_KEY);
  const preferred = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  const activeTheme = stored || preferred;
  root.setAttribute('data-theme', activeTheme);
  updateThemeBtn(activeTheme);

  if (btn) {
    btn.addEventListener('click', () => {
      const cur = root.getAttribute('data-theme') || 'dark';
      const next = cur === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      localStorage.setItem(THEME_KEY, next);
      updateThemeBtn(next);
    });
  }
}

function updateThemeBtn(theme) {
  const btn = document.getElementById('theme-toggle-btn');
  if (btn) {
    btn.textContent = theme === 'dark' ? '☀️' : '🌙';
    btn.title = theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode';
  }
}

/* ==============================================================================
   2. PAGE MODE SWITCHER (PRODUCT VS DOCS)
   ============================================================================== */
const MODE_KEY = 'devflow_page_mode';
const DOC_ANCHORS = [
  'start-here', 'architecture', 'context-engine', 'skills-reference',
  'workflows', 'quality-gates', 'tool-providers', 'target-layout', 'faq'
];

function initPageMode() {
  const root = document.documentElement;
  const modeBtns = document.querySelectorAll('.mode-btn');

  function setMode(mode) {
    root.setAttribute('data-page-mode', mode);
    localStorage.setItem(MODE_KEY, mode);
    modeBtns.forEach(btn => {
      btn.classList.toggle('active', btn.getAttribute('data-mode') === mode);
    });
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  modeBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      const target = btn.getAttribute('data-mode');
      setMode(target);
      history.pushState(null, '', '#' + target);
    });
  });

  // Hash inspection on load
  const hash = (location.hash || '').replace(/^#/, '');
  if (DOC_ANCHORS.includes(hash) || hash === 'docs') {
    setMode('docs');
    if (hash && hash !== 'docs') {
      setTimeout(() => {
        const el = document.getElementById(hash);
        if (el) el.scrollIntoView({ behavior: 'smooth' });
      }, 150);
    }
  } else {
    const stored = localStorage.getItem(MODE_KEY) || 'product';
    setMode(stored);
  }

  window.addEventListener('hashchange', () => {
    const curHash = (location.hash || '').replace(/^#/, '');
    if (DOC_ANCHORS.includes(curHash) || curHash === 'docs') {
      setMode('docs');
    } else if (curHash === 'product') {
      setMode('product');
    }
  });
}

/* ==============================================================================
   3. 16 SKILLS DATA & FILTERING
   ============================================================================== */
const SKILLS_DATA = [
  { id: 'devflow-product-init', name: 'Product Init', phase: 'Product', desc: 'Scaffolds project foundation, detects stack, seeds conventions and glossary.', output: 'docs/00-project/project-context.md', command: 'devflow workspace-apply' },
  { id: 'devflow-product-discover', name: 'Product Discover', phase: 'Product', desc: 'Explores codebase topology, dependencies, brownfield behaviors, and bug causes.', output: 'docs/01-product/product-definition.md', command: 'devflow skill-begin --skill devflow-product-discover' },
  { id: 'devflow-product-define', name: 'Product Define', phase: 'Product', desc: 'Elicits user requirements, user stories, constraints, and acceptance criteria.', output: 'docs/02-requirements/software-requirements.md', command: 'devflow skill-begin --skill devflow-product-define' },
  { id: 'devflow-architecture-design', name: 'Architecture Design', phase: 'Architecture', desc: 'Designs system boundaries, component models, data flows, and trust domains.', output: 'docs/03-architecture/architecture-overview.md', command: 'devflow skill-begin --skill devflow-architecture-design' },
  { id: 'devflow-architecture-decision', name: 'Architecture Decision', phase: 'Architecture', desc: 'Evaluates architectural tradeoffs and records formal immutable ADRs.', output: 'docs/03-architecture/decisions/ADR-*.md', command: 'devflow skill-begin --skill devflow-architecture-decision' },
  { id: 'devflow-planning-roadmap', name: 'Planning Roadmap', phase: 'Planning', desc: 'Structures sequential delivery outcomes, releases, and milestones.', output: 'docs/05-delivery/roadmap.md', command: 'devflow skill-begin --skill devflow-planning-roadmap' },
  { id: 'devflow-planning-milestone', name: 'Planning Milestone', phase: 'Planning', desc: 'Decomposes milestones into scoped, sequenced development steps.', output: 'docs/05-delivery/development-steps/*', command: 'devflow skill-begin --skill devflow-planning-milestone' },
  { id: 'devflow-engineering-specify', name: 'Engineering Specify', phase: 'Engineering', desc: 'Produces feature specifications, contract requirements, and AC definitions.', output: 'artifacts/{id}/feature-specification.md', command: 'devflow skill-begin --skill devflow-engineering-specify' },
  { id: 'devflow-engineering-design', name: 'Engineering Design', phase: 'Engineering', desc: 'Specifies concrete technical designs, interfaces, schemas, and algorithms.', output: 'artifacts/{id}/technical-design.md', command: 'devflow skill-begin --skill devflow-engineering-design' },
  { id: 'devflow-engineering-tests', name: 'Engineering Tests', phase: 'Engineering', desc: 'Drafts test specifications and automated test scenarios mapped to ACs.', output: 'artifacts/{id}/test-specification.md', command: 'devflow skill-begin --skill devflow-engineering-tests' },
  { id: 'devflow-development-tasks', name: 'Development Tasks', phase: 'Planning', desc: 'Breaks designs and tests into atomic work items with DAG dependencies.', output: 'artifacts/{id}/implementation-tasks.md', command: 'devflow skill-begin --skill devflow-development-tasks' },
  { id: 'devflow-development-implement', name: 'Development Implement', phase: 'Engineering', desc: 'Executes tasks, edits code surgically, and runs reproducible unit checks.', output: 'artifacts/{id}/implementation-record.md', command: 'devflow skill-begin --skill devflow-development-implement' },
  { id: 'devflow-quality-verify', name: 'Quality Verify', phase: 'Quality', desc: 'Enforces quality gates with test results, command evidence, and reviews.', output: 'artifacts/{id}/verification-report.md', command: 'devflow run-check / devflow gate' },
  { id: 'devflow-quality-release', name: 'Quality Release', phase: 'Quality', desc: 'Assesses release readiness, audit logs, deployment runbooks, and compatibility.', output: 'docs/07-release-operations/release-readiness.md', command: 'devflow skill-begin --skill devflow-quality-release' },
  { id: 'devflow-system-knowledge', name: 'System Knowledge', phase: 'System', desc: 'Extracts and records durable, source-linked project learnings and heuristics.', output: 'docs/00-project/memory/*', command: 'devflow remember / devflow recall' },
  { id: 'devflow-system-maintain', name: 'System Maintain', phase: 'System', desc: 'Audits harness health, checks route integrity, lines caps, and dependencies.', output: 'Diagnostic Reports', command: 'devflow doctor' }
];

function renderSkillsMatrix(phase) {
  const container = document.getElementById('skills-matrix');
  if (!container) return;
  const items = phase === 'all' ? SKILLS_DATA : SKILLS_DATA.filter(s => s.phase === phase);
  container.innerHTML = items.map(s => `
    <div class="skill-box">
      <div class="skill-box-header">
        <span class="skill-id">${s.id}</span>
        <span class="phase-badge phase-${s.phase.toLowerCase()}">${s.phase}</span>
      </div>
      <p class="skill-desc">${s.desc}</p>
      <div class="skill-footer-meta">
        <div class="row"><span class="label">Output:</span> <span class="val">${s.output}</span></div>
        <div class="row"><span class="label">CLI Trigger:</span> <span class="val">${s.command}</span></div>
      </div>
    </div>
  `).join('');
}

function initSkillFilters() {
  const chips = document.querySelectorAll('.filter-chip');
  chips.forEach(chip => {
    chip.addEventListener('click', () => {
      chips.forEach(c => c.classList.remove('active'));
      chip.classList.add('active');
      renderSkillsMatrix(chip.getAttribute('data-phase'));
    });
  });
}

/* ==============================================================================
   4. INFOGRAPHICS FULL GALLERY & LIGHTBOX
   ============================================================================== */
const ALL_INFOGRAPHICS = [
  { file: '01-product-overview.png', title: '01 — Product Overview & System Context', tag: 'Architecture' },
  { file: '02-product-architecture.png', title: '02 — 5-Layer Core Architecture', tag: 'Topology' },
  { file: '03-full-sdlc-workflow.png', title: '03 — Full SDLC Workflow & Delivery', tag: 'Workflow' },
  { file: '04-skill-catalog.png', title: '04 — 16-Skill Catalog & Handoff Taxonomy', tag: 'Skills Matrix' },
  { file: '05-context-engineering-pipeline.png', title: '05 — Context Engineering & Auto-Delta', tag: 'Context Engine' },
  { file: '06-harness-execution-sequence.png', title: '06 — Runtime Sequence & Execution Loop', tag: 'Runtime' },
  { file: '07-lifecycle-and-approval-state-machine.png', title: '07 — Lifecycle & Approval State Machine', tag: 'Governance' },
  { file: '08-requirements-traceability-and-change-impact.png', title: '08 — Traceability Graph & Change Invalidation', tag: 'Traceability' },
  { file: '09-evidence-verification-and-quality-gates.png', title: '09 — Evidence Verification & Quality Gates', tag: 'Quality Gates' },
  { file: '10-milestone-driven-development.png', title: '10 — Milestone-Driven Development', tag: 'Milestones' },
  { file: '11-knowledge-and-memory-lifecycle.png', title: '11 — Knowledge & Durable Memory Lifecycle', tag: 'Memory' },
  { file: '12-host-integration-and-trust-boundaries.png', title: '12 — Host Integration & Trust Boundaries', tag: 'Host Adapters' },
  { file: 'CoreBase SpecHarness Architecture.png', title: 'CoreBase System Architecture Blueprint', tag: 'Canonical' },
  { file: 'CoreBase SpecHarness Product Overview.png', title: 'CoreBase Product Executive Overview', tag: 'Executive' },
  { file: 'CoreBase SpecHarness SDLC Infographic.png', title: 'Universal AI SDLC Infographic', tag: 'Methodology' }
];

function renderFeaturedBlueprint() {
  const frame = document.getElementById('featured-blueprint-frame');
  if (!frame) return;
  frame.addEventListener('click', () => {
    openLightbox('/infographics/04-skill-catalog.png', '04 — 16-Skill Catalog & Handoff Taxonomy (Featured Blueprint)');
  });
}

function renderAllInfographics() {
  const gallery = document.getElementById('infographics-gallery');
  if (!gallery) return;
  gallery.innerHTML = ALL_INFOGRAPHICS.map(item => `
    <div class="gallery-card" data-src="/infographics/${item.file}" data-title="${item.title}">
      <div class="gallery-thumbnail-wrap">
        <img src="/infographics/${item.file}" alt="${item.title}" loading="lazy">
      </div>
      <div class="gallery-card-body">
        <span class="gallery-card-tag">${item.tag}</span>
        <h4 class="gallery-card-title">${item.title}</h4>
      </div>
    </div>
  `).join('');

  document.querySelectorAll('.gallery-card').forEach(card => {
    card.addEventListener('click', () => {
      openLightbox(card.getAttribute('data-src'), card.getAttribute('data-title'));
    });
  });

  // Enable click to zoom on all in-doc diagrams
  document.querySelectorAll('.doc-diagram-box img').forEach(img => {
    img.addEventListener('click', () => {
      openLightbox(img.src, img.alt || 'Architecture Diagram');
    });
  });
}

function initLightbox() {
  const modal = document.getElementById('lightbox-modal');
  const closeBtn = document.getElementById('lightbox-close');
  if (!modal) return;
  if (closeBtn) closeBtn.addEventListener('click', closeLightbox);
  modal.addEventListener('click', (e) => {
    if (e.target === modal) closeLightbox();
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeLightbox();
  });
}

function openLightbox(src, title) {
  const modal = document.getElementById('lightbox-modal');
  const img = document.getElementById('lightbox-img');
  const caption = document.getElementById('lightbox-caption');
  if (!modal || !img) return;
  img.src = src;
  if (caption) caption.textContent = title;
  modal.classList.add('active');
}

function closeLightbox() {
  const modal = document.getElementById('lightbox-modal');
  if (modal) modal.classList.remove('active');
}

/* ==============================================================================
   5. WORKFLOW SIMULATOR
   ============================================================================== */
const WORKFLOWS = {
  feature_first: ['devflow-engineering-specify', 'devflow-engineering-design', 'devflow-engineering-tests', 'devflow-development-tasks', 'devflow-development-implement', 'devflow-quality-verify'],
  milestone_driven: ['devflow-product-define', 'devflow-architecture-design', 'devflow-planning-roadmap', 'devflow-planning-milestone', 'devflow-engineering-specify', 'devflow-engineering-design', 'devflow-engineering-tests', 'devflow-development-tasks', 'devflow-development-implement', 'devflow-quality-verify'],
  codebase_change: ['devflow-product-discover', 'devflow-engineering-specify', 'devflow-engineering-design', 'devflow-engineering-tests', 'devflow-development-tasks', 'devflow-development-implement', 'devflow-quality-verify']
};

const OPTIONAL_PROFILE_STAGES = {
  lightweight: ['devflow-engineering-design', 'devflow-development-tasks'],
  standard: [],
  comprehensive: []
};

function initWorkflowSimulator() {
  const wfSel = document.getElementById('sim-workflow-select');
  const pfSel = document.getElementById('sim-profile-select');
  const display = document.getElementById('pipeline-display');
  if (!wfSel || !pfSel || !display) return;

  function update() {
    const wf = wfSel.value;
    const pf = pfSel.value;
    const seq = WORKFLOWS[wf] || [];
    const opt = OPTIONAL_PROFILE_STAGES[pf] || [];

    display.innerHTML = seq.map((step, idx) => {
      const isGate = step.includes('verify');
      const isOpt = opt.includes(step);
      const cls = isGate ? 'gate' : (isOpt ? 'optional' : 'required');
      const badgeText = isGate ? 'VERIFICATION GATE' : (isOpt ? 'OPTIONAL' : 'REQUIRED');
      const badgeCls = isGate ? 'gate' : (isOpt ? 'opt' : 'req');
      return `
        <div class="pipeline-step ${cls}">
          <span class="step-idx">Step ${idx + 1}</span>
          <span class="step-name">${step.replace('devflow-', '')}</span>
          <span class="step-badge ${badgeCls}">${badgeText}</span>
        </div>
      `;
    }).join('');
  }

  wfSel.addEventListener('change', update);
  pfSel.addEventListener('change', update);
  update();
}

/* ==============================================================================
   6. CODE COPY BUTTONS
   ============================================================================== */
function initCodeCopyButtons() {
  document.querySelectorAll('pre.code-block, .install-snippet-box').forEach(block => {
    const copyBtn = block.querySelector('.copy-btn');
    if (!copyBtn) return;
    copyBtn.addEventListener('click', () => {
      const code = block.querySelector('code');
      const text = code ? code.innerText : block.innerText;
      navigator.clipboard.writeText(text.trim()).then(() => {
        const orig = copyBtn.textContent;
        copyBtn.textContent = 'Copied!';
        setTimeout(() => { copyBtn.textContent = orig; }, 1800);
      });
    });
  });
}

/* ==============================================================================
   7. DOCS SCROLL SPY
   ============================================================================== */
function initDocsScrollSpy() {
  const links = document.querySelectorAll('.sidebar-link');
  if (!links.length) return;

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const id = entry.target.id;
        links.forEach(l => {
          l.classList.toggle('active', l.getAttribute('href') === '#' + id);
        });
      }
    });
  }, { rootMargin: '-20% 0px -70% 0px' });

  document.querySelectorAll('.doc-section').forEach(sec => observer.observe(sec));
}
