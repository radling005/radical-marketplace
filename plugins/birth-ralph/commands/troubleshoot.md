# /birth-ralph:troubleshoot

Diagnose and fix common issues with the ralph workflow.

## Instructions

When the user runs this command, help them diagnose and fix issues. Start by asking what problem they're experiencing, or run through the diagnostic checks below.

---

## Diagnostic Checks

Run these checks to identify issues:

### 1. Check Installation

```bash
# Verify files exist
ls .claude/settings.json
ls .claude/scripts/loop.py
ls .claude/scripts/notify.py
ls .claude/ralph/PROMPT_spec.md
ls .claude/ralph/PROMPT_plan.md
ls .claude/ralph/PROMPT_build.md
ls .claude/ralph/AGENTS.md
```

**If files are missing:** Run `/birth-ralph:install` to reinstall.

### 2. Check Settings.json

Read `.claude/settings.json` and verify it contains:
```json
{
  "hooks": {
    "Stop": [...]
  }
}
```

**If Stop hook is missing:** The notification system won't work. Manually add the hook or reinstall.

### 3. Check Python Version

```bash
python --version
```

**If < 3.10:** Install Python 3.10+ from python.org

### 4. Check Git Status

```bash
git status
git remote -v
```

**If not a git repo:** Run `git init`
**If no remote:** Run `git remote add origin <your-repo-url>`

### 5. Check Claude CLI

```bash
claude --version
```

**If not found:** Install with `npm install -g @anthropic-ai/claude-code`

---

## Common Issues and Fixes

### Issue: "Install failed partway through"

**Symptoms:** Some files exist, others don't

**Fix:**
1. Run `/birth-ralph:assess` to see what's missing
2. Run `/birth-ralph:install` again - it will create missing files and skip existing ones
3. For AGENTS.md specifically: if it exists with customizations, install won't overwrite it

**Manual recovery:**
If install keeps failing, create files manually by copying content from the install command.

---

### Issue: "No notifications when Claude stops"

**Symptoms:** Loop runs but you never get notified

**Causes:**
1. Stop hook not configured
2. Python not finding notification libraries
3. Notification permissions blocked

**Fixes:**

1. **Verify hook exists:**
   Check `.claude/settings.json` has the Stop hook configured

2. **Test notification manually:**
   ```bash
   python .claude/scripts/notify.py "Test" "Testing notifications"
   ```

3. **Platform-specific:**
   - **Windows:** Ensure notifications are enabled in Windows Settings > System > Notifications
   - **macOS:** Check System Preferences > Notifications > Terminal (or your terminal app)
   - **Linux:** Install `notify-send` if missing: `sudo apt install libnotify-bin`

---

### Issue: "Git push fails"

**Symptoms:** Loop completes iteration but push fails

**Causes:**
1. No remote configured
2. No permission to push
3. Branch doesn't exist on remote

**Fixes:**

1. **Check remote:**
   ```bash
   git remote -v
   ```
   If empty: `git remote add origin <your-repo-url>`

2. **Check authentication:**
   ```bash
   gh auth status  # if using GitHub CLI
   # or
   ssh -T git@github.com  # if using SSH
   ```

3. **Push with upstream:**
   ```bash
   git push -u origin <branch-name>
   ```

---

### Issue: "Claude not found"

**Symptoms:** Loop fails with "claude not found in PATH"

**Fixes:**

1. **Install Claude CLI:**
   ```bash
   npm install -g @anthropic-ai/claude-code
   ```

2. **Check PATH:**
   ```bash
   which claude  # Unix
   where claude  # Windows
   ```

3. **Windows-specific:**
   If installed via nvm, the path might be non-standard. The loop checks common locations but may miss yours.

   **Workaround:** Add Claude to your PATH or modify loop.py to include your path.

---

### Issue: "Settings.json merge conflict"

**Symptoms:** Install overwrote your existing hooks

**Prevention:**
The install command now has explicit merge instructions. Running `/birth-ralph:install` should:
- Preserve all existing keys (permissions, allowedTools, etc.)
- Preserve all existing hooks (PreToolUse, PostToolUse, etc.)
- Only add the Stop hook if not already present

**If your hooks were lost:**

1. Check git history: `git diff HEAD~1 .claude/settings.json`
2. Restore previous version:
   ```bash
   git checkout HEAD~1 -- .claude/settings.json
   ```
3. Manually add the Stop hook to your restored file:
   ```json
   {
     "hooks": {
       "YourExistingHook": [...],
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

---

### Issue: "PROMPT files seem wrong/outdated"

**Symptoms:** Claude isn't following expected workflow

**Fixes:**

1. **Check version:**
   ```bash
   cat .claude/ralph/VERSION
   ```

2. **Update PROMPT files:**
   Run `/birth-ralph:update` and choose to update PROMPT files when asked.

3. **Compare with source:**
   The PROMPT files should match the content in the install command.

---

### Issue: "Loop runs but Claude does wrong things"

**Symptoms:** Claude ignores the PROMPT file or does unexpected work

**Causes:**
1. PROMPT file not being read
2. Conflicting instructions in CLAUDE.md
3. Spec/Plan files have contradictory info

**Fixes:**

1. **Verify PROMPT path:**
   The loop tells Claude to read `.claude/ralph/PROMPT_<mode>.md`
   Make sure this file exists and has content.

2. **Check CLAUDE.md:**
   If CLAUDE.md has instructions that conflict with PROMPT files, Claude may get confused.
   Keep CLAUDE.md minimal - just reference AGENTS.md.

3. **Check mode:**
   Make sure you're running the right mode:
   - `loop.py spec` for spec generation
   - `loop.py plan` for planning
   - `loop.py` (no arg) for build mode

---

### Issue: "Loop exits unexpectedly on Unix"

**Symptoms:** Loop auto-sends /exit too early

**Cause:** The 15-second idle detection triggers when Claude is still thinking

**Workaround:**
This is a known limitation. If Claude needs to think longer than 15 seconds without producing output, the loop may send /exit prematurely.

**Future fix:** Make idle timeout configurable (planned enhancement)

---

### Issue: "Can't run loop - permission denied"

**Symptoms:** `python .claude/scripts/loop.py` fails with permission error

**Fixes:**

1. **Make executable (Unix):**
   ```bash
   chmod +x .claude/scripts/loop.py
   ```

2. **Check Python path:**
   Try explicit python path:
   ```bash
   python3 .claude/scripts/loop.py
   ```

---

## Recovery Procedures

### Full Reset

If everything is broken and you want to start fresh:

```bash
# Remove all ralph files
rm -rf .claude/scripts/
rm -rf .claude/ralph/
rm .claude/settings.json  # Warning: removes all hooks

# Reinstall
# Run /birth-ralph:install
```

**Note:** This removes your AGENTS.md customizations. Back it up first if needed.

### Partial Reset (Keep User Data)

```bash
# Remove only scripts and prompts (keeps AGENTS.md, IMPLEMENTATION_PLAN.md)
rm .claude/scripts/loop.py
rm .claude/scripts/notify.py
rm .claude/ralph/PROMPT_*.md
rm .claude/ralph/VERSION

# Reinstall will recreate these
# Run /birth-ralph:install
```

---

## Getting Help

If none of the above fixes your issue:

1. **Run assess:** `/birth-ralph:assess` to see current state
2. **Check versions:** Note your Python, Git, and Claude CLI versions
3. **Capture error:** Copy the exact error message
4. **Report issue:** Open an issue at https://github.com/radling005/radical-marketplace/issues

Include:
- OS and version
- Python version
- Error message
- Steps to reproduce
