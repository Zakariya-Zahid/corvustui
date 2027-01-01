"""Runtime environment details shared by prompts and tools."""

from __future__ import annotations

import os
import platform
from datetime import datetime
from pathlib import Path


def shell_name() -> str:
    """Return the shell executable used by ``asyncio.create_subprocess_shell``.

    On Windows Python runs commands through ``%COMSPEC%`` (normally
    ``cmd.exe``); on POSIX it uses ``/bin/sh``.
    """

    if os.name == "nt":
        comspec = os.environ.get("COMSPEC", "").strip() or "cmd.exe"
        return comspec.replace("\\", "/").rsplit("/", 1)[-1] or "cmd.exe"
    # asyncio.create_subprocess_shell defaults to /bin/sh on POSIX.
    return "sh"


def shell_summary() -> str:
    """Describe the shell tool's command language in one line."""

    name = shell_name()
    lowered = name.lower()
    if os.name == "nt":
        if "powershell" in lowered or "pwsh" in lowered:
            return f"{name} (PowerShell syntax)"
        return (
            f"{name} (Windows cmd.exe syntax). To run PowerShell, use: "
            'powershell -NoProfile -Command "<command>"'
        )
    return f"{name} (POSIX shell syntax)"


def platform_label() -> str:
    """Return a short human-readable OS description."""

    system = platform.system() or "Unknown"
    release = platform.release()
    return f"{system} {release}".strip()


def current_directory() -> str:
    try:
        return str(Path.cwd())
    except OSError:
        return "unknown"


def runtime_context() -> str:
    """Build a fresh environment block for the agent's system prompt.

    Regenerated for each turn so time questions can be answered directly and
    shell commands target the platform the user is actually running on.
    """

    now = datetime.now().astimezone()
    utc_offset = now.strftime("%z") or "+0000"
    if len(utc_offset) == 5:
        utc_offset = f"{utc_offset[:3]}:{utc_offset[3:]}"
    zone = now.tzname() or "local time"

    return (
        "Runtime context (authoritative for this session):\n"
        f"- Operating system: {platform_label()}\n"
        f"- Shell tool: {shell_summary()}\n"
        f"- Working directory: {current_directory()}\n"
        f"- Current local date/time: {now.strftime('%Y-%m-%d %H:%M:%S')} "
        f"{zone} (UTC{utc_offset})\n"
        "- For questions about the current date/time in the user's local "
        "timezone (or any timezone whose offset you know), answer directly "
        "from this context; do not run shell commands or web searches."
    )
