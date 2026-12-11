# Code graph tools: GitNexus and alternatives (2026-12-11)

| Tool | Good fit | Upstream license |
|---|---|---|
| [GitNexus](https://github.com/abhigyanpatwari/GitNexus) | Local code graph for symbols, caller/callee navigation and execution flows. | PolyForm-Noncommercial-1.0.0 |
| [Codebase Memory MCP](https://github.com/DeusData/codebase-memory-mcp) | Persistent local code graph and symbol lookup exposed to coding agents through MCP. | MIT |
| [Graphify](https://github.com/Graphify-Labs/graphify) | Builds a browsable knowledge graph across code, docs and other project artifacts. | Apache-2.0 |
| [CodeGraphContext](https://github.com/CodeGraphContext/CodeGraphContext) | CLI and MCP server for querying a code graph backed by a graph database. | MIT |

## Reproducible smoke result

[Npm GitNexus 1.6.12](https://www.npmjs.com/package/gitnexus/v/1.6.12) indexed a synthetic three-file TypeScript repository in isolated index-only mode. Package lifecycle scripts, embeddings, outbound sockets and editor/MCP setup were not used. The index contained 9 nodes, 16 edges, one cluster and one execution flow. Exact symbol lookup found `checkout` as a direct caller of `totalWithTax` and returned the three-step `appMain → checkout → totalWithTax` flow. Full-text/BM25 search was not available without the database extension. No real repository was indexed, files tracked by the fixture were unchanged, and no instructions or skills were added to the fixture.

The upstream license on GitNexus is noncommercial; do not assume commercial use is permitted. License labels for alternatives are upstream declarations, not dependency audits. Alternatives were reviewed as source links only. This is not a security audit, accuracy benchmark, endorsement, or deployment approval. Rollback: revert the intake commit.

Graphify already exists in the manual skill queue; no duplicate entry was created. The public curated examples are unchanged.
