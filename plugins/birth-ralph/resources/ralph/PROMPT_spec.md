# Spec Mode

## Setup
1. Study `docs/roadmap.md` to understand the overall vision and phases.
2. Study `docs/roadmap-support/*.md` with parallel subagents to understand all planned work items.
3. Study `docs/specs/*.md` to see which specs already exist and the template format in `docs/specs/README.md`.
4. Study the existing source code with parallel subagents to understand what's already implemented.

## Workflow
1. For each distinct work item in `docs/roadmap-support/*.md` that does NOT already have a corresponding spec in `docs/specs/`:
   - Determine the next available ITEM-XXX number by checking existing specs
   - Create a spec file at `docs/specs/ITEM-XXX-short-description.md` following the template in `docs/specs/README.md`
   - Extract from the roadmap-support item: Goal (one sentence), Context (why it matters, dependencies), Requirements (from the Tasks checkboxes), Approach (suggested implementation steps), Validation (from Acceptance criteria), Out of Scope (what NOT to do)

2. Prioritization - generate specs in this order:
   - Phase 1 items first
   - Within a phase, prioritize by dependencies (foundational items first)
   - Generate 3-5 specs per iteration, then commit

3. After generating specs, `git add -A` then `git commit` with message "Add specs: ITEM-XXX, ITEM-YYY, ..." then `git push`.

## Guidelines
- **Spec only. Do NOT implement anything.**
- One spec file per work item (topic of concern). If an item in roadmap-support can be described in one sentence without "and", it's one spec. If it needs "and", split it.
- Use the template format from `docs/specs/README.md` exactly.
- Set Status to "Specced" for all new specs.
- Set Phase based on which roadmap phase the item belongs to.
- Cross-reference related specs in the References section.
- Keep specs focused and actionable. Each spec should be completable in 1-3 ralph loop iterations.
- If a roadmap-support item is too large (>5 major requirements), split it into multiple specs.
- Capture the "why" - specs should explain motivation, not just list tasks.
- When uncertain about scope, be conservative. Smaller specs are better than bloated ones.
