# /birth-ralph assess

Analyze the current project's readiness for the ralph workflow.

## Instructions

Check the project against ralph workflow requirements and report status.

### Check these items:

1. **Infrastructure files**
   - `.claude/settings.json` - Does it exist? Does it have the Stop hook configured?
   - `.claude/scripts/notify.py` - Present?
   - `.claude/scripts/loop.py` - Present?

2. **Ralph prompts**
   - `.claude/ralph/PROMPT_spec.md` - Present?
   - `.claude/ralph/PROMPT_plan.md` - Present?
   - `.claude/ralph/PROMPT_build.md` - Present?
   - `.claude/ralph/AGENTS.md` - Present? Has content beyond template?

3. **Documentation structure**
   - `docs/roadmap.md` - Present? Has actual roadmap content?
   - `docs/roadmap-support/` - Directory exists? Has files?
   - `docs/specs/` - Directory exists?
   - `docs/specs/README.md` - Template present?

4. **Project integration**
   - `CLAUDE.md` - Present? References AGENTS.md?
   - `.claude/ralph/IMPLEMENTATION_PLAN.md` - Present? (only needed after plan mode runs)
   - Git configured? (has .git directory and remote)

## Output Format

Report in this format:

```
Ralph Workflow Assessment
========================

Ready:
- [item] - description

Missing:
- [item] - description (run X to fix)

Recommendations:
- Next step suggestion based on current state
```

## Recommendations Logic

- If infrastructure missing: "Run /birth-ralph install"
- If roadmap missing: "Run /birth-ralph roadmap to set up your project roadmap"
- If roadmap exists but no specs: "Run /birth-ralph run and select 'spec' mode"
- If specs exist but no plan: "Run /birth-ralph run and select 'plan' mode"
- If plan exists: "Run /birth-ralph run to start building"
