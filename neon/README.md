# Learning Database MCP with Neon PostgreSQL

This folder contains documentation, SQL scripts, and a sample Python MCP server for connecting any MCP-compatible client, including Antigravity (`agy`), GitHub Copilot, and Codex, to a **Neon** PostgreSQL database. The server implementation is client-independent; each client uses its own project-scoped configuration format.

---

## 1. Register a Free Neon Account & Database

Neon offers a free tier with no credit card required:

1. Go to **[https://neon.tech](https://neon.tech)** and click **Sign Up** (GitHub, Google, or email).
2. In the Neon Console, create your first project:
   - **Project name**: e.g. `mcp-learn`
   - **Postgres version**: latest default (e.g. 17)
   - **Region**: choose the closest AWS/Azure region to you
3. **Copy your Postgres connection string (`DATABASE_URL`)**:
   - In the project **Dashboard** -> **Connection Details**, copy the connection string.
   - It looks like:
     ```text
     postgresql://<user>:<password>@ep-xxxx-xxxx.us-east-2.aws.neon.tech/neondb?sslmode=require
     ```
4. *(Optional — only needed for Neon's official remote MCP server)* **Create a Neon API Key**:
   - Go to **Account Settings** -> **API Keys** -> **Create new API key** and save it securely.

---

## 2. Initialize Sample Tables & Data

You can run [`schema_and_seed.sql`](schema_and_seed.sql) in either way:

- **Option 1 (Neon Console):** Open **SQL Editor** in the Neon web console, paste the contents of `schema_and_seed.sql`, and click **Run**.
- **Option 2 (From Debian terminal using Python):** Follow Step 3 below to create your `.env` and virtual environment, then run:
  ```bash
  python3 neon/test_connection.py --init
  ```

---

## 3. Set Up the Local Python Environment (`neon/`)

From the repository root (`/home/sinnud/code/gitcode/mcp-learn`):

```bash
# 1. Create a virtual environment (using uv or python3 -m venv)
uv venv neon/.venv
source neon/.venv/bin/activate
uv pip install -r neon/requirements.txt

# Or with standard venv + pip:
# python3 -m venv neon/.venv
# source neon/.venv/bin/activate
# pip install -r neon/requirements.txt

# 2. Create neon/.env (already ignored by .gitignore)
cp neon/.env.example neon/.env
```

Edit `neon/.env` and set your real `DATABASE_URL` from Neon.

Test the database connection (and optionally seed the tables):

```bash
neon/.venv/bin/python neon/test_connection.py
# Or to also run schema_and_seed.sql:
neon/.venv/bin/python neon/test_connection.py --init
```

---

## 4. Extract an Excel Worksheet and Import It into Neon

The [`userdata_import.py`](userdata_import.py) script exports a selected worksheet to CSV. By default, it selects sheet 2 using one-based numbering and only reads and writes local files; it does not connect to Neon.

The expected workbook is `userdata/2025taxprep.xlsx`. The script uses the selected worksheet's first row as the CSV and table column names. By default, the CSV is written next to the workbook with the sheet number in its name, for example `userdata/2025taxprep_sheet_2.csv`. The `userdata/` directory is ignored by Git; keep personal or financial data there and do not commit it.

If you already created the virtual environment before adding the Excel dependency, update it from the repository root:

```bash
uv pip install -r neon/requirements.txt
```

Export the worksheet locally and review or fix the resulting CSV:

```bash
neon/.venv/bin/python neon/userdata_import.py --sheet-number 2
```

`--sheet-number` is one-based and defaults to `2`, so it can be omitted for the current behavior. If the requested sheet does not exist, the script reports the workbook's sheet count and stops without writing a CSV. You can override the default output path with `--csv`.

After editing the CSV, save it as UTF-8 and upload that existing file with `--upload-csv`. This mode reads the header and validates that all records have the same number of columns; it does not open the workbook or overwrite the CSV:

```bash
neon/.venv/bin/python neon/userdata_import.py \
  --upload-csv \
  --csv userdata/2025taxprep_sheet_2.csv
```

Alternatively, `--upload` exports the selected worksheet and immediately uploads the generated CSV. Do not use `--upload` for a manually fixed CSV, because that mode regenerates the file first.

Before either upload mode, set `DATABASE_URL` or `DATABASE_URL_UNPOOLED` in `neon/.env`. The script prefers `DATABASE_URL_UNPOOLED`; never commit `.env` or paste its connection string into chat. Uploads require confirmation unless `--yes` is passed. The script creates a persistent `public.stg_data` table using the CSV headers as quoted column names and `TEXT` for every column to avoid guessing date or amount types. If `public.stg_data` already exists, it stops without overwriting it. This is a regular staging table, not a PostgreSQL `TEMP` table; it remains in Neon until you remove it, for example:

```sql
DROP TABLE public.stg_data;
```

Only upload financial data to a Neon project where you intend to store it.

## 5. Configure a Project-Scoped MCP Client

The custom server in [`neon_mcp_server.py`](neon_mcp_server.py) is a local `stdio` MCP server. It reads `DATABASE_URL` from `neon/.env` itself, so do not put the database connection string in an agent configuration file.

After completing Step 3, configure the client to run the server with the repository root as its working directory. The examples below use the Linux/macOS virtual-environment interpreter; on Windows, use `neon/.venv/Scripts/python.exe` instead.

Each client has its own project-scoped configuration file:

| Client | Project configuration | Format |
| --- | --- | --- |
| Antigravity CLI (`agy`) | `.agents/mcp_config.json` | JSON |
| GitHub Copilot in VS Code | `.mcp.json` at the repository root | JSON; workspace-root MCP support may require `chat.mcp.workspaceRootConfig.enabled` |
| Codex | `.codex/config.toml` | TOML; project must be trusted |

Use the same server command and script arguments in each client:

```text
command: neon/.venv/bin/python
args: neon/neon_mcp_server.py
```

For example, the Antigravity project config is:

```json
{
  "mcpServers": {
    "neon-postgres": {
      "command": "neon/.venv/bin/python",
      "args": ["neon/neon_mcp_server.py"]
    }
  }
}
```

The Copilot project config uses the same server entry with the required `stdio` type:

```json
{
  "mcpServers": {
    "neon-postgres": {
      "type": "stdio",
      "command": "neon/.venv/bin/python",
      "args": ["neon/neon_mcp_server.py"]
    }
  }
}
```

For Codex, use its TOML format:

```toml
[mcp_servers.neon-postgres]
command = "neon/.venv/bin/python"
args = ["neon/neon_mcp_server.py"]
```

These are project configuration examples, not personal/global settings. Keep any host-specific adaptations project-scoped, and never commit `.env`, connection strings, API keys, or other credentials. The optional official hosted Neon MCP server is a separate HTTP service; its authentication configuration differs between clients.

## 6. Verify the Connection

Start or reload the MCP client and confirm that the `neon-postgres` server is connected and its tools are available. Then try:

- “List the tables in my Neon database.”
- “Describe the `study_notes` table.”
- “Run a read-only query to show the rows in `study_notes`.”

The custom server also exposes `add_study_note`, which inserts a row into `study_notes`. Use it only when you intend to write to the database.
