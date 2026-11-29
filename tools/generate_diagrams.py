#!/usr/bin/env python3
\"\"\"Generate the version-controlled SVG sources for documentation diagrams.\"\"\"
from __future__ import annotations

import argparse
import html
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "docs" / "diagrams" / "source"
WIDTH, HEIGHT = 1600, 1000


DIAGRAMS = [
    ("01-product-overview", "Product overview", "A manual, verifiable engineering harness for AI-assisted delivery.",
     ["Choose a skill", "Supply context", "Produce an artifact", "Run permitted checks", "Review the next step"],
     "Every skill is explicitly invoked by the user.", ["16 focused skills", "Project-owned outputs", "Evidence, not assumptions"]),
    ("02-product-architecture", "Product architecture", "The host, skills, runtime, and project stay in distinct ownership boundaries.",
     ["Coding host", "Selected skill", "Shared contracts", "Local runtime", "Project repository"],
     "The host owns tools and permissions; the project owns its facts and artifacts.", ["No hidden service", "No implicit approval", "Local deterministic utilities"]),
    ("03-full-sdlc-workflow", "Full SDLC workflow", "Use the smallest safe manual route from discovery to release evidence.",
     ["Discover", "Specify", "Design", "Implement", "Verify / release"],
     "Stages are suggested by handoffs, never started automatically.", ["Risk-based routes", "Explicit acceptance", "Independent review"]),
    ("04-skill-catalog", "Skill catalog", "Sixteen skills organize work by outcome rather than by a fixed waterfall.",
     ["Product (2)", "Architecture (2)", "Planning (2)", "Engineering (4)", "Development, quality & system (6)"],
     "Each skill declares its inputs, owned outputs, and next-step suggestions.", ["Manual selection", "Scoped responsibility", "Validated contracts"]),
    ("05-context-engineering-pipeline", "Context engineering pipeline", "Load the minimum authoritative context needed for the selected work.",
     ["Bootstrap sources", "Required sources", "Assess gaps", "Load on demand", "Record provenance"],
     "Context selection is bounded, source-backed, and honest about uncertainty.", ["Freshness checks", "No hidden memory", "Stop when sufficient"]),
    ("06-engineering-lifecycle", "Engineering lifecycle", "Move from a bounded goal to verified, reviewable engineering evidence.",
     ["Define", "Refine", "Design", "Build", "Verify / release"],
     "Lifecycle guidance adapts to the task; it does not authorize automatic chaining.", ["Observable criteria", "Owned work products", "Human decisions remain distinct"]),
    ("07-harness-execution-sequence", "Harness execution sequence", "A selected skill reads its contract, performs scoped work, and records the outcome.",
     ["User invokes", "Host loads skill", "Inspect sources", "Write owned artifact", "Validate / hand off"],
     "Permission to read or write comes from the host and user, not the skill text.", ["One selected skill", "Declared tools", "Resumption-ready handoff"]),
    ("08-skill-input-output-contracts", "Skill input / output contracts", "Contracts make required inputs, conditional inputs, and owned outputs explicit.",
     ["Select skill", "Required inputs", "Conditional inputs", "Procedure", "Owned output"],
     "A missing required source is a blocker, not a reason to fabricate completion.", ["Structured contracts", "Source roles", "Ownership checks"]),
    ("09-context-engineering", "Context engineering", "Prepare relevant, current project information without loading an entire repository.",
     ["Identify goal", "Read mandatory sources", "Resolve conditions", "Inspect targeted code", "Capture uncertainty"],
     "Selected context is a derived view; the repository remains authoritative.", ["Bounded retrieval", "Provenance", "Conflict visibility"]),
    ("10-lifecycle-and-approval-state-machine", "Lifecycle and approval states", "Document status, executed checks, verification, and approval as separate dimensions.",
     ["Draft", "In progress", "Check recorded", "Verified", "Approved by reviewer"],
     "No state transition lets a planned check or document label stand in for evidence.", ["Explicit evidence", "No inferred approval", "Recoverable blockers"]),
    ("11-requirements-traceability-and-change-impact", "Requirements traceability & change impact", "Connect requirements to design, tasks, tests, and recorded evidence.",
     ["Requirement", "Design decision", "Implementation task", "Verification", "Impact review"],
     "Changes identify affected and unknown relationships before stale evidence is reused.", ["Stable identifiers", "Declared links", "Revalidation prompts"]),
    ("12-evidence-verification-and-quality-gates", "Evidence, verification & quality gates", "Quality gates report observed results without granting semantic correctness or approval.",
     ["Plan checks", "Run authorized checks", "Record result", "Assess evidence", "Review release readiness"],
     "PASS is supported by current evidence; missing evidence remains NOT_RUN or blocked.", ["Current evidence", "Independent review", "No forged status"]),
    ("13-requirements-traceability", "Requirements traceability", "A compact map keeps delivery work connected to the reason it exists.",
     ["Requirement ID", "Acceptance criteria", "Design / task", "Test evidence", "Change review"],
     "Traceability is an engineering aid, not a substitute for implementation or review.", ["Clear lineage", "Scoped impact", "Auditable evidence"]),
    ("14-milestone-driven-development", "Milestone-driven development", "Milestones coordinate related work while each work item keeps independent ownership.",
     ["Roadmap", "Milestone", "Work item", "Delivery evidence", "Milestone review"],
     "Changing milestone membership never rewrites or hides canonical work-item records.", ["Dependency visibility", "Independent work IDs", "Release readiness separate"]),
    ("15-knowledge-and-memory-lifecycle", "Knowledge & memory lifecycle", "Project knowledge remains source-backed, reviewable, and safe to supersede.",
     ["Capture finding", "Link source", "Review applicability", "Reuse with context", "Supersede / retire"],
     "Knowledge supports navigation and decisions; it does not become automatic authority.", ["Provenance", "Review triggers", "Data minimization"]),
    ("16-host-integration-and-trust-boundaries", "Host integration & trust boundaries", "The coding host supplies execution capabilities while DevFlow supplies scoped guidance.",
     ["User intent", "Host permissions", "Selected skill", "Local utilities", "Project controls"],
     "Neither a skill nor the runtime can claim a permission the host did not grant.", ["External host", "Explicit tool use", "Project authority"]),
    ("17-with-vs-without-devflow", "With vs. without DevFlow", "DevFlow adds structure and evidence without taking control of the developer workflow.",
     ["Ad hoc request", "Scoped skill", "Source-backed work", "Recorded checks", "Clear handoff"],
     "The value is repeatable engineering practice, not autonomous orchestration.", ["Less ambiguity", "Traceable outputs", "Developer control"]),
    ("18-skills-first-system-architecture", "Skills-first system architecture", "Skills are the user interface; contracts and shared policies keep behavior consistent.",
     ["User", "Explicit skill", "Contract & procedure", "Runtime utility", "Project artifact"],
     "The selected skill is the entry point. It does not invoke a later skill itself.", ["Focused interfaces", "Shared rules", "Local execution"]),
    ("19-installation-and-managed-ownership", "Installation & managed ownership", "Installation tracks only package-owned files and preserves existing project content.",
     ["Preflight", "Detect conflicts", "Install owned files", "Record manifest", "Validate / uninstall safely"],
     "Modified or unowned files block overwrite and removal rather than being replaced.", ["SHA-256 manifest", "Non-overwriting scaffolds", "Safe paths"]),
    ("20-manual-skill-invocation-and-handoff", "Manual skill invocation & handoff", "Each user invocation completes one bounded procedure and records a useful next suggestion.",
     ["User selects", "Load contract", "Resolve context", "Perform procedure", "Write handoff"],
     "The flow stops after the selected skill; a handoff is not an automatic command.", ["One skill at a time", "Explicit next action", "Blocker recording"]),
    ("21-context-engineering-and-assurance", "Context engineering & assurance", "Relevant context and evidence-backed assurance work together without merging their authority.",
     ["Select sources", "Check freshness", "Perform scoped work", "Run checks", "Report findings"],
     "Context tells the skill what to inspect; assurance reports what the evidence supports.", ["Bounded context", "Structural validation", "Honest status"]),
    ("22-artifact-ownership-and-traceability", "Artifact ownership & traceability", "Every primary artifact has an owner, stable references, and a defined place in the project.",
     ["Skill contract", "Owned artifact", "Source lineage", "Verification record", "Handoff / retention"],
     "Ownership avoids silent takeover while traceability makes later review practical.", ["Owner boundaries", "Stable paths", "Source references"]),
    ("23-validation-and-release-toolchain", "Validation & release toolchain", "Use local checks and recorded evidence to prepare a reviewable release decision.",
     ["Package checks", "Artifact checks", "Task / quality checks", "Release review", "Human authorization"],
     "Tools can reject invalid structure but cannot certify human approval or product behavior.", ["Opt-in commands", "Observed outcomes", "Clear limits"]),
    ("24-upgrade-and-reinstallation-lifecycle", "Upgrade & reinstallation lifecycle", "Safe upgrades preserve user changes and make ownership conflicts visible before writing.",
     ["Inspect manifest", "Compare managed files", "Block conflicts", "Apply safe update", "Revalidate"],
     "Reinstallation is controlled replacement of unchanged package-owned files only.", ["No silent overwrite", "Conflict reports", "Recovery path"]),
    ("25-practical-engineering-skill-workflow", "Practical engineering skill workflow", "A feature moves through explicit manual decisions, not an unattended chain of agents.",
     ["Route work", "Specify", "Design / test", "Implement", "Verify & close"],
     "Each transition requires a new user invocation when the next skill is applicable.", ["Appropriate route", "Task evidence", "Reviewable closeout"]),
    ("26-architecture-boundaries-and-non-goals", "Architecture boundaries & non-goals", "DevFlow stays a lightweight local kit instead of becoming an orchestration platform.",
     ["Skills guidance", "Shared policies", "Local runtime", "Project repository", "External host / CI"],
     "No daemon, scheduler, hidden memory store, or autonomous agent runtime is introduced.", ["Offline first", "Zero runtime dependencies", "Clear ownership"]),
    ("27-corebase-devflow-architecture", "CoreBase DevFlow architecture", "A structured manual harness connects developer intent to project-owned, verifiable outputs.",
     ["Developer", "AI coding host", "16 skills", "Python harness", "Target project"],
     "The architecture makes scope, ownership, and verification visible at each boundary.", ["Manual control", "Structured workflow", "Traceable outcomes"]),
    ("28-corebase-devflow-product-overview", "CoreBase DevFlow product overview", "Bring structure, context, traceability, and quality gates to AI-driven delivery.",
     ["Structured SDLC", "Engineering skills", "Context grounded", "Evidence based", "Persistent knowledge"],
     "The product improves repeatability while leaving engineering judgment with people.", ["Practical guidance", "Local project facts", "Reviewable results"]),
    ("29-corebase-devflow-sdlc-infographic", "CoreBase DevFlow SDLC", "A connected view of the full lifecycle, from product discovery to release readiness.",
     ["Product", "Architecture", "Planning", "Engineering", "Development & quality"],
     "Routes may begin where the work requires; no mandatory stage placeholder is created.", ["Adaptive path", "Explicit evidence", "Manual sequencing"]),
    ("30-corebase-devflow-workflow-infographic", "CoreBase DevFlow workflow", "A concise operating model for deliberate, source-aware, verifiable engineering work.",
     ["Choose work", "Load context", "Execute skill", "Validate output", "Decide next action"],
     "Every loop returns control and the next decision to the developer.", ["Smallest safe step", "Recorded findings", "No auto chaining"]),
]


