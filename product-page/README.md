# CoreBase DevFlow — Dual-Mode & Dual-Theme Showcase Portal 🚀

> **Repository-Native AI Software Engineering Harness**  
> A high-impact product landing page and complete in-depth documentation portal engineered to showcase CoreBase DevFlow on your developer portfolio (`thaihai-swe`). Supports both **Dark Mode** and **Light Mode**.

---

## 🌟 Dual-Mode & Dual-Theme Overview

This project provides two interconnected developer experiences with full light and dark mode theming in a unified, zero-dependency web application:

1. **✨ Product Showcase Mode (Landing Experience)**:
   - **Modern 3-Zone Header**: Balanced layout featuring brand identity with `v1.0 Candidate` pill on the left, Apple/Linear-style elevated segmented switcher (`Showcase` vs `Documentation`) in the center, and curated navigation with theme toggle and `Launch Simulator ➔` CTA on the right.
   - **5-Layer Architecture Stack**: Visualized from `01-product-overview.png` (`Code` ➔ `Skills` ➔ `Context` ➔ `Harness` ➔ `Knowledge`).
   - **The 6 Orchestration Engines**: Interactive runtime inspector covering Lifecycle Controller, Traceability Graph, Change Impact Engine, Approval & Quality Gates, Evidence Runner, and Context Engine from `02-product-architecture.png`.
   - **Interactive Agent Simulator**: Switch between 3 authentic engineering scenarios (`FEAT-001`, `BUG-402`, `M04-S01`).
   - **Live Telemetry & Diff Inspector**: Inspect simulated agent CLI runs, colorized unified git diffs, and verification receipts.
   - **16 Modular Skills Catalogue**: Interactive filterable matrix covering all 16 skills with input/output/handoff modals.
   - **Interactive SDLC Workflows & All 15 Infographics**: Click-to-zoom gallery featuring all 15 master blueprints with dedicated architectural layer breakdowns in the lightbox modal.
   - **Rigor Benchmarks Visualizer**: Comparative metrics evaluating gate pass rates, context hallucination %, and token savings.
   - **Creator Portfolio Block**: Profile for **Thai Hai** (`thaihai-swe`), linking back to your portfolio and GitHub.

2. **📖 Documentation Portal Mode (Raw HTML Technical Manual)**:
   - **Zero Markdown Runtime Parsing**: Built with clean, native, semantic raw HTML5 components (no `marked.js` or external parser dependencies).
   - **Chapter 1: Getting Started & Quickstart** (`install.sh`, prerequisites, workspace scaffolds, 5-minute lifecycle walkthrough).
   - **Chapter 2: Target Workspace Layout & Ownership** (Full 160-line canonical directory hierarchy, ownership taxonomy `[I]`, `[S]`, `[G]`, `[P]`, `[R]`, folder responsibilities, and 16-skill artifact deliverables).
   - **Chapter 3: CLI Command Directory** (Selected commands grouped by operational domain).
   - **Chapter 4: Architecture & 10 Subsystems** (Subsystem responsibilities, POSIX advisory file locking, atomic replacement, and data flows).
   - **Chapter 5: Workflows & 12-State FSM** (Feature-First flow, Milestone-Driven flow, 12-stage task lifecycle, and cryptographic review protection).
   - **Chapter 6: Configuration & Tool Providers** (`.devflow/project.json` schema v2, trust levels, and MCP registry).
   - **Chapter 7: Verification & Quality Gates** (Exit code 0 standard, deterministic check runner, and whole-project audits).
   - **Deep-Link URL Hash Support**: Seamless navigation via `#docs-workspace-layout`, `#docs-cli`, `#docs-subsystems`, `#docs-workflows`, `#docs-configuration`, `#docs-verification`.
   - **Live Topic Filtering**: Instant client-side search across all documentation titles and commands.

