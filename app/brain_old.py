import json
import requests
from datetime import date

from app.obsidian import search_notes, read_note, write_note, patch_note

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "qwen2.5:1.5b"

TODAY = date.today().isoformat()


SYSTEM_PROMPT = """
You are the planner for an Obsidian based AI Brain.

Return ONLY valid JSON. No markdown. No explanation.

Allowed actions:
- search
- read
- write
- append
- patch
- no_action

Rules:
- Always prefer updating existing notes over creating duplicates.
- People go to People/<Name>.md
- Companies go to Companies/<Name>.md
- Meetings go to Meetings/YYYY-MM-DD Company - Topic.md
- Decisions go to Decisions/YYYY-MM-DD Topic.md
- Daily notes go to Daily/YYYY-MM-DD.md
- Knowledge goes to Knowledge/YYYY-MM-DD Topic.md
- Use Markdown content.
- Use WikiLinks where useful.

JSON format:
{
  "action": "write|append|patch|search|read|no_action",
  "path": "relative/path.md",
  "content": "markdown content",
  "old_string": "",
  "new_string": "",
  "query": "",
  "reason": ""
}
"""


def plan_with_ollama(user_text: str) -> dict:
    prompt = f"""
Date today: {TODAY}

User request:
{user_text}

Create the JSON plan now.
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": OLLAMA_MODEL,
            "prompt": SYSTEM_PROMPT + "\n\n" + prompt,
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0.1
            }
        },
        timeout=120
    )

    response.raise_for_status()
    raw = response.json().get("response", "").strip()

    try:
        return json.loads(raw)
    except Exception:
        return {
            "action": "no_action",
            "reason": f"Invalid JSON from model: {raw}"
        }


def execute_plan(plan: dict):
    action = plan.get("action")

    if action == "search":
        return search_notes(plan.get("query", ""))

    if action == "read":
        return read_note(plan.get("path", ""))

    if action == "write":
        return write_note(
            plan.get("path", ""),
            plan.get("content", ""),
            "overwrite"
        )

    if action == "append":
        return write_note(
            plan.get("path", ""),
            "\n" + plan.get("content", ""),
            "append"
        )

    if action == "patch":
        return patch_note(
            plan.get("path", ""),
            plan.get("old_string", ""),
            plan.get("new_string", ""),
            False
        )

    return {
        "status": "no_action",
        "reason": plan.get("reason", "No valid action.")
    }


def process(user_text: str):
    plan = plan_with_ollama(user_text)
    result = execute_plan(plan)

    return {
        "plan": plan,
        "result": result
    }
