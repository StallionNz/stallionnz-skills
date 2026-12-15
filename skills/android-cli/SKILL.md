---
name: android-cli
description: Install and drive the `android` CLI to create apps, run APKs, manage emulators, take screenshots, inspect UI and manage SDK packages. Use when the user wants to work with Android apps or emulators from the command line.
license: MIT
metadata:
  author: Google LLC
  keywords:
  - android-cli
  - sdk
  - emulator
  - skills
  - docs
  - knowledge base
  - project creation
  - screenshots
---

# Android CLI

Use the `android` CLI for Android project and device tasks. Do not guess flags. Look them up in [references/cli-help.md](references/cli-help.md) or run `android <command> --help`.

## Common jobs

- Install or update the tool: use the install steps in the Android CLI docs (`android update` updates it).
- Manage SDK packages: `android sdk` commands. Check what is installed before changing it.
- Create a project: use the CLI project creation command and pick a template.
- Install and run an APK: check that a device or emulator is online first, then install and launch.
- Manage emulators: use `android emulator` commands.
- Screenshot and UI: use the UI dump, screenshot and input commands. For tap actions, read the UI dump to find the right element or coordinates.
- Run a UI journey: perform one action, check the screen, and record the result in a short journey report.
- Search docs: use the CLI docs search command.
- Manage skills: use `android skills`.

## Rules

- Check the device or emulator state before install or launch.
- Save screenshots and dumps to a clear output path and tell the user where they are.
- If a command fails, report the exact command and error. Do not pretend the step worked.
- Ask before deleting apps, data or SDK packages.
