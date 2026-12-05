# mcp-learn

Using free Gemini to learn configuration of MCP

## Installing on Debian

### Prerequisites

Ensure `curl` is installed:

```bash
sudo apt update
sudo apt install -y curl
```

---

### 1. Install Antigravity CLI (`agy`)

The [Antigravity CLI (`agy`)](https://antigravity.google/docs/cli/reference) is distributed as a standalone binary and replaces the legacy `gemini` CLI (`@google/gemini-cli`) for individual Google accounts. You do **not** need to install Gemini CLI, Node.js, or Python to run `agy`.

Run the official installer script:

```bash
curl -fsSL https://antigravity.google/cli/install.sh | bash
```

The installer places `agy` in `~/.local/bin/agy`. If `~/.local/bin` is not already in your `PATH`, add it to `~/.bashrc` (or `~/.zshrc`) and reload your shell:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

Verify and launch Antigravity CLI:

```bash
agy --version
agy
```

On first run, follow the on-screen prompts to authenticate with your Google account.

---

### 2. Install Node.js (Optional — for `npx`-based MCP Servers)

`agy` itself does not use Node.js, and remote HTTP MCP servers (such as the GitHub MCP server below) work with `agy` alone. However, if you plan to run local Node-based MCP servers via `npx` (such as the **Official Filesystem MCP Server** below), install **Node.js 20+** and `npm`.

Debian's default APT repositories may ship an older Node.js version, so install Node.js 22 LTS via NodeSource (or use `nvm`):

```bash
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
sudo apt install -y nodejs
```

Verify Node.js and `npm`:

```bash
node -v
npm -v
```

---

## Registering MCP Servers

### Official Filesystem MCP Server

Register the official [Filesystem MCP server](https://github.com/modelcontextprotocol/servers/tree/main/src/filesystem) (`@modelcontextprotocol/server-filesystem`) with Antigravity CLI (`agy`) so the agent can access files in this project directory. *(Requires Node.js / `npx` from Step 2.)*

Run the following command from the root of the repository:

```bash
agy mcp add filesystem npx -y @modelcontextprotocol/server-filesystem "$(pwd)"
```

This adds a `filesystem` entry under `mcpServers` in `~/.gemini/config/mcp_config.json`:

```json
{
  "mcpServers": {
    "filesystem": {
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "/path/to/mcp-learn"
      ],
      "command": "npx",
      "disabled": false
    }
  }
}
```

Verify that the server is registered and enabled:

```bash
agy mcp list
```

Quit and start a new `agy` session so the MCP server's tools are discovered and loaded.

---

### Official GitHub MCP Server

Register the official [GitHub MCP server](https://github.com/github/github-mcp-server) with Antigravity CLI (`agy`) so the agent can interact with GitHub repositories, issues, and pull requests.

#### 1. Create a GitHub Personal Access Token (PAT)

GitHub recommends **Fine-grained personal access tokens** because they let you restrict access to specific repositories and permissions.

**Option A: Fine-grained PAT (Recommended)**

1. Sign in to GitHub, click your profile picture in the upper-right corner, and go to **Settings**.
2. In the left sidebar, scroll to the bottom and click **Developer settings**.
3. Under **Personal access tokens**, click **Fine-grained tokens**, then click **Generate new token**.
4. Configure the token:
   - **Token name**: Give it a descriptive name (e.g., `antigravity-mcp`).
   - **Expiration**: Choose an expiration period (e.g., 30 or 90 days).
   - **Resource owner**: Select your personal account or the target organization.
   - **Repository access**: Select **Only select repositories** (recommended for least privilege) or **All repositories**.
5. Expand **Permissions > Repository permissions** and assign only the permissions you need, such as:
   - **Contents**: `Read and write` (read/edit files, branches, commits)
   - **Issues**: `Read and write` (read, create, and comment on issues)
   - **Pull requests**: `Read and write` (inspect, create, and review PRs)
   - **Metadata**: `Read-only` (selected automatically)
   - *(Optional)* **Actions**: `Read-only` or `Read and write` (inspect or manage workflow runs)
6. Click **Generate token** and copy the token (`github_pat_...`) immediately—GitHub only displays it once.

**Option B: Classic PAT (Fallback)**

If an organization policy or workflow requires a classic token:

1. Go to **Settings > Developer settings > Personal access tokens > Tokens (classic)**.
2. Click **Generate new token > Generate new token (classic)**.
3. Add a **Note**, set an **Expiration**, and select the required scopes (typically `repo`, plus `workflow` or `read:org` if needed).
4. Click **Generate token** and copy the token (`ghp_...`) immediately.

#### 2. Register GitHub MCP with `agy` (Remote HTTP — Recommended)

GitHub hosts an official remote Streamable HTTP endpoint at `https://api.githubcopilot.com/mcp/`, which works directly with `agy` without requiring Docker.

Run the following in your terminal to enter your PAT without saving it in shell history:

```bash
read -rsp "Enter GitHub PAT: " GITHUB_PAT && echo
agy mcp add --header "Authorization: Bearer $GITHUB_PAT" github https://api.githubcopilot.com/mcp/
unset GITHUB_PAT
```

*(Or pass it directly: `agy mcp add --header "Authorization: Bearer YOUR_GITHUB_PAT" github https://api.githubcopilot.com/mcp/`.)*

This adds a `github` entry under `mcpServers` in `~/.gemini/config/mcp_config.json`:

```json
{
  "mcpServers": {
    "github": {
      "disabled": false,
      "headers": {
        "Authorization": "Bearer YOUR_GITHUB_PAT"
      },
      "serverUrl": "https://api.githubcopilot.com/mcp/"
    }
  }
}
```

> **Note:** Antigravity's `mcp_config.json` does not expand shell variables such as `${GITHUB_PAT}` inside header strings, so the token value must be stored in `~/.gemini/config/mcp_config.json`. Keep this file private and never commit tokens to version control.

#### 3. Alternative: Local Docker Stdio Setup

If you have Docker installed and prefer running the official containerized server locally (`ghcr.io/github/github-mcp-server`):

```bash
agy mcp add --env GITHUB_PERSONAL_ACCESS_TOKEN=YOUR_GITHUB_PAT github -- docker run -i --rm -e GITHUB_PERSONAL_ACCESS_TOKEN ghcr.io/github/github-mcp-server
```

#### 4. Verify and Reload

Check that the `github` MCP server is registered and enabled:

```bash
agy mcp list
```

Quit and start a new `agy` session so the GitHub MCP server's tools are discovered and loaded.

---

## Configuration Backup (`config/`)

Sanitized backups of the configuration files under `~/.gemini/` are stored in the [`config/`](./config/README.md) directory (mirroring the layout under `~/.gemini/`).

- See [`config/README.md`](./config/README.md) for the exact file-to-path mapping, sync commands, and restore instructions.
- Whenever you update configuration files under `~/.gemini/`, also update the corresponding files in `config/`—making sure to redact any tokens or secrets (such as your GitHub PAT in `mcp_config.json`) before committing.
