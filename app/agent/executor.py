from app.services import obsidian_service as obsidian
from app.agent.template_engine import (
    render_note,
    merge_person,
    merge_company,
    merge_meeting,
)


TYPE_MAP = {
    "person": "Person",
    "company": "Company",
    "meeting": "Meeting"
}


def normalize_fields(note_type: str, plan: dict) -> dict:
    fields = dict(plan.get("fields", {}) or {})

    entity = plan.get("entity", "")
    title = plan.get("title", "")

    if note_type == "company":
        if not fields.get("name"):
            fields["name"] = fields.get("company") or entity or title

        if fields.get("position") and not fields.get("contacts"):
            fields["contacts"] = f"- [[{fields['position']}]]"
            fields["position"] = ""

        if not fields.get("overview"):
            if fields.get("summary"):
                fields["overview"] = fields["summary"]
            elif fields.get("notes"):
                fields["overview"] = fields["notes"]

    if note_type == "person":
        if not fields.get("name"):
            fields["name"] = fields.get("person") or entity or title

    if note_type == "meeting":
        if not fields.get("company"):
            fields["company"] = fields.get("company") or entity
        if not fields.get("topic"):
            fields["topic"] = fields.get("topic") or title or "General"

    return fields

def execute(plan: dict):
    note_type = plan.get("note_type")
    operation = plan.get("operation")
    fields = normalize_fields(note_type, plan)

    if operation == "search":
        return obsidian.search_notes(
            plan.get("search_query") or plan.get("entity") or plan.get("title") or "",
            limit=10
        )

    if operation in {"create", "update", "append"}:
        template_type = TYPE_MAP.get(note_type)

        if not template_type:
            return {
                "status": "error",
                "message": f"No template mapping for note_type: {note_type}",
                "plan": plan
            }

        try:
            path, _ = render_note(template_type, fields)
        except Exception as e:
            return {
                "status": "error",
                "message": str(e),
                "note_type": note_type,
                "fields": fields,
                "plan": plan
            }

        try:
            fm = obsidian.read_note_frontmatter(path)
            content = obsidian.read_note_content(path)

            if template_type == "Person":
                fields = merge_person(fm, content, fields)

            if template_type == "Company":
                fields = merge_company(fm, content, fields)

            if template_type == "Meeting":
                fields = merge_meeting(fm, content, fields)

        except Exception:
            pass

        path, content = render_note(template_type, fields)
        return obsidian.write_note(path, content, "overwrite")

    return {
        "status": "no_action",
        "reason": plan.get("reason", ""),
        "plan": plan
    }
