# Sports Analytics Agent — Natural Language to SQL with Self-Correction

## Problem

Answering a question like "which team had the best away-win record in the last 5 years?" normally means writing SQL by hand. This project builds an autonomous agent (using LangGraph) that takes a natural-language question, writes SQL against a real sports statistics database, executes it, catches and retries on failed queries, and returns a plain-language summary — optionally with a chart.

This is the project that most directly demonstrates "AI agent development" (multi-step reasoning, tool use, error recovery) rather than a single prompt-response wrapper — the specific gap most basic GenAI portfolio projects don't cover.

## Data source

Public sports datasets, e.g.:
- Kaggle: "International Football Results from 1872 to 2024" — search Kaggle for the current version of this dataset
- Or any public dataset covering a sport you know well (recommended, given your own athletics/football background — you'll ask better questions and spot bad answers faster if you understand the domain)

Download a CSV and place it in `data/raw/`, then run `data/init_db.py` to load it into a local SQLite database.

## Status

- [ ] Dataset chosen and loaded into SQLite
- [ ] Agent graph correctly generates and executes SQL for simple questions
- [ ] Self-correction verified — deliberately trigger a bad query and confirm the agent retries
- [ ] At least 5 test questions run and documented (including one that initially failed)
- [ ] CLI interface working
- [ ] Example runs section below filled in with real output

## Architecture

```
User question
     |
     v
[generate_sql] <-------------------+
     |                             | (on SQL error, retry up to 3x)
     v                             |
[execute_sql] ----------------------+
     | (success)
     v
[summarize_result] -- turn rows into a plain-language answer
     |
     v
[chart] (optional, if the result has 2+ columns)
     |
     v
Final answer
```

Built with LangGraph's `StateGraph` — see `src/agent_graph.py` for the actual node/edge definitions and the retry-on-failure loop.

## Tech stack

LangGraph, LangChain, SQLite, an LLM API (OpenAI/Anthropic), matplotlib

## Repo structure

```
03-sports-analytics-agent/
├── data/
│   ├── raw/              # source CSV (gitignored)
│   ├── init_db.py
│   └── README.md
├── src/
│   ├── agent_graph.py
│   └── tools.py
├── app/
│   └── cli.py
├── tests/
│   └── test_tools.py
├── requirements.txt
├── .env.example
└── .gitignore
```

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env  # add your OPENAI_API_KEY
# download a CSV into data/raw/ (see data/README.md), then:
python data/init_db.py
python app/cli.py
```

## Example runs

*(TODO — once working, paste 3-5 real question/answer pairs here, including the SQL the agent generated. Definitely include the one case where it failed on the first try and self-corrected — that's the most interesting part of this project to talk about in an interview.)*

## What this demonstrates

- Agentic system design with explicit state and control flow (not a single LLM call)
- Real error handling: the agent must detect a failed/invalid SQL query and recover, not just crash
- Tool use (SQL execution, charting) orchestrated by the agent, not hardcoded
- A domain you can speak to fluently in an interview, since it draws on your own sport background
