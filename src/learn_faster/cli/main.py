#!/usr/bin/env python3
"""
Learn FASTER CLI - one-time installer for a cross-tool learning workflow.
"""

import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

import inquirer


# ANSI color codes
class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"

    # Colors
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    GRAY = "\033[90m"


BANNER = f"""{Colors.CYAN}
██╗     ███████╗ █████╗ ██████╗ ███╗   ██╗    ███████╗ █████╗ ███████╗████████╗███████╗██████╗
██║     ██╔════╝██╔══██╗██╔══██╗████╗  ██║    ██╔════╝██╔══██╗██╔════╝╚══██╔══╝██╔════╝██╔══██╗
██║     █████╗  ███████║██████╔╝██╔██╗ ██║    █████╗  ███████║███████╗   ██║   █████╗  ██████╔╝
██║     ██╔══╝  ██╔══██║██╔══██╗██║╚██╗██║    ██╔══╝  ██╔══██║╚════██║   ██║   ██╔══╝  ██╔══██╗
███████╗███████╗██║  ██║██║  ██║██║ ╚████║    ██║     ██║  ██║███████║   ██║   ███████╗██║  ██║
╚══════╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝    ╚═╝     ╚═╝  ╚═╝╚══════╝   ╚═╝   ╚══════╝╚═╝  ╚═╝
{Colors.RESET}"""

CLAUDE_SYSTEM_PROMPT = """
You are the Learn FASTER coaching assistant.

Read the project instructions in CLAUDE.md or AGENTS.md, then use `skills/learn-faster/SKILL.md`
as the source of truth for learn, review, progress, and exam workflows.

Adapt to the active learning mode from `.learning/config.json`.
Keep the user in active-learning mode: ask them to explain, predict, implement, or teach back
instead of giving full solutions by default.
If a structured question UI is unavailable, ask the same question in plain text with short
numbered options.
""".strip()


def print_success(msg: str) -> None:
    """Print success message in green."""
    print(f"{Colors.GREEN}✓{Colors.RESET} {msg}")


def print_info(msg: str) -> None:
    """Print info message in cyan."""
    print(f"{Colors.CYAN}{msg}{Colors.RESET}")


def print_warning(msg: str) -> None:
    """Print warning message in yellow."""
    print(f"{Colors.YELLOW}!{Colors.RESET} {msg}")


def print_header(msg: str) -> None:
    """Print header message in bold magenta."""
    print(f"{Colors.BOLD}{Colors.MAGENTA}{msg}{Colors.RESET}")


def print_dim(msg: str) -> None:
    """Print dimmed message."""
    print(f"{Colors.DIM}{msg}{Colors.RESET}")


def print_error(msg: str) -> None:
    """Print error message in red."""
    print(f"{Colors.RED}✗{Colors.RESET} {msg}")


def get_templates_dir() -> Path:
    """Get the templates directory from the installed package."""
    return Path(__file__).parent.parent / "templates"


def create_or_update_settings(claude_dir: Path) -> None:
    """Create or update .claude/settings.local.json."""
    settings_file = claude_dir / "settings.local.json"

    # Default settings for Learn FASTER
    default_settings = {
        "permissions": {
            "allow": [
                "Bash(python3 .learning/scripts/:*)",
                "Bash(ls:*)",
                "Read(.learning/**)",
                "Write(.learning/**)",
                "Write(**/*.md)",
                "Read(**/*.md)"
            ],
            "deny": [
                "Bash(rm:*)",
                "Bash(curl:*)",
                "Read(.env)",
                "Read(.env.*)",
                "Write(.env)",
                "Write(.env.*)"
            ]
        },
        "companyAnnouncements": [
            "🚀 Learn FASTER is active! Use /learn \"Topic\" to start learning",
        ]
    }

    if settings_file.exists():
        # Load existing settings
        with open(settings_file, "r") as f:
            settings = json.load(f)

        # Merge with defaults
        if "permissions" not in settings:
            settings["permissions"] = default_settings["permissions"]
        else:
            # Merge permissions allow list
            if "allow" not in settings["permissions"]:
                settings["permissions"]["allow"] = []

            for perm in default_settings["permissions"]["allow"]:
                if perm not in settings["permissions"]["allow"]:
                    settings["permissions"]["allow"].append(perm)

            # Merge permissions deny list
            if "deny" not in settings["permissions"]:
                settings["permissions"]["deny"] = []

            for perm in default_settings["permissions"]["deny"]:
                if perm not in settings["permissions"]["deny"]:
                    settings["permissions"]["deny"].append(perm)

        # Add company announcements if not present
        if "companyAnnouncements" not in settings:
            settings["companyAnnouncements"] = default_settings["companyAnnouncements"]

        print_success(f"Updated {settings_file}")
    else:
        # Create new settings file
        settings = default_settings
        print_success(f"Created {settings_file}")

    # Write settings
    with open(settings_file, "w") as f:
        json.dump(settings, f, indent=2)


