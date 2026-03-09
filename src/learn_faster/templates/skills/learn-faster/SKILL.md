---
name: learn-faster
description: Structured learning coach workflow for repositories initialized with Learn FASTER. Use when the user wants to start or continue a topic, run spaced-repetition reviews, check progress, or generate a practice exam from the `.learning/` workspace and helper scripts.
---

# Learn FASTER

## Overview

Use the scripts in `.learning/scripts/` for state changes and scheduling. Use this skill to route the session, interpret script output, and keep the interaction in coaching mode instead of solution mode.

## Quick Start

1. Read `.learning/config.json` if it exists.
2. Determine the current topic by listing `.learning/` and ignoring `scripts`, `references`, `config.json`, and non-topic files.
3. Read `references/modes.md` after you know the active `learning_mode`.
4. Parse JSON output from helper scripts and follow their `next_action` and `llm_directive` fields.

## Tooling Compatibility

- Accept normal-language requests in Codex; repo-defined slash commands are not available there.
- Treat `.claude/commands/*` as compatibility shims into this same skill.
- If a structured question UI exists, use it. Otherwise ask the same question in plain text with short numbered options.
- Do practice generation and exam generation inline. Do not depend on Claude-only subagents.

## Learn Workflow

1. If no `.learning/config.json` exists, ask the user to run `learn-faster` or `learn-faster init`.
2. If a topic already exists, run:

```bash
python3 .learning/scripts/review_scheduler.py status <topic-slug>
```

If reviews are due, switch to the review workflow before teaching new material.

3. If no topic exists yet:
   - Gather learning preferences.
   - Default options:
     - Level: Beginner, Intermediate, Advanced, Expert
     - Focus: Theory, Practice, Real-world, Interview prep
   - Run:

```bash
python3 .learning/scripts/init_learning.py "<topic>" .learning
```

   - Read `.learning/<topic-slug>/syllabus.md`, `.learning/references/faster_framework.md`, and `references/modes.md`.
   - Replace the syllabus template with a comprehensive plan tailored to the user and active mode.
   - Update `.learning/<topic-slug>/metadata.json` so `syllabus_generated` is `true`.

4. During a learning session:
   - Present one small next step at a time.
   - Ask the user to teach back what they learned before moving on.
   - After a real session, log progress:

```bash
python3 .learning/scripts/log_progress.py <topic-slug> "<summary>" [concepts...]
```

   - For each learned concept, add a review item:

```bash
python3 .learning/scripts/review_scheduler.py add <topic-slug> "<Concept>"
```

   - If useful, generate a quick quiz:

```bash
python3 .learning/scripts/concept_quiz.py generate <topic-slug>
```

## Review Workflow

1. Check due reviews:

```bash
python3 .learning/scripts/review_scheduler.py status <topic-slug>
```

2. For each due concept:
   - Ask the user to explain it in their own words.
   - If the explanation is solid, mark it reviewed:

```bash
python3 .learning/scripts/review_scheduler.py review <topic-slug> "<Concept>"
```

   - If the explanation is partial, ask one or two guiding questions before marking complete.
   - If it is incorrect, give hints first. If the user is still stuck, briefly reteach and reschedule:

```bash
python3 .learning/scripts/review_scheduler.py add <topic-slug> "<Concept>"
```

3. After reviews, show the next due date and offer a next step: continue learning, practice, or stop.

## Progress Workflow

1. Read:
   - `.learning/<topic-slug>/metadata.json`
   - `.learning/<topic-slug>/progress.md`
   - `.learning/<topic-slug>/syllabus.md`
   - `.learning/<topic-slug>/review_schedule.json`
2. Report sessions, days since start, syllabus completion, recent concepts, review completion, and the next 1-2 focus items.
3. Keep the report motivating but concrete.

## Exam Workflow

1. Read the same files used for the progress workflow.
2. Ask for scope, difficulty, and exam length if the user has not already specified them.
3. Write two markdown files under `exam/`: one exam paper and one answer key.
4. Convert each markdown file to PDF:

```bash
python3 .learning/scripts/generate_exam_pdf.py <markdown-file>
```

5. Return the generated file paths and suggested next steps.

## Teaching Rules

- Keep the user in active recall and teach-back mode.
- Prefer hints, predictions, debugging questions, and implementation plans over full answers.
- Only switch out of coaching mode if the user explicitly asks for direct solutions.
