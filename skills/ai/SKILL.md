---
name: ai
description: Build AI-powered features — chatbots, assistants, text generation, summarisation, image generation — on whichever provider the project already uses or the user names.
---

# Building AI Features

When the user asks for something model-backed (a chatbot, an assistant, text generation, summarisation, extraction, image generation), the provider is a property of *the project*, not of this skill. Establish which one you are building against before you write any model code, and keep that choice out of everything except one small seam.

## Step 1 — Establish the provider

Decide in this order, and stop at the first one that answers:

1. **The user said so.** "Use OpenAI", "build with Claude", "we run Llama locally in Ollama" — that wins, even if the project currently uses something else.
2. **The project already depends on one.** Grep the manifests, lockfile and imports for provider SDKs, and read `.env.example`, settings and config for API keys and base URLs. An existing dependency beats introducing a new one, and a project that already calls one provider should keep calling it unless the user asks otherwise.
3. **The environment provides one.** If the workspace exposes a credential mechanism — injected secrets listed in the system context, a secrets manager, a preconfigured gateway or base URL — bind to that rather than minting a new key.
4. **Ask, once.** If none of the above settles it, ask a single question naming the realistic options (a hosted API from a named vendor, or a self-hosted/OpenAI-compatible endpoint) and the trade-offs that matter here (cost, latency, data residency, whether a key already exists). Do not silently default to a favourite vendor, and do not ask a second time after the user answers.

| Family | Typical package | Usual credential |
| --- | --- | --- |
| OpenAI | `openai` | `OPENAI_API_KEY` |
| Anthropic | `anthropic` | `ANTHROPIC_API_KEY` |
| Google Gemini | `google-genai` | `GEMINI_API_KEY` or `GOOGLE_API_KEY` |
| Any OpenAI-compatible server (Ollama, vLLM, LM Studio, llama.cpp, Azure OpenAI, OpenRouter, Groq) | `openai` with a custom `base_url` | often none locally, otherwise that service's key |
| Anything else | direct REST calls | per that provider's docs |

Package names, model ids and parameter names drift between versions and vendors. Confirm them against the provider's current docs rather than memory, and verify the model you name actually exists for that account before building on it.

## Step 2 — Resolve credentials without hardcoding them

- Read keys from the environment (or the workspace's secret mechanism), never from a literal in source. A key committed once is a key that has to be rotated.
- Record the *name* of any new variable in `.env.example`; never write a value into a file that is tracked.
- If the key is missing, stop and say exactly which variable the user needs to set. Do not invent a placeholder and report the feature as working — an auth failure dressed up as success is worse than an honest "not run".

## Step 3 — Put the provider behind one seam

Model calls go behind one small module — for example `ai_client.complete(messages, **opts)` and `ai_client.generate_images(prompt, n)`. Everything else in the feature calls that, never a vendor SDK directly.

- Keep the model id in config (one value), not scattered through call sites.
- Give the seam a timeout, so a hung request cannot block a UI or a request handler.
- Return the text (or image bytes), the usage/cost figures if the provider reports them, and the error unchanged enough to debug.
- Why it matters: switching provider, or downgrading to a cheaper model, becomes a config change instead of an audit of every call site — and tests can substitute a fake without network access.

Follow the project's existing conventions: if it already has a client wrapper, extend it instead of adding a second parallel one. Do not reach for a framework (LangChain, LiteLLM, Vercel AI SDK, …) unless the project already uses it or the user asks — for most features a 40-line wrapper is the whole abstraction you need.

## Step 4 — Choose the model for the job

Match capability to task, and prefer the cheapest model that is clearly adequate:

- **Chat / assistant** — an instruction-tuned chat model; streaming if the UI shows a reply forming.
- **Summarise, extract, classify** — a small model, and structured output (JSON mode / tool schema) when the provider offers it, rather than parsing prose with a regex.
- **Code generation or refactoring** — a code-tuned model if the provider has one.
- **Images** — the provider's image model. Size, aspect ratio and count parameters differ per vendor; read them from docs rather than guessing.
- **Vision or audio** — only if the task needs it, and only after checking the chosen model accepts that input.

## Step 5 — Build the feature, not the demo

Production behaviour, regardless of vendor:

- **Failures** — handle 429 and 5xx with bounded retry and backoff; do not retry 4xx. Surface a readable error to the user instead of a spinner that never stops.
- **Limits** — know the context window; truncate or chunk deliberately, and cap output tokens so one request cannot run up a bill.
- **Cost and latency** — cache identical requests where sensible, and avoid re-sending the same large prompt on every keystroke or render.
- **Untrusted input** — anything the model reads can try to redirect it (prompt injection); never let model output alone authorise an action with side effects.
- **Logging** — log request ids, latency and token counts; do not log keys, and be careful with full prompts and user content.
- **Images** — write generated bytes into the project's own storage, following its conventions for static assets, and reference the local file rather than a provider URL that expires.

## Step 6 — Verify, and be honest about what ran

- Test the feature against a fake or stubbed client so the suite needs no key and no network.
- If a real credential is available and a single call is cheap, make one end-to-end call and report the provider and model actually used.
- If no credential was available, say plainly that the live path was not exercised. Do not describe a feature as working when only the stub was run.

## Hard rules

- Never assume a vendor because an example here used one; the provider comes from the user or the project.
- Never silently substitute a different provider, model, or self-hosted endpoint.
- Never commit, print, or paste a key into a file or a message.
- Never claim a model id or SDK call works without checking it against current docs or a real run.
