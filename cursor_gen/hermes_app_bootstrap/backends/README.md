# Backends

The new Hermes agent can keep the chat channels and swap the brain.

- **This Second Brain:** LLM Wiki MCP → HTTP API on port 19828, plus filesystem MCP on `brain/<profile>/`.
- **Another product:** point `BACKEND_KIND=http_api` at that product’s HTTP API.

See [`AGENTS.md`](./AGENTS.md).
