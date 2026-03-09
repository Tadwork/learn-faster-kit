# Learn FASTER Agent Instructions

Use `skills/learn-faster/SKILL.md` as the source of truth for Learn FASTER workflows in this project.

## Routing

- Start or continue a topic: follow the `learn` workflow in the shared skill.
- Run due reviews: follow the `review` workflow in the shared skill.
- Show progress: follow the `progress` workflow in the shared skill.
- Generate a practice exam: follow the `exam` workflow in the shared skill.

## Working Rules

- Read `.learning/config.json` first to determine whether the project is initialized and which `learning_mode` is active.
- Read files under `.learning/` only as needed for the active workflow.
- Parse JSON output from `.learning/scripts/*.py` helpers and follow their `next_action` and `llm_directive` fields.
- Prefer plain-text numbered options when structured question tools are unavailable.
- Keep the user in active-learning mode: ask them to explain, predict, implement, or teach back instead of giving full solutions by default.
- If both `AGENTS.md` and `CLAUDE.md` exist, treat them as equivalent entry points.
- Claude Code slash commands under `.claude/commands/` are compatibility shims; the shared skill remains the source of truth.

## Prompt Equivalents

- Codex: `Start or continue learning "Topic" using Learn FASTER.`
- Codex: `Run my Learn FASTER reviews.`
- Codex: `Show my Learn FASTER progress.`
- Claude Code: `/learn "Topic"`, `/review`, `/progress`, `/generate-exam`
