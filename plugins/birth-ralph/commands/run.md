# /birth-ralph run

Show instructions for running the ralph loop.

## Instructions

The ralph loop runs in a separate terminal with `--dangerously-skip-permissions` flag. This command provides instructions - it does not run the loop directly.

### Display Instructions

Show the user how to run the loop:

```
Ralph Loop Instructions
=======================

Open a NEW terminal in your project directory and run:

  Spec Mode (generate specs from roadmap):
  python .claude/scripts/loop.py spec

  Plan Mode (create implementation plan from specs):
  python .claude/scripts/loop.py plan

  Build Mode (implement from plan):
  python .claude/scripts/loop.py

Options:
  --optimize-usage    Use Sonnet for bulk work, Opus for reasoning
                      (saves API cost if not on Max subscription)

Examples:
  python .claude/scripts/loop.py spec 5      # 5 spec iterations
  python .claude/scripts/loop.py plan        # unlimited plan iterations
  python .claude/scripts/loop.py 10          # 10 build iterations
  python .claude/scripts/loop.py --optimize-usage

Workflow:
  1. spec mode  -> generates docs/specs/*.md from roadmap
  2. plan mode  -> creates .claude/ralph/IMPLEMENTATION_PLAN.md
  3. build mode -> implements items from the plan

Each iteration:
  - Claude runs with your prompt
  - Stop hook notifies when Claude is waiting
  - You review, then type /exit to continue
  - Changes are pushed to git

Press Ctrl+C to stop the loop at any time.
```

### Check Prerequisites

Before showing instructions, verify:
1. `.claude/scripts/loop.py` exists - if not, suggest running /birth-ralph install
2. `.claude/ralph/PROMPT_*.md` files exist - if not, suggest running /birth-ralph install
3. `docs/roadmap.md` has content - if not and user wants spec mode, suggest /birth-ralph roadmap

### Mode Recommendations

Based on project state, suggest the appropriate mode:
- No specs exist: "Start with spec mode"
- Specs exist but no plan: "Run plan mode next"
- Plan exists: "Ready for build mode"
