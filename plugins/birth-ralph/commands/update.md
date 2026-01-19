# /birth-ralph:update

Update ralph workflow files in the current project to the latest version.

## Instructions

This command updates the ralph files that were installed via `/birth-ralph:install`. It handles different file types appropriately:

### Update Strategy

**Safe to auto-update (always replace):**
- `.claude/scripts/notify.py` - Notification script
- `.claude/scripts/loop.py` - Loop runner
- `.claude/ralph/VERSION` - Version tracker

**Prompt before updating (may have user edits):**
- `.claude/ralph/PROMPT_spec.md`
- `.claude/ralph/PROMPT_plan.md`
- `.claude/ralph/PROMPT_build.md`
- `docs/specs/README.md`

**Never update (user data):**
- `.claude/ralph/AGENTS.md` - Project-specific commands
- `.claude/ralph/IMPLEMENTATION_PLAN.md` - Implementation progress
- `docs/roadmap.md` - User's roadmap
- `docs/roadmap-support/*` - User's roadmap details
- `docs/specs/*.md` (except README.md) - User's specs

### Workflow

1. **Check current version**
   - Read `.claude/ralph/VERSION` if it exists
   - Compare to plugin version (1.0.0)
   - If same version, inform user they're up to date

2. **If update needed:**

   a. **Auto-update scripts:**
      - Copy `notify.py` and `loop.py` from plugin resources
      - Copy `VERSION` file
      - Report: "Updated scripts to version X.X.X"

   b. **Check PROMPT files:**
      - For each PROMPT file, compare plugin version to installed version
      - If different, show the user what changed (brief summary)
      - Ask: "Update PROMPT files? (Your customizations will be lost)"
      - If yes, copy from plugin resources
      - If no, skip and note they can manually update later

3. **Show summary:**
   ```
   Update Complete
   ===============
   Updated: notify.py, loop.py, VERSION
   Skipped: PROMPT_spec.md (user declined)
   Unchanged: AGENTS.md (never auto-updated)

   New version: 1.0.0
   ```

4. **Show changelog:**
   - Display relevant changelog entries since their previous version

### Version File

The VERSION file (`.claude/ralph/VERSION`) contains just the version number:
```
1.0.0
```

This is created during install and updated during updates to track what version the project has.

### Edge Cases

- **No VERSION file:** Assume version 0.0.0 (pre-versioning install), update everything with prompts
- **VERSION file newer than plugin:** Warn user they have a newer version (shouldn't happen normally)
- **Files missing:** Offer to run `/birth-ralph:install` instead

## Output

Show clear before/after version and list of what was updated/skipped.
