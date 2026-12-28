import { createHash } from 'node:crypto';
import { defineConfig } from 'vitepress';

const GITHUB_URL = 'https://github.com/thaihai-swe/corebase-devflow';
const DESCRIPTION = 'Keep specifications, implementation and verification evidence together in your repository with Codex, Claude Code or OpenCode.';
const SITE_BASE = process.env.SITE_BASE ?? '/corebase-devflow/';
const SITE_ORIGIN = 'https://thaihai-swe.github.io';
const OG_IMAGE = `${SITE_ORIGIN}${SITE_BASE}visualizations/01-product/01-product-overview.webp`;

export default defineConfig({
  title: 'CoreBase DevFlow',
  description: DESCRIPTION,
  base: SITE_BASE,
  cleanUrls: true,
  lastUpdated: true,

  head: [
    ['link', { rel: 'icon', type: 'image/svg+xml', href: `${SITE_BASE}logo.svg` }],
    ['meta', { name: 'theme-color', content: '#0f766e' }],
    ['meta', { property: 'og:type', content: 'website' }],
    ['meta', { property: 'og:site_name', content: 'CoreBase DevFlow' }],
    ['meta', { property: 'og:title', content: 'CoreBase DevFlow — Repository-Native AI Engineering Harness' }],
    [
      'meta',
      {
        property: 'og:description',
        content: DESCRIPTION,
      },
    ],
    ['meta', { property: 'og:image', content: OG_IMAGE }],
    ['meta', { name: 'twitter:card', content: 'summary_large_image' }],
    ['meta', { name: 'twitter:title', content: 'CoreBase DevFlow — Repository-Native AI Engineering Harness' }],
    [
      'meta',
      {
        name: 'twitter:description',
        content: DESCRIPTION,
      },
    ],
    ['meta', { name: 'twitter:image', content: OG_IMAGE }],
  ],

  markdown: {
    config(md) {
      const fence = md.renderer.rules.fence!;
      md.renderer.rules.fence = (tokens, idx, options, env, renderer) => {
        const token = tokens[idx];
        // Custom artifact fences are JSON; Git attributes use plain text.
        if (token.info.trim() === 'devflow-context-json') token.info = 'json';
        if (token.info.trim() === 'gitattributes') token.info = 'text';
        if (token.info.trim() !== 'mermaid') return fence(tokens, idx, options, env, renderer);
        const id = createHash('sha256').update(token.content).digest('hex');
        return `<FlowDiagram id="${id}" encoded="${encodeURIComponent(token.content)}" />\n`;
      };
    },
  },

  themeConfig: {
    logo: '/logo.svg',
    siteTitle: 'CoreBase DevFlow',

    nav: [
      { text: 'Quickstart', link: '/docs/quickstart' },
      {
        text: 'Docs', link: '/docs/',
        activeMatch: '^/docs/(?!quickstart|examples/|engineering/|evaluation/|guides/(full-architecture|what-makes-devflow-different))',
      },
      { text: 'Examples', link: '/docs/examples/', activeMatch: '^/docs/examples/' },
      {
        text: 'Engineering',
        activeMatch: '^/(case-study|visualizations|docs/(engineering/|evaluation/|guides/(full-architecture|what-makes-devflow-different)))',
        items: [
          { text: 'How DevFlow works', link: '/docs/guides/what-makes-devflow-different' },
          { text: 'Architecture & workflows', link: '/docs/guides/full-architecture' },
          { text: 'Architecture diagrams', link: '/visualizations' },
          { text: 'Case study', link: '/case-study' },
          { text: 'Evaluation methods', link: '/docs/evaluation/' },
          { text: 'Contributor guide', link: '/docs/engineering/' },
        ],
      },
    ],

    sidebar: {
      '/docs/': [
        {
          text: 'Start Here',
          items: [
            { text: 'Quickstart (5-min)', link: '/docs/quickstart' },
            { text: 'Walk Through a Change', link: '/docs/guides/first-workflow' },
            { text: 'Start a Change', link: '/#advisor' },
            { text: 'Documentation Index', link: '/docs/' },
          ],
        },
        {
          text: 'Setup and Training',
          items: [
            { text: 'Introduction', link: '/docs/guides/introduction' },
            { text: 'Installation & Setup', link: '/docs/guides/installation-and-setup' },
            { text: 'Host Compatibility', link: '/docs/guides/hosts/' },
            { text: 'Writing Effective Inputs', link: '/docs/guides/writing-effective-inputs' },
            { text: 'Troubleshooting', link: '/docs/guides/troubleshooting' },
            { text: 'Hands-on Workshop', link: '/docs/guides/workshop' },
            { text: 'Onboarding Guide (16 Skills)', link: '/docs/guides/onboarding' },
            { text: '1-Page Cheat Sheet', link: '/docs/guides/cheat-sheet' },
          ],
        },
        {
          text: 'Engineering Guides',
          items: [
            { text: 'What Makes DevFlow Different?', link: '/docs/guides/what-makes-devflow-different' },
            { text: 'Factory and Harness Architecture', link: '/docs/guides/architecture-overview' },
            { text: 'Full Architecture, Design & Workflow', link: '/docs/guides/full-architecture' },
            { text: 'Specification-Driven Development', link: '/docs/guides/specification-driven-development' },
            { text: 'Adaptive Work', link: '/docs/guides/adaptive-work' },
            { text: 'Workflow Playbook', link: '/docs/guides/workflows' },
            { text: 'Context & Memory', link: '/docs/guides/context-and-memory' },
            { text: 'Living Knowledge', link: '/docs/guides/living-knowledge' },
            { text: 'Reliable Execution', link: '/docs/guides/reliable-execution' },
            { text: 'Session Recovery', link: '/docs/guides/session-management' },
            { text: 'Engineering Assurance', link: '/docs/guides/engineering-assurance' },
            { text: 'AI Software Factory for Teams', link: '/docs/guides/team-adoption' },
            { text: 'Governed AI Software Factory', link: '/docs/guides/governed-factory' },
            { text: 'Factory Operations', link: '/docs/guides/factory-operations' },
            { text: 'Worked Examples', link: '/docs/examples/' },
            { text: 'CLI Cookbook', link: '/docs/guides/cli-cookbook' },
            { text: 'Evaluation Methodology', link: '/docs/evaluation/' },
            { text: 'Live Pilot Evaluation', link: '/docs/guides/live-pilot-evaluation' },
          ],
        },
        {
          text: 'Reference',
          items: [
            { text: 'Workflow Routing', link: '/docs/reference/workflow-routing' },
            { text: 'Diagnostics & Lifecycle', link: '/docs/reference/diagnostics' },
            { text: 'Skills Catalog (16)', link: '/docs/reference/skills' },
            { text: 'CLI & Python API', link: '/docs/reference/cli-and-api' },
            { text: 'Skill Update Matrix', link: '/docs/reference/skill-update-matrix' },
            { text: 'Skill Reading Matrix', link: '/docs/reference/skill-document-matrix' },
            { text: 'Target Project Structure', link: '/docs/reference/target-project-structure' },
            { text: 'Artifact Catalog', link: '/docs/reference/artifacts' },
            { text: 'Kit Layout & Glossary', link: '/docs/reference/repository-layout' },
          ],
        },
        {
          text: 'Maintainer Specifications',
          collapsed: true,
          items: [
            { text: 'Contributor Guide', link: '/docs/engineering/' },
            { text: 'Maintainer Guide', link: '/docs/specs/' },
            { text: 'Product & Requirements', link: '/docs/specs/product-and-requirements' },
            { text: 'Architecture Specification', link: '/docs/specs/architecture' },
            { text: 'Engineering Traceability', link: '/docs/specs/engineering-traceability' },
            { text: 'Factory Execution Boundary', link: '/docs/specs/factory-execution' },
            { text: 'System Design Specification', link: '/docs/specs/system-design' },
            { text: 'Handoff Optimization', link: '/docs/specs/handoff-optimization' },
            { text: 'Reference Evaluation', link: '/docs/specs/reference-evaluation' },
            { text: 'Visualization Index', link: '/docs/visualizations/' },
          ],
        },
      ],
    },

    search: {
      provider: 'local',
    },

    socialLinks: [{ icon: 'github', link: GITHUB_URL }],

    footer: {
      message: 'CoreBase DevFlow — Repository-Native AI Engineering Harness (Python 3.9+ stdlib only)',
      copyright: 'Built for grounded, auditable software engineering.',
    },

    outline: {
      level: [2, 3],
    },
  },
});