3. **🌓 Dual-Theme Support (Dark & Light Mode)**:
   - **Instant Theme Switching**: One-click Sun/Moon toggle button in both desktop navbar and mobile navigation.
   - **Persistence**: Remembers user choice via `localStorage.getItem('devflow-theme')` with automatic fallback to system OS preference (`prefers-color-scheme`).
   - **Anti-Flicker Boot Script**: Runs before initial paint in `<head>` to prevent white/dark flashes.
   - **Tailored Light Aesthetic**: Clean slate backgrounds (`#F8FAFC`, `#FFFFFF`), deep slate typography (`#0F172A`), soft borders, and high-contrast developer console styling for the terminal simulator.

---

## 📁 File Structure

```text
product-page/
├── index.html       # Dual-mode landing + raw HTML docs portal (Semantic HTML5, Tailwind CDN, Lucide Icons)
├── styles.css       # Dark SaaS theme, glassmorphism, glowing accents, tables & code styles
├── app.js           # Simulator, 16 skills, lightbox, dual-mode router & doc chapter selector
└── README.md        # Documentation and deployment guide
```

---

## ⚡ Quick Local Preview

You can preview the page immediately using any of these simple methods:

### Local Preview: Python HTTP Server
```bash
cd product-page
python3 -m http.server 8000
```
Then visit: [http://localhost:8000](http://localhost:8000)

### Option 3: Direct File Open
Double-click `index.html` in your file explorer, or run in your terminal:
```bash
open product-page/index.html
```

---

## 🌐 Deploy to GitHub Pages in 2 Minutes

Because this showcase is built with pure web standards (zero Node.js/npm dependencies), deploying to GitHub Pages takes under 2 minutes:

### Option A: Host from a Subfolder (`docs/` or `product-page/`)
1. In your GitHub repository settings, go to **Pages** (under "Code and automation").
2. Under **Build and deployment**:
   - **Source**: `Deploy from a branch`
   - **Branch**: `main` / folder: `/ (root)` or `/docs` (if you copy `product-page/` contents to `docs/`).
3. Click **Save**.

### Option B: Deploy as a Dedicated Repository (e.g. `corebase-devflow-showcase`)
```bash
cd product-page
git init
git add .
git commit -m "feat: initial CoreBase DevFlow product showcase"
git branch -M main
git remote add origin https://github.com/thaihai-swe/corebase-devflow-showcase.git
git push -u origin main
```
Then enable GitHub Pages on `corebase-devflow-showcase` (branch: `main`, folder: `/ (root)`).  
Your live showcase will be live at:
`https://thaihai-swe.github.io/corebase-devflow-showcase/`

---

## 🔗 Linking to This Showcase from Your Main Portfolio

On your main portfolio website, you can showcase this project with:

- **Project Title**: CoreBase DevFlow — Repository-Native AI Software Engineering Harness
- **Subtitle**: Deterministic Verification Gates, 16 AI Engineering Skills & AST Context Compiler
- **Tags**: `AI Engineering Harness`, `Deterministic Verification`, `Finite State Machines`, `AST Context Compilers`, `Model Context Protocol (MCP)`, `Python 3.9+`
- **Link**: Point the project card directly to your live showcase URL.

### HTML Card Snippet for Your Portfolio:
```html
<div class="project-card">
  <div class="badge">FEATURED SHOWCASE</div>
  <h3>CoreBase DevFlow</h3>
  <p>Repository-native AI software engineering harness combining 16 modular skills, AST context compilation, and deterministic verification gates.</p>
  <div class="tags">
    <span>Python</span>
    <span>AI Harness</span>
    <span>State Machine</span>
    <span>Verification Gates</span>
  </div>
  <a href="https://thaihai-swe.github.io/corebase-devflow-showcase/" target="_blank">
    View Live Showcase →
  </a>
</div>
```

To update your personal links inside `index.html`:
- Search for `#author` in `index.html` and update the `Return to Main Portfolio` link `href` attribute to your live portfolio URL.
- Update your contact email or social links as desired.
