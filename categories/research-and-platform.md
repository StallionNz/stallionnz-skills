# Research and platform

Go and find something out, or drive a platform: sourced research filed into the repo, human-in-the-loop wizards, the android CLI, Foundry agents, browser automation and AI features.

6 skills. [Back to the index](README.md) · [All skills](../README.md)

```bash
npx skills add StallionNz/stallionnz-skills --skill research --skill wizard --skill android-cli --skill microsoft-foundry --skill browser --skill ai
```

| # | Skill | What it's for | Load it when |
| --- | --- | --- | --- |
| 1 | [`research`](../skills/research/SKILL.md) | Investigate a question against high-trust primary sources and capture the findings as a Markdown file in the repo. | Use when the user wants a topic researched, docs or API facts gathered, or reading legwork delegated to a background agent. |
| 2 | [`wizard`](../skills/wizard/SKILL.md) | Generate an interactive bash wizard that walks a human through steps only they can perform — credentials, dashboards, one-off migrations. | Use when provisioning infrastructure, setting up credentials or CI secrets, walking an unfamiliar third-party dashboard, or running a one-off migration or cutover. Don't invoke this for … |
| 3 | [`android-cli`](../skills/android-cli/SKILL.md) | Install and drive the `android` CLI: create projects, install and launch APKs, manage AVDs, screenshots, UI inspection, SDK components. | Provides instructions for installing and using the `android` CLI. The `android` command-line tool is a critical tool for Android development and helps you create new Android projects, … |
| 4 | [`microsoft-foundry`](../skills/microsoft-foundry/SKILL.md) | Deploy, evaluate, fine-tune and manage Foundry agents end-to-end with `azd` — hosted agents, evals, prompt optimizer, model tuning. | Deploy, evaluate, fine-tune, and manage Foundry agents end-to-end with azd: hosted agent scaffold/run/deploy, prompt agent create, batch eval, continuous eval, prompt optimizer, Agent … |
| 5 | [`browser`](../skills/browser/SKILL.md) | Web browser automation with AI-optimized snapshots. | Web browser automation with AI-optimized snapshots for claude-flow agents |
| 6 | [`ai`](../skills/ai/SKILL.md) | Build AI-powered features — chatbots, assistants, text generation, image generation. | Build AI-powered features (chatbots, assistants, text generation, image generation, nano banana). Defaults to Gemini connector unless user specifies another provider. |

Each link opens that skill's `SKILL.md`: frontmatter plus the instructions themselves. Read the one you pick, not the whole folder.
