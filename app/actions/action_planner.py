import json
import requests
from app.core.config import OLLAMA_URL, OLLAMA_MODEL


PROMPT = """
You are the action planner for Franz's Brain OS.

Return ONLY valid JSON. No markdown. No explanation.

Create a list of actions.

Allowed skills:
- person
- company
- meeting
- query

Allowed operations:
- create
- update
- search

Return format:
{
  "actions": [
    {
      "skill": "person|company|meeting|query",
      "operation": "create|update|search",
      "payload": {
        "name": "",
        "company": "",
        "phone": "",
        "email": "",
        "position": "",
        "topic": "",
        "summary": "",
        "query": ""
      }
    }
  ]
}

Rules:
- Questions use only query.search.
- If a person works at a company, create/update the person AND update the company contacts.
- If a company is mentioned and may not exist, include company.update.
- Do not write Markdown.
"""


def plan_actions(user_input: str) -> dict:
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": OLLAMA_MODEL,
            "prompt": PROMPT + "\n\nUser request:\n" + user_input,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0.0},
        },
        timeout=180,
    )
    response.raise_for_status()
    raw = response.json().get("response", "").strip()

    try:
        return json.loads(raw)
    except Exception:
        return {
            "actions": [
                {
                    "skill": "query",
                    "operation": "search",
                    "payload": {"query": user_input}
                }
            ]
        }
