# Data folder

1. Download a public sports dataset CSV (see main README for suggestions) and
   place it in `raw/`.
2. Run `python data/init_db.py` — it will create `sports.db` (a local SQLite
   file, gitignored) and load the CSV into it.
3. Update `SCHEMA_DESCRIPTION` in `src/agent_graph.py` to match the actual
   columns of the table you loaded — the agent needs an accurate schema
   description to write correct SQL.
