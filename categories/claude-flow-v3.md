# claude-flow v3

claude-flow v3 build-out across its ADRs: core implementation, DDD, deep integration, MCP, memory, performance, security, swarm coordination and CLI modernisation.

9 skills. [Back to the index](README.md) · [All skills](../README.md)

```bash
npx skills add StallionNz/stallionnz-skills --skill v3-core-implementation --skill v3-ddd-architecture --skill v3-integration-deep --skill v3-mcp-optimization --skill v3-memory-unification --skill v3-performance-optimization --skill v3-security-overhaul --skill v3-swarm-coordination --skill v3-cli-modernization
```

| # | Skill | What it's for | Load it when |
| --- | --- | --- | --- |
| 1 | [`v3-core-implementation`](../skills/v3-core-implementation/SKILL.md) | Core module build-out: DDD domains, clean architecture, dependency injection, modular TypeScript. | Core module implementation for claude-flow v3. Implements DDD domains, clean architecture patterns, dependency injection, and modular TypeScript codebase with comprehensive testing. |
| 2 | [`v3-ddd-architecture`](../skills/v3-ddd-architecture/SKILL.md) | Bounded contexts, clean separation of concerns, microkernel pattern. | Domain-Driven Design architecture for claude-flow v3. Implements modular, bounded context architecture with clean separation of concerns and microkernel pattern. |
| 3 | [`v3-integration-deep`](../skills/v3-integration-deep/SKILL.md) | Deep `agentic-flow@alpha` integration per ADR-001 — remove duplicated lines by extending rather than forking. | Deep agentic-flow@alpha integration implementing ADR-001. Eliminates 10,000+ duplicate lines by building claude-flow as specialized extension rather than parallel implementation. |
| 4 | [`v3-mcp-optimization`](../skills/v3-mcp-optimization/SKILL.md) | MCP server optimization: connection pooling, transport layer, tool registry, sub-100 ms responses. | MCP server optimization and transport layer enhancement for claude-flow v3. Implements connection pooling, load balancing, tool registry optimization, and performance monitoring for … |
| 5 | [`v3-memory-unification`](../skills/v3-memory-unification/SKILL.md) | Unify six-plus memory systems into AgentDB with HNSW indexing (ADR-006, ADR-009). | Unify 6+ memory systems into AgentDB with HNSW indexing for 150x-12,500x search improvements. Implements ADR-006 (Unified Memory Service) and ADR-009 (Hybrid Memory Backend). |
| 6 | [`v3-performance-optimization`](../skills/v3-performance-optimization/SKILL.md) | Flash Attention speedups, search improvements, memory reduction, benchmarking. | Achieve aggressive v3 performance targets: 2.49x-7.47x Flash Attention speedup, 150x-12,500x search improvements, 50-75% memory reduction. Comprehensive benchmarking and optimization suite. |
| 7 | [`v3-security-overhaul`](../skills/v3-security-overhaul/SKILL.md) | Secure-by-default patterns and remediation of the tracked critical CVEs. | Complete security architecture overhaul for claude-flow v3. Addresses critical CVEs (CVE-1, CVE-2, CVE-3) and implements secure-by-default patterns. Use for security-first v3 implementation. |
| 8 | [`v3-swarm-coordination`](../skills/v3-swarm-coordination/SKILL.md) | 15-agent hierarchical mesh coordination across the ten ADRs and the 14-week plan. | 15-agent hierarchical mesh coordination for v3 implementation. Orchestrates parallel execution across security, core, and integration domains following 10 ADRs with 14-week timeline. |
| 9 | [`v3-cli-modernization`](../skills/v3-cli-modernization/SKILL.md) | CLI and hooks modernization: interactive prompts, command decomposition, workflow automation. | CLI modernization and hooks system enhancement for claude-flow v3. Implements interactive prompts, command decomposition, enhanced hooks integration, and intelligent workflow automation. |

Each link opens that skill's `SKILL.md`: frontmatter plus the instructions themselves. Read the one you pick, not the whole folder.
