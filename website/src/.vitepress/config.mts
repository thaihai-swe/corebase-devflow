import { defineConfig } from 'vitepress';

const GITHUB_URL = 'https://github.com/thaihai-swe/corebase-devflow';
const SITE_BASE = process.env.SITE_BASE ?? '/corebase-devflow/';
const SITE_ORIGIN = 'https://thaihai-swe.github.io';
const OG_IMAGE = `${SITE_ORIGIN}${SITE_BASE}visualizations/01-product/01-product-overview.webp`;

export default defineConfig({
  title: 'CoreBase DevFlow',
  description:
    'Repository-native AI engineering harness: 16 explicit skills, zero-dependency Python 3.9+ runtime, and canonical JSON task ledgers.',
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
        content:
          'Plan, implement, and verify software changes using 16 explicit skills, bounded context retrieval, and deterministic JSON task ledgers.',
      },
    ],
    ['meta', { property: 'og:image', content: OG_IMAGE }],
    ['meta', { name: 'twitter:card', content: 'summary_large_image' }],
    ['meta', { name: 'twitter:title', content: 'CoreBase DevFlow — Repository-Native AI Engineering Harness' }],
    [
      'meta',
      {
        name: 'twitter:description',
        content:
          'Zero-dependency Python 3.9+ AI engineering harness with 52/52 offline skill boundary evals and 77.9% slim context transport reduction.',
      },
    ],
    ['meta', { name: 'twitter:image', content: OG_IMAGE }],
  ],

  themeConfig: {
    logo: '/logo.svg',
    siteTitle: 'CoreBase DevFlow',

    nav: [
      { text: 'Product', link: '/' },
      { text: 'Case Study', link: '/case-study' },
      { text: 'Docs', link: '/docs/quickstart', activeMatch: '^/docs/' },
      { text: 'Diagrams', link: '/visualizations' },
      { text: 'GitHub', link: GITHUB_URL },
    ],

    sidebar: {
      '/docs/': [
        {
          text: 'Start Here',
          items: [
            { text: 'Documentation Index', link: '/docs/' },
            { text: 'Quickstart (5-min)', link: '/docs/quickstart' },
            { text: 'Installation & Setup', link: '/docs/guides/installation-and-setup' },
            { text: 'Onboarding Guide (16 Skills)', link: '/docs/guides/onboarding' },
            { text: '1-Page Cheat Sheet', link: '/docs/guides/cheat-sheet' },
          ],
        },
        {
          text: 'Workflow Guides',
          items: [
            { text: 'Workflow Playbook', link: '/docs/guides/workflows' },
            { text: 'Context & Memory', link: '/docs/guides/context-and-memory' },
            { text: 'Living Knowledge', link: '/docs/guides/living-knowledge' },
            { text: 'CLI Cookbook', link: '/docs/guides/cli-cookbook' },
            { text: 'Live Pilot Evaluation', link: '/docs/guides/live-pilot-evaluation' },
          ],
        },
        {
          text: 'Reference',
          items: [
            { text: 'Skills Catalog (16)', link: '/docs/reference/skills' },
            { text: 'CLI & Python API', link: '/docs/reference/cli-and-api' },
            { text: 'Artifacts & Adopter Layout', link: '/docs/reference/artifacts' },
            { text: 'Kit Layout & Glossary', link: '/docs/reference/repository-layout' },
          ],
        },
        {
          text: 'Maintainer Specifications',
          collapsed: false,
          items: [
            { text: 'Maintainer Guide', link: '/docs/specs/' },
            { text: 'Product & Requirements', link: '/docs/specs/product-and-requirements' },
            { text: 'Architecture Specification', link: '/docs/specs/architecture' },
            { text: 'System Design Specification', link: '/docs/specs/system-design' },
            { text: 'Visualization Index (33)', link: '/docs/visualizations/' },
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
