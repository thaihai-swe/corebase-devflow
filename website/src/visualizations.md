---
title: Architecture & Workflow Diagrams
description: Curated visual gallery of all CoreBase DevFlow diagrams across product, architecture, skills, workflows, context engineering, artifacts, and governance.
layout: page
---

<script setup>
import { sections } from './docs/gallery.json'
</script>

<div class="cb-section">
  <div class="cb-section-header">
    <span class="cb-eyebrow">Visual Reference</span>
    <h1 class="cb-section-title" style="font-size: clamp(1.8rem, 3vw, 2.4rem);">Architecture &amp; Workflow Diagrams</h1>
    <p class="cb-section-lead">
      Every diagram is automatically optimized from <code>docs/visualizations/</code> into WebP for fast browsing. Click any diagram to open full resolution.
    </p>
  </div>

  <DiagramGallery :sections="sections" />
</div>
