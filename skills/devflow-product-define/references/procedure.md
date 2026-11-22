# devflow-product-define — engineering procedure

## Required context and entry

Apply the selected skill’s entry/context rules in `SKILL.md` before the work method. Preserve established IDs, ownership and accepted decisions.

## Work method

1. Translate explicit product intent and verified discovery findings into problem statement, target users, value proposition and measurable goals.
2. Separate in-scope capabilities, non-goals, assumptions and externally imposed constraints; resolve conflicts with existing approved product sources.
3. Define user journeys and capability boundaries without prematurely prescribing architecture or internal algorithms.
4. Assign or preserve stable requirement IDs. For each functional requirement state observable behavior, priority, actor, trigger and acceptance method.
5. For each non-functional requirement specify operating conditions, metric, threshold where known, and a feasible measurement procedure; mark undecided targets as TBD.
6. Map each capability to requirements and identify dependencies, risks, compliance concerns and decisions awaiting an authorized owner.
7. Record how the product definition relates to the canonical software-requirements baseline without creating a conflicting second SRS. Provide a manual architecture/planning handoff.

- When an initialized product-definition or requirements starter exists, preserve user edits and advance from NOT_STARTED only after drafting real content. Use `corebase-devflow assurance lifecycle --file docs/product/product-definition.md` for a read-only state check; an ACCEPTED state needs a recorded authorized review, not a tool-generated approval.

## Documentation ownership and applicability

Keep product purpose and capability scope in product-definition.md. When an applicable project-wide SRS is explicitly requested, maintain software-requirements.md as the single normative requirement baseline and reference its IDs from the product definition. Otherwise keep scoped product needs here without creating a second SRS. An empty SRS starter is not an applicable baseline. Work requirements remain owned by engineering-specify.

## Decision rules and boundaries

- Do not decompose a single feature into implementation tasks or approve product scope on behalf of the user.
- Keep facts, proposals, checks and approval distinct. Inspect the repository before structural claims.
- Use bounded `corebase-devflow context` checks when needed. They cannot grant semantic approval or invoke skills. Unavailable checks are NOT_RUN.
- If evidence invalidates an accepted input, report its owner and impacted work IDs. Do not edit another skill's authoritative artifact.

## Output and handoff

Populate `templates/product-requirements.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.

When explicitly tasked and authorized to reconcile a living SRS after independent verification, inspect the existing work delta, base digest, actual review and acceptance evidence. Preview the exact change, preserve unaffected requirements and apply only the authorized modification to the canonical SRS. Record the observed target revision/digest and review reference in the existing work record through its authorized owner. Never apply a historical delta to a newer baseline without review. The utility is read-only; maintainers retain control.
