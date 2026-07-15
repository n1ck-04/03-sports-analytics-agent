"""
LangGraph agent: natural language -> SQL -> execute (retry on failure) ->
plain-language summary -> optional chart.
"""

import os
from typing import Optional, TypedDict

from dotenv import load_dotenv
from langchain.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph

from tools import SQLExecutionError, generate_chart, run_sql_query

load_dotenv()

# TODO: update this to match the real columns from data/init_db.py's output.
SCHEMA_DESCRIPTION = """
Table: matches
Columns:
- date (TEXT, format YYYY-MM-DD)
- home_team (TEXT)
- away_team (TEXT)
- home_score (INTEGER)
- away_score (INTEGER)
- tournament (TEXT)
- country (TEXT)
"""

MAX_RETRIES = 3


class AgentState(TypedDict):
    question: str
    sql: str
    result_df: Optional[object]
    error: Optional[str]
    attempts: int
    answer: str
    chart_path: Optional[str]


def get_llm():
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("Set OPENAI_API_KEY in .env")
    return ChatOpenAI(model="gpt-4o-mini", temperature=0)


SQL_PROMPT = ChatPromptTemplate.from_template(
    """You write SQLite SELECT queries. Use only this schema:
{schema}

Question: {question}
{error_context}

Respond with ONLY the SQL query, no explanation, no markdown fences."""
)

SUMMARY_PROMPT = ChatPromptTemplate.from_template(
    """Question: {question}
SQL used: {sql}
Result (first rows): {result_preview}

Write a short, plain-language answer to the question based on this result."""
)


def generate_sql(state: AgentState) -> AgentState:
    llm = get_llm()
    error_context = (
        f"\nYour previous query failed with: {state.get('error')}\nFix it."
        if state.get("error")
        else ""
    )
    chain = SQL_PROMPT | llm
    response = chain.invoke(
        {"schema": SCHEMA_DESCRIPTION, "question": state["question"], "error_context": error_context}
    )
    sql = response.content.strip().strip("```sql").strip("```").strip()
    return {**state, "sql": sql, "attempts": state.get("attempts", 0) + 1}


def execute_sql(state: AgentState) -> AgentState:
    try:
        df = run_sql_query(state["sql"])
        return {**state, "result_df": df, "error": None}
    except SQLExecutionError as e:
        return {**state, "error": str(e)}


def should_retry(state: AgentState) -> str:
    if state.get("error") and state["attempts"] < MAX_RETRIES:
        return "retry"
    if state.get("error"):
        return "give_up"
    return "summarize"


def summarize_result(state: AgentState) -> AgentState:
    df = state["result_df"]
    llm = get_llm()
    chain = SUMMARY_PROMPT | llm
    preview = df.head(10).to_string() if df is not None and not df.empty else "no rows"
    response = chain.invoke({"question": state["question"], "sql": state["sql"], "result_preview": preview})
    return {**state, "answer": response.content}


def give_up(state: AgentState) -> AgentState:
    return {
        **state,
        "answer": f"I couldn't produce a working query after {MAX_RETRIES} attempts. Last error: {state.get('error')}",
    }


def maybe_generate_chart(state: AgentState) -> AgentState:
    df = state.get("result_df")
    if df is None or df.empty or len(df.columns) < 2:
        return state
    try:
        x, y = df.columns[0], df.columns[1]
        path = generate_chart(df, x, y, title=state["question"])
        return {**state, "chart_path": path}
    except Exception:
        # Charting is a nice-to-have; don't fail the whole answer over it.
        return state


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("generate_sql", generate_sql)
    graph.add_node("execute_sql", execute_sql)
    graph.add_node("summarize_result", summarize_result)
    graph.add_node("give_up", give_up)
    graph.add_node("chart", maybe_generate_chart)

    graph.set_entry_point("generate_sql")
    graph.add_edge("generate_sql", "execute_sql")
    graph.add_conditional_edges(
        "execute_sql",
        should_retry,
        {"retry": "generate_sql", "give_up": "give_up", "summarize": "summarize_result"},
    )
    graph.add_edge("summarize_result", "chart")
    graph.add_edge("chart", END)
    graph.add_edge("give_up", END)

    return graph.compile()


def ask(question: str) -> AgentState:
    app = build_graph()
    initial_state: AgentState = {
        "question": question,
        "sql": "",
        "result_df": None,
        "error": None,
        "attempts": 0,
        "answer": "",
        "chart_path": None,
    }
    return app.invoke(initial_state)


if __name__ == "__main__":
    import sys

    q = sys.argv[1] if len(sys.argv) > 1 else "How many matches are in the database?"
    result = ask(q)
    print(result["answer"])
    if result.get("chart_path"):
        print(f"Chart saved to {result['chart_path']}")
