/**
 * CoreBase DevFlow — Client Application Controller
 * Pure Vanilla JavaScript (ES6). Zero external dependencies.
 */

(function () {
  'use strict';

  // ============================================================================
  // 1. DATA: 16-Skill Catalog Registry
  // ============================================================================
  const SKILLS_DATA = [
    {
      num: "01",
      id: "devflow-product-init",
      name: "devflow-product-init",
      domain: "onboarding",
      domainLabel: "Onboarding",
      desc: "Initializes repository context, verifies layout, and checks DevFlow workspace prerequisites without overwriting existing files.",
      trigger: "New repository adoption or DevFlow runtime setup",
      output: ".devflow/project.json & verified workspace",
      prompt: "Use devflow-product-init to inspect this repository. Establish DevFlow context without deleting, moving, or overwriting existing files."
    },
    {
      num: "02",
      id: "devflow-product-discover",
      name: "devflow-product-discover",
      domain: "onboarding",
      domainLabel: "Onboarding",
      desc: "Extracts existing architecture, operational constraints, and domain terminology from legacy repositories.",
      trigger: "Adopting brownfield projects or onboarding to unfamiliar codebases",
      output: "docs/00-project/project-context.md & discovery notes",
      prompt: "Use devflow-product-discover to analyze existing repository code and documentation. Identify architectural boundaries, core data flows, and active constraints."
    },
    {
      num: "03",
      id: "devflow-product-define",
      name: "devflow-product-define",
      domain: "planning",
      domainLabel: "Planning",
      desc: "Produces product definition, persona definitions, and software requirements specifications.",
      trigger: "Product inception, milestone kickoff, or major capability definition",
      output: "docs/01-product/product-definition.md & SRS",
      prompt: "Use devflow-product-define to establish product requirements and functional specifications. Ensure unambiguous acceptance criteria for all requirements."
    },
    {
      num: "04",
      id: "devflow-architecture-design",
      name: "devflow-architecture-design",
      domain: "planning",
      domainLabel: "Planning",
      desc: "Defines system-wide component topologies, trust boundaries, and Mermaid architectural diagrams.",
      trigger: "System initialization, cross-cutting capability addition, or structural refactor",
      output: "docs/03-architecture/architecture-overview.md",
      prompt: "Use devflow-architecture-design to model system subsystems, interfaces, data flows, and security trust boundaries."
    },
    {
      num: "05",
      id: "devflow-architecture-decision",
      name: "devflow-architecture-decision",
      domain: "planning",
      domainLabel: "Planning",
      desc: "Authors structured Architecture Decision Records (ADRs) with context, options considered, and trade-offs.",
      trigger: "Irreversible technology selections, data persistence choices, or framework changes",
      output: "docs/03-architecture/decisions/ADR-*.md",
      prompt: "Use devflow-architecture-decision to draft an Architecture Decision Record. Articulate decision context, alternatives evaluated, trade-offs, and consequences."
    },
    {
      num: "06",
      id: "devflow-planning-roadmap",
      name: "devflow-planning-roadmap",
      domain: "planning",
      domainLabel: "Planning",
      desc: "Constructs multi-milestone strategic delivery roadmaps (M0 through Mn) with dependency graphs.",
      trigger: "Project kick-off or cross-milestone re-planning",
      output: "docs/05-delivery/roadmap.md",
      prompt: "Use devflow-planning-roadmap to establish milestone ordering, delivery scope boundaries, and cross-milestone dependencies."
    },
    {
      num: "07",
      id: "devflow-planning-milestone",
      name: "devflow-planning-milestone",
      domain: "planning",
      domainLabel: "Planning",
      desc: "Decomposes a specific milestone into atomic, sequential development steps (e.g. M04-S01..S05).",
      trigger: "Starting a milestone delivery phase",
      output: "docs/05-delivery/development-steps/M*-S*.md",
      prompt: "Use devflow-planning-milestone to decompose this milestone into discrete, sequentially verifiable development steps with clear entry and exit criteria."
    },
    {
      num: "08",
      id: "devflow-engineering-specify",
      name: "devflow-engineering-specify",
      domain: "delivery",
      domainLabel: "Delivery",
      desc: "Produces implementation-ready feature specifications with traceable acceptance criteria.",
      trigger: "Kickoff of any standalone feature or milestone development step",
      output: "artifacts/{work-id}/feature-specification.md",
      prompt: "Use devflow-engineering-specify to produce the feature specification. Define functional contracts, error models, and traceable acceptance criteria."
    },
    {
      num: "09",
      id: "devflow-engineering-design",
      name: "devflow-engineering-design",
      domain: "delivery",
      domainLabel: "Delivery",
      desc: "Formulates technical design contracts matching the approved feature specification.",
      trigger: "Following approved feature specification",
      output: "artifacts/{work-id}/technical-design.md",
      prompt: "Use devflow-engineering-design to create the technical design contract. Detail component interactions, data schemas, algorithmic logic, and error boundaries."
    },
    {
      num: "10",
      id: "devflow-engineering-tests",
      name: "devflow-engineering-tests",
      domain: "delivery",
      domainLabel: "Delivery",
      desc: "Formulates comprehensive acceptance test matrices (positive, negative, boundary, security). Tests start as NOT_RUN.",
      trigger: "Following approved technical design",
      output: "artifacts/{work-id}/test-specification.md",
      prompt: "Use devflow-engineering-tests to define complete test scenarios covering every acceptance criterion. Set test states to NOT_RUN until executed."
    },
    {
      num: "11",
      id: "devflow-development-tasks",
      name: "devflow-development-tasks",
      domain: "delivery",
      domainLabel: "Delivery",
      desc: "Breaks technical designs into ordered implementation tasks with explicit test references and dependencies.",
      trigger: "Following approved test specification",
      output: "artifacts/{work-id}/implementation-tasks.md",
      prompt: "Use devflow-development-tasks to break implementation work into sequential coding tasks with dependencies, file targets, and verification checks."
    },
    {
      num: "12",
      id: "devflow-development-implement",
      name: "devflow-development-implement",
      domain: "delivery",
      domainLabel: "Delivery",
      desc: "Executes coding tasks, writes application source and tests, and logs modifications.",
      trigger: "Following approved tasks checklist",
      output: "Source code, unit tests, and implementation-record.md",
      prompt: "Use devflow-development-implement to implement the approved tasks. Modify designated files, run checks, and log all changes into implementation-record.md."
    },
    {
      num: "13",
      id: "devflow-quality-verify",
      name: "devflow-quality-verify",
      domain: "delivery",
      domainLabel: "Delivery",
      desc: "Executes automated verification suite and enforces strict quality gates on evidence files.",
      trigger: "Following implementation completion",
      output: "artifacts/{work-id}/verification-report.md",
      prompt: "Use devflow-quality-verify to evaluate recorded evidence. Enforce PASS/FAIL/BLOCKED criteria and verify test execution against current source revision."
    },
    {
      num: "14",
      id: "devflow-quality-release",
      name: "devflow-quality-release",
      domain: "governance",
      domainLabel: "Governance",
      desc: "Assesses release readiness across completed milestones, compatibility matrices, and security gates.",
      trigger: "Preparing an official milestone release or production candidate",
      output: "docs/07-release-operations/release-readiness.md",
      prompt: "Use devflow-quality-release to evaluate release readiness for the designated scope. Check all evidence files, compatibility constraints, and outstanding blockers."
    },
    {
      num: "15",
      id: "devflow-system-knowledge",
      name: "devflow-system-knowledge",
      domain: "governance",
      domainLabel: "Governance",
      desc: "Curates durable engineering lessons, verified patterns, and source-backed system memory.",
      trigger: "Following bug resolutions, refactors, or milestone completion",
      output: "docs/00-project/memory/lessons-learned.md",
      prompt: "Use devflow-system-knowledge to distill verified lessons and patterns into durable project memory without storing unverified speculation."
    },
    {
      num: "16",
      id: "devflow-system-maintain",
      name: "devflow-system-maintain",
      domain: "governance",
      domainLabel: "Governance",
      desc: "Audits DevFlow installation integrity, checksum manifests, and repair drift across managed files.",
      trigger: "Runtime diagnostics, harness upgrades, or periodic integrity checks",
      output: "Integrity audit report & repair operations",
      prompt: "Use devflow-system-maintain to verify installation checksums, detect orphaned files, and validate harness configuration integrity."
    }
  ];

  // ============================================================================
  // 2. DATA: Workflow Simulator Sequences
  // ============================================================================
  const WORKFLOWS_DATA = {
    "feature-first": {
      name: "Feature-First Workflow",
      desc: "Direct, fast SDLC path for standalone capabilities without multi-milestone planning overhead.",
      steps: [
        {
          num: "Step 1",
          title: "Feature Specification",
          skill: "devflow-engineering-specify",
          input: "User requirement, project context, existing code",
          output: "artifacts/FEAT-001/feature-specification.md",
          gate: "Traceable Acceptance Criteria (AC-01..AC-n) defined",
          status: "READY"
        },
        {
          num: "Step 2",
          title: "Technical Design",
          skill: "devflow-engineering-design",
          input: "Approved feature specification, architecture overview",
          output: "artifacts/FEAT-001/technical-design.md",
          gate: "Interfaces and schemas trace directly to ACs",
          status: "READY"
        },
        {
          num: "Step 3",
          title: "Test Specification",
          skill: "devflow-engineering-tests",
          input: "Approved technical design",
          output: "artifacts/FEAT-001/test-specification.md",
          gate: "All test cases initialized as NOT_RUN",
          status: "NOT_RUN"
        },
        {
          num: "Step 4",
          title: "Implementation Tasks",
          skill: "devflow-development-tasks",
          input: "Approved test specification",
          output: "artifacts/FEAT-001/implementation-tasks.md",
          gate: "Ordered task breakdown with file targets",
          status: "READY"
        },
        {
          num: "Step 5",
          title: "Code & Tests",
          skill: "devflow-development-implement",
          input: "Tasks checklist, target codebase",
          output: "Source files, executable unit tests, implementation-record.md",
          gate: "Code compiles; automated unit tests execute locally",
          status: "EXECUTED"
        },
        {
          num: "Step 6",
          title: "Verification Gate",
          skill: "devflow-quality-verify",
          input: "Test results, source commit revision, evidence files",
          output: "artifacts/FEAT-001/verification-report.md",
          gate: "Automated gate evaluates evidence: 100% PASS required",
          status: "PASS"
        }
      ]
    },
    "milestone-driven": {
      name: "Milestone-Driven Workflow",
      desc: "Structured enterprise progression for large products with multi-step milestones (e.g. M04-S01..S05).",
      steps: [
        {
          num: "Step 1",
          title: "Strategic Roadmap",
          skill: "devflow-planning-roadmap",
          input: "Product definition, business priorities",
          output: "docs/05-delivery/roadmap.md",
          gate: "Milestones M0..Mn mapped with dependency graph",
          status: "APPROVED"
        },
        {
          num: "Step 2",
          title: "Milestone Scoping",
          skill: "devflow-planning-milestone",
          input: "Roadmap milestone entry",
          output: "docs/02-requirements/milestone-requirements/ & development-steps/",
          gate: "Milestone broken down into atomic dev steps (M04-S01..S05)",
          status: "APPROVED"
        },
        {
          num: "Step 3",
          title: "Step Delivery Cycle",
          skill: "devflow-engineering-specify → implement",
          input: "Development step scope (e.g. M04-S01)",
          output: "artifacts/M04-S01-*/ deliverable bundle",
          gate: "Six-stage delivery cycle executed per development step",
          status: "EXECUTED"
        },
        {
          num: "Step 4",
          title: "Step Verification",
          skill: "devflow-quality-verify",
          input: "Step test evidence",
          output: "artifacts/M04-S01-*/verification-report.md",
          gate: "Step gate checks pass; step marked ACCEPTED",
          status: "PASS"
        },
        {
          num: "Step 5",
          title: "Release Assessment",
          skill: "devflow-quality-release",
          input: "All completed milestone steps, compatibility matrix, security review",
          output: "docs/07-release-operations/release-readiness.md",
          gate: "Formal Go/No-Go release criteria verified",
          status: "GO"
        }
      ]
    },
    "brownfield": {
      name: "Existing Codebase Change",
      desc: "Disciplined modification cycle with automatic downstream invalidation detection.",
      steps: [
        {
          num: "Step 1",
          title: "Repository Inspection",
          skill: "devflow-product-discover",
          input: "Target legacy codebase",
          output: "docs/00-project/project-context.md",
          gate: "Existing conventions, tech stack, and boundaries documented",
          status: "VERIFIED"
        },
        {
          num: "Step 2",
          title: "Change Impact Analysis",
          skill: "specharness context & traceability engine",
          input: "Modified requirement or source file",
          output: "Impact matrix of affected downstream artifacts",
          gate: "Downstream artifacts marked BLOCKED/STALE",
          status: "BLOCKED"
        },
        {
          num: "Step 3",
          title: "Delta Specification",
          skill: "devflow-engineering-specify",
          input: "Change request, existing contracts",
          output: "Updated feature-specification.md",
          gate: "Contract delta verified against parent requirements",
          status: "READY"
        },
        {
          num: "Step 4",
          title: "Regression Re-verification",
          skill: "devflow-quality-verify",
          input: "Executed regression suite results",
          output: "Updated verification-report.md",
          gate: "Invalidation cleared; full regression suite PASS",
          status: "PASS"
        }
      ]
    }
  };

  // ============================================================================
  // 3. THEME CONTROLLER (Light / Dark)
  // ============================================================================
  function initTheme() {
    const savedTheme = localStorage.getItem('devflow_theme');
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    const initialTheme = savedTheme || (prefersDark ? 'dark' : 'light');

    applyTheme(initialTheme);

    const toggleBtns = document.querySelectorAll('.theme-toggle-btn');
    toggleBtns.forEach(btn => {
      btn.addEventListener('click', function () {
        const current = document.documentElement.getAttribute('data-theme') || 'dark';
        const next = current === 'dark' ? 'light' : 'dark';
        applyTheme(next);
      });
    });
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('devflow_theme', theme);

    const toggleBtns = document.querySelectorAll('.theme-toggle-btn');
    toggleBtns.forEach(btn => {
      if (theme === 'dark') {
        btn.innerHTML = '☀️ Light Mode';
        btn.setAttribute('title', 'Switch to light mode');
      } else {
        btn.innerHTML = '🌙 Dark Mode';
        btn.setAttribute('title', 'Switch to dark mode');
      }
    });
  }

  // ============================================================================
  // 4. DOCUMENTATION READER CONTROLLER
  // ============================================================================
  function initDocReader() {
    const navItems = document.querySelectorAll('.docs-nav-item');
    const articles = document.querySelectorAll('.doc-article');
    const searchInput = document.getElementById('docsSearchInput');
    if (!articles || articles.length === 0) return;

    function showArticle(articleId) {
      const cleanId = articleId.replace(/^#/, '').replace(/^docs\//, '');
      const targetArt = document.getElementById(cleanId);
      const targetNav = document.querySelector(`.docs-nav-item[data-target="${cleanId}"]`);

      if (targetArt) {
        articles.forEach(art => art.classList.remove('active'));
        navItems.forEach(item => item.classList.remove('active'));

        targetArt.classList.add('active');
        if (targetNav) targetNav.classList.add('active');
        history.replaceState(null, null, `#${cleanId}`);
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }
    }

    navItems.forEach(item => {
      item.addEventListener('click', function (e) {
        e.preventDefault();
        const targetId = this.dataset.target;
        showArticle(targetId);
      });
    });

    // Hash check on load
    if (window.location.hash) {
      showArticle(window.location.hash);
    } else if (articles.length > 0) {
      showArticle(articles[0].id);
    }

    window.addEventListener('hashchange', function () {
      if (window.location.hash) {
        showArticle(window.location.hash);
      }
    });

    // Search filter
    if (searchInput) {
      searchInput.addEventListener('input', function () {
        const query = this.value.trim().toLowerCase();
        navItems.forEach(item => {
          const text = item.textContent.toLowerCase();
          if (text.includes(query)) {
            item.style.display = 'block';
          } else {
            item.style.display = 'none';
          }
        });
      });
    }
  }

  // ============================================================================
  // 5. SKILL EXPLORER COMPONENT
  // ============================================================================
  function initSkillExplorer() {
    const grid = document.getElementById('skillsGrid');
    const filterTabs = document.querySelectorAll('.filter-tab');
    if (!grid) return;

    function renderSkills(domainFilter) {
      grid.innerHTML = '';
      const filtered = domainFilter === 'all'
        ? SKILLS_DATA
        : SKILLS_DATA.filter(s => s.domain === domainFilter);

      filtered.forEach(skill => {
        const card = document.createElement('div');
        card.className = 'skill-card';
        card.innerHTML = `
          <div class="skill-header">
            <span class="skill-domain-pill">${escapeHtml(skill.domainLabel)}</span>
            <span class="skill-num">#${skill.num}</span>
          </div>
          <div class="skill-name">${escapeHtml(skill.name)}</div>
          <div class="skill-desc">${escapeHtml(skill.desc)}</div>
          <div class="skill-meta">
            <div><strong>Trigger:</strong> ${escapeHtml(skill.trigger)}</div>
            <div style="margin-top: 4px;"><strong>Output:</strong> <code>${escapeHtml(skill.output)}</code></div>
          </div>
          <button class="btn-secondary" style="margin-top: 1rem; padding: 6px 12px; font-size: 0.8rem; width: 100%; justify-content: center;" data-skill-id="${skill.id}">
            View Agent Prompt
          </button>
        `;

        card.querySelector('button').addEventListener('click', (e) => {
          e.stopPropagation();
          showPromptModal(skill);
        });

        grid.appendChild(card);
      });
    }

    filterTabs.forEach(tab => {
      tab.addEventListener('click', function () {
        filterTabs.forEach(t => t.classList.remove('active'));
        this.classList.add('active');
        renderSkills(this.dataset.filter);
      });
    });

    renderSkills('all');
  }

  function showPromptModal(skill) {
    const modal = document.getElementById('lightboxModal');
    const modalImgWrap = modal.querySelector('.modal-img-wrap');
    const modalTitle = document.getElementById('modalTitle');
    const modalDesc = document.getElementById('modalDesc');

    modalTitle.textContent = `${skill.name} — Recommended Agent Instruction`;
    modalDesc.textContent = `Canonical deliverable: ${skill.output}`;

    modalImgWrap.innerHTML = `
      <div style="width: 100%; max-width: 760px; text-align: left;">
        <p style="font-size: 0.9rem; color: var(--text-sub); margin-bottom: 0.75rem;">
          Send the following standardized prompt instruction to your AI coding assistant:
        </p>
        <div style="background-color: var(--bg-canvas); border: 1px solid var(--border-subtle); border-radius: var(--radius-md); padding: 1.25rem; font-family: var(--font-mono); font-size: 0.85rem; color: #38bdf8; line-height: 1.6; position: relative;">
          <pre style="white-space: pre-wrap; margin: 0;">${escapeHtml(skill.prompt)}</pre>
          <button class="btn-primary" style="position: absolute; top: 10px; right: 10px; padding: 4px 10px; font-size: 0.75rem;" id="copyPromptBtn">Copy Prompt</button>
        </div>
      </div>
    `;

    modal.classList.add('active');

    document.getElementById('copyPromptBtn').addEventListener('click', function () {
      copyToClipboard(skill.prompt);
      showToast('Prompt copied to clipboard!');
    });
  }

  // ============================================================================
  // 6. WORKFLOW SIMULATOR COMPONENT
  // ============================================================================
  function initWorkflowSimulator() {
    const wfButtons = document.querySelectorAll('.sim-wf-btn');
    const stepperContainer = document.getElementById('simStepper');
    const detailPane = document.getElementById('simDetailPane');
    if (!stepperContainer || !detailPane) return;

    let currentWfKey = 'feature-first';
    let currentStepIdx = 0;

    function renderWorkflow(wfKey) {
      currentWfKey = wfKey;
      currentStepIdx = 0;
      const wf = WORKFLOWS_DATA[wfKey];

      stepperContainer.innerHTML = '';
      wf.steps.forEach((step, idx) => {
        const stepPill = document.createElement('div');
        stepPill.className = `sim-step-pill ${idx === 0 ? 'active' : ''}`;
        stepPill.innerHTML = `
          <span class="step-idx">${step.num}</span>
          <span class="step-title">${escapeHtml(step.title)}</span>
        `;
        stepPill.addEventListener('click', () => {
          document.querySelectorAll('.sim-step-pill').forEach(p => p.classList.remove('active'));
          stepPill.classList.add('active');
          renderStepDetail(wf.steps[idx]);
        });
        stepperContainer.appendChild(stepPill);
      });

      renderStepDetail(wf.steps[0]);
    }

    function renderStepDetail(step) {
      detailPane.innerHTML = `
        <div class="sim-pane-header">
          <div>
            <span style="font-size: 0.8rem; font-family: var(--font-mono); color: var(--accent-blue);">${step.num}</span>
            <h3 style="font-size: 1.35rem; font-weight: 700; color: var(--text-main);">${escapeHtml(step.title)}</h3>
          </div>
          <span class="sim-step-badge">${step.status}</span>
        </div>
        <p style="font-size: 0.95rem; color: var(--text-sub); margin-bottom: 1rem;">
          <strong>Responsible Skill:</strong> <code>${escapeHtml(step.skill)}</code>
        </p>
        <div class="sim-grid-2">
          <div class="sim-box-col">
            <h4>Inputs & Preconditions</h4>
            <ul>
              <li>${escapeHtml(step.input)}</li>
              <li>Workspace lock checked and fingerprint verified</li>
            </ul>
          </div>
          <div class="sim-box-col">
            <h4>Outputs & Gate Validation</h4>
            <ul>
              <li><strong>Deliverable:</strong> <code>${escapeHtml(step.output)}</code></li>
              <li><strong>Gate Rule:</strong> ${escapeHtml(step.gate)}</li>
            </ul>
          </div>
        </div>
      `;
    }

    wfButtons.forEach(btn => {
      btn.addEventListener('click', function () {
        wfButtons.forEach(b => b.classList.remove('active'));
        this.classList.add('active');
        renderWorkflow(this.dataset.wf);
      });
    });

    renderWorkflow('feature-first');
  }

  // ============================================================================
  // 7. INFOGRAPHICS LIGHTBOX MODAL
  // ============================================================================
  function initInfographicsModal() {
    const modal = document.getElementById('lightboxModal');
    const closeBtn = document.getElementById('lightboxCloseBtn');
    const cards = document.querySelectorAll('.infographic-card');
    if (!modal) return;

    cards.forEach(card => {
      card.addEventListener('click', function () {
        const imgSrc = this.dataset.src;
        const title = this.querySelector('.infographic-title').textContent;
        const desc = this.querySelector('.infographic-desc').textContent;

        const modalImgWrap = modal.querySelector('.modal-img-wrap');
        const modalTitle = document.getElementById('modalTitle');
        const modalDesc = document.getElementById('modalDesc');

        modalTitle.textContent = title;
        modalDesc.textContent = desc;

        modalImgWrap.innerHTML = `
          <img src="${imgSrc}" alt="${escapeHtml(title)}" class="modal-img" onerror="if(!this.dataset.fallback){this.dataset.fallback='1';this.src='../infographics/'+this.src.split('/').pop();}">
        `;

        modal.classList.add('active');
        document.body.style.overflow = 'hidden';
      });
    });

    function closeModal() {
      modal.classList.remove('active');
      document.body.style.overflow = '';
    }

    if (closeBtn) closeBtn.addEventListener('click', closeModal);

    modal.addEventListener('click', function (e) {
      if (e.target === modal || e.target.classList.contains('modal-img-wrap')) {
        closeModal();
      }
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && modal.classList.contains('active')) {
        closeModal();
      }
    });
  }

  // ============================================================================
  // 6. QUICKSTART TERMINAL CONTROLLER
  // ============================================================================
  function initQuickstart() {
    const tabs = document.querySelectorAll('.qs-tab');
    const terminalCode = document.getElementById('terminalCode');
    const copyBtn = document.getElementById('terminalCopyBtn');

    const COMMANDS = {
      agents: "# 1. Install DevFlow for OpenAI Codex / .agents\nbash install.sh --host .agents\n\n# 2. Run system diagnostic check\n./.devflow/devflow doctor --root .\n\n# 3. Verify installed skills\npython3 -m specharness skills",
      claude: "# 1. Install DevFlow for Claude Code / .claude\nbash install.sh --host .claude\n\n# 2. Run system diagnostic check\n./.devflow/devflow doctor --root .\n\n# 3. Verify installed skills\npython3 -m specharness skills",
      cursor: "# 1. Install DevFlow for Cursor / .cursor\nbash install.sh --host .cursor\n\n# 2. Run system diagnostic check\n./.devflow/devflow doctor --root .\n\n# 3. Verify installed skills\npython3 -m specharness skills"
    };

    tabs.forEach(tab => {
      tab.addEventListener('click', function () {
        tabs.forEach(t => t.classList.remove('active'));
        this.classList.add('active');
        const host = this.dataset.host;
        if (terminalCode && COMMANDS[host]) {
          terminalCode.textContent = COMMANDS[host];
        }
      });
    });

    if (copyBtn && terminalCode) {
      copyBtn.addEventListener('click', function () {
        copyToClipboard(terminalCode.textContent);
        showToast('Install commands copied to clipboard!');
      });
    }
  }

  // ============================================================================
  // 7. UTILITIES (Toast, Clipboard, Escape)
  // ============================================================================
  function copyToClipboard(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).catch(() => {
        fallbackCopy(text);
      });
    } else {
      fallbackCopy(text);
    }
  }

  function fallbackCopy(text) {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try {
      document.execCommand('copy');
    } catch (e) {
      console.warn('Copy failed', e);
    }
    document.body.removeChild(ta);
  }

  function showToast(message) {
    let toast = document.getElementById('toastMsg');
    if (!toast) {
      toast = document.createElement('div');
      toast.id = 'toastMsg';
      toast.className = 'toast-msg';
      document.body.appendChild(toast);
    }
    toast.textContent = message;
    toast.classList.add('show');
    setTimeout(() => {
      toast.classList.remove('show');
    }, 2500);
  }

  function escapeHtml(str) {
    if (!str) return '';
    return str
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  // ============================================================================
  // Initialization on DOM Ready
  // ============================================================================
  document.addEventListener('DOMContentLoaded', function () {
    initTheme();
    initSkillExplorer();
    initWorkflowSimulator();
    initInfographicsModal();
    initDocReader();
    initQuickstart();
  });

})();
