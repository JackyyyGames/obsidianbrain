import json
import requests
from datetime import date
from app.core.config import OLLAMA_URL, OLLAMA_MODEL

TODAY = date.today().isoformat()

import re

def deterministic_parse(user_request: str):
    text = user_request.strip()

    m = re.search(r"in the company\s+(.+?)\s+works\s+(.+)$", text, re.I)
    if m:
        company = m.group(1).strip()
        person = m.group(2).strip()
        return {
            "note_type": "company",
            "operation": "update",
            "entity": company,
            "title": "",
            "fields": {
                "name": company,
                "contacts": f"- [[{person}]]"
            },
            "search_query": company,
            "reason": "deterministic company contact update"
        }

    m = re.search(r"the company\s+(.+?)\s+is\s+(.+)$", text, re.I)
    if m:
        company = m.group(1).strip()
        overview = m.group(2).strip()
        return {
            "note_type": "company",
            "operation": "update",
            "entity": company,
            "title": "",
            "fields": {
                "name": company,
                "overview": overview[:1].upper() + overview[1:]
            },
            "search_query": company,
            "reason": "deterministic company overview update"
        }

    return None


SYSTEM_PROMPT = """
You are the structured data planner for Franz's Obsidian AI Brain.

Return ONLY valid JSON. No markdown. No explanation.

You extract structured data only.
You do NOT write Markdown.
You do NOT generate file content.

Allowed note_type:
- person
- company
- meeting
- decision
- daily
- knowledge
- unknown

Allowed operation:
- create
- update
- append
- search
- none

Very important rules:
- If the user asks a question like "what do you know about X", "show me X", "find X", "search X", use operation "search", not create or update.
- Questions must never create or overwrite notes.

- "Create company X" => note_type "company", operation "create", fields.name "X".
- "Add the person X ..." => note_type "person", operation "create", fields.name "X".
- If a person does not clearly already exist, use operation "create", not append.
- If the request adds data to a clearly existing note, use operation "update".
- If a company is mentioned, put it in fields.company.
- If a phone number is mentioned, put it in fields.phone.
- If the user mentions "works at company X", fields.company is X.
- Do not use note_type "unknown" when the user says person, company, meeting, decision, daily, or knowledge.

Return this exact JSON structure:
{
  "note_type": "person|company|meeting|decision|daily|knowledge|unknown",
  "operation": "create|update|append|search|none",
  "entity": "",
  "title": "",
  "fields": {
    "name": "",
    "company": "",
    "phone": "",
    "email": "",
    "position": "",
    "topic": "",
    "date": "",
    "summary": "",
    "decision": "",
    "reason": "",
    "impact": "",
    "notes": ""
  },
  "search_query": "",
  "reason": ""
}


- For company notes:
  - fields.name is always the company name.
  - If the user says "Company X is ...", put the description into fields.overview.
  - If the user says "In company X works Y", fields.name is X and fields.contacts should contain Y.
  - Never put a person's name into fields.position for a company.

- For person notes:
  - fields.name is always the person's full name.
  - Company belongs in fields.company.
  - Job title belongs in fields.position.

- Prefer semantic fields over generic notes whenever possible.



"""

def plan(user_request: str, context: list[dict]) -> dict:
    deterministic = deterministic_parse(user_request)
    if deterministic:
        return deterministic

    prompt = {
        "today": TODAY,
        "user_request": user_request,
        "context": context,
    }

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": OLLAMA_MODEL,
            "prompt": SYSTEM_PROMPT + "\n\nInput:\n" + json.dumps(prompt, ensure_ascii=False, indent=2),
            "stream": False,
            "format": "json",
            "options": {"temperature": 0.0}
        },
        timeout=180,
    )

    response.raise_for_status()
    raw = response.json().get("response", "").strip()

    try:
        data = json.loads(raw)
    except Exception:
        return {
            "note_type": "unknown",
            "operation": "none",
            "entity": "",
            "title": "",
            "fields": {},
            "search_query": "",
            "reason": f"Invalid JSON from model: {raw}"
        }

    # Safety correction layer
    text = user_request.lower()
    fields = data.setdefault("fields", {})

    if "company" in text or "firma" in text:
        if data.get("note_type") == "unknown":
            data["note_type"] = "company"
        if data.get("operation") in ["append", "none", "search"]:
            data["operation"] = "create"

    if "person" in text or "kontakt" in text:
        if data.get("note_type") == "unknown":
            data["note_type"] = "person"
        if data.get("operation") in ["append", "none", "search"]:
            data["operation"] = "create"

    return data


REFINE_PROMPT = """
You are the final planner for Franz's Obsidian AI Brain.

Return ONLY valid JSON. No markdown. No explanation.

You receive:
- the original user request
- the first extracted plan
- relevant existing Obsidian notes

Your job:
- preserve existing information
- update existing notes where possible
- avoid duplicates
- return structured data only

Allowed note_type:
- person
- company
- meeting
- decision
- daily
- knowledge
- unknown

Allowed operation:
- create
- update
- append
- search
- none

Return this exact JSON structure:
{
  "note_type": "person|company|meeting|decision|daily|knowledge|unknown",
  "operation": "create|update|append|search|none",
  "entity": "",
  "title": "",
  "fields": {
    "name": "",
    "company": "",
    "phone": "",
    "email": "",
    "position": "",
    "topic": "",
    "date": "",
    "summary": "",
    "decision": "",
    "reason": "",
    "impact": "",
    "notes": "",
    "overview": "",
    "contacts": "",
    "projects": ""
  },
  "search_query": "",
  "reason": ""
}
"""


def refine_plan(user_request: str, first_plan: dict, memory_context: dict) -> dict:
    payload = {
        "today": TODAY,
        "user_request": user_request,
        "first_plan": first_plan,
        "memory_context": memory_context,
    }

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": OLLAMA_MODEL,
            "prompt": REFINE_PROMPT + "\n\nInput:\n" + json.dumps(payload, ensure_ascii=False, indent=2),
            "stream": False,
            "format": "json",
            "options": {"temperature": 0.0}
        },
        timeout=180,
    )

    response.raise_for_status()
    raw = response.json().get("response", "").strip()

    try:
        data = json.loads(raw)
    except Exception:
        return first_plan

    # Safety: keep note type if refinement loses it
    if data.get("note_type") in [None, "", "unknown"] and first_plan.get("note_type"):
        data["note_type"] = first_plan.get("note_type")

    if data.get("operation") in [None, "", "none"] and first_plan.get("operation"):
        data["operation"] = first_plan.get("operation")

    return data