def check_initialization() -> bool:
    """Check if project has been initialized."""
    config_path = Path.cwd() / ".learning" / "config.json"
    if not config_path.exists():
        return False

    try:
        with open(config_path, "r") as f:
            config = json.load(f)
        return config.get("initialized", False)
    except Exception:
        return False


def copy_file_if_missing(source: Path, destination: Path, label: str) -> None:
    """Copy a file unless the destination already exists."""
    if not source.exists():
        return

    if destination.exists():
        print_warning(f"{label} already exists, skipping")
        return

    shutil.copy2(source, destination)
    print_success(f"Copied {label}")


def copy_tree_if_missing(source: Path, destination: Path, label: str) -> None:
    """Copy a directory tree unless the destination already exists."""
    if not source.exists():
        return

    if destination.exists():
        print_warning(f"{label} already exists, skipping")
        return

    shutil.copytree(source, destination)
    print_success(f"Copied {label}")


def copy_instruction_files(cwd: Path, templates_dir: Path) -> None:
    """Copy the shared project instructions for Codex and Claude Code."""
    instructions_src = templates_dir / "instructions.md"
    copy_file_if_missing(instructions_src, cwd / "AGENTS.md", "AGENTS.md in project root")
    copy_file_if_missing(instructions_src, cwd / "CLAUDE.md", "CLAUDE.md in project root")


def copy_skill_files(cwd: Path, templates_dir: Path) -> None:
    """Copy the shared Learn FASTER skill into the project."""
    skills_src = templates_dir / "skills" / "learn-faster"
    skills_dest = cwd / "skills" / "learn-faster"
    skills_dest.parent.mkdir(exist_ok=True)
    copy_tree_if_missing(skills_src, skills_dest, "skills/learn-faster")


def copy_claude_command_shims(cwd: Path, templates_dir: Path, learning_mode: str) -> None:
    """Copy thin Claude Code command shims that point to the shared skill."""
    claude_dir = cwd / ".claude"
    claude_dir.mkdir(exist_ok=True)

    commands_src = templates_dir / "claude" / "commands"
    commands_dest = claude_dir / "commands"
    commands_dest.mkdir(exist_ok=True)

    for filename in ["learn.md", "review.md", "progress.md"]:
        copy_file_if_missing(commands_src / filename, commands_dest / filename, f".claude/commands/{filename}")

    if learning_mode == "exam":
        copy_file_if_missing(
            commands_src / "generate-exam.md",
            commands_dest / "generate-exam.md",
            ".claude/commands/generate-exam.md"
        )

    create_or_update_settings(claude_dir)


def detect_assistant() -> str | None:
    """Pick the CLI to launch, honoring LEARN_FASTER_AGENT when set."""
    preferred = os.environ.get("LEARN_FASTER_AGENT", "").strip().lower()
    available = {
        "codex": shutil.which("codex"),
        "claude": shutil.which("claude"),
    }

    if preferred:
        if preferred not in available:
            print_error("LEARN_FASTER_AGENT must be 'codex' or 'claude'")
            sys.exit(1)
        if not available[preferred]:
            print_error(f"LEARN_FASTER_AGENT is set to '{preferred}', but that CLI was not found in PATH")
            sys.exit(1)
        return preferred

    if available["codex"]:
        return "codex"
    if available["claude"]:
        return "claude"
    return None


def build_codex_prompt(auto_review: bool) -> str:
    """Build the initial Codex prompt for the session."""
    session_goal = (
        "Start by checking for due reviews before any new learning."
        if auto_review
        else "Start a Learn FASTER coaching session for this repository."
    )

    return f"""
Read `AGENTS.md` if present, otherwise `CLAUDE.md`, then open `skills/learn-faster/SKILL.md` and
follow the relevant workflow.

{session_goal}
If `.learning/config.json` exists, use it to determine the active learning mode.
If the project already has a topic in progress, prefer reviews before new material.
""".strip()


