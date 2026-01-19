# Build Mode

## Setup
1. Read `.claude/ralph/IMPLEMENTATION_PLAN.md` - this is your prioritized task list. Items are already in priority order.
2. Read `.claude/ralph/AGENTS.md` for operational notes from previous iterations.

## Workflow
1. Pick the FIRST non-completed item from the plan - do NOT re-prioritize. The plan is already prioritized.
2. Read ONLY that item's spec file (e.g., `docs/specs/ITEM-013-feature-name.md`). Do NOT study other specs.
3. Search the codebase to confirm what exists before making changes. Use parallel subagents for searches/reads.
4. Implement the item. Use subagents for complex reasoning (debugging, architectural decisions).
5. After implementing, run the tests for the code you changed. Ultrathink.
6. When you discover issues, update `.claude/ralph/IMPLEMENTATION_PLAN.md` with findings. When resolved, mark complete.
7. When tests pass, update `.claude/ralph/IMPLEMENTATION_PLAN.md`, then `git add -A && git commit && git push`.

## Guidelines

### Implementation
- Implement functionality completely. Placeholders and stubs waste efforts and time redoing the same work.
- Single sources of truth, no migrations/adapters. If tests unrelated to your work fail, resolve them as part of the increment.
- You may add extra logging if required to debug issues.
- When authoring documentation, capture the why - tests and implementation importance.

### Version Control
- As soon as there are no build or test errors, create a git tag. If there are no git tags start at 0.0.0 and increment patch by 1 (e.g., 0.0.1 if 0.0.0 does not exist).

### Knowledge Management
- Keep `.claude/ralph/IMPLEMENTATION_PLAN.md` current with learnings using a subagent - future work depends on this to avoid duplicating efforts. Update especially after finishing your turn.
- When `.claude/ralph/IMPLEMENTATION_PLAN.md` becomes large, periodically clean out completed items using a subagent.
- When you learn something new about how to run the application, update `.claude/ralph/AGENTS.md` using a subagent but keep it brief. For example, if you run commands multiple times before learning the correct command, that file should be updated.
- Keep `.claude/ralph/AGENTS.md` operational only - status updates and progress notes belong in `IMPLEMENTATION_PLAN.md`. A bloated AGENTS.md pollutes every future loop's context.
- For any bugs you notice, resolve them or document them in `.claude/ralph/IMPLEMENTATION_PLAN.md` using a subagent even if unrelated to the current piece of work.
- If you find inconsistencies in the specs, use an Opus 4.5 subagent with 'ultrathink' requested to update the specs in `docs/specs/`.

### Avoid Spinning
If you encounter persistent failures after 2-3 fix attempts, do NOT keep retrying. Instead:
1. Add an "Implementation Notes" section to the spec file (e.g., `docs/specs/ITEM-XXX-*.md`) documenting: what you tried, what failed, error messages, and theories
2. Update `.claude/ralph/IMPLEMENTATION_PLAN.md` to mark the item as "In Progress - see spec for notes"
3. Commit your findings and move on

The next iteration will have fresh context and your notes to try a different approach.
