"""
Simple command-line interface to chat with the sports analytics agent.

Run with: python app/cli.py
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent / "src"))
from agent_graph import ask  # noqa: E402

print("Sports Analytics Agent — ask a question, or type 'quit' to exit.")
print("(e.g. 'Which team has scored the most goals as an away team?')\n")

while True:
    question = input("You: ").strip()
    if question.lower() in {"quit", "exit"}:
        break
    if not question:
        continue

    result = ask(question)
    print(f"\nAgent: {result['answer']}")
    print(f"(SQL used: {result['sql']}, attempts: {result['attempts']})")
    if result.get("chart_path"):
        print(f"Chart saved to: {result['chart_path']}")
    print()