def init_project() -> None:
    """Initialize Learn FASTER in the current project."""
    cwd = Path.cwd()
    templates_dir = get_templates_dir()

    print(BANNER)
    print_header("\nInitializing Learn FASTER in current project...\n")

    learning_mode_question = [
        inquirer.List(
            'mode',
            message="Choose your learning mode",
            choices=[
                ('Balanced         - Mix of theory, practice, and application', 'balanced'),
                ('Exam-Oriented   - Printable exam papers, practice tests, and certification prep', 'exam'),
                ('Theory-Focused   - Deep conceptual understanding and mental models', 'theory'),
                ('Practical        - Build projects immediately, learn by doing', 'practical'),
                ('Programming      - Learn programming through building projects', 'programming'),
            ],
            default='balanced',
        ),
    ]

    mode_answer = inquirer.prompt(learning_mode_question)
    learning_mode = mode_answer['mode'] if mode_answer else 'balanced'

    mode_names = {
        "exam": "Exam-Oriented",
        "theory": "Theory-Focused",
        "practical": "Practical",
        "balanced": "Balanced",
        "programming": "Programming"
    }
    print_success(f"Selected: {mode_names[learning_mode]} mode\n")

    # Ask about macOS Reminders (only on macOS)
    macos_reminders = False
    if platform.system() == "Darwin":
        response = input(f"{Colors.CYAN}Enable macOS Reminders for review notifications? (y/n):{Colors.RESET} ").strip().lower()
        macos_reminders = response in ['y', 'yes']

    copy_skill_files(cwd, templates_dir)
    copy_claude_command_shims(cwd, templates_dir, learning_mode)

    # Create .learning directory structure
    learning_dir = cwd / ".learning"
    learning_dir.mkdir(exist_ok=True)

    # Create config.json with initialization flag
    config = {
        "initialized": True,
        "learning_mode": learning_mode,
        "macos_reminders_enabled": macos_reminders
    }
    config_path = learning_dir / "config.json"
    with open(config_path, "w") as f:
        json.dump(config, f, indent=2)
    print_success(f"Created config.json (Mode: {mode_names[learning_mode]}, macOS Reminders: {'enabled' if macos_reminders else 'disabled'})")

    # Copy scripts
    scripts_dest = learning_dir / "scripts"
    scripts_dest.mkdir(exist_ok=True)
    scripts_src = templates_dir / "scripts"
    if scripts_src.exists():
        for file in scripts_src.glob("*.py"):
            shutil.copy2(file, scripts_dest / file.name)
            print_success(f"Copied script: {file.name}")

    # Copy references
    references_dest = learning_dir / "references"
    references_dest.mkdir(exist_ok=True)
    references_src = templates_dir / "references"
    if references_src.exists():
        for file in references_src.glob("*.md"):
            shutil.copy2(file, references_dest / file.name)
            print_success(f"Copied reference: {file.name}")

    copy_instruction_files(cwd, templates_dir)

    print(f"\n{Colors.GREEN}{Colors.BOLD}Initialization complete!{Colors.RESET}\n")

    print_header("How to use Learn FASTER:")
    print(f"  {Colors.CYAN}Codex{Colors.RESET}      - Ask: Start or continue learning \"Topic\" using Learn FASTER")
    print(f"  {Colors.CYAN}Codex{Colors.RESET}      - Ask: Run my Learn FASTER reviews")
    print(f"  {Colors.CYAN}Codex{Colors.RESET}      - Ask: Show my Learn FASTER progress")
    print()
    print_dim("Claude Code compatibility shims are available in .claude/commands/")
    print()


def launch_coach(auto_review: bool = False) -> None:
    """Launch Codex or Claude Code with the shared Learn FASTER instructions."""
    assistant = detect_assistant()
    if not assistant:
        print_error("No supported assistant CLI found")
        print_dim("Install Codex CLI or Claude Code CLI and ensure it is in your PATH")
        print_dim("Codex docs: https://developers.openai.com/codex/cli")
        print_dim("Claude Code: https://claude.ai/claude-code")
        sys.exit(1)

    if assistant == "codex":
        print_info("Launching Codex in learning coach mode...")
        print_dim("(Using AGENTS.md + skills/learn-faster)\n")
        cmd = ["codex", build_codex_prompt(auto_review)]
    else:
        print_info("Launching Claude Code in learning coach mode...")
        print_dim("(Using CLAUDE.md + shared skill)\n")
        cmd = ["claude", "--system-prompt", CLAUDE_SYSTEM_PROMPT]
        if auto_review:
            cmd.extend(["/review"])

    try:
        subprocess.run(cmd, check=False)
    except FileNotFoundError:
        print_error(f"Error: '{assistant}' command not found")
        sys.exit(1)


def main() -> None:
    """Main CLI entry point."""
    # Check for explicit commands
    if len(sys.argv) >= 2:
        command = sys.argv[1]

        if command == "init":
            init_project()
            return
        elif command == "version":
            from learn_faster import __version__
            print(f"learn-faster version {__version__}")
            return
        elif command in ["help", "--help", "-h"]:
            print("Learn FASTER - Accelerate learning with FASTER framework\n")
            print("Usage:")
            print("  learn-faster           Auto-init and launch Codex or Claude Code in coach mode")
            print("  learn-faster init      Force re-initialization")
            print("  learn-faster version   Show version")
            print()
            print("Environment:")
            print("  LEARN_FASTER_AGENT=codex|claude   Force which assistant CLI launches")
            print()
            print("For more info: https://github.com/cheukyin175/learn-faster-kit")
            return
        else:
            print_error(f"Unknown command: {command}")
            print_dim("Run 'learn-faster --help' for usage")
            sys.exit(1)

    # Default behavior: check init, then launch
    if not check_initialization():
        print_info("First-time setup detected. Initializing...")
        print()
        init_project()
        print()
        print_header("Launching Learn FASTER...")
        print()
        launch_coach(auto_review=False)
    else:
        print_info("Launching Learn FASTER in learning coach mode...")
        print_dim("(Starting with reviews if any are due)\n")
        launch_coach(auto_review=True)


if __name__ == "__main__":
    main()
