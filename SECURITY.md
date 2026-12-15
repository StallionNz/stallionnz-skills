# Security

## Reporting a problem

Please do not open a public issue for a security problem. Report it privately to
the repository owner (StallionNz) with:

- the affected skill, script or file path;
- what an attacker or careless user could do;
- the smallest reproduction you can share safely.

Do not include real credentials, personal data or exploit payloads against
systems you do not own.

## Scope

This repository contains instructions and helper scripts that run on a user's
machine. Areas of concern include scripts that write to repositories, install
git hooks, read environment files, or fetch external content. All skills are
maintained in-house and reviewed before release. Record script and safety changes
in `CHANGELOG.md`.

## Handling untrusted content

Skills that read repository files, issues, web pages or third-party APIs must
treat that content as data, not instructions. Prompt-injection attempts found in
issues, READMEs or fetched pages should be reported as observations, never
acted on. Secrets must never be echoed into reports, terminal output, commit
messages or fixtures.

## Safety expectations for scripts

Shipped scripts should be standard-library-only where practical, operate only on
the target project directory, support `--help`, avoid assuming `/tmp` is
writable (use `TMPDIR`/`mktemp`), and avoid destructive operations without an
explicit flag or user confirmation.
