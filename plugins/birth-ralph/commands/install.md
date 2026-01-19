# /birth-ralph:install

Install the ralph workflow infrastructure into the current project.

## Pre-flight Checks

Before creating any files, verify these prerequisites. If any check fails, stop and report the issue.

### 1. Python Version

Run: `python --version` or `python3 --version`

- **Required:** Python 3.10 or higher
- **If missing/old:** Tell user to install Python 3.10+ from python.org

### 2. Git Available

Run: `git --version`

- **Required:** Git must be installed
- **If missing:** Tell user to install Git

### 3. Claude CLI Available

Run: `claude --version` (or check common paths on Windows)

- **Required:** Claude Code CLI must be installed
- **If missing:** Tell user to install Claude Code CLI with `npm install -g @anthropic-ai/claude-code`

### 4. Project Directory

Check if current directory looks like a project root:
- Has a `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, or similar
- Or has a `src/` or `lib/` directory
- Or user confirms this is the correct location

- **If unclear:** Ask user to confirm this is where they want to install ralph

### Pre-flight Report

If all checks pass, show:
```
Pre-flight checks passed:
- Python 3.X.X
- Git 2.X.X
- Claude CLI vX.X.X
- Project directory: [current path]

Proceeding with installation...
```

If any check fails, show the specific issue and how to fix it, then stop.

---

## Instructions

Create all the following files in the project. If a file already exists, follow the merge instructions noted.

---

## 1. Settings: `.claude/settings.json`

**If file does not exist:** Create it with this content:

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

**If file exists:** Follow this merge procedure carefully:

1. Read and parse the existing `.claude/settings.json`
2. Check if a `hooks` object exists:
   - If no `hooks` key: add `"hooks": {}` to the object
3. Check if a `Stop` key exists in `hooks`:
   - If no `Stop` key: add the entire Stop hook array shown above
   - If `Stop` exists: check if our notify command is already present by searching for `"python .claude/scripts/notify.py"` in the Stop array
     - If already present: skip (don't duplicate)
     - If not present: append our hook object to the existing Stop array
4. Preserve ALL other keys in settings.json (permissions, allowedTools, etc.)
5. Preserve ALL other hooks (PreToolUse, PostToolUse, etc.)

**Example merge - existing file:**
```json
{
  "permissions": { "allow": ["Bash"] },
  "hooks": {
    "PreToolUse": [{ "hooks": [{ "type": "command", "command": "echo pre" }] }]
  }
}
```

**After merge:**
```json
{
  "permissions": { "allow": ["Bash"] },
  "hooks": {
    "PreToolUse": [{ "hooks": [{ "type": "command", "command": "echo pre" }] }],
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

## 2. Script: `.claude/scripts/notify.py`

Create this file (overwrite if exists):

```python
#!/usr/bin/env python3
"""
Cross-platform notification script for Claude Code stop hook.
Called when Claude is waiting for input.
"""

import sys
import subprocess


def notify_windows(title: str, message: str):
    """Windows toast notification using PowerShell."""
    # Escape special characters for PowerShell
    title = title.replace('"', '`"').replace('$', '`$')
    message = message.replace('"', '`"').replace('$', '`$')

    ps_script = f'''
[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
[Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null

$template = @"
<toast activationType="protocol" launch="">
    <visual>
        <binding template="ToastText02">
            <text id="1">{title}</text>
            <text id="2">{message}</text>
        </binding>
    </visual>
    <audio src="ms-winsoundevent:Notification.Default"/>
</toast>
"@

$xml = New-Object Windows.Data.Xml.Dom.XmlDocument
$xml.LoadXml($template)
$toast = [Windows.UI.Notifications.ToastNotification]::new($xml)
$toast.ExpirationTime = [DateTimeOffset]::Now.AddSeconds(1)
[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("Claude Code").Show($toast)
'''
    subprocess.run(
        ["powershell", "-ExecutionPolicy", "Bypass", "-Command", ps_script],
        capture_output=True
    )


def notify_macos(title: str, message: str):
    """macOS notification using osascript."""
    # Escape for AppleScript
    title = title.replace('\\', '\\\\').replace('"', '\\"')
    message = message.replace('\\', '\\\\').replace('"', '\\"')
    script = f'display notification "{message}" with title "{title}"'
    subprocess.run(["osascript", "-e", script], capture_output=True)


def notify_linux(title: str, message: str):
    """Linux notification using notify-send."""
    subprocess.run(["notify-send", title, message], capture_output=True)


def notify(title: str = "Claude Done", message: str = "Press Ctrl+Alt+C to focus VS Code"):
    """Send a system notification based on the current platform."""
    platform = sys.platform

    if platform == "win32":
        notify_windows(title, message)
    elif platform == "darwin":
        notify_macos(title, message)
    elif platform.startswith("linux"):
        notify_linux(title, message)
    else:
        # Fallback: just print to console
        print(f"\n[{title}] {message}\n")


if __name__ == "__main__":
    title = sys.argv[1] if len(sys.argv) > 1 else "Claude Done"
    message = sys.argv[2] if len(sys.argv) > 2 else "Press Ctrl+Alt+C to focus VS Code"
    notify(title, message)
```

---

## 3. Script: `.claude/scripts/loop.py`

Create this file (overwrite if exists):

```python
#!/usr/bin/env python3
"""
Ralph Loop - Semi-automated development workflow

Runs the ralph loop using your Max subscription. Prompt is injected directly.
Stop hook notifies when Claude is waiting.

Usage:
    python loop.py spec [max_iterations]
    python loop.py plan [max_iterations]
    python loop.py [max_iterations]

Options:
    --optimize-usage    Use Sonnet for bulk work, Opus for reasoning
                        Default: Opus for everything (best for Max subscription)

Requires: .claude/settings.json with Stop hook configured
"""

import json
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path


class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"


def timestamp() -> str:
    return datetime.now().strftime("%H:%M:%S")


def print_status(msg: str, color: str = Colors.CYAN):
    print(f"{Colors.DIM}[{timestamp()}]{Colors.RESET} {color}{msg}{Colors.RESET}")


def print_header(title: str):
    print()
    print(f"  {Colors.YELLOW}+{'=' * 40}+{Colors.RESET}")
    print(f"  {Colors.YELLOW}|  {title:^36}  |{Colors.RESET}")
    print(f"  {Colors.YELLOW}+{'=' * 40}+{Colors.RESET}")
    print()


def print_iteration(num: int, max_iter: int | None):
    label = f"ITERATION {num}" + (f" of {max_iter}" if max_iter else "")
    print()
    print(f"  {Colors.MAGENTA}+{'-' * 40}+{Colors.RESET}")
    print(f"  {Colors.MAGENTA}|  {label:<36}  |{Colors.RESET}")
    print(f"  {Colors.MAGENTA}+{'-' * 40}+{Colors.RESET}")
    print()


def preflight_checks(project_dir: Path) -> bool:
    """
    Run pre-flight checks before starting the loop.
    Returns True if all checks pass, False otherwise.
    """
    print_status("Running pre-flight checks...", Colors.WHITE)
    errors = []
    warnings = []

    # Check Python version
    if sys.version_info < (3, 10):
        errors.append(f"Python 3.10+ required, found {sys.version_info.major}.{sys.version_info.minor}")

    # Check git is available
    git_result = subprocess.run(["git", "--version"], capture_output=True, text=True)
    if git_result.returncode != 0:
        errors.append("Git not found. Install git to use ralph loop.")
    else:
        # Check git remote exists
        remote_result = subprocess.run(
            ["git", "remote", "-v"],
            capture_output=True,
            text=True,
            cwd=project_dir
        )
        if not remote_result.stdout.strip():
            warnings.append("No git remote configured. Pushes will fail until you add one.")

    # Check claude CLI is available
    claude_cmd = shutil.which("claude")
    if not claude_cmd and sys.platform == "win32":
        for path in [r"C:\nvm4w\nodejs\claude.cmd", r"C:\nvm4w\nodejs\claude"]:
            if Path(path).exists():
                claude_cmd = path
                break
    if not claude_cmd:
        errors.append("Claude CLI not found. Install with: npm install -g @anthropic-ai/claude-code")

    # Check settings.json has Stop hook
    settings_path = project_dir / ".claude" / "settings.json"
    if not settings_path.exists():
        warnings.append("No .claude/settings.json found. Stop hook notifications won't work.")
    else:
        try:
            with open(settings_path) as f:
                settings = json.load(f)
            if "hooks" not in settings or "Stop" not in settings.get("hooks", {}):
                warnings.append("Stop hook not configured in settings.json. Notifications won't work.")
        except (json.JSONDecodeError, IOError) as e:
            warnings.append(f"Could not read settings.json: {e}")

    # Report results
    if errors:
        print()
        print(f"  {Colors.RED}Pre-flight checks FAILED:{Colors.RESET}")
        for error in errors:
            print(f"  {Colors.RED}  - {error}{Colors.RESET}")
        print()
        return False

    if warnings:
        print()
        print(f"  {Colors.YELLOW}Warnings:{Colors.RESET}")
        for warning in warnings:
            print(f"  {Colors.YELLOW}  - {warning}{Colors.RESET}")
        print()

    print_status("Pre-flight checks passed", Colors.GREEN)
    return True


def run_iteration(prompt_file: str, mode: str, project_dir: Path, optimize_usage: bool = False) -> bool:
    """
    Run a single iteration using interactive Claude with Max subscription.

    Claude reads the prompt file directly. Stop hook notifies when done.
    Type /exit when done to continue to next iteration.
    """
    print_status(f"Starting Claude ({mode} mode)...", Colors.WHITE)
    print_status("Stop hook will notify when Claude is waiting", Colors.DIM)
    print_status("Type /exit to continue to next iteration", Colors.YELLOW)
    print()
    print(f"  {Colors.BLUE}{'-' * 60}{Colors.RESET}")
    print()

    # Find claude executable
    claude_cmd = shutil.which("claude")
    if not claude_cmd and sys.platform == "win32":
        # Try common Windows locations
        for path in [r"C:\nvm4w\nodejs\claude.cmd", r"C:\nvm4w\nodejs\claude"]:
            if Path(path).exists():
                claude_cmd = path
                break
    if not claude_cmd:
        print(f"  {Colors.RED}Error: claude not found in PATH{Colors.RESET}")
        return False

    # Simple prompt that tells Claude to read the actual prompt file
    if optimize_usage:
        model_instruction = "MODELS: Use Opus for complex reasoning/debugging/implementation. Use Sonnet for parallel file reads and searches."
    else:
        model_instruction = "Use Opus for all subagents."
    prompt = f"Read {prompt_file} and follow the instructions exactly. {model_instruction}"

    try:
        if sys.platform == "win32":
            process = subprocess.run(
                [claude_cmd, "--dangerously-skip-permissions", "--model", "opus", prompt],
                cwd=project_dir
            )
            return_code = process.returncode
        else:
            # On Unix, use native PTY for auto-exit detection
            import os
            import pty
            import select

            master_fd, slave_fd = pty.openpty()
            unix_cmd = [claude_cmd, "--dangerously-skip-permissions", "--model", "opus", prompt]

            process = subprocess.Popen(
                unix_cmd,
                stdin=slave_fd,
                stdout=slave_fd,
                stderr=slave_fd,
                cwd=project_dir,
                text=False
            )

            os.close(slave_fd)

            last_output_time = time.time()
            exit_sent = False
            idle_threshold = 15

            while process.poll() is None:
                ready, _, _ = select.select([master_fd], [], [], 0.5)

                if ready:
                    try:
                        data = os.read(master_fd, 4096)
                        if data:
                            print(data.decode('utf-8', errors='replace'), end='', flush=True)
                            last_output_time = time.time()
                    except OSError:
                        break
                else:
                    if time.time() - last_output_time > idle_threshold and not exit_sent:
                        print()
                        print_status("Claude appears idle, sending /exit...", Colors.YELLOW)
                        os.write(master_fd, b"/exit\n")
                        exit_sent = True

            os.close(master_fd)
            return_code = process.returncode

        print()
        print(f"  {Colors.BLUE}{'-' * 60}{Colors.RESET}")
        print()

        return return_code == 0

    except KeyboardInterrupt:
        print()
        print_status("Iteration interrupted", Colors.YELLOW)
        try:
            process.terminate()
        except:
            pass
        return True
    except Exception as e:
        print(f"  {Colors.RED}Error: {e}{Colors.RESET}")
        return False


def git_push(branch: str, project_dir: Path):
    print_status(f"Pushing to {branch}...", Colors.WHITE)
    result = subprocess.run(
        ["git", "push", "origin", branch],
        capture_output=True,
        text=True,
        cwd=project_dir
    )
    if result.returncode != 0:
        print_status("Creating remote branch...", Colors.YELLOW)
        subprocess.run(
            ["git", "push", "-u", "origin", branch],
            capture_output=True,
            cwd=project_dir
        )
    print_status("Push complete", Colors.GREEN)


def main():
    args = sys.argv[1:]

    # Parse arguments
    mode = "build"
    max_iterations = None
    optimize_usage = False

    # Filter out flags
    filtered_args = []
    for arg in args:
        if arg == "--optimize-usage":
            optimize_usage = True
        else:
            filtered_args.append(arg)
    args = filtered_args

    if args:
        if args[0] == "spec":
            mode = "spec"
            max_iterations = int(args[1]) if len(args) > 1 else 5
        elif args[0] == "plan":
            mode = "plan"
            max_iterations = int(args[1]) if len(args) > 1 else None
        elif args[0].isdigit():
            max_iterations = int(args[0])

    # Setup paths - ralph files now live in .claude/ralph/
    script_dir = Path(__file__).parent
    project_dir = script_dir.parent.parent  # .claude/scripts/ -> project root

    # Run pre-flight checks
    if not preflight_checks(project_dir):
        sys.exit(1)

    prompt_file = {
        "spec": "PROMPT_spec.md",
        "plan": "PROMPT_plan.md",
        "build": "PROMPT_build.md"
    }[mode]

    # Prompts are in .claude/ralph/
    prompt_path = project_dir / ".claude" / "ralph" / prompt_file

    # Get branch
    result = subprocess.run(
        ["git", "branch", "--show-current"],
        capture_output=True,
        text=True,
        cwd=project_dir
    )
    branch = result.stdout.strip()

    # Verify prompt exists
    if not prompt_path.exists():
        print(f"{Colors.RED}Error: {prompt_file} not found at {prompt_path}{Colors.RESET}")
        print(f"{Colors.YELLOW}Run /birth-ralph:install first to set up the ralph workflow.{Colors.RESET}")
        sys.exit(1)

    # Use relative path from project root for Claude to read
    prompt_file_relative = f".claude/ralph/{prompt_file}"

    # Print header
    print_header("RALPH LOOP")
    print_status(f"Mode:   {mode}")
    print_status(f"Branch: {branch}")
    print_status(f"Max:    {max_iterations or 'unlimited'} iterations")
    print()
    print_status("Using Max subscription + Stop hook notifications", Colors.GREEN)
    if optimize_usage:
        print_status("Model: Sonnet for bulk, Opus for reasoning (--optimize-usage)", Colors.DIM)
    else:
        print_status("Model: Opus for everything (default)", Colors.DIM)

    # Main loop
    iteration = 0
    total_start_time = datetime.now()

    try:
        while True:
            if max_iterations and iteration >= max_iterations:
                print()
                print_status(f"Completed {max_iterations} iterations", Colors.YELLOW)
                if mode == "spec":
                    print(f"\n  {Colors.GREEN}Next:{Colors.RESET} python .claude/scripts/loop.py plan")
                elif mode == "plan":
                    print(f"\n  {Colors.GREEN}Next:{Colors.RESET} python .claude/scripts/loop.py")
                print()
                break

            iteration += 1
            print_iteration(iteration, max_iterations)

            start_time = datetime.now()
            success = run_iteration(prompt_file_relative, mode, project_dir, optimize_usage)
            duration = datetime.now() - start_time
            total_duration = datetime.now() - total_start_time
            mins, secs = divmod(int(duration.total_seconds()), 60)
            total_mins, total_secs = divmod(int(total_duration.total_seconds()), 60)

            print_status(
                f"Iteration {iteration} completed in {mins}:{secs:02d} (total: {total_mins}:{total_secs:02d})",
                Colors.GREEN if success else Colors.RED
            )

            git_push(branch, project_dir)

    except KeyboardInterrupt:
        print()
        print_status("Loop stopped", Colors.YELLOW)
        print()


if __name__ == "__main__":
    main()
```

---

## 4. Prompt: `.claude/ralph/PROMPT_spec.md`

Create this file (overwrite if exists):

```markdown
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
```

---

## 5. Prompt: `.claude/ralph/PROMPT_plan.md`

Create this file (overwrite if exists):

```markdown
# Plan Mode

## Setup
1. Study `docs/specs/*` with parallel subagents to learn the application specifications.
2. Study `.claude/ralph/IMPLEMENTATION_PLAN.md` (if present) to understand the plan so far.
3. Study existing source code with parallel subagents to understand current implementation.
4. For reference, the roadmap is in `docs/roadmap.md` with supporting docs in `docs/roadmap-support/`.

## Workflow
1. Study `.claude/ralph/IMPLEMENTATION_PLAN.md` (if present; it may be incorrect) and use parallel subagents to study existing source code and tests and compare against `docs/specs/*`.
2. Analyze findings, prioritize tasks, and create/update `.claude/ralph/IMPLEMENTATION_PLAN.md` as a bullet point list sorted in priority of items yet to be implemented.
3. Search for: TODOs, minimal implementations, placeholders, skipped/flaky tests, and inconsistent patterns.
4. Study `.claude/ralph/IMPLEMENTATION_PLAN.md` to determine starting point for research and keep it up to date with items considered complete/incomplete using subagents.

Ultrathink.

## Ultimate Goal
Read the project's `docs/roadmap.md` to understand the ultimate goal.

## Guidelines
- **Plan only. Do NOT implement anything.**
- Do NOT assume functionality is missing; confirm with code search first.
- Treat shared utilities as the project's standard library.
- Consider missing elements and plan accordingly. If an element is missing, search first to confirm it doesn't exist, then if needed author the specification at `docs/specs/ITEM-XXX-description.md` following the template in `docs/specs/README.md`.
- If you create a new spec, document the plan to implement it in `.claude/ralph/IMPLEMENTATION_PLAN.md` using a subagent.
```

---

## 6. Prompt: `.claude/ralph/PROMPT_build.md`

Create this file (overwrite if exists):

```markdown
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
```

---

## 7. Template: `.claude/ralph/AGENTS.md`

Create this file **only if it does not exist** (preserve user customizations):

```markdown
# Project Commands & Patterns

This file should be customized with your project's specific commands and patterns.

## Build & Run

```bash
# Install dependencies
[your install command]

# Run the application
[your run command]

# Run in development mode
[your dev command]
```

## Validation

Run these after implementing to get immediate feedback:

- Tests: `[your test command]`
- Single file: `[your single test file command]`
- Single test: `[your single test command]`
- Coverage: `[your coverage command]`
- Typecheck: `[your typecheck command]`
- Format: `[your format command]`

## Operational Notes

Add project-specific notes here:
- Key dependencies or environment variables
- Database or external service requirements
- Authentication or API key requirements

### Codebase Patterns

Document key architectural patterns:
- Entry points and main flow
- Key modules and their responsibilities
- Testing patterns
- Common conventions
```

---

## 8. Version: `.claude/ralph/VERSION`

Create this file (overwrite if exists):

```
1.0.0
```

---

## 9. Template: `docs/specs/README.md`

Create this file **only if it does not exist**:

```markdown
# Specs

Detailed specifications for backlog items that are ready to be worked on.

## Naming Convention

```
ITEM-XXX-short-description.md
```

Examples:
- `ITEM-001-session-pause-resume.md`
- `ITEM-015-browser-audio-recording.md`

## Template

```markdown
# ITEM-XXX: Title

**Status:** Specced | In Progress | Done
**Phase:** 1 | 2 | 3 | 4
**Type:** feature | bug | improvement | debt

## Goal

*One sentence: what does success look like?*

## Context

*Background, why this matters, related items.*

## Requirements

- [ ] Requirement 1
- [ ] Requirement 2
- [ ] Requirement 3

## Approach

*Suggested implementation steps.*

1. Step one
2. Step two
3. Step three

## Files Likely Affected

- `path/to/file.py` - reason
- `path/to/other.py` - reason

## Validation

*How to verify it works.*

- [ ] Manual test: description
- [ ] Automated test: description

## Out of Scope

*What this does NOT include (prevents scope creep).*

- Not doing X
- Not doing Y

## Open Questions

*Anything still unclear.*

- Question 1?
- Question 2?

## References

- [Roadmap doc](../roadmap-support/relevant-doc.md)
- Related: ITEM-XXX
```

## Lifecycle

1. Item added to roadmap with work breakdown
2. Spec generated by ralph spec mode
3. Work begins: status -> "In Progress"
4. Work complete: status -> "Done"

## Tips

- Keep specs focused - one deliverable per spec
- Include "Out of Scope" to prevent creep
- Link to relevant roadmap docs for context
- Update spec as understanding evolves
```

---

## 10. Placeholder: `docs/roadmap.md`

Create this file **only if it does not exist**:

```markdown
# Project Roadmap

Run `/birth-ralph:roadmap` to set up your project roadmap.
```

---

## 11. Directory: `docs/roadmap-support/`

Create this directory if it does not exist.

---

## 12. Project instructions: `CLAUDE.md`

**If file does not exist:** Create it with:

```markdown
# Project Instructions

See [.claude/ralph/AGENTS.md](.claude/ralph/AGENTS.md) for project commands and context.
```

**If file exists:** Add the following line if not already present:

```markdown
See [.claude/ralph/AGENTS.md](.claude/ralph/AGENTS.md) for project commands and context.
```

---

## After Installation

Report what was created:

```
birth-ralph installed successfully!

Created:
- .claude/settings.json (or merged Stop hook)
- .claude/scripts/notify.py
- .claude/scripts/loop.py
- .claude/ralph/PROMPT_spec.md
- .claude/ralph/PROMPT_plan.md
- .claude/ralph/PROMPT_build.md
- .claude/ralph/AGENTS.md
- .claude/ralph/VERSION
- docs/specs/README.md
- docs/roadmap.md
- docs/roadmap-support/
- CLAUDE.md (or updated)

Next steps:
1. Run /birth-ralph:roadmap to create your project roadmap
2. Or run /birth-ralph:assess to check project status
```
