# /birth-ralph install

Install the ralph workflow infrastructure into the current project.

## Instructions

You are setting up the ralph semi-automated development workflow in this project. Follow these steps:

### 1. Create .claude/settings.json

Create or update `.claude/settings.json` with the stop hook configuration:

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python .claude/scripts/notify.py"
          }
        ]
      }
    ]
  }
}
```

If the file already exists, merge the Stop hook into the existing hooks.

### 2. Copy scripts to .claude/scripts/

Copy these files from the plugin resources to the project:
- `.claude/scripts/notify.py` - Cross-platform notification script
- `.claude/scripts/loop.py` - Main loop runner

The plugin resources are located at: `$PLUGIN_DIR/resources/scripts/`

### 3. Copy ralph prompts to .claude/ralph/

Copy these files from the plugin resources:
- `.claude/ralph/PROMPT_spec.md`
- `.claude/ralph/PROMPT_plan.md`
- `.claude/ralph/PROMPT_build.md`
- `.claude/ralph/AGENTS.md` (from AGENTS.template.md)
- `.claude/ralph/VERSION` - Version tracker for updates

The plugin resources are located at: `$PLUGIN_DIR/resources/ralph/`

### 4. Create docs structure

Create the following structure if it doesn't exist:
- `docs/specs/README.md` - Spec template (copy from plugin resources)
- `docs/roadmap.md` - Empty placeholder with comment to run /birth-ralph roadmap
- `docs/roadmap-support/` - Empty directory

### 5. Create or update CLAUDE.md

If CLAUDE.md doesn't exist, create it with:

```markdown
# Project Instructions

See [.claude/ralph/AGENTS.md](.claude/ralph/AGENTS.md) for project commands and context.
```

If it exists, add a reference to AGENTS.md if not already present.

### 6. Run assess

After installation, automatically run the assess logic to show the user what's ready and what's missing.

## Output

After completing installation, summarize:
- Files created
- Files updated (if any existed)
- Assessment results (what's ready vs missing for ralph workflow)