def escape(value: str) -> str:
    return html.escape(value, quote=True)


def lines(value: str, width: int) -> list[str]:
    words = value.split()
    result, current = [], ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if current and len(candidate) > width:
            result.append(current)
            current = word
        else:
            current = candidate
    if current:
        result.append(current)
    return result


def text_block(value: str, x: int, y: int, width: int, size: int, color: str, weight: int = 400, line_height: int | None = None) -> str:
    height = line_height or int(size * 1.3)
    return "".join(
        f'<text x="{x}" y="{y + index * height}" class="copy" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(line)}</text>'
        for index, line in enumerate(lines(value, width))
    )


def render(slug: str, title: str, summary: str, steps: list[str], statement: str, controls: list[str]) -> str:
    number = slug[:2]
    cards = []
    card_width, gap, start_x = 272, 34, 96
    colors = ["#00B8F5", "#4458F7", "#8A4DFF", "#00B98B", "#FF8A3D"]
    for index, step in enumerate(steps):
        x = start_x + index * (card_width + gap)
        if index:
            arrow_x = x - 24
            cards.append(f'<path d="M {arrow_x - 18} 465 H {arrow_x + 18} M {arrow_x + 7} 454 L {arrow_x + 18} 465 L {arrow_x + 7} 476" class="arrow"/>')
        cards.append(f'<g><rect x="{x}" y="350" width="{card_width}" height="230" rx="24" fill="#FFFFFF" filter="url(#shadow)"/>'
                     f'<rect x="{x}" y="350" width="{card_width}" height="10" rx="5" fill="{colors[index]}"/>'
                     f'<circle cx="{x + 42}" cy="406" r="23" fill="{colors[index]}"/>'
                     f'<text x="{x + 42}" y="414" text-anchor="middle" class="number">{index + 1}</text>'
                     f'{text_block(step, x + 28, 470, 22, 25, "#122451", 700, 32)}</g>')
    controls_text = "".join(f'<g transform="translate(0 {index * 48})"><circle cx="{1120}" cy="748" r="8" fill="#00C695"/>{text_block(control, 1140, 756, 31, 21, "#DDE8FF", 500)}</g>' for index, control in enumerate(controls))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">
  <title id="title">CoreBase DevFlow — {escape(title)}</title>
  <desc id="desc">{escape(summary)}</desc>
  <defs>
    <linearGradient id="header" x1="0" x2="1"><stop stop-color="#071D53"/><stop offset="1" stop-color="#173F9C"/></linearGradient>
    <linearGradient id="brand" x1="0" x2="1"><stop stop-color="#17D6DB"/><stop offset="1" stop-color="#3E69FF"/></linearGradient>
    <filter id="shadow" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#17356C" flood-opacity=".14"/></filter>
    <style>.copy{{font-family:Arial,Helvetica,sans-serif}}.number{{font-family:Arial,Helvetica,sans-serif;font-size:23px;font-weight:700;fill:#fff}}.arrow{{stroke:#7591D2;stroke-width:5;fill:none;stroke-linecap:round;stroke-linejoin:round}}</style>
  </defs>
  <rect width="1600" height="1000" fill="#F4F8FF"/>
  <rect x="32" y="32" width="1536" height="936" rx="32" fill="#FFFFFF" stroke="#D7E2F8" stroke-width="2"/>
  <path d="M64 32 H1536 A32 32 0 0 1 1568 64 V220 H32 V64 A32 32 0 0 1 64 32Z" fill="url(#header)"/>
  <path d="M32 220 H1568" stroke="#2D64D6" stroke-width="2"/>
  <rect x="86" y="78" width="58" height="58" rx="14" fill="url(#brand)"/>
  <path d="M101 99 L115 90 L130 99 L115 108 Z M101 112 L115 121 L130 112" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-linejoin="round"/>
  <text x="166" y="104" class="copy" font-size="31" font-weight="700" fill="#FFFFFF">CoreBase <tspan fill="#18D8DC">DevFlow</tspan></text>
  <text x="166" y="134" class="copy" font-size="16" fill="#B9D2FF">STRUCTURED MANUAL ENGINEERING HARNESS</text>
  <text x="1470" y="109" text-anchor="end" class="copy" font-size="20" font-weight="700" fill="#B9D2FF">DIAGRAM {number} / 30</text>
  <text x="92" y="286" class="copy" font-size="44" font-weight="700" fill="#10295E">{escape(title)}</text>
  {text_block(summary, 94, 326, 105, 23, "#50688F", 400, 30)}
  {''.join(cards)}
  <rect x="96" y="660" width="870" height="240" rx="24" fill="#EAF3FF" stroke="#C8DCF8" stroke-width="2"/>
  <text x="136" y="720" class="copy" font-size="19" font-weight="700" fill="#2565C7">CORE PRINCIPLE</text>
  {text_block(statement, 136, 770, 62, 29, "#12336E", 600, 39)}
  <rect x="1010" y="660" width="494" height="240" rx="24" fill="#102A63"/>
  <text x="1060" y="716" class="copy" font-size="19" font-weight="700" fill="#69D7FF">KEY CONTROLS</text>
  {controls_text}
  <text x="92" y="938" class="copy" font-size="16" fill="#7184A7">CoreBase DevFlow documentation • rendered from version-controlled SVG source</text>
</svg>'''


def generate(write: bool) -> list[Path]:
    paths = [OUTPUT / f"{slug}.svg" for slug, *_ in DIAGRAMS]
    if write:
        OUTPUT.mkdir(parents=True, exist_ok=True)
        for path, diagram in zip(paths, DIAGRAMS):
            path.write_text(render(*diagram), encoding="utf-8")
    return paths


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify generated sources are present and current")
    args = parser.parse_args()
    paths = generate(write=not args.check)
    if args.check:
        missing = [path for path in paths if not path.is_file()]
        stale = [path for path, diagram in zip(paths, DIAGRAMS) if path.is_file() and path.read_text(encoding="utf-8") != render(*diagram)]
        if missing or stale:
            for path in missing + stale:
                print(path.relative_to(ROOT))
            return 1
    print(f"{len(paths)} diagram sources {'verified' if args.check else 'generated'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
