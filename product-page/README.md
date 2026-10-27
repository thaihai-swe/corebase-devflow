# CoreBase DevFlow — Product Showcase Page 🚀

> **Repository-Native AI Software Engineering Harness**  
> A high-impact, modern dark product landing page engineered to showcase CoreBase DevFlow on your developer portfolio.

---

## 🌟 Showcase Overview

This page is crafted specifically to serve as a **featured project showcase** for Thai Hai's developer portfolio (`thaihai-swe`). It demonstrates an advanced, production-grade AI system: a **repository-native software engineering harness** that replaces ungrounded AI code generation with AST context compilation, finite-state lifecycle management, and deterministic verification gates.

### Key Highlights Included in the Page:
1. **Interactive Agent Simulator**: Visitors can pick 3 authentic engineering scenarios:
   - `FEAT-001: JWT Auth Delivery with State Machine Gate` (Feature-First Flow)
   - `BUG-402: Upstream Schema Drift & Transitive Invalidation` (Brownfield Flow)
   - `M04-S01: Tool Provider Registry & MCP Dispatch` (Milestone Flow)
2. **Interactive Git Diff & Evidence Inspector**: Switch between real-time execution telemetry logs, synthesized unified diffs, and immutable verification records with exit code 0 proofs and SHA-256 hashes.
3. **16 Modular Skills Catalogue**: Interactive filterable matrix covering all 16 skills across Product, Architecture, Planning, Engineering, Development, Quality, and System domains, complete with modal contracts.
4. **Interactive SDLC Workflows & All 15 Infographics**: Filterable, click-to-zoom gallery featuring all 15 canonical architecture diagrams and master blueprints from `infographics/` (Core Blueprints, Subsystems & Sequences, Lifecycle & Governance).
5. **Runtime Subsystem Deep Dive**: 5-stage interactive inspector exploring Context Engine, Workflow State Machine, Evidence Runner, Traceability Graph, and Tool Providers / MCP.
6. **Rigor Benchmarks Visualizer**: Comparative metrics evaluating Deterministic Gate Pass Rates, Context Hallucination %, Invalidation Accuracy, and Token Savings.
7. **Featured Creator / Portfolio Showcase**: Dedicated profile highlighting **Thai Hai** (`thaihai-swe`), with direct back-links to your main portfolio, GitHub repository, and contact email.
8. **Zero Build Setup Required**: Pure static HTML5 + Tailwind CSS (via CDN) + Vanilla JS + Lucide Icons. Works instantly when opened in any browser or hosted on GitHub Pages.

---

## 📁 File Structure

```text
product-page/
├── index.html       # Main showcase page (Semantic HTML5, Tailwind CDN, Lucide Icons)
├── styles.css       # Custom animations, glassmorphism, glowing accents & dark SaaS theme
├── app.js           # Simulator playback, diffs, evidence, 16 skills, benchmarks & lightbox
└── README.md        # Documentation and deployment guide
```

---

## ⚡ Quick Local Preview

You can preview the page immediately using any of these simple methods:

### Option 1: Built-in Specharness CLI Visualizer (Recommended)
From the repository root:
```bash
python3 -m specharness product-page
```
This automatically starts a local HTTP server and opens your default browser at `http://127.0.0.1:8080/`.

### Option 2: Python HTTP Server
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
