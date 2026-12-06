# Learning Database MCP with Neon PostgreSQL

This folder contains documentation, SQL scripts, and a sample Python MCP server for learning how to connect **Antigravity** to a free **Neon** serverless PostgreSQL database using **project-scoped** MCP configuration (`.agents/mcp_config.json`).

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

The [`userdata_import.py`](userdata_import.py) script exports the workbook's second worksheet to CSV. By default, it only reads and writes local files; it does not connect to Neon.

The expected workbook is `userdata/2025taxprep.xlsx`. The script selects the second worksheet by position (currently `capital-one-credit-card-2025`), uses its first row as the CSV and table column names, and writes the CSV to `userdata/2025taxprep_second_sheet.csv`. The `userdata/` directory is ignored by Git; keep personal or financial data there and do not commit it.

If you already created the virtual environment before adding the Excel dependency, update it from the repository root:

```bash
uv pip install -r neon/requirements.txt
```

Export the worksheet locally and review the resulting CSV before uploading:

```bash
neon/.venv/bin/python neon/userdata_import.py
```

To load the CSV into Neon, first set `DATABASE_URL` or `DATABASE_URL_UNPOOLED` in `neon/.env`. The script prefers `DATABASE_URL_UNPOOLED`; never commit `.env` or paste its connection string into chat. Then run:

```bash
neon/.venv/bin/python neon/userdata_import.py --upload
```

The script asks for confirmation before connecting. It creates a persistent `public.stg_data` table, using the worksheet headers as quoted column names and `TEXT` for every column to avoid guessing date or amount types. If `public.stg_data` already exists, the script stops without overwriting it. This is a regular staging table, not a PostgreSQL `TEMP` table; it remains in Neon until you remove it, for example:

```sql
DROP TABLE public.stg_data;
```

Only upload financial data to a Neon project where you intend to store it.

## 5. Configure Project-Scoped MCP (`.agents/plugins/<name>/`)

In Antigravity, project-scoped MCP servers are discovered inside a **workspace plugin** under `.agents/plugins/<plugin_name>/` (a bare `.agents/mcp_config.json` is not loaded automatically):

```text
/home/sinnud/code/gitcode/mcp-learn/.agents/plugins/neon-postgres/
├── plugin.json
└── mcp_config.json
```

You have **two ways** to use Neon via MCP (see [`mcp_config.example.json`](mcp_config.example.json)):

### Option A: Your Custom Python MCP Server (`neon-postgres`) — Best for Learning
Runs [`neon_mcp_server.py`](neon_mcp_server.py) locally over `stdio`. Because it reads `DATABASE_URL` from `neon/.env`, **no secrets are stored in `mcp_config.json`**:

```json
{
  "mcpServers": {
    "neon-postgres": {
      "command": "/home/sinnud/code/gitcode/mcp-learn/neon/.venv/bin/python",
      "args": [
        "/home/sinnud/code/gitcode/mcp-learn/neon/neon_mcp_server.py"
      ]
    }
  }
}
```

Tools exposed by `neon_mcp_server.py`:
- `list_tables` — lists tables in the `public` schema
- `describe_table` — inspects columns and data types for a table
- `run_select_query` — executes read-only `SELECT` / `WITH` queries (capped at 100 rows)
- `add_study_note` — inserts a learning note into `study_notes` using parameterized SQL

### Option B: Official Hosted Neon MCP Server (`neon-remote`)
Lets the agent manage Neon projects, branches, and databases via Neon's API:

```json
{
  "mcpServers": {
    "neon-remote": {
      "url": "https://mcp.neon.tech/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_NEON_API_KEY"
      }
    }
  }
}
```

> **Security tip:** Keep `.agents/plugins/` free of real API keys if you plan to `git commit` `.agents/`, or add any `mcp_config.json` containing a `Bearer` token to `.gitignore`.

---

## 6. Activate & Test in VS Code Antigravity

1. Ensure `.agents/plugins/neon-postgres/plugin.json` and `.agents/plugins/neon-postgres/mcp_config.json` exist.
2. In VS Code, press `Ctrl+Shift+P` and run **`Developer: Reload Window`** (or toggle the plugin in Antigravity Customizations).
3. Ask the Antigravity agent:
   - *"List the tables in my Neon database."*
   - *"Describe the `study_notes` table and show all rows."*
   - *"Add a study note about configuring project-scoped workspace plugins."*
