# birth-ralph

A Claude Code plugin that sets up the ralph semi-automated development workflow in your project.

## What is Ralph?

Ralph is a structured development workflow that breaks work into three phases:

1. **Spec Mode** - Generates detailed specifications from your roadmap
2. **Plan Mode** - Creates a prioritized implementation plan from specs
3. **Build Mode** - Implements tasks one at a time with commits

The workflow runs in a loop: Claude works on a task, notifies you when done, you review and type `/exit` to continue. Changes are pushed to git after each iteration.

## Installation

```
/plugin marketplace add radling005/radical-marketplace
/plugin install birth-ralph@radical-marketplace
```

## Commands

| Command | Description |
|---------|-------------|
| `/birth-ralph:install` | Set up ralph infrastructure in your project |
| `/birth-ralph:assess` | Check project readiness for ralph workflow |
| `/birth-ralph:setup` | Interactive setup to fill gaps |
| `/birth-ralph:roadmap` | Create/scaffold your project roadmap |
| `/birth-ralph:run` | Show instructions for running the loop |
| `/birth-ralph:update` | Update installed ralph files to latest version |
| `/birth-ralph:troubleshoot` | Diagnose and fix common issues |

## Quick Start

1. **Install the plugin** (see above)

2. **Set up your project:**
   ```
   /birth-ralph:install
   ```

3. **Create your roadmap:**
   ```
   /birth-ralph:roadmap
   ```

4. **Run the loop** (in a new terminal):
   ```
   python .claude/scripts/loop.py spec    # Generate specs
   python .claude/scripts/loop.py plan    # Create plan
   python .claude/scripts/loop.py         # Build
   ```

## Project Structure After Install

```
your-project/
├── .claude/
│   ├── settings.json          # Stop hook config
│   ├── scripts/
│   │   ├── notify.py          # Cross-platform notifications
│   │   └── loop.py            # Main loop runner
│   └── ralph/
│       ├── PROMPT_spec.md     # Spec mode instructions
│       ├── PROMPT_plan.md     # Plan mode instructions
│       ├── PROMPT_build.md    # Build mode instructions
│       ├── AGENTS.md          # Project commands (grows over time)
│       └── VERSION            # Tracks installed version
├── docs/
│   ├── roadmap.md             # Your project roadmap
│   ├── roadmap-support/       # Detailed phase breakdowns
│   └── specs/                 # Generated specifications
└── CLAUDE.md                  # References AGENTS.md
```

## Requirements

- Python 3.10+
- Claude Code CLI
- Git

## How It Works

1. You define your project vision in `docs/roadmap.md`
2. **Spec mode** reads your roadmap and generates detailed specs in `docs/specs/`
3. **Plan mode** analyzes specs and creates `IMPLEMENTATION_PLAN.md`
4. **Build mode** implements items from the plan, one at a time

Each iteration:
- Claude runs with `--dangerously-skip-permissions`
- Stop hook sends a notification when Claude is waiting
- You review the work and type `/exit` to continue
- Changes are committed and pushed

## Cross-Platform Support

The notification system works on:
- **Windows** - Toast notifications
- **macOS** - Native notifications via osascript
- **Linux** - notify-send

## License

MIT
