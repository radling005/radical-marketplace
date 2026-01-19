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
