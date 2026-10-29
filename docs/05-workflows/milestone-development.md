# Milestone-driven development

**Trigger:** multiple interdependent features with a planned integration boundary.

1. `devflow-planning-roadmap` scopes milestones and dependencies, preserving existing identifiers.
2. `devflow-planning-milestone` refines a selected milestone into deliverable development steps and prerequisites.
3. Run [feature development](feature-development.md) separately for each step; link requirements, tasks and evidence to the step ID.
4. Reconcile integration dependencies, interface compatibility, security concerns and evidence across steps.
5. `devflow-quality-verify` assesses integrated acceptance; `devflow-quality-release` may assess intended release scope if requested.

**Block when:** key dependency or evidence is unresolved. A completed feature does not automatically complete a milestone. Do not invent pass status for assumed-complete preceding milestones.
