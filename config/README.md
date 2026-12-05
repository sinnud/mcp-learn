# Gemini & Antigravity Configuration Backup

This directory stores sanitized backups of the configuration files from `~/.gemini/`. The folder structure mirrors `~/.gemini/` so each file's target location is unambiguous.

> **Security Warning:** Never commit real tokens, credentials, or API keys into this repository. In `config/mcp_config.json`, the GitHub Personal Access Token (`Authorization: Bearer ...`) has been replaced with `YOUR_GITHUB_PAT`. Credential and runtime files (such as `oauth_creds.json`, `google_accounts.json`, `state.json`, `history/`, `conversations/`, `cache/`, and `log/`) are intentionally excluded.

---

## File Mapping

| Backup Path (`config/...`) | Target Location (`~/.gemini/...`) | Description |
| :--- | :--- | :--- |
| `config/mcp_config.json` | `~/.gemini/config/mcp_config.json` | Global MCP server registrations (`filesystem`, `github`) used by Antigravity (`agy`). |
| `config/config.json` | `~/.gemini/config/config.json` | Global Antigravity configuration (e.g., enabled plugins). |
| `antigravity-cli/settings.json` | `~/.gemini/antigravity-cli/settings.json` | Antigravity CLI (`agy`) settings (e.g., `trustedWorkspaces`). |
| `settings.json` | `~/.gemini/settings.json` | Legacy Gemini CLI (`gemini`) settings (kept for reference). |

---

## Updating This Backup

Whenever you modify configuration files under `~/.gemini/` (for example, after adding or updating an MCP server with `agy mcp add`), sync the changes back into `config/` **and redact any secrets** before committing:

```bash
cp ~/.gemini/config/config.json config/config/config.json
cp ~/.gemini/antigravity-cli/settings.json config/antigravity-cli/settings.json
cp ~/.gemini/settings.json config/settings.json

# Copy mcp_config.json and replace any Bearer token with YOUR_GITHUB_PAT
sed -E 's/(Bearer )[^"]+/\1YOUR_GITHUB_PAT/g' ~/.gemini/config/mcp_config.json > config/config/mcp_config.json
```

Always check `git diff config/` before committing to verify no personal access tokens or secrets are included.

---

## Restoring to `~/.gemini/`

To restore these configuration files on a new machine or after a reset:

```bash
mkdir -p ~/.gemini/config ~/.gemini/antigravity-cli
cp config/config/mcp_config.json ~/.gemini/config/mcp_config.json
cp config/config/config.json ~/.gemini/config/config.json
cp config/antigravity-cli/settings.json ~/.gemini/antigravity-cli/settings.json
cp config/settings.json ~/.gemini/settings.json
```

Then re-apply your GitHub PAT to `~/.gemini/config/mcp_config.json` (without saving it to shell history):

```bash
read -rsp "Enter GitHub PAT: " GITHUB_PAT && echo
agy mcp add --header "Authorization: Bearer $GITHUB_PAT" github https://api.githubcopilot.com/mcp/
unset GITHUB_PAT
```
