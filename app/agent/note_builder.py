from datetime import date
import re

TODAY = date.today().isoformat()


def clean(value: str) -> str:
    if not value:
        return ""
    value = str(value).strip()
    value = re.sub(r"\s+", " ", value)
    return value.strip(". ")


def safe_filename(value: str) -> str:
    value = clean(value)
    value = re.sub(r'[\\:*?"<>|]', "-", value)
    return value[:100]


def wikilink(value: str) -> str:
    value = clean(value)
    return f"[[{value}]]" if value else ""


def build_person(data: dict):
    fields = data.get("fields", {})
    name = clean(fields.get("name") or data.get("entity") or data.get("title") or "Unknown Person")
    company = clean(fields.get("company"))
    phone = clean(fields.get("phone"))
    email = clean(fields.get("email"))
    position = clean(fields.get("position"))
    notes = clean(fields.get("notes"))

    path = f"People/{safe_filename(name)}.md"

    content = f"""---
type: person
name: {name}
company: {company}
tags:
  - person
---

# {name}

## Company

{f"- {wikilink(company)}" if company else "-"}

## Position

{f"- {position}" if position else "-"}

## Contact

{f"- Phone: {phone}" if phone else "- Phone:"}
{f"- Email: {email}" if email else "- Email:"}

## Notes

{f"- {notes}" if notes else "-"}
"""

    return path, content


def build_company(data: dict):
    fields = data.get("fields", {})
    company = clean(fields.get("name") or data.get("entity") or data.get("title") or "Unknown Company")
    notes = clean(fields.get("notes"))

    path = f"Companies/{safe_filename(company)}.md"

    content = f"""---
type: company
name: {company}
tags:
  - company
---

# {company}

## Overview

{notes if notes else ""}

## Contacts

## Projects

## Notes

-
"""
    return path, content


def build_meeting(data: dict):
    fields = data.get("fields", {})
    company = clean(fields.get("company") or data.get("entity") or "Unknown Company")
    topic = clean(fields.get("topic") or data.get("title") or "General")
    summary = clean(fields.get("summary") or fields.get("notes"))

    path = f"Meetings/{TODAY} {safe_filename(company)} - {safe_filename(topic)}.md"

    content = f"""---
type: meeting
date: {TODAY}
company: {company}
topic: {topic}
tags:
  - meeting
---

# {TODAY} {company} - {topic}

## Summary

{summary if summary else f"Meeting with {wikilink(company)} about {wikilink(topic)}."}

## Participants

-

## Decisions

-

## Action Items

-

## Open Points

-

## References

- {wikilink(company)}
- {wikilink(topic)}
"""
    return path, content


def build_decision(data: dict):
    fields = data.get("fields", {})
    topic = clean(fields.get("topic") or data.get("title") or data.get("entity") or "Decision")
    decision = clean(fields.get("decision") or fields.get("summary") or fields.get("notes"))
    reason = clean(fields.get("reason"))
    impact = clean(fields.get("impact"))

    path = f"Decisions/{TODAY} {safe_filename(topic)}.md"

    content = f"""---
type: decision
date: {TODAY}
topic: {topic}
status: active
tags:
  - decision
---

# {TODAY} {topic}

## Decision

{decision if decision else "-"}

## Reason

{reason if reason else "-"}

## Impact

{impact if impact else "-"}

## Related

- {wikilink(topic)}
"""
    return path, content


def build_daily(data: dict):
    fields = data.get("fields", {})
    notes = clean(fields.get("notes") or fields.get("summary") or data.get("title"))

    path = f"Daily/{TODAY}.md"

    content = f"""
## Notes

- {notes}
"""
    return path, content


def build_knowledge(data: dict):
    fields = data.get("fields", {})
    title = clean(data.get("title") or fields.get("topic") or "Knowledge")
    notes = clean(fields.get("notes") or fields.get("summary") or title)

    path = f"Knowledge/{TODAY} {safe_filename(title)}.md"

    content = f"""---
type: knowledge
date: {TODAY}
tags:
  - knowledge
---

# {title}

{notes}
"""
    return path, content


def build_note(data: dict):
    note_type = data.get("note_type")

    if note_type == "person":
        return build_person(data)

    if note_type == "company":
        return build_company(data)

    if note_type == "meeting":
        return build_meeting(data)

    if note_type == "decision":
        return build_decision(data)

    if note_type == "daily":
        return build_daily(data)

    return build_knowledge(data)
