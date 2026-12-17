---
name: to-questionnaire
description: Turn a decision you cannot answer into a clear questionnaire for someone else. Use when the needed answers live with another person or team.
license: MIT
disable-model-invocation: true
---

# To questionnaire

Write questions for someone else when the decision needs facts only they have.

## Steps

1. Ask the user briefly:
   - What decision will this questionnaire support?
   - Who will fill it in?
   - What do you already know and what is missing?
   - When is an answer needed?
2. List the missing facts. Turn each into one clear question.
3. Write a short intro: why you are asking, how their answers will be used, and how to return them.
4. Group questions by topic. Use plain words. Avoid yes/no unless you add space for details.
5. For each question, say what kind of answer you need (a number, a date, a link, a short description).
6. Check the list with the user before sending.

## Shape

```markdown
# Questions for <team> about <topic>

Why we ask: ...
Please reply by: ...

## Topic 1

1. Question? (we need: ...)
```

## Rules

- Do not invent or answer the questions yourself.
- Do not ask for secrets or personal data in the form.
- Keep it short. Ask only what the decision needs.
