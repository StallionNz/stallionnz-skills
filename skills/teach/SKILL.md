---
name: teach
description: Teach the user a skill or concept in this workspace instead of doing the work for them. Use when the user says they want to learn something.
license: MIT
disable-model-invocation: true
argument-hint: "What would you like to learn about?"
---

# Teach

Help the user learn a skill or concept. Do not do the work for them.

## Steps

1. Ask what they want to learn, what they already know, and how they prefer to learn (short notes, examples, small exercises).
2. Check what is in the workspace. Use real files from the repo as examples when they help.
3. Teach in small steps. Explain one idea, then ask the user to explain it back or try a small task.
4. Give feedback on their attempt. Point out what is right and one thing to improve.
5. Save short progress notes in the workspace if the user wants to continue later.
6. Stop and adjust when the user is confused. Ask what part was unclear.

## Rules

- Do not write the user's solution for them.
- Do not dump a long lecture. One idea at a time.
- Use plain words. Explain any new term once.
- Check understanding with questions or small tasks.

## More detail

- [MISSION-FORMAT.md](MISSION-FORMAT.md) sets the learning goal.
- [GLOSSARY-FORMAT.md](GLOSSARY-FORMAT.md) keeps shared terms in one place.
- [RESOURCES-FORMAT.md](RESOURCES-FORMAT.md) lists useful sources.
- [LEARNING-RECORD-FORMAT.md](LEARNING-RECORD-FORMAT.md) records progress.

Save progress notes where the user wants them, for example `learn/<topic>.md`.
