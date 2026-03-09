# Repository Instructions

This repository scaffolds Learn FASTER into other projects.

## Source Of Truth

- Keep the cross-tool learning workflow in [`src/learn_faster/templates/skills/learn-faster/SKILL.md`](/Users/tzvifriedman/dev/learn-faster-kit/src/learn_faster/templates/skills/learn-faster/SKILL.md).
- Keep [`src/learn_faster/templates/instructions.md`](/Users/tzvifriedman/dev/learn-faster-kit/src/learn_faster/templates/instructions.md) thin. It should route agents to the shared skill, not duplicate workflow logic.
- Keep Claude slash-command templates under [`src/learn_faster/templates/claude/commands`](/Users/tzvifriedman/dev/learn-faster-kit/src/learn_faster/templates/claude/commands) as compatibility shims into the shared skill.

## Repo Structure

- CLI entrypoint: [`src/learn_faster/cli/main.py`](/Users/tzvifriedman/dev/learn-faster-kit/src/learn_faster/cli/main.py)
- Installed helper scripts: [`src/learn_faster/templates/scripts`](/Users/tzvifriedman/dev/learn-faster-kit/src/learn_faster/templates/scripts)
- Shared workflow skill: [`src/learn_faster/templates/skills/learn-faster`](/Users/tzvifriedman/dev/learn-faster-kit/src/learn_faster/templates/skills/learn-faster)
- User-facing docs: [`README.md`](/Users/tzvifriedman/dev/learn-faster-kit/README.md)

## Change Rules

- Prefer cross-tool behavior over tool-specific prompt logic.
- Do not reintroduce Claude-only workflow logic as the primary path.
- Keep generated project files aligned with the README install tree and usage examples.

## Verification

- Run `python3 -m compileall src` after Python changes.
- Run `python3 /Users/tzvifriedman/.codex/skills/.system/skill-creator/scripts/quick_validate.py src/learn_faster/templates/skills/learn-faster` after editing the shared skill.
- Run `python3 src/learn_faster/cli/main.py --help` for a basic CLI smoke test.
