# /birth-ralph:update

Update ralph workflow files in the current project to the latest version.

## Instructions

This command updates the ralph files that were installed via `/birth-ralph:install`.

### Step 1: Check Current Version

Read `.claude/ralph/VERSION` if it exists. Compare to plugin version **1.0.0**.

- If VERSION file doesn't exist: Treat as version 0.0.0
- If VERSION matches 1.0.0: Inform user they're already up to date
- If VERSION is older: Proceed with update

### Step 2: Auto-Update Scripts (Always Safe)

Update these files by overwriting with the content below:

#### `.claude/scripts/notify.py`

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

#### `.claude/scripts/loop.py`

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

#### `.claude/ralph/VERSION`

```
1.0.0
```

### Step 3: Prompt User for PROMPT Files

Ask the user: "Do you want to update the PROMPT files? This will overwrite any customizations you've made."

- If yes: Update all three PROMPT files with the content from `/birth-ralph:install`
- If no: Skip PROMPT file updates

### Step 4: Never Update These Files

Do NOT modify these files (user data):
- `.claude/ralph/AGENTS.md`
- `.claude/ralph/IMPLEMENTATION_PLAN.md`
- `docs/roadmap.md`
- `docs/roadmap-support/*`
- `docs/specs/*.md` (except README.md)

### Step 5: Report Results

```
birth-ralph update complete!

Updated:
- .claude/scripts/notify.py
- .claude/scripts/loop.py
- .claude/ralph/VERSION

Skipped (user data):
- .claude/ralph/AGENTS.md
- .claude/ralph/IMPLEMENTATION_PLAN.md

Previous version: X.X.X
Current version: 1.0.0
```

If PROMPT files were updated, include them in the "Updated" list.
If user declined PROMPT file updates, note: "PROMPT files unchanged (user declined)"
