# Orchestrator

The service behind Applied Commons: a FastAPI application over PostgreSQL. It holds the catalogue (needs, capability maps, capabilities, technologies, designs, sources and the library) and a job queue. A worker claims a job, does the research or drafting its input describes, and returns a result that the service checks before it stores anything.

| Folder | Holds |
| --- | --- |
| `app/` | The API. `main.py` jobs and catalogue; `graph.py` needs to designs; `research.py` job instructions and result checks; `packs.py` pack drafting; `library.py`, `knowledge.py`, `acceptance.py`. |
| `database/` | `schema.sql` and the numbered migrations. |
| `ops/` | Scripts run on the host (backup, source checks, design archiving, deploy, pack drafting, map QA) and their systemd units. |
| `tests/` | `python3 -m pytest orchestrator/tests`, against a scratch PostgreSQL. |
