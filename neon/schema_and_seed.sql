-- Sample schema and seed data for learning Neon PostgreSQL + MCP

CREATE TABLE IF NOT EXISTS study_notes (
    id SERIAL PRIMARY KEY,
    topic TEXT NOT NULL,
    summary TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'learning',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS mcp_servers_catalog (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    transport TEXT NOT NULL,
    scope TEXT NOT NULL,
    notes TEXT
);

INSERT INTO study_notes (topic, summary, status)
SELECT * FROM (
    VALUES
        ('MCP stdio transport', 'Runs a local MCP server process over stdin/stdout.', 'completed'),
        ('Project-scoped MCP', 'Store project-specific servers in .agents/mcp_config.json.', 'learning'),
        ('Neon Postgres MCP', 'Connect FastMCP in Python to serverless PostgreSQL.', 'learning')
) AS v(topic, summary, status)
WHERE NOT EXISTS (SELECT 1 FROM study_notes);

INSERT INTO mcp_servers_catalog (name, transport, scope, notes)
VALUES
    ('filesystem', 'stdio', 'global', 'Local filesystem access via npx'),
    ('github', 'http', 'global', 'GitHub Copilot hosted MCP endpoint'),
    ('neon-postgres', 'stdio', 'project', 'Custom Python FastMCP server connected to Neon')
ON CONFLICT (name) DO NOTHING;
