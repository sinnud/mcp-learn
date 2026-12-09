# mcp-learn

Examples for learning and using Model Context Protocol (MCP) servers.

## Project-scoped MCP configuration

This repository keeps one sanitized MCP configuration sample at
[`config/mcp_config.json`](./config/mcp_config.json). It currently defines the
Fetch server, which retrieves public web pages and extracts their content as
Markdown.

The sample is a source for the server definition; MCP clients do not all load
the same file or configuration format. When configuring an agent for this
repository, create or update that agent's native **project-scoped** file from
the sample:

| Agent | Project-scoped configuration |
| --- | --- |
| Antigravity CLI (`agy`) | `.agents/mcp_config.json` |
| GitHub Copilot in VS Code | `.mcp.json` at the repository root |
| Codex | `.codex/config.toml` (for trusted projects) |

Adapt the sample to the target client's required format. For example, Copilot
requires a `type: "stdio"` field, while Codex uses TOML.

Do not store personal or global MCP configuration in this repository. Do not
copy configuration into `~/.gemini`, `~/.copilot`, or `~/.codex`. Keep
project-specific configuration with the project, and keep credentials,
machine-specific paths, and private data out of committed files. Use the
client's supported OAuth or environment-variable mechanism when a server
requires credentials.

### Gmail MCP (local Copilot setup)

The ignored root `.mcp.json` configures the `workspace-mcp` server for Gmail
only, in read-only mode. It keeps OAuth values out of the config by reading
`GOOGLE_OAUTH_CLIENT_ID` and `GOOGLE_OAUTH_CLIENT_SECRET` from the environment.
Before starting Copilot in VS Code, install `uv`, enable the Gmail API in a
Google Cloud project, create a Desktop app OAuth client, and set those two
environment variables on the machine running VS Code. Never commit the OAuth
client secret. On first use, approve the Google sign-in prompt; then use
**MCP: List Servers** in VS Code to start or inspect the `gmail` server.

## Fetch server

The sample runs the [Model Context Protocol Fetch server](https://github.com/modelcontextprotocol/servers/tree/main/src/fetch)
with `uvx`. Install `uv` first; the first server launch downloads its package
into an isolated environment. The server fetches web content as Markdown and,
by default, blocks private, loopback, and other non-public network addresses.
Do not enable its private-address override for this project.
